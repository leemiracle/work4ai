<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 4 Python API · fetched 2026-11-19 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ExternalData.md](docs/ExternalData.md)
- [docs/PythonAPIOverview.md](docs/PythonAPIOverview.md)
- [docs/docsgen/source/api/index.md](docs/docsgen/source/api/index.md)
- [docs/docsgen/source/api/inliner.md](docs/docsgen/source/api/inliner.md)
- [onnx/__init__.py](onnx/__init__.py)
- [onnx/checker.py](onnx/checker.py)
- [onnx/compose.py](onnx/compose.py)
- [onnx/external_data_helper.py](onnx/external_data_helper.py)
- [onnx/helper.py](onnx/helper.py)
- [onnx/model_container.py](onnx/model_container.py)
- [onnx/numpy_helper.py](onnx/numpy_helper.py)
- [onnx/onnx_cpp2py_export/checker.pyi](onnx/onnx_cpp2py_export/checker.pyi)
- [onnx/serialization.py](onnx/serialization.py)
- [onnx/utils.py](onnx/utils.py)
- [tests/python/compose_test.py](tests/python/compose_test.py)
- [tests/python/function_test.py](tests/python/function_test.py)
- [tests/python/helper_test.py](tests/python/helper_test.py)
- [tests/python/numpy_helper_test.py](tests/python/numpy_helper_test.py)
- [tests/python/parser_test.py](tests/python/parser_test.py)

</details>



The Python API is the primary user-facing interface for interacting with ONNX models from Python code. It provides comprehensive functionality for creating, loading, saving, validating, and manipulating ONNX models and their components. The API consists of pure Python modules that wrap high-performance C++ implementations through nanobind bindings, balancing ease of use with execution efficiency [onnx/__init__.py:1-73]().

