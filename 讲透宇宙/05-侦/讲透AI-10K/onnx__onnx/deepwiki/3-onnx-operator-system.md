<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 3 ONNX Operator System · fetched 2026-11-19 -->

# ONNX Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Changelog.md](docs/Changelog.md)
- [docs/Operators.md](docs/Operators.md)
- [docs/TestCoverage.md](docs/TestCoverage.md)
- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/math/defs.cc](onnx/defs/math/defs.cc)
- [onnx/defs/math/old.cc](onnx/defs/math/old.cc)
- [onnx/defs/nn/defs.cc](onnx/defs/nn/defs.cc)
- [onnx/defs/nn/old.cc](onnx/defs/nn/old.cc)
- [onnx/defs/operator_sets.h](onnx/defs/operator_sets.h)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/defs/tensor/defs.cc](onnx/defs/tensor/defs.cc)
- [onnx/defs/tensor/old.cc](onnx/defs/tensor/old.cc)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)

</details>



## Purpose and Scope

The ONNX Operator System is the core framework of ONNX that defines the semantics, type constraints, inference behavior, and composition rules for all operators in the standard. This parent page provides a high-level overview of the operator architecture—encompassing the schema registry, operator categories, type and shape inference, data propagation, function bodies, traditional ML operators, and protobuf utilities.

As a parent page, this document summarizes the major sub-systems and links to specialized child pages for deep technical details.

For information about:
- The protocol buffer representation of models and graphs, see [ONNX Model Representation](#2)
- Python APIs for model creation and validation, see [Python API](#4)
- Runtime execution of models, see [Reference Implementation (Python Runtime)](#5)
- Contributing new operators, see [Adding New Operators](#10.1)

---

## Architecture Overview

The operator system manages operator definitions across multiple domains (such as the default `ai.onnx` domain and `ai.onnx.ml`) and opset versions. Operators are registered statically at startup into a global singleton registry, which is subsequently queried by validators, type/shape inference engines, documentation generators, and runtime backends.

```mermaid
graph TB
    subgraph "Operator Definitions"
        TensorDefs["Tensor Defs<br/>onnx/defs/tensor/defs.cc"]
        MathDefs["Math Defs<br/>onnx/defs/math/defs.cc"]
        NNDefs["NN Defs<br/>onnx/defs/nn/defs.cc"]
        MLDefs["Traditional ML Defs<br/>onnx/defs/traditionalml/"]
    end
    
    subgraph "Schema System"
        OpSchema["OpSchema Class<br/>onnx/defs/schema.h"]
        Registry["OpSchemaRegistry<br/>onnx/defs/schema.cc"]
    end
    
    subgraph "Engine Services"
        Inference["Type & Shape Inference<br/>onnx/defs/shape_inference.h"]
        DataProp["Data Propagation<br/>onnx/defs/data_propagators.h"]
        FunctionBody["Function Bodies<br/>onnx/defs/function.h"]
    end
    
    TensorDefs --> OpSchema
    MathDefs --> OpSchema
    NNDefs --> OpSchema
    MLDefs --> OpSchema
    
    OpSchema --> Registry
    Registry --> Inference
    Registry --> DataProp
    Registry --> FunctionBody
```

**Sources:** [onnx/defs/schema.h:147-228](), [onnx/defs/schema.cc:39-65](), [onnx/defs/tensor/defs.cc:22-75](), [onnx/defs/math/defs.cc:101-106]()

---

## Operator Sub-Systems and Child Pages

### 3.1. Operator Schema Registry
The schema registry is managed by the `OpSchemaRegistry` singleton and uses the `OpSchema` class to define inputs, outputs, attributes, type constraints, and documentation for every operator. Schemas are organized by domain (e.g., `ai.onnx`, `ai.onnx.ml`) and version.
* For details, see [Operator Schema Registry](#3.1).

**Sources:** [onnx/defs/schema.h:147-180](), [onnx/defs/schema.cc:36-65]()

### 3.2. Operator Definitions and Categories
Operators are categorized by their functionality—covering tensor manipulations, mathematical operations, neural network layers, recurrent networks, control flow primitives, reductions, quantization, sequence operations, and optional types. These are defined in C++ source files using fluent builder macros.
* For details, see [Operator Definitions and Categories](#3.2).

**Sources:** [onnx/defs/tensor/defs.cc:22-76](), [onnx/defs/math/defs.cc:101-146](), [onnx/defs/nn/defs.cc:42-155]()

### 3.3. Type and Shape Inference
The type and shape inference system propagates data types and tensor shapes through a graph using `InferenceContext`. It validates input constraints and computes output dimensions statically at compile time, supporting both static shapes and dynamic symbolic dimensions.
* For details, see [Type and Shape Inference](#3.3).

**Sources:** [onnx/defs/shape_inference.h:83-425](), [onnx/defs/tensor/defs.cc:67-72]()

### 3.4. Data Propagation and Partial Evaluation
Data propagation functions execute partial evaluation on constant expressions during inference. This enables compile-time shape computation for operators like `Shape`, `Reshape`, and element-wise math operations where output shapes depend on runtime tensor data values.
* For details, see [Data Propagation and Partial Evaluation](#3.4).

**Sources:** [onnx/defs/shape_inference.h:427-474](), [onnx/defs/tensor/defs.cc:73-75](), [onnx/defs/math/defs.cc:21-47]()

### 3.5. Function Bodies and Operator Composition
Many operators are implemented as composite operations rather than native code. Function bodies can be static (fixed ONNX text expansions) or context-dependent (dynamically constructed via `FunctionBodyBuildContext` based on node attributes and input types).
* For details, see [Function Bodies and Operator Composition](#3.5).

**Sources:** [onnx/defs/schema.h:29-95](), [onnx/defs/tensor/defs.cc:133-149]()

### 3.6. Traditional ML Operators
The `ai.onnx.ml` domain provides operators tailored for traditional machine learning models, including linear classifiers/regressors, support vector machines (SVMs), tree ensembles, normalizers, and scalers.
* For details, see [Traditional ML Operators](#3.6).

**Sources:** [onnx/defs/schema.cc:23-26]()

### 3.7. Proto Utilities for Tensors and Attributes
A robust set of helper utilities (`tensor_proto_util`, `tensor_util`, `attr_proto_util`, and `data_type_utils`) assists throughout operator definitions, schema checking, and serialization/deserialization of tensor and attribute protocol buffers.
* For details, see [Proto Utilities for Tensors and Attributes](#3.7).

**Sources:** [onnx/defs/schema.h:22-26](), [onnx/defs/tensor/defs.cc:17-18]()

---

