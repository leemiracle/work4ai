<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 2 ONNX Model Representation · fetched 2026-11-19 -->

# ONNX Model Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IR.md](docs/IR.md)
- [onnx/defs/data_type_utils.cc](onnx/defs/data_type_utils.cc)
- [onnx/defs/data_type_utils.h](onnx/defs/data_type_utils.h)
- [onnx/onnx-ml.proto](onnx/onnx-ml.proto)
- [onnx/onnx-ml.proto3](onnx/onnx-ml.proto3)
- [onnx/onnx.in.proto](onnx/onnx.in.proto)
- [onnx/onnx.proto](onnx/onnx.proto)
- [onnx/onnx.proto3](onnx/onnx.proto3)

</details>



## Purpose and Scope

This document explains how ONNX models are represented in the system, covering both the serialized protobuf format used for storage and the in-memory intermediate representation (IR) used for manipulation. It provides an overview of the complete model structure, from the top-level `ModelProto` down to individual tensors and attributes.

This is a parent page. For detailed technical information about specific sub-topics, please refer to the following child pages:
- [Protocol Buffer Schema](#2.1) — Detail the ONNX protobuf schema definition: `ModelProto`, `GraphProto`, `NodeProto`, `TensorProto`, and related structures.
- [In-Memory IR (Intermediate Representation)](#2.2) — Explain the C++ in-memory graph representation (`Graph`, `Node`, `Value` classes) and bidirectional conversion with protobuf.
- [Operator Versioning and Domains](#2.3) — Explain opset versioning system, domain management (`ai.onnx`, `ai.onnx.ml`), and backward compatibility strategy.
- [Model Extensions and Features](#2.4) — Cover training extensions, external data storage, model metadata, and advanced model features.

Sources: [docs/IR.md:1-35](), [onnx/onnx.proto:1-127]()

## Dual Representation Model

ONNX models exist in two parallel representations that serve different purposes:

1. **Serialized Protobuf Representation** - Used for storage, transmission, and interchange between frameworks. Defined in normative `.proto` files.
2. **In-Memory IR Representation** - Used for graph manipulation, optimization, and analysis via C++ core classes.

### Representation Duality Diagram

```mermaid
graph TB
    subgraph "Serialized Format (On Disk)"
        PBFile["ModelProto (.onnx file)<br/>onnx/onnx.proto"]
        PBClasses["Generated Protobuf Classes<br/>onnx_pb2.py, onnx.pb.h"]
    end
    
    subgraph "In-Memory Format (Runtime)"
        IRGraph["Graph Class<br/>onnx/common/ir.h:Graph"]
        IRNode["Node Class<br/>onnx/common/ir.h:Node"]
        IRValue["Value Class<br/>onnx/common/ir.h:Value"]
    end
    
    subgraph "Conversion Layer"
        ToGraph["graphProtoToGraph()<br/>ir_pb_converter.cc"]
        ToProto["graphToGraphProto()<br/>ir_pb_converter.cc"]
    end
    
    PBFile --> PBClasses
    PBClasses --> ToGraph
    ToGraph --> IRGraph
    IRGraph --> IRNode
    IRGraph --> IRValue
    
    IRGraph --> ToProto
    ToProto --> PBClasses
    PBClasses --> PBFile
```

Sources: [onnx/onnx.proto:1-127](), [docs/IR.md:25-68]()

The protobuf representation is the canonical serialization format defined in `onnx/onnx.proto`, while the IR representation provides efficient graph manipulation capabilities. The conversion layer in `ir_pb_converter.cc` maintains bidirectional conversion between these formats. For details on the in-memory graph classes and conversion logic, see [In-Memory IR (Intermediate Representation)](#2.2).

## Model Hierarchy Structure

ONNX models follow a hierarchical structure where each level contains specific metadata and computation graph definitions.

### Complete Model Hierarchy

```mermaid
graph TD
    Model["ModelProto<br/>Top-level container"]
    Graph["GraphProto<br/>Computation graph"]
    Node["NodeProto<br/>Operator instance"]
    Tensor["TensorProto<br/>Constant data"]
    ValueInfo["ValueInfoProto<br/>Type/shape metadata"]
    Attribute["AttributeProto<br/>Operator parameters"]
    Function["FunctionProto<br/>Model-local functions"]
    Training["TrainingInfoProto<br/>Training configuration"]
    
    Model --> Graph
    Model --> Function
    Model --> Training
    Graph --> Node
    Graph --> Tensor
    Graph --> ValueInfo
    Node --> Attribute
    Graph --> Initializers["initializer: TensorProto[]"]
    Graph --> Inputs["input: ValueInfoProto[]"]
    Graph --> Outputs["output: ValueInfoProto[]"]
    Node --> NodeInputs["input: string[]<br/>Value references"]
    Node --> NodeOutputs["output: string[]<br/>Value references"]
```

Sources: [onnx/onnx.proto:446-523](), [docs/IR.md:69-91]()

### Model Components Summary

| Component | Type | Description |
|-----------|------|-------------|
| `ModelProto` | Message | Top-level model container with metadata, opset imports, and main graph |
| `GraphProto` | Message | Computation graph containing nodes, initializers, inputs, and outputs |
| `NodeProto` | Message | Individual operator invocation with named inputs and outputs |
| `TensorProto` | Message | N-dimensional array storing weights and constant data |
| `ValueInfoProto` | Message | Type and shape information for intermediate and I/O values |
| `AttributeProto` | Message | Static operator parameters |
| `FunctionProto` | Message | Model-local function definitions for composite operators |

Sources: [onnx/onnx.proto:446-859](), [docs/IR.md:69-221]()

---

## 2.1. Protocol Buffer Schema

The serialized format of ONNX is defined using Protocol Buffers (`.proto` files). To ensure broad compatibility across frameworks, ONNX uses a subset of protobuf compatible with both v2 and v3. 

The top-level message is `ModelProto`, which embeds a `GraphProto` defining the computation. Models track versioning through `ir_version` and `opset_import`. Data structures such as `TensorProto`, `SparseTensorProto`, and `TypeProto` handle multidimensional arrays and data typing (including standard floats, integers, and newer quantization types).

For detailed definitions of `ModelProto`, `GraphProto`, `NodeProto`, `TensorProto`, and related messages, see [Protocol Buffer Schema](#2.1).

Sources: [onnx/onnx.proto:1-127](), [docs/IR.md:69-126]()

---

## 2.2. In-Memory IR (Intermediate Representation)

For efficient analysis, manipulation, and optimization in C++, ONNX provides an in-memory Intermediate Representation (IR). The core C++ classes include `Graph` (which owns nodes and values), `Node` (representing operator executions), and `Value` (representing data tensors flowing between nodes).

Bidirectional conversion utilities (`graphProtoToGraph` and `graphToGraphProto`) translate between the serialized protobuf messages and the C++ pointer-based IR structures while preserving topological ordering and Single Static Assignment (SSA) properties.

For detailed documentation on the C++ class hierarchy and conversion mechanics, see [In-Memory IR (Intermediate Representation)](#2.2).

Sources: [onnx/common/ir.h:46-1159](), [docs/IR.md:222-316]()

---

## 2.3. Operator Versioning and Domains

ONNX models and operators rely on a comprehensive versioning system to ensure backward and forward compatibility. Each model imports one or more operator sets via `opset_import`, specifying a domain (such as `ai.onnx` or `ai.onnx.ml`) and a version number.

Individual operators specify their introduction version (`since_version`) in their schemas, allowing runtimes and version conversion tools to upgrade or downgrade graphs cleanly across opset milestones.

For details on opset semantics, domains, and compatibility strategies, see [Operator Versioning and Domains](#2.3).

Sources: [onnx/onnx.proto:446-470](), [docs/IR.md:49-62]()

---

## 2.4. Model Extensions and Features

Advanced ONNX capabilities extend beyond basic inference graphs. Starting with IR version 7, ONNX supports training annotations (`TrainingInfoProto`) and mutable global variables. Additionally, models can store large tensors externally using `external_data` fields within `TensorProto`, and embed arbitrary key-value pairs via `metadata_props`.

For comprehensive coverage of training graphs, external data handling, and metadata features, see [Model Extensions and Features](#2.4).

Sources: [onnx/onnx.proto:75-105](), [docs/IR.md:39-40]()

---

## Summary

ONNX model representation bridges on-disk persistence (via Protocol Buffers) with in-memory execution and manipulation (via C++ IR and Python helper APIs). 

Sources: [onnx/onnx.proto:1-859](), [docs/IR.md:1-345]()

---

