<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 3 Frontend Systems · fetched 2026-11-17 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/frontend/onnx_import/CMakeLists.txt](src/ngraph/frontend/onnx_import/CMakeLists.txt)
- [src/ngraph/frontend/onnx_import/core/attribute.cpp](src/ngraph/frontend/onnx_import/core/attribute.cpp)
- [src/ngraph/frontend/onnx_import/core/attribute.hpp](src/ngraph/frontend/onnx_import/core/attribute.hpp)
- [src/ngraph/frontend/onnx_import/core/graph.cpp](src/ngraph/frontend/onnx_import/core/graph.cpp)
- [src/ngraph/frontend/onnx_import/core/graph.hpp](src/ngraph/frontend/onnx_import/core/graph.hpp)
- [src/ngraph/frontend/onnx_import/core/model.cpp](src/ngraph/frontend/onnx_import/core/model.cpp)
- [src/ngraph/frontend/onnx_import/core/model.hpp](src/ngraph/frontend/onnx_import/core/model.hpp)
- [src/ngraph/frontend/onnx_import/core/node.cpp](src/ngraph/frontend/onnx_import/core/node.cpp)
- [src/ngraph/frontend/onnx_import/core/node.hpp](src/ngraph/frontend/onnx_import/core/node.hpp)
- [src/ngraph/frontend/onnx_import/core/tensor.hpp](src/ngraph/frontend/onnx_import/core/tensor.hpp)
- [src/ngraph/frontend/onnx_import/core/value_info.hpp](src/ngraph/frontend/onnx_import/core/value_info.hpp)
- [src/ngraph/frontend/onnx_import/onnx.cpp](src/ngraph/frontend/onnx_import/onnx.cpp)
- [src/ngraph/frontend/onnx_import/onnx.hpp](src/ngraph/frontend/onnx_import/onnx.hpp)
- [src/ngraph/frontend/onnx_import/onnx_utils.hpp](src/ngraph/frontend/onnx_import/onnx_utils.hpp)
- [src/ngraph/frontend/onnx_import/op/supported_ops.md](src/ngraph/frontend/onnx_import/op/supported_ops.md)
- [src/ngraph/frontend/onnx_import/ops_bridge.cpp](src/ngraph/frontend/onnx_import/ops_bridge.cpp)
- [src/ngraph/frontend/onnx_import/ops_bridge.hpp](src/ngraph/frontend/onnx_import/ops_bridge.hpp)
- [test/models/onnx/erf_int32.prototxt](test/models/onnx/erf_int32.prototxt)

</details>



This document covers the systems responsible for converting external models and representations into nGraph's internal computational graph format. The frontend systems serve as the primary entry points for users to bring models from various deep learning frameworks into the nGraph ecosystem.