This page serves as a high-level overview. For detailed information on specific subsystems, consult the child pages:
- [Helper Functions for Model Creation](#4.1) — Document `make_model`, `make_graph`, `make_node`, `make_tensor`, `make_attribute` and builder functions [onnx/helper.py:136-215]()
- [Model Validation and Checking](#4.2) — Document the checker API (`check_model`, `check_graph`, `check_node`) and C++ validation rules [onnx/checker.py:1-171]()
- [NumPy Conversion and Data Handling](#4.3) — Document `numpy_helper` for array/tensor conversion, type mapping, and sub-byte type handling [onnx/numpy_helper.py:1-188]()
- [Shape Inference API](#4.4) — Document the Python shape inference API, `infer_shapes` function, and symbolic shape handling
- [Schema Access and Introspection](#4.5) — Document how to query operator schemas from Python, `get_schema`, `get_all_schemas`, and schema properties [onnx/__init__.py:129-142]()
- [Loading and Saving Models](#4.6) — Document model I/O: `load_model`, `save_model`, serialization formats, external data management [onnx/__init__.py:185-234](), [onnx/serialization.py:1-200]()
- [Graph Composition and Manipulation](#4.7) — Document `compose.py`, `utils.py` (subgraph extraction), and `onnx/tools` helpers [onnx/compose.py:1-150](), [onnx/utils.py:1-174]()
- [Textual Syntax Parser and Printer](#4.8) — Document the ONNX textual syntax, `parse_model`/`parse_graph`/`parse_node` and `to_text` functions [onnx/serialization.py:173-184]()

## Architecture Overview

The Python API is organized into functional modules, each targeting specific model manipulation tasks. User-facing Python code delegates performance-critical operations to underlying C++ components.

```mermaid
graph TB
    subgraph "User Code"
        UserApp["User Application<br/>import onnx<br/>model manipulation"]
    end
    
    subgraph "Python API Layer (onnx/__init__.py)"
        MainAPI["Main API<br/>load_model()<br/>save_model()<br/>Proto classes"]
        Helper["helper module<br/>make_model()<br/>make_node()<br/>make_tensor()"]
        Checker["checker module<br/>check_model()<br/>check_graph()<br/>ValidationError"]
        NumpyHelper["numpy_helper module<br/>to_array()<br/>from_array()"]
        ShapeInf["shape_inference module<br/>infer_shapes()"]
        Compose["compose module<br/>merge_models()<br/>merge_graphs()"]
        Parser["parser module<br/>parse_model()"]
        Printer["printer module<br/>to_text()"]
    end
    
    subgraph "Serialization Layer (onnx/serialization.py)"
        Registry["ProtoSerializerRegistry<br/>format registry<br/>get() by format"]
        Serializers["Serializers<br/>ProtobufSerializer<br/>JsonSerializer<br/>TextProtoSerializer<br/>OnnxTextSerializer"]
    end
    
    subgraph "C++ Backend (via onnx_cpp2py_export)"
        CppChecker["C++ Checker<br/>C.check_model()<br/>C.check_graph()<br/>C.check_node()"]
        CppSchema["C++ Schema<br/>OpSchema access<br/>get_schema()"]
        CppInfer["C++ Inference<br/>InferShapes()<br/>TypeInference"]
        CppParser["C++ Parser/Printer<br/>OnnxParser<br/>ProtoPrinter"]
    end
    
    subgraph "Protocol Buffer Layer"
        ProtoClasses["Proto Classes<br/>ModelProto<br/>GraphProto<br/>NodeProto<br/>TensorProto<br/>TypeProto"]
    end
    
    UserApp --> MainAPI
    UserApp --> Helper
    UserApp --> Checker
    UserApp --> NumpyHelper
    UserApp --> Compose
    
    MainAPI --> Registry
    MainAPI --> ProtoClasses
    Registry --> Serializers
    
    Checker --> CppChecker
    ShapeInf --> CppInfer
    Parser --> CppParser
    Printer --> CppParser
    
    Helper --> ProtoClasses
    NumpyHelper --> ProtoClasses
    Compose --> ProtoClasses
    
    CppChecker --> ProtoClasses
    CppSchema --> ProtoClasses
    CppInfer --> ProtoClasses
```

Sources: [onnx/__init__.py:1-142](), [onnx/helper.py:1-215](), [onnx/checker.py:1-171](), [onnx/serialization.py:1-200]()

## Module Organization

| Module | Primary Purpose | Key Functions/Classes |
|--------|----------------|----------------------|
| `onnx` (main) | Model I/O, constants, proto classes | `load_model()`, `save_model()`, `ModelProto`, `GraphProto` [onnx/__init__.py:1-73]() |
| `onnx.helper` | Model construction utilities | `make_model()`, `make_node()`, `make_tensor()`, `make_attribute()` [onnx/helper.py:136-215]() |
| `onnx.checker` | Model validation | `check_model()`, `check_graph()`, `check_node()`, `ValidationError` [onnx/checker.py:1-171]() |
| `onnx.numpy_helper` | NumPy/tensor conversion | `to_array()`, `from_array()`, `from_dict()`, `to_list()` [onnx/numpy_helper.py:1-188]() |
| `onnx.shape_inference` | Type and shape inference | `infer_shapes()`, `infer_shapes_path()` [onnx/__init__.py:129-142]() |
| `onnx.compose` | Graph merging and manipulation | `merge_models()`, `merge_graphs()`, `add_prefix()` [onnx/compose.py:1-150]() |
| `onnx.parser` | Text format parsing | `parse_model()`, `parse_graph()`, `parse_node()` [onnx/__init__.py:129-142]() |
| `onnx.printer` | Text format printing | `to_text()` [onnx/serialization.py:173-184]() |
| `onnx.defs` | Operator schema access | `has()`, `get_schema()`, `get_all_schemas()`, `onnx_opset_version()` [onnx/__init__.py:129-142]() |
| `onnx.external_data_helper` | External data management | `load_external_data_for_model()`, `convert_model_to_external_data()` [onnx/external_data_helper.py:1-183]() |

Sources: [onnx/__init__.py:1-142](), [onnx/helper.py:1-215]()

## Core Protocol Buffer Classes

ONNX models represent computation graphs using Protocol Buffer message types:

```mermaid
graph TB
    Model["ModelProto<br/>Top-level model container<br/>.ir_version<br/>.opset_import<br/>.graph<br/>.functions"]
    Graph["GraphProto<br/>Computation graph<br/>.node<br/>.input<br/>.output<br/>.initializer"]
    Node["NodeProto<br/>Operator instance<br/>.op_type<br/>.input<br/>.output<br/>.attribute"]
    Tensor["TensorProto<br/>Multi-dimensional array<br/>.data_type<br/>.dims<br/>.raw_data"]
    ValueInfo["ValueInfoProto<br/>Type and shape info<br/>.name<br/>.type"]
    TypeProto["TypeProto<br/>Type specification<br/>.tensor_type<br/>.sequence_type"]
    Attribute["AttributeProto<br/>Node parameter<br/>.name<br/>.type<br/>.f, .i, .s, .t, .g"]
    Function["FunctionProto<br/>Function definition<br/>.name<br/>.domain<br/>.node"]
    
    Model --> Graph
    Model --> Function
    Graph --> Node
    Graph --> Tensor
    Graph --> ValueInfo
    Node --> Attribute
    ValueInfo --> TypeProto
    Attribute --> Tensor
    Attribute --> Graph
    Function --> Node
```

Sources: [onnx/__init__.py:35-73]()

## Python-C++ Integration and Model I/O

Python model I/O utilizes format auto-detection based on file extensions via `onnx.serialization` registry components [onnx/__init__.py:185-208](), [onnx/serialization.py:30-190]().

| Format | Extension | Description | Use Case |
|--------|-----------|-------------|----------|
| `protobuf` | `.onnx`, `.pb` | Binary Protocol Buffer format | Default, most efficient [onnx/serialization.py:94-98]() |
| `textproto` | `.onnx.txt`, `.pbtxt` | Text Protocol Buffer format | Human-readable debugging [onnx/serialization.py:129-133]() |
| `json` | `.onnx.json` | JSON representation | Web/JavaScript integration [onnx/serialization.py:150-154]() |
| `onnxtxt` | `.onnxtxt` | ONNX custom text format | Compact human-readable format [onnx/serialization.py:173-177]() |

Sources: [onnx/__init__.py:185-234](), [onnx/serialization.py:30-190]()

## Constants and Versioning

The Python API exposes essential constants for IR versions and opset compatibility tables [onnx/__init__.py:8-73](), [onnx/helper.py:44-133]().

- `onnx.IR_VERSION`: Current integer IR version [onnx/__init__.py:95]()
- `onnx.ONNX_ML`: Boolean flag indicating inclusion of ML operators [onnx/__init__.py:82]()
- `onnx.helper.VERSION_TABLE`: Maps release versions to minimum IR and domain opset versions [onnx/helper.py:44-81]()

Sources: [onnx/__init__.py:8-73](), [onnx/helper.py:44-133]()

## Common Usage Patterns

### Loading and Validating a Model
```python
import onnx

model = onnx.load_model("model.onnx")
onnx.checker.check_model(model)
model = onnx.shape_inference.infer_shapes(model)
```
Sources: [docs/PythonAPIOverview.md:11-39](), [onnx/checker.py:120-169]()

### Working with Tensors and NumPy
```python
import numpy as np
import onnx
from onnx import numpy_helper

np_array = np.array([[1, 2], [3, 4]], dtype=np.float32)
tensor = numpy_helper.from_array(np_array, name="my_tensor")
recovered_array = numpy_helper.to_array(tensor)
```
Sources: [docs/PythonAPIOverview.md:76-122]()

Sources: [docs/PythonAPIOverview.md:1-218]()

---

