<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 8 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



This page provides a comprehensive reference for the Chakra API, documenting the core classes, methods, and data structures used throughout the codebase. The API is organized into three main layers: Python trace processing (trace linking), Python format conversion, and C++ execution trace feeding.

For architectural context and high-level design patterns, see [Architecture Overview](#3). For information about command-line tools that use these APIs, see [Command Line Tools](#5). For developer guidance on extending the APIs, see [Developer Guide](#7).

## API Architecture Overview

The Chakra API is structured in three primary layers that correspond to the main data processing pipeline. Each layer exposes a distinct set of classes and methods optimized for its specific role in the trace processing workflow.

```mermaid
graph TB
    subgraph "Python Trace Processing API"
        TL["TraceLinker<br/>src/trace_link/trace_linker.py"]
        CHL["ChakraHostTraceLoader<br/>src/trace_link/chakra_host_trace_loader.py"]
        CDL["ChakraDeviceTraceLoader<br/>src/trace_link/chakra_device_trace_loader.py"]
        KO["KinetoOperator<br/>src/trace_link/kineto_operator.py"]
        UID["UniqueIdAssigner<br/>src/trace_link/unique_id_assigner.py"]
        
        TL --> CHL
        TL --> CDL
        TL --> KO
        TL --> UID
    end
    
    subgraph "Python Conversion API"
        PTC["PyTorchConverter<br/>src/converter/pytorch_converter.py"]
        PTN["PyTorchNode<br/>src/converter/pytorch_node.py"]
        PTT["PyTorchTensor<br/>src/converter/pytorch_tensor.py"]
        
        PTC --> PTN
        PTN --> PTT
    end
    
    subgraph "C++ Feeder API"
        ETF["ETFeeder<br/>src/feeder/et_feeder.cpp"]
        ETFN["ETFeederNode<br/>src/feeder/et_feeder_node.cpp"]
        WN["WrapperNode<br/>src/feeder/wrapper_node.cpp"]
        JN["JSONNode<br/>src/feeder/json_node.cpp"]
        
        ETF --> ETFN
        ETF --> WN
        WN --> JN
    end
    
    subgraph "Protobuf Schema"
        PROTO["et_def.proto<br/>schema/protobuf/et_def.proto"]
    end
    
    TL -->|"produces"| JSON["Linked JSON ET+"]
    JSON -->|"consumed by"| PTC
    PTC -->|"produces"| PROTO
    PROTO -->|"consumed by"| ETF
    
    style TL fill:#f9f9f9
    style PTC fill:#f9f9f9
    style ETF fill:#f9f9f9
```

**Sources:** [src/trace_link/trace_linker.py:23-37](), [src/converter/pytorch_converter.py:24-33](), [src/feeder/et_feeder_node.cpp:6-54]()

## Core API Components

The Chakra API exposes four primary interfaces, each documented in detail in dedicated sub-pages:

| API Component | Primary Class | Purpose | Detailed Reference |
|---------------|---------------|---------|-------------------|
| Trace Linking | `TraceLinker` | Merges Chakra host and device traces, resolves dependencies | [TraceLinker API](#8.1) |
| Format Conversion | `PyTorchConverter` | Converts JSON traces to protobuf format with proper dependencies | [PyTorchConverter API](#8.2) |
| C++ Feeding | `ETFeeder`, `ETFeederNode` | Provides dependency-aware node streaming to simulators | [ETFeeder C++ API](#8.3) |
| Device Traces | `KinetoOperator` | Represents and classifies device trace events | [KinetoOperator API](#8.4) |

**Sources:** [src/trace_link/trace_linker.py:23-31](), [src/converter/pytorch_converter.py:24-32](), [src/feeder/et_feeder_node.h:12-48]()

## Python Trace Processing API

The trace processing API centers on the `TraceLinker` class, which orchestrates the merging of Chakra host execution traces with Kineto device traces. This is the most complex component in the codebase (56.41% importance score).

### TraceLinker Class Overview

```mermaid
classDiagram
    class TraceLinker {
        +ChakraHostTraceLoader chakra_host_trace_loader
        +ChakraDeviceTraceLoader chakra_device_trace_loader
        +UniqueIdAssigner id_assigner
        +__init__()
        +link(rank, chakra_host_trace, chakra_device_trace, output_file)
        +load_sync_dependencies(rank, kineto_file, annotation, instance_id)
        +enforce_inter_thread_order(kineto_tid_cpu_ops_map, threshold)
        +enforce_sync_dep(...)
        +link_traces(...)
        +map_host_to_device_ops(...)
        +group_gpu_ops_by_cpu_launchers(...)
        +find_parent_cpu_op(...)
        +link_ops(...)
    }
    
    class ChakraHostTraceLoader {
        +load(chakra_host_trace)
    }
    
    class ChakraDeviceTraceLoader {
        +load(chakra_device_trace)
    }
    
    class KinetoOperator {
        +int timestamp
        +int inclusive_dur
        +int exclusive_dur
        +str name
        +str category
        +int external_id
        +int rf_id
        +int tid
        +int correlation
        +int inter_thread_dep
        +List sync_dep
        +is_cpu_op()
        +is_gpu_op()
        +is_kernel_launch_op()
    }
    
    class UniqueIdAssigner {
        +generate_new_id()
    }
    
    TraceLinker --> ChakraHostTraceLoader
    TraceLinker --> ChakraDeviceTraceLoader
    TraceLinker --> UniqueIdAssigner
    TraceLinker ..> KinetoOperator
```

**Sources:** [src/trace_link/trace_linker.py:23-95]()

### Key TraceLinker Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `link()` | `rank: int`<br/>`chakra_host_trace: str`<br/>`chakra_device_trace: str`<br/>`output_file: str` | `None` | Main entry point for linking traces |
| `load_sync_dependencies()` | `rank: int`<br/>`kineto_file: str`<br/>`annotation: str`<br/>`instance_id: int` | `Dict[int, List[int]]` | Uses HTA to identify synchronization dependencies |
| `enforce_inter_thread_order()` | `kineto_tid_cpu_ops_map: Dict[int, List[KinetoOperator]]`<br/>`threshold: int` | `Dict[int, List[KinetoOperator]]` | Establishes dependencies between thread groups |
| `link_traces()` | Multiple trace data structures | `Dict` | Links host and device operators to produce ET+ |
| `map_host_to_device_ops()` | Host and device operators | `Tuple[Dict, ...]` | Maps host operators to corresponding device operators |

**Sources:** [src/trace_link/trace_linker.py:39-94](), [src/trace_link/trace_linker.py:96-157](), [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:383-459]()

For complete method signatures, parameter details, and usage examples, see [TraceLinker API](#8.1).

## Python Conversion API

The conversion API is centered on the `PyTorchConverter` class, which transforms JSON execution traces into the Chakra protobuf format. This component handles the critical conversion from control dependencies (caller-callee relationships) to data dependencies (execution order).

### PyTorchConverter Class Overview

```mermaid
classDiagram
    class PyTorchConverter {
        +convert(input_filename, output_filename, simulate)
        +load_json_execution_traces(input_filename)
        +parse_json_trace(json_trace)
        +convert_json_to_protobuf_nodes(json_node_map, protobuf_node_map)
        +convert_ctrl_dep_to_data_dep(json_node_map, protobuf_node_map, chakra_node)
        +remove_dangling_nodes(protobuf_node_map)
        +identify_cyclic_dependencies(protobuf_node_map)
        +write_protobuf_execution_trace(output_filename, json_metadata, protobuf_node_map)
        +simulate_execution(json_node_map, protobuf_node_map, parent_to_children_map)
    }
    
    class PyTorchNode {
        +int id
        +str name
        +int parent
        +Dict inputs
        +Dict outputs
        +float inclusive_dur
        +float exclusive_dur
        +float ts
        +List~PyTorchNode~ children
        +List~PyTorchNode~ gpu_children
        +get_op_type()
        +is_cpu_op()
        +is_gpu_op()
        +is_metadata_op()
        +is_nccl_op()
    }
    
    class ChakraNode {
        +uint64 id
        +string name
        +NodeType type
        +repeated uint64 data_deps
        +repeated uint64 ctrl_deps
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
    }
    
    PyTorchConverter ..> PyTorchNode : "reads"
    PyTorchConverter ..> ChakraNode : "produces"
```

**Sources:** [src/converter/pytorch_converter.py:24-62](), [src/converter/pytorch_node.py:25-48]()

### Key PyTorchConverter Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `convert()` | `input_filename: str`<br/>`output_filename: str`<br/>`simulate: bool` | `None` | Main entry point for conversion |
| `parse_json_trace()` | `json_trace: Dict` | `Tuple[Dict, Dict[int, PyTorchNode]]` | Parses JSON and creates PyTorchNode objects |
| `convert_json_to_protobuf_nodes()` | `json_node_map: Dict[int, PyTorchNode]`<br/>`protobuf_node_map: Dict[int, ChakraNode]` | `None` | Converts JSON nodes to protobuf nodes |
| `convert_ctrl_dep_to_data_dep()` | `json_node_map: Dict[int, PyTorchNode]`<br/>`protobuf_node_map: Dict[int, ChakraNode]`<br/>`chakra_node: ChakraNode` | `None` | Converts control deps to data deps via DFS |
| `identify_cyclic_dependencies()` | `protobuf_node_map: Dict[int, ChakraNode]` | `None` | Validates DAG structure, raises on cycles |

**Sources:** [src/converter/pytorch_converter.py:34-62](), [src/converter/pytorch_converter.py:78-109](), [src/converter/pytorch_converter.py:215-268](), [src/converter/pytorch_converter.py:405-492](), [src/converter/pytorch_converter.py:538-600]()

For complete method signatures, parameter details, and usage examples, see [PyTorchConverter API](#8.2).

## C++ Feeder API

The C++ feeder API provides high-performance trace feeding to simulators. The `ETFeeder` class reads protobuf traces and provides dependency-free nodes to simulators like ASTRA-sim, while `ETFeederNode` wraps individual protobuf nodes with dependency tracking.

### ETFeederNode Class Overview

```mermaid
classDiagram
    class ETFeederNode {
        -shared_ptr~Node~ node_
        -unordered_set~shared_ptr~ETFeederNode~~ children_set_
        -vector~shared_ptr~ETFeederNode~~ children_vec_
        -vector~uint64_t~ dep_unresolved_parent_ids_
        -unordered_map~string,AttributeProto~ other_attrs_
        -uint64_t id_
        -string name_
        -bool is_cpu_op_
        -uint64_t runtime_
        -uint64_t comm_size_
        -CollectiveCommType comm_type_
        -string pg_name_
        +ETFeederNode(shared_ptr~Node~ node)
        +shared_ptr~Node~ getChakraNode()
        +void addChild(shared_ptr~ETFeederNode~ node)
        +vector~shared_ptr~ETFeederNode~~ getChildren()
        +void addDepUnresolvedParentID(uint64_t node_id)
        +vector~uint64_t~ getDepUnresolvedParentIDs()
        +uint64_t id()
        +string name()
        +bool is_cpu_op()
        +NodeType type()
        +uint64_t runtime()
        +uint64_t comm_size()
        +CollectiveCommType comm_type()
        +string pg_name()
        +string get_inputs_values()
        +string get_inputs_shapes()
    }
    
    class ChakraProtoMsg_Node {
        <<protobuf>>
        +uint64 id
        +string name
        +NodeType type
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
        +repeated uint64 data_deps
    }
    
    ETFeederNode --> ChakraProtoMsg_Node : wraps
```

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:6-54]()

### Key ETFeederNode Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ETFeederNode(shared_ptr<Node>)` | Constructor | Wraps a protobuf node, parsing attributes |
| `getChakraNode()` | `shared_ptr<Node>` | Returns wrapped protobuf node |
| `addChild(shared_ptr<ETFeederNode>)` | `void` | Adds child node for dependency tracking |
| `getChildren()` | `vector<shared_ptr<ETFeederNode>>` | Returns all child nodes |
| `addDepUnresolvedParentID(uint64_t)` | `void` | Tracks unresolved parent dependencies |
| `getDepUnresolvedParentIDs()` | `vector<uint64_t>` | Returns list of unresolved dependencies |
| `id()` | `uint64_t` | Returns node ID |
| `name()` | `string` | Returns node name |
| `type()` | `NodeType` | Returns node type (COMP, COMM_COLL, etc.) |
| `runtime()` | `uint64_t` | Returns duration in microseconds |
| `comm_size()` | `uint64_t` | Returns communication size for comm nodes |
| `comm_type()` | `CollectiveCommType` | Returns collective type (ALL_REDUCE, etc.) |

**Sources:** [src/feeder/et_feeder_node.h:14-47](), [src/feeder/et_feeder_node.cpp:6-54](), [src/feeder/et_feeder_node.cpp:56-201]()

For complete API documentation including `ETFeeder` class methods and usage patterns, see [ETFeeder C++ API](#8.3).

## Data Structure APIs

Several supporting data structures are used throughout the Chakra APIs. These classes represent intermediate trace formats and provide utility methods.

### PyTorchNode

The `PyTorchNode` class represents a node in the JSON execution trace format, providing methods to query node types and manage relationships.

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `id` | `int` | Unique node identifier |
| `name` | `str` | Operator name |
| `parent` | `Any` | Parent node ID (control dependency) |
| `children` | `List[PyTorchNode]` | Child nodes |
| `gpu_children` | `List[PyTorchNode]` | GPU-specific children |
| `inclusive_dur` | `float` | Inclusive duration (microseconds) |
| `exclusive_dur` | `float` | Exclusive duration (microseconds) |
| `ts` | `float` | Timestamp |
| `get_op_type()` | `PyTorchNodeType` | Returns CPU_OP, GPU_OP, LABEL, or METADATA |
| `is_cpu_op()` | `bool` | True if CPU operator |
| `is_gpu_op()` | `bool` | True if GPU operator |
| `is_nccl_op()` | `bool` | True if NCCL collective |
| `comm_size` | `int` (property) | Calculates communication size from tensors |

**Sources:** [src/converter/pytorch_node.py:25-123](), [src/converter/pytorch_node.py:124-233]()

### KinetoOperator

The `KinetoOperator` class represents device trace events from Kineto profiler, with methods to classify operator types.

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `timestamp` | `int` | Event timestamp |
| `inclusive_dur` | `int` | Inclusive duration |
| `exclusive_dur` | `int` | Exclusive duration |
| `name` | `str` | Operator name |
| `category` | `str` | Event category (cpu_op, gpu_op, etc.) |
| `external_id` | `int` | External correlation ID |
| `rf_id` | `int` | Runtime function ID |
| `tid` | `int` | Thread ID |
| `correlation` | `int` | Correlation ID for GPU kernels |
| `inter_thread_dep` | `Optional[int]` | Inter-thread dependency |
| `sync_dep` | `List[int]` | Synchronization dependencies |
| `is_cpu_op()` | `bool` | True if CPU-side operator |
| `is_gpu_op()` | `bool` | True if GPU kernel |
| `is_kernel_launch_op()` | `bool` | True if CUDA kernel launch |

For complete documentation, see [KinetoOperator API](#8.4).

## Common Usage Patterns

### Pattern 1: Linking Traces

```python
from chakra.src.trace_link.trace_linker import TraceLinker

linker = TraceLinker()
linker.link(
    rank=0,
    chakra_host_trace="host_trace.json",
    chakra_device_trace="device_trace.json.gz",
    output_file="linked_trace.json"
)
```

**Sources:** [src/trace_link/trace_linker.py:39-94]()

### Pattern 2: Converting to Protobuf

```python
from chakra.src.converter.pytorch_converter import PyTorchConverter

converter = PyTorchConverter()
converter.convert(
    input_filename="linked_trace.json",
    output_filename="trace.et",
    simulate=False
)
```

**Sources:** [src/converter/pytorch_converter.py:34-62]()

### Pattern 3: Feeding Traces to Simulators

```cpp
#include "et_feeder.h"

ETFeeder feeder("trace.et");
std::shared_ptr<ETFeederNode> node;
while ((node = feeder.getNextIssuableNode()) != nullptr) {
    // Process node
    feeder.freeChildrenNodes(node->id());
}
```

**Sources:** [src/feeder/et_feeder_node.h:1-9]()

## API Versioning and Compatibility

The Chakra API supports multiple schema versions for backward compatibility:

| Schema Version | PyTorch Version | Support Status |
|----------------|-----------------|----------------|
| `1.0.2-chakra.0.0.4` | PyTorch 1.x | Supported |
| `1.0.3-chakra.0.0.4` | PyTorch 1.x | Supported |
| `1.1.0-chakra.0.0.4` | PyTorch 2.x | Supported |
| `1.1.1-chakra.0.0.4` | PyTorch 2.x | Supported |

**Sources:** [src/converter/pytorch_node.py:50]()

The protobuf schema version is defined in [schema/protobuf/et_def.proto]() and follows semantic versioning. Breaking changes to the schema require updating all consuming components.

For detailed API documentation of specific components:
- [TraceLinker API](#8.1) - Complete reference for trace linking methods
- [PyTorchConverter API](#8.2) - Complete reference for conversion methods
- [ETFeeder C++ API](#8.3) - Complete reference for C++ feeder classes
- [KinetoOperator API](#8.4) - Complete reference for device trace operators

---

