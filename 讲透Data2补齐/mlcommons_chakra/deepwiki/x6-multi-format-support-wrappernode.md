<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page Multi-Format Support (WrapperNode) · fetched 2026-11-22 -->

# Multi-Format Support (WrapperNode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/feeder/json_node.cpp](src/feeder/json_node.cpp)
- [src/feeder/json_node.h](src/feeder/json_node.h)
- [src/feeder/wrapper_node.cpp](src/feeder/wrapper_node.cpp)
- [src/feeder/wrapper_node.h](src/feeder/wrapper_node.h)
- [tests/data/json_trace.tar.gz](tests/data/json_trace.tar.gz)
- [tests/feeder/tests.cpp](tests/feeder/tests.cpp)
- [tests/feeder/wrapper_tests.cpp](tests/feeder/wrapper_tests.cpp)

</details>



This document describes the multi-format support system in the C++ Execution Trace Feeder, which enables simulators to consume execution traces in both Protocol Buffer (.et) and JSON formats through a unified interface. The `WrapperNode` class acts as an adapter that abstracts format differences, while `JSONNode` provides a native C++ representation for JSON-based traces.

For information about the core ETFeeder system and protobuf trace handling, see [Windowed Node Reading](#4.3.2). For ETFeederNode structure details, see [ETFeederNode Structure](#4.3.1).

## Purpose and Motivation

The multi-format support system was designed to:

1. **Enable backward compatibility**: Support legacy JSON traces alongside the newer protobuf format
2. **Provide a unified API**: Allow simulator code to consume traces without format-specific logic
3. **Maintain performance**: Minimize overhead when switching between formats
4. **Simplify integration**: Present identical interfaces regardless of underlying format

The system automatically detects trace format from file extensions and handles all format-specific operations internally.

**Sources**: [src/feeder/wrapper_node.cpp:25-44](), [src/feeder/wrapper_node.h:1-77]()

## Architecture Overview

### Class Relationships

```mermaid
classDiagram
    class WrapperNode {
        -format_type_ : enum format
        -et_feeder_ : ETFeeder*
        -node_ : shared_ptr~ETFeederNode~
        -json_node_ : JSONNode
        -dep_graph_json : unordered_map
        +createWrapper(filename)
        +getNextIssuableNode()
        +removeNode(node_id)
        +getNodeID()
        +getNodeType()
        +isCPUOp()
    }
    
    class JSONNode {
        -node_id : uint64_t
        -node_name : string
        -node_type : int
        -is_cpu_op : bool
        -runtime : uint64_t
        -data_deps : vector~uint64_t~
        -children_vec_json : vector~JSONNode~
        +id()
        +name()
        +type()
        +isCPUOp()
        +addChild(JSONNode)
    }
    
    class ETFeeder {
        +getNextIssuableNode()
        +removeNode(node_id)
        +lookupNode(node_id)
        +hasNodesToIssue()
    }
    
    class ETFeederNode {
        +id()
        +name()
        +type()
        +is_cpu_op()
        +runtime()
        +getChildren()
    }
    
    class Simulator {
        +consumeTrace()
    }
    
    WrapperNode --> ETFeeder : delegates to (Protobuf)
    WrapperNode --> JSONNode : manages (JSON)
    ETFeeder --> ETFeederNode : provides
    WrapperNode ..> ETFeederNode : wraps
    Simulator --> WrapperNode : uses
```

**Diagram**: Class structure showing WrapperNode as the central adapter between format-specific implementations and simulator clients

The `WrapperNode` class serves as the primary interface for trace consumption, internally delegating to either `ETFeeder` (for protobuf) or its own JSON handling logic.

**Sources**: [src/feeder/wrapper_node.h:11-77](), [src/feeder/json_node.h:24-75]()

## Format Detection and Initialization

### Automatic Format Detection

```mermaid
flowchart TD
    Start["createWrapper(filename)"] --> ExtractExt["Extract file extension"]
    ExtractExt --> CheckExt{"Extension?"}
    CheckExt -->|".et"| SetProto["format_type_ = Protobuf"]
    CheckExt -->|".json"| SetJSON["format_type_ = JSON"]
    CheckExt -->|"other"| Error["Exit with error"]
    
    SetProto --> InitETFeeder["et_feeder_ = new ETFeeder(filename)"]
    SetJSON --> OpenJSON["jsonfile_.open(filename)"]
    OpenJSON --> ParseJSON["data_ = json::parse(jsonfile_)"]
    ParseJSON --> GetSize["window_size_json = data_['workload_graph'].size()"]
    GetSize --> ReadWindow["readNextWindow()"]
    
    InitETFeeder --> Done["Ready"]
    ReadWindow --> Done
```

**Diagram**: Format detection and initialization flow based on file extension

The initialization process occurs in `createWrapper()`:

```cpp
// From wrapper_node.cpp:25-44
void WrapperNode::createWrapper(std::string filename) {
  std::string ext = filename.substr(filename.find_last_of(".") + 1);
  if (ext == "et") {
    format_type_ = Protobuf;
    et_feeder_ = new Chakra::ETFeeder(filename);
  } else if (ext == "json") {
    format_type_ = JSON;
    json_et_complete_ = false;
    jsonfile_.open(filename);
    data_ = json::parse(jsonfile_);
    window_size_json = data_["workload_graph"].size();
    readNextWindow();
  }
}
```

**Sources**: [src/feeder/wrapper_node.cpp:25-44]()

### Format Enumeration

| Format Type | File Extension | Handler | Notes |
|-------------|---------------|---------|-------|
| `Protobuf` | `.et` | `Chakra::ETFeeder` | Binary protobuf format, windowed reading |
| `JSON` | `.json` | Internal JSON logic | Text format, full graph in memory |

**Sources**: [src/feeder/wrapper_node.h:9]()

## JSONNode Structure

### Core Fields

The `JSONNode` class mirrors the structure of protobuf nodes but operates on parsed JSON data:

```mermaid
classDiagram
    class JSONNode {
        <<JSON Format Handler>>
        +uint64_t node_id
        +string node_name
        +int node_type
        +bool is_cpu_op
        +uint64_t runtime
        +uint64_t num_ops
        +vector~uint64_t~ data_deps
        
        +uint64_t tensor_size
        +int64_t comm_type
        +uint32_t comm_priority
        +uint64_t comm_size
        +uint32_t comm_src
        +uint32_t comm_dst
        +uint32_t comm_tag
        
        +vector~JSONNode~ children_vec_json
        +set~JSONNode~ children_set_json
        +vector~uint64_t~ dep_unresolved_parent_ids_json
    }
    
    class NodeType {
        <<enumeration>>
        INVALID_NODE = 0
        METADATA_NODE = 1
        MEM_LOAD_NODE = 2
        MEM_STORE_NODE = 3
        COMP_NODE = 4
        COMM_SEND_NODE = 5
        COMM_RECV_NODE = 6
        COMM_COLL_NODE = 7
    }
    
    JSONNode --> NodeType : uses
```

**Diagram**: JSONNode class structure with fields categorized by purpose

### Constructor and Parsing

The JSONNode constructor parses fields from nlohmann::json objects:

| Field Category | Fields | JSON Path | Required |
|----------------|--------|-----------|----------|
| **Core Identity** | `node_id`, `node_name`, `node_type`, `is_cpu_op` | `workload_graph[id][field]` | Yes |
| **Execution** | `runtime`, `data_deps` | `workload_graph[id][field]` | Yes |
| **Communication** | `tensor_size`, `comm_type`, `comm_priority`, `comm_size`, `comm_src`, `comm_dst`, `comm_tag` | `workload_graph[id][field]` | For COMM nodes only |
| **Dependencies** | `children_vec_json`, `children_set_json`, `dep_unresolved_parent_ids_json` | Computed | No (internal) |

Communication fields are only parsed for `COMM_SEND_NODE`, `COMM_RECV_NODE`, and `COMM_COLL_NODE` types.

**Sources**: [src/feeder/json_node.cpp:32-97](), [src/feeder/json_node.h:13-22]()

### Child Management

JSONNode maintains two representations of children:
- `children_vec_json`: Vector for ordered iteration
- `children_set_json`: Set for duplicate prevention

The `addChild()` method ensures no duplicates are added:

```cpp
// From json_node.cpp:181-189
void JSONNode::addChild(JSONNode node) {
  if (children_set_json.find(node) != children_set_json.end()) {
    return;  // Already exists
  }
  children_vec_json.emplace_back(node);
  children_set_json.emplace(node);
}
```

**Sources**: [src/feeder/json_node.cpp:181-189](), [src/feeder/json_node.h:43-51]()

## JSON Dependency Management

### Data Structures

WrapperNode maintains four key data structures for managing JSON trace dependencies:

```mermaid
graph TB
    subgraph "Dependency Tracking"
        A["dep_graph_json<br/>unordered_map&lt;uint64_t, JSONNode&gt;<br/>All loaded nodes"]
        B["dep_unresolved_node_set_json<br/>unordered_set&lt;JSONNode&gt;<br/>Nodes waiting for parents"]
        C["dep_free_node_id_set_json<br/>unordered_set&lt;uint64_t&gt;<br/>Node IDs with no deps"]
        D["dep_free_node_queue_json<br/>priority_queue&lt;JSONNode&gt;<br/>Ready to issue (min-heap by ID)"]
    end
    
    A -->|"Check dependencies"| B
    B -->|"All deps resolved"| C
    C -->|"Enqueue for issue"| D
    D -->|"getNextIssuableNode()"| E["Return to simulator"]
```

**Diagram**: JSON dependency management data structures and flow

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `dep_graph_json` | `unordered_map<uint64_t, JSONNode>` | Master index of all loaded nodes by ID |
| `dep_unresolved_node_set_json` | `unordered_set<JSONNode>` | Nodes with unresolved parent dependencies |
| `dep_free_node_id_set_json` | `unordered_set<uint64_t>` | IDs of nodes with zero dependencies |
| `dep_free_node_queue_json` | `priority_queue<JSONNode>` | Priority queue of issuable nodes (min-heap) |

**Sources**: [src/feeder/wrapper_node.h:23-29]()

### Dependency Resolution Algorithm

```mermaid
flowchart TD
    Start["readNode(node_idx)"] --> Parse["Parse JSONNode from data_"]
    Parse --> CheckDeps{"Has<br/>data_deps?"}
    CheckDeps -->|"Yes"| IterDeps["For each dep in data_deps"]
    CheckDeps -->|"No"| AddGraph["addNode(node)"]
    
    IterDeps --> LookupParent{"Parent exists<br/>in dep_graph?"}
    LookupParent -->|"Yes"| LinkChild["parent.addChild(node)"]
    LookupParent -->|"No"| MarkUnresolved["node.addDepUnresolvedParentID(dep)<br/>dep_unresolved = true"]
    
    LinkChild --> NextDep{"More deps?"}
    MarkUnresolved --> NextDep
    NextDep -->|"Yes"| IterDeps
    NextDep -->|"No"| CheckUnresolved{"dep_unresolved?"}
    
    CheckUnresolved -->|"Yes"| AddUnresolved["dep_unresolved_node_set_json.emplace(node)"]
    CheckUnresolved -->|"No"| AddGraph
    AddUnresolved --> AddGraph
    AddGraph --> CallResolve["resolveDep()"]
    CallResolve --> End["Return node"]
```

**Diagram**: Dependency resolution algorithm during node reading

The `resolveDep()` method processes unresolved nodes:

1. Iterate over `dep_unresolved_node_set_json`
2. For each unresolved node, check if its parent dependencies now exist in `dep_graph_json`
3. If parent exists, link the node as a child and remove from unresolved parent list
4. If all parent dependencies are resolved, remove node from `dep_unresolved_node_set_json`
5. Continue until no more dependencies can be resolved

**Sources**: [src/feeder/wrapper_node.cpp:128-147](), [src/feeder/wrapper_node.cpp:180-219]()

### Window Reading Strategy

Unlike the protobuf format which uses windowed reading, JSON traces are read entirely in a single operation:

```cpp
// From wrapper_node.cpp:151-177
void WrapperNode::readNextWindow() {
  uint64_t num_read = 0;
  do {
    if (num_read >= window_size_json) {
      json_et_complete_ = true;
      break;
    }
    JSONNode new_node = readNode(num_read);
    addNode(new_node);
    ++num_read;
    resolveDep();
  } while ((num_read < 256 * window_size_json) ||
           (dep_unresolved_node_set_json.size() != 0));
  
  // Populate dependency-free queue
  for (auto node_id_node : dep_graph_json) {
    uint64_t node_id = node_id_node.first;
    JSONNode node(node_id_node.second);
    if ((dep_free_node_id_set_json.count(node_id) == 0) &&
        (node.data_deps.size() == 0)) {
      dep_free_node_id_set_json.emplace(node_id);
      dep_free_node_queue_json.emplace(node);
    }
  }
}
```

The entire JSON `workload_graph` is loaded into memory at initialization.

**Sources**: [src/feeder/wrapper_node.cpp:151-177]()

## Method Delegation Pattern

All public methods in `WrapperNode` use a consistent switch-based delegation pattern:

```mermaid
flowchart LR
    A["WrapperNode::method()"] --> B{"format_type_"}
    B -->|"Protobuf"| C["Delegate to<br/>et_feeder_->method()"]
    B -->|"JSON"| D["Execute JSON-specific<br/>implementation"]
    B -->|"default"| E["Error: invalid format"]
    C --> F["Return result"]
    D --> F
```

**Diagram**: Method delegation pattern based on format type

### Method Delegation Table

| Method | Protobuf Delegation | JSON Implementation |
|--------|---------------------|---------------------|
| `getNextIssuableNode()` | `et_feeder_->getNextIssuableNode()` | Pop from `dep_free_node_queue_json` |
| `removeNode(node_id)` | `et_feeder_->removeNode(node_id)` | Erase from `dep_graph_json`, call `readNextWindow()` if needed |
| `freeChildrenNodes(node_id)` | `et_feeder_->freeChildrenNodes(node_id)` | Update children's `data_deps`, enqueue if dependency-free |
| `lookupNode(node_id)` | `et_feeder_->lookupNode(node_id)` | `dep_graph_json.at(node_id)` |
| `hasNodesToIssue()` | `et_feeder_->hasNodesToIssue()` | `!dep_graph_json.empty() && !dep_free_node_queue_json.empty()` |
| `addNode()` | `et_feeder_->addNode(node)` | `dep_graph_json[node.id()] = node` |
| `resolveDep()` | `et_feeder_->resolveDep()` | Custom resolution loop over unresolved nodes |

**Sources**: [src/feeder/wrapper_node.cpp:104-645]()

### Getter Methods

All node attribute getters follow the same pattern:

```cpp
// Example: getNodeID() from wrapper_node.cpp:389-402
uint64_t WrapperNode::getNodeID() {
  switch (format_type_) {
    case Protobuf: {
      return node_->id();
    }
    case JSON: {
      return json_node_.id();
    }
    default: {
      std::cerr << "Error in getNodeID()" << std::endl;
      exit(-1);
    }
  }
}
```

Available getters:
- `getNodeID()`, `getNodeName()`, `getNodeType()`
- `isCPUOp()`, `getRuntime()`, `getNumOps()`
- `getTensorSize()`, `getCommType()`, `getCommPriority()`
- `getCommSize()`, `getCommSrc()`, `getCommDst()`, `getCommTag()`

**Sources**: [src/feeder/wrapper_node.cpp:389-594]()

## Key API Methods

### Construction and Initialization

| Method | Description |
|--------|-------------|
| `WrapperNode()` | Default constructor |
| `WrapperNode(std::string filename)` | Constructor with automatic format detection |
| `createWrapper(std::string filename)` | Initialize wrapper with trace file |
| `releaseMemory()` | Clean up format-specific resources |

### Node Access

| Method | Description |
|--------|-------------|
| `getNextIssuableNode()` | Retrieve next dependency-free node |
| `lookupNode(uint64_t node_id)` | Find node by ID in dependency graph |
| `hasNodesToIssue()` | Check if more nodes are available |
| `getProtobufNode()` | Get current protobuf node (Protobuf format only) |
| `getJSONNode()` | Get current JSON node (JSON format only) |

### Dependency Management

| Method | Description |
|--------|-------------|
| `removeNode(uint64_t node_id)` | Remove node from dependency graph |
| `freeChildrenNodes(uint64_t node_id)` | Update children when parent is removed |
| `addNode(JSONNode node)` | Add JSON node to dependency graph |
| `addNode(shared_ptr<ETFeederNode> node)` | Add protobuf node to dependency graph |
| `resolveDep()` | Resolve pending dependencies |

### Child Access

| Method | Description |
|--------|-------------|
| `getChildren(vector<shared_ptr<ETFeederNode>>& children)` | Get protobuf children |
| `getChildren(vector<JSONNode>& children)` | Get JSON children |

**Sources**: [src/feeder/wrapper_node.h:35-76]()

## Usage Example

From the test suite, demonstrating format-agnostic usage:

```cpp
// From wrapper_tests.cpp:20-31
TEST_F(WrapperNodeTest, ConstructorNodeIDTest) {
  // Works with both .json and .et files
  SetUp("tests/data/small_chakra.0.json");
  node.getNextIssuableNode();
  uint64_t firstNodeID = node.getNodeID();
  ASSERT_EQ(firstNodeID, 216);

  node.getNextIssuableNode();
  uint64_t secondNodeID = node.getNodeID();
  ASSERT_EQ(secondNodeID, 432);
}
```

The test works identically with `.json` or `.et` files, demonstrating the unified interface:

```cpp
// From wrapper_tests.cpp:46-64
TEST_F(WrapperNodeTest, ConstructorWrapperNodeTest) {
  std::string filename = "tests/data/small_chakra.0.json";
  std::string ext = filename.substr(filename.find_last_of(".") + 1);
  SetUp(filename);
  node.getNextIssuableNode();
  
  if (ext == "et") {
    std::vector<std::shared_ptr<Chakra::ETFeederNode>> children;
    node.getChildren(children);
    ASSERT_EQ(children[0]->id(), 217);
  } else if (ext == "json") {
    std::vector<JSONNode> children;
    node.getChildren(children);
    ASSERT_EQ(children[0].id(), 217);
  }
}
```

**Sources**: [tests/feeder/wrapper_tests.cpp:20-64]()

## Implementation Differences

### Memory Management

| Aspect | Protobuf Format | JSON Format |
|--------|-----------------|-------------|
| **Loading Strategy** | Windowed, streaming from disk | Full graph loaded into memory |
| **Memory Footprint** | Bounded by window size | Proportional to trace size |
| **Node Storage** | `shared_ptr<ETFeederNode>` | `JSONNode` value objects |
| **Dependency Graph** | Maintained by ETFeeder | Maintained by WrapperNode |

### Dependency Resolution

| Operation | Protobuf | JSON |
|-----------|----------|------|
| **Parent-Child Linking** | Automatic during protobuf parsing | Manual via `addChild()` |
| **Unresolved Dependencies** | Handled by ETFeeder windowing | Tracked in `dep_unresolved_node_set_json` |
| **Free Node Detection** | Managed by ETFeeder | Explicit checks during `readNextWindow()` |

### Performance Characteristics

```mermaid
graph LR
    subgraph "Protobuf (.et)"
        A["Streaming I/O"] --> B["Bounded Memory"]
        B --> C["Incremental Parsing"]
        C --> D["Suitable for Large Traces"]
    end
    
    subgraph "JSON (.json)"
        E["Full File Load"] --> F["Higher Memory"]
        F --> G["One-time Parsing"]
        G --> H["Fast Random Access"]
    end
```

**Diagram**: Performance trade-offs between formats

The protobuf format is designed for production use with large traces, while JSON format provides easier debugging and legacy compatibility at the cost of higher memory usage.

**Sources**: [src/feeder/wrapper_node.cpp:25-645]()

---