For information about the core graph representation and operations, see [Core Architecture](#2). For details about graph optimization after import, see [Optimization System](#4).

## Overview

The frontend systems provide adapters that translate external model formats into nGraph's unified representation. The primary frontend is the ONNX import system, which handles models from ONNX format and frameworks that export to ONNX.

```mermaid
graph TB
    subgraph "External Models"
        ONNX_MODEL["ONNX Model Files<br/>(.onnx, .pb)"]
        PYTHON_CODE["Python API<br/>Direct Construction"]
        SERIALIZED["Serialized nGraph<br/>(JSON/Binary)"]
    end
    
    subgraph "Frontend Layer"
        ONNX_IMPORT["onnx_import::import_onnx_model"]
        PYTHON_FACTORY["Python Operation Factory<br/>ngraph.ops.*"]
        DESERIALIZER["ngraph::deserialize"]
    end
    
    subgraph "Core Translation"
        ONNX_GRAPH["onnx_import::Graph"]
        ONNX_MODEL_CLASS["onnx_import::Model"]
        OPERATORS_BRIDGE["OperatorsBridge"]
        OP_REGISTRY["Operation Registry<br/>REGISTER_OPERATOR macros"]
    end
    
    subgraph "nGraph Core"
        NGRAPH_FUNCTION["ngraph::Function"]
        NGRAPH_NODES["ngraph::Node"]
        PARAMETER_VECTOR["ParameterVector"]
    end
    
    ONNX_MODEL --> ONNX_IMPORT
    PYTHON_CODE --> PYTHON_FACTORY
    SERIALIZED --> DESERIALIZER
    
    ONNX_IMPORT --> ONNX_GRAPH
    ONNX_IMPORT --> ONNX_MODEL_CLASS
    ONNX_GRAPH --> OPERATORS_BRIDGE
    OPERATORS_BRIDGE --> OP_REGISTRY
    
    PYTHON_FACTORY --> NGRAPH_NODES
    DESERIALIZER --> NGRAPH_FUNCTION
    
    ONNX_GRAPH --> NGRAPH_FUNCTION
    NGRAPH_FUNCTION --> NGRAPH_NODES
    NGRAPH_FUNCTION --> PARAMETER_VECTOR
```

Sources: [src/ngraph/frontend/onnx_import/onnx.hpp:54-82](), [src/ngraph/frontend/onnx_import/ops_bridge.hpp:62-131](), [src/ngraph/frontend/onnx_import/core/graph.hpp:33-78]()

## ONNX Import Pipeline

The ONNX import system follows a multi-stage pipeline that processes ONNX protobuf models and converts them to nGraph functions:

```mermaid
graph TD
    subgraph "Input Processing"
        STREAM["std::istream<br/>Binary/Text Proto"]
        FILE_PATH["File Path<br/>(.onnx)"]
        PROTO_PARSE["ONNX_NAMESPACE::ModelProto<br/>ParseFromIstream"]
    end
    
    subgraph "Model Analysis"
        MODEL_WRAPPER["onnx_import::Model"]
        OPSET_IMPORT["opset_import<br/>Domain Registration"]
        OP_AVAILABILITY["is_operator_available<br/>Validation"]
    end
    
    subgraph "Graph Construction"
        GRAPH_WRAPPER["onnx_import::Graph"]
        INITIALIZER_PROC["Process Initializers<br/>m_initializers"]
        INPUT_PROC["Process Inputs<br/>m_inputs, m_parameters"]
        NODE_PROC["Process Nodes<br/>m_nodes"]
    end
    
    subgraph "Operation Translation"
        OPERATORS_BRIDGE_LOOKUP["OperatorsBridge::get_operator"]
        OP_FACTORY["Operator Factory Function"]
        NGRAPH_NODES["OutputVector<br/>nGraph Nodes"]
    end
    
    subgraph "Function Assembly"
        NGRAPH_FUNCTION["ngraph::Function"]
        OUTPUT_VECTOR["get_ng_outputs()"]
        PARAMETER_VECTOR["get_ng_parameters()"]
    end
    
    STREAM --> PROTO_PARSE
    FILE_PATH --> PROTO_PARSE
    PROTO_PARSE --> MODEL_WRAPPER
    
    MODEL_WRAPPER --> OPSET_IMPORT
    MODEL_WRAPPER --> OP_AVAILABILITY
    OP_AVAILABILITY --> GRAPH_WRAPPER
    
    GRAPH_WRAPPER --> INITIALIZER_PROC
    GRAPH_WRAPPER --> INPUT_PROC
    GRAPH_WRAPPER --> NODE_PROC
    
    NODE_PROC --> OPERATORS_BRIDGE_LOOKUP
    OPERATORS_BRIDGE_LOOKUP --> OP_FACTORY
    OP_FACTORY --> NGRAPH_NODES
    
    NGRAPH_NODES --> OUTPUT_VECTOR
    INPUT_PROC --> PARAMETER_VECTOR
    OUTPUT_VECTOR --> NGRAPH_FUNCTION
    PARAMETER_VECTOR --> NGRAPH_FUNCTION
```

Sources: [src/ngraph/frontend/onnx_import/onnx.cpp:54-80](), [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187](), [src/ngraph/frontend/onnx_import/core/model.cpp:27-46]()

## Core Frontend Components

### Model Class

The `onnx_import::Model` class wraps the ONNX ModelProto and manages operator set registration:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `m_model_proto` | ONNX model protobuf pointer | Access to raw model data |
| `m_opset` | Domain to OperatorSet mapping | `get_operator()`, `is_operator_available()` |
| Constructor | Processes `opset_import` fields | Registers operator sets by domain |

Sources: [src/ngraph/frontend/onnx_import/core/model.hpp:30-85](), [src/ngraph/frontend/onnx_import/core/model.cpp:27-46]()

### Graph Class

The `onnx_import::Graph` class processes ONNX GraphProto and maintains the conversion state:

| Member | Type | Purpose |
|--------|------|---------|
| `m_graph_proto` | `const ONNX_NAMESPACE::GraphProto*` | Source graph definition |
| `m_nodes` | `std::vector<Node>` | ONNX nodes in the graph |
| `m_inputs` | `std::vector<ValueInfo>` | Graph input specifications |
| `m_outputs` | `std::vector<ValueInfo>` | Graph output specifications |
| `m_parameters` | `ParameterVector` | nGraph parameter nodes |
| `m_ng_node_cache` | `std::map<std::string, Output<ngraph::Node>>` | Name to nGraph node mapping |
| `m_initializers` | `std::map<std::string, Tensor>` | Constant tensor values |

Sources: [src/ngraph/frontend/onnx_import/core/graph.hpp:62-71](), [src/ngraph/frontend/onnx_import/core/graph.cpp:97-187]()

### Node Class

The `onnx_import::Node` class provides a wrapper around ONNX NodeProto with convenient attribute access:

```mermaid
graph LR
    subgraph "Node Interface"
        NODE_PROTO["ONNX_NAMESPACE::NodeProto"]
        NODE_WRAPPER["onnx_import::Node"]
        NODE_IMPL["Node::Impl<br/>(PIMPL)"]
    end
    
    subgraph "Attribute System"
        ATTR_VECTOR["std::vector<Attribute>"]
        ATTR_ACCESS["get_attribute_value<T>()"]
        ATTR_TYPES["float, int64_t, string,<br/>Tensor, Graph, vectors"]
    end
    
    subgraph "Node Conversion"
        GET_NG_INPUTS["get_ng_inputs()"]
        GET_NG_NODES["get_ng_nodes()"]
        MAKE_NG_NODES["Graph::make_ng_nodes()"]
    end
    
    NODE_PROTO --> NODE_IMPL
    NODE_WRAPPER --> NODE_IMPL
    NODE_IMPL --> ATTR_VECTOR
    ATTR_VECTOR --> ATTR_ACCESS
    ATTR_ACCESS --> ATTR_TYPES
    
    NODE_WRAPPER --> GET_NG_INPUTS
    NODE_WRAPPER --> GET_NG_NODES
    GET_NG_NODES --> MAKE_NG_NODES
```

Sources: [src/ngraph/frontend/onnx_import/core/node.hpp:53-95](), [src/ngraph/frontend/onnx_import/core/node.cpp:29-384]()

### Tensor Class

The `onnx_import::Tensor` class handles ONNX tensor data conversion to nGraph constants:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_shape()` | Extract tensor dimensions | `const Shape&` |
| `get_data<T>()` | Get typed tensor data | `std::vector<T>` |
| `get_ng_type()` | Convert ONNX to nGraph element type | `const element::Type&` |
| `get_ng_constant()` | Create nGraph constant node | `std::shared_ptr<ngraph::op::v0::Constant>` |

The tensor class supports various ONNX data types including `float32`, `int32`, `int64`, `bool`, `float16`, and others through template specialization.

Sources: [src/ngraph/frontend/onnx_import/core/tensor.hpp:363-522]()

## Operation Registration System

The `OperatorsBridge` manages the mapping between ONNX operators and nGraph operation factory functions:

```mermaid
graph TB
    subgraph "Registration Structure"
        OPERATORS_BRIDGE["OperatorsBridge<br/>(Singleton)"]
        DOMAIN_MAP["m_map<br/>domain -> op_name -> version -> Operator"]
        REGISTER_MACRO["REGISTER_OPERATOR<br/>(name, version, function)"]
    end
    
    subgraph "Version Management"
        VERSION_LOOKUP["find(version, map)<br/>Latest Compatible Version"]
        OPSET_SUPPORT["LATEST_SUPPORTED_ONNX_OPSET_VERSION"]
        VERSION_CHECK["Version Compatibility<br/>Fallback Logic"]
    end
    
    subgraph "Operation Factory"
        OP_FUNCTIONS["op::set_1::add<br/>op::set_1::conv<br/>op::set_11::clip"]
        BIND_PLACEHOLDER["std::bind(fn, std::placeholders::_1)"]
        NODE_TO_OUTPUT["Node -> OutputVector"]
    end
    
    subgraph "Supported Operations"
        MATH_OPS["Math: Add, Mul, Sub, Div<br/>Trigonometric: Sin, Cos, Tan"]
        NEURAL_OPS["Conv, BatchNorm, Relu<br/>MaxPool, AveragePool"]
        TENSOR_OPS["Reshape, Transpose<br/>Concat, Split, Gather"]
        REDUCTION_OPS["ReduceSum, ReduceMean<br/>ReduceMax, ReduceMin"]
    end
    
    OPERATORS_BRIDGE --> DOMAIN_MAP
    REGISTER_MACRO --> DOMAIN_MAP
    DOMAIN_MAP --> VERSION_LOOKUP
    VERSION_LOOKUP --> OPSET_SUPPORT
    OPSET_SUPPORT --> VERSION_CHECK
    
    DOMAIN_MAP --> OP_FUNCTIONS
    OP_FUNCTIONS --> BIND_PLACEHOLDER
    BIND_PLACEHOLDER --> NODE_TO_OUTPUT
    
    OP_FUNCTIONS --> MATH_OPS
    OP_FUNCTIONS --> NEURAL_OPS
    OP_FUNCTIONS --> TENSOR_OPS
    OP_FUNCTIONS --> REDUCTION_OPS
```

The registration system uses a three-level map structure: `domain -> operator_name -> version -> factory_function`. The `REGISTER_OPERATOR` macro populates this structure during static initialization.

Sources: [src/ngraph/frontend/onnx_import/ops_bridge.cpp:242-384](), [src/ngraph/frontend/onnx_import/ops_bridge.hpp:108-129]()

## Data Flow and Processing

The frontend systems process external models through several key data transformations:

### ONNX Import Data Flow

1. **Input Processing**: ONNX protobuf parsing via `ParseFromIstream()` or `TextFormat::Parse()`
2. **Model Validation**: Operator availability checking and domain registration
3. **Graph Processing**: Sequential processing of initializers, inputs, and nodes
4. **Node Translation**: Factory function lookup and execution via `OperatorsBridge`
5. **Function Assembly**: Construction of `ngraph::Function` with proper inputs/outputs

### Tensor Data Handling

The system handles various tensor storage formats in ONNX:
- Raw binary data (`has_raw_data()`)
- Typed arrays (`float_data()`, `int32_data()`, etc.)
- External data references (not fully supported)

Data type conversion supports the following mappings:

| ONNX Type | nGraph Type | C++ Type |
|-----------|-------------|----------|
| `FLOAT` | `element::f32` | `float` |
| `INT32` | `element::i32` | `int32_t` |
| `INT64` | `element::i64` | `int64_t` |
| `BOOL` | `element::boolean` | `char` |
| `FLOAT16` | `element::f16` | `ngraph::float16` |

Sources: [src/ngraph/frontend/onnx_import/core/tensor.hpp:435-471](), [src/ngraph/frontend/onnx_import/onnx.cpp:54-80]()

### Supported Operations

The ONNX frontend supports over 100 operators across multiple ONNX opset versions. Key operator categories include:

- **Arithmetic**: Add, Sub, Mul, Div, Pow, Abs, Neg
- **Neural Network**: Conv, BatchNormalization, Relu, MaxPool, AveragePool
- **Tensor Manipulation**: Reshape, Transpose, Concat, Split, Squeeze, Unsqueeze
- **Reduction**: ReduceSum, ReduceMean, ReduceMax, ReduceMin
- **Comparison**: Equal, Greater, Less
- **Logical**: And, Or, Not, Xor

Sources: [src/ngraph/frontend/onnx_import/op/supported_ops.md:16-133](), [src/ngraph/frontend/onnx_import/CMakeLists.txt:19-246]()

---

