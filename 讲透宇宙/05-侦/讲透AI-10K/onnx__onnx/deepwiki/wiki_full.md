# Page: Introduction to ONNX

# Introduction to ONNX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE-MANAGEMENT.md](RELEASE-MANAGEMENT.md)
- [ROADMAP.md](ROADMAP.md)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/Broadcasting.md](docs/Broadcasting.md)
- [docs/DefineDifferentiability.md](docs/DefineDifferentiability.md)
- [docs/OnnxReleases.md](docs/OnnxReleases.md)
- [docs/Versioning.md](docs/Versioning.md)
- [docs/docsgen/source/intro/concepts.md](docs/docsgen/source/intro/concepts.md)
- [docs/docsgen/source/intro/converters.md](docs/docsgen/source/intro/converters.md)
- [docs/docsgen/source/intro/python.md](docs/docsgen/source/intro/python.md)
- [onnx/reference/ops/aionnxml/op_tree_ensemble_helper.py](onnx/reference/ops/aionnxml/op_tree_ensemble_helper.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Open Neural Network Exchange (ONNX), its purpose as an open standard for neural network model representation, and the overarching structure of the `onnx/onnx` repository. ONNX defines an open format for AI models, spanning both deep learning and traditional machine learning, to empower developers to choose the right tools as projects evolve [README.md:18-20]().

This page acts as a parent overview. For specific details, refer to the child pages:
- [Getting Started with ONNX](#1.1)
- [Core Concepts and Terminology](#1.2)
- [Community and Governance](#1.3)

Sources: [README.md:18-20](), [README.md:25-50]()

## What is ONNX?

ONNX is an open ecosystem that establishes a common language for machine learning frameworks [README.md:18-20](), [docs/docsgen/source/intro/concepts.md:27-38](). By providing an extensible computation graph model [README.md:18-20](), standard data types [README.md:18-20](), and built-in operator definitions [README.md:18-20](), ONNX enables models trained in frameworks like PyTorch or TensorFlow to be exported and executed efficiently across diverse inference runtimes (such as ONNX Runtime or TensorRT) [README.md:18-22]().

The repository organizes its core logic into Protocol Buffer definitions (`onnx/onnx.in.proto`), a C++ schema registry and operator definition system (`onnx/defs/`), a Python API (`onnx/helper.py`, `onnx/checker.py`), and a comprehensive backend test suite (`onnx/backend/`).

Sources: [README.md:18-22](), [docs/docsgen/source/intro/concepts.md:27-38]()

## Sub-Topics and Child Pages

### 1.1 Getting Started with ONNX

For installation instructions, basic usage examples, and first steps for users and developers, see [Getting Started with ONNX](#1.1). This covers installing the Python package via PyPI (`pip install onnx` or `pip install onnx[reference]`) [README.md:86-88](), executing basic linear regression graph construction [docs/docsgen/source/intro/python.md:26-103](), and validating models.

Sources: [README.md:86-88](), [docs/docsgen/source/intro/python.md:26-103]()

### 1.2 Core Concepts and Terminology

For detailed explanations of fundamental ONNX concepts—including models (`ModelProto`), computation graphs (`GraphProto`), operator nodes (`NodeProto`), multi-dimensional arrays (`TensorProto`), operators, opset versions, and domains (`ai.onnx`, `ai.onnx.ml`)—see [Core Concepts and Terminology](#1.2). These elements define the intermediate representation (IR) specification [docs/IR.md:1-50]() and versioning rules [docs/Versioning.md:1-50]().

Sources: [docs/IR.md:1-50](), [docs/Versioning.md:1-50](), [docs/docsgen/source/intro/concepts.md:40-158]()

### 1.3 Community and Governance

For documentation on the ONNX community structure, including Special Interest Groups (SIGs), working groups, steering committee schedules, repository contribution guidelines, `CODEOWNERS`, and licensing/relicensing history, see [Community and Governance](#1.3). The project operates under open governance with community-driven roadmap planning [README.md:46-60](), [ROADMAP.md:7-40]().

Sources: [README.md:46-60](), [ROADMAP.md:7-40]()

## System Architecture and Code Mapping

The following diagrams bridge natural language system concepts to specific code entities within the repository.

### Diagram: System Concepts to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Schema["ProtocolBufferSchema"]
        NL_Registry["OperatorRegistry"]
        NL_PythonAPI["PythonModelBuilder"]
        NL_Validation["ModelValidator"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Proto["onnx/onnx.in.proto"]
        CE_Schema["onnx/defs/schema.h"]
        CE_Helper["onnx/helper.py"]
        CE_Checker["onnx/checker.py"]
    end
    
    NL_Schema --> CE_Proto
    NL_Registry --> CE_Schema
    NL_PythonAPI --> CE_Helper
    NL_Validation --> CE_Checker
```

Sources: [onnx/onnx.in.proto:1-30](), [onnx/defs/schema.h:1-30](), [onnx/helper.py:1-50](), [onnx/checker.py:1-30]()

### Diagram: Model Authoring and Serialization Workflow

```mermaid
graph LR
    subgraph "ModelAuthoring"
        UserScript["UserScript"] --> MakeModel["onnx.helper.make_model"]
    end
    
    subgraph "ValidationAndSerialization"
        MakeModel --> CheckModel["onnx.checker.check_model"]
        CheckModel --> SaveModel["onnx.save_model"]
    end
    
    subgraph "CodeEntities"
        MakeModel -.-> PyHelper["onnx/helper.py"]
        CheckModel -.-> CppChecker["onnx/checker.cc"]
        SaveModel -.-> ProtoDef["onnx/onnx.proto"]
    end
```

Sources: [onnx/helper.py:135-250](), [onnx/checker.cc:1-60](), [onnx/checker.py:1-40](), [onnx/onnx.proto:1-50]()

---

# Page: Getting Started with ONNX

# Getting Started with ONNX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [RELEASE-MANAGEMENT.md](RELEASE-MANAGEMENT.md)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/OnnxReleases.md](docs/OnnxReleases.md)
- [docs/Versioning.md](docs/Versioning.md)

</details>



## Purpose and Scope

This guide provides a technical introduction to installing ONNX and creating, validating, and serializing ONNX models programmatically using the Python API and underlying C++ extension modules.

For deeper understanding of ONNX's core concepts, see [Core Concepts and Terminology](#1.2). For comprehensive Python API documentation, see [Python API](#4).

---

## Installation

### Installing from PyPI

The standard distribution method for ONNX is via pre-built binary wheels on PyPI. ONNX provides `abi3`-compatible wheels for Python 3.12+, allowing a single binary wheel to run across multiple Python versions using the Python Limited API [README.md:94-97]().

```bash
pip install onnx
# or with reference implementation dependencies for testing
pip install onnx[reference]
```

Weekly development builds are published under a separate package name to enable early testing of `main` branch changes without disrupting stable environments [RELEASE-MANAGEMENT.md:120-133]():

```bash
pip install onnx-weekly
```

**Sources:** [README.md:79-90](), [RELEASE-MANAGEMENT.md:120-133]()

### Building from Source and Development Environments

For local development or custom C++ integration, ONNX can be built from source using CMake and `setup.py` [INSTALL.md:62-67](). 

When building from source, a C++17 or higher compiler is required [INSTALL.md:66](). Protobuf is a mandatory dependency; if an external Protobuf installation is not provided, ONNX downloads and builds the pinned version recorded in `sbom.cdx.json` (currently `v31.1` for C++ / `6.31.1` for Python) [INSTALL.md:68-70]().

Using the cross-platform [Pixi package manager](https://prefix.dev/), developers can set up a reproducible conda-forge environment [INSTALL.md:39-42]() and build the package editably [INSTALL.md:43-47]():

```bash
pixi run install
```

#### Build Configuration Flags

| CMake Variable | Default | Description |
|----------------|---------|-------------|
| `ONNX_ML` | `1` | Enable `ai.onnx.ml` domain operators (traditional machine learning) [CLAUDE.md:83-84]() |
| `ONNX_NAMESPACE` | `"onnx"` | C++ namespace for generated ONNX symbols |
| `ONNX_BUILD_TESTS` | `0` | Build C++ test suite (`onnx_gtests`) [CLAUDE.md:30]() |
| `ONNX_USE_LITE_PROTO` | `0` | Use `protobuf-lite` instead of the full Protocol Buffers library [INSTALL.md:95]() |

**Sources:** [INSTALL.md:39-166](), [CLAUDE.md:26-35]()

#### Build Process Architecture (Natural Language to Code Entity Space)

```mermaid
flowchart TB
    subgraph "Source Space"
        PROTO_IN["onnx/onnx.in.proto<br/>onnx/onnx-ml.in.proto"]
        CPP_SRC["C++ Source Files<br/>onnx/defs/*.cc<br/>onnx/common/*.cc"]
        PY_SRC["Python Source Files<br/>onnx/*.py"]
    end
    
    subgraph "Build System Space"
        SETUP["setup.py<br/>CmakeBuild.run()"]
        CMAKE["CMakeLists.txt<br/>CMake build orchestrator"]
        GEN_PROTO["onnx/gen_proto.py<br/>Conditional Proto Generation"]
    end
    
    subgraph "Artifact Space"
        PROTO_FILES["Generated .proto Files<br/>onnx.proto"]
        PROTO_CC["Protobuf C++ Bindings<br/>onnx.pb.h / onnx.pb.cc"]
        PROTO_PY["Protobuf Python Bindings<br/>onnx_pb2.py"]
    end
    
    subgraph "Compiled Extension Space"
        LIB_ONNX["libonnx<br/>Core C++ Library"]
        PY_EXT["onnx_cpp2py_export<br/>nanobind C++/Python Extension Module"]
    end
    
    SETUP --> CMAKE
    CMAKE --> GEN_PROTO
    PROTO_IN --> GEN_PROTO
    GEN_PROTO --> PROTO_FILES
    PROTO_FILES --> |"protoc --cpp_out"| PROTO_CC
    PROTO_FILES --> |"protoc --python_out"| PROTO_PY
    
    PROTO_CC --> LIB_ONNX
    CPP_SRC --> LIB_ONNX
    LIB_ONNX --> |"nanobind_add_module"| PY_EXT
    
    PY_SRC --> PY_EXT
```

**Sources:** [INSTALL.md:62-166](), [CLAUDE.md:75-85]()

---

## Your First ONNX Model

### Model Construction Workflow

Constructing an ONNX model programmatically involves building protobuf message structures via `onnx.helper`, validating them against operator schemas via `onnx.checker`, and serializing them to disk via `onnx.save_model`.

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        MAKE_NODE["onnx.helper.make_node()"]
        MAKE_TENSOR["onnx.helper.make_tensor()"]
        MAKE_GRAPH["onnx.helper.make_graph()"]
        MAKE_MODEL["onnx.helper.make_model()"]
        CHECKER["onnx.checker.check_model()"]
        SERIALIZE["onnx.save_model()"]
    end
    
    subgraph "Protobuf Message Space"
        NODE_PROTO["NodeProto"]
        TENSOR_PROTO["TensorProto"]
        GRAPH_PROTO["GraphProto"]
        MODEL_PROTO["ModelProto"]
    end
    
    MAKE_NODE --> NODE_PROTO
    MAKE_TENSOR --> TENSOR_PROTO
    NODE_PROTO --> MAKE_GRAPH
    TENSOR_PROTO --> MAKE_GRAPH
    MAKE_GRAPH --> GRAPH_PROTO
    GRAPH_PROTO --> MAKE_MODEL
    MAKE_MODEL --> MODEL_PROTO
    MODEL_PROTO --> CHECKER
    MODEL_PROTO --> SERIALIZE
```

**Sources:** [onnx/helper.py:1-1150](), [onnx/checker.py:1-171]()

### Creating a Simple Linear Model Example

```python
import onnx
from onnx import helper, TensorProto

# Step 1: Create operator node
add_node = helper.make_node(
    'Add',              # op_type
    ['X', 'Y'],         # inputs
    ['Z'],              # outputs
    name='my_add'
)

# Step 2: Create computation graph
graph = helper.make_graph(
    nodes=[add_node],
    name='simple_add',
    inputs=[
        helper.make_tensor_value_info('X', TensorProto.FLOAT, [2, 3]),
        helper.make_tensor_value_info('Y', TensorProto.FLOAT, [2, 3])
    ],
    outputs=[
        helper.make_tensor_value_info('Z', TensorProto.FLOAT, [2, 3])
    ]
)

# Step 3: Create top-level model container
model = helper.make_model(graph, producer_name='my_producer')

# Step 4: Validate model against operator schemas
onnx.checker.check_model(model)

# Step 5: Serialize model to disk
onnx.save(model, 'simple_add.onnx')
```

**Sources:** [onnx/helper.py:135-329](), [onnx/checker.py:87-118]()

---

## Working with Models and Tensors

### Converting Between NumPy and ONNX Tensors

The `onnx.numpy_helper` module bridges NumPy arrays and ONNX `TensorProto` representations [onnx/numpy_helper.py:1-588]():

```python
import numpy as np
from onnx import numpy_helper

np_array = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
# Convert NumPy array to ONNX TensorProto
tensor_proto = numpy_helper.from_array(np_array, name='weight_tensor')

# Convert ONNX TensorProto back to NumPy array
recovered_array = numpy_helper.to_array(tensor_proto)
```

**Sources:** [onnx/numpy_helper.py:172-362]()

### Model Validation and Serialization

Validation is performed by `onnx.checker.check_model()`, which invokes the underlying C++ validation engine (`onnx_cpp2py_export`) to verify topological sorting, single static assignment (SSA) constraints, and operator type correctness [onnx/checker.py:87-118](), [CLAUDE.md:81]().

```python
import onnx

# Load model from disk
model = onnx.load_model('simple_add.onnx')

# Perform rigorous validation including shape inference check
onnx.checker.check_model(model, full_check=True)
```

For models exceeding the 2GB Protocol Buffer serialization limit, tensors can be stored as external data files using `onnx.save_model` with `save_as_external_data=True` [onnx/external_data_helper.py:84-184]().

**Sources:** [onnx/checker.py:87-118](), [onnx/external_data_helper.py:84-184]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Broadcasting.md](docs/Broadcasting.md)
- [docs/DefineDifferentiability.md](docs/DefineDifferentiability.md)
- [docs/IR.md](docs/IR.md)
- [docs/docsgen/source/intro/concepts.md](docs/docsgen/source/intro/concepts.md)
- [docs/docsgen/source/intro/converters.md](docs/docsgen/source/intro/converters.md)
- [docs/docsgen/source/intro/python.md](docs/docsgen/source/intro/python.md)
- [onnx/defs/data_type_utils.cc](onnx/defs/data_type_utils.cc)
- [onnx/defs/data_type_utils.h](onnx/defs/data_type_utils.h)
- [onnx/onnx-ml.proto](onnx/onnx-ml.proto)
- [onnx/onnx-ml.proto3](onnx/onnx-ml.proto3)
- [onnx/onnx.in.proto](onnx/onnx.in.proto)
- [onnx/onnx.proto](onnx/onnx.proto)
- [onnx/onnx.proto3](onnx/onnx.proto3)
- [onnx/reference/ops/aionnxml/op_tree_ensemble_helper.py](onnx/reference/ops/aionnxml/op_tree_ensemble_helper.py)

</details>



This document explains the fundamental concepts and terminology used in the ONNX framework. It provides an architectural overview of the core components that make up the ONNX Intermediate Representation (IR), its serialization structures, and how these conceptual elements map to concrete code entities in the codebase.

Sources: [docs/IR.md:8-35](), [onnx/onnx.proto:15-23]()

---

## ONNX Intermediate Representation (IR)

The ONNX Intermediate Representation (IR) is the normative specification that defines how models, computation graphs, data types, and built-in operators are represented. The IR is framework-agnostic and hardware-agnostic, allowing models to be converted from frameworks like PyTorch or TensorFlow and deployed onto diverse runtime targets.

### Conceptual to Code Entity Space: IR Components

The following diagram bridges the conceptual ONNX IR components to their concrete Protocol Buffer definitions and C++/Python code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Conceptual Space"]
        Model[""Model Container""]
        Graph[""Computation Graph""]
        Node[""Operator Node""]
        Tensor[""Multi-dimensional Tensor""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ModelProto[""onnx.ModelProto (onnx/onnx.proto)""]
        GraphProto[""onnx.GraphProto (onnx/onnx.proto)""]
        NodeProto[""onnx.NodeProto (onnx/onnx.proto)""]
        TensorProto[""onnx.TensorProto (onnx/onnx.proto)""]
    end

    Model --> ModelProto
    Graph --> GraphProto
    Node --> NodeProto
    Tensor --> TensorProto
```

Sources: [docs/IR.md:25-36](), [onnx/onnx.proto:13-23]()

---

## Model Hierarchy and Protocol Buffer Structures

ONNX models follow a strictly defined hierarchical container structure rooted in `ModelProto`.

```mermaid
classDiagram
    ModelProto *-- GraphProto
    ModelProto *-- "0..*" FunctionProto
    ModelProto *-- "0..*" OperatorSetIdProto
    GraphProto *-- "0..*" NodeProto
    GraphProto *-- "0..*" TensorProto
    GraphProto *-- "0..*" ValueInfoProto
    NodeProto *-- "0..*" AttributeProto
    
    class ModelProto {
        +ir_version: int64
        +producer_name: string
        +graph: GraphProto
        +opset_import: OperatorSetIdProto[]
        +functions: FunctionProto[]
    }
    
    class GraphProto {
        +node: NodeProto[]
        +name: string
        +initializer: TensorProto[]
        +input: ValueInfoProto[]
        +output: ValueInfoProto[]
        +value_info: ValueInfoProto[]
    }
    
    class NodeProto {
        +input: string[]
        +output: string[]
        +name: string
        +op_type: string
        +domain: string
        +attribute: AttributeProto[]
    }
```

### ModelProto (`onnx.ModelProto`)
`ModelProto` serves as the top-level wrapper defining metadata, imported operator sets, and the entry computation graph (`GraphProto`).
- `ir_version`: Integer specifying the ONNX IR specification version [docs/IR.md:79]().
- `opset_import`: List of `OperatorSetIdProto` defining which operator domains and versions the model relies on [docs/IR.md:80]().
- `graph`: The primary `GraphProto` executed by runtimes [docs/IR.md:86]().

### GraphProto (`onnx.GraphProto`)
`GraphProto` contains the nodes, initializers, inputs, and outputs that describe the computational flow.
- `node`: A topologically sorted list of `NodeProto` instances representing operations [docs/IR.md:280]().
- `initializer`: A collection of `TensorProto` objects representing constant weights and parameters [docs/IR.md:230]().
- `input` / `output`: `ValueInfoProto` entries specifying graph boundary signatures [docs/IR.md:235-245]().

Sources: [docs/IR.md:70-91](), [onnx/onnx.proto:438-589]()

---

## Values, Tensors, and the Type System

### Tensors and Data Handling
Tensors are the fundamental data structure in ONNX. A `TensorProto` holds multidimensional arrays with fixed element types.

```mermaid
classDiagram
    TensorProto *-- "0..*" ExternalData
    
    class TensorProto {
        +dims: int64[]
        +data_type: int32
        +raw_data: bytes
        +float_data/int32_data/string_data: typed arrays
        +name: string
        +external_data: StringStringEntryProto[]
    }
    
    class ExternalData {
        +location: string
        +offset: int64
        +length: int64
    }
```

### Type System (`TypeProto` and `DataTypeUtils`)
ONNX supports rich data types beyond basic tensors, including sequences, maps, optional types, and sparse tensors.

```mermaid
graph TD
    subgraph ConceptualTypes ["Type Concepts"]
        Tensor[""Tensor Type""]
        Sequence[""Sequence Type""]
        Map[""Map Type""]
        Optional[""Optional Type""]
    end

    subgraph CodeSpace ["Code Entities"]
        TypeProto[""onnx.TypeProto (onnx/onnx.proto)""]
        DataTypeUtils[""DataTypeUtils (onnx/defs/data_type_utils.h)""]
        ToType[""DataTypeUtils::ToType()""]
    end

    Tensor --> TypeProto
    Sequence --> TypeProto
    Map --> TypeProto
    Optional --> TypeProto
    TypeProto --> DataTypeUtils
    DataTypeUtils --> ToType
```

- `TypeProto`: Protobuf message wrapping specific type variants (`tensor_type`, `sequence_type`, `map_type`, `optional_type`, `sparse_tensor_type`) [onnx/onnx.proto:812-856]().
- `DataTypeUtils`: Utility class in `onnx/defs/data_type_utils.h` providing string-to-type mappings and helper validation methods [onnx/defs/data_type_utils.h:37-68]().

Sources: [docs/IR.md:388-426](), [onnx/onnx.proto:596-764](), [onnx/defs/data_type_utils.h:1-72]()

---

## Operators, Domains, and Opsets

### Operators and Attributes
Computation in ONNX is driven by **Operators**. Each operator is uniquely identified by its `op_type` (e.g., `MatMul`, `Conv`) and a **domain**.
- **Domains**: Namespaces grouping related operators. The standard neural network operator domain is `ai.onnx` [docs/concepts.md:145](). Classical machine learning algorithms reside in the `ai.onnx.ml` domain [docs/concepts.md:150]().
- **Opets**: Operator sets define versioned snapshots of operator schemas. Models import opsets via `OperatorSetIdProto`, ensuring backward compatibility and deterministic execution behavior across runtimes [docs/IR.md:57-60]().
- **Attributes**: Static configuration parameters embedded in `NodeProto` via `AttributeProto` (e.g., strides, padding, transpose flags) [docs/concepts.md:86-89]().

Sources: [docs/IR.md:49-61](), [docs/concepts.md:131-158](), [onnx/onnx.proto:126-189]()

---

## Functions and Operator Composition

Starting with IR Version 8, models can define local functions via `FunctionProto`. Functions allow complex operators to be expressed as composite subgraphs composed of primitive operators.

- **FunctionProto**: Contains a signature (inputs, outputs, attributes) and a local `GraphProto` body [docs/IR.md:178-222](). Runtimes may execute the function via its body subgraph or inline it during optimization passes [docs/IR.md:35]().

Sources: [docs/IR.md:35,178-222](), [onnx/onnx.proto:190-206]()

---

## Versioning and Namespaces

### Versioning Dimensions
ONNX versions four distinct layers of the specification:
1. **IR Version**: The syntax and structural version of the `.proto` definitions (`onnx.Version` enum in `onnx/onnx.proto`) [onnx/onnx.proto:50-130]().
2. **Operator Set Version**: The version number associated with an operator domain (`ai.onnx`, `ai.onnx.ml`) [docs/IR.md:57-60]().
3. **Model Version**: User-defined integer version assigned to a specific model instance [docs/IR.md:84]().
4. **Operator Since Version**: The minimum operator set version in which an individual operator schema was introduced [docs/IR.md:51]().

### Namespaces
Names within an ONNX graph are partitioned into distinct lexical namespaces where identifiers must be unique:
- **Value Namespace**: Graph inputs, outputs, initializers, and intermediate value names [docs/IR.md:262-276]().
- **Node Namespace**: Optional names assigned to graph nodes [docs/IR.md:262-276]().
- **Attribute Namespace**: Attribute names scoped to a specific node [docs/IR.md:262-276]().

Sources: [docs/IR.md:49-61,262-276](), [onnx/onnx.proto:50-130]()

---

# Page: Community and Governance

# Community and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lycheeignore](.lycheeignore)
- [CODEOWNERS](CODEOWNERS)
- [LICENSE](LICENSE)
- [community/logo_request.md](community/logo_request.md)
- [community/readme.md](community/readme.md)
- [community/repo_guidelines.md](community/repo_guidelines.md)
- [community/sc-election-guidelines.md](community/sc-election-guidelines.md)
- [community/sigs.md](community/sigs.md)
- [community/working-groups.md](community/working-groups.md)
- [docs/Relicensing.md](docs/Relicensing.md)

</details>



## Purpose and Scope

The purpose of this document is to comprehensively detail the ONNX project's community structure, governance model, election procedures, repository management rules, code ownership mapping, and licensing history. ONNX employs an open governance model inspired by successful open-source projects like Kubernetes to ensure transparent, merit-based, and rapid technical decision-making across industry participants.

Sources: `community/readme.md:7-26`()

---

## Community Structure and Roles

The ONNX community establishes clear tiers of participation, governance bodies, and institutional memberships to balance contributions from individual developers and corporate member organizations.

### Community Roles

* **Members**: Individuals interested in or participating in the ONNX community. Members can engage via public communication channels (GitHub, Slack, Stack Overflow) and must adhere to the Code of Conduct without specific maintenance responsibilities. [community/readme.md:27-30]()
* **Contributors**: Active members who author/review PRs, file/comment on issues, or contribute to discussions. A member becomes a Contributor by being sponsored by two existing Approvers from different companies. Inactivity for 12 consecutive months removes Contributor status. [community/readme.md:32-41]()
* **Approvers**: Experienced Contributors responsible for reviewing contributions for technical quality, compatibility, performance, and cross-cutting system interactions. Approvers must be active Contributors for at least 3 months and be sponsored by a SIG chair. [community/readme.md:43-45]()
* **Member Companies**: Organizations supporting ONNX through employee participation, hosting workshops, or shipping compatible products. Member companies participate via their employed Contributors. [community/readme.md:47-55]()

Sources: `community/readme.md:27-58`()

### GitHub Organization Seat Policy

Because GitHub organization membership seats are a finite resource, ONNX manages seats dynamically through SIG-associated teams rather than individual grants [community/readme.md:59-65]():
* Members are assigned to GitHub Teams corresponding to their sponsoring SIG (e.g., `sig-architecture-infra`) [community/readme.md:65]().
* **Removal Triggers**: Seats are revoked due to 12 consecutive months of inactivity (audited by SIG Architecture & Infra chairs), explicit resignation, Code of Conduct violations, or capacity fallback procedures [community/readme.md:69-74]().

Sources: `community/readme.md:59-75`()

### Governance Bodies: SIGs and Working Groups

* **Special Interest Groups (SIGs)**: Persistent groups responsible for specific technical domains (e.g., operators, architecture, infrastructure). SIGs maintain open proceedings, manage repositories, and review code [community/sigs.md:7-10]().
* **Working Groups (WGs)**: Temporary cross-functional groups formed to address specific deliverables across SIG boundaries, disbanding upon goal completion [community/working-groups.md:7-9]().

Sources: `community/sigs.md:7-19]`, `community/working-groups.md:7-30`()

```mermaid
graph TD
    SC["Steering Committee\n@onnx/steering-committee"] --> SIGOp["SIG Operators\n@onnx/sig-operators-approvers"]
    SC --> SIGArch["SIG Architecture & Infra\n@onnx/sig-archinfra-approvers"]
    SIGOp --> OpDefs["Operator Definitions\n/onnx/defs"]
    SIGOp --> OpInference["Shape Inference\n/onnx/shape_inference"]
    SIGArch --> Parser["Parser / Printer\n/onnx/defs/parser.*"]
    
    subgraph "Governance Space"
        SC
        SIGOp
        SIGArch
    end

    subgraph "Code Entity Space"
        OpDefs
        OpInference
        Parser
    end
```
Sources: `community/readme.md:13]`, `CODEOWNERS:6-11`()

---

## Steering Committee Elections

The ONNX Steering Committee is responsible for setting the project vision and governance processes [community/sc-election-guidelines.md:11](). 

### Election Timeline

Elections occur annually according to a structured spring schedule:

| Schedule | Event |
| :--- | :--- |
| 1st Monday of April | Application for Steering Committee candidates opens [community/sc-election-guidelines.md:24]() |
| 3rd Monday of April | Candidates and applications posted on GitHub [community/sc-election-guidelines.md:25]() |
| 1st Monday of May | Election begins [community/sc-election-guidelines.md:26]() |
| 2nd Monday of May | Election closes, votes counted, and results announced [community/sc-election-guidelines.md:27]() |
| June 1st | New term begins; outgoing members assist during transition [community/sc-election-guidelines.md:28-29]() |

Sources: `community/sc-election-guidelines.md:18-30`()

### Eligibility and Voting Mechanics

* **Candidacy**: Candidates self-nominate and do not strictly need to be prior Contributors [community/sc-election-guidelines.md:34-36]().
* **Voter Eligibility**: Voters must be registered Contributors who submitted their GitHub handle, email, and company affiliation before April 31st [community/sc-election-guidelines.md:38-42]().
* **Voting Algorithm & Rules**: To prevent dominance by single large corporate entities, voting uses a two-tier aggregation approach via the Condorcet ranking method with the Schulze method on the Condorcet Internet Voting Service (`civs.cs.cornell.edu`) [community/sc-election-guidelines.md:52-62](). Individual Contributor votes are first tallied per Member Company, and the resulting company-level preferences are re-tallied [community/sc-election-guidelines.md:59]().

```mermaid
graph TD
    Sub["Contributor Self-Nomination\n(April)"] --> Reg["Voter Registration Check\n(Before April 31)"]
    Reg --> CIVS["Condorcet Voting via CIVS\n(civs.cs.cornell.edu)"]
    CIVS --> Tally1["Individual Vote Tally\n(Schulze Method)"]
    Tally1 --> Tally2["Member Company Roll-Up\n(Company-Level Tally)"]
    Tally2 --> Announce["Results Announcement\n(May 2nd Week)"]
    Announce --> Transition["New Term Commences\n(June 1)"]
```
Sources: `community/sc-election-guidelines.md:24-64`()

---

## Repository Guidelines and CODEOWNERS

Repositories under the ONNX GitHub organization follow strict architectural and licensing guidelines [community/repo_guidelines.md:7-9]().

### Repository Rules
* Must be owned and managed by an ONNX SIG or the Steering Committee [community/repo_guidelines.md:13]().
* Must adopt the ONNX Code of Conduct, DCO bot, and standard licensing (Apache 2.0 for code, CC-BY-4.0 for documentation) [community/repo_guidelines.md:15-18]().
* All `OWNERS` must be active Contributors in good standing [community/repo_guidelines.md:20]().

Sources: `community/repo_guidelines.md:7-21`()

### Code Ownership (`CODEOWNERS`)

The repository maps directory paths directly to GitHub team handles defined in the organizational structure [CODEOWNERS:1-19]():

| Repository Path | Code Owners Team |
| :--- | :--- |
| `*` | `@onnx/sig-archinfra-approvers` [CODEOWNERS:6]() |
| `/community` | `@onnx/steering-committee` [CODEOWNERS:7]() |
| `/onnx/defs` | `@onnx/sig-operators-approvers` [CODEOWNERS:8]() |
| `/onnx/shape_inference` | `@onnx/sig-operators-approvers` [CODEOWNERS:9]() |
| `/onnx/defs/parser.*` & `printer.*` | `@onnx/sig-archinfra-approvers` [CODEOWNERS:10-11]() |
| `/onnx/backend/test` & `/onnx/reference/ops` | `@onnx/sig-operators-approvers` [CODEOWNERS:12-13]() |

Sources: `CODEOWNERS:1-20`()

---

## Licensing and Relicensing History

The ONNX project is distributed under the terms of the Apache License, Version 2.0 (`LICENSE:1-126`()). 

Originally bootstrapped under the MIT license, the project underwent a formal relicensing process to Apache-2.0. Founding corporate contributors—including Intel Corporation, Microsoft Corporation, NVIDIA Corporation, IBM Corporation, and Facebook Inc.—formally agreed to relicense all prior contributions submitted under MIT to Apache-2.0 pursuant to Developer Certificate of Origin (DCO) version 1.1 [docs/Relicensing.md:7-15]().

Sources: `LICENSE:1-126]`, `docs/Relicensing.md:7-16`()

---

# Page: ONNX Model Representation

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

# Page: Protocol Buffer Schema

# Protocol Buffer Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IR.md](docs/IR.md)
- [onnx/defs/data_type_utils.cc](onnx/defs/data_type_utils.cc)
- [onnx/defs/data_type_utils.h](onnx/defs/data_type_utils.h)
- [onnx/onnx-ml.proto](onnx/onnx-ml.proto)
- [onnx/onnx-ml.proto3](onnx/onnx-ml.proto3)
- [onnx/onnx-operators-ml.proto](onnx/onnx-operators-ml.proto)
- [onnx/onnx-operators-ml.proto3](onnx/onnx-operators-ml.proto3)
- [onnx/onnx-operators.in.proto](onnx/onnx-operators.in.proto)
- [onnx/onnx-operators.proto](onnx/onnx-operators.proto)
- [onnx/onnx-operators.proto3](onnx/onnx-operators.proto3)
- [onnx/onnx.in.proto](onnx/onnx.in.proto)
- [onnx/onnx.proto](onnx/onnx.proto)
- [onnx/onnx.proto3](onnx/onnx.proto3)
- [onnx/onnx_pb.h](onnx/onnx_pb.h)

</details>



This page documents the Protocol Buffer (`protobuf`) schema that defines the serialization format of ONNX models. The schema consists of message definitions in `.proto` files specifying how models, graphs, operators, tensors, and other components are serialized to disk. This is distinct from the in-memory IR representation.

Sources: [onnx/onnx.in.proto:1-25](), [docs/IR.md:1-14]()

## Schema Files and Build Process

ONNX maintains compatibility with both proto2 and proto3. The schema is defined in template files processed during the build to generate final `.proto` files:

- **Template File**: [onnx/onnx.in.proto]() (Master template with conditional compilation directives)
- **Generated Proto Files**: [onnx/onnx.proto](), [onnx/onnx.proto3](), [onnx/onnx-ml.proto](), [onnx/onnx-ml.proto3]()

The build process uses [onnx/gen_proto.py]() to process conditional compilation directives (`#if ONNX-ML`, `#else`, `#endif`), substitute package names based on `ONNX_NAMESPACE`, and generate proto2/proto3 and ML variants. The `ONNX_ML` CMake option controls whether ML operators are included [CMakeLists.txt:63-70]().

Sources: [onnx/onnx.in.proto:1-25](), [onnx/gen_proto.py:36-60](), [CMakeLists.txt:63-70]()

### Protobuf Message Hierarchy

Title: "Protobuf Message Containment Hierarchy"
```mermaid
classDiagram
    class ModelProto {
        +int64 ir_version
        +string producer_name
        +string producer_version
        +string domain
        +int64 model_version
        +string doc_string
        +GraphProto graph
        +OperatorSetIdProto[] opset_import
        +StringStringEntryProto[] metadata_props
        +TrainingInfoProto[] training_info
        +FunctionProto[] functions
        +DeviceConfigurationProto[] configuration
    }
    
    class GraphProto {
        +NodeProto[] node
        +string name
        +TensorProto[] initializer
        +string doc_string
        +ValueInfoProto[] input
        +ValueInfoProto[] output
        +ValueInfoProto[] value_info
        +TensorAnnotation[] quantization_annotation
        +SparseTensorProto[] sparse_initializer
        +StringStringEntryProto[] metadata_props
    }
    
    class NodeProto {
        +string[] input
        +string[] output
        +string name
        +string op_type
        +AttributeProto[] attribute
        +string doc_string
        +string domain
        +string overload
        +StringStringEntryProto[] metadata_props
        +NodeDeviceConfigurationProto[] device_configurations
    }
    
    class AttributeProto {
        +string name
        +string ref_attr_name
        +string doc_string
        +AttributeType type
        +float f
        +int64 i
        +bytes s
        +TensorProto t
        +GraphProto g
        +SparseTensorProto sparse_tensor
        +TypeProto tp
        +float[] floats
        +int64[] ints
        +bytes[] strings
        +TensorProto[] tensors
        +GraphProto[] graphs
        +SparseTensorProto[] sparse_tensors
        +TypeProto[] type_protos
    }
    
    class TensorProto {
        +int64[] dims
        +int32 data_type
        +Segment segment
        +float[] float_data
        +int32[] int32_data
        +bytes[] string_data
        +int64[] int64_data
        +string name
        +bytes raw_data
        +double[] double_data
        +uint64[] uint64_data
        +string doc_string
        +StringStringEntryProto[] external_data
        +DataLocation data_location
        +StringStringEntryProto[] metadata_props
    }
    
    class ValueInfoProto {
        +string name
        +TypeProto type
        +string doc_string
        +StringStringEntryProto[] metadata_props
    }
    
    class TypeProto {
        +Tensor tensor_type
        +Sequence sequence_type
        +Map map_type
        +Opaque opaque_type
        +SparseTensor sparse_tensor_type
        +Optional optional_type
    }
    
    class FunctionProto {
        +string name
        +string[] input
        +string[] output
        +string[] attribute
        +NodeProto[] node
        +string doc_string
        +OperatorSetIdProto[] opset_import
        +string domain
        +AttributeProto[] attribute_proto
        +string overload
        +ValueInfoProto[] value_info
        +StringStringEntryProto[] metadata_props
    }
    
    ModelProto --* GraphProto : "graph"
    ModelProto --* FunctionProto : "functions"
    ModelProto --* TrainingInfoProto : "training_info"
    GraphProto --* NodeProto : "node"
    GraphProto --* TensorProto : "initializer"
    GraphProto --* ValueInfoProto : "input_output"
    NodeProto --* AttributeProto : "attribute"
    AttributeProto --* TensorProto : "t_tensors"
    AttributeProto --* GraphProto : "g_graphs"
    ValueInfoProto --* TypeProto : "type"
    FunctionProto --* NodeProto : "node"
```
Sources: [onnx/onnx.proto:446-523](), [onnx/onnx.proto:561-599](), [onnx/onnx.proto:220-246](), [onnx/onnx.proto:134-198](), [onnx/onnx.proto:604-786](), [onnx/onnx.proto:201-212](), [onnx/onnx.proto:834-922](), [onnx/onnx.proto:924-1011]()

## Core Message Types

### ModelProto

`ModelProto` is the top-level container defined in [onnx/onnx.proto]() (lines 446-523) for an ONNX model, holding metadata and computational graphs.
- `ir_version`: `int64` (field 1) - ONNX IR version.
- `opset_import`: `repeated OperatorSetIdProto` (field 8) - Imported operator sets.
- `graph`: `GraphProto` (field 7) - Main computational graph.
- `functions`: `repeated FunctionProto` (field 25) - Model-local functions (IR version >= 8).

Sources: [onnx/onnx.proto:446-523]()

### GraphProto

`GraphProto` defines a computational DAG of nodes [onnx/onnx.proto:561-599]().
- `node`: `repeated NodeProto` (field 1) - Topological ordered nodes.
- `initializer`: `repeated TensorProto` (field 5) - Tensor constants.
- `input`/`output`: `repeated ValueInfoProto` (fields 11, 12).

Sources: [onnx/onnx.proto:561-599]()

### NodeProto

`NodeProto` represents a single computational node [onnx/onnx.proto:220-246]().
- `input`/`output`: `repeated string` (fields 1, 2) - Value names.
- `op_type` and `domain`: (fields 4, 7) - Operator type and namespace.
- `attribute`: `repeated AttributeProto` (field 5).

Sources: [onnx/onnx.proto:220-246]()

### AttributeProto

`AttributeProto` represents named attributes enforcing union semantics [onnx/onnx.proto:134-198](). Exactly one value field must be set, matching `type`.

Sources: [onnx/onnx.proto:134-198]()

### TensorProto

`TensorProto` represents multi-dimensional arrays supporting inline data or external storage [onnx/onnx.proto:604-786](). Sub-byte types (UINT4, INT4, UINT2, INT2, FLOAT4) pack multiple elements per byte.

Sources: [onnx/onnx.proto:604-786](), [onnx/defs/data_type_utils.cc:1-50]()

### ValueInfoProto

`ValueInfoProto` defines value names and `TypeProto` structures [onnx/onnx.proto:201-212]().

Sources: [onnx/onnx.proto:201-212]()

## Type System and Data Types

Title: "Type System Hierarchy"
```mermaid
graph TB
    TypeProto["TypeProto"]
    TensorType["TypeProto.Tensor"]
    SequenceType["TypeProto.Sequence"]
    MapType["TypeProto.Map"]
    OptionalType["TypeProto.Optional"]
    SparseTensorType["TypeProto.SparseTensor"]
    OpaqueType["TypeProto.Opaque"]
    TensorShape["TensorShapeProto"]
    Dimension["Dimension"]

    TypeProto --> TensorType
    TypeProto --> SequenceType
    TypeProto --> MapType
    TypeProto --> OptionalType
    TypeProto --> SparseTensorType
    TypeProto --> OpaqueType
    TensorType --> TensorShape
    SparseTensorType --> TensorShape
    TensorShape --> Dimension
```
Sources: [onnx/onnx.proto:834-922](), [onnx/onnx.proto:815-829]()

`TypeProto` is a union type defined in [onnx/onnx.proto:834-922]() supporting tensors, sequences, maps, optional types, sparse tensors, and opaque types (managed via `DataTypeUtils` in [onnx/defs/data_type_utils.cc:78-155]()).

Sources: [onnx/onnx.proto:834-922](), [onnx/defs/data_type_utils.cc:78-155]()

## Additional Message Types

- `FunctionProto`: Defines model-local functions [onnx/onnx.proto:924-1011]().
- `TrainingInfoProto`: Stores training initialization and step graphs [onnx/onnx.proto:341-438]().
- `OperatorSetIdProto`: Specifies domain and version [onnx/onnx.proto:1013-1024]().
- `SparseTensorProto`: Efficient sparse tensor storage [onnx/onnx.proto:789-810]().

Sources: [onnx/onnx.proto:924-1011](), [onnx/onnx.proto:341-438](), [onnx/onnx.proto:1013-1024](), [onnx/onnx.proto:789-810]()

## Schema Generation Pipeline and Code Integration

Title: "Schema Generation Pipeline Code Integration"
```mermaid
graph TB
    subgraph "CodeEntitySpaceTemplateScripts"
        Template["onnx/onnx.in.proto"]
        GenScript["onnx/gen_proto.py"]
        CMakeConf["CMakeLists.txt"]
    end
    
    subgraph "CodeEntitySpaceGeneratedProtos"
        Proto2["onnx/onnx.proto"]
        Proto3["onnx/onnx.proto3"]
        MLProto2["onnx/onnx-ml.proto"]
        MLProto3["onnx/onnx-ml.proto3"]
    end
    
    subgraph "CodeEntitySpaceCompilationExport"
        Protoc["protoc Compiler"]
        CppHeader["onnx.pb.h / onnx-ml.pb.h"]
        PyModule["onnx_pb2.py / onnx_ml_pb2.py"]
    end

    Template -->|"processed by GenScript"| GenScript
    CMakeConf -->|"invokes via RELATIVE_PROTOBUF_GENERATE_CPP"| GenScript
    GenScript --> Proto2
    GenScript --> Proto3
    GenScript --> MLProto2
    GenScript --> MLProto3
    Proto2 --> Protoc
    MLProto2 --> Protoc
    Protoc --> CppHeader
    Protoc --> PyModule
```
Sources: [onnx/onnx.in.proto:1-25](), [onnx/gen_proto.py:36-60](), [CMakeLists.txt:304-395]()

The schema generation pipeline links [onnx/onnx.in.proto]() through [onnx/gen_proto.py]() and CMake directives in [CMakeLists.txt:304-395]() to produce C++ and Python protobuf classes (`onnx.pb.h` via [onnx/onnx_pb.h](), `onnx_pb2.py`).

Sources: [onnx/onnx.in.proto:1-25](), [onnx/gen_proto.py:36-60](), [CMakeLists.txt:304-395](), [onnx/onnx_pb.h:1-56]()

---

# Page: In-Memory IR (Intermediate Representation)

# In-Memory IR (Intermediate Representation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [onnx/common/array_ref.h](onnx/common/array_ref.h)
- [onnx/common/assertions.cc](onnx/common/assertions.cc)
- [onnx/common/assertions.h](onnx/common/assertions.h)
- [onnx/common/common.h](onnx/common/common.h)
- [onnx/common/graph_node_list.h](onnx/common/graph_node_list.h)
- [onnx/common/interned_strings.cc](onnx/common/interned_strings.cc)
- [onnx/common/interned_strings.h](onnx/common/interned_strings.h)
- [onnx/common/ir.h](onnx/common/ir.h)
- [onnx/common/ir_pb_converter.cc](onnx/common/ir_pb_converter.cc)
- [onnx/common/ir_pb_converter.h](onnx/common/ir_pb_converter.h)
- [onnx/common/tensor.h](onnx/common/tensor.h)

</details>



> **Note**: This page is marked as EXPERIMENTAL in the source code. The APIs described here are subject to change.

ONNX provides an in-memory C++ representation for programmatic manipulation of models, defined primarily in `onnx/common/ir.h` [onnx/common/ir.h:1-56](). This in-memory IR differs from the protobuf representation in that it is optimized for graph transformations, analysis, and construction rather than serialization.

The in-memory IR is used internally by:
- ONNX's shape inference system
- ONNX's version converter
- Graph optimization passes
- Custom tools that need to manipulate ONNX models programmatically

Sources: [onnx/common/ir.h:1-56]()

## Purpose and Design Philosophy

The in-memory IR serves several purposes that the protobuf representation does not:

| Aspect | Protobuf (`ModelProto`) | In-Memory IR (`Graph`) |
|--------|-------------------------|------------------------|
| **Primary Use** | Serialization, storage, network transport | Graph manipulation, analysis, construction |
| **String References** | Values referenced by string names | Values are pointer-based objects (`Value*`) |
| **Topological Order** | Implicit via node ordering | Explicitly maintained via intrusive linked list (`next_in_graph`) |
| **Memory Ownership** | Managed by protobuf library | `Graph` owns all nodes and values |
| **Mutation Support** | Inefficient (requires full copy) | Efficient (pointers support in-place updates) |
| **Use Tracking** | Not available | Values track their uses via `use_list` |

Sources: [onnx/common/ir.h:43-56](), [onnx/common/ir.h:421-433]()

## Relationship Between Protobuf and In-Memory IR

To bridge the gap between serialized protobuf schemas and programmatic C++ manipulation, `onnx/common/ir_pb_converter.h` and `onnx/common/ir_pb_converter.cc` provide translation functions.

**Diagram: Code Entity Space vs Natural Language Space - Protobuf Conversion**

```mermaid
graph TB
    subgraph "Natural Language Space: Serialized Storage"
        PB["ONNX Protobuf File (.onnx)"]
    end

    subgraph "Code Entity Space: C++ API Bindings"
        ModelProto["ModelProto<br/>(onnx.proto)"]
        GraphProto["GraphProto<br/>(onnx.proto)"]
        ImportModelProto["ImportModelProto(const ModelProto&)<br/>(ir_pb_converter.h:42)"]
        ExportModelProto["ExportModelProto(ModelProto*, const shared_ptr~Graph~&)<br/>(ir_pb_converter.h:40)"]
        graphProtoToGraph["graphProtoToGraph(const GraphProto&, bool, int64_t)<br/>(ir_pb_converter.cc:20)"]
        Graph["Graph<br/>(ir.h:47)"]
        Tensor["Tensor<br/>(tensor.h:21)"]
    end

    PB --> ModelProto
    ModelProto -->|"ImportModelProto()"| ImportModelProto
    ImportModelProto --> graphProtoToGraph
    graphProtoToGraph --> Graph
    Graph -->|"ExportModelProto()"| ExportModelProto
    ExportModelProto --> ModelProto
    Graph --> Tensor
```

Sources: [onnx/common/ir_pb_converter.h:40-42](), [onnx/common/ir_pb_converter.cc:20-22](), [onnx/common/tensor.h:21-25]()

## Core Classes Overview

The in-memory IR consists of three primary classes defined in `onnx/common/ir.h`: `Graph`, `Node`, and `Value`.

**Diagram: Code Entity Space - Core IR Classes**

```mermaid
classDiagram
    class Graph {
        +all_nodes: unordered_set~Node*~
        +all_values: unordered_set~Value*~
        +output_: Node*
        +input_: Node*
        +initializers_: vector~Tensor~
        +create(NodeKind, size_t) Node*
        +addInput() Value*
        +registerOutput(Value*) size_t
        +nodes() graph_node_list
    }

    class Node {
        +kind_: NodeKind
        +inputs_: vector~Value*~
        +outputs_: vector~Value*~
        +next_in_graph: array~Node*, 2~
        +addInput(Value*) Value*
        +addOutput() Value*
        +insertBefore(Node*) Node*
        +destroy() void
    }

    class Value {
        +node_: Node*
        +offset_: size_t
        +unique_: size_t
        +elem_type_: int32_t
        +sizes_: vector~Dimension~
        +uses_in_current_graph_: use_list
        +replaceAllUsesWith(Value*) void
    }

    Graph "1" --> "*" Node : owns
    Graph "1" --> "*" Value : owns
    Node "1" --> "*" Value : inputs
    Node "1" --> "*" Value : outputs
    Value "*" --> "1" Node : produced by
```

Sources: [onnx/common/ir.h:43-56](), [onnx/common/ir.h:304-401](), [onnx/common/ir.h:403-829](), [onnx/common/ir.h:888-1198]()

## Graph Class: Ownership and Structure

The `Graph` class owns all nodes and values in the computation graph. It uses a simple ownership model where destroying the `Graph` instance invalidates all pointers to nodes and values within it [onnx/common/ir.h:43-47]().

### Key Members and Sentinel Nodes

The `Graph` class maintains internal sentinel nodes to manage graph inputs, outputs, and initializers [onnx/common/ir.h:908-911]():

1. **`input_` (kParam)**: Sentinel representing graph inputs.
2. **`output_` (kReturn)**: Sentinel representing graph outputs and serving as the head of the intrusive node list.
3. **`initializer_node_` (kParam)**: Sentinel representing initializers (for IR >= 4).

**Diagram: Graph Memory Layout and Sentinels**

```mermaid
graph TB
    subgraph "Code Entity Space: Graph Ownership"
        Graph["Graph<br/>(ir.h:47)"]
        all_nodes["all_nodes<br/>(unordered_set~Node*~)"]
        all_values["all_values<br/>(unordered_set~Value*~)"]
        
        input_["input_<br/>(kParam sentinel)"]
        output_["output_<br/>(kReturn sentinel)"]
        initializer_node_["initializer_node_<br/>(kParam sentinel)"]
        
        Node["Node<br/>(ir.h:51)"]
        Value["Value<br/>(ir.h:55)"]
        
        Graph --> all_nodes
        Graph --> all_values
        Graph --> input_
        Graph --> output_
        Graph --> initializer_node_
        
        all_nodes -.-> Node
        all_values -.-> Value
        input_ --> Value
        Node --> Value
    end
```

Sources: [onnx/common/ir.h:43-56](), [onnx/common/ir.h:888-912]()

### Graph Creation and Manipulation Methods

Key methods exposed by `Graph`:

| Method Signature / Name | Purpose |
|-------------------------|---------|
| `create(NodeKind kind, size_t num_outputs)` | Allocates a new `Node` with specified outputs [onnx/common/ir.h:1092-1110]() |
| `appendNode(Node* n)` | Adds node at the end of the topological order [onnx/common/ir.h:1111-1120]() |
| `prependNode(Node* n)` | Adds node at the beginning of topological order [onnx/common/ir.h:1121-1130]() |
| `addInput()` | Creates a new graph input `Value` [onnx/common/ir.h:1131-1140]() |
| `registerOutput(Value* v)` | Registers a `Value` as a graph output [onnx/common/ir.h:1141-1150]() |
| `addInitializer(const Tensor& t)` | Adds a constant initializer tensor [onnx/common/ir.h:1151-1162]() |

Sources: [onnx/common/ir.h:1092-1162]()

## Node Class: Operations and Topological Ordering

The `Node` class represents a single computation node [onnx/common/ir.h:49-51](). It participates in an intrusive doubly-linked list defined in `onnx/common/graph_node_list.h` [onnx/common/graph_node_list.h:18-38]().

### Intrusive Linked List and Topological Invariant

Each `Node` contains a `next_in_graph` array for forward and backward traversal [onnx/common/graph_node_list.h:25-38]():

```cpp
std::array<Node*, 2> next_in_graph{nullptr, nullptr};
// next_in_graph[kNextDirection] (0) points to the next node
// next_in_graph[kPrevDirection] (1) points to the previous node
```

> **Note [Topological invariant]**
> All graph transformations must preserve topological ordering. For instance, calling `addInput(Value* value)` requires that `value` is produced by a node appearing earlier in topological order [onnx/common/ir.h:579-589]().

Sources: [onnx/common/ir.h:421-433](), [onnx/common/graph_node_list.h:18-38]()

### Node Attributes via CRTP

`Node` inherits from `Attributes<Derived>` using CRTP (Curiously Recurring Template Pattern) to provide type-safe attribute access [onnx/common/ir.h:169-173]().

| Attribute Kind | Helper Accessors | Example Usage |
|----------------|------------------|---------------|
| `f`, `fs` | `f_()`, `f()`, `fs_()`, `fs()` | `node->f_(Symbol("alpha"), 0.5)` [onnx/common/ir.h:152-153]() |
| `i`, `is` | `i_()`, `i()`, `is_()`, `is()` | `node->i_(Symbol("axis"), 1)` [onnx/common/ir.h:154-155]() |
| `s`, `ss` | `s_()`, `s()`, `ss_()`, `ss()` | `node->s_(Symbol("mode"), "linear")` [onnx/common/ir.h:156-157]() |
| `t`, `ts` | `t_()`, `t()`, `ts_()`, `ts()` | `node->t_(Symbol("value"), tensor)` [onnx/common/ir.h:158-159]() |
| `g`, `gs` | `g_()`, `g()`, `gs_()`, `gs()` | `node->g_(Symbol("body"), subgraph)` [onnx/common/ir.h:160-161]() |

Sources: [onnx/common/ir.h:169-236](), [onnx/common/ir.h:403-404]()

## Value Class: Edges and Use Tracking

The `Value` class represents a directed edge (tensor or opaque object) between nodes [onnx/common/ir.h:53-55]().

### Use Tracking and Replacement

Each `Value` maintains a list of consumers (`uses_in_current_graph_`) composed of `Use` structures [onnx/common/ir.h:287-291]():

```cpp
struct Use {
  Use(Node* user, size_t offset) : user(user), offset(offset) {}
  Node* user;    // The node consuming the value
  size_t offset; // Index in user's input list
};
```

When `replaceAllUsesWith(Value* newValue)` is called on a `Value`, all consuming nodes are updated in-place via their input indices [onnx/common/ir.h:382-391]().

Sources: [onnx/common/ir.h:287-291](), [onnx/common/ir.h:304-401](), [onnx/common/ir.h:382-391]()

### Dimensions and Tensors

Shape information is stored as `std::vector<Dimension>` within `Value` and data payloads are managed via the `Tensor` struct defined in `onnx/common/tensor.h` [onnx/common/tensor.h:21-43]().

```cpp
struct Dimension final {
  bool is_unknown;
  bool is_int;
  int64_t dim;
  std::string param;
};
```

Sources: [onnx/common/ir.h:70-79](), [onnx/common/tensor.h:21-43]()

## Summary

The in-memory IR provides a robust C++ graph representation via `Graph`, `Node`, and `Value` classes [onnx/common/ir.h:43-55](). Through `ir_pb_converter.cc`, models are seamlessly imported from and exported back to Protobuf `ModelProto` formats [onnx/common/ir_pb_converter.h:40-42]().

Sources: [onnx/common/ir.h:43-56](), [onnx/common/ir_pb_converter.h:40-47]()

---

# Page: Operator Versioning and Domains

# Operator Versioning and Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE-MANAGEMENT.md](RELEASE-MANAGEMENT.md)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/OnnxReleases.md](docs/OnnxReleases.md)
- [docs/Versioning.md](docs/Versioning.md)
- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)

</details>



## Purpose and Scope

This document describes ONNX's operator versioning system and domain organization. It covers how operators evolve across opset versions, how domains partition the operator namespace, and how the `OpSchema` registry manages multiple versions of operators for backward compatibility.

For information about defining new operators and their schemas, see [Adding New Operators](#10.1). For details on the shape inference system that uses these schemas, see [Type and Shape Inference](#3.3).

Sources: [docs/Versioning.md:1-87](), [onnx/defs/schema.h:1-120]()

## Overview

ONNX operators evolve over time through a versioning system that maintains backward compatibility. Each operator:
- Belongs to a **domain** (namespace for operator collections)
- Has a `since_version` indicating when it was introduced or last modified
- Is registered in the `OpSchemaRegistry` with its complete specification
- Can have multiple versions coexisting in the registry

Models specify which operator versions they use through `opset_import` declarations in the `ModelProto`, allowing runtimes to load the correct operator definitions.

Sources: [docs/Versioning.md:67-87](), [onnx/defs/schema.h:147-190]()

## Operator Domains

### Standard Domains

ONNX partitions operators into domains to organize functionality:

```mermaid
graph TB
ModelProto["ModelProto"]
OpsetImports["opset_import (repeated)"]

ModelProto --> OpsetImports

OpsetImports --> AiOnnx["domain: '' (ai.onnx)<br/>version: 26<br/>~170 operators"]
OpsetImports --> AiOnnxML["domain: 'ai.onnx.ml'<br/>version: 5<br/>~20 ML operators"]
OpsetImports --> Training["domain: 'ai.onnx.preview.training'<br/>version: 1<br/>Training operators"]

AiOnnx --> TensorOps["Tensor: Cast, Reshape, Slice"]
AiOnnx --> MathOps["Math: Add, MatMul, Softmax"]
AiOnnx --> NNOps["NN: Conv, BatchNorm, Dropout"]

AiOnnxML --> MLClassifier["LinearClassifier<br/>TreeEnsemble"]
AiOnnxML --> MLPreprocess["Normalizer<br/>LabelEncoder"]

Training --> TrainOps["Adagrad<br/>Adam<br/>Gradient"]
```

Sources: [onnx/defs/schema.h:1-800](), [onnx/defs/__init__.py:27-30](), [docs/Operators.md:11-224]()

### Domain Constants

The domain system is defined through Python and C++ constants:

| Constant | Value | Description |
|----------|-------|-------------|
| `ONNX_DOMAIN` | `""` (empty string) | Default domain for standard operators (`ai.onnx`) |
| `ONNX_ML_DOMAIN` | `"ai.onnx.ml"` | Traditional machine learning operators |
| `AI_ONNX_PREVIEW_TRAINING_DOMAIN` | `"ai.onnx.preview.training"` | Training-specific operators |

The empty string domain is used for backward compatibility and is equivalent to `"ai.onnx"`.

Sources: [onnx/defs/__init__.py:27-30](), [onnx/defs/schema.h:1-50]()

## Opset Versioning System

### Version Structure

Each operator schema has a `since_version` field indicating when it was introduced or last changed. When an operator changes, a new version is registered while old versions remain available:

```mermaid
graph LR
subgraph CastOperatorEvolution ["Cast Operator Evolution"]
Cast1["Cast-1<br/>since_version: 1<br/>Basic types"]
Cast6["Cast-6<br/>since_version: 6<br/>More types"]
Cast9["Cast-9<br/>since_version: 9<br/>String support"]
Cast13["Cast-13<br/>since_version: 13<br/>Bfloat16"]
Cast19["Cast-19<br/>since_version: 19<br/>Float8"]
Cast21["Cast-21<br/>since_version: 21<br/>Additional types"]
Cast25["Cast-25<br/>since_version: 25<br/>Float8e8m0, saturate"]

Cast1 --> Cast6
Cast6 --> Cast9
Cast9 --> Cast13
Cast13 --> Cast19
Cast19 --> Cast21
Cast21 --> Cast25
end
```

Sources: [docs/Versioning.md:67-87](), [onnx/defs/schema.h:147-190]()

### Opset Import Declaration

Models declare which operator versions they use via `OperatorSetIdProto`:

```mermaid
graph TB
ModelProto["ModelProto"]
OpsetImport1["OperatorSetIdProto<br/>domain: ''<br/>version: 18"]
OpsetImport2["OperatorSetIdProto<br/>domain: 'ai.onnx.ml'<br/>version: 3"]

ModelProto -->|opset_import[0]| OpsetImport1
ModelProto -->|opset_import[1]| OpsetImport2

OpsetImport1 --> Schema1["OpSchema: Add-13"]
OpsetImport1 --> Schema2["OpSchema: Cast-13"]
OpsetImport1 --> Schema3["OpSchema: Reshape-14"]

OpsetImport2 --> Schema4["OpSchema: LinearClassifier-1"]
OpsetImport2 --> Schema5["OpSchema: TreeEnsemble-3"]
```

Sources: [onnx/onnx.proto:450-473](), [onnx/helper.py:184-199]()

## OpSchema Registry Architecture

### Schema Registration and Code Entities

The `OpSchema` class defines an operator's interface, and `OpSchemaRegistry` (`OpSchemaRegistry::Instance()`) stores all versions across domains:

```mermaid
graph TB
subgraph RegistrationProcess ["Registration Process (onnx/defs/schema.cc)"]
MacroDef["ONNX_OPERATOR_SET_SCHEMA(Op, Ver, Schema)"]
StaticReg["OpSchemaRegistry::OpSchemaRegisterOnce"]
Registry["OpSchemaRegistry::Instance()"]

MacroDef --> StaticReg
StaticReg -->|RegisterSchema| Registry
end

subgraph StorageArchitecture ["OpSchemaRegistry Storage Structure"]
Registry --> DomainMap["map: domain -> VersionMap"]
DomainMap --> VersionMap1["'': map: version -> SchemaMap"]
DomainMap --> VersionMap2["'ai.onnx.ml': map: version -> SchemaMap"]

VersionMap1 --> SchemaMap["map: op_name -> OpSchema*"]
SchemaMap --> AddSchema["'Add' -> OpSchema(since_version=14)"]
SchemaMap --> CastSchema["'Cast' -> OpSchema(since_version=25)"]
end

subgraph SchemaContents ["OpSchema Entity"]
OpSchema["OpSchema class"]
OpSchema --> Metadata["name, domain, since_version"]
OpSchema --> IO["inputs_, outputs_"]
OpSchema --> Attrs["attributes_"]
OpSchema --> TypeCons["type_constraints_"]
OpSchema --> InferFunc["type_inference_fn_"]
end
```

Sources: [onnx/defs/schema.h:147-190](), [onnx/defs/schema.cc:32-112]()

### Key Data Structures

The registry uses a three-level map structure managed internally by `OpSchemaRegistry`:

| Level | Key Type | Value Type | Purpose |
|-------|----------|------------|---------|
| 1 | `std::string` (domain) | `DomainToVersionRange` | Maps domain to version info and schema maps |
| 2 | `int` (opset version) | `OpName_Domain_Version_Schema_Map` | Maps version to operator schema map |
| 3 | `std::string` (operator name) | `OpSchema*` | Maps operator name to `OpSchema` instance |

Sources: [onnx/defs/schema.cc:32-112]()

### Schema Lookup and Version Resolution

Version resolution and lookup (`OpSchemaRegistry::Schema()`) follows this algorithm:

```mermaid
graph TD
Start["OpSchemaRegistry::Schema(name, version, domain)"]

Start --> CheckDomain["Normalize domain<br/>(empty -> 'ai.onnx')"]
CheckDomain --> LookupDomain["Find domain in registry"]

LookupDomain --> DomainFound{Domain exists?}
DomainFound -->|No| Error1["throw SchemaError"]
DomainFound -->|Yes| LookupVersion["Find opset version"]

LookupVersion --> VersionFound{Version exists?}
VersionFound -->|No| Error2["throw SchemaError"]
VersionFound -->|Yes| LookupOp["Find operator name"]

LookupOp --> OpFound{Operator exists?}
OpFound -->|No| Error3["throw SchemaError"]
OpFound -->|Yes| CheckVersion["Check since_version <= requested version"]

CheckVersion --> ValidVersion{Valid?}
ValidVersion -->|No| Error4["throw SchemaError"]
ValidVersion -->|Yes| Return["Return OpSchema*"]
```

Sources: [onnx/defs/schema.cc:32-112](), [onnx/cpp2py_export.cc:350-420]()

## Operator Definition and Registration

### Registration Macro

Operators are registered using the `ONNX_OPERATOR_SET_SCHEMA` macro defined in header files and implemented in `.cc` definition files:

```mermaid
graph TB
Source["onnx/defs/tensor/defs.cc"]

Source --> Macro["ONNX_OPERATOR_SET_SCHEMA(Cast, 25, ...)"]

Macro --> Expand1["Expands to class declaration"]
Macro --> Expand2["Static registration object"]

Expand1 --> ClassDef["class OpSchema_Onnx_ver25_Cast : public OpSchema"]
ClassDef --> Constructor["Constructor calls OpSchema()"]
Constructor --> SetDomain["SetDomain('ai.onnx')"]
SetDomain --> SetVersion["SetSinceVersion(25)"]
SetVersion --> SetDoc["SetDoc(...)"]
SetDoc --> DefineIO["Input(), Output()"]
DefineIO --> DefineAttrs["Attr()"]
DefineAttrs --> TypeInference["TypeAndShapeInferenceFunction()"]

Expand2 --> StaticObj["static OpSchemaRegisterOnce"]
StaticObj --> CallRegister["Calls RegisterSchema()"]
CallRegister --> AddToRegistry["Adds to OpSchemaRegistry"]
```

Sources: [onnx/defs/schema.h:147-190](), [onnx/defs/schema.cc:32-112]()

### Maintaining Old Versions

Old operator versions are preserved in `old.cc` files across operator categories:

| File Path | Purpose | Versions Covered |
|-----------|---------|------------------|
| `onnx/defs/tensor/old.cc` | Older tensor operator versions | Versions 1-24 |
| `onnx/defs/math/old.cc` | Older math operator versions | Versions 1-21 |
| `onnx/defs/nn/old.cc` | Older neural network operator versions | Versions 1-21 |
| `onnx/defs/rnn/old.cc` | Older RNN operator versions | Versions 1-21 |

This separation keeps main definition files focused on the latest version while preserving full backward compatibility.

Sources: [onnx/defs/tensor/defs.cc:1-50](), [onnx/defs/schema.cc:15-30]()

## Version Mapping and IR Compatibility

### Version Table

The `VERSION_TABLE` in `onnx/helper.py` defines the mapping between ONNX releases, IR versions, and default domain opset versions.

Each row in `VERSION_TABLE` specifies:
- **Release version**: ONNX package version (e.g., `1.20.0`)
- **IR version**: Model format version stored in `ModelProto.ir_version`
- **ai.onnx opset version**: Standard operators version
- **ai.onnx.ml opset version**: ML operators version
- **ai.onnx.training opset version**: Training operators version

Sources: [onnx/helper.py:46-104]()

### IR Version Determination

The function `find_min_ir_version_for()` determines the minimum IR version needed for a model given its opset imports:

```mermaid
graph TD
Start["find_min_ir_version_for(opsetidlist)"]

Start --> Init["result = 3 (default minimum)"]
Init --> Loop["For each OperatorSetIdProto"]

Loop --> GetKey["key = (domain, version)"]
GetKey --> Lookup["Lookup key in OP_SET_ID_VERSION_MAP"]

Lookup --> Found{Found?}
Found -->|Yes| GetIR["ir_version = map[key]"]
Found -->|No| Unknown{ignore_unknown?}

Unknown -->|Yes| UseDefault["ir_version = 3"]
Unknown -->|No| Error["raise ValueError"]

GetIR --> UpdateMax["result = max(result, ir_version)"]
UseDefault --> UpdateMax

UpdateMax --> More{More opsets?}
More -->|Yes| Loop
More -->|No| Return["return result"]
```

Sources: [onnx/helper.py:107-133]()

## Backward Compatibility Strategy

### Multi-Version Support

The registry maintains all operator versions simultaneously to enable parsing and execution of models built against older opsets:

```mermaid
graph TB
subgraph OpSchemaRegistryAdd ["OpSchemaRegistry for 'Add' operator"]
Domain["domain: '' (ai.onnx)"]

Domain --> V1["opset 1: Add-1"]
Domain --> V6["opset 6: Add-6"]
Domain --> V7["opset 7: Add-7"]
Domain --> V13["opset 13: Add-13"]
Domain --> V14["opset 14: Add-14 (current)"]

V1 --> S1["OpSchema<br/>Limited broadcast<br/>float types only"]
V6 --> S6["OpSchema<br/>Updated broadcast"]
V7 --> S7["OpSchema<br/>Numpy broadcast"]
V13 --> S13["OpSchema<br/>Bfloat16 support"]
V14 --> S14["OpSchema<br/>Extended integer types"]
end

subgraph ModelLoading ["Model Loading"]
Model["ModelProto<br/>opset_import: version=7"]
Model --> SelectV7["Select Add-7 schema via OpSchemaRegistry"]
SelectV7 --> V7
end
```

Sources: [docs/Versioning.md:35-87](), [onnx/defs/schema.cc:532-600]()

### Deprecation Process

When operators become deprecated:
1. **Mark in schema**: Set deprecation status in `OpSchema` (`deprecated_ = true`)
2. **Keep in registry**: Schema remains available for existing models referencing that version
3. **Document in changelog**: Note deprecation in release notes and specifications
4. **Update documentation**: Mark as deprecated in operator documentation

Sources: [docs/Versioning.md:67-87](), [onnx/defs/schema.cc:184-190]()

## Schema Loading and Initialization

### Conditional Loading

The registry supports loading schemas on-demand or all at once via `OpSchemaRegistry::loaded_schema_version`:

```mermaid
graph TD
Init["OpSchemaRegistry::loaded_schema_version<br/>Initial: -1 (not loaded)"]

Init --> Request["get_schema() called"]
Request --> CheckLoaded{Schemas loaded?}

CheckLoaded -->|No| LoadAll["Load all versions<br/>RegisterOnnxMLOperatorSetSchema()"]
CheckLoaded -->|Yes| Continue["Continue lookup"]

LoadAll --> RegisterLoop["For each version 1..26"]
RegisterLoop --> RegisterOps["Register operators via ONNX_OPERATOR_SET_SCHEMA"]

RegisterOps --> MarkLoaded["loaded_schema_version = 0<br/>(all loaded)"]
MarkLoaded --> Continue

Continue --> Lookup["Look up specific schema"]
```

Sources: [onnx/defs/schema.cc:32-58]()

### Python Bindings and Introspection

Python access to schemas is exposed through `onnx.onnx_cpp2py_export.defs` (`C`) and wrapped in `onnx/defs/__init__.py`:

| Python Function / Property | C++ Source Entity | Purpose |
|----------------------------|-------------------|---------|
| `defs.get_schema(name, version, domain)` | `OpSchemaRegistry::Schema()` | Retrieve a single operator schema |
| `defs.get_all_schemas()` | `OpSchemaRegistry::get_all_schemas()` | Retrieve all registered schemas |
| `defs.has_schema(name, domain)` | `OpSchemaRegistry::has_schema()` | Check if an operator schema exists |
| `OpSchema.since_version` | `OpSchema::since_version_` | Get operator introduction version |

Sources: [onnx/defs/__init__.py:33-36](), [onnx/cpp2py_export.cc:350-520](), [onnx/onnx_cpp2py_export/defs.pyi:11-200]()

## Summary

The ONNX operator versioning and domain system provides:
1. **Namespace Organization**: Domains partition operators by functionality (`ai.onnx`, `ai.onnx.ml`, `ai.onnx.preview.training`)
2. **Version Evolution**: Each operator can evolve through multiple versions while maintaining backward compatibility
3. **Registry System**: `OpSchemaRegistry` maintains all operator versions indexed by `(domain, version, name)`
4. **Model Compatibility**: Models declare required operator versions via `opset_import`, enabling precise version resolution
5. **IR Versioning**: Version mapping tables link ONNX releases to IR versions and opset versions
6. **Backward Compatibility**: Old operator versions remain accessible in the registry and are preserved in `old.cc` files

Sources: [docs/Versioning.md:1-87](), [onnx/defs/schema.h:1-190](), [onnx/defs/schema.cc:1-112]()

---

# Page: Model Extensions and Features

# Model Extensions and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vex/onnx.openvex.json](.vex/onnx.openvex.json)
- [REUSE.toml](REUSE.toml)
- [SECURITY.md](SECURITY.md)
- [docs/ExternalDataSecurity.md](docs/ExternalDataSecurity.md)
- [onnx/__init__.py](onnx/__init__.py)
- [onnx/backend/test/case/model/gradient.py](onnx/backend/test/case/model/gradient.py)
- [onnx/backend/test/case/node/adagrad.py](onnx/backend/test/case/node/adagrad.py)
- [onnx/backend/test/case/node/adam.py](onnx/backend/test/case/node/adam.py)
- [onnx/backend/test/case/node/momentum.py](onnx/backend/test/case/node/momentum.py)
- [onnx/checker.py](onnx/checker.py)
- [onnx/common/constants.h](onnx/common/constants.h)
- [onnx/defs/training/defs.cc](onnx/defs/training/defs.cc)
- [onnx/external_data_helper.py](onnx/external_data_helper.py)
- [onnx/helper.py](onnx/helper.py)
- [onnx/model_container.py](onnx/model_container.py)
- [onnx/numpy_helper.py](onnx/numpy_helper.py)
- [onnx/onnx_cpp2py_export/checker.pyi](onnx/onnx_cpp2py_export/checker.pyi)
- [onnx/serialization.py](onnx/serialization.py)
- [tests/python/helper_test.py](tests/python/helper_test.py)
- [tests/python/numpy_helper_test.py](tests/python/numpy_helper_test.py)
- [tests/python/parser_test.py](tests/python/parser_test.py)

</details>



This document describes advanced features and extensions of the ONNX model format beyond the basic computation graph: **external data storage** for large tensors, **model metadata** for documentation and attribution, **training extensions** for trainable models, and **multi-device support** for distributed execution.

For information about basic model structure and inference graphs, see [ONNX Model Representation](#2). For operator versioning, see [Operator Versioning and Domains](#2.3).

Sources: [docs/IR.md:1-91](), [onnx/__init__.py:64-72]()

## Overview

ONNX models support several optional extensions that enable advanced use cases:

- **External Data Storage** (IR version ≥ 3): Store large tensor data in separate files to overcome the 2GB protobuf size limit (`onnx/external_data_helper.py:1-46]`, `onnx/model_container.py:81-125]`)
- **Model Metadata** (IR version ≥ 10): Attach key-value metadata to models, graphs, nodes, and tensors for documentation and tooling (`onnx/helper.py:342-361]`)
- **Training Extensions** (IR version ≥ 7): Define trainable models with initialization and training algorithm graphs (`onnx/onnx.proto:322-438]`)
- **Multi-Device Execution** (IR version ≥ 11): Specify how computation should be distributed across multiple devices (`onnx/onnx.proto:244-264]`)

These features are optional. Implementations can ignore extensions they do not support while still processing the core model graph.

Sources: [docs/IR.md:1-91](), [onnx/external_data_helper.py:1-46](), [onnx/__init__.py:64-72]()

## External Data Storage

### Overview and Motivation

ONNX models are serialized using Protocol Buffers, which has a 2GB file size limit. For large models with billions of parameters, tensor data must be stored externally. The external data feature allows `TensorProto` objects to reference data stored in separate files rather than embedding it directly in the protobuf message.

Diagram: External Data Storage Architecture & Code Entities
```mermaid
graph TB
    subgraph "Natural Language & Code Entity Space"
        ModelFile["Model File<br/>onnx::serialization::_ProtobufSerializer"]
        ModelProto["ModelProto<br/>onnx.ModelProto"]
        GraphProto["GraphProto<br/>onnx.GraphProto"]
        Initializers["Initializers<br/>TensorProto"]
        
        ModelFile --> ModelProto
        ModelProto --> GraphProto
        GraphProto --> Initializers
        
        Tensor1["TensorProto<br/>external_data: ExternalDataInfo"]
        Tensor2["TensorProto<br/>external_data: ExternalDataInfo"]
        
        Initializers --> Tensor1
        Initializers --> Tensor2
        
        ExtFile["External File<br/>_open_external_data_fd()"]
        
        Tensor1 -.->|references| ExtFile
        Tensor2 -.->|references| ExtFile
    end
```
Sources: [onnx/external_data_helper.py:27-164](), [onnx/serialization.py:94-128]()

**Key concepts:**
- Tensors with external data have `raw_data` field empty.
- `external_data` field contains key-value pairs specifying file location and offsets.
- Multiple tensors can share the same external file using different offsets.
- External files are located relative to the model file directory.

Sources: [onnx/external_data_helper.py:1-46](), [onnx/checker.py:36]()

### TensorProto External Data Fields

The `TensorProto.external_data` field contains a list of `StringStringEntryProto` with standard keys managed by `ExternalDataInfo` (`[onnx/external_data_helper.py:59-110]()`):

| Key | Required | Description |
|-----|----------|-------------|
| `location` | **Yes** | Relative file path from model directory |
| `offset` | No | Byte offset into file (default: 0) |
| `length` | No | Number of bytes to read (default: read to end) |
| `checksum` | No | SHA1 digest for data integrity validation |
| `basepath` | No | Alternative base directory path |

Sources: [onnx/external_data_helper.py:48-50](), [onnx/external_data_helper.py:59-110]()

### Python API for External Data

Diagram: External Data API Functions and Code Entities
```mermaid
graph TB
    subgraph "Reading APIs"
        LoadModel["onnx.load_model()<br/>onnx/__init__.py:210"]
        LoadExtModel["load_external_data_for_model()<br/>onnx/external_data_helper.py:183"]
        LoadExtTensor["load_external_data_for_tensor()<br/>onnx/external_data_helper.py:166"]
        
        LoadModel --> LoadExtModel
        LoadExtModel --> LoadExtTensor
    end
    
    subgraph "Writing & Container APIs"
        SaveModel["onnx.save_model()<br/>onnx/__init__.py"]
        ConvertToExt["convert_model_to_external_data()<br/>onnx/external_data_helper.py"]
        ModelContainer["ModelContainer<br/>onnx/model_container.py:81"]
        SetExtData["_set_external_data()<br/>onnx/model_container.py:24"]
        
        SaveModel --> ConvertToExt
        ConvertToExt --> SetExtData
        ModelContainer --> SetExtData
    end
```
Sources: [onnx/__init__.py:64-87](), [onnx/external_data_helper.py:46-240](), [onnx/model_container.py:24-125]()

#### Loading External Data

The `load_model` function automatically loads external data when `load_external_data=True` (`[onnx/__init__.py:210-227]()`):

```python
# Automatic loading
model = onnx.load_model("model.onnx")

# Manual loading for different directory
model = onnx.load_model("model.onnx", load_external_data=False)
onnx.load_external_data_for_model(model, "/path/to/data/")
```

**Function signatures:**
- `load_external_data_for_model(model: ModelProto, base_dir: str)` (`[onnx/external_data_helper.py:183]()`) - Loads all external data in model.
- `load_external_data_for_tensor(tensor: TensorProto, base_dir: str)` (`[onnx/external_data_helper.py:166]()`) - Loads single tensor's data.
- `uses_external_data(tensor: TensorProto) → bool` - Checks if tensor uses external storage.

Sources: [onnx/__init__.py:204-233](), [onnx/external_data_helper.py:46-113]()

#### Saving External Data & Large Models

When saving large models, `save_as_external_data=True` automatically converts tensors. For models exceeding 2GB or requiring in-memory large initializers without protobuf duplication, `ModelContainer` (`[onnx/model_container.py:81-193]()`) provides specialized management:

```python
container = onnx.model_container.ModelContainer()
container.model_proto = model
container.set_large_initializers({"#weights": weights_array})
```

Sources: [onnx/__init__.py:293-343](), [onnx/model_container.py:81-193]()

### Security Considerations

External data features implement a 3-layer security defense in `ExternalDataInfo` and `_validate_external_data_file_bounds` (`[onnx/external_data_helper.py:34-144]()`):
1. **Attribute Whitelist**: Only spec-defined keys (`location`, `offset`, `length`, `checksum`, `basepath`) are accepted.
2. **Bounds Validation**: Offsets and lengths must be non-negative integers.
3. **File-Size Validation**: Offset and length are validated against actual file descriptor stats (`os.fstat`) before reading.

Sources: [onnx/external_data_helper.py:34-144](), [onnx/checker.py:121-148]()

## Model Metadata

### Metadata Properties Overview

ONNX models support attaching arbitrary key-value metadata (`metadata_props`) to `ModelProto`, `GraphProto`, `FunctionProto`, `NodeProto`, `TensorProto`, and `ValueInfoProto`.

Diagram: Metadata Property Structure
```mermaid
graph TB
    subgraph "Metadata Locations"
        Model["ModelProto<br/>onnx.ModelProto"]
        Graph["GraphProto<br/>onnx.GraphProto"]
        Node["NodeProto<br/>onnx.NodeProto"]
        
        Model -->|metadata_props| MP1["StringStringEntryProto"]
        Graph -->|metadata_props| MP2["StringStringEntryProto"]
        Node -->|metadata_props| MP3["StringStringEntryProto"]
    end
```
Sources: [onnx/onnx.proto:489-596](), [onnx/helper.py:342-361]()

### Python API for Metadata

Metadata properties can be inspected and manipulated using helper utilities. The checker validates that metadata keys remain unique within each container (`[onnx/checker.py:120-169]()`).

Sources: [onnx/helper.py:342-361](), [onnx/checker.py:120-169]()

## Training Extensions

### TrainingInfoProto Structure

Training extensions are represented by `TrainingInfoProto` messages stored in `ModelProto.training_info` (`[onnx/onnx.proto:322-438]()`). Each defines an initialization graph and an algorithm (training step) graph.

Diagram: TrainingInfoProto Architecture
```mermaid
graph TB
    subgraph "ModelProto"
        InferenceGraph["graph: GraphProto"]
        TrainingInfo["training_info: TrainingInfoProto"]
        
        TrainingInfo --> InitGraph["initialization: GraphProto"]
        TrainingInfo --> AlgoGraph["algorithm: GraphProto"]
        TrainingInfo --> InitBinding["initialization_binding"]
        TrainingInfo --> UpdateBinding["update_binding"]
    end
```
Sources: [onnx/onnx.proto:322-438]()

### Initialization and Algorithm Graphs

- `initialization`: A `GraphProto` computing initial tensor values with no inputs.
- `initialization_binding`: Maps initialization graph outputs to initializer names (`[onnx/onnx.proto:341-395]()`).
- `algorithm`: A `GraphProto` representing one training forward-backward-update step (`[onnx/onnx.proto:356-387]()`).
- `update_binding`: Maps algorithm outputs back to model initializers for mutable updates (`[onnx/onnx.proto:397-437]()`).

Sources: [onnx/onnx.proto:322-438]()

## Multi-Device Support

### Device Configuration Overview

Introduced in **IR version 11**, multi-device support utilizes `DeviceConfigurationProto` on `ModelProto` and `NodeDeviceConfigurationProto` on `NodeProto` (`[onnx/onnx.proto:244-264]`, `[onnx/onnx.proto:520-535]()`).

```mermaid
graph TB
    subgraph "Multi-Device Config"
        ModelProto["ModelProto"]
        DeviceConfig["configuration: DeviceConfigurationProto"]
        NodeProto["NodeProto"]
        NodeDevConfig["device_configurations: NodeDeviceConfigurationProto"]
        ShardSpec["sharding_spec: ShardingSpecProto"]
        
        ModelProto --> DeviceConfig
        NodeProto --> NodeDevConfig
        NodeDevConfig --> ShardSpec
    end
```
Sources: [onnx/onnx.proto:244-321](), [onnx/onnx.proto:520-535]()

### Tensor Sharding and Dimensions

`ShardingSpecProto` and `ShardedDimProto` define how tensor dimensions (`dim_value`, `dim_param`) are partitioned across device groups (`num_shards`, `axis`) (`[onnx/onnx.proto:266-321]()`).

Sources: [onnx/onnx.proto:266-321]()

## Validation and Checking

The C++ checker backend (`onnx/onnx_cpp2py_export/checker.pyi`, `[onnx/checker.py:120-169]()`) validates model extensions, enforcing unique metadata keys, valid external data file bounds, training binding consistency, and device sharding configuration mappings.

Sources: [onnx/checker.py:120-169](), [onnx/onnx_cpp2py_export/checker.pyi:1-48]()

---

# Page: ONNX Operator System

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

# Page: Operator Schema Registry

# Operator Schema Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)

</details>



The operator schema registry forms the core metadata system in ONNX, providing a rigorous contract for every operator (`op_type`) across domains (`domain`) and versions (`since_version`). It governs schema representation via the `OpSchema` class, registration via `OpSchemaRegistry`, and validation, type constraint enforcement, and shape inference via context execution.

Sources: [onnx/defs/schema.h:147-300](), [onnx/defs/schema.cc:36-113]()

## OpSchema Architecture and Class Structure

The `OpSchema` class defined in `onnx/defs/schema.h` encapsulates all specification details for an operator, including its name, domain, version history, inputs, outputs, attributes, type constraints, and attached inference or function-body builders.

```mermaid
classDiagram
    class OpSchemaRegistry {
        +Instance() OpSchemaRegistry*
        +RegisterSchema()
        +GetSchema()
    }
    
    class OpSchema {
        +string name_
        +string domain_
        +int since_version_
        +string doc_
        +vector~FormalParameter~ inputs_
        +vector~FormalParameter~ outputs_
        +map~string, Attribute~ attributes_
        +TypeConstraintMap type_constraints_
        +CheckInputOutputType(InferenceContext& ctx)
        +Verify(const NodeProto& node)
    }
    
    class FormalParameter {
        +string name_
        +DataTypeSet type_set_
        +string type_str_
        +FormalParameterOption param_option_
        +bool is_homogeneous_
        +int min_arity_
    }
    
    class Attribute {
        +string name_
        +AttrType type_
        +bool required_
        +AttributeProto default_value_
    }
    
    OpSchemaRegistry --> OpSchema : "manages"
    OpSchema *-- FormalParameter : "inputs_/outputs_"
    OpSchema *-- Attribute : "attributes_"
```

Diagram: Mapping `OpSchemaRegistry` and `OpSchema` entities from natural language specifications to code structures in `onnx/defs/schema.h`.

Sources: [onnx/defs/schema.h:147-300](), [onnx/defs/schema.cc:36-113]()

## Formal Parameters, Attributes, and Type Constraints

Operator interfaces are defined using nested helper classes within `OpSchema`:

| Component Class | Code Symbol / Class | Description |
|----------------|---------------------|-------------|
| Formal Parameter | `OpSchema::FormalParameter` | Represents an input or output parameter, supporting `Single`, `Optional`, or `Variadic` options (`FormalParameterOption`) and homogeneity rules. |
| Attribute | `OpSchema::Attribute` | Defines operator configuration parameters (`AttributeProto::AttrType`), flags for whether an attribute is `required_`, and default values. |
| Type Constraint | `TypeConstraintMap` / `TypeConstraintParam` | Maps type parameter strings (e.g., `"T"`) to a `DataTypeSet` of permitted concrete data types (e.g., `tensor(float)`). |

Sources: [onnx/defs/schema.h:150-289](), [onnx/defs/schema.h:420-510]()

## Schema Registry Implementation and Registration System

The `OpSchemaRegistry` singleton manages all registered operator schemas across domains and versions. Registration is initiated at startup or dynamically via helper registration functions.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RegisterSchema()"] --> B["OpSchemaRegistry::OpSchemaRegisterOnce"]
        B --> C["OpSchemaRegistry::Instance()"]
        C --> D["schema_version_map()"]
        E["get_schema()"] --> C
        F["deregister_schema()"] --> C
    end
    
    subgraph "Natural Language Space"
        G["Operator Definition Macro"] --> A
        H["Python register_schema()"] --> A
        I["Python Schema Introspection"] --> E
    end
    
    G -.-> A
        H -.-> A
        I -.-> E
```

Diagram: Bridging natural language operator registration and Python API calls to C++ code entities in `onnx/defs/schema.cc` and `onnx/defs/__init__.py`.

Sources: [onnx/defs/schema.cc:36-65](), [onnx/defs/__init__.py:32-158]()

## Validation and Shape Inference Integration

When verifying a model graph or validating a single node, `OpSchema` provides verification and type checking methods (`CheckInputOutputType` and `Verify`) that evaluate against an `InferenceContext`.

```mermaid
sequenceDiagram
    participant Checker as "onnx::checker"
    participant Schema as "OpSchema"
    participant Context as "InferenceContext"
    
    Checker->>Schema: Verify(node_proto)
    Schema->>Schema: VerifyInputNum() / VerifyOutputNum()
    Checker->>Schema: CheckInputOutputType(ctx)
    Schema->>Context: getNumInputs() / getInputType(i)
    Context-->>Schema: TypeProto pointers
    Schema->>Schema: Validate against type constraints & homogeneity
```

Sources: [onnx/defs/schema.cc:115-182](), [onnx/defs/schema.cc:184-230]()

## Python Access and Introspection

The Python API exposes the underlying C++ operator schema registry via `onnx.onnx_cpp2py_export.defs` (aliased as `C`) and exposes pythonic wrappers in `onnx/defs/__init__.py`.

- `onnx.defs.get_schema(op_type, domain="")`: Retrieves a specific `OpSchema` instance.
- `onnx.defs.get_all_schemas()`: Returns a list of all currently loaded operator schemas.
- `onnx.defs.has(op_type, domain="")`: Checks if a schema exists.
- `onnx.defs.register_schema(schema)`: Dynamically registers a custom `OpSchema`.

Sources: [onnx/defs/__init__.py:32-158](), [onnx/onnx_cpp2py_export.pyi:11-200]()

---

# Page: Operator Definitions and Categories

# Operator Definitions and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Changelog.md](docs/Changelog.md)
- [docs/Operators.md](docs/Operators.md)
- [docs/TestCoverage.md](docs/TestCoverage.md)
- [onnx/backend/test/case/node/attention.py](onnx/backend/test/case/node/attention.py)
- [onnx/defs/controlflow/defs.cc](onnx/defs/controlflow/defs.cc)
- [onnx/defs/controlflow/old.cc](onnx/defs/controlflow/old.cc)
- [onnx/defs/controlflow/utils.cc](onnx/defs/controlflow/utils.cc)
- [onnx/defs/controlflow/utils.h](onnx/defs/controlflow/utils.h)
- [onnx/defs/generator/defs.cc](onnx/defs/generator/defs.cc)
- [onnx/defs/generator/old.cc](onnx/defs/generator/old.cc)
- [onnx/defs/logical/defs.cc](onnx/defs/logical/defs.cc)
- [onnx/defs/logical/old.cc](onnx/defs/logical/old.cc)
- [onnx/defs/math/defs.cc](onnx/defs/math/defs.cc)
- [onnx/defs/math/old.cc](onnx/defs/math/old.cc)
- [onnx/defs/nn/defs.cc](onnx/defs/nn/defs.cc)
- [onnx/defs/nn/old.cc](onnx/defs/nn/old.cc)
- [onnx/defs/nn/utils.cc](onnx/defs/nn/utils.cc)
- [onnx/defs/nn/utils.h](onnx/defs/nn/utils.h)
- [onnx/defs/object_detection/defs.cc](onnx/defs/object_detection/defs.cc)
- [onnx/defs/object_detection/old.cc](onnx/defs/object_detection/old.cc)
- [onnx/defs/operator_sets.h](onnx/defs/operator_sets.h)
- [onnx/defs/optional/CMakeLists.txt](onnx/defs/optional/CMakeLists.txt)
- [onnx/defs/optional/defs.cc](onnx/defs/optional/defs.cc)
- [onnx/defs/optional/old.cc](onnx/defs/optional/old.cc)
- [onnx/defs/optional/utils.cc](onnx/defs/optional/utils.cc)
- [onnx/defs/optional/utils.h](onnx/defs/optional/utils.h)
- [onnx/defs/quantization/defs.cc](onnx/defs/quantization/defs.cc)
- [onnx/defs/quantization/old.cc](onnx/defs/quantization/old.cc)
- [onnx/defs/reduction/defs.cc](onnx/defs/reduction/defs.cc)
- [onnx/defs/reduction/old.cc](onnx/defs/reduction/old.cc)
- [onnx/defs/reduction/utils.cc](onnx/defs/reduction/utils.cc)
- [onnx/defs/reduction/utils.h](onnx/defs/reduction/utils.h)
- [onnx/defs/rnn/defs.cc](onnx/defs/rnn/defs.cc)
- [onnx/defs/sequence/defs.cc](onnx/defs/sequence/defs.cc)
- [onnx/defs/tensor/defs.cc](onnx/defs/tensor/defs.cc)
- [onnx/defs/tensor/old.cc](onnx/defs/tensor/old.cc)
- [onnx/reference/ops/op_attention.py](onnx/reference/ops/op_attention.py)
- [onnx/reference/ops/op_matmul.py](onnx/reference/ops/op_matmul.py)
- [onnx/version_converter/adapters/reduce_log_sum_27_28.h](onnx/version_converter/adapters/reduce_log_sum_27_28.h)

</details>



This document explains how ONNX operators are organized, defined, and implemented across different functional categories. ONNX operators in the default `ai.onnx` domain are organized into modular categories based on their functionality, with each category implemented in separate source files under the `onnx/defs/` directory [docs/Operators.md:1-11]().

## Operator Organization and File Structure

ONNX operators in the `ai.onnx` domain are organized into functional categories under `onnx/defs/`, with each category in its own directory containing schema definitions and helper functions.

Diagram: ONNX Operator Directory Structure and Code Entities (`onnx/defs/`)
```mermaid
graph TD
    A["onnx/defs/ (Directory)"] --> B["tensor/defs.cc<br/>Cast,Reshape,Transpose,Concat"]
    A --> C["math/defs.cc<br/>Add,Mul,MatMul,Abs,Neg"]
    A --> D["nn/defs.cc<br/>Conv,BatchNormalization,MaxPool"]
    A --> E["rnn/defs.cc<br/>LSTM,GRU,RNN"]
    A --> F["reduction/defs.cc<br/>ReduceSum,ReduceMean,ReduceMax"]
    A --> G["controlflow/defs.cc<br/>If,Loop,Scan"]
    A --> H["quantization/defs.cc<br/>QuantizeLinear,DequantizeLinear"]
    A --> I["object_detection/defs.cc<br/>NonMaxSuppression,RoiAlign"]
    A --> J["sequence/defs.cc<br/>SequenceConstruct,SequenceAt"]
    A --> K["optional/defs.cc<br/>OptionalGetElement,OptionalHasElement"]
    
    B --> B1["tensor/old.cc<br/>Previous versions"]
    B --> B2["tensor/utils.h<br/>Shape inference helpers"]
    C --> C1["math/utils.h"]
    D --> D1["nn/utils.h<br/>convPoolShapeInference"]
    
    B -.->|Registered via| L["OpSchemaRegistry<br/>onnx/defs/schema.h"]
    C -.->|Registered via| L
    D -.->|Registered via| L
```

Each category directory structure:
- `defs.cc`: Current operator schemas using `ONNX_OPERATOR_SET_SCHEMA` macro [onnx/defs/tensor/defs.cc:22-75]().
- `old.cc`: Previous opset versions for backward compatibility [onnx/defs/tensor/old.cc:22-76]().
- `utils.h`/`utils.cc`: Shared shape inference functions (e.g., `convPoolShapeInference` in [onnx/defs/nn/defs.cc:42-47](), `bidirectionalBroadcastShapeInference` in [onnx/defs/math/defs.cc:93-96]()).

All operator schemas are registered through `OpSchemaRegistry` defined in `onnx/defs/schema.h` [onnx/defs/schema.h:109-245]() and collected into opset versions in `onnx/defs/operator_sets.h` [onnx/defs/operator_sets.h:1-100]().

Sources:
- [onnx/defs/tensor/defs.cc:22-75]()
- [onnx/defs/math/defs.cc:43-97]()
- [onnx/defs/nn/defs.cc:42-47]()
- [onnx/defs/rnn/defs.cc:12-73]()
- [onnx/defs/schema.h:109-245]()
- [onnx/defs/operator_sets.h:1-100]()

## Operator Definition Structure

All ONNX operators are registered using the `ONNX_OPERATOR_SET_SCHEMA` macro defined in `onnx/defs/schema.h`, which creates and registers an `OpSchema` object through `OpSchemaRegistry` [onnx/defs/schema.h:147-243]().

Diagram: OpSchema Registration and C++ Code Entities (`OpSchema`, `ONNX_OPERATOR_SET_SCHEMA`)
```mermaid
graph TB
    A["ONNX_OPERATOR_SET_SCHEMA<br/>macro in onnx/defs/schema.h"] --> B["OpSchema<br/>class in onnx/defs/schema.h"]
    B --> C["OpSchemaRegistry::OpSchemaRegisterOnce<br/>Registration Engine"]
    
    B --> D["SetDoc<br/>kDoc_* constants"]
    B --> E["Input<br/>FormalParameter"]
    B --> F["Output<br/>FormalParameter"]
    B --> G["TypeConstraint<br/>TypeConstraintMap"]
    B --> H["Attr<br/>AttributeProto"]
    B --> I["TypeAndShapeInferenceFunction<br/>InferenceContext"]
    B --> J["PartialDataPropagationFunction<br/>DataPropagationContext"]
    B --> K["FunctionBody<br/>FunctionProto or string"]
    
    E --> E1["OpSchema::Single<br/>OpSchema::Optional<br/>OpSchema::Variadic"]
    E --> E2["OpSchema::Differentiable<br/>OpSchema::NonDifferentiable"]
    
    G --> G1["OpSchema::all_tensor_types_ir13()<br/>OpSchema::all_numeric_types_ir4()"]
    
    I --> I1["propagateElemTypeFromInputToOutput<br/>propagateShapeFromInputToOutput<br/>bidirectionalBroadcastShapeInference"]
    
    J --> J1["PropagateShapeDataFromInputToOutput<br/>Used for constant folding"]
```

### Anatomy of an Operator Definition

```cpp
// Example from onnx/defs/tensor/defs.cc:22-75
ONNX_OPERATOR_SET_SCHEMA(
    Cast,                    // Operator name
    28,                      // Opset version
    OpSchema()
        .SetDoc(kDoc_Cast_ver24) // Documentation from defs/doc_strings.h
        .Attr(
            "to",
            "The data type to which elements are cast",
            AttributeProto::INT)     // From onnx.proto
        .Input(
            0,                       // Input index
            "input",                 // Input name
            "Input tensor to be cast.",
            "T1",                    // Type constraint parameter
            OpSchema::Single,        // FormalParameterOption
            true,                    // is_required
            1,                       // min_arity
            OpSchema::Differentiable) // DifferentiationCategory
        .Output(
            0, "output", "Output tensor with same shape as input", "T2",
            OpSchema::Single, true, 1, OpSchema::Differentiable)
        .TypeConstraint(
            "T1",
            OpSchema::all_non_complex_tensor_types_ir14(),
            "Constrain input types. Casting from complex not supported.")
        .TypeConstraint(
            "T2",
            OpSchema::all_non_complex_tensor_types_ir14(),
            "Constrain output types. Casting to complex not supported.")
        .TypeAndShapeInferenceFunction([](InferenceContext& ctx) {
            propagateElemTypeFromAttributeToOutput(ctx, "to", 0);
            if (hasNInputShapes(ctx, 1)) {
                propagateShapeFromInputToOutput(ctx, 0, 0);
            }
        })
        .PartialDataPropagationFunction([](DataPropagationContext& ctx) {
            PropagateShapeDataFromInputToOutput(ctx, 0);
        }));
```

### Key OpSchema Methods

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `Input()` / `Output()` | Define formal parameters with type constraints | [onnx/defs/schema.h:184-227]() |
| `TypeConstraint()` | Specify allowed types for type parameters | [onnx/defs/schema.h:122-126]() |
| `Attr()` | Define operator attributes with defaults | [onnx/defs/schema.h:147-243]() |
| `TypeAndShapeInferenceFunction()` | Lambda for output type/shape inference | [onnx/defs/schema.h:230-240]() |
| `PartialDataPropagationFunction()` | Lambda for constant folding | [onnx/defs/schema.h:241-243]() |
| `FunctionBody()` | Define operator as function composition | [onnx/defs/function.h:1-150]() |
| `SetContextDependentFunctionBodyBuilder()` | Runtime function body generation | [onnx/defs/schema.h:94-95]() |

Sources:
- [onnx/defs/tensor/defs.cc:22-75]()
- [onnx/defs/schema.h:109-245]()
- [onnx/defs/function.h:1-150]()

## Operator Categories Overview

ONNX operators in the `ai.onnx` domain are organized into functional categories. As of recent opset versions, there are approximately 170+ operators across these categories [docs/Operators.md:11-215]().

Diagram: ONNX Operator Categories in `ai.onnx` Domain
```mermaid
graph TB
    A["ai.onnx domain<br/>~170+ operators"] --> B["tensor/<br/>~35 ops"]
    A --> C["math/<br/>~40 ops"]
    A --> D["nn/<br/>~25 ops"]
    A --> E["reduction/<br/>~10 ops"]
    A --> F["controlflow/<br/>3 ops"]
    A --> G["rnn/<br/>3 ops"]
    A --> H["quantization/<br/>~8 ops"]
    A --> I["object_detection/<br/>~5 ops"]
    A --> J["sequence/<br/>~10 ops"]
    A --> K["optional/<br/>2 ops"]
    
    B --> B1["Cast,Reshape,Transpose,Concat"]
    C --> C1["Add,Sub,Mul,Div,MatMul,Abs"]
    D --> D1["Conv,BatchNormalization,MaxPool"]
    E --> E1["ReduceSum,ReduceMean,ReduceMax"]
    F --> F1["If,Loop,Scan"]
    G --> G1["LSTM,GRU,RNN"]
    H --> H1["QuantizeLinear,DequantizeLinear"]
    I --> I1["NonMaxSuppression,RoiAlign"]
    J --> J1["SequenceConstruct,SequenceAt"]
    K --> K1["OptionalGetElement,OptionalHasElement"]
```

### Category Summary Table

| Category | Directory | Key Functions | Latest Opset |
|----------|-----------|---------------|--------------|
| **Tensor** | `onnx/defs/tensor/` | Type conversion, reshaping, slicing, casting [onnx/defs/tensor/defs.cc:22-75]() | 28 |
| **Math** | `onnx/defs/math/` | Arithmetic, trigonometric, matrix ops [onnx/defs/math/defs.cc:101-146]() | 28 |
| **Neural Network** | `onnx/defs/nn/` | Convolution, pooling, normalization [onnx/defs/nn/defs.cc:42-194]() | 22 |
| **Reduction** | `onnx/defs/reduction/` | Aggregation along axes [onnx/defs/reduction/defs.cc:1-79]() | 20 |
| **Control Flow** | `onnx/defs/controlflow/` | Conditionals, loops, recursion (`If`, `Loop`, `Scan`) | 25 |
| **RNN** | `onnx/defs/rnn/` | Recurrent layers (`LSTM`, `GRU`, `RNN`) [onnx/defs/rnn/defs.cc:13-170]() | 22 |
| **Quantization** | `onnx/defs/quantization/` | Quantize/dequantize (`QuantizeLinear`, `DequantizeLinear`) | 28 |
| **Object Detection** | `onnx/defs/object_detection/` | Bounding box ops (`NonMaxSuppression`, `RoiAlign`) | 19 |
| **Sequence** | `onnx/defs/sequence/` | Sequence type operations (`SequenceConstruct`, `SequenceAt`) | 11 |
| **Optional** | `onnx/defs/optional/` | Optional type handling (`Optional`, `OptionalGetElement`) | 18 |

Sources:
- [docs/Operators.md:11-55]()
- [onnx/defs/tensor/defs.cc:22-75]()
- [onnx/defs/math/defs.cc:101-146]()
- [onnx/defs/nn/defs.cc:42-194]()
- [onnx/defs/rnn/defs.cc:13-170]()

## Detailed Operator Categories and Implementations

### Tensor Operations
Tensor operations handle fundamental tensor manipulation tasks like type conversion, reshaping, and data rearrangement (`Cast`, `Reshape`, `Transpose`, `Concat`).
- **Implementation File**: `onnx/defs/tensor/defs.cc` [onnx/defs/tensor/defs.cc:1-76]()
- **Key Functions**: Shape propagation via `propagateShapeFromInputToOutput`, type inference via `propagateElemTypeFromAttributeToOutput` [onnx/defs/tensor/defs.cc:67-72]().

Sources:
- [onnx/defs/tensor/defs.cc:22-75]()
- [docs/Operators.md:11-55]()

### Math Operations
Math operators implement element-wise arithmetic, trigonometric functions, and matrix multiplication (`Add`, `Sub`, `Mul`, `Div`, `MatMul`).
- **Implementation File**: `onnx/defs/math/defs.cc` [onnx/defs/math/defs.cc:1-100]()
- **Key Functions**: `MathOpDataPropagator` for partial data evaluation, `bidirectionalBroadcastShapeInference` for NumPy-style broadcasting [onnx/defs/math/defs.cc:21-47]().

Sources:
- [onnx/defs/math/defs.cc:21-99]()

### Neural Network Operations
Neural network operators implement deep learning layers such as convolutions, normalization, and pooling (`Conv`, `BatchNormalization`, `MaxPool`, `AveragePool`).
- **Implementation File**: `onnx/defs/nn/defs.cc` [onnx/defs/nn/defs.cc:1-155]()
- **Key Functions**: `convPoolShapeInference` handles spatial dimension calculations, padding (`auto_pad`), kernel sizes, and dilations [onnx/defs/nn/defs.cc:42-155]().

Sources:
- [onnx/defs/nn/defs.cc:42-155]()

### Reduction Operations
Reduction operators compute aggregate values along specified axes (`ReduceSum`, `ReduceMean`, `ReduceMax`, `ReduceMin`).
- **Implementation File**: `onnx/defs/reduction/defs.cc` [onnx/defs/reduction/defs.cc:1-79]()
- **Key Patterns**: Uses helper generators (`ReduceOpGenerator`, `ReduceOpDynamicAxes`) to handle dynamic axes and `keepdims` flags [onnx/defs/reduction/defs.cc:12-79]().

Sources:
- [onnx/defs/reduction/defs.cc:1-79]()

### RNN Operations
RNN operators implement recurrent architectures with temporal sequencing (`LSTM`, `GRU`, `RNN`).
- **Implementation File**: `onnx/defs/rnn/defs.cc` [onnx/defs/rnn/defs.cc:1-170]()
- **Key Functions**: `RNNShapeInference` manages tensor layouts (`layout=0` vs `layout=1`), bidirectional directions, and hidden size shapes [onnx/defs/rnn/defs.cc:13-70]().

Sources:
- [onnx/defs/rnn/defs.cc:13-170]()

### Control Flow Operations
Control flow operators manage conditional execution and iterative loops (`If`, `Loop`, `Scan`).
- **Implementation File**: `onnx/defs/controlflow/defs.cc`
- **Characteristics**: Subgraph encapsulation via `GraphProto` attributes, enabling complex runtime execution graphs with state passing.

Sources:
- [onnx/defs/controlflow/defs.cc:1-50]()

### Quantization Operations
Quantization operators handle tensor scale and zero-point transformations for low-precision representations (`QuantizeLinear`, `DequantizeLinear`, `QLinearConv`).
- **Implementation File**: `onnx/defs/quantization/defs.cc`
- **Characteristics**: Converts floating-point data to 8-bit or 4-bit integer formats (`int8`, `uint8`, `float8e4m3fn`, etc.) using scale and zero-point parameters.

Sources:
- [onnx/defs/quantization/defs.cc:1-50]()

### Object Detection Operations
Object detection operators implement specialized computer vision algorithms (`NonMaxSuppression`, `RoiAlign`, `DetectionOutput`).
- **Implementation File**: `onnx/defs/object_detection/defs.cc`
- **Characteristics**: Multi-input spatial operators taking bounding boxes, scores, and region-of-interest coordinates.

Sources:
- [onnx/defs/object_detection/defs.cc:1-50]()

### Sequence Operations
Sequence operators manage ordered collections of tensors (`SequenceConstruct`, `SequenceAt`, `SequenceInsert`, `ConcatFromSequence`).
- **Implementation File**: `onnx/defs/sequence/defs.cc`
- **Characteristics**: Operates on ONNX sequence types (`seq(T)`) rather than standard fixed-shape tensors.

Sources:
- [onnx/defs/sequence/defs.cc:1-50]()

### Optional Operations
Optional operators handle conditional existence of inputs or outputs (`Optional`, `OptionalGetElement`, `OptionalHasElement`).
- **Implementation File**: `onnx/defs/optional/defs.cc`
- **Characteristics**: Operates on ONNX optional types (`optional(T)`), supporting unassigned or nullable tensor structures.

Sources:
- [onnx/defs/optional/defs.cc:1-40]()

## Conclusion

ONNX operator definitions leverage a standardized C++ schema registry (`OpSchemaRegistry`) across distinct functional files under `onnx/defs/`. By combining rich type constraints, shape inference lambdas, partial data propagators, and function bodies, ONNX provides rigorous static validation and dynamic flexibility across all operator categories.

Sources:
- [onnx/defs/schema.h:109-245]()
- [onnx/defs/tensor/defs.cc:22-75]()

---

# Page: Type and Shape Inference

# Type and Shape Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/defs/math/utils.cc](onnx/defs/math/utils.cc)
- [onnx/defs/math/utils.h](onnx/defs/math/utils.h)
- [onnx/defs/sequence/utils.cc](onnx/defs/sequence/utils.cc)
- [onnx/defs/shape_inference.cc](onnx/defs/shape_inference.cc)
- [onnx/defs/shape_inference.h](onnx/defs/shape_inference.h)
- [onnx/defs/tensor/utils.cc](onnx/defs/tensor/utils.cc)
- [onnx/defs/tensor/utils.h](onnx/defs/tensor/utils.h)
- [onnx/shape_inference/implementation.cc](onnx/shape_inference/implementation.cc)
- [onnx/shape_inference/implementation.h](onnx/shape_inference/implementation.h)
- [tests/python/shape_inference_test.py](tests/python/shape_inference_test.py)

</details>



## Purpose and Scope

This document details the type and shape inference system in ONNX (`onnx/shape_inference/`), which automatically computes and propagates tensor data types, element types, and multidimensional shapes across intermediate and output values in an ONNX graph. Shape inference runs statically at compile/model-loading time, enabling validation, optimization, and execution planning without executing the underlying operators.

For information about operator schema definitions that register these inference functions, see [Operator Schema Registry](#3.1). For model validation utilizing inferred types, see [Model Validation and Checking](#4.2).

Sources: [onnx/defs/shape_inference.h:26-38](), [onnx/shape_inference/implementation.h:22-28]()

---

## Core Concepts

Type and shape inference operates across two primary domains:
1. **Type Inference**: Determines whether a value is a tensor, sparse tensor, sequence, map, or optional structure, along with its specific element type (`elem_type` such as `TensorProto::FLOAT` or `TensorProto::INT64`) [onnx/shape_inference/implementation.cc:29-67](), [onnx/defs/shape_inference.cc:21-112]().
2. **Shape Inference**: Computes the rank and individual dimension sizes (`TensorShapeProto_Dimension`) for tensor values [onnx/defs/shape_inference.h:21](). Dimensions can be concrete integers (`dim_value`), symbolic parameters (`dim_param`), or completely unknown [onnx/shape_inference/implementation.h:54-63]().

Key mechanisms supporting inference include:
- **Forward Propagation**: Processes nodes in topological order, flowing known types and shapes from inputs to outputs [onnx/shape_inference/implementation.cc:400-1200]().
- **Symbolic Dimensions**: Tracks unknown or parametric dimensions (e.g., batch sizes like `"N"` or sequence lengths like `"seq_len"`) via `SymbolTable` [onnx/defs/shape_inference.h:41-51](), [onnx/shape_inference/implementation.h:29-93]().
- **Data Propagation (Partial Evaluation)**: Statically evaluates shape-computing operations (like `Shape`, `Slice`, `Concat`) to materialize constant values needed for downstream shape inference [onnx/defs/shape_inference.h:132-152]().
- **Strict vs. Permissive Error Handling**: Controlled by `ShapeInferenceOptions::error_mode`, determining whether non-fatal or schema-level inference violations throw `InferenceError` [onnx/defs/shape_inference.h:26-38]().

Sources: [onnx/defs/shape_inference.h:21-51](), [onnx/shape_inference/implementation.cc:75-107]()

---

## Architecture Overview & Code Entity Mapping

The inference system connects natural language architectural concepts directly to C++ classes and functions within the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_API["Python Shape Inference API"]
        NL_CORE["C++ Core Graph Engine"]
        NL_CTX["Inference Context"]
        NL_SCHEMA["OpSchema Inference Function"]
    end

    subgraph "CodeEntitySpace"
        CE_API["onnx::shape_inference::InferShapes()<br/>onnx/shape_inference/implementation.cc"]
        CE_CORE["onnx::shape_inference::GraphInferencerImpl<br/>onnx/shape_inference/implementation.h"]
        CE_CTX["onnx::InferenceContextImpl<br/>onnx/shape_inference/implementation.h"]
        CE_SCHEMA["onnx::OpSchema::TypeAndShapeInferenceFunction<br/>onnx/defs/schema.h"]
    end

    NL_API --> CE_API
    NL_CORE --> CE_CORE
    NL_CTX --> CE_CTX
    NL_SCHEMA --> CE_SCHEMA
```
*Figure: Bridging Natural Language Space to Code Entity Space for Type and Shape Inference.*

Sources: [onnx/defs/shape_inference.h:92-112](), [onnx/shape_inference/implementation.h:148-169]()

---

## The Inference Process and Graph Traversal

The core entry point for graph-level shape inference is `InferShapes()`, implemented via `GraphInferencerImpl` [onnx/shape_inference/implementation.h:148-162]().

```mermaid
graph TD
    Start["InferShapes(ModelProto/GraphProto)"] --> Init["Initialize SymbolTableImpl<br/>onnx/shape_inference/implementation.h"]
    Init --> Topo["Topological Sort of Graph Nodes"]
    Topo --> Loop{"More Nodes?"}
    Loop -->|Yes| NextNode["Retrieve NodeProto and OpSchema"]
    NextNode --> HasFunc{"Has Function Body?"}
    HasFunc -->|Yes| Expand["Expand Function and Infer Subgraph"]
    HasFunc -->|No| CreateCtx["Create InferenceContextImpl<br/>onnx/shape_inference/implementation.h"]
    Expand --> CreateCtx
    CreateCtx --> InvokeFn["Invoke TypeAndShapeInferenceFunction<br/>onnx/defs/shape_inference.h"]
    InvokeFn --> DataProp{"Data Propagation Enabled?"}
    DataProp -->|Yes| InvokeData["Invoke DataPropagationFunction"]
    DataProp -->|No| Merge["Call checkShapesAndTypes()<br/>onnx/shape_inference/implementation.cc"]
    InvokeData --> Merge
    Merge --> Loop
    Loop -->|No| Done["Return Inferred Model"]
```
*Figure: Shape Inference Algorithm Flow.*

Sources: [onnx/shape_inference/implementation.cc:1-163](), [onnx/shape_inference/implementation.h:29-93]()

---

## InferenceContext API and Context Implementations

The `InferenceContext` interface exposes methods for an operator's inference function to inspect inputs, attributes, and write out inferred output types [onnx/defs/shape_inference.h:92-130]().

```mermaid
classDiagram
    class InferenceContext {
        <<interface>>
        +getAttribute(string) const AttributeProto*
        +getNumInputs() size_t
        +getInputType(size_t) const TypeProto*
        +hasInput(size_t) bool
        +getInputData(size_t) const TensorProto*
        +getNumOutputs() size_t
        +getOutputType(size_t) TypeProto*
        +hasOutput(size_t) bool
        +getGraphAttributeInferencer(string) GraphInferencer*
        +getInputSparseData(size_t) const SparseTensorProto*
        +getSymbolicInput(size_t) const TensorShapeProto*
    }

    class InferenceContextImpl {
        -node_proto_: NodeProto&
        -value_types_: unordered_map
        -input_data_by_name_: unordered_map
        +getNumInputs() size_t
        +getInputType(size_t) const TypeProto*
        +getOutputType(size_t) TypeProto*
    }

    InferenceContext <|.. InferenceContextImpl
```
*Figure: Inheritance relationship for `InferenceContext` and `InferenceContextImpl`.*

Sources: [onnx/defs/shape_inference.h:92-130](), [onnx/shape_inference/implementation.h:164-169]()

---

## Registering and Implementing Inference Functions

Operators register their type and shape inference routines directly inside their `OpSchema` definitions [onnx/defs/math/utils.cc:77-141]().

### Example: TopK Inference
The `TopK` operator demonstrates dynamic shape calculation based on runtime input values (`K`) and attributes (`axis`) [onnx/defs/math/utils.cc:77-141]():

```cpp
.TypeAndShapeInferenceFunction([](InferenceContext& ctx) {
  // Type inference:
  propagateElemTypeFromInputToOutput(ctx, 0, 0);
  updateOutputElemType(ctx, 1, TensorProto::INT64);
  // Shape inference:
  if (!hasInputShape(ctx, 0))
    return;
  const auto& input_shape = getInputShape(ctx, 0);
  int64_t rank = input_shape.dim_size();
  int64_t axis = getAttribute(ctx, "axis", -1);
  if (axis < 0)
    axis += rank;
  if (axis < 0 || axis >= rank) {
    fail_shape_inference("Invalid value for attribute axis");
  }
  // ... checks and result shape construction ...
});
```

Sources: [onnx/defs/math/utils.cc:77-141](), [onnx/defs/sequence/utils.cc:45-158]()

---

## Symbolic Shape Handling and SymbolTable

Symbolic shape dimensions (such as batch axes) are managed via `SymbolTable` and its concrete implementation `SymbolTableImpl` [onnx/defs/shape_inference.h:41-51](), [onnx/shape_inference/implementation.h:29-93]().

```cpp
class SymbolTableImpl : public SymbolTable {
 public:
  SymbolTableImpl() = default;

  void addFromGraph(const GraphProto& g) override {
    AddExistingSymbolicDims(g.input());
    AddExistingSymbolicDims(g.output());
    AddExistingSymbolicDims(g.value_info());
  }
  
  std::string createNew(const std::string& symbol_prefix) override {
    std::string newSymbol;
    do {
      newSymbol = symbol_prefix + std::to_string(index_++</i>);
    } while (existing_symbols.count(newSymbol) > 0);
    existing_symbols.insert(newSymbol);
    return newSymbol;
  }
  // ...
};
```

Sources: [onnx/shape_inference/implementation.h:29-93]()

---

## Data Propagation and Partial Evaluation

Data propagation computes statically-known intermediate values (stored as `TensorShapeProto` representations) to resolve dependent shapes (e.g., for `Reshape` or `Slice`) [onnx/defs/shape_inference.h:132-152]().

```cpp
struct DataPropagationContext {
  virtual const AttributeProto* getAttribute(const std::string& name) const = 0;
  virtual size_t getNumInputs() const = 0;
  virtual const TypeProto* getInputType(size_t index) const = 0;
  virtual size_t getNumOutputs() const = 0;
  virtual const TypeProto* getOutputType(size_t index) const = 0;
  virtual ~DataPropagationContext() = default;
  virtual const TensorShapeProto* getInputData(size_t index) = 0;
  virtual void addOutputData(size_t index, TensorShapeProto&& tp) = 0;
};
```

Sources: [onnx/defs/shape_inference.h:132-152]()

---

## Python API Integration

The Python module `onnx.shape_inference` exposes C++ shape inference capabilities to Python users and testing scripts [tests/python/shape_inference_test.py:87-130]().

```python
import onnx.shape_inference

# Infer shapes on a model proto
inferred_model = onnx.shape_inference.infer_shapes(
    model,
    check_type=False,
    strict_mode=True,
    data_prop=False
)
```

Sources: [tests/python/shape_inference_test.py:87-130]()

---

## Testing Shape Inference

Shape inference routines are thoroughly tested under `tests/python/shape_inference_test.py`, verifying edge cases such as excessive rank inputs, empty graphs, and transpose/matmul schema correctness [tests/python/shape_inference_test.py:87-190]().

Sources: [tests/python/shape_inference_test.py:87-190]()

---

# Page: Data Propagation and Partial Evaluation

# Data Propagation and Partial Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/defs/data_propagators.h](onnx/defs/data_propagators.h)
- [onnx/defs/shape_inference.cc](onnx/defs/shape_inference.cc)
- [onnx/defs/shape_inference.h](onnx/defs/shape_inference.h)
- [onnx/shape_inference/implementation.cc](onnx/shape_inference/implementation.cc)
- [onnx/shape_inference/implementation.h](onnx/shape_inference/implementation.h)

</details>



## Purpose and Scope

This page explains ONNX's data propagation system, also known as constant folding, which computes statically-known tensor values during shape inference. This mechanism enables more precise shape inference by evaluating constant expressions at compile time, particularly for operators whose output shapes depend on computed input values (like `Reshape`, `Expand`, and `Slice`).

For general information about type and shape inference, see [Type and Shape Inference](#3.3). For operator schema definitions and registration, see [Operator Schema Registry](#3.1).

Sources: `[onnx/shape_inference/implementation.h:22-28]()`, `[onnx/defs/shape_inference.h:28-38]()`

---

## Overview

Data propagation is a partial evaluation mechanism that works alongside shape inference to compute constant values during graph analysis. When enabled, it allows the inference system to:

1. **Compute concrete tensor values** from operators like `Shape` and `ConstantOfShape`
2. **Propagate these values** through operations like arithmetic and type conversions
3. **Use computed values** to infer shapes for operators like `Reshape` whose output shapes depend on runtime-computed inputs
4. **Improve shape inference precision** by resolving shape dependencies that would otherwise be unknown

This is particularly critical for modern neural network architectures where shapes are often computed dynamically within the graph rather than being static attributes.

Sources: `[onnx/shape_inference/implementation.h:22-28]`, `[onnx/defs/shape_inference.h:28-38]()`

---

## Architecture

### Core Components

```mermaid
graph TB
    subgraph "ShapeInference Engine"
        SI["GraphInferencerImpl"]
        OPT["ShapeInferenceOptions"]
    end
    
    subgraph "Data Propagation System"
        DPC["DataPropagationContext"]
        DVM["DataValueMap"]
        TSP["TensorShapeProto"]
    end
    
    subgraph "Operator Schema System"
        OPSCHEMA["OpSchema"]
        PDPF["DataPropagationFunction"]
        TSIF["InferenceFunction"]
    end
    
    subgraph "Helper Functions"
        PROP["PropagateShapeDataFromInputToOutput"]
        GATHER["GatherOp13DataPropagator"]
    end
    
    SI -->|"creates"| DPC
    OPT -->|"enables"| SI
    DPC -->|"reads/writes"| DVM
    DVM -->|"stores values as"| TSP
    
    OPSCHEMA -->|"registers"| PDPF
    OPSCHEMA -->|"also has"| TSIF
    PDPF -->|"receives"| DPC
    
    PDPF -->|"uses"| PROP
    PDPF -->|"uses"| GATHER
    
    PROP -->|"updates"| DVM
    GATHER -->|"updates"| DVM
```
*Diagram 1: Data Propagation Architecture and Code Entity Mapping*

Sources: `[onnx/defs/shape_inference.h:26-38]`, `[onnx/shape_inference/implementation.h:22-28]`, `[onnx/shape_inference/implementation.h:95-146]()`

---

### DataPropagationContext Interface

The `DataPropagationContext` class provides the interface for operators to access statically-known input values and produce output values during propagation.

```mermaid
classDiagram
    class DataPropagationContext {
        +getInputData(size_t index)* TensorShapeProto*
        +addOutputData(size_t index, TensorShapeProto&&)* void
        +getNumInputs()* size_t
        +getNumOutputs()* size_t
        +getInputType(size_t index)* TypeProto*
        +getOutputType(size_t index)* TypeProto*
    }
    
    class TensorShapeProto {
        +dim_size() int
        +dim(int i) Dimension
        +add_dim() Dimension*
    }
    
    class DataPropagationFunction {
        <<function>>
        +operator()(DataPropagationContext&) void
    }
    
    DataPropagationContext --> TensorShapeProto : "returns"
    DataPropagationFunction --> DataPropagationContext : "receives"
```
*Diagram 2: DataPropagationContext Class Relationships*

**Key Methods:**
- `getInputData(index)`: Retrieves statically-known value for input tensor at given index (`[onnx/defs/shape_inference.h:150]()`)
- `addOutputData(index, value)`: Stores computed output value for downstream propagation (`[onnx/defs/shape_inference.h:151]()`)

Sources: `[onnx/defs/shape_inference.h:143-152]()`

---

## Data Flow Through the System

### Propagation Pipeline

```mermaid
flowchart TD
    START["GraphWithNodes"]
    ENABLE{"enable_data_propagation"}
    NODE["ProcessNode"]
    HASPDPF{"HasDataPropagationFunction"}
    GETINPUT["getInputData"]
    HASINPUT{"InputDataExists"}
    EXECUTE["ExecuteDataPropagationFunction"]
    STORE["addOutputData"]
    NEXTNODE["NextNode"]
    USESHAPE["SymbolicShapeInference"]

    START --> ENABLE
    ENABLE -->|"No"| NEXTNODE
    ENABLE -->|"Yes"| NODE
    NODE --> HASPDPF
    HASPDPF -->|"No"| NEXTNODE
    HASPDPF -->|"Yes"| GETINPUT
    GETINPUT --> HASINPUT
    HASINPUT -->|"No"| NEXTNODE
    HASINPUT -->|"Yes"| EXECUTE
    EXECUTE --> STORE
    STORE --> NEXTNODE
    NEXTNODE --> USESHAPE
```
*Diagram 3: Propagation Pipeline Flow*

Sources: `[onnx/shape_inference/implementation.cc]()`, `[onnx/defs/shape_inference.h:28-38]()`

---

## Operator-Specific Implementations

### Shape Operator and Helpers

The data propagation system utilizes helper functions defined in `[onnx/defs/data_propagators.h]()` to implement specific operator data propagation semantics.

```mermaid
flowchart LR
    INPUT["InputTensorX"]
    GATHER_FUNC["GatherOp13DataPropagator"]
    PROP_FUNC["PropagateShapeDataFromInputToOutput"]
    DVM["DataValueMap"]

    INPUT --> PROP_FUNC
    INPUT --> GATHER_FUNC
    PROP_FUNC --> DVM
    GATHER_FUNC --> DVM
```
*Diagram 4: Data Propagation Helpers Flow*

Sources: `[onnx/defs/data_propagators.h:13-86]()`

---

## Value Representation

### Using TensorShapeProto for Values

ONNX reuses the `TensorShapeProto` message to represent constant tensor values, not just shapes. This design choice enables efficient storage and avoids creating new protobuf message types.

```mermaid
graph LR
    subgraph "TensorShapeProto"
        TSP["TensorShapeProto"]
        D0["dim[0]"]
        D1["dim[1]"]
        TSP --> D0
        TSP --> D1
    end
    
    subgraph "Interpretation"
        SHAPE["ShapeDimensions"]
        VALUES["OneDimensionalTensorValues"]
        SHAPE -.->|"interpretation1"| TSP
        VALUES -.->|"interpretation2"| TSP
    end
```
*Diagram 5: TensorShapeProto Value Representation*

Sources: `[onnx/shape_inference/implementation.h:22-28]()`

---

## Enabling Data Propagation

### Configuration

Data propagation is controlled by the `ShapeInferenceOptions` structure (`[onnx/defs/shape_inference.h:26-38]()`):

```mermaid
classDiagram
    class ShapeInferenceOptions {
        +bool check_type
        +int error_mode
        +bool enable_data_propagation
        +ShapeInferenceOptions(bool, int, bool)
    }
    
    class GraphInferencerImpl {
        +GraphInferencerImpl(GraphProto& g, GraphInferenceContext& context, const ShapeInferenceOptions& options)
    }
    
    ShapeInferenceOptions --* GraphInferencerImpl : "configures"
```
*Diagram 6: ShapeInferenceOptions Configuration*

Sources: `[onnx/defs/shape_inference.h:26-38]`, `[onnx/shape_inference/implementation.h:148-162]()`

---

## Limitations and Constraints

1. **Integer Values Only**: `TensorShapeProto` representation is limited to integer dimensions (`[onnx/shape_inference/implementation.h:22-28]()`).
2. **1D Tensors Only**: Data propagation primarily handles 1D shape tensors.
3. **No Control Flow**: Does not propagate through `If`, `Loop`, or `Scan` operators across subgraph boundaries.

Sources: `[onnx/shape_inference/implementation.h:22-28]()`

---

## Testing Data Propagation

Tests verify that data propagation correctly computes constant values during inference execution (`[onnx/shape_inference/implementation.cc]()`).

Sources: `[onnx/shape_inference/implementation.cc]()`

---

# Page: Function Bodies and Operator Composition

# Function Bodies and Operator Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/common/model_helpers.cc](onnx/common/model_helpers.cc)
- [onnx/common/model_helpers.h](onnx/common/model_helpers.h)
- [onnx/common/proto_util.h](onnx/common/proto_util.h)
- [onnx/common/status.cc](onnx/common/status.cc)
- [onnx/common/status.h](onnx/common/status.h)
- [onnx/defs/function.cc](onnx/defs/function.cc)
- [onnx/defs/function.h](onnx/defs/function.h)
- [onnx/inliner.py](onnx/inliner.py)
- [onnx/inliner/inliner.h](onnx/inliner/inliner.h)
- [onnx/onnx_cpp2py_export/inliner.pyi](onnx/onnx_cpp2py_export/inliner.pyi)
- [tests/cpp/inliner_test.cc](tests/cpp/inliner_test.cc)
- [tests/python/inliner_test.py](tests/python/inliner_test.py)

</details>



This page describes how ONNX operators can be defined in terms of other operators using **function bodies**. This mechanism allows complex operators to be specified as compositions of simpler primitive operators, enabling operator expansion, optimization, and portability across different ONNX implementations.

For information about operator schema definitions, see [Operator Schema Registry](#3.1). For shape and type inference, see [Type and Shape Inference](#3.3).

## Overview

Function bodies provide a way to define operators by composing other operators rather than implementing them natively. When an operator has a function body, ONNX tools can:

- **Expand** the operator into its constituent operations during model optimization using `FunctionExpandHelper` [onnx/defs/function.h:20-24]()
- **Inline** the function during compilation or execution using the inliner API [onnx/inliner/inliner.h:50-80]()
- **Provide reference implementations** for testing and validation
- **Enable portability** by allowing backends to either implement the high-level operator directly or use the function expansion

Function bodies come in two forms:
1. **Static function bodies**: Fixed composition that applies to all uses of the operator
2. **Context-dependent function bodies**: Composition varies based on operator attributes, input types, or other context via `ContextDependentFunctionBodyBuilder` [onnx/defs/schema.h:94-95]()

```mermaid
graph TB
    OpSchema["OpSchema"]
    StaticFB["FunctionProto"]
    ContextDepFB["ContextDependentFunctionBodyBuilder"]
    FBContext["FunctionBodyBuildContext"]
    GeneratedFB["FunctionProto"]
    Expansion["FunctionExpandHelper"]
    
    OpSchema -->|"FunctionBody()"| StaticFB
    OpSchema -->|"SetContextDependentFunctionBodyBuilder()"| ContextDepFB
    ContextDepFB --> FBContext
    FBContext --> GeneratedFB
    StaticFB --> Expansion
    GeneratedFB --> Expansion
```

**Diagram: Function Body Architecture**

Sources: [onnx/defs/schema.h:29-95](), [onnx/defs/function.h:19-24]()

## Static Function Bodies and Builder Utilities

Static function bodies are defined directly in the operator schema using a fixed ONNX function representation. The composition is specified once and applies uniformly to all uses of the operator. 

The C++ codebase provides helper utilities in `FunctionBodyHelper` and `FunctionBuilder` to programmatically or textually construct function bodies [onnx/defs/function.h:26-104]().

### FunctionBodyHelper and NodeDef

`FunctionBodyHelper` provides `BuildNodes()` and `BuildFunctionProto()` to transform a vector of `NodeDef` structures into standard `NodeProto` instances or populate a `FunctionProto` [onnx/defs/function.cc:123-177]().

```mermaid
graph LR
    NodeDef["FunctionBodyHelper::NodeDef"]
    BuildNodes["FunctionBodyHelper::BuildNodes"]
    BuildProto["FunctionBodyHelper::BuildFunctionProto"]
    NodeProto["NodeProto Vector"]
    FunctionProto["FunctionProto"]
    
    NodeDef --> BuildNodes
    BuildNodes --> NodeProto
    NodeDef --> BuildProto
    BuildProto --> FunctionProto
```

**Diagram: Function Construction Data Flow**

Sources: [onnx/defs/function.h:40-104](), [onnx/defs/function.cc:123-177]()

### FunctionBuilder Interface

The `FunctionBuilder` class parses ONNX textual syntax strings via `OnnxParser` or constructs constant tensors using `Const()` and `Const1D()` [onnx/defs/function.h:106-197]().

```cpp
FunctionBuilder builder(functionProto);
builder
    .Const1D("zero", 0.0f)
    .Add("casted = CastLike(zero, X)")
    .Add("output = Max(X, casted)");
```

Sources: [onnx/defs/function.h:106-197]()

## Context-Dependent Function Bodies

Context-dependent function bodies are generated dynamically based on operator attributes, input types, or shapes.

### Build Context Interface

The `FunctionBodyBuildContext` abstract interface and its concrete implementation `FunctionBodyBuildContextImpl` provide access to the evaluation context:

| Method | Purpose |
|--------|---------|
| `getAttribute(name)` | Access operator attribute values [onnx/defs/schema.h:35-45]() |
| `hasInput(index)` | Check if optional input is provided [onnx/defs/schema.h:47-49]() |
| `hasOutput(index)` | Check if optional output is present [onnx/defs/schema.h:51-53]() |
| `getInputType(index)` | Access input type information [onnx/defs/schema.h:55-58]() |

Sources: [onnx/defs/schema.h:29-89]()

## Function Expansion, Inlining, and Renaming

When expanding or inlining functions, ONNX uses `FunctionExpandHelper` to map formal inputs and outputs of a `FunctionProto` to the actual inputs and outputs of a `NodeProto`, generating unique names for intermediate variables via `InternalTensorNameGenerator` [onnx/defs/function.cc:14-121]().

```mermaid
graph TB
    ModelProto["ModelProto"]
    InlineFunc["inliner::InlineLocalFunctions"]
    Renamer["inliner::Renamer"]
    GraphProto["GraphProto"]
    
    ModelProto --> InlineFunc
    InlineFunc --> Renamer
    Renamer --> GraphProto
```

**Diagram: Inlining and Renaming Execution Path**

Sources: [onnx/inliner/inliner.h:50-142](), [onnx/inliner.py:11-27]()

### Inliner API and Python Bindings

The C++ inliner namespace `ONNX_NAMESPACE::inliner` defines functions such as:
- `InlineSelectedFunctions(ModelProto& model, const FunctionIdSet& to_inline, const ISchemaRegistry* schema_registry)` [onnx/inliner/inliner.h:50]()
- `InlineSelectedLocalFunctions(ModelProto& model, const FunctionIdSet& to_inline)` [onnx/inliner/inliner.h:65]()
- `InlineLocalFunctions(ModelProto& model, bool convert_version)` [onnx/inliner/inliner.h:80]()

The `inliner::Renamer` class manages variable name scoping and binding during function inlining [onnx/inliner/inliner.h:89-142]().

Python wrappers in `onnx/inliner.py` expose these capabilities through `inline_local_functions()` and `inline_selected_functions()` by communicating with the underlying C++ extension module `onnx.onnx_cpp2py_export.inliner` [onnx/inliner.py:11-60](), [onnx/onnx_cpp2py_export/inliner.pyi:1-26]().

Sources: [onnx/inliner/inliner.h:16-142](), [onnx/inliner.py:1-60](), [onnx/onnx_cpp2py_export/inliner.pyi:1-26]()

## Proto Utilities for Functions

Identifiers for functions and call-sites are managed by helper utilities in `onnx/common/proto_util.h`:

- `GetFunctionImplId(const std::string& domain, const std::string& op, const std::string& overload)` constructs unique string keys [onnx/common/proto_util.h:27-31]().
- `GetFunctionImplId(const FunctionProto& function)` [onnx/common/proto_util.h:33-35]()
- `GetCalleeId(const NodeProto& node)` retrieves the target function identifier from a call node [onnx/common/proto_util.h:37-40]().

Sources: [onnx/common/proto_util.h:1-41]()

## Best Practices

1. **Keep functions simple**: Prefer direct composition of primitive operators.
2. **Minimize context dependencies**: Static functions are easier to optimize and inline than context-dependent functions.
3. **Use the inliner test suite**: Validate custom function expansions using `tests/cpp/inliner_test.cc` and `tests/python/inliner_test.py`.

Sources: [tests/cpp/inliner_test.cc:1-227](), [tests/python/inliner_test.py:1-184]()

---

# Page: Traditional ML Operators

# Traditional ML Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Changelog-ml.md](docs/Changelog-ml.md)
- [docs/Operators-ml.md](docs/Operators-ml.md)
- [onnx/defs/gen_doc.py](onnx/defs/gen_doc.py)
- [onnx/defs/traditionalml/defs.cc](onnx/defs/traditionalml/defs.cc)
- [onnx/defs/traditionalml/old.cc](onnx/defs/traditionalml/old.cc)

</details>



This page documents the Traditional Machine Learning (ML) operators in ONNX, which provide support for classical machine learning algorithms beyond deep neural networks. These operators are defined in the `ai.onnx.ml` domain and include classifiers, regressors, transformers, and preprocessing operations commonly used in scikit-learn and other traditional ML frameworks.

For information about standard neural network operators in the `ai.onnx` domain, see [Operator Definitions and Categories](#3.2). For the operator schema registry system that manages all operators, see [Operator Schema Registry](#3.1).

## Overview and Domain

Traditional ML operators are defined in a separate domain (`ai.onnx.ml`) from standard ONNX operators and are conditionally compiled based on the `ONNX_ML` build flag. This separation allows ONNX implementations to include or exclude traditional ML support based on their requirements.

**Key Characteristics:**
- **Domain**: `ai.onnx.ml` (distinct from `ai.onnx` default domain)
- **Operator Count**: ~20+ operators covering classification, regression, and feature transformation
- **Conditional Compilation**: Protected by `#ifdef ONNX_ML` preprocessor directives
- **Opset Versioning**: Currently at version 5 for the ML domain
- **Use Cases**: Scikit-learn model conversion, classical ML pipelines, feature engineering

```mermaid
graph TB
    subgraph "ONNX_ML Domain Architecture"
        MLFlag["ONNX_ML Build Flag<br/>#ifdef ONNX_ML"]
        MLDomain["ONNX_ML_DOMAIN<br/>ai.onnx.ml"]
        
        subgraph "Operator Definition"
            DefFile["onnx/defs/traditionalml/defs.cc"]
            OldDef["onnx/defs/traditionalml/old.cc"]
            Macro["ONNX_ML_OPERATOR_SET_SCHEMA"]
            Utils["onnx/defs/traditionalml/utils.h"]
        end
        
        subgraph "Operator Categories"
            Classifiers["Classifiers<br/>LinearClassifier<br/>SVMClassifier<br/>TreeEnsembleClassifier"]
            Regressors["Regressors<br/>LinearRegressor<br/>SVMRegressor<br/>TreeEnsembleRegressor"]
            Transformers["Transformers<br/>Normalizer<br/>Scaler<br/>Binarizer<br/>OneHotEncoder"]
            Utilities["Utilities<br/>ArrayFeatureExtractor<br/>FeatureVectorizer<br/>CategoryMapper<br/>LabelEncoder"]
        end
        
        subgraph "Registration System"
            Registry["OpSchemaRegistry<br/>Domain: ai.onnx.ml"]
            OpSet["OpSet_Onnx_ml_ver1-5"]
        end
        
        subgraph "Generated Documentation"
            OpDoc["docs/Operators-ml.md"]
            ChangeDoc["docs/Changelog-ml.md"]
            GenScript["onnx/defs/gen_doc.py"]
        end
        
        MLFlag --> DefFile
        MLFlag --> OldDef
        DefFile --> Macro
        OldDef --> Macro
        Macro --> Classifiers
        Macro --> Regressors
        Macro --> Transformers
        Macro --> Utilities
        
        MLDomain --> Registry
        Classifiers --> Registry
        Regressors --> Registry
        Transformers --> Registry
        Utilities --> Registry
        
        Registry --> OpSet
        Registry --> GenScript
        GenScript --> OpDoc
        GenScript --> ChangeDoc
    end
```

**Diagram: Traditional ML Operators Architecture**

Sources: [onnx/defs/traditionalml/defs.cc:1-160](), [onnx/defs/traditionalml/old.cc:1-148](), [onnx/defs/gen_doc.py:17-38]()

## Operator Categories

Traditional ML operators are organized into four primary categories based on their functionality:

| Category | Operators | Purpose |
|----------|-----------|---------|
| **Classifiers** | `LinearClassifier`, `SVMClassifier`, `TreeEnsembleClassifier` | Binary and multi-class classification with probability scores |
| **Regressors** | `LinearRegressor`, `SVMRegressor`, `TreeEnsembleRegressor` | Continuous value prediction |
| **Feature Transformers** | `Normalizer`, `Scaler`, `Binarizer`, `OneHotEncoder`, `Imputer` | Data preprocessing and normalization |
| **Utilities** | `ArrayFeatureExtractor`, `FeatureVectorizer`, `CategoryMapper`, `LabelEncoder`, `DictVectorizer`, `ZipMap`, `CastMap` | Feature extraction, encoding, and format conversion |

### Classifiers and Regressors

```mermaid
graph TB
    subgraph "Classification and Regression Operators"
        Input["Input Features<br/>X: tensor(float/double/int)"]
        
        subgraph "Linear Models"
            LinearClass["LinearClassifier<br/>coefficients, intercepts<br/>multi_class, classlabels"]
            LinearReg["LinearRegressor<br/>coefficients, intercepts<br/>targets"]
        end
        
        subgraph "SVM Models"
            SVMClass["SVMClassifier<br/>kernel_type, kernel_params<br/>support_vectors, coefficients"]
            SVMReg["SVMRegressor<br/>kernel_type: LINEAR, POLY, RBF, SIGMOID<br/>n_supports"]
        end
        
        subgraph "Tree Models"
            TreeClass["TreeEnsembleClassifier<br/>nodes_*: tree structure arrays<br/>class_*, classlabels<br/>post_transform: NONE, SOFTMAX, LOGISTIC"]
            TreeReg["TreeEnsembleRegressor<br/>n_targets, aggregate_function<br/>base_values"]
        end
        
        subgraph "Outputs"
            ClassOut["Classification Outputs<br/>Y: predicted class<br/>Z: class probabilities"]
            RegOut["Regression Output<br/>Y: predicted values"]
        end
        
        Input --> LinearClass
        Input --> LinearReg
        Input --> SVMClass
        Input --> SVMReg
        Input --> TreeClass
        Input --> TreeReg
        
        LinearClass --> ClassOut
        SVMClass --> ClassOut
        TreeClass --> ClassOut
        
        LinearReg --> RegOut
        SVMReg --> RegOut
        TreeReg --> RegOut
    end
```

**Diagram: Classifier and Regressor Operator Flow**

Sources: [onnx/defs/traditionalml/defs.cc:1-160](), [onnx/defs/traditionalml/old.cc:53-148](), [docs/Operators-ml.md:21-33]()

## Schema Definition System

Traditional ML operators use the same schema definition system as standard operators but with domain-specific macros and registration:

```mermaid
graph LR
    subgraph "Schema Definition Components"
        MacroDef["ONNX_ML_OPERATOR_SET_SCHEMA<br/>name, version"]
        OpSchemaBuilder["OpSchema Builder<br/>.SetDoc()<br/>.Input()<br/>.Output()<br/>.Attr()<br/>.TypeConstraint()"]
        TypeInfer["TypeAndShapeInferenceFunction<br/>propagateElemTypeFromInputToOutput<br/>updateOutputShape"]
    end
    
    subgraph "Registration Flow"
        Registry["OpSchemaRegistry<br/>registerOpSchema()"]
        Domain["ONNX_ML_DOMAIN = 'ai.onnx.ml'"]
        OpSet["OpSet_Onnx_ml_ver1<br/>OpSet_Onnx_ml_ver2<br/>...<br/>OpSet_Onnx_ml_ver5"]
    end
    
    MacroDef --> OpSchemaBuilder
    OpSchemaBuilder --> TypeInfer
    TypeInfer --> Registry
    Domain --> Registry
    Registry --> OpSet
```

**Diagram: ML Operator Schema Registration Flow**

### Key Schema Components

Each traditional ML operator schema includes:

1. **Operator Metadata**
   - Name and version (opset version)
   - Domain (`ONNX_ML_DOMAIN`)
   - Documentation string

2. **Inputs and Outputs**
   - Type constraints (e.g., `tensor(float)`, `tensor(int64)`)
   - Shape specifications
   - Optional/variadic flags

3. **Attributes**
   - Model parameters (e.g., coefficients, kernel parameters)
   - Configuration options (e.g., `post_transform`, `kernel_type`)
   - Default values

4. **Type and Shape Inference Functions**
   - Compute output types from input types
   - Propagate or compute output shapes
   - Validate attribute values

Sources: [onnx/defs/traditionalml/defs.cc:18-78](), [onnx/defs/gen_doc.py:103-142]()

## Feature Transformation Operators

These operators handle data preprocessing, normalization, and feature engineering:

| Operator | Purpose | Key Attributes |
|----------|---------|----------------|
| `Normalizer` | Normalize vectors using L1, L2, or Max norm | `norm: 'MAX', 'L1', 'L2'` |
| `Scaler` | Linear scaling: `Y = (X - offset) * scale` | `scale`, `offset` arrays |
| `Binarizer` | Threshold-based binarization | `threshold` (default: 0.0) |
| `Imputer` | Replace missing values | `imputed_value_floats/ints` |
| `OneHotEncoder` | Categorical to one-hot encoding | `cats_int64s`, `cats_strings`, `zeros` |
| `LabelEncoder` | Map labels to numeric indices | `keys_*`, `values_*`, `default_*` |

### Example: Binarizer Operator

The `Binarizer` operator demonstrates typical preprocessing structure in `onnx/defs/traditionalml/defs.cc`:

**Inputs:**
- `X`: Data to be binarized (type: `T`)

**Outputs:**
- `Y`: Binarized output data (type: `T`)

**Attributes:**
- `threshold`: Values greater than this are mapped to 1, others to 0 (default: `0.f`)

**Type Constraints:**
- `T`: `tensor(float)`, `tensor(double)`, `tensor(int64)`, `tensor(int32)`

Sources: [onnx/defs/traditionalml/defs.cc:80-92](), [docs/Operators-ml.md:96-130]()

## Utility Operators

```mermaid
graph TB
    subgraph "Utility Operator Patterns"
        subgraph "Feature Extraction"
            ArrayFE["ArrayFeatureExtractor<br/>X: data tensor<br/>Y: indices tensor(int64)<br/>→ Z: selected features"]
            FeatVec["FeatureVectorizer<br/>Multiple inputs X1, X2, ...<br/>inputdimensions attribute<br/>→ Y: concatenated vector"]
        end
        
        subgraph "Mapping and Encoding"
            CatMap["CategoryMapper<br/>X: input categories<br/>cats_*, default_* attributes<br/>→ Y: mapped values"]
            LabelEnc["LabelEncoder<br/>X: labels<br/>keys_*, values_* attributes<br/>→ Y: encoded indices"]
            CastMap["CastMap<br/>X: map input<br/>cast_to, map_form attributes<br/>→ Y: tensor or sequence"]
        end
        
        subgraph "Format Conversion"
            DictVec["DictVectorizer<br/>X: map(string/int64, *)<br/>→ Y: tensor representation"]
            ZipMap["ZipMap<br/>X: class probabilities<br/>classlabels_* attribute<br/>→ Z: sequence of maps"]
        end
    end
```

**Diagram: Utility Operator Categories**

### ArrayFeatureExtractor

Selects elements from input tensors based on indices - commonly used after classifiers to extract specific features:

- **Operation**: `Z = X[..., Y]` (applies indices to last axis)
- **Shape Inference**: Output rank = input rank, last dimension = total indices
- **Use Case**: Extracting specific class probabilities or feature subsets

### CastMap

Converts a map to a tensor. The map key must be an `int64` and values are ordered in ascending order based on the key:

- **Attributes**: `cast_to` (`TO_FLOAT`, `TO_STRING`, `TO_INT64`), `map_form` (`DENSE`, `SPARSE`), `max_map`
- **Type Constraints**: Map input `T1` to tensor output `T2`

Sources: [onnx/defs/traditionalml/defs.cc:18-141](), [docs/Changelog-ml.md:81-124]()

## Build Configuration and Conditional Compilation

Traditional ML operators are controlled by the `ONNX_ML` preprocessor flag and environment variables:

```mermaid
graph TB
    subgraph "Build System Integration"
        CMake["CMakeLists.txt<br/>ONNX_ML option"]
        GenProto["gen_proto.py<br/>ONNX_ML environment variable"]
        
        subgraph "Source Files"
            DefCC["defs/traditionalml/defs.cc<br/>#ifdef ONNX_ML<br/>operator definitions<br/>#endif"]
            OldCC["defs/traditionalml/old.cc<br/>#ifdef ONNX_ML<br/>legacy operator definitions<br/>#endif"]
        end
        
        subgraph "Registration"
            Registry["OpSchemaRegistry<br/>Domain: ai.onnx.ml<br/>Version: 1-5"]
            InitFunc["RegisterOnnxMLOperatorSetSchema()"]
        end
        
        CMake --> GenProto
        CMake --> DefCC
        CMake --> OldCC
        DefCC --> Registry
        OldCC --> Registry
    end
```

**Diagram: Build Configuration Flow**

### Build Flags

| Flag | Default | Effect |
|------|---------|--------|
| `ONNX_ML` | ON | Includes traditional ML operators in build |
| `ONNX_ML=0` (env) | N/A | Excludes ML operators from protocol buffer generation |

### Code Structure

**Conditional Compilation Pattern:**
```cpp
#ifdef ONNX_ML
namespace ONNX_NAMESPACE {
  ONNX_ML_OPERATOR_SET_SCHEMA(OperatorName, version, OpSchema()...);
}
#endif
```

Sources: [onnx/defs/traditionalml/defs.cc:15-16](), [onnx/defs/gen_doc.py:24-25]()

## Tree Ensemble Operators

Tree ensemble operators (`TreeEnsembleClassifier`, `TreeEnsembleRegressor`) deserve special attention due to their complexity in handling decision trees and forest structures.

### Tree Structure Representation

Trees are encoded using parallel attribute arrays:

| Attribute | Type | Description |
|-----------|------|-------------|
| `nodes_treeids` | `list of ints` | Tree ID for each node |
| `nodes_nodeids` | `list of ints` | Node ID within tree |
| `nodes_featureids` | `list of ints` | Feature index for split |
| `nodes_modes` | `list of strings` | Branch mode: `BRANCH_LEQ`, `BRANCH_LT`, `BRANCH_GTE`, etc. |
| `nodes_values` | `list of floats` | Split threshold values |
| `nodes_truenodeids` | `list of ints` | True branch destination |
| `nodes_falsenodeids` | `list of ints` | False branch destination |
| `nodes_missing_value_tracks_true` | `list of ints` | Missing value handling |

### Leaf Values and Class Labels

- `class_treeids`, `class_nodeids`, `class_ids`, `class_weights` define weights and IDs for classification leaves [onnx/defs/traditionalml/old.cc:102-105]()
- `classlabels_strings` or `classlabels_int64s` define output classes [onnx/defs/traditionalml/old.cc:107-117]()
- `post_transform` attribute supports `'NONE'`, `'SOFTMAX'`, `'LOGISTIC'`, `'SOFTMAX_ZERO'`, or `'PROBIT'` [onnx/defs/traditionalml/old.cc:119-123]()

Sources: [onnx/defs/traditionalml/old.cc:53-140](), [docs/Operators-ml.md:29-31]()

## Type Constraints and Inference

Traditional ML operators have specific type constraint patterns and custom inference lambdas:

### Common Type Patterns

1. **Flexible Numeric Input:**
   - `T`: `tensor(float)`, `tensor(double)`, `tensor(int64)`, `tensor(int32)`
   - Used by: `Binarizer`, `LinearClassifier`, `SVMClassifier`

2. **String or Integer Keys:**
   - Maps and categorical operators support both string and integer keys
   - `CategoryMapper`, `LabelEncoder`, `CastMap`

3. **Shape Inference Example (`ArrayFeatureExtractor`):**
   - Propagates input element type from input 0 to output 0 [onnx/defs/traditionalml/defs.cc:26-27]()
   - Computes output shape dimensions based on input ndim and index tensor shape [onnx/defs/traditionalml/defs.cc:36-73]()

Sources: [onnx/defs/traditionalml/defs.cc:26-78](), [onnx/defs/traditionalml/old.cc:43-51]()

## Opset Versioning

The `ai.onnx.ml` domain follows its own opset versioning independent of the standard `ai.onnx` domain:

| ML Opset Version | Key Changes | Operators |
|-----------------|-------------|-----------|
| **1** | Initial release | `ArrayFeatureExtractor`, `Binarizer`, `CastMap`, `CategoryMapper`, `LinearClassifier`, `TreeEnsembleClassifier-1` |
| **2** | Updates to `LabelEncoder` and classifiers | Type constraint expansion |
| **3** | Enhanced `TreeEnsembleClassifier` version 3 | Additional aggregation functions |
| **4** | `LabelEncoder` version 4 updates | Improved type flexibility |
| **5** | Current version | Latest refinements for `TreeEnsemble` and classifiers |

Sources: [docs/Operators-ml.md:12-32](), [docs/Changelog-ml.md:11-21]()

## Documentation Generation

Traditional ML operator documentation is auto-generated using `onnx/defs/gen_doc.py`:

```mermaid
graph LR
    subgraph "Documentation Generation Pipeline"
        Schema["OpSchemaRegistry<br/>ai.onnx.ml domain"]
        GenDoc["onnx/defs/gen_doc.py<br/>collect ML schemas"]
        
        subgraph "Generated Files"
            OpML["docs/Operators-ml.md<br/>Current operator docs"]
            ChangeML["docs/Changelog-ml.md<br/>Version history"]
        end
        
        subgraph "Content Sources"
            DocStrings["SetDoc() strings<br/>from schema definitions"]
            Snippets["Test snippets<br/>backend test cases"]
        end
        
        Schema --> GenDoc
        DocStrings --> GenDoc
        Snippets --> GenDoc
        
        GenDoc --> OpML
        GenDoc --> ChangeML
    end
```

**Diagram: ML Operator Documentation Generation**

**Key Functions:**
- `should_render_domain(domain, output)`: Filters ML vs. standard operators based on output filename (`-ml`) [onnx/defs/gen_doc.py:33-38]()
- `format_name_with_domain(domain, schema_name)`: Prefixes operators with `ai.onnx.ml.` [onnx/defs/gen_doc.py:40-43]()

Sources: [onnx/defs/gen_doc.py:17-52](), [docs/Operators-ml.md:1-5]()

## Integration with Standard Operators

Traditional ML operators integrate with the broader ONNX ecosystem:

**Model Composition:**
- ML operators can be combined with standard neural network operators in the same model
- Requires specifying opset imports for both `ai.onnx` and `ai.onnx.ml` domains

**Shared Infrastructure:**
- Type and shape inference system ([Type and Shape Inference](#3.3))
- Schema registry ([Operator Schema Registry](#3.1))
- Model validation and checking ([Model Validation and Checking](#4.2))
- Protocol buffer serialization ([Protocol Buffer Schema](#2.1))

Sources: [onnx/defs/traditionalml/defs.cc:1-15](), [onnx/defs/schema.h:1-200]()

---

# Page: Proto Utilities for Tensors and Attributes

# Proto Utilities for Tensors and Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/common/file_utils.h](onnx/common/file_utils.h)
- [onnx/common/path.h](onnx/common/path.h)
- [onnx/defs/attr_proto_util.cc](onnx/defs/attr_proto_util.cc)
- [onnx/defs/attr_proto_util.h](onnx/defs/attr_proto_util.h)
- [onnx/defs/tensor_proto_util.cc](onnx/defs/tensor_proto_util.cc)
- [onnx/defs/tensor_proto_util.h](onnx/defs/tensor_proto_util.h)
- [onnx/defs/tensor_util.cc](onnx/defs/tensor_util.cc)
- [onnx/defs/tensor_util.h](onnx/defs/tensor_util.h)

</details>



## Purpose and Scope
This section documents the low-level C++ helper utilities (`tensor_proto_util`, `tensor_util`, `attr_proto_util`, and related data type/file helpers) used throughout ONNX operator definitions, shape inference, and graph manipulation. These utilities bridge C++ data structures with Protocol Buffer definitions (`TensorProto`, `AttributeProto`), handle raw byte decoding, endianness conversion, path handling, and attribute construction.

---

## 1. Tensor Protocol Buffer Utilities (`tensor_proto_util`)
The `tensor_proto_util` module provides helper functions to convert native C++ types into `TensorProto` objects and to parse packed raw data or typed fields back into C++ vectors.

### Key Functions and Templates
* `RawDataElementCount(...)`: Validates that a tensor's `raw_data` size matches the expected number of elements derived from its dimensions (`dims`), supporting an `exact_fit` flag [onnx/defs/tensor_proto_util.cc:16-35](), [onnx/defs/tensor_proto_util.h:31]().
* `ToTensor<T>(...)`: Template functions converting scalars or `std::vector<T>` into a populated `TensorProto` [onnx/defs/tensor_proto_util.h:18-22](), [onnx/defs/tensor_proto_util.cc:37-56]().
* `ParseData(...)` & `ParseRawData<T>(...)`: Decodes tensor data from protocol buffers. `ParseRawData` copies bytes safely (handling potential unalignment) and performs endianness swapping if the host processor is big-endian [onnx/defs/tensor_proto_util.h:25-53](), [onnx/defs/tensor_proto_util.cc:58-100]().

```mermaid
graph TD
    A["TensorProtoInput"] --> B["RawDataElementCount"]
    B --> C{{"IsExactFit / Size Valid?"}}
    C -- "Yes" --> D["ParseRawData<T>"]
    C -- "No" --> E["fail_shape_inference"]
    D --> F["is_processor_little_endian"]
    F -- "Big Endian" --> G["std::reverse Bytes"]
    F -- "Little Endian" --> H["Return std::vector<T>"]
    G --> H
```
*Sources: [onnx/defs/tensor_proto_util.cc:16-100](), [onnx/defs/tensor_proto_util.h:18-53]()*

---

## 2. In-Memory Tensor Parsing (`tensor_util`)
While `tensor_proto_util` operates on protobuf messages, `tensor_util` provides parsing utilities for the in-memory `Tensor` abstraction (`onnx/common/tensor.h`).

### Implementation Details
The `ParseData<T>(const Tensor* tensor)` function extracts typed data from an in-memory `Tensor` [onnx/defs/tensor_util.h:13-15](), [onnx/defs/tensor_util.cc:15-54](). If the tensor stores raw bytes, it verifies alignment, resizes the target vector, copies the byte buffer, and performs big-endian byte-swapping if necessary.

| Function Signature | Source File | Description |
| :--- | :--- | :--- |
| `std::vector<T> ParseData(const Tensor* tensor)` | `[onnx/defs/tensor_util.h:13-15]()` | Parses an in-memory `Tensor` into a vector of arithmetic type `T`. |

```mermaid
graph TD
    A["TensorPtr(Tensor)"] --> B{{"tensor->is_raw_data()"}}
    B -- "False" --> C["Fetch typed_data directly"]
    B -- "True" --> D["Copy byte-wise into std::vector"]
    D --> E{{"is_processor_little_endian()"}}
    E -- "False" --> F["std::reverse each element"]
    E -- "True" --> G["Return vector"]
    F --> G
```
*Sources: [onnx/defs/tensor_util.cc:15-54](), [onnx/defs/tensor_util.h:13-15]()*

---

## 3. Attribute Protocol Buffer Utilities (`attr_proto_util`)
The `attr_proto_util` library provides overloaded `MakeAttribute` builder functions and `MakeRefAttribute` helpers to construct `AttributeProto` instances conveniently within operator schemas, optimizers, and function bodies.

### Key Builders
* `MakeAttribute(std::string attr_name, ...)`: Overloaded for scalar types (`float`, `int64_t`, `int`, `std::string`, `TensorProto`, `GraphProto`, `TypeProto`) and vector lists (`std::vector<float>`, `std::vector<int64_t>`, `std::vector<std::string>`, etc.) [onnx/defs/attr_proto_util.h:14-26](), [onnx/defs/attr_proto_util.cc:13-57]().
* `MakeRefAttribute(...)`: Creates reference attributes used in function bodies to forward attributes from parent nodes to subgraph/function nodes [onnx/defs/attr_proto_util.h:32-42](), [onnx/defs/attr_proto_util.cc:58-71]().

```mermaid
graph TD
    A["CallerInvocation"] --> B["MakeAttribute"]
    B --> C{{"Type Dispatch"}}
    C -- "Float/Int/String" --> D["ADD_BASIC_ATTR_IMPL"]
    C -- "Tensor/Graph/TypeProto" --> E["ADD_ATTR_IMPL"]
    C -- "Vector Lists" --> F["ADD_LIST_ATTR_IMPL"]
    D --> G["AttributeProto"]
    E --> G
    F --> G
```
*Sources: [onnx/defs/attr_proto_util.cc:13-71](), [onnx/defs/attr_proto_util.h:14-42]()*

---

## 4. Data Type Utilities and File/Path Helpers
Operator definitions and proto loaders rely on auxiliary helpers for data type string conversions and multiplatform file operations.

* **Data Type Utilities**: Handled via `Utils::DataTypeUtils::ToDataTypeString` to convert enum values into readable representations for error messages [onnx/defs/tensor_proto_util.cc:68]().
* **File & Path Helpers**: `LoadProtoFromPath` reads binary or text protobuf files from disk using robust multiplatform path handling (`utf8_to_path`, `path_to_utf8`) [onnx/common/file_utils.h:18-52](), [onnx/common/path.h:73-88]().

```mermaid
graph TD
    A["FilePath(std::string)"] --> B["utf8_to_path"]
    B --> C["std::filesystem::path"]
    C --> D["LoadProtoFromPath"]
    D --> E["std::fstream binary read"]
    E --> F["ParseProtoFromBytes"]
    F --> G["Initialized Proto Object"]
```
*Sources: [onnx/common/file_utils.h:18-52](), [onnx/common/path.h:73-88](), [onnx/defs/tensor_proto_util.cc:58-71]*

---

# Page: Python API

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

# Page: Helper Functions for Model Creation

# Helper Functions for Model Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docsgen/source/api/external_data_helper.md](docs/docsgen/source/api/external_data_helper.md)
- [docs/docsgen/source/api/helper.md](docs/docsgen/source/api/helper.md)
- [docs/docsgen/source/api/numpy_helper.md](docs/docsgen/source/api/numpy_helper.md)
- [docs/docsgen/source/api/parser.md](docs/docsgen/source/api/parser.md)
- [docs/docsgen/source/api/reference.md](docs/docsgen/source/api/reference.md)
- [docs/docsgen/source/api/shape_inference.md](docs/docsgen/source/api/shape_inference.md)
- [onnx/__init__.py](onnx/__init__.py)
- [onnx/checker.py](onnx/checker.py)
- [onnx/external_data_helper.py](onnx/external_data_helper.py)
- [onnx/helper.py](onnx/helper.py)
- [onnx/model_container.py](onnx/model_container.py)
- [onnx/numpy_helper.py](onnx/numpy_helper.py)
- [onnx/onnx_cpp2py_export/checker.pyi](onnx/onnx_cpp2py_export/checker.pyi)
- [onnx/serialization.py](onnx/serialization.py)
- [tests/python/helper_test.py](tests/python/helper_test.py)
- [tests/python/numpy_helper_test.py](tests/python/numpy_helper_test.py)
- [tests/python/parser_test.py](tests/python/parser_test.py)

</details>



The ONNX helper module provides a comprehensive Python API for programmatically constructing, inspecting, and manipulating ONNX models and their intermediate representation (IR) protobuf structures. Located primarily in `onnx/helper.py` [onnx/helper.py:1-215]() with NumPy conversion utilities in `onnx/numpy_helper.py` [onnx/numpy_helper.py:1-188](), these builder functions abstract away raw protocol buffer boilerplate. This page documents the core builder functions: `make_model()`, `make_graph()`, `make_node()`, `make_tensor()`, `make_attribute()`, and related builders.

---

## Overview of Model Creation Architecture

The builder functions map directly to ONNX protocol buffer messages (`ModelProto`, `GraphProto`, `NodeProto`, `TensorProto`, `ValueInfoProto`, and `AttributeProto`). 

**Diagram: Code Entity Mapping for Helper Builders**
```mermaid
graph TD
    subgraph "onnx/helper.py"
        HM["make_model()"] --> MP["ModelProto"]
        HG["make_graph()"] --> GP["GraphProto"]
        HN["make_node()"] --> NP["NodeProto"]
        HT["make_tensor()"] --> TP["TensorProto"]
        HVI["make_tensor_value_info()"] --> VIP["ValueInfoProto"]
        HA["make_attribute()"] --> AP["AttributeProto"]
        HOP["make_opsetid()"] --> OSP["OperatorSetIdProto"]
    end
    subgraph "onnx/numpy_helper.py"
        NHA["numpy_helper.from_array()"] --> TP
    end
    MP --> GP
    GP --> NP
    GP --> VIP
    GP --> TP
    NP --> AP
```
Sources: [onnx/helper.py:136-182](), [onnx/helper.py:185-212](), [onnx/numpy_helper.py:1-35]()

---

## Bottom-Up Construction Workflow

Models are constructed bottom-up: individual tensor constants and attributes are created first, assembled into computational nodes (`NodeProto`), grouped into a computational graph (`GraphProto`), and finally wrapped in a `ModelProto` with operator set imports and metadata.

**Diagram: Bottom-Up Construction Flow via Code Entities**
```mermaid
graph TB
    subgraph "Step 1: Data & Attributes"
        T["numpy_helper.from_array() / helper.make_tensor()"] --> TP["TensorProto"]
        A["helper.make_attribute()"] --> AP["AttributeProto"]
    end
    subgraph "Step 2: Type Inference Info"
        VI["helper.make_tensor_value_info()"] --> VIP["ValueInfoProto"]
    end
    subgraph "Step 3: Operations"
        TP --> N["helper.make_node()"]
        AP --> N
        N --> NP["NodeProto"]
    end
    subgraph "Step 4: Graph Assembly"
        NP --> G["helper.make_graph()"]
        VIP --> G
        TP --> G
        G --> GP["GraphProto"]
    end
    subgraph "Step 5: Model Packaging"
        GP --> M["helper.make_model()"]
        OS["helper.make_opsetid()"] --> M
        M --> Model["ModelProto"]
    end
```
Sources: [onnx/helper.py:136-327](), [onnx/numpy_helper.py:1-50]()

---

## Core Model Builder Functions

### `make_model()`
Constructs a `ModelProto` container.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:294-327]()
- **Parameters:**
  - `graph` (`GraphProto`): The main computational graph.
  - `**kwargs`: Metadata properties and attributes (e.g., `producer_name`, `model_version`, `doc_string`).
  - `opset_imports` (`Sequence[OperatorSetIdProto]`): Operator sets imported by the model.
  - `functions` (`Sequence[FunctionProto]`): Model-local function definitions.

### `make_graph()`
Assembles nodes, inputs, outputs, and initializers into a graph structure.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:203-212]()
- **Parameters:**
  - `nodes` (`Sequence[NodeProto]`): Computational operations.
  - `name` (`str`): Graph identifier.
  - `inputs` (`Sequence[ValueInfoProto]`): Graph input declarations.
  - `outputs` (`Sequence[ValueInfoProto]`): Graph output declarations.
  - `initializer` (`Sequence[TensorProto] | None`): Constant weight/bias tensors.
  - `value_info` (`Sequence[ValueInfoProto] | None`): Intermediate tensor type information.

### `make_node()`
Creates an operator instance within a graph.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:136-182]()
- **Parameters:**
  - `op_type` (`str`): Operator type name (e.g., `"Conv"`, `"Relu"`).
  - `inputs` (`Sequence[str]`): Input tensor names.
  - `outputs` (`Sequence[str]`): Output tensor names.
  - `domain` (`str | None`): Operator domain (default `""` for standard ONNX).
  - `**kwargs`: Operator attributes.

### `make_tensor()`
Creates a `TensorProto` from raw values, lists, or byte sequences.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:390-505]()
- **Parameters:**
  - `name` (`str`): Tensor name.
  - `data_type` (`int`): ONNX data type enum (`TensorProto.FLOAT`, etc.).
  - `dims` (`Sequence[int]`): Tensor shape dimensions.
  - `vals`: List of numbers, bytes, or numpy arrays.
  - `raw` (`bool`): Whether `vals` represents pre-serialized raw bytes.

### `make_tensor_value_info()`
Declares tensor type and shape metadata for inputs, outputs, or intermediate values.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:784-827]()
- **Parameters:**
  - `name` (`str`): Value name.
  - `elem_type` (`int`): `TensorProto` data type.
  - `shape` (`Sequence[str | int | None] | None`): Dimensions (concrete integers, symbolic strings, or `None`).

### `make_attribute()`
Constructs an `AttributeProto` representing operator or graph attributes.
- **File / Line Reference:** `onnx/helper.py` [onnx/helper.py:627-719]()
- **Parameters:**
  - `key` (`str`): Attribute name.
  - `value` (`Any`): Python value (inferred type).
  - `attr_type` (`int | None`): Explicit attribute type override.

Sources: [onnx/helper.py:136-327](), [onnx/helper.py:627-719](), [onnx/helper.py:784-827]()

---

## NumPy Integration and Tensors

For efficient tensor creation from NumPy arrays, `onnx.numpy_helper.from_array()` should be utilized instead of manual list flattening in `make_tensor()`.

- **`numpy_helper.from_array(arr, name)`**: Converts a `numpy.ndarray` into a `TensorProto`, automatically handling numeric dtypes, string arrays, float8 variants (`ml_dtypes`), and sub-byte packed types (e.g., `INT4`, `UINT4`, `INT2`, `UINT2`) [onnx/numpy_helper.py:1-188]().
- **`numpy_helper.to_array(tensor)`**: Recovers a NumPy array from a `TensorProto` [tests/python/numpy_helper_test.py:14-29]().

Sources: [onnx/numpy_helper.py:1-188](), [tests/python/numpy_helper_test.py:14-29]()

---

## Validation and Versioning Utilities

### Model Checking via `checker`
Once constructed via helper functions, models must be validated using `onnx.checker.check_model()` [onnx/checker.py:120-168]().

```python
import onnx
from onnx import helper, checker, TensorProto

X = helper.make_tensor_value_info("X", TensorProto.FLOAT, [1, 3])
Y = helper.make_tensor_value_info("Y", TensorProto.FLOAT, [1, 3])
node = helper.make_node("Relu", ["X"], ["Y"])
graph = helper.make_graph([node], "simple_graph", [X], [Y])
model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)])

checker.check_model(model)
```
Sources: [onnx/checker.py:120-168](), [onnx/helper.py:136-327]()

### Version Resolution: `find_min_ir_version_for()`
Determines the minimum ONNX IR version required for a given set of operator set imports [onnx/helper.py:108-134]().
- **Parameters:** `opsetidlist` (`Sequence[OperatorSetIdProto]`), `ignore_unknown` (`bool`) [onnx/helper.py:108-110]().
- **Usage:** Consults `VERSION_TABLE` to resolve backward and forward compatibility bounds [onnx/helper.py:45-81]().

Sources: [onnx/helper.py:45-134]()

---

# Page: Model Validation and Checking

# Model Validation and Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/checker.cc](onnx/checker.cc)
- [onnx/checker.h](onnx/checker.h)
- [onnx/proto_utils.h](onnx/proto_utils.h)
- [onnx/py_utils.h](onnx/py_utils.h)
- [tests/python/checker_test.py](tests/python/checker_test.py)
- [tests/python/external_data_test.py](tests/python/external_data_test.py)

</details>



## Purpose and Scope

This document details the ONNX model validation and checking architecture, which guarantees that ONNX models adhere strictly to the ONNX Intermediate Representation (IR) specification and operator semantics. The checker validates structural integrity, protocol buffer conformance, data types, IR version compatibility, Single Static Assignment (SSA) properties, topological ordering, and operator schemas across multiple hierarchical levels—from individual attributes and tensors to complete graphs, local functions, and models.

For model creation utilities, see [Helper Functions for Model Creation](#4.1). For shape inference mechanisms used during validation, see [Type and Shape Inference](#3.3).

---

## Validation Architecture and System-to-Code Mapping

The validation system spans a Python API wrapper layer (`onnx/checker.py`) and a high-performance C++ backend (`onnx/checker.cc`, `onnx/checker.h`). Python API calls serialize protocol buffer objects to byte streams or pass file paths directly to the C++ bindings exposed via `onnx_cpp2py_export.checker`.

### Diagram: Validation System to Code Entity Mapping

```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        PyModelCheck["Model Validation API"]
        PyGraphCheck["Graph & Node Checking"]
        CppValidation["C++ Validation Logic"]
        SchemaRegistry["Operator Schema Registry"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CheckModelPython["onnx.checker.check_model()<br/>onnx/checker.py"]
        CheckNodeGraph["checker.check_node()<br/>checker.check_graph()<br/>onnx/checker.py"]
        CppCheckerImpl["ONNX_NAMESPACE::checker::check_model()<br/>onnx/checker.cc:179-188"]
        CppContext["ONNX_NAMESPACE::checker::CheckerContext<br/>onnx/checker.h:40-103"]
        LexicalScope["ONNX_NAMESPACE::checker::LexicalScopeContext<br/>onnx/checker.h:105-145"]
        OpSchemaReg["ONNX_NAMESPACE::OpSchemaRegistry<br/>onnx/defs/schema.h"]
        ValError["ONNX_NAMESPACE::checker::ValidationError<br/>onnx/checker.h:21-36"]
    end

    PyModelCheck --> CheckModelPython
    PyGraphCheck --> CheckNodeGraph
    CheckModelPython --> CppCheckerImpl
    CheckNodeGraph --> CppCheckerImpl
    CppCheckerImpl --> CppContext
    CppCheckerImpl --> LexicalScope
    CppCheckerImpl --> OpSchemaReg
    CppCheckerImpl --> ValError
```

**Sources:** `onnx/checker.py:1-167](), [onnx/checker.h:1-202](), [onnx/checker.cc:1-1933]()`

---

## Validation Hierarchy and Component Flow

The C++ backend executes validation recursively across nested protobuf structures using specialized validation routines.

### Diagram: Component Validation Flow and Code Entities

```mermaid
flowchart TB
    subgraph Code_Execution ["Code Entity Validation Pipeline"]
        ModelProtoEntry["ModelProto input<br/>check_model()<br/>onnx/checker.cc:179"]
        GraphProtoCheck["GraphProto validation<br/>check_graph()<br/>onnx/checker.cc:579"]
        LocalFuncCheck["FunctionProto validation<br/>check_model_local_functions()<br/>onnx/checker.h:171"]
        NodeProtoCheck["NodeProto validation<br/>check_node()<br/>onnx/checker.cc:530"]
        AttrProtoCheck["AttributeProto validation<br/>check_attribute()<br/>onnx/checker.h:154"]
        TensorProtoCheck["TensorProto validation<br/>check_tensor()<br/>onnx/checker.h:149"]
        ValueInfoCheck["ValueInfoProto validation<br/>check_value_info()<br/>onnx/checker.h:148"]
    end

    ModelProtoEntry --> GraphProtoCheck
    ModelProtoEntry --> LocalFuncCheck
    GraphProtoCheck --> NodeProtoCheck
    GraphProtoCheck --> TensorProtoCheck
    GraphProtoCheck --> ValueInfoCheck
    NodeProtoCheck --> AttrProtoCheck
    AttrProtoCheck --> TensorProtoCheck
    AttrProtoCheck --> GraphProtoCheck
```

**Sources:** `onnx/checker.h:148-160](), [onnx/checker.cc:179-1933]()`

---

## Validation Rules and Constraints

### Model-Level Validation
The function `check_model()` validates:
1. **IR Version**: Model `ir_version` must be supported and less than or equal to the library's `Version::IR_VERSION` `[onnx/checker.h:147]`.
2. **Opset Imports**: For IR version $\ge 3$, opset imports must be explicitly specified; for IR $< 3$, opset imports must remain empty.
3. **Model-Local Functions**: Validates all embedded `FunctionProto` definitions and checks for function call cycles via `check_function_call_cycles()` `[onnx/checker.h:177]`.

### Graph-Level Validation and Lexical Scope
The `check_graph()` implementation enforces structural rules and builds a `LexicalScopeContext` `[onnx/checker.h:105]` to track visible names across nested graph scopes:
- **Single Static Assignment (SSA)**: Every value name must be defined at most once within a graph scope.
- **Topological Ordering**: Nodes must appear in an order where all input names have been previously defined in the lexical scope or graph inputs/initializers.
- **Initializer Rules**: For IR $\le 3$, initializers must match graph inputs; for IR $\ge 4$, initializers can define independent constants or match input names to provide default values `[onnx/checker.cc:608-644]`.

### Node-Level Validation
The `check_node()` routine verifies:
- Non-empty `op_type` and non-empty input/output lists where required.
- Domain presence against `CheckerContext::get_opset_imports()` `[onnx/checker.h:48]`.
- Schema existence via `OpSchemaRegistry::Instance()->GetSchema(...)` `[onnx/checker.h:99]`.
- Schema-based verification using `schema->Verify(node)`.

### Attribute and Tensor Validation
- **Attributes**: Must have a valid `name`, matching type discriminators, and single active value fields `[onnx/checker.cc:428-516]`.
- **Tensors**: Validates that `data_type` is set and supported for the given IR version (`min_ir_version_for_data_type`) `[onnx/checker.cc:80-105]`. External data storage references are validated for required `location` keys `[onnx/checker.cc:78-206]`.
- **Sparse Tensors**: Validates non-zero elements (`NNZ`), rank, index data types (`INT64`), and sorted index layouts `[onnx/checker.cc:306-424]`.

---

## Validation Context and Configuration

Validation is parameterized by `CheckerContext` `[onnx/checker.h:40]`:

| Context Property | C++ Getter / Setter | Purpose |
|------------------|---------------------|---------|
| IR Version | `get_ir_version()`, `set_ir_version()` | Sets target IR version for checks |
| Opset Imports | `get_opset_imports()`, `set_opset_imports()` | Map of domain names to version numbers |
| Main Graph Flag | `is_main_graph()`, `set_is_main_graph()` | Differentiates main graphs from subgraphs |
| Schema Registry | `get_schema_registry()`, `set_schema_registry()` | Operator schema provider (`ISchemaRegistry`) |
| Model Directory | `get_model_dir()`, `set_model_dir()` | Base path for resolving external data files |

**Sources:** `onnx/checker.h:40-103]()`

---

## Error Handling

When validation fails, the C++ backend invokes `fail_check(...)` `[onnx/checker.h:38]`, which throws a `ValidationError` exception derived from `std::runtime_error` `[onnx/checker.h:21]`:

```cpp
#define fail_check(...) ONNX_THROW_EX(ONNX_NAMESPACE::checker::ValidationError(ONNX_NAMESPACE::MakeString(__VA_ARGS__)))
```

Python catch blocks intercept `ValidationError` and expose descriptive error strings containing the violated constraint, node name, and field context `[onnx/checker.py:20]`, `[tests/python/checker_test.py:77]`.

---

## Python API Usage Examples

```python
import onnx
from onnx import checker, helper, TensorProto

# Construct and check an individual node
node = helper.make_node("Relu", ["X"], ["Y"], name="test_relu")
checker.check_node(node)

# Complete model validation with full type/shape checks
model = onnx.load("model.onnx")
checker.check_model(model, full_check=True)

# Large models (>2GB) validation via file path
checker.check_model("large_model.onnx", skip_opset_compatibility_check=False)
```

**Sources:** `onnx/checker.py:55-167]`, `tests/python/checker_test.py:61-179]()`

---

**Sources:** `onnx/checker.cc:1-1934]`, `onnx/checker.h:1-203]`, `onnx/proto_utils.h:1-71]`, `onnx/py_utils.h:1-36]`, `tests/python/checker_test.py:1-2013]`, `tests/python/external_data_test.py:1-1579]()`

---

# Page: NumPy Conversion and Data Handling

# NumPy Conversion and Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/__init__.py](onnx/__init__.py)
- [onnx/checker.py](onnx/checker.py)
- [onnx/external_data_helper.py](onnx/external_data_helper.py)
- [onnx/helper.py](onnx/helper.py)
- [onnx/model_container.py](onnx/model_container.py)
- [onnx/numpy_helper.py](onnx/numpy_helper.py)
- [onnx/onnx_cpp2py_export/checker.pyi](onnx/onnx_cpp2py_export/checker.pyi)
- [onnx/serialization.py](onnx/serialization.py)
- [tests/python/helper_test.py](tests/python/helper_test.py)
- [tests/python/numpy_helper_test.py](tests/python/numpy_helper_test.py)
- [tests/python/parser_test.py](tests/python/parser_test.py)

</details>



## Purpose and Scope

This document describes the NumPy conversion and data handling functionality in ONNX, which provides bidirectional conversion between NumPy arrays and ONNX protobuf tensor representations. The `onnx.numpy_helper` module is the primary interface for these operations, enabling Python users to work with ONNX tensors using familiar NumPy arrays, extended data types via `ml_dtypes`, and sub-byte type packing.

For information about creating ONNX models and tensors using higher-level helper functions, see [Helper Functions for Model Creation](#4.1). For details on loading and saving complete models with external data, see [Loading and Saving Models](#4.6).

Sources: `[onnx/numpy_helper.py:1-188]()`, `[onnx/helper.py:1-135]()`

---

## Conversion Architecture

The conversion system bridges NumPy's in-memory array representation with ONNX's serialized `TensorProto` format, handling data type mappings, byte ordering, sub-byte packing, and special encoding requirements through specific code entities in `onnx.numpy_helper`.

### System Overview and Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NP["NumPyArray"]
        ML["MLTypes"]
    end

    subgraph "CodeEntitySpace[onnx/numpy_helper.py]"
        FROM["from_array()"]
        TO["to_array()"]
        P4["_pack_4bitx2()"]
        U4["_unpack_4bit()"]
        P2["_pack_2bitx4()"]
        U2["_unpack_2bit()"]
        P6["_pack_6bit()"]
        U6["_unpack_6bit()"]
        F8["to_float8e8m0()"]
    end

    subgraph "ProtobufSpace[onnx.onnx_pb]"
        TP["TensorProto"]
    end

    NP --> FROM
    ML --> FROM
    FROM --> P4
    FROM --> P2
    FROM --> P6
    FROM --> F8
    P4 --> TP
    P2 --> TP
    P6 --> TP
    TP --> TO
    TO --> U4
    TO --> U2
    TO --> U6
    U4 --> NP
    U2 --> NP
    U6 --> NP
    TO --> NP
```

Sources: `[onnx/numpy_helper.py:22-188]()`, `[onnx/helper.py:344-505]()`

---

## Core Conversion Functions

### from_array: NumPy to TensorProto

The `from_array()` function converts a NumPy array into a `TensorProto` message. This is the primary entry point for embedding NumPy data into ONNX models.

**Implementation Details:**
- **Data Type Detection**: Automatically maps NumPy `dtype` to ONNX `TensorProto` data type using `helper.np_dtype_to_tensor_dtype()`.
- **String Handling**: Detects object or string dtypes, flattens array, encodes as UTF-8 bytes.
- **Low-bit Packing**: Automatically invokes specialized packing routines for sub-byte data types.
- **Storage Format**: Uses the `raw_data` field (binary format) for efficiency.
- **Byte Order**: Ensures little-endian byte ordering via `tobytes_little_endian()`.

Sources: `[onnx/numpy_helper.py:1-188]`, `[onnx/helper.py:344-361]()`

### to_array: TensorProto to NumPy

The `to_array()` function converts a `TensorProto` message into a NumPy array. It handles both raw binary data and typed field representations, supporting external data loading when necessary.

**Implementation Details:**
- **Data Sources**: Reads from `raw_data` field (binary) or typed fields (`float_data`, `int32_data`, etc.).
- **External Data**: Loads external data if `uses_external_data()` returns `True`.
- **Type Mapping**: Uses `helper.tensor_dtype_to_np_dtype()`.
- **Low-bit Unpacking**: Automatically unpacks 4-bit, 2-bit, and 6-bit types using `_unpack_4bit`, `_unpack_2bit`, and `_unpack_6bit`.
- **Byte Order**: Handles big-endian systems by converting from little-endian.

Sources: `[onnx/numpy_helper.py:1-188]`, `[onnx/external_data_helper.py:1-183]()`

---

## Data Type Mapping and Handling

### Standard Type Mapping

The conversion layer maintains bidirectional mappings between NumPy dtypes and ONNX `TensorProto` data types through helper utilities.

| ONNX Type | TensorProto Enum | NumPy dtype | Notes |
|-----------|-----------------|-------------|-------|
| FLOAT | 1 | `np.float32` | 32-bit float |
| UINT8 | 2 | `np.uint8` | Unsigned 8-bit |
| INT8 | 3 | `np.int8` | Signed 8-bit |
| UINT16 | 4 | `np.uint16` | Unsigned 16-bit |
| INT16 | 5 | `np.int16` | Signed 16-bit |
| INT32 | 6 | `np.int32` | Signed 32-bit |
| INT64 | 7 | `np.int64` | Signed 64-bit |
| STRING | 8 | `np.object_` | UTF-8 encoded strings |
| BOOL | 9 | `np.bool_` | Boolean values |
| FLOAT16 | 10 | `np.float16` | IEEE 16-bit float |
| DOUBLE | 11 | `np.float64` | 64-bit double |
| UINT32 | 12 | `np.uint32` | Unsigned 32-bit |
| UINT64 | 13 | `np.uint64` | Unsigned 64-bit |
| COMPLEX64 | 14 | `np.complex64` | Complex 64-bit |
| COMPLEX128 | 15 | `np.complex128` | Complex 128-bit |

Sources: `[onnx/numpy_helper.py:1-188]`, `[onnx/helper.py:1-1389]()`

### Extended Types via ml_dtypes

ONNX supports specialized data types via the `ml_dtypes` package:

| ONNX Type | TensorProto Enum | ml_dtypes dtype | Use Case |
|-----------|-----------------|-----------------|----------|
| BFLOAT16 | 16 | `ml_dtypes.bfloat16` | Brain float for training |
| FLOAT8E4M3FN | 17 | `ml_dtypes.float8_e4m3fn` | 8-bit float, 4-bit exponent |
| FLOAT8E5M2 | 19 | `ml_dtypes.float8_e5m2` | 8-bit float, 5-bit exponent |
| UINT4 | 21 | `ml_dtypes.uint4` | 4-bit unsigned int |
| INT4 | 22 | `ml_dtypes.int4` | 4-bit signed int |
| FLOAT8E8M0 | 23 | `ml_dtypes.float8_e8m0fnu` | Exponent-only float8 |
| UINT2 | 24 | `ml_dtypes.uint2` | 2-bit unsigned int |
| INT2 | 25 | `ml_dtypes.int2` | 2-bit signed int |
| FLOAT4E2M1 | 26 | `ml_dtypes.float4_e2m1fn` | 4-bit float |

**Float8 Conversion:**
The `to_float8e8m0()` function `[onnx/numpy_helper.py:22-65]()` provides specialized conversion for the `FLOAT8E8M0` type:
- **Saturating Cast**: Clamps values to representable range.
- **Rounding Modes**: Supports `"nearest"`, `"up"`, or `"down"` rounding via `round_mode`.
- **Special Values**: Preserves NaN and Infinity.

Sources: `[onnx/numpy_helper.py:22-65]()`, `[onnx/helper.py:422-505]()`

### Sub-Byte and Packed Type Handling

Types with bit widths less than 8 bits require custom packing and unpacking functions defined in `onnx/numpy_helper.py`.

```mermaid
graph TB
    subgraph "CodeEntitySpace[onnx/numpy_helper.py]"
        P4["_pack_4bitx2()"]
        U4["_unpack_4bit()"]
        P2["_pack_2bitx4()"]
        U2["_unpack_2bit()"]
        P6["_pack_6bit()"]
        U6["_unpack_6bit()"]
    end
    
    subgraph "Operation"
        B4["Packs/Unpacks 2 4-bit values per byte"]
        B2["Packs/Unpacks 4 2-bit values per byte"]
        B6["Packs/Unpacks 4 6-bit codes into 3 bytes"]
    end

    P4 --> B4
    U4 --> B4
    P2 --> B2
    U2 --> B2
    P6 --> B6
    U6 --> B6
```

- **4-Bit Packing (`_pack_4bitx2()` / `_unpack_4bit()`)**: Handles 4-bit integer packing into `uint8` arrays `[onnx/numpy_helper.py:68-110]()`.
- **2-Bit Packing (`_pack_2bitx4()` / `_unpack_2bit()`)**: Packs four 2-bit values per byte `[onnx/numpy_helper.py:113-157]()`.
- **6-Bit Packing (`_pack_6bit()` / `_unpack_6bit()`)**: Packs 6-bit codes 4-at-a-time into 3 bytes with LSB-first bit order `[onnx/numpy_helper.py:159-188]()`.

Sources: `[onnx/numpy_helper.py:68-188]()`, `[tests/python/helper_test.py:28-30]()`

---

## Composite Type Conversion

`numpy_helper` also provides conversion for ONNX composite types such as sequences (`SequenceProto`), maps (`MapProto`), and optionals (`OptionalProto`).

- **Sequence Conversion**: `from_list()` and `to_list()` recursively handle nested lists and tensors `[onnx/numpy_helper.py:365-440]()`.
- **Map Conversion**: `from_dict()` and `to_dict()` support integer and string keys mapped to sequence/tensor values `[onnx/numpy_helper.py:443-518]()`.
- **Optional Conversion**: `from_optional()` and `to_optional()` manage `OptionalProto` containers `[onnx/numpy_helper.py:521-594]()`.

Sources: `[onnx/numpy_helper.py:365-594]()`

---

## Usage Patterns and Tests

Unit tests under `tests/python/numpy_helper_test.py` validate round-trip conversions for primitive types, strings, booleans, and dictionaries.

```python
import numpy as np
from onnx import numpy_helper

# Create NumPy array and convert to TensorProto
array = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
tensor_proto = numpy_helper.from_array(array, name="test_tensor")

# Recover NumPy array from TensorProto
recovered = numpy_helper.to_array(tensor_proto)
np.testing.assert_equal(array, recovered)
```

Sources: `[tests/python/numpy_helper_test.py:14-117]()`

---

## Implementation Notes

- **Type Safety**: The conversion layer validates types and raises `TypeError` or `ValueError` upon encountering unsupported dtypes or mismatched protobuf fields `[onnx/numpy_helper.py:1-188]()`.
- **Byte Ordering**: Little-endian encoding guarantees cross-platform determinism `[onnx/numpy_helper.py:286-303]()`.

Sources: `[onnx/numpy_helper.py:1-188]`, `[onnx/helper.py:1-505]()`

---

# Page: Shape Inference API

# Shape Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/backend/test/case/node/groupedmatmul.py](onnx/backend/test/case/node/groupedmatmul.py)
- [onnx/defs/shape_inference.cc](onnx/defs/shape_inference.cc)
- [onnx/defs/shape_inference.h](onnx/defs/shape_inference.h)
- [onnx/shape_inference/implementation.cc](onnx/shape_inference/implementation.cc)
- [onnx/shape_inference/implementation.h](onnx/shape_inference/implementation.h)
- [tests/cpp/function_context_test.cc](tests/cpp/function_context_test.cc)
- [tests/cpp/function_verify_test.cc](tests/cpp/function_verify_test.cc)
- [tests/cpp/shape_inference_test.cc](tests/cpp/shape_inference_test.cc)
- [tests/python/data_propagation_test.py](tests/python/data_propagation_test.py)
- [tests/python/function_inference_test.py](tests/python/function_inference_test.py)
- [tests/python/inference_function_test.py](tests/python/inference_function_test.py)
- [tests/python/shape_inference_test_utils.py](tests/python/shape_inference_test_utils.py)

</details>



The Shape Inference API provides Python and C++ functions for determining the shapes and types of all intermediate and output tensors in an ONNX model. This API enables model validation, optimization, and execution planning by propagating type and shape information through the computational graph.

For details on operator-specific shape inference implementations, see [Type and Shape Inference](#3.3). For model validation that includes shape inference, see [Model Validation and Checking](#4.2).

## Overview

Shape inference analyzes an ONNX model to compute data types and tensor dimensions for all values in the graph. The API provides functions that take a model or graph as input and return an updated version with inferred shape information populated in the `value_info` field.

**Python Shape Inference API Flow (Code Entity Space)**

```mermaid
flowchart TD
    A["User Code\n(infer_shapes)"] --> B["onnx.shape_inference.infer_shapes()\nonnx/shape_inference/__init__.py"]
    B --> C["C++ infer_shapes()\nonnx/cpp2py_export.cc"]
    C --> D["InferShapesImpl()\nonnx/shape_inference/implementation.cc"]
    D --> E["ShapeInferenceImplBase::Process()\nonnx/shape_inference/implementation.cc"]
    E --> F["OpSchema::GetTypeAndShapeInferenceFunction()\nonnx/defs/schema.h"]
    F --> G["InferenceContextImpl\nonnx/shape_inference/implementation.h"]
    G --> H["Updated ModelProto\nwith value_info"]
    H --> I["Return to Python"]
    
    subgraph "C++ Implementation Space"
        C
        D
        E
        F
        G
    end
    
    subgraph "Python Layer"
        A
        B
        I
    end
```

Sources: [onnx/shape_inference/implementation.cc:677-707](), [onnx/shape_inference/implementation.h:338-535]()

## Core API Functions

The shape inference API is accessible through the `onnx.shape_inference` module and provides the following primary functions:

### infer_shapes

The main function for inferring shapes in an ONNX model. This Python function delegates to the C++ implementation `InferShapesImpl` which traverses the graph and applies operator-specific inference functions.

```python
import onnx
from onnx import shape_inference

# Load a model
model = onnx.load("model.onnx")

# Infer shapes
inferred_model = shape_inference.infer_shapes(model)

# Access inferred shape information
for value_info in inferred_model.graph.value_info:
    print(f"{value_info.name}: {value_info.type}")
```

**Function signature:**
```python
def infer_shapes(
    model: ModelProto,
    check_type: bool = False,
    strict_mode: bool = False,
    data_prop: bool = False
) -> ModelProto
```

**Parameters:**
- `model`: The ONNX `ModelProto` to perform inference on
- `check_type`: If `True`, validates type constraints using `OpSchema::CheckInputOutputType()`
- `strict_mode`: If `False` (default), suppresses node-level errors via `error_mode=0` in `ShapeInferenceOptions`. If `True`, all errors are thrown (`error_mode=1`)
- `data_prop`: If `True`, enables `enable_data_propagation` flag for partial evaluation of constant values

**Returns:** A new `ModelProto` with inferred shapes populated in `graph.value_info`

Sources: [onnx/shape_inference/implementation.cc:677-707](), [onnx/defs/shape_inference.h:26-38]()

### infer_shapes_path

Shape inference can also be performed on model files without loading them entirely into memory. This function uses `ParseProtoFromBytes` to read the model incrementally and is essential for large models exceeding the protobuf 2GB limit.

```python
from onnx import shape_inference

# Infer shapes from file and save to new file
shape_inference.infer_shapes_path(
    "input_model.onnx",
    "output_model_with_shapes.onnx",
    check_type=False,
    strict_mode=True,
    data_prop=True
)
```

Sources: [onnx/shape_inference/implementation.cc:797-857]()

Sources for section: [onnx/shape_inference/implementation.cc:677-857](), [onnx/defs/shape_inference.h:26-38]()

## Shape Inference Options

The behavior of shape inference is controlled by the `ShapeInferenceOptions` struct in C++, exposed to Python through three boolean parameters:

| Python Parameter | C++ Field | Description | Default |
|------------------|-----------|-------------|---------|
| `check_type` | `check_type` | When `True`, calls `OpSchema::CheckInputOutputType()` to validate type constraints according to operator schema | `False` |
| `strict_mode` | `error_mode` | Controls error handling: `0` (default) suppresses node-level errors; `1` throws all inference errors | `False` (mode 0) |
| `data_prop` | `enable_data_propagation` | When `True`, enables partial evaluation via `DataPropagationContext` to compute shapes dependent on constant values | `False` |

**C++ ShapeInferenceOptions Structure & Code Entities**

```mermaid
graph TD
    A["ShapeInferenceOptions\nonnx/defs/shape_inference.h"] --> B["check_type: bool"]
    A --> C["error_mode: int"]
    A --> D["enable_data_propagation: bool"]
    
    B --> E["OpSchema::CheckInputOutputType()\nonnx/defs/schema.h"]
    C --> F["0: Suppress node errors\n1: Throw all errors via fail_shape_inference"]
    D --> G["DataPropagationContext\nonnx/defs/shape_inference.h"]
```

Sources: [onnx/defs/shape_inference.h:26-38](), [onnx/shape_inference/implementation.cc:677-707]()

## Internal C++ Classes and Architecture

The C++ core infrastructure implements several classes and interfaces to handle graph traversal, subgraphs, and context management during shape inference:

- `InferenceContext` (`[onnx/defs/shape_inference.h:92-130]()`): Abstract interface providing input/output types, attributes, and constant tensor data for nodes.
- `InferenceContextImpl` (`[onnx/shape_inference/implementation.h:164-169]()`): Concrete implementation used during graph traversal.
- `GraphInferenceContext` (`[onnx/shape_inference/implementation.h:95-146]()`): Holds global execution context including opset imports, `SymbolTable`, schema registry, and model-local functions.
- `SymbolTableImpl` (`[onnx/shape_inference/implementation.h:29-93]()`): Manages symbolic dimension names (`dim_param`) across models and subgraphs.
- `GraphInferencerImpl` (`[onnx/shape_inference/implementation.h:148-162]()`): Handles nested subgraphs in control-flow operators like `If`, `Loop`, and `Scan`.

Sources: [onnx/defs/shape_inference.h:92-130](), [onnx/shape_inference/implementation.h:29-162]()

## Symbolic Shape Handling

Symbolic dimensions use `TensorShapeProto::Dimension::dim_param` to represent unknown sizes that may vary at runtime. The `SymbolTableImpl` class manages symbolic dimension names to ensure consistency across the model and subgraphs.

**SymbolTableImpl Class Architecture**

```mermaid
graph TD
    A["SymbolTableImpl\nonnx/shape_inference/implementation.h"] --> B["addFromGraph(const GraphProto& g)\nonnx/shape_inference/implementation.h:33"]
    A --> C["createNew(const std::string& symbol_prefix)\nonnx/shape_inference/implementation.h:40"]
    
    B --> D["AddExistingSymbolicDims()\nonnx/shape_inference/implementation.h:54"]
    D --> E["Scan graph.input,\noutput, value_info"]
    E --> F["Extract dim_param values into existing_symbols"]
    
    C --> G["Generate unique symbol\nwith prefix + index_++"]
    G --> H["Ensure no collision with\nexisting_symbols set"]
```

Sources: [onnx/shape_inference/implementation.h:29-93](), [onnx/shape_inference/implementation.cc:216-250]()

## Data Propagation Mechanism

Data propagation enables shape inference for operators where output shapes depend on input values rather than just input types and static shapes. This is critical for operators like `Shape`, `Reshape`, `Expand`, and `ConstantOfShape`.

Data propagation is enabled via `data_prop=True` (`enable_data_propagation` in `ShapeInferenceOptions`), using `DataPropagationContext` (`[onnx/defs/shape_inference.h:143-152]()`) to propagate statically known tensor values through the graph.

Sources: [onnx/defs/shape_inference.h:143-152](), [onnx/shape_inference/implementation.cc:505-514]()

## Integration with Model Validation and Operator System

Model validation (`onnx.checker.check_model`) integrates shape inference when `full_check=True` (`[onnx/checker.py:121-169]()`). Operators define their shape inference behavior via `OpSchema::GetTypeAndShapeInferenceFunction()`, which links to operator-specific `InferenceFunction` lambdas (`[onnx/defs/shape_inference.h:154]()`).

Sources: [onnx/defs/shape_inference.h:154](), [onnx/checker.py:121-169]()

## Error Handling

The shape inference system uses the `InferenceError` exception class (`[onnx/defs/shape_inference.h:65-84]()`) derived from `std::runtime_error` for reporting errors.

**Error Reporting Macros:**
- `fail_type_inference(...)`: Throws `InferenceError` prefixed with `[TypeInferenceError]` (`[onnx/defs/shape_inference.h:86-88]()`).
- `fail_shape_inference(...)`: Throws `InferenceError` prefixed with `[ShapeInferenceError]` (`[onnx/defs/shape_inference.h:89-91]()`).

Python code catches these exceptions as `onnx.shape_inference.InferenceError`.

Sources: [onnx/defs/shape_inference.h:60-91](), [onnx/shape_inference/implementation.cc:709-724]()

---

# Page: Schema Access and Introspection

# Schema Access and Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)

</details>



This page documents the Python API for querying and inspecting ONNX operator schemas. Schemas define the specification for each operator, including inputs, outputs, attributes, type constraints, and inference functions. The schema system enables programmatic access to operator definitions for validation, documentation generation, and tooling.

For information about defining new operators and their schemas, see [CMake Build Configuration](#8.1). For details on how schemas are used during model validation, see [Model Validation and Checking](#4.2). For shape inference using schemas, see [Shape Inference API](#4.4).

## Overview

The schema system provides introspection capabilities for all registered ONNX operators. Each operator is defined by an `OpSchema` object [onnx/defs/schema.h:147-147]() that contains operator metadata, formal parameters for inputs and outputs, attribute definitions, type constraints, and inference functions.

The Python API exposes the underlying C++ schema registry (`OpSchemaRegistry`) via `nanobind` bindings (`onnx/cpp2py_export.cc`), allowing users to query schemas, inspect their properties, and use them for validation or code generation.

### Schema Access Bridge: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
    PythonUserCode["Python User Query<br/>defs.get_schema('Conv')"]
    PythonModuleAPI["Python Schema Module<br/>onnx/defs/__init__.py"]
    end

    subgraph "Code Entity Space"
    NanoBindExport["C++ Nanobind Module<br/>onnx/cpp2py_export.cc"]
    CppRegistry["C++ Schema Registry Singleton<br/>ONNX_NAMESPACE::OpSchemaRegistry::Instance()"]
    SchemaStorage["Schema Mapping Table<br/>OpName_Domain_Version_Schema_Map"]
    CppOpSchema["C++ Schema Class<br/>ONNX_NAMESPACE::OpSchema"]
    end

    PythonUserCode --> PythonModuleAPI
    PythonModuleAPI -->|invokes| NanoBindExport
    NanoBindExport -->|calls Instance()| CppRegistry
    CppRegistry -->|queries| SchemaStorage
    SchemaStorage -->|returns| CppOpSchema
    CppOpSchema -->|wrapped by nanobind| PythonUserCode
```

**Sources:** [onnx/defs/__init__.py:1-158](), [onnx/cpp2py_export.cc:1-816](), [onnx/defs/schema.h:147-1443](), [onnx/defs/schema.cc:32-113]()

## Python Schema Retrieval API

The primary functions for accessing schemas are exposed through the `onnx.defs` module [onnx/defs/__init__.py:1-22]().

### Basic Schema Retrieval

```python
import onnx.defs as defs

# Get the latest schema for an operator
schema = defs.get_schema("Relu")

# Get a specific version from a specific domain
schema = defs.get_schema("Conv", 11, "")  # version 11, ONNX domain
ml_schema = defs.get_schema("TreeEnsembleClassifier", 1, "ai.onnx.ml")

# Check if a schema exists
if defs.has("CustomOp", domain="com.example"):
    schema = defs.get_schema("CustomOp", domain="com.example")
```

### Retrieving All Schemas

```python
# Get all schemas for the latest opset version
all_schemas = defs.get_all_schemas()  # List[OpSchema]

# Get all schemas including historical versions
all_with_history = defs.get_all_schemas_with_history()  # List[OpSchema]
```

### Function Signatures

| Function | Parameters | Returns | Description |
|----------|------------|---------|-------------|
| `get_schema` | `name: str, max_inclusive_version: int = max, domain: str = ""` | `OpSchema` | Retrieves schema for operator, optionally specifying max version and domain [onnx/onnx_cpp2py_export/defs.pyi:198-200]() |
| `get_all_schemas` | none | `list[OpSchema]` | Returns all schemas for latest opset versions [onnx/defs/__init__.py:35-35]() |
| `get_all_schemas_with_history` | none | `list[OpSchema]` | Returns all schemas including deprecated versions [onnx/defs/__init__.py:36-36]() |
| `has` | `op_type: str, domain: str = ""` | `bool` | Checks if schema exists for operator [onnx/defs/__init__.py:33-33]() |
| `onnx_opset_version` | none | `int` | Returns current opset version for `ai.onnx` domain [onnx/defs/__init__.py:40-42]() |

**Sources:** [onnx/defs/__init__.py:31-48](), [onnx/onnx_cpp2py_export/defs.pyi:198-200]()

## OpSchema Structure

The `OpSchema` class holds all metadata and specifications for an operator [onnx/defs/schema.h:147-1443](). The following diagram details its components:

```mermaid
graph TB
    subgraph "Code Entity Space: OpSchema Structure"
    OpSchemaClass["OpSchema Class<br/>onnx/defs/schema.h"]
    
    subgraph "Metadata"
        Name["name_ : std::string"]
        Domain["domain_ : std::string"]
        SinceVersion["since_version_ : int"]
        Doc["doc_ : std::string"]
        Deprecated["deprecated_ : bool"]
    end
    
    subgraph "Parameters"
        Inputs["inputs_ : std::vector<FormalParameter>"]
        Outputs["outputs_ : std::vector<FormalParameter>"]
    end
    
    subgraph "Attributes and Types"
        Attributes["attributes_ : std::unordered_map<std::string, Attribute>"]
        TypeConstraints["typeConstraintParams_ : std::vector<TypeConstraintParam>"]
    end
    
    subgraph "Inference and Functions"
        TypeShapeInfer["tensor_inference_and_type_inference_fn"]
        DataProp["data_propagation_fn"]
        FunctionBody["function_body_ : FunctionProto"]
    end
    
    OpSchemaClass --> Name
    OpSchemaClass --> Domain
    OpSchemaClass --> SinceVersion
    OpSchemaClass --> Doc
    OpSchemaClass --> Deprecated
    OpSchemaClass --> Inputs
    OpSchemaClass --> Outputs
    OpSchemaClass --> Attributes
    OpSchemaClass --> TypeConstraints
    OpSchemaClass --> TypeShapeInfer
    OpSchemaClass --> DataProp
    OpSchemaClass --> FunctionBody
    end
```

**Sources:** [onnx/defs/schema.h:147-886](), [onnx/onnx_cpp2py_export/defs.pyi:11-122]()

## Schema Property Access

### Basic Properties

All basic schema properties are accessible as read-only attributes via Python bindings [onnx/onnx_cpp2py_export/defs.pyi:24-59]():

```python
schema = defs.get_schema("Conv")

# Basic metadata
print(schema.name)            # "Conv"
print(schema.domain)          # "" (empty string = ai.onnx)
print(schema.since_version)   # 11 (or latest version)
print(schema.doc)             # Documentation string
print(schema.deprecated)      # False
print(schema.support_level)   # OpSchema.SupportType.COMMON
```

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Operator name [onnx/onnx_cpp2py_export/defs.pyi:39-39]() |
| `domain` | `str` | Domain (empty string for default `ai.onnx`) [onnx/onnx_cpp2py_export/defs.pyi:37-37]() |
| `since_version` | `int` | Opset version when this schema was introduced [onnx/onnx_cpp2py_export/defs.pyi:33-33]() |
| `doc` | `str` | Documentation string [onnx/onnx_cpp2py_export/defs.pyi:31-31]() |
| `deprecated` | `bool` | Whether operator is deprecated [onnx/onnx_cpp2py_export/defs.pyi:35-35]() |
| `support_level` | `SupportType` | COMMON or EXPERIMENTAL [onnx/onnx_cpp2py_export/defs.pyi:29-29]() |
| `file` | `str` | Source file where schema was defined [onnx/onnx_cpp2py_export/defs.pyi:25-25]() |
| `line` | `int` | Line number in source file [onnx/onnx_cpp2py_export/defs.pyi:27-27]() |

**Sources:** [onnx/onnx_cpp2py_export/defs.pyi:24-59]()

### Input and Output Specifications

Inputs and outputs are represented as `FormalParameter` objects [onnx/defs/schema.h:184-187](), [onnx/onnx_cpp2py_export/defs.pyi:115-143]():

```python
schema = defs.get_schema("Add")

# Access inputs
for i, input_param in enumerate(schema.inputs):
    print(f"Input {i}: {input_param.name}")
    print(f"  Type: {input_param.type_str}")
    print(f"  Description: {input_param.description}")
    print(f"  Option: {input_param.option}")  # Single, Optional, or Variadic
    print(f"  Differentiable: {input_param.differentiation_category}")

# Access outputs
for i, output_param in enumerate(schema.outputs):
    print(f"Output {i}: {output_param.name}")
    print(f"  Type: {output_param.type_str}")
    
# Check counts
print(f"Min inputs: {schema.min_input}")
print(f"Max inputs: {schema.max_input}")
print(f"Min outputs: {schema.min_output}")
print(f"Max outputs: {schema.max_output}")
```

#### FormalParameter Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Parameter name [onnx/onnx_cpp2py_export/defs.pyi:128-128]() |
| `type_str` | `str` | Type string (e.g., "T", "tensor(float)") [onnx/onnx_cpp2py_export/defs.pyi:132-132]() |
| `description` | `str` | Parameter description [onnx/onnx_cpp2py_export/defs.pyi:134-134]() |
| `types` | `set[str]` | Resolved allowed types [onnx/onnx_cpp2py_export/defs.pyi:130-130]() |
| `option` | `FormalParameterOption` | Single, Optional, or Variadic [onnx/onnx_cpp2py_export/defs.pyi:136-136]() |
| `is_homogeneous` | `bool` | For variadic params, whether all must be same type [onnx/onnx_cpp2py_export/defs.pyi:138-138]() |
| `min_arity` | `int` | Minimum count for variadic parameters [onnx/onnx_cpp2py_export/defs.pyi:140-140]() |
| `differentiation_category` | `DifferentiationCategory` | Unknown, Differentiable, or NonDifferentiable [onnx/onnx_cpp2py_export/defs.pyi:142-142]() |

**Sources:** [onnx/defs/schema.h:184-287](), [onnx/onnx_cpp2py_export/defs.pyi:115-143]()

### Attribute Specifications

Attributes are stored in a dictionary mapping attribute names to `Attribute` objects [onnx/onnx_cpp2py_export/defs.pyi:49-49], [onnx/onnx_cpp2py_export/defs.pyi:160-187]():

```python
schema = defs.get_schema("Conv")

# Iterate over attributes
for attr_name, attr in schema.attributes.items():
    print(f"Attribute: {attr_name}")
    print(f"  Type: {attr.type}")  # AttributeProto.AttributeType enum
    print(f"  Required: {attr.required}")
    print(f"  Description: {attr.description}")
    
    # Access default value if present
    if not attr.required and attr.default_value.name:
        print(f"  Default: {attr.default_value}")

# Check specific attribute
if "kernel_shape" in schema.attributes:
    kernel_attr = schema.attributes["kernel_shape"]
    print(f"Kernel shape type: {kernel_attr.type}")
```

#### Attribute Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Attribute name [onnx/onnx_cpp2py_export/defs.pyi:178-178]() |
| `type` | `AttrType` | FLOAT, INT, STRING, TENSOR, GRAPH, etc. [onnx/onnx_cpp2py_export/defs.pyi:182-182]() |
| `required` | `bool` | Whether attribute is required [onnx/onnx_cpp2py_export/defs.pyi:186-186]() |
| `description` | `str` | Attribute description [onnx/onnx_cpp2py_export/defs.pyi:180-180]() |
| `default_value` | `AttributeProto` | Default value (if not required) [onnx/onnx_cpp2py_export/defs.pyi:184-184]() |

**Sources:** [onnx/defs/schema.h:421-437](), [onnx/onnx_cpp2py_export/defs.pyi:160-187]()

### Type Constraints

Type constraints define allowed types for generic type parameters [onnx/defs/schema.h:124-127](), [onnx/onnx_cpp2py_export/defs.pyi:79-99]():

```python
schema = defs.get_schema("Add")

# Access type constraints
for tc in schema.type_constraints:
    print(f"Type parameter: {tc.type_param_str}")
    print(f"  Allowed types: {tc.allowed_type_strs}")
    print(f"  Description: {tc.description}")
```

**Sources:** [onnx/defs/schema.h:481-497](), [onnx/onnx_cpp2py_export/defs.pyi:79-99]()

## Inference Function Introspection

Schemas may include inference functions for type/shape inference and data propagation [onnx/onnx_cpp2py_export/defs.pyi:57-59]():

```python
schema = defs.get_schema("Reshape")

# Check if inference functions are available
has_type_shape = schema.has_type_and_shape_inference_function
has_data_prop = schema.has_data_propagation_function

print(f"Has type/shape inference: {has_type_shape}")
print(f"Has data propagation: {has_data_prop}")

# For function ops, access the function body
if hasattr(schema, 'function_body'):
    func_proto = schema.function_body  # Returns FunctionProto
    print(f"Function op with {len(func_proto.node)} nodes")
```

### Using Inference Functions Programmatically

The schema's inference function can be invoked through the `infer_node_outputs` helper [onnx/shape_inference.py:111-156]():

```python
from onnx.shape_inference import infer_node_outputs
import onnx

# Create a node
node = onnx.helper.make_node("Add", ["A", "B"], ["C"])

# Define input types
input_types = {
    "A": onnx.helper.make_tensor_type_proto(onnx.TensorProto.FLOAT, [1, 3, 224, 224]),
    "B": onnx.helper.make_tensor_type_proto(onnx.TensorProto.FLOAT, [1, 3, 224, 224])
}

# Get schema
schema = defs.get_schema("Add")

# Infer output types
output_types = infer_node_outputs(schema, node, input_types)
print(output_types["C"])  # TypeProto for output C
```

**Sources:** [onnx/shape_inference.py:111-156](), [onnx/onnx_cpp2py_export/defs.pyi:57-77]()

## Schema Registry Organization

The schema registry (`OpSchemaRegistry`) is organized hierarchically by domain, version, and operator name [onnx/defs/schema.cc:109-113]().

### Accessing Domain Information

```python
# Get current opset versions
onnx_version = defs.onnx_opset_version()  # Current version for ai.onnx
ml_version = defs.onnx_ml_opset_version()  # Current version for ai.onnx.ml

# Get version map for all domains
version_map = defs.C.schema_version_map()
# Returns: {domain: (min_version, max_version)}

print(f"ONNX domain: versions {version_map[''][0]}-{version_map[''][1]}")
print(f"ML domain: versions {version_map['ai.onnx.ml'][0]}-{version_map['ai.onnx.ml'][1]}")
```

**Sources:** [onnx/defs/__init__.py:40-48](), [onnx/defs/schema.cc:109-113]()

## Advanced Schema Operations

### Registering Custom Schemas

Custom operators can be registered programmatically using `register_schema` [onnx/defs/__init__.py:142-158]():

```python
from onnx import defs

# Create a custom schema
custom_schema = defs.OpSchema(
    name="CustomOp",
    domain="com.example",
    since_version=1,
    doc="Custom operator documentation",
    inputs=[
        defs.OpSchema.FormalParameter(
            name="X",
            type_str="T",
            description="Input tensor"
        )
    ],
    outputs=[
        defs.OpSchema.FormalParameter(
            name="Y", 
            type_str="T",
            description="Output tensor"
        )
    ],
    type_constraints=[
        ("T", ["tensor(float)", "tensor(double)"], "Numeric types")
    ],
    attributes=[
        defs.OpSchema.Attribute(
            name="scale",
            type=defs.OpSchema.AttrType.FLOAT,
            description="Scaling factor",
            required=False
        )
    ]
)

# Register the schema
defs.register_schema(custom_schema)

# Verify registration
assert defs.has("CustomOp", domain="com.example")

# Deregister when done
defs.deregister_schema("CustomOp", version=1, domain="com.example")
```

**Sources:** [onnx/defs/__init__.py:142-158](), [onnx/onnx_cpp2py_export/defs.pyi:11-23]()

## Practical Examples

### Example 1: Validating Node Compatibility

```python
def validate_node_against_schema(node, input_types):
    """Validate a node matches its schema requirements"""
    schema = defs.get_schema(node.op_type, domain=node.domain)
    
    # Check input count
    if len(node.input) < schema.min_input:
        raise ValueError(f"Too few inputs: {len(node.input)} < {schema.min_input}")
    if len(node.input) > schema.max_input:
        raise ValueError(f"Too many inputs: {len(node.input)} > {schema.max_input}")
    
    # Check required attributes
    for attr_name, attr in schema.attributes.items():
        if attr.required:
            if not any(a.name == attr_name for a in node.attribute):
                raise ValueError(f"Missing required attribute: {attr_name}")
    
    return True
```

**Sources:** [onnx/defs/schema.cc:115-182](), [onnx/onnx_cpp2py_export/defs.pyi:41-47]()

---

# Page: Loading and Saving Models

# Loading and Saving Models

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



This page documents the ONNX Python API for loading and saving models. It covers basic model loading and saving operations, handling external data for large models, various serialization formats supported by ONNX, and specialized tooling like `ModelContainer` for large models.

## Overview

ONNX provides several functions to load models from files, strings, and save models to various formats. These functions handle serialization and deserialization of models, as well as the management of external data for large models.

```mermaid
flowchart LR
    subgraph "Model Loading"
        A1["File or Path"] --> |"load_model()"| A2["ModelProto"]
        A3["String"] --> |"load_model_from_string()"| A2
    end
    subgraph "Model Saving"
        B1["ModelProto"] --> |"save_model()"| B2["File or Path"]
        B1 --> |"save_as_external_data=True"| B3["Model + External Data"]
    end
```

Sources:
- [onnx/__init__.py:64-73]()
- [onnx/__init__.py:163-234]()
- [docs/PythonAPIOverview.md:11-76]()

## Supported Formats

ONNX supports multiple serialization formats for models. The default format is binary protobuf, but text formats and JSON are also supported via `serialization.py`.

| Format | File Extensions | Description |
|--------|----------------|-------------|
| protobuf | .onnx, .pb | Binary protobuf format (default) |
| textproto | .textproto, .prototxt, .pbtxt | Text-based protobuf format |
| json | .json, .onnxjson | JSON format |
| onnxtxt | .onnxtxt, .onnxtext | ONNX textual representation |

Sources:
- [onnx/__init__.py:155-160]()
- [onnx/serialization.py:94-212]()

## Loading Models

### Basic Model Loading

The simplest way to load an ONNX model is using the `load_model()` function (`onnx.load` is an alias). This function accepts a file path, a `PathLike` object, or a file-like object.

```python
import onnx

# Load from a file path
model = onnx.load_model("path/to/model.onnx")

# Load from a file-like object
with open("path/to/model.onnx", "rb") as f:
    model = onnx.load_model(f)
```

The `load_model()` function automatically detects the serialization format based on the file extension or can be explicitly specified using the `format` parameter.

Sources:
- [onnx/__init__.py:67]()
- [onnx/__init__.py:210-234]()
- [docs/PythonAPIOverview.md:11-19]()

### Loading from String

You can also load a model from a binary or text string using `load_model_from_string()`:

```python
import onnx

# Load from a binary string
model = onnx.load_model_from_string(binary_data)

# Load from a string with a specific format
model = onnx.load_model_from_string(text_data, format="textproto")
```

Sources:
- [onnx/__init__.py:66]()

### Loading Models with External Data

ONNX models can store large tensors in external files to avoid protobuf size limits (2GB). When loading such models, external data can be loaded automatically or via `load_external_data_for_model()`:

```python
import onnx
from onnx.external_data_helper import load_external_data_for_model

# Disable automatic external data loading
model = onnx.load_model("path/to/model.onnx", load_external_data=False)

# Load external data from a specific directory
load_external_data_for_model(model, "path/to/external/data/")
```

```mermaid
flowchart TD
    A["load_model()"] --> B{"load_external_data?"}
    B -->|"True (default)"| C["Check model_filepath"]
    B -->|"False"| E["Return model without\nloading external data"]
    C -->|"model_filepath exists"| D["Load external data\nfrom model directory"]
    D --> F["Return complete model"]
    G["load_external_data_for_model()"] --> H["Load data from specified directory"]
    H --> I["Update tensor data in model"]
```

Sources:
- [onnx/__init__.py:65]()
- [onnx/__init__.py:210-234]()
- [onnx/external_data_helper.py:166-183]()
- [docs/PythonAPIOverview.md:22-41]()

## Saving Models

### Basic Model Saving

To save an ONNX model, use the `save_model()` function (`onnx.save` is an alias):

```python
import onnx

# Save a model to a file
onnx.save_model(model, "path/to/model.onnx")

# Save with a specific format
onnx.save_model(model, "path/to/model.json", format="json")
```

Sources:
- [onnx/__init__.py:70]()
- [docs/PythonAPIOverview.md:54-66]()

### Saving Models with External Data

For large models that exceed the 2GB protobuf limit, you can save tensors as external data:

```python
import onnx

# Save model with external data
onnx.save_model(
    model,
    "path/to/model.onnx",
    save_as_external_data=True,
    all_tensors_to_one_file=True,
    location="tensors.bin",
    size_threshold=1024  # Tensors larger than 1KB will be external
)
```

```mermaid
flowchart TD
    A["save_model()"] --> B{"save_as_external_data?"}
    B -->|"True"| C["convert_model_to_external_data()"]
    B -->|"False"| F["Serialize model without\nexternal data conversion"]
    C --> D["Set external_data fields\nin tensors"]
    D --> E["write_external_data_tensors()"]
    E --> G["Save tensors to external files"]
    G --> H["Serialize model with\nexternal references"]
    F --> I["Save model to destination"]
    H --> I
```

Sources:
- [onnx/external_data_helper.py]()
- [docs/PythonAPIOverview.md:68-76]()

### Converting Models to Use External Data

You can convert an existing in-memory model to use external data before saving via `convert_model_to_external_data()`:

```python
from onnx.external_data_helper import convert_model_to_external_data

convert_model_to_external_data(
    model,
    all_tensors_to_one_file=True,
    location="tensors.bin",
    size_threshold=1024
)

onnx.save_model(model, "path/to/model.onnx")
```

Sources:
- [onnx/__init__.py:64]()
- [onnx/external_data_helper.py]()
- [docs/PythonAPIOverview.md:43-52]()

## Model Serialization Process

When loading or saving models, ONNX resolves the serializer through a central registry managed by `serialization.py`:

```mermaid
flowchart TD
    A["_get_serializer()"] --> B{"Format specified?"}
    B -->|"Yes"| C["Use specified format"]
    B -->|"No"| D{"File path provided?"}
    D -->|"Yes"| E["Extract file extension"]
    D -->|"No"| F["Use default format\n(protobuf)"]
    E --> G["Look up format from extension"]
    G -->|"Found"| H["Use format for extension"]
    G -->|"Not found"| F
    C --> I["Get serializer from registry"]
    H --> I
    F --> I
    I --> J["Return serializer"]
```

Sources:
- [onnx/__init__.py:191-208]()
- [onnx/serialization.py:51-92]()

## Special Considerations for Large Models (`ModelContainer`)

Models exceeding 2GB can be managed using `ModelContainer` (`onnx/model_container.py`), which avoids serializing massive initializers through protobuf until explicitly saved:

```python
from onnx.model_container import ModelContainer

container = ModelContainer()
container.model_proto = model_def
container.set_large_initializers({"#weight1": numpy_array})
```

Sources:
- [onnx/model_container.py:81-134]()

## Working with Tensors

ONNX provides separate methods to load and save raw `TensorProto` objects:

```python
import onnx

# Load or save a tensor
tensor = onnx.load_tensor("path/to/tensor.pb")
onnx.save_tensor(tensor, "path/to/tensor.pb")
```

Sources:
- [onnx/__init__.py:68-71]()
- [docs/PythonAPIOverview.md:79-106]()

Sources:
- [onnx/__init__.py:64-73]()
- [onnx/serialization.py:51-212]()
- [onnx/external_data_helper.py:1-183]()
- [onnx/model_container.py:81-134]()
- [docs/PythonAPIOverview.md:11-76]()

---

# Page: Graph Composition and Manipulation

# Graph Composition and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ExternalData.md](docs/ExternalData.md)
- [docs/PythonAPIOverview.md](docs/PythonAPIOverview.md)
- [docs/docsgen/source/api/index.md](docs/docsgen/source/api/index.md)
- [docs/docsgen/source/api/inliner.md](docs/docsgen/source/api/inliner.md)
- [onnx/compose.py](onnx/compose.py)
- [onnx/reference/ops/op_dft.py](onnx/reference/ops/op_dft.py)
- [onnx/reference/ops/op_gather.py](onnx/reference/ops/op_gather.py)
- [onnx/reference/ops/op_stft.py](onnx/reference/ops/op_stft.py)
- [onnx/reference/ops/op_unsqueeze.py](onnx/reference/ops/op_unsqueeze.py)
- [onnx/tools/update_model_dims.py](onnx/tools/update_model_dims.py)
- [onnx/utils.py](onnx/utils.py)
- [tests/python/compose_test.py](tests/python/compose_test.py)
- [tests/python/function_test.py](tests/python/function_test.py)

</details>



This page documents the Python API functions for graph composition, subgraph extraction, and model manipulation in ONNX. Specifically, it covers graph and model merging via `onnx/compose.py` [onnx/compose.py:1](), subgraph extraction via the `Extractor` class in `onnx/utils.py` [onnx/utils.py:25](), and utility functions for updating model dimensions in `onnx/tools/update_model_dims.py` [onnx/tools/update_model_dims.py:12]().

For information about creating individual graphs and models from scratch, see [Helper Functions for Model Creation](#4.1). For loading and saving complete models, see [Loading and Saving Models](#4.6).

## Overview of Graph Manipulation Modules

ONNX provides several utility modules to inspect, transform, and compose computational graphs without requiring low-level protobuf manipulation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ModelMerging["Model & Graph Merging"]
        SubgraphExt["Subgraph Extraction"]
        DimUpdate["Model Dimension Updates"]
    end

    subgraph "Code Entity Space"
        ComposePy["onnx/compose.py<br/>- check_overlapping_names()<br/>- merge_graphs()<br/>- merge_models()"]
        UtilsPy["onnx/utils.py<br/>- Extractor<br/>- _collect_reachable_nodes()"]
        UpdateDimsPy["onnx/tools/update_model_dims.py<br/>- update_inputs_outputs_dims()"]
    end

    ModelMerging --> ComposePy
    SubgraphExt --> UtilsPy
    DimUpdate --> UpdateDimsPy
```

**Diagram: Mapping of high-level graph manipulation concepts to code entities**

**Sources:** [onnx/compose.py:1](), [onnx/utils.py:25](), [onnx/tools/update_model_dims.py:12]()

---

## Graph Composition and Merging (`onnx.compose`)

The `onnx.compose` module enables combining multiple ONNX models or graphs into a single unified representation. The primary components are conflict detection, prefix application, and graph/model merging.

### Name Collision Detection

Before merging two graphs, `check_overlapping_names` inspects whether common identifiers collide across namespaces such as nodes, edges, initializers, sparse initializers, and value infos [onnx/compose.py:22-33]().

```python
def check_overlapping_names(
    g1: GraphProto, g2: GraphProto, io_map: list[tuple[str, str]] | None = None
) -> list[tuple[str, list[str]]]:
```

Names explicitly listed in `io_map` (connecting an output of `g1` to an input of `g2`) are excluded from collision checks [onnx/compose.py:31-33]().

**Sources:** [onnx/compose.py:22-88](), [tests/python/compose_test.py:100-135]()

### Merging Graphs and Models

`merge_graphs` combines two `GraphProto` instances, whereas `merge_models` operates on `ModelProto` containers, also reconciling metadata, opset imports, and local functions [onnx/compose.py:91-128]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        M1["ModelProto m1"]
        M2["ModelProto m2"]
        Check["compose.check_overlapping_names()"]
        MergeModels["compose.merge_models()"]
        MergeGraphs["compose.merge_graphs()"]
        Checker["checker.check_model()"]
        OutModel["Merged ModelProto"]
    end

    M1 --> Check
    M2 --> Check
    Check --> MergeModels
    MergeModels --> MergeGraphs
    MergeGraphs --> OutModel
    OutModel --> Checker
```

**Diagram: Workflow for model merging and validation**

**Sources:** [onnx/compose.py:91-410](), [tests/python/compose_test.py:100-135]()

---

## Subgraph Extraction (`onnx.utils.Extractor`)

The `Extractor` class in `onnx/utils.py` isolates a sub-region of a model graph given a set of target input and output tensor names [onnx/utils.py:25-39]().

### Core Class & Methods

- `__init__(self, model: ModelProto)`: Initializes internal indices, maps initializers, value infos, and output indices (`outmap`) [onnx/utils.py:25-39]().
- `_dfs_search_reachable_nodes(self, node_output_name, graph_input_names, reachable)`: Performs depth-first search backward from output tensors to discover connected nodes [onnx/utils.py:66-96]().
- `_collect_reachable_nodes(self, input_names, output_names)`: Gathers and topologically sorts reachable `NodeProto` instances [onnx/utils.py:97-108]().
- `_collect_referred_local_functions(self, nodes)`: Recursively collects local functions referenced by extracted nodes or subgraphs [onnx/utils.py:109-135]().
- `_collect_reachable_tensors(self, nodes)`: Filters initializers and value infos required by the extracted node set [onnx/utils.py:137-161]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Init["Extractor.__init__()"]
        DFS["Extractor._dfs_search_reachable_nodes()"]
        CollectNodes["Extractor._collect_reachable_nodes()"]
        CollectTensors["Extractor._collect_reachable_tensors()"]
        MakeModel["Extractor._make_model()"]
    end

    Init --> DFS
    DFS --> CollectNodes
    CollectNodes --> CollectTensors
    CollectTensors --> MakeModel
```

**Diagram: Subgraph extraction data flow through Extractor methods**

**Sources:** [onnx/utils.py:25-174]()

---

## Model Dimension Updates (`onnx.tools.update_model_dims`)

The helper function `update_inputs_outputs_dims` updates dimension sizes for model inputs and outputs based on provided dictionaries [onnx/tools/update_model_dims.py:12-16]().

### Function Signature and Behavior

```python
def update_inputs_outputs_dims(
    model: ModelProto,
    input_dims: dict[str, list[Any]],
    output_dims: dict[str, list[Any]],
) -> ModelProto:
```

- **Integer dimensions (`>= 0`)**: Sets `dim_value` directly [onnx/tools/update_model_dims.py:64-70]().
- **Negative dimensions**: Generates a unique dynamic dimension parameter (`dim_param`) for the axis [onnx/tools/update_model_dims.py:71-77]().
- **String dimensions**: Sets `dim_param` to the provided string [onnx/tools/update_model_dims.py:78-79]().
- **Validation**: Invokes `onnx.checker.check_model(model)` before returning the modified model [onnx/tools/update_model_dims.py:97-98]().

**Sources:** [onnx/tools/update_model_dims.py:1-98]()

---

# Page: Textual Syntax Parser and Printer

# Textual Syntax Parser and Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Syntax.md](docs/Syntax.md)
- [onnx/common/visitor.h](onnx/common/visitor.h)
- [onnx/defs/parser.cc](onnx/defs/parser.cc)
- [onnx/defs/parser.h](onnx/defs/parser.h)
- [onnx/defs/printer.cc](onnx/defs/printer.cc)
- [onnx/defs/printer.h](onnx/defs/printer.h)
- [onnx/inliner/inliner.cc](onnx/inliner/inliner.cc)
- [onnx/onnx_cpp2py_export/parser.pyi](onnx/onnx_cpp2py_export/parser.pyi)
- [onnx/onnx_cpp2py_export/printer.pyi](onnx/onnx_cpp2py_export/printer.pyi)
- [onnx/parser.py](onnx/parser.py)
- [onnx/printer.py](onnx/printer.py)
- [onnx/shape_inference/attribute_binder.h](onnx/shape_inference/attribute_binder.h)
- [tests/cpp/parser_test.cc](tests/cpp/parser_test.cc)
- [tests/cpp/tensor_test.cc](tests/cpp/tensor_test.cc)
- [tests/python/basic_test.py](tests/python/basic_test.py)
- [tests/python/printer_test.py](tests/python/printer_test.py)

</details>



This document describes the ONNX textual syntax parser and printer system, which provides a human-readable text representation of ONNX models as an alternative to the binary protobuf format. The system consists of C++ parsing and printing implementations with Python bindings that enable bidirectional conversion between textual and protobuf representations.

For information about loading and saving models in different formats, see [Loading and Saving Models](#4.6). For information about the protobuf schema definitions, see [Protocol Buffer Schema](#2.1).

---

## Purpose and Use Cases

The textual syntax system serves three primary purposes:

1. **Compact test case representation**: Enable readable test cases in CI for ONNX and dependent projects.
2. **Simplified function definitions**: Make ONNX function definitions more maintainable.
3. **Human-readable model inspection**: Provide an easily readable format for small models and debugging.

The system is **not** designed for efficient serialization of large tensor constants. For large models, use the binary protobuf format with external data storage.

Sources: [docs/Syntax.md:9-18](), [onnx/defs/parser.cc:1-7]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserText["UserTextSyntax<br/>.onnxtext/.textproto"]
        ModelSpec["ModelSpecification<br/>Text Format"]
    end

    subgraph "PythonLayer"
        ParserPy["parser.py<br/>parse_model()<br/>parse_graph()<br/>parse_function()<br/>parse_node()"]
        PrinterPy["printer.py<br/>to_text()"]
    end
    
    subgraph "CppBridgeLayer"
        ParserExport["onnx_cpp2py_export.parser<br/>parse_model()<br/>parse_graph()<br/>parse_function()<br/>parse_node()"]
        PrinterExport["onnx_cpp2py_export.printer<br/>model_to_text()<br/>graph_to_text()<br/>function_to_text()"]
    end
    
    subgraph "CppCoreSpace"
        ParserBase["ONNX_NAMESPACE::ParserBase<br/>onnx/defs/parser.cc"]
        OnnxParser["ONNX_NAMESPACE::OnnxParser<br/>onnx/defs/parser.h"]
        ProtoPrinter["ONNX_NAMESPACE::ProtoPrinter<br/>onnx/defs/printer.cc"]
    end
    
    UserText --> ParserPy
    ModelSpec --> PrinterPy
    ParserPy --> ParserExport
    PrinterPy --> PrinterExport
    
    ParserExport --> OnnxParser
    PrinterExport --> ProtoPrinter
    ParserBase --> OnnxParser
```

**Diagram: Bridging Natural Language Space to Code Entity Space (Parser & Printer)**

The system spans three logical tiers, mapping text representations directly to C++ classes and Python bindings:

| Layer | Components | Responsibility |
|-------|-----------|---------------|
| **Python API** | `onnx/parser.py`, `onnx/printer.py` | User-facing wrapper functions and exception handling |
| **C++ Bridge** | `onnx_cpp2py_export` (`parser.pyi`, `printer.pyi`) | nanobind bindings exposing C++ text parsing and serialization routines |
| **C++ Core** | `ParserBase`, `OnnxParser`, `ProtoPrinter` (`onnx/defs/parser.cc`, `onnx/defs/printer.cc`) | Lexical analysis, grammar matching, and protobuf generation/printing |

Sources: [onnx/parser.py:1-73](), [onnx/printer.py:1-18](), [onnx/onnx_cpp2py_export/parser.pyi:1-27](), [onnx/onnx_cpp2py_export/printer.pyi:1-4]()

---

## C++ Parser Implementation

### ParserBase Class

The `ParserBase` class provides foundational parsing utilities for lexical analysis and tokenization:

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        NextChar["ParserBase::NextChar()<br/>onnx/defs/parser.cc"]
        Match["ParserBase::Match()<br/>onnx/defs/parser.cc"]
        ParseLiteral["ParserBase::Parse(Literal&)<br/>onnx/defs/parser.cc"]
        SavePos["ParserBase::SavePos()<br/>onnx/defs/parser.cc"]
    end

    subgraph "NaturalLanguageSpace"
        LexicalTokens["LexicalTokens<br/>Strings and Numbers"]
        FloatLiterals["FloatLiterals<br/>LocaleIndependentStof"]
    end

    LexicalTokens --> NextChar
    NextChar --> Match
    Match --> ParseLiteral
    ParseLiteral --> FloatLiterals
    SavePos --> NextChar
```

**Diagram: ParserBase Lexical Analysis Bridge**

Key features:
- **Character-by-character parsing**: Maintains position pointers (`start_`, `next_`, `end_`) [onnx/defs/parser.cc:24-147]().
- **Comment handling**: `#` characters start line comments [docs/Syntax.md:48-101]().
- **Backtracking**: `SavePos()` and `RestorePos()` support lookahead parsing [tests/cpp/parser_test.cc:18-35]().
- **Locale-independent numeric conversion**: Uses `LocaleIndependentStof` and `LocaleIndependentStod` [onnx/defs/parser.h:23-24]().

Sources: [onnx/defs/parser.h:186-210](), [onnx/defs/parser.cc:63-147]()

### OnnxParser Class

The `OnnxParser` class implements the grammar rules for parsing models, graphs, functions, nodes, and types into Protocol Buffer objects [docs/Syntax.md:48-101]().

Sources: [onnx/defs/parser.h:1-539](), [docs/Syntax.md:20-42]()

---

## C++ Printer Implementation

### ProtoPrinter Class

The `ProtoPrinter` class converts protobuf messages back to textual format, managing indentation, quoting rules, and formatting [onnx/defs/printer.cc:84-215]().

Key printing strategies:
- **Identifier validation**: Uses `IsValidIdentifier()` to determine if quoting is required [onnx/defs/printer.cc:70-82]().
- **Escape sequences**: Handles `\"` and `\\` in string literals [onnx/defs/printer.cc:157-165]().
- **Indentation**: Tracks nesting levels for readable output [onnx/defs/printer.cc:208-214]().

Sources: [onnx/defs/printer.cc:1-650](), [onnx/defs/printer.h:1-50]()

---

## Python API

### Parser and Printer Modules

The `onnx.parser` module exposes Python functions wrapping the C++ parser bindings (`onnx.onnx_cpp2py_export.parser`) [onnx/parser.py:1-73](), while `onnx.printer` provides `to_text()` [onnx/printer.py:1-18]().

```python
import onnx

model_text = """
<ir_version: 8, opset_import: ["" : 17]>
mygraph (float[N] x) => (float[N] y) {
    y = Relu(x)
}
"""

model = onnx.parser.parse_model(model_text)
text_output = onnx.printer.to_text(model)
```

Sources: [onnx/parser.py:14-73](), [tests/python/printer_test.py:25-43]()

---

## Textual Syntax Format

The textual syntax grammar covers models, graphs, functions, nodes, types, and initializers [docs/Syntax.md:48-101]().

- **Types**: Primitive types (`float`, `int32`, `int64`, `bool`, etc.), sequences (`seq(...)`), maps (`map(...)`), optionals (`optional(...)`), and opaque types (`opaque(...)`) [docs/Syntax.md:56-61]().
- **Nodes**: Written as `output = OpType<attrs>(inputs)` or `[label] output = OpType(inputs) <attrs>` [docs/Syntax.md:88-90]().

Sources: [docs/Syntax.md:46-113](), [tests/cpp/parser_test.cc:75-164]()

---

## Integration with Serialization System

The textual format integrates with ONNX's serialization registry framework, enabling text-based serialization and deserialization via `load_model()` and `save_model()` [onnx/serialization.py:51-167]().

Sources: [tests/python/printer_test.py:25-55]()

---

## Usage Examples and Patterns

- **Round-trip testing**: Parsing a graph string, printing it back, and asserting semantic and textual equivalence [tests/python/printer_test.py:25-43]().
- **Quoted string symbolic dimensions**: Handling spaces and expressions in shape parameters like `float["M + N"]` [tests/python/printer_test.py:44-55]().
- **Opaque types**: Supporting custom domain types through `opaque(domain, Name)` syntax [tests/python/printer_test.py:56-76]().

Sources: [tests/python/printer_test.py:1-193](), [tests/cpp/parser_test.cc:1-909]()

---

# Page: Reference Implementation (Python Runtime)

# Reference Implementation (Python Runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ShapeAnnotationSemantics.md](docs/ShapeAnnotationSemantics.md)
- [onnx/backend/test/__init__.py](onnx/backend/test/__init__.py)
- [onnx/backend/test/case/node/resize.py](onnx/backend/test/case/node/resize.py)
- [onnx/reference/op_run.py](onnx/reference/op_run.py)
- [onnx/reference/ops/experimental/op_im2col.py](onnx/reference/ops/experimental/op_im2col.py)
- [onnx/reference/ops/op_clip.py](onnx/reference/ops/op_clip.py)
- [onnx/reference/ops/op_constant.py](onnx/reference/ops/op_constant.py)
- [onnx/reference/ops/op_conv.py](onnx/reference/ops/op_conv.py)
- [onnx/reference/ops/op_gather_elements.py](onnx/reference/ops/op_gather_elements.py)
- [onnx/reference/ops/op_if.py](onnx/reference/ops/op_if.py)
- [onnx/reference/ops/op_loop.py](onnx/reference/ops/op_loop.py)
- [onnx/reference/ops/op_resize.py](onnx/reference/ops/op_resize.py)
- [onnx/reference/ops/op_scan.py](onnx/reference/ops/op_scan.py)
- [onnx/reference/ops/op_scatter_elements.py](onnx/reference/ops/op_scatter_elements.py)
- [onnx/reference/reference_evaluator.py](onnx/reference/reference_evaluator.py)
- [onnx/reference/shape_annotation_checker.py](onnx/reference/shape_annotation_checker.py)
- [tests/python/reference_evaluator_test.py](tests/python/reference_evaluator_test.py)

</details>



The ONNX reference implementation provides a pure-Python execution engine (`ReferenceEvaluator`) and a comprehensive suite of reference operator implementations (`onnx/reference/ops`) built on top of NumPy [onnx/reference/reference_evaluator.py:28-33](). Its primary purpose is to validate ONNX operator semantics, execute models for testing and debugging, and serve as an executable specification of the ONNX standard.

---

## 5.1. ReferenceEvaluator Architecture

The core evaluation engine is centered around `ReferenceEvaluator`, which parses ONNX models, graphs, functions, or individual nodes and executes them sequentially [onnx/reference/reference_evaluator.py:28-29](). Each operator is mapped to an instance of an `OpRun` subclass [onnx/reference/op_run.py:144](), which unpacks attributes, handles inputs, and performs the underlying NumPy computations. 

Control-flow operators (`If`, `Loop`, `Scan`) and function bodies require specialized execution contexts where nested subgraphs (`GraphProto`) are evaluated recursively with lexical capture and variable scoping rules [onnx/reference/ops/op_if.py:15](), [onnx/reference/ops/op_loop.py:11](), [onnx/reference/ops/op_scan.py:11](). Additionally, the runtime supports optional shape annotation checking (`ShapeAnnotationChecker`) to validate tensor shapes dynamically against static declarations [onnx/reference/reference_evaluator.py:50-59]().

```mermaid
title "Execution Flow from Model Proto to NumPy Evaluation"
graph TD
    ModelInput["User Model / Proto"] --> RefEval["ReferenceEvaluator (onnx/reference/reference_evaluator.py)"]
    RefEval --> OpDispatcher["Operator Dispatcher"]
    OpDispatcher --> OpRunClass["OpRun Base Class (onnx/reference/op_run.py)"]
    OpRunClass --> NumPyOp["NumPy / Specialized Op Implementation (onnx/reference/ops/)"]
```
*Sources: [onnx/reference/reference_evaluator.py:28-61](), [onnx/reference/op_run.py:144-185]()*

For comprehensive documentation of `ReferenceEvaluator`, `OpRun`, op dispatch, control-flow execution, and shape annotation checking, see [ReferenceEvaluator Architecture](#5.1).

---

## 5.2. Reference Operator Implementations

Operator implementations are organized under the `onnx/reference/ops` directory [onnx/reference/reference_evaluator.py:89-90](). Each operator version or variant is registered in central registries such as `_op_list.py` [onnx/reference/reference_evaluator.py:93-96](). Domain-specific operators—such as traditional machine learning operators (`ai.onnx.ml`), experimental features, and preview training operators (`ai.onnx.preview.training`)—are isolated in dedicated subpackages.

The implementations leverage NumPy vectorization where possible while faithfully adhering to complex operator specifications, such as multi-dimensional pooling (`MaxUnpool`), padded convolutions (`Conv`), interpolation and resizing (`Resize`), and sparse tensor manipulations [onnx/reference/ops/op_conv.py:56](), [onnx/reference/ops/op_resize.py]().

```mermaid
title "Control Flow and Subgraph Execution Hierarchy"
graph TD
    ParentNode["Control Flow Node (If, Loop, Scan)"] --> SubclassOp["OpRun Subclass (op_if.py, op_loop.py, op_scan.py)"]
    SubclassOp --> ContextMgr["Context & Lexical Scope Capture"]
    ContextMgr --> SubgraphExec["Subgraph Evaluator (GraphProto)"]
    SubgraphExec --> RecursiveEval["Recursive ReferenceEvaluator"]
```
*Sources: [onnx/reference/ops/op_if.py:15-41](), [onnx/reference/ops/op_loop.py:11-32](), [onnx/reference/ops/op_scan.py:11-60]()*

For complete details on the operator implementation tree, registration mechanisms (`_op_list`), domain subpackages, and representative math/tensor implementations, see [Reference Operator Implementations](#5.2).

---

# Page: ReferenceEvaluator Architecture

# ReferenceEvaluator Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ShapeAnnotationSemantics.md](docs/ShapeAnnotationSemantics.md)
- [onnx/reference/op_run.py](onnx/reference/op_run.py)
- [onnx/reference/ops/experimental/op_im2col.py](onnx/reference/ops/experimental/op_im2col.py)
- [onnx/reference/ops/op_conv.py](onnx/reference/ops/op_conv.py)
- [onnx/reference/ops/op_if.py](onnx/reference/ops/op_if.py)
- [onnx/reference/ops/op_loop.py](onnx/reference/ops/op_loop.py)
- [onnx/reference/ops/op_scan.py](onnx/reference/ops/op_scan.py)
- [onnx/reference/reference_evaluator.py](onnx/reference/reference_evaluator.py)
- [onnx/reference/shape_annotation_checker.py](onnx/reference/shape_annotation_checker.py)

</details>



The purpose of this document is to provide a complete technical specification of the pure-Python ONNX reference evaluation runtime (`ReferenceEvaluator`). This runtime executes ONNX models, graphs, functions, and nodes to validate operator semantics and model correctness. It covers the core `ReferenceEvaluator` class, the `OpRun` operator base class, operator dispatch mechanisms, control-flow subgraph execution (`If`, `Loop`, `Scan`), and runtime shape/type annotation checking.

---

## 1. Overview and Core Entry Points

The `ReferenceEvaluator` class serves as the primary engine for executing ONNX protocol buffers (`ModelProto`, `GraphProto`, `FunctionProto`, or `NodeProto`) purely in Python using NumPy and core Python structures [onnx/reference/reference_evaluator.py:28-31](). While official specifications override this reference implementation in case of discrepancies [onnx/reference/reference_evaluator.py:31-33](), it provides a readable, inspectable execution environment.

When initialized with an ONNX model or filename, `ReferenceEvaluator` parses the graph topology, resolves operator implementations, and exposes a `.run()` method similar to ONNX Runtime [onnx/reference/reference_evaluator.py:28-76](). It supports verbose logging of intermediate tensor values, custom operator injection via `new_ops`, and optional runtime shape annotation validation [onnx/reference/reference_evaluator.py:39-60]().

```mermaid
graph TD
    A["ModelProto/GraphProto/NodeProto"] --> B["ReferenceEvaluator.__init__"]
    B --> C["Graph Parser & Topological Sorter"]
    C --> D["Node-to-OpRun Dispatcher"]
    D --> E["OpRun._run execution"]
    E --> F["Shape/Type Annotation Checker"]
    F --> G["Final Outputs (numpy.ndarray)"]
    
    subclass["Code Entities"]
    style A fill:#fff,stroke:#000
    style B fill:#fff,stroke:#000
    style D fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
```
*Diagram 1: ReferenceEvaluator End-to-End Execution Flow mapping graph protos to operator implementations.*

Sources: `[onnx/reference/reference_evaluator.py:28-76]()`, `[onnx/reference/shape_annotation_checker.py:95-133]()`

---

## 2. Operator Execution Foundation (`OpRun` and Dispatch)

Every operator implementation in the reference runtime inherits from the abstract base class `OpRun` [onnx/reference/op_run.py:144-145](). 

### The `OpRun` Lifecycle
When a node is evaluated, `OpRun` performs the following initialization steps:
1. Validates `run_params` (requiring `opsets`, `new_ops`, and a logging function `log`) [onnx/reference/op_run.py:160-169]().
2. Resolves the operator schema (`OpSchema`) using either a class-level `op_schema` attribute or global schema lookups (`_schemas`) [onnx/reference/op_run.py:47-66, 172-182]().
3. Automatically loads and converts ONNX attributes (`AttributeProto` instances) into Python or NumPy scalar/array representations via `_attribute_conversion_function` [onnx/reference/op_run.py:108-135, 184]().

```mermaid
graph TD
    Node["NodeProto"] --> Init["OpRun.__init__"]
    Init --> Schema["_schemas lookup / OpSchema resolution"]
    Init --> Attr["_load_attributes() using _attribute_conversion_function"]
    Attr --> Run["_run(*inputs, **attributes)"]
    Run --> Output["Check and Fix Outputs"]
    
    style Init fill:#fff,stroke:#000
    style Run fill:#fff,stroke:#000
    style Attr fill:#fff,stroke:#000
```
*Diagram 2: OpRun Initialization and Execution Lifecycle.*

### Operator Dispatch and Custom Ops
Operators are organized under `onnx/reference/ops/` and registered in `_op_list.py` [onnx/reference/reference_evaluator.py:89-95](). Users can also supply custom operators by subclassing `OpRun` and providing an `op_domain` attribute, then passing the class list via the `new_ops` parameter [onnx/reference/reference_evaluator.py:44-49, 107-124]().

Sources: `[onnx/reference/op_run.py:47-185]()`, `[onnx/reference/reference_evaluator.py:44-124]()`

---

## 3. Control-Flow and Subgraph Execution (`If`, `Loop`, `Scan`)

Control flow operators (`If`, `Loop`, and `Scan`) require executing nested subgraphs (`GraphProto` or `FunctionProto`) while managing lexical scoping, context capture, and loop-carried dependencies. These operators implement `need_context() -> bool` to request access to outer-scope variables [onnx/reference/ops/op_if.py:25-31](), `[onnx/reference/ops/op_loop.py:22-28]`, `[onnx/reference/ops/op_scan.py:54-59]()`.

### The `If` Operator
The `If` operator evaluates a boolean condition tensor (`cond`) and executes either its `then_branch` or `else_branch` subgraph [onnx/reference/ops/op_if.py:33-62](). It verifies that condition tensors are single-element arrays and that branches return valid, non-null outputs [onnx/reference/ops/op_if.py:42-76]().

### The `Loop` Operator
The `Loop` operator implements bounded iterative execution [onnx/reference/ops/op_loop.py:11](). It accepts a trip-count tensor `M`, a termination condition `cond`, and loop-carried state variables (`v_initial` and `args`) [onnx/reference/ops/op_loop.py:30-36](). On each iteration:
* Iteration number `i` and condition `cond` are injected into the subgraph inputs [onnx/reference/ops/op_loop.py:59-64]().
* The loop body is evaluated via `_run_body()` [onnx/reference/ops/op_loop.py:65]().
* Carried outputs are accumulated into sequence lists (`k_carried_away`), which are stacked into final tensors upon termination [onnx/reference/ops/op_loop.py:55-88]().

### The `Scan` Operator
The `Scan` operator iterates over sequence inputs along specified axes (`scan_input_axes`), maintaining loop state variables across iterations and aggregating scan outputs [onnx/reference/ops/op_scan.py:11-182](). It handles lexical capture by merging outer-scope context with per-iteration slice inputs [onnx/reference/ops/op_scan.py:150-160]().

Sources: `[onnx/reference/ops/op_if.py:15-77]()`, `[onnx/reference/ops/op_loop.py:11-88]()`, `[onnx/reference/ops/op_scan.py:11-182]()`

---

## 4. Runtime Shape Annotation Checking

When initialized with `check_shape_annotations=True`, `ReferenceEvaluator` validates every input and computed intermediate value against its declared static shape and type annotations [onnx/reference/reference_evaluator.py:50-59]() as defined in `docs/ShapeAnnotationSemantics.md`.

### `SymbolBindings` and Existential Quantification
Symbolic dimension names (`dim_param`) are treated as existentially quantified once per inference run [onnx/reference/shape_annotation_checker.py:6-12](). The `SymbolBindings` class maintains a dynamic binding map `β` from dimension parameter strings to observed integer sizes [onnx/reference/shape_annotation_checker.py:47-58]().

```mermaid
graph TD
    Val["Tensor Produced at Runtime"] --> CheckType["check_value_against_type (elem_type)"]
    CheckType --> CheckShape["check_shape (rank & dimensions)"]
    CheckShape --> DimCheck{"Dimension Type?"}
    DimCheck -->|dim_value| ValMatch["Verify actual == dim_value"]
    DimCheck -->|dim_param| BindMatch{"Symbolic Name Bound in β?"}
    BindMatch -->|No| BindNew["Bind β[dim_param] = actual"]
    BindMatch -->|Yes| BindVerify["Verify actual == β[dim_param]"]
    ValMatch --> Success["Annotation Satisfied"]
    BindNew --> Success
    BindVerify --> Success
    ValMatch -.->|Mismatch| Err["Raise ShapeAnnotationError"]
    BindVerify -.->|Mismatch| Err
    CheckType -.->|Type Mismatch| Err
    
    style Val fill:#fff,stroke:#000
    style CheckShape fill:#fff,stroke:#000
    style Err fill:#fff,stroke:#000
    style Success fill:#fff,stroke:#000
```
*Diagram 3: Runtime Shape Annotation Checking and Symbol Binding Logic.*

### Key Functions in `shape_annotation_checker.py`
* `SymbolBindings.check_and_bind()`: Validates an axis size against a declared `dim_value` or binds/verifies an entry in `_bindings` for a `dim_param` [onnx/reference/shape_annotation_checker.py:59-90]().
* `check_shape()`: Compares actual tensor rank and shape against `TensorShapeProto`, raising `ShapeAnnotationError` on violations [onnx/reference/shape_annotation_checker.py:95-133]().
* `check_value_against_type()`: Validates tensor element data types against `TypeProto` specifications [onnx/reference/shape_annotation_checker.py:135-163]().

Sources: `[onnx/reference/shape_annotation_checker.py:43-163]()`, `[docs/ShapeAnnotationSemantics.md:7-139]()`

---

# Page: Reference Operator Implementations

# Reference Operator Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/backend/test/case/node/layernormalization.py](onnx/backend/test/case/node/layernormalization.py)
- [onnx/backend/test/case/node/nonmaxsuppression.py](onnx/backend/test/case/node/nonmaxsuppression.py)
- [onnx/backend/test/case/node/reduce_log_sum_exp.py](onnx/backend/test/case/node/reduce_log_sum_exp.py)
- [onnx/reference/ops/_op.py](onnx/reference/ops/_op.py)
- [onnx/reference/ops/_op_list.py](onnx/reference/ops/_op_list.py)
- [onnx/reference/ops/_quant_utils.py](onnx/reference/ops/_quant_utils.py)
- [onnx/reference/ops/aionnx_preview/_op_list.py](onnx/reference/ops/aionnx_preview/_op_list.py)
- [onnx/reference/ops/aionnx_preview_training/_op_list.py](onnx/reference/ops/aionnx_preview_training/_op_list.py)
- [onnx/reference/ops/aionnxml/_op_list.py](onnx/reference/ops/aionnxml/_op_list.py)
- [onnx/reference/ops/aionnxml/op_array_feature_extractor.py](onnx/reference/ops/aionnxml/op_array_feature_extractor.py)
- [onnx/reference/ops/experimental/_op_list.py](onnx/reference/ops/experimental/_op_list.py)
- [onnx/reference/ops/op_col2im.py](onnx/reference/ops/op_col2im.py)
- [onnx/reference/ops/op_deform_conv.py](onnx/reference/ops/op_deform_conv.py)
- [onnx/reference/ops/op_dequantize_linear.py](onnx/reference/ops/op_dequantize_linear.py)
- [onnx/reference/ops/op_grid_sample.py](onnx/reference/ops/op_grid_sample.py)
- [onnx/reference/ops/op_layer_normalization.py](onnx/reference/ops/op_layer_normalization.py)
- [onnx/reference/ops/op_lp_pool.py](onnx/reference/ops/op_lp_pool.py)
- [onnx/reference/ops/op_non_max_suppression.py](onnx/reference/ops/op_non_max_suppression.py)
- [onnx/reference/ops/op_quantize_linear.py](onnx/reference/ops/op_quantize_linear.py)
- [onnx/reference/ops/op_reduce_l1.py](onnx/reference/ops/op_reduce_l1.py)
- [onnx/reference/ops/op_reduce_l2.py](onnx/reference/ops/op_reduce_l2.py)
- [onnx/reference/ops/op_reduce_log_sum.py](onnx/reference/ops/op_reduce_log_sum.py)
- [onnx/reference/ops/op_reduce_log_sum_exp.py](onnx/reference/ops/op_reduce_log_sum_exp.py)
- [onnx/reference/ops/op_reduce_max.py](onnx/reference/ops/op_reduce_max.py)
- [onnx/reference/ops/op_reduce_mean.py](onnx/reference/ops/op_reduce_mean.py)
- [onnx/reference/ops/op_reduce_min.py](onnx/reference/ops/op_reduce_min.py)
- [onnx/reference/ops/op_reduce_prod.py](onnx/reference/ops/op_reduce_prod.py)
- [onnx/reference/ops/op_reduce_sum.py](onnx/reference/ops/op_reduce_sum.py)
- [onnx/reference/ops/op_reduce_sum_square.py](onnx/reference/ops/op_reduce_sum_square.py)
- [onnx/reference/ops/op_rms_normalization.py](onnx/reference/ops/op_rms_normalization.py)
- [onnx/reference/ops/op_roi_align.py](onnx/reference/ops/op_roi_align.py)
- [onnx/reference/ops/op_string_normalizer.py](onnx/reference/ops/op_string_normalizer.py)
- [onnx/reference/ops/op_tfidf_vectorizer.py](onnx/reference/ops/op_tfidf_vectorizer.py)
- [onnx/reference/ops/op_topk.py](onnx/reference/ops/op_topk.py)
- [onnx/tools/replace_constants.py](onnx/tools/replace_constants.py)

</details>



## Purpose and Scope
This document covers section 5.2 of the ONNX wiki, detailing the structure and implementation of reference operators under the `onnx/reference/ops/` directory. The pure-Python reference evaluator uses these implementations to execute models and validate operator semantics against ONNX specifications. 

This page documents:
- The operator registration mechanism (`_op_list.py`).
- Domain subpackages (`ai.onnx.ml`, experimental, preview training).
- Representative operator implementations (reductions, pooling, quantization, resizing, and specialized operators).

---

## 1. The Operator Tree and Registration (`_op_list.py`)

The primary domain operators are housed in `onnx/reference/ops/`. Each operator implementation is registered via `onnx/reference/ops/_op_list.py` [onnx/reference/ops/_op_list.py:1-269](). 

### Naming Conventions
- **Current / Default Version:** Named without a suffix (e.g., `Abs`, `Add`, `Concat`). These represent the latest implemented semantics for the operator.
- **Version-Specific Implementations:** Uses an underscore followed by the opset or version number (e.g., `ArgMax_1`, `ArgMax_12`, `Cast_1`, `Cast_19`, `Cast_24`, `ReduceSum_1`, `ReduceSum_13`).
- **Domain Separation:** Alternative domains such as traditional machine learning operators reside in dedicated subdirectories like `onnx/reference/ops/aionnxml/` [onnx/reference/ops/aionnxml/_op_list.py:1-121]().

```mermaid
graph TD
    A["ReferenceEvaluator"] --> B["onnx/reference/ops/_op_list.py"]
    B --> C["OpRun Base Classes (onnx/reference/ops/_op.py)"]
    B --> D["Main Domain Operators (op_abs.py, op_add.py, etc.)"]
    B --> E["Domain Subpackages"]
    
    E --> F["ai.onnx.ml (onnx/reference/ops/aionnxml/_op_list.py)"]
    E --> G["experimental (onnx/reference/ops/experimental/_op_list.py)"]
    E --> H["preview training (onnx/reference/ops/aionnx_preview_training/_op_list.py)"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [onnx/reference/ops/_op_list.py](), [onnx/reference/ops/aionnxml/_op_list.py]()*, [onnx/reference/ops/_op.py]()

---

## 2. Domain Subpackages

In addition to the standard `ai.onnx` domain, ONNX supports specialized domains packaged as subdirectories under `onnx/reference/ops/`:

| Subpackage Directory | Domain Name | Description |
| :--- | :--- | :--- |
| `onnx/reference/ops/aionnxml/` | `ai.onnx.ml` | Traditional machine learning models (linear models, support vector machines, tree ensembles, feature vectorizers) [onnx/reference/ops/aionnxml/_op_list.py:1-121](). |
| `onnx/reference/ops/experimental/` | Experimental | Newly proposed or highly experimental operators undergoing evaluation. |
| `onnx/reference/ops/aionnx_preview_training/` | Training Preview | Operators specific to gradient computation and training extensions. |

### Domain Loading Architecture
Each subpackage provides its own `load_op` and `_build_registered_operators` mechanism to route nodes to the correct runtime class based on the requested domain string and version history.

```mermaid
sequenceDiagram
    participant RE as ReferenceEvaluator
    participant LD as load_op (_op_list.py)
    participant ML as aionnxml.load_op (_op_list.py)
    participant CLS as OpRun Implementation

    RE->>LD: load_op(domain, op_type, version)
    alt domain == "ai.onnx"
        LD->>CLS: Fetch standard operator class
    else domain == "ai.onnx.ml"
        LD->>ML: Forward to aionnxml.load_op()
        ML->>CLS: Fetch ai.onnx.ml operator class (e.g. LinearClassifier)
    end
    CLS-->>RE: Return OpRun subclass instance
```

*Sources: [onnx/reference/ops/_op_list.py](), [onnx/reference/ops/aionnxml/_op_list.py]()*, [onnx/reference/ops/aionnxml/_op_run_aionnxml.py]()

---

## 3. Representative Operator Implementations

Reference implementations inherit from helper base classes defined in `onnx/reference/ops/_op.py` (such as `OpRunUnary`, `OpRunBinary`, and `OpRunReduceNumpy`) or directly from `OpRun` [onnx/reference/op_run.py](). Below are representative categories.

### A. Reductions (`OpRunReduceNumpy`)
Reduction operators like `ReduceSum`, `ReduceMax`, and `ReduceLogSumExp` inherit from `OpRunReduceNumpy` [onnx/reference/ops/_op.py:133-182](), which handles axis normalization, empty axes, and constant reduction fallbacks.

- **`ReduceSum`**: Implements `ReduceSum_1` and `ReduceSum_13` using `np.sum` [onnx/reference/ops/op_reduce_sum.py:11-35]().
- **`ReduceMax`**: Implements `ReduceMax_1` and `ReduceMax_18`, handling empty data inputs by returning type-appropriate minimum values (`np.iinfo(data.dtype).min` or `-np.inf`) [onnx/reference/ops/op_reduce_max.py:11-47]().
- **`ReduceLogSumExp`**: Implements numerical stability shifts (`compute_log_sum_exp`) and integer input validation (since integer inputs were deprecated/removed from the schema) [onnx/reference/ops/op_reduce_log_sum_exp.py:11-58]().

```mermaid
graph TD
    A["OpRunReduceNumpy"] --> B["ReduceSum_1 / ReduceSum_13"]
    A --> C["ReduceMax_1 / ReduceMax_18"]
    A --> D["ReduceLogSumExp_1 / ReduceLogSumExp_18"]
    
    C --> C1["Handle Empty Data (data.size == 0)"]
    C1 --> C2["Assign minvalue (-inf or iinfo.min)"]
    C2 --> C3["reduce_constant()"]

    D --> D1["compute_log_sum_exp()"]
    D1 --> D2["Max shift subtraction"]
    D2 --> D3["Exp & Sum & Log"]

    style A fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [onnx/reference/ops/_op.py](), [onnx/reference/ops/op_reduce_sum.py](), [onnx/reference/ops/op_reduce_max.py](), [onnx/reference/ops/op_reduce_log_sum_exp.py]()*, [onnx/reference/ops/op_reduce_sum_square.py]()

### B. Quantization (`QuantizeLinear` & `DequantizeLinear`)
Quantization operators map floating-point tensors to quantized integer or low-precision floating types (`UINT8`, `INT8`, `FLOAT8E4M3FN`, `FLOAT4E2M1`, etc.).

- **`_CommonQuantizeLinear`**: Handles axis reshaping via `_reshape_input`, scale broadcasting, zero-point alignment, clipping against `_QUANT_INTEGER_RANGES`, and saturation casting [onnx/reference/ops/op_quantize_linear.py:49-125]().
- **Version Subclasses**: `QuantizeLinear_10`, `QuantizeLinear_19`, `QuantizeLinear_21`, `QuantizeLinear_23`, and `QuantizeLinear_25` gradually introduce parameters such as `saturate`, `block_size`, `output_dtype`, and `precision` [onnx/reference/ops/op_quantize_linear.py:128-200]().

*Sources: [onnx/reference/ops/op_quantize_linear.py](), [onnx/reference/ops/_quant_utils.py](), [onnx/reference/ops/op_dequantize_linear.py]()*

### C. Advanced Tensor Manipulation (`TopK` & `NonMaxSuppression`)
- **`TopK`**: `_CommonTopK` and its versioned counterparts (`TopK_1`, `TopK_10`, `TopK_11`) leverage `topk_sorted_implementation`, utilizing `np.lexsort` and `np.take_along_axis` for stable tie-breaking and sorting along arbitrary axes [onnx/reference/ops/op_topk.py:11-112]().
- **`NonMaxSuppression`**: Implements bounding box filtering (`suppress_by_iou`) supporting both coordinate formats `[y1, x1, y2, x2]` (`center_point_box = 0`) and `[x_center, y_center, width, height]` (`center_point_box = 1`), intersection-over-union (IoU) thresholding, and score thresholding [onnx/reference/ops/op_non_max_suppression.py:44-211]().

*Sources: [onnx/reference/ops/op_topk.py](), [onnx/reference/ops/op_non_max_suppression.py](), [onnx/backend/test/case/node/nonmaxsuppression.py]()*

---

## 4. Summary of Key Runtime Base Classes

| Class Name | Source File | Role |
| :--- | :--- | :--- |
| `OpRun` | `onnx/reference/op_run.py` | Root base class for all reference operator implementations. |
| `OpRunUnary` | `onnx/reference/ops/_op.py` | Base for unary operators; verifies input/output exception boundaries [onnx/reference/ops/_op.py:16-37](). |
| `OpRunBinary` | `onnx/reference/ops/_op.py` | Base for binary operators; checks input type matching [onnx/reference/ops/_op.py:62-93](). |
| `OpRunReduceNumpy` | `onnx/reference/ops/_op.py` | Base for reduction operators; standardizes axis handling and empty tensor reduction [onnx/reference/ops/_op.py:133-182](). |
| `OpRunAiOnnxMl` | `onnx/reference/ops/aionnxml/_op_run_aionnxml.py` | Base class for traditional ML domain operators [onnx/reference/ops/aionnxml/_op_list.py:26-34](). |

*Sources: [onnx/reference/op_run.py](), [onnx/reference/ops/_op.py](), [onnx/reference/ops/aionnxml/_op_run_aionnxml.py]()*

---

# Page: Version Conversion

# Version Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VersionConverter.md](docs/VersionConverter.md)
- [onnx/defs/doc_strings.cc](onnx/defs/doc_strings.cc)
- [onnx/defs/doc_strings.h](onnx/defs/doc_strings.h)
- [onnx/version_converter/adapters/CMakeLists.txt](onnx/version_converter/adapters/CMakeLists.txt)
- [onnx/version_converter/adapters/group_normalization_21_20.h](onnx/version_converter/adapters/group_normalization_21_20.h)
- [onnx/version_converter/adapters/resize_12_13.h](onnx/version_converter/adapters/resize_12_13.h)
- [onnx/version_converter/convert.h](onnx/version_converter/convert.h)
- [tests/python/version_converter/automatic_downgrade_test.py](tests/python/version_converter/automatic_downgrade_test.py)
- [tests/python/version_converter/automatic_upgrade_test.py](tests/python/version_converter/automatic_upgrade_test.py)
- [tests/python/version_converter_test.py](tests/python/version_converter_test.py)

</details>



The version converter provides facilities for upgrading and downgrading ONNX models between different opset versions within the default domain (`""` or `"ai.onnx"`). Its primary purpose is to maintain backward and forward compatibility for models and backends without requiring runtime implementations to support every historical version of an operator [docs/VersionConverter.md:7-15](), [onnx/version_converter/convert.h:5-7]().

---

## 6.1. Converter Architecture and API

The conversion system centers around `BaseVersionConverter`, `DefaultVersionConverter`, and the top-level C++ function `ConvertVersion` [docs/VersionConverter.md:29-40](), [onnx/version_converter/convert.h:75-77](). The converter operates on an in-memory graph representation (`Graph`, `Node`, `Value`) rather than raw protocol buffers, enabling complex topological transformations [docs/VersionConverter.md:14-15](), [docs/VersionConverter.md:46](). 

Python bindings expose these capabilities via `onnx.version_converter.convert_version()` [tests/python/version_converter_test.py:43-45]().

For detailed documentation on the conversion engine, `BaseConverter`, `ConvertVersion`, adapter registration, and Python APIs, see [Converter Architecture and API](#6.1).

### Diagram: Conversion Engine Workflow
```mermaid
graph TD
  ModelProtoInput["ModelProto Input"] --> ConvertVersion["ConvertVersion"]
  ConvertVersion --> DefaultVC["DefaultVersionConverter"]
  DefaultVC --> GraphIR["std::shared_ptr<Graph>"]
  GraphIR --> ApplyAdapters["Adapter::adapt()"]
  ApplyAdapters --> ModelProtoOutput["Converted ModelProto"]
```
Sources: [docs/VersionConverter.md:29-40](), [onnx/version_converter/convert.h:75-126](), [tests/python/version_converter_test.py:33-47]()

---

## 6.2. Writing Version Adapters

Individual operator version changes are encapsulated in subclasses of the `Adapter` base class located in `onnx/version_converter/adapters/` [docs/VersionConverter.md:42-47](), [onnx/version_converter/adapters/adapter.h](). Adapters typically transform nodes from version $i$ to $i+1$ (upgrades) or $i+1$ to $i$ (downgrades) [docs/VersionConverter.md:48-50](). 

Common examples include per-operator adjustments for `Pad`, `Resize`, `Softmax`, `Upsample`, `Reshape`, `Gemm`, and attribute-to-input/input-to-attribute conversions [onnx/version_converter/convert.h:20-74]().

For detailed guides on implementing transformers and operator-specific adapters, see [Writing Version Adapters](#6.2).

### Diagram: Adapter Registration and Execution Hierarchy
```mermaid
graph TD
  AdapterBase["Adapter (Base Class)"] --> ConcreteAdapter["Per-Op Adapters (e.g., Resize_12_13, GroupNormalization_21_20)"]
  ConcreteAdapter --> RegMethod["DefaultVersionConverter::DefaultVersionConverter()"]
  RegMethod --> RegisterCall["BaseVersionConverter::registerAdapter()"]
```
Sources: [docs/VersionConverter.md:42-50](), [onnx/version_converter/convert.h:122-146](), [onnx/version_converter/adapters/group_normalization_21_20.h:18-21](), [onnx/version_converter/adapters/resize_12_13.h:15-18]()

---

## 6.3. Automatic Upgrade and Downgrade Testing

The conversion framework includes automated test suites under `tests/python/version_converter/` (`automatic_upgrade_test.py` and `automatic_downgrade_test.py`) that systematically validate operator upgrade and downgrade paths against model checker rules and reference evaluations [tests/python/version_converter/automatic_downgrade_test.py:19-24](), [tests/python/version_converter/automatic_upgrade_test.py:21-29]().

For details on test coverage and execution frameworks, see [Converter Architecture and API](#6.1).

Sources: [tests/python/version_converter_test.py:32-48](), [tests/python/version_converter/automatic_downgrade_test.py:19-24](), [tests/python/version_converter/automatic_upgrade_test.py:21-29]()

---

# Page: Converter Architecture and API

# Converter Architecture and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/defs/doc_strings.cc](onnx/defs/doc_strings.cc)
- [onnx/defs/doc_strings.h](onnx/defs/doc_strings.h)
- [onnx/version_converter.py](onnx/version_converter.py)
- [onnx/version_converter/BaseConverter.h](onnx/version_converter/BaseConverter.h)
- [onnx/version_converter/adapters/CMakeLists.txt](onnx/version_converter/adapters/CMakeLists.txt)
- [onnx/version_converter/adapters/cast_9_8.h](onnx/version_converter/adapters/cast_9_8.h)
- [onnx/version_converter/adapters/extend_supported_types.h](onnx/version_converter/adapters/extend_supported_types.h)
- [onnx/version_converter/adapters/group_normalization_20_21.h](onnx/version_converter/adapters/group_normalization_20_21.h)
- [onnx/version_converter/adapters/group_normalization_21_20.h](onnx/version_converter/adapters/group_normalization_21_20.h)
- [onnx/version_converter/adapters/range_27_26.h](onnx/version_converter/adapters/range_27_26.h)
- [onnx/version_converter/adapters/resize_12_13.h](onnx/version_converter/adapters/resize_12_13.h)
- [onnx/version_converter/adapters/scan_8_9.h](onnx/version_converter/adapters/scan_8_9.h)
- [onnx/version_converter/adapters/scan_9_8.h](onnx/version_converter/adapters/scan_9_8.h)
- [onnx/version_converter/adapters/scatter_16_15.h](onnx/version_converter/adapters/scatter_16_15.h)
- [onnx/version_converter/adapters/transformers.h](onnx/version_converter/adapters/transformers.h)
- [onnx/version_converter/adapters/upsample_6_7.h](onnx/version_converter/adapters/upsample_6_7.h)
- [onnx/version_converter/adapters/upsample_8_9.h](onnx/version_converter/adapters/upsample_8_9.h)
- [onnx/version_converter/adapters/upsample_9_10.h](onnx/version_converter/adapters/upsample_9_10.h)
- [onnx/version_converter/convert.cc](onnx/version_converter/convert.cc)
- [onnx/version_converter/convert.h](onnx/version_converter/convert.h)
- [tests/python/version_converter/automatic_downgrade_test.py](tests/python/version_converter/automatic_downgrade_test.py)
- [tests/python/version_converter/automatic_upgrade_test.py](tests/python/version_converter/automatic_upgrade_test.py)
- [tests/python/version_converter_metadata_test.py](tests/python/version_converter_metadata_test.py)
- [tests/python/version_converter_test.py](tests/python/version_converter_test.py)

</details>



## Purpose and Scope
The ONNX version converter facilitates the migration of ONNX models between different operator set (opset) versions within the default domain (`""` or `"ai.onnx"`). This leaf page documents the underlying C++ architecture (`BaseVersionConverter`, `DefaultVersionConverter`), the adapter registry and lookup mechanism, the Python-to-C++ binding layer (`version_converter.py`), and the automated upgrade/downgrade test suites.

---

## 1. Python API and C++ Binding Layer
The public Python interface for version conversion is provided by `onnx/version_converter.py`. This module validates input arguments, serializes the `ModelProto` into a byte string, and invokes the underlying C++ extension module `onnx.onnx_cpp2py_export.version_converter`.

The primary Python function, `convert_version(model, target_version)`, checks that the model is an instance of `ModelProto` and the target version is an integer [onnx/version_converter.py:17-37](). It delegates execution to the compiled binary module and deserializes the resulting byte string back into a Python `ModelProto` object [onnx/version_converter.py:38-40](). Exceptions raised during C++ conversion (such as `ConvertError`) are bridged back to Python [onnx/version_converter.py:43]().

The C++ entry point `ConvertVersion` is defined in `onnx/version_converter/convert.cc` [onnx/version_converter/convert.cc:16-31](). Before passing the model to the conversion engine, it invokes shape inference via `shape_inference::InferShapes(inferred_model)` [onnx/version_converter/convert.cc:18](), extracts the initial opset version from `opset_import()` [onnx/version_converter/convert.cc:20-27](), instantiates `DefaultVersionConverter`, and executes `convert_version` [onnx/version_converter/convert.cc:29-30]().

```mermaid
graph TD
    A["python_api_call[onnx.version_converter.convert_version]"] --> B["serialize_model[ModelProto.SerializeToString]"]
    B --> C["cpp_export[onnx_cpp2py_export.version_converter.convert_version]"]
    C --> D["cpp_entry[ONNX_NAMESPACE::version_conversion::ConvertVersion]"]
    D --> E["shape_inference[shape_inference::InferShapes]"]
    E --> F["converter_instantiation[DefaultVersionConverter::convert_version]"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 1: Python-to-C++ Conversion Execution Flow (Natural Language to Code Entity Space)*

Sources: `onnx/version_converter.py`, `onnx/version_converter/convert.cc`

---

## 2. Conversion Engine (`BaseConverter` and `DefaultVersionConverter`)
The core conversion logic is structured around two primary C++ classes: `BaseVersionConverter` (defined in `onnx/version_converter/BaseConverter.h`) and `DefaultVersionConverter` (defined in `onnx/version_converter/convert.h`).

### `BaseVersionConverter`
`BaseVersionConverter` serves as the abstract base class for version converters [onnx/version_converter/BaseConverter.h:23-75](). It manages:
* An `adapters` map holding nested hash tables mapping operator names, source version identifiers, and target version identifiers to unique adapter pointers `std::unique_ptr<Adapter>` [onnx/version_converter/BaseConverter.h:27-30]()
* An `all_schemas` map indexing all operator schemas by name, domain, and version number [onnx/version_converter/BaseConverter.h:33]()
* The `adapter_lookup` method, which queries the `adapters` map for a matching transformation given a node and version bounds [onnx/version_converter/BaseConverter.h:44-72]()
* Overloaded `registerAdapter` utility methods for inserting custom or generic adapters [onnx/version_converter/BaseConverter.h:77-85]()

### `DefaultVersionConverter`
`DefaultVersionConverter` inherits from `BaseVersionConverter` and implements the default-domain opset conversion rules [onnx/version_converter/convert.h:77]() . 
* Constructor [onnx/version_converter/convert.h:122-146]() populates `all_schemas` using `OpSchemaRegistry::get_all_schemas_with_history()` [onnx/version_converter/convert.h:127-131]() and registers `NoPreviousVersionAdapter` instances for operators whose minimum supported version is greater than 1 [onnx/version_converter/convert.h:133-146](). It also registers explicit operator-version adapters (e.g., Concat version 3 to 4 [onnx/version_converter/convert.h:155]()).
* `convert_version` validates that the source and target domains belong to the default domain (`""` or `"ai.onnx"`) [onnx/version_converter/convert.cc:140-146](), imports the model proto into an in-memory graph representation via `ImportModelProto(mp_in)` [onnx/version_converter/convert.cc:155](), and triggers graph conversion [onnx/version_converter/convert.cc:157]().
* `convert_graph` iterates incrementally step-by-step (`step = +1` for upgrades, `step = -1` for downgrades) from the initial version to the target version [onnx/version_converter/convert.cc:54-73](). For each node in the graph, it looks up the operator schema [onnx/version_converter/convert.cc:100-107](), retrieves and applies the registered adapter via `op_adapter.adapt(g, cur_op)` [onnx/version_converter/convert.cc:110-123](), and recursively traverses subgraph attributes (such as `AttributeKind::g`) [onnx/version_converter/convert.cc:125-130]().

```mermaid
graph TD
    subclass_class["DefaultVersionConverter"] --> base_class["BaseVersionConverter"]
    base_class --> field_adapters["adapters[unordered_map<string, unordered_map<string, unordered_map<string, unique_ptr<Adapter>>>>]"]
    base_class --> field_schemas["all_schemas[unordered_map<string, unordered_map<string, map<int64_t, const OpSchema*>>>>"]
    base_class --> method_lookup["adapter_lookup(const Node*, const OpSetID&, const OpSetID&)"]
    subclass_class --> method_convert_version["convert_version(const ModelProto&, const OpSetID&, const OpSetID&)"]
    subclass_class --> method_convert_graph["convert_graph(const shared_ptr<Graph>&, const OpSetID&, const OpSetID&)"]

    style subclass_class fill:#none,stroke:#333,stroke-width:2px
    style base_class fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 2: Converter Class Hierarchy and Data Structures (Code Entity Space)*

Sources: `onnx/version_converter/BaseConverter.h`, `onnx/version_converter/convert.h`, `onnx/version_converter/convert.cc`

---

## 3. Adapter Registration and Lookup Mechanism
Adapters encapsulate the syntactic and semantic transformations required to move an operator between two adjacent opset versions.

### Adapter Interface and Base Types
All adapters inherit from the `Adapter` struct (declared in `onnx/version_converter/adapters/adapter.h`). Concrete adapters implement the `adapt(std::shared_ptr<Graph> graph, Node* node) const` method. Helper classes include:
* `GenericAdapter`: Wraps a functional lambda (`NodeTransformerFunction`) to transform node attributes, inputs, or outputs without heavy subclassing [onnx/version_converter/BaseConverter.h:83-85]().
* `NoPreviousVersionAdapter`: Handles operators introduced at an opset version greater than 1 when downgrading past their inception [onnx/version_converter/convert.h:141-144]().

### Example: Scan Operator Adapters (`Scan_8_9` and `Scan_9_8`)
Operators with significant structural changes across versions implement dedicated header files under `onnx/version_converter/adapters/`. For example, `Scan_8_9` upgrades a `Scan` node from opset 8 to 9 by renaming attributes (`directions` to `scan_input_directions`) [onnx/version_converter/adapters/scan_8_9.h:30-35]() and removing the leading batch axis from inputs and outputs [onnx/version_converter/adapters/scan_8_9.h:43-60](). Conversely, `Scan_9_8` handles the downgrade path from opset 9 to 8 by restoring sequence length inputs and re-introducing batch dimensions [onnx/version_converter/adapters/scan_9_8.h:62-82]().

```mermaid
graph TD
    adapter_base["Adapter"] --> generic_adapter["GenericAdapter"]
    adapter_base --> no_prev_adapter["NoPreviousVersionAdapter"]
    adapter_base --> scan_8_9["Scan_8_9"]
    adapter_base --> scan_9_8["Scan_9_8"]
    adapter_base --> pad_adapters["Pad Adapters (pad_10_11.h, pad_18_17.h, pad_19_18.h)"]
    adapter_base --> resize_adapters["Resize Adapters (resize_10_11.h, resize_12_13.h, resize_18_17.h)"]

    style adapter_base fill:#none,stroke:#333,stroke-width:2px
    style scan_8_9 fill:#none,stroke:#333,stroke-width:2px
    style scan_9_8 fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 3: Adapter Subclass Architecture*

Sources: `onnx/version_converter/adapters/adapter.h`, `onnx/version_converter/adapters/scan_8_9.h`, `onnx/version_converter/adapters/scan_9_8.h`, `onnx/version_converter/convert.h`

---

## 4. Automatic Upgrade and Downgrade Testing Framework
Version conversion logic is verified using comprehensive test suites under `tests/python/version_converter/` and `tests/python/version_converter_test.py`.

### Test Suites
* **`TestVersionConverter` (`tests/python/version_converter_test.py`)**: Tests general error handling, backwards-incompatible conversion rejections, non-existent operator conversion failures, undefined inputs/outputs, and structural graph invariants [tests/python/version_converter_test.py:32-187]().
* **`TestAutomaticUpgrade` (`tests/python/version_converter/automatic_upgrade_test.py`)**: Dynamically constructs or loads models at early opset versions, upgrades them to the latest repository opset, and executes `checker.check_model` and shape inference to ensure validity [tests/python/version_converter/automatic_upgrade_test.py:21-29]().
* **`TestAutomaticDowngrade` (`tests/python/version_converter/automatic_downgrade_test.py`)**: Takes models from current opset versions and downgrades them to earlier versions, enforcing strict validation checks [tests/python/version_converter/automatic_downgrade_test.py:19-24]().

Sources: `tests/python/version_converter_test.py`, `tests/python/version_converter/automatic_upgrade_test.py`, `tests/python/version_converter/automatic_downgrade_test.py`

---

# Page: Writing Version Adapters

# Writing Version Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/version_converter/adapters/Attention_24_23.h](onnx/version_converter/adapters/Attention_24_23.h)
- [onnx/version_converter/adapters/axes_input_to_attribute.h](onnx/version_converter/adapters/axes_input_to_attribute.h)
- [onnx/version_converter/adapters/axis_attribute_to_input.h](onnx/version_converter/adapters/axis_attribute_to_input.h)
- [onnx/version_converter/adapters/axis_input_to_attribute.h](onnx/version_converter/adapters/axis_input_to_attribute.h)
- [onnx/version_converter/adapters/broadcast_backward_compatibility.h](onnx/version_converter/adapters/broadcast_backward_compatibility.h)
- [onnx/version_converter/adapters/broadcast_forward_compatibility.h](onnx/version_converter/adapters/broadcast_forward_compatibility.h)
- [onnx/version_converter/adapters/clip_10_11.h](onnx/version_converter/adapters/clip_10_11.h)
- [onnx/version_converter/adapters/compatible.h](onnx/version_converter/adapters/compatible.h)
- [onnx/version_converter/adapters/dropout_11_12.h](onnx/version_converter/adapters/dropout_11_12.h)
- [onnx/version_converter/adapters/gemm_6_7.h](onnx/version_converter/adapters/gemm_6_7.h)
- [onnx/version_converter/adapters/gemm_7_6.h](onnx/version_converter/adapters/gemm_7_6.h)
- [onnx/version_converter/adapters/maxpool_8_7.h](onnx/version_converter/adapters/maxpool_8_7.h)
- [onnx/version_converter/adapters/no_previous_version.h](onnx/version_converter/adapters/no_previous_version.h)
- [onnx/version_converter/adapters/pad_10_11.h](onnx/version_converter/adapters/pad_10_11.h)
- [onnx/version_converter/adapters/q_dq_21_20.h](onnx/version_converter/adapters/q_dq_21_20.h)
- [onnx/version_converter/adapters/remove_consumed_inputs.h](onnx/version_converter/adapters/remove_consumed_inputs.h)
- [onnx/version_converter/adapters/reshape_4_5.h](onnx/version_converter/adapters/reshape_4_5.h)
- [onnx/version_converter/adapters/reshape_5_4.h](onnx/version_converter/adapters/reshape_5_4.h)
- [onnx/version_converter/adapters/resize_10_11.h](onnx/version_converter/adapters/resize_10_11.h)
- [onnx/version_converter/adapters/scatter_10_11.h](onnx/version_converter/adapters/scatter_10_11.h)
- [onnx/version_converter/adapters/softmax_12_13.h](onnx/version_converter/adapters/softmax_12_13.h)
- [onnx/version_converter/adapters/softmax_13_12.h](onnx/version_converter/adapters/softmax_13_12.h)
- [onnx/version_converter/adapters/split_13_12.h](onnx/version_converter/adapters/split_13_12.h)
- [onnx/version_converter/adapters/sum_8_7.h](onnx/version_converter/adapters/sum_8_7.h)
- [onnx/version_converter/adapters/topk_9_10.h](onnx/version_converter/adapters/topk_9_10.h)
- [onnx/version_converter/adapters/type_restriction.h](onnx/version_converter/adapters/type_restriction.h)
- [onnx/version_converter/adapters/upsample_9_8.h](onnx/version_converter/adapters/upsample_9_8.h)
- [onnx/version_converter/helper.cc](onnx/version_converter/helper.cc)
- [onnx/version_converter/helper.h](onnx/version_converter/helper.h)
- [tests/python/version_converter_upsample_safety_test.py](tests/python/version_converter_upsample_safety_test.py)

</details>



The purpose of this document is to detail the implementation of ONNX version adapters located in the `onnx/version_converter/adapters/` directory. Version adapters provide the mechanism for transforming ONNX graph nodes between different operator set (opset) versions. They handle structural changes such as converting attributes to dynamic inputs (or vice-versa), modifying axis conventions, enforcing type restrictions, and managing broadcast requirements.

---

## 1. The `Adapter` Base Class and Architecture

All version adapters inherit from the abstract base class `Adapter` [onnx/version_converter/adapters/adapter.h](). An adapter instance is parameterized by the target operator name, initial `OpSetID`, and target `OpSetID`. 

During conversion, the converter engine invokes the virtual `adapt(std::shared_ptr<Graph> graph, Node* node)` method on matching nodes to perform in-place graph and node modifications. Specialized subclasses implement specific upgrade or downgrade paths between consecutive or non-consecutive opset versions.

```mermaid
graph TD
    A["Adapter"] --> B["Upsample_9_8"]
    A --> C["Pad_10_11"]
    A --> D["Resize_10_11"]
    A --> E["Reshape_5_4"]
    A --> F["Softmax_13_12"]
    A --> G["Gemm_7_6"]
    A --> H["TypeRestriction"]
    A --> I["BroadcastForwardCompatibility"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
*Diagram 1: Inheritance Hierarchy of Version Adapters bridging to Code Entity Space.*
Sources: `onnx/version_converter/adapters/adapter.h`, `onnx/version_converter/adapters/upsample_9_8.h`, `onnx/version_converter/adapters/pad_10_11.h`, `onnx/version_converter/adapters/resize_10_11.h`, `onnx/version_converter/adapters/reshape_5_4.h`, `onnx/version_converter/adapters/softmax_13_12.h`, `onnx/version_converter/adapters/gemm_7_6.h`, `onnx/version_converter/adapters/type_restriction.h`, `onnx/version_converter/adapters/broadcast_forward_compatibility.h`

---

## 2. Common Transformer Helpers

Helper functions defined in `onnx/version_converter/helper.cc` and `onnx/version_converter/helper.h` assist adapters in evaluating tensor shapes, compatibility, and broadcasting semantics.

*   `check_numpy_unibroadcastable_and_require_broadcast`: Evaluates whether a larger input dimension vector can unibroadcast to a smaller one, returning a flag indicating broadcast requirement [onnx/version_converter/helper.cc:12-32]().
*   `assert_numpy_multibroadcastable`: Validates NumPy-style multi-input broadcast compatibility across dimension arrays [onnx/version_converter/helper.cc:34-64]().
*   `assertInputsAvailable`: Verifies that node inputs are fully shaped and non-parametric before performing structural transformations [onnx/version_converter/helper.cc:72-79]().

Sources: `onnx/version_converter/helper.cc`, `onnx/version_converter/helper.h`

---

## 3. Per-Operator Adapters

### Upsample (`Upsample_9_8`)
The `Upsample_9_8` adapter converts `Upsample` from opset 9 to opset 8 [onnx/version_converter/adapters/upsample_9_8.h:20-21](). Opset 9 introduced `scales` as a dynamic input tensor, whereas opset 8 required `scales` as a floating-point attribute (`kscales`). 
*   It retrieves the second input representing scales [onnx/version_converter/adapters/upsample_9_8.h:27-30]().
*   It inspects initializers or `Constant` nodes to extract scale values [onnx/version_converter/adapters/upsample_9_8.h:32-68]().
*   It populates `node->fs_(kscales, ...)` and removes the dynamic input [onnx/version_converter/adapters/upsample_9_8.h:43-48]().

```mermaid
sequenceDiagram
    participant G as "Graph"
    participant N as "Node"
    participant A as "Upsample_9_8"

    A->>N: "inputs()[1] (scales)"
    N->>G: "graph->initializers() or Constant node"
    G-->>A: "Extract float values"
    A->>N: "node->fs_(kscales, d_values)"
    A->>N: "node->removeInput(1)"
```
*Diagram 2: Data flow inside `Upsample_9_8::adapt_upsample_9_8`.*
Sources: `onnx/version_converter/adapters/upsample_9_8.h`

### Pad (`Pad_10_11`)
The `Pad_10_11` adapter upgrades `Pad` from opset 10 to opset 11 [onnx/version_converter/adapters/pad_10_11.h:16-18](). In opset 10, `pads` and `value` were attributes; opset 11 turns them into required/optional dynamic inputs.
*   It converts `node->is(kpads)` into an initializer-backed `Tensor` and adds it as an input via `graph->addInitializerAndCreateValue` [onnx/version_converter/adapters/pad_10_11.h:20-30]().
*   It removes the `kpads` attribute [onnx/version_converter/adapters/pad_10_11.h:31]().
*   It wraps the `kvalue` attribute into a `Constant` node inserted before the target node [onnx/version_converter/adapters/pad_10_11.h:32-45]().

Sources: `onnx/version_converter/adapters/pad_10_11.h`

### Resize (`Resize_10_11`)
The `Resize_10_11` adapter updates `Resize` operators from opset 10 to opset 11 [onnx/version_converter/adapters/Resize_10_11.h:16-18](). It introduces standard attributes like `coordinate_transformation_mode = "asymmetric"` and `nearest_mode = "floor"`, and manages explicit `sizes` or `scales` tensor inputs [onnx/version_converter/adapters/resize_10_11.h:20-53]().

Sources: `onnx/version_converter/adapters/resize_10_11.h`

### Reshape (`Reshape_5_4`)
The `Reshape_5_4` adapter downgrades `Reshape` from opset 5 to opset 4 [onnx/version_converter/adapters/reshape_5_4.h:18-20](). Opset 5 requires a dynamic shape tensor input, whereas opset 4 expects a static `shape` attribute (`kshape`).
*   It checks for a `Constant` node or graph initializer providing the target shape [onnx/version_converter/adapters/reshape_5_4.h:30-52]().
*   It reads the integer tensor via `ReadInt64Tensor` and assigns it to `node->is_(kshape, ...)` [onnx/version_converter/adapters/reshape_5_4.h:35,45]().
*   It removes the dynamic shape input and cleans up unused constant nodes/initializers [onnx/version_converter/adapters/reshape_5_4.h:37-49]().

Sources: `onnx/version_converter/adapters/reshape_5_4.h`

### Softmax and LogSoftmax (`Softmax_13_12` & `Softmax_12_13`)
Softmax and LogSoftmax opset transitions manage axis semantics and implicit tensor flattening:
*   `Softmax_13_12` converts opset 13 (default axis `-1`) to opset 12 [onnx/version_converter/adapters/softmax_13_12.h:16-18](). It computes positive axes and cleans up redundant `Flatten`/`Reshape` wrapper nodes [onnx/version_converter/adapters/softmax_13_12.h:20-57]().
*   `Softmax_12_13` converts opset 12 to opset 13 by inserting explicit `Shape`, `Flatten`, and `Reshape` subgraphs around the node if the axis is not the last dimension [onnx/version_converter/adapters/softmax_12_13.h:16-76]().

Sources: `onnx/version_converter/adapters/softmax_13_12.h`, `onnx/version_converter/adapters/softmax_12_13.h`

### Gemm (`Gemm_7_6`)
The `Gemm_7_6` adapter verifies input tensor ranks and checks whether the bias input `C` requires broadcasting when downgrading from opset 7 to opset 6 [onnx/version_converter/adapters/gemm_7_6.h:18-56](). It sets the `kbroadcast` attribute accordingly [onnx/version_converter/adapters/gemm_7_6.h:53-55]().

Sources: `onnx/version_converter/adapters/gemm_7_6.h`

### Type Restrictions and Broadcast Forward Compatibility
*   `TypeRestriction`: Validates that node inputs and outputs do not use unallowed data types for target opset versions [onnx/version_converter/adapters/type_restriction.h:19-59]().
*   `BroadcastForwardCompatibility`: Handles broadcasting attributes, axis adjustments, and `Unsqueeze` node insertions when upgrading broadcasting operators from opset 6 to opset 7 [onnx/version_converter/adapters/broadcast_forward_compatibility.h:18-80]().

Sources: `onnx/version_converter/adapters/type_restriction.h`, `onnx/version_converter/adapters/broadcast_forward_compatibility.h`

---

# Page: Testing ONNX Models and Backends

# Testing ONNX Models and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TestCoverage-ml.md](docs/TestCoverage-ml.md)
- [onnx/backend/base.py](onnx/backend/base.py)
- [onnx/backend/test/report/__init__.py](onnx/backend/test/report/__init__.py)
- [onnx/backend/test/report/coverage.py](onnx/backend/test/report/coverage.py)
- [onnx/backend/test/runner/__init__.py](onnx/backend/test/runner/__init__.py)
- [onnx/backend/test/stat_coverage.py](onnx/backend/test/stat_coverage.py)

</details>



This page provides a high-level guide to the backend test framework and validation infrastructure used for ONNX runtime implementations and models. ONNX offers a robust testing framework to ensure consistency, correctness, and compatibility across different backend engines and operator specifications.

For details on the reference implementation of ONNX operators, see [ReferenceEvaluator Architecture](#5.1).

## Overview of the Testing Framework

The ONNX testing ecosystem is structured around validating individual operators (node tests), end-to-end models, and cross-framework conversions. The testing harness is orchestrated by the `Runner` class [onnx/backend/test/runner/__init__.py:61-192]() and validates implementations against the abstract `Backend` and `BackendRep` interface definitions [onnx/backend/base.py:58-148]().

Title: "Testing Framework Overview"
```mermaid
flowchart TD
    subgraph "Test Discovery & Orchestration"
        Runner["Runner"] --> TestItem["TestItem"]
        LoadModelTests["load_model_tests()"] --> Runner
    end

    subgraph "Backend Execution"
        Backend["Backend"] --> BackendRep["BackendRep"]
        Runner --> Backend
        BackendRep --> Run["run()"]
    end

    subgraph "Validation & Reporting"
        Assert["assert_similar_outputs()"] --> Coverage["Coverage"]
        Runner --> Assert
        Coverage --> ReportText["report_text()"]
    end

    Runner -.-> Backend
```
Sources: [onnx/backend/test/runner/__init__.py:61-192](), [onnx/backend/base.py:58-148](), [onnx/backend/test/report/coverage.py:72-100]().

---

## 7.1. Backend Test Framework Architecture

The backend test framework relies on the `Runner` class [onnx/backend/test/runner/__init__.py:61-192]() to discover, filter, schedule, and execute tests against any compliant ONNX backend. It handles test inclusion/exclusion patterns, expected failures (`xfail`), and result assertions using `assert_similar_outputs` [onnx/backend/test/runner/__init__.py:187-192]().

For detailed documentation on the `Runner` class, test discovery, filtering, execution orchestration, and assertion logic, see [Backend Test Framework Architecture](#7.1).

Title: "Backend Test Runner Architecture"
```mermaid
classDiagram
    class Runner {
        +backend type[Backend]
        +_test_items dict
        +include(pattern) Runner
        +exclude(pattern) Runner
        +xfail(pattern) Runner
        +test_cases dict
        +test_suite unittest.TestSuite
    }
    class TestItem {
        +func Callable
        +proto ModelProto
        +name str
    }
    Runner --> TestItem : "organizes"
```
Sources: [onnx/backend/test/runner/__init__.py:61-192](), [onnx/backend/test/runner/item.py:1-20]().

---

## 7.2. Implementing an ONNX Backend

To validate a custom runtime or library against the ONNX suite, developers implement the `Backend` class [onnx/backend/base.py:69-148](). The backend must provide class methods such as `prepare`, `run_model`, and `run_node`, returning a `BackendRep` execution handle [onnx/backend/base.py:58-67]() that processes input tensors and returns results.

For a comprehensive guide on implementing the `Backend` interface, model preparation, and execution handling, see [Implementing an ONNX Backend](#7.2).

Title: "Backend Interface Structure"
```mermaid
classDiagram
    class Backend {
        <<abstract>>
        +prepare(model, device, **kwargs)$ BackendRep
        +run_model(model, inputs, device, **kwargs)$ tuple
        +run_node(node, inputs, device, **kwargs)$ tuple
        +supports_device(device)$ bool
    }
    class BackendRep {
        <<abstract>>
        +run(inputs, **kwargs) tuple
    }
    Backend --> BackendRep : "creates via prepare()"
```
Sources: [onnx/backend/base.py:58-148]().

---

## 7.3. Test Case Generation and Data Management

Test cases are categorized into node tests, real-world model tests, and converted PyTorch models. Test case generation tools (such as the `expect()` helper) build operator test data sets, serializing `TensorProto` data alongside minimal `ModelProto` definitions into designated data directories using protobuf or compressed NumPy (`.npz`) formats.

For details on node/model test case authoring, data formats, downloading, caching, and dummy data generation, see [Test Case Generation and Data Management](#7.3).

Title: "Test Case Data Flow"
```mermaid
flowchart LR
    ExpectFunc["expect()"] --> ProtoData["TensorProto files"]
    ExpectFunc --> ModelProto["ModelProto graph"]
    ModelProto --> TestLoader["load_model_tests()"]
    ProtoData --> TestLoader
```
Sources: [onnx/backend/test/loader.py:1-250](), [onnx/backend/test/case/node/__init__.py:240-380]().

---

## 7.4. Test Coverage Reporting

ONNX tracks both static and dynamic operator test coverage. Static coverage uses `stat_coverage.py` to compare schema definitions against available test snippets, while dynamic coverage utilizes the `Coverage` class [onnx/backend/test/report/coverage.py:72-100]() during pytest runs to record executed operators, attribute variations, and generate scoreboard-compatible CSV outputs.

For documentation on static/dynamic coverage tracking, operator metrics, and CSV reporting, see [Test Coverage Reporting](#7.4).

Title: "Coverage Reporting Pipeline"
```mermaid
flowchart TD
    PyTestReport["pytest_terminal_summary()"] --> CoverageClass["Coverage"]
    CoverageClass --> TextReport["report_text()"]
    CoverageClass --> CSVReport["report_csv()"]
```
Sources: [onnx/backend/test/report/coverage.py:72-100](), [onnx/backend/test/report/__init__.py:30-50]().

---

## 7.5. C++ and Python Unit Tests

In addition to the backend testing suite, the repository includes extensive unit test suites under `tests/cpp` (Google Test framework) and `tests/python` (pytest suites), alongside specialized fuzzing harnesses under `onnx/fuzz` to ensure parser robustness and memory safety.

For detailed information on unit test suites, gtest structures, pytest configurations, and fuzzing harnesses, see [C++ and Python Unit Tests](#7.5).

Title: "Unit Test and Fuzzing Organization"
```mermaid
flowchart TD
    TestsRoot["Test Suites"] --> CppTests["tests/cpp (gtest)"]
    TestsRoot --> PyTests["tests/python (pytest)"]
    TestsRoot --> Fuzzing["onnx/fuzz (Harnesses)"]
```
Sources: [onnx/backend/test/runner/__init__.py:61-192]().

---

# Page: Backend Test Framework Architecture

# Backend Test Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TestCoverage-ml.md](docs/TestCoverage-ml.md)
- [onnx/backend/base.py](onnx/backend/base.py)
- [onnx/backend/test/case/node/__init__.py](onnx/backend/test/case/node/__init__.py)
- [onnx/backend/test/case/node/ai_onnx_ml/__init__.py](onnx/backend/test/case/node/ai_onnx_ml/__init__.py)
- [onnx/backend/test/case/node/ai_onnx_ml/binarizer.py](onnx/backend/test/case/node/ai_onnx_ml/binarizer.py)
- [onnx/backend/test/case/test_case.py](onnx/backend/test/case/test_case.py)
- [onnx/backend/test/case/utils.py](onnx/backend/test/case/utils.py)
- [onnx/backend/test/cmd_tools.py](onnx/backend/test/cmd_tools.py)
- [onnx/backend/test/loader/__init__.py](onnx/backend/test/loader/__init__.py)
- [onnx/backend/test/report/__init__.py](onnx/backend/test/report/__init__.py)
- [onnx/backend/test/report/coverage.py](onnx/backend/test/report/coverage.py)
- [onnx/backend/test/runner/__init__.py](onnx/backend/test/runner/__init__.py)
- [onnx/backend/test/stat_coverage.py](onnx/backend/test/stat_coverage.py)
- [onnx/reference/ops/aionnxml/op_binarizer.py](onnx/reference/ops/aionnxml/op_binarizer.py)

</details>



The ONNX Backend Test Framework provides a standardized way to verify compatibility and correctness of ONNX backend implementations. A backend is any system that can execute ONNX models, such as a deep learning framework or inference engine. This framework ensures backends correctly implement ONNX operators and model execution according to the specification.

## Architecture Overview

The Backend Test Framework architecture consists of several key components that work together to validate backend implementations using the `Runner` class, abstract interfaces (`Backend`, `BackendRep`), test loaders, and coverage report hooks.

### Diagram: Core Test Architecture Components

```mermaid
graph TD
    subgraph "onnx.backend.test.runner"
        R["Runner [onnx/backend/test/runner/__init__.py:61-183]"]
        TI["TestItem [onnx/backend/test/runner/item.py]"]
    end
    
    subgraph "onnx.backend.base"
        B["Backend [onnx/backend/base.py:69-149]"]
        BR["BackendRep [onnx/backend/base.py:58-67]"]
    end
    
    subgraph "onnx.backend.test.loader"
        L["load_model_tests [onnx/backend/test/loader/__init__.py:25-78]"]
    end

    R -->|contains| TI
    R -->|invokes| B
    B -->|creates| BR
    L -->|provides test cases| R
```

Sources: [onnx/backend/test/runner/__init__.py:60-183](), [onnx/backend/base.py:19-148](), [onnx/backend/test/loader/__init__.py:25-78]()

---

## Backend Interface and Execution Contract

The Backend Interface consists of two abstract base classes defined in `onnx/backend/base.py` that establish the contract for execution engines.

### Diagram: Backend Interface Class Hierarchy

```mermaid
classDiagram
    class Backend {
        <<abstract>>
        +is_compatible(model, device, **kwargs): bool
        +prepare(model, device, **kwargs): BackendRep
        +run_model(model, inputs, device, **kwargs): outputs
        +run_node(node, inputs, device, outputs_info, **kwargs): outputs
        +supports_device(device): bool
    }
    
    class BackendRep {
        <<abstract>>
        +run(inputs, **kwargs): outputs
    }
    
    Backend ..> BackendRep : "creates"
    
    class Device {
        +type: DeviceType
        +device_id: int
    }
    
    class DeviceType {
        +CPU: _Type
        +CUDA: _Type
    }
    
    Backend --> Device : "uses"
    Device --> DeviceType : "uses"
```

The `Backend` class defines class methods for one-off and stateful execution:
- `prepare`: Loads initializers and compiles/prepares the model, returning a `BackendRep` handle [onnx/backend/base.py:91-99]().
- `run_model`: Convenience wrapper invoking `prepare` followed by `BackendRep.run` [onnx/backend/base.py:102-108]().
- `run_node`: Executes a single `NodeProto` operator [onnx/backend/base.py:110-141]().

Sources: [onnx/backend/base.py:19-148]()

---

## Test Discovery and Test Item Sources

Test cases are discovered via `load_model_tests` across several categories: node-level operator tests, simple models, real-world models, PyTorch-converted models, and PyTorch operator tests [onnx/backend/test/runner/__init__.py:81-95]().

### Diagram: Test Discovery Flow

```mermaid
graph TD
    subgraph "Test Discovery Entrypoints"
        LD["load_model_tests(kind) [onnx/backend/test/loader/__init__.py:25]"]
    end

    subgraph "Categories"
        LD -->|kind='node'| N["Node Tests [onnx/backend/test/case/node/__init__.py]"]
        LD -->|kind='real'| RM["Real Model Tests"]
        LD -->|kind='simple'| SM["Simple Model Tests"]
        LD -->|kind='pytorch-converted'| PC["PyTorch Converted Tests"]
        LD -->|kind='pytorch-operator'| PO["PyTorch Operator Tests"]
    end

    N -->|_add_model_test| RN["Runner._test_items"]
    RM -->|_add_model_test| RN
    SM -->|_add_model_test| RN
    PC -->|_add_model_test| RN
    PO -->|_add_model_test| RN
```

Sources: [onnx/backend/test/runner/__init__.py:81-95](), [onnx/backend/test/loader/__init__.py:25-78]()

---

## Test Filtering, Xfail, and Pattern Matching

The `Runner` class allows fine-grained test suite manipulation using regular expression patterns for inclusion, exclusion, and expected failures (`xfail`).

- `include(pattern)`: Adds a regular expression to `self._include_patterns` [onnx/backend/test/runner/__init__.py:102-104]()
- `exclude(pattern)`: Adds a regular expression to `self._exclude_patterns` [onnx/backend/test/runner/__init__.py:106-108]()
- `xfail(pattern)`: Marks matching tests with `unittest.expectedFailure` [onnx/backend/test/runner/__init__.py:110-112]()

The property `_filtered_test_items` evaluates these patterns and wraps test functions using `unittest.skip` or `unittest.expectedFailure` dynamically [onnx/backend/test/runner/__init__.py:123-141]().

Sources: [onnx/backend/test/runner/__init__.py:61-141]()

---

## Execution Orchestration and Assertion Logic

During test execution, `Runner` orchestrates loading models, executing inputs through `BackendRep.run`, and validating numerical accuracy using `assert_similar_outputs`.

### Diagram: Test Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Runner as "Runner [onnx/backend/test/runner/__init__.py]"
    participant Backend as "Backend [onnx/backend/base.py]"
    participant BackendRep as "BackendRep [onnx/backend/base.py]"
    
    User->>Runner: test_suite or test_cases
    Runner->>Backend: prepare(model, device)
    Backend-->>BackendRep: BackendRep handle
    loop For each test data set
        Runner->>BackendRep: run(inputs)
        BackendRep-->>Runner: outputs
        Runner->>Runner: assert_similar_outputs(ref_outputs, outputs, rtol, atol)
    end
```

The `retry_execute` decorator handles transient failures by attempting execution multiple times with backoff delays [onnx/backend/test/runner/__init__.py:40-58]().

Sources: [onnx/backend/test/runner/__init__.py:40-192](), [onnx/backend/base.py:58-108]()

---

## Test Coverage Reporting

When `enable_report()` is invoked on a `Runner`, test items are decorated with pytest markers (`onnx_coverage`) that integrate with the coverage reporting framework in `onnx/backend/test/report/coverage.py` [onnx/backend/test/runner/__init__.py:114-120]().

### Diagram: Coverage Pipeline

```mermaid
graph TD
    subgraph "Execution Hook"
        TS["pytest_runtest_call / logreport [onnx/backend/test/report/__init__.py:30-41]"]
    end

    subgraph "Coverage Aggregation"
        CO["Coverage [onnx/backend/test/report/coverage.py:72]"]
        NC["NodeCoverage"]
        MC["ModelCoverage"]
    end

    subgraph "Output Formats"
        TR["Text Report [report_text]"]
        CR["CSV Report [report_csv]"]
    end

    TS -->|adds proto| CO
    CO --> NC
    CO --> MC
    NC --> TR
    MC --> TR
    NC --> CR
    MC --> CR
```

Sources: [onnx/backend/test/runner/__init__.py:114-120](), [onnx/backend/test/report/__init__.py:17-50](), [onnx/backend/test/report/coverage.py:72-150]()

---

# Page: Implementing an ONNX Backend

# Implementing an ONNX Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ImplementingAnOnnxBackend.md](docs/ImplementingAnOnnxBackend.md)
- [docs/OnnxBackendTest.md](docs/OnnxBackendTest.md)
- [docs/TestCoverage-ml.md](docs/TestCoverage-ml.md)
- [onnx/backend/base.py](onnx/backend/base.py)
- [onnx/backend/test/report/__init__.py](onnx/backend/test/report/__init__.py)
- [onnx/backend/test/report/coverage.py](onnx/backend/test/report/coverage.py)
- [onnx/backend/test/runner/__init__.py](onnx/backend/test/runner/__init__.py)
- [onnx/backend/test/stat_coverage.py](onnx/backend/test/stat_coverage.py)

</details>



This page provides a comprehensive guide on implementing an ONNX backend—a library or runtime that executes ONNX models by either interpreting operators directly or converting ONNX models into a target framework's internal representation.

## Purpose and Scope

The ONNX backend architecture standardizes how hardware runtimes and deep learning frameworks integrate with ONNX models. By implementing the unified backend interface defined in `onnx/backend/base.py`, a runtime can seamlessly execute models, run individual nodes, and participate in the ONNX standard backend test framework.

Sources: [onnx/backend/base.py:1-148](), [docs/ImplementingAnOnnxBackend.md:7-30]()

---

## Core Backend Concepts

The ONNX backend interface consists of three primary components: `Device`, `Backend`, and `BackendRep`.

```mermaid
classDiagram
    class Device {
        +type: _Type
        +device_id: int
        +__init__(device: str)
    }
    
    class DeviceType {
        +CPU: _Type
        +CUDA: _Type
    }
    
    class Backend {
        +is_compatible(model, device, **kwargs) bool
        +prepare(model, device, **kwargs) BackendRep
        +run_model(model, inputs, device, **kwargs) tuple
        +run_node(node, inputs, device, outputs_info, **kwargs) tuple
        +supports_device(device) bool
    }
    
    class BackendRep {
        +run(inputs, **kwargs) tuple
    }
    
    Backend --> BackendRep : "creates"
    Backend --> Device : "uses"
    Device --> DeviceType : "has"
```

1. **`Device`**: A lightweight abstraction over target execution hardware (e.g., `'CPU'`, `'CUDA:0'`) [onnx/backend/base.py:27-39]().
2. **`Backend`**: The core entry point that takes an ONNX model or node, verifies compatibility, and prepares it for execution [onnx/backend/base.py:69-148]().
3. **`BackendRep`**: An execution handle returned by `Backend.prepare()` that holds pre-compiled or converted execution structures for repeated inference calls [onnx/backend/base.py:58-66]().

Sources: [onnx/backend/base.py:19-148](), [docs/ImplementingAnOnnxBackend.md:13-30]()

---

## The Backend Execution Flow

For one-off execution, users invoke class methods directly on the `Backend` class (`run_model` or `run_node`). For repeated model execution, the workflow uses `prepare` to instantiate a `BackendRep` handle.

```mermaid
sequenceDiagram
    participant User
    participant Backend as "Backend (cls)"
    participant BackendRep as "BackendRep"
    participant Checker as "onnx.checker"
    
    User->>Backend: prepare(model, device, **kwargs)
    Backend->>Checker: check_model(model)
    Checker-->>Backend: valid
    Backend->>BackendRep: __init__(model, device)
    BackendRep-->>Backend: instance
    Backend-->>User: return BackendRep
    
    User->>BackendRep: run(inputs, **kwargs)
    BackendRep-->>User: return outputs (tuple)
```

Sources: [onnx/backend/base.py:91-108]()

---

## Implementing the Interface

### 1. The `Backend` Class

Your backend must subclass `onnx.backend.base.Backend` and override the required abstract lifecycle methods.

| Method | Role | Required |
| :--- | :--- | :--- |
| `prepare(model, device, **kwargs)` | Prepares the model and returns a `BackendRep` instance. | Yes |
| `run_node(node, inputs, device, outputs_info, **kwargs)` | Executes a single `NodeProto` operation on-the-fly. | Yes |
| `supports_device(device)` | Returns whether the backend supports the requested hardware. | Yes |
| `is_compatible(model, device, **kwargs)` | Optional pre-check for model compatibility. | No |

```python
from onnx.backend.base import Backend, BackendRep, Device, DeviceType
import onnx

class CustomBackend(Backend):
    @classmethod
    def prepare(cls, model: onnx.ModelProto, device: str = "CPU", **kwargs) -> BackendRep:
        onnx.checker.check_model(model)
        return CustomBackendRep(model, device)

    @classmethod
    def run_node(
        cls,
        node: onnx.NodeProto,
        inputs: Any,
        device: str = "CPU",
        outputs_info: Sequence[tuple[numpy.dtype, tuple[int, ...]]] | None = None,
        **kwargs: Any,
    ) -> tuple[Any, ...] | None:
        onnx.checker.check_node(node)
        # Implement single-node execution logic here
        pass

    @classmethod
    def supports_device(cls, device: str) -> bool:
        d = Device(device)
        return d.type == DeviceType.CPU
```

Sources: [onnx/backend/base.py:69-148]()

### 2. The `BackendRep` Class

The `BackendRep` class wraps the compiled or translated execution graph.

```python
class CustomBackendRep(BackendRep):
    def __init__(self, model: onnx.ModelProto, device: str) -> None:
        self.model = model
        self.device = device
        # Compile or translate ONNX model to framework execution graph
        self.compiled_graph = self._compile(model)

    def _compile(self, model: onnx.ModelProto):
        # Translation logic
        pass

    def run(self, inputs: Any, **kwargs: Any) -> tuple[Any, ...]:
        # Execute compiled graph with inputs and return tuple of numpy arrays / tensors
        return outputs
```

Sources: [onnx/backend/base.py:58-67]()

---

## Integrating with the ONNX Backend Test Suite

To verify that your backend correctly adheres to the ONNX specification, use the `Runner` framework provided in `onnx.backend.test.runner`.

```mermaid
flowchart TB
    subgraph "Test Discovery"
        Loader["onnx.backend.test.loader.load_model_tests"]
        Runner["onnx.backend.test.runner.Runner"]
        Loader --> Runner
    end
    
    subgraph "Test Execution"
        Runner --> TestCases["test_cases / test_suite"]
        TestCases --> CustomBackend["Your Custom Backend"]
        CustomBackend --> Assertions["Runner.assert_similar_outputs"]
    end
```

### Example Test Integration Script

```python
import unittest
from onnx.backend.test.runner import Runner
from my_backend import CustomBackend

# Instantiate the Runner with your backend class
backend_test = Runner(CustomBackend)

# Optionally exclude unsupported tests or operators
backend_test.exclude(r"(test_operator_foo|test_model_bar)")

# Inject test cases into unittest scope
globals().update(backend_test.test_cases)

if __name__ == "__main__":
    unittest.main()
```

Sources: [onnx/backend/test/runner/__init__.py:61-156](), [docs/ImplementingAnOnnxBackend.md:31-42]()

---

## Sources

- [onnx/backend/base.py]()
- [onnx/backend/test/runner/__init__.py]()
- [docs/ImplementingAnOnnxBackend.md]()
- [docs/OnnxBackendTest.md]()

---

# Page: Test Case Generation and Data Management

# Test Case Generation and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docsgen/source/technical/InPlaceKVCache.png](docs/docsgen/source/technical/InPlaceKVCache.png)
- [docs/docsgen/source/technical/kv_cache.md](docs/docsgen/source/technical/kv_cache.md)
- [onnx/backend/test/case/model/__init__.py](onnx/backend/test/case/model/__init__.py)
- [onnx/backend/test/case/model/sequence.py](onnx/backend/test/case/model/sequence.py)
- [onnx/backend/test/case/node/__init__.py](onnx/backend/test/case/node/__init__.py)
- [onnx/backend/test/case/node/ai_onnx_ml/__init__.py](onnx/backend/test/case/node/ai_onnx_ml/__init__.py)
- [onnx/backend/test/case/node/ai_onnx_ml/binarizer.py](onnx/backend/test/case/node/ai_onnx_ml/binarizer.py)
- [onnx/backend/test/case/node/averagepool.py](onnx/backend/test/case/node/averagepool.py)
- [onnx/backend/test/case/node/gatherelements.py](onnx/backend/test/case/node/gatherelements.py)
- [onnx/backend/test/case/node/gru.py](onnx/backend/test/case/node/gru.py)
- [onnx/backend/test/case/node/lppool.py](onnx/backend/test/case/node/lppool.py)
- [onnx/backend/test/case/node/lstm.py](onnx/backend/test/case/node/lstm.py)
- [onnx/backend/test/case/node/maxpool.py](onnx/backend/test/case/node/maxpool.py)
- [onnx/backend/test/case/node/negativeloglikelihoodloss.py](onnx/backend/test/case/node/negativeloglikelihoodloss.py)
- [onnx/backend/test/case/node/rnn.py](onnx/backend/test/case/node/rnn.py)
- [onnx/backend/test/case/test_case.py](onnx/backend/test/case/test_case.py)
- [onnx/backend/test/case/utils.py](onnx/backend/test/case/utils.py)
- [onnx/backend/test/cmd_tools.py](onnx/backend/test/cmd_tools.py)
- [onnx/backend/test/data/pytorch-converted/test_PixelShuffle/model.onnx](onnx/backend/test/data/pytorch-converted/test_PixelShuffle/model.onnx)
- [onnx/backend/test/data/pytorch-converted/test_PixelShuffle/test_data_set_0/input_0.pb](onnx/backend/test/data/pytorch-converted/test_PixelShuffle/test_data_set_0/input_0.pb)
- [onnx/backend/test/data/pytorch-converted/test_PixelShuffle/test_data_set_0/output_0.pb](onnx/backend/test/data/pytorch-converted/test_PixelShuffle/test_data_set_0/output_0.pb)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat/model.onnx](onnx/backend/test/data/pytorch-operator/test_operator_repeat/model.onnx)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat/test_data_set_0/input_0.pb](onnx/backend/test/data/pytorch-operator/test_operator_repeat/test_data_set_0/input_0.pb)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat/test_data_set_0/output_0.pb](onnx/backend/test/data/pytorch-operator/test_operator_repeat/test_data_set_0/output_0.pb)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/model.onnx](onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/model.onnx)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/test_data_set_0/input_0.pb](onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/test_data_set_0/input_0.pb)
- [onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/test_data_set_0/output_0.pb](onnx/backend/test/data/pytorch-operator/test_operator_repeat_dim_overflow/test_data_set_0/output_0.pb)
- [onnx/backend/test/data/real/test_bvlc_alexnet/data.json](onnx/backend/test/data/real/test_bvlc_alexnet/data.json)
- [onnx/backend/test/data/real/test_densenet121/data.json](onnx/backend/test/data/real/test_densenet121/data.json)
- [onnx/backend/test/data/real/test_inception_v1/data.json](onnx/backend/test/data/real/test_inception_v1/data.json)
- [onnx/backend/test/data/real/test_inception_v2/data.json](onnx/backend/test/data/real/test_inception_v2/data.json)
- [onnx/backend/test/data/real/test_resnet50/data.json](onnx/backend/test/data/real/test_resnet50/data.json)
- [onnx/backend/test/data/real/test_shufflenet/data.json](onnx/backend/test/data/real/test_shufflenet/data.json)
- [onnx/backend/test/data/real/test_squeezenet/data.json](onnx/backend/test/data/real/test_squeezenet/data.json)
- [onnx/backend/test/data/real/test_vgg19/data.json](onnx/backend/test/data/real/test_vgg19/data.json)
- [onnx/backend/test/data/real/test_zfnet512/data.json](onnx/backend/test/data/real/test_zfnet512/data.json)
- [onnx/backend/test/data/simple/test_sequence_model1/model.onnx](onnx/backend/test/data/simple/test_sequence_model1/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model2/model.onnx](onnx/backend/test/data/simple/test_sequence_model2/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model3/model.onnx](onnx/backend/test/data/simple/test_sequence_model3/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model4/model.onnx](onnx/backend/test/data/simple/test_sequence_model4/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model5/model.onnx](onnx/backend/test/data/simple/test_sequence_model5/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model6/model.onnx](onnx/backend/test/data/simple/test_sequence_model6/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model7/model.onnx](onnx/backend/test/data/simple/test_sequence_model7/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model8/model.onnx](onnx/backend/test/data/simple/test_sequence_model8/model.onnx)
- [onnx/backend/test/data/simple/test_sequence_model8/test_data_set_0/input_1.pb](onnx/backend/test/data/simple/test_sequence_model8/test_data_set_0/input_1.pb)
- [onnx/backend/test/data/simple/test_sequence_model8/test_data_set_0/output_0.pb](onnx/backend/test/data/simple/test_sequence_model8/test_data_set_0/output_0.pb)
- [onnx/backend/test/loader/__init__.py](onnx/backend/test/loader/__init__.py)
- [onnx/reference/ops/_op_common_pool.py](onnx/reference/ops/_op_common_pool.py)
- [onnx/reference/ops/aionnxml/op_binarizer.py](onnx/reference/ops/aionnxml/op_binarizer.py)
- [onnx/reference/ops/op_pool_common.py](onnx/reference/ops/op_pool_common.py)

</details>



## Purpose and Scope

This document describes test case data management in the ONNX backend test framework. It covers how test data is stored, loaded, cached, downloaded, and generated at runtime. The document explains the protobuf-based test data format, the NPZ legacy format, dummy data generation for light tests, and the ONNX_HOME caching mechanism. For information about running these tests against backend implementations, see [ReferenceEvaluator Architecture](#5.1). For coverage reporting, see [Test Coverage Reporting](#5.4).

The primary data management is handled by the `Runner` class in [onnx/backend/test/runner/__init__.py:61-530]().

Sources: [onnx/backend/test/runner/__init__.py:61-530]()

## Test Data Download and Caching

The `Runner` class manages test data downloads with automatic caching to avoid repeated network requests.

### ONNX_HOME Directory Structure

```mermaid
graph TB
    subgraph "Environment Variables"
        ONNX_HOME["ONNX_HOME<br/>default: ~/.onnx"]
        ONNX_MODELS["ONNX_MODELS<br/>default: $ONNX_HOME/models"]
    end
    
    subgraph "Cache Directory Structure"
        OnnxHome["~/.onnx/"]
        ModelsDir["models/"]
        ModelDir["test_model_name/"]
        ModelFile["model.onnx"]
        TestDataSet["test_data_set_0/"]
        InputFiles["input_*.pb"]
        OutputFiles["output_*.pb"]
        OldBackups["test_model_name.old.0/<br/>test_model_name.old.1/<br/>(backup of corrupted data)"]
    end
    
    ONNX_HOME --> OnnxHome
    ONNX_MODELS --> ModelsDir
    OnnxHome --> ModelsDir
    ModelsDir --> ModelDir
    ModelDir --> ModelFile
    ModelDir --> TestDataSet
    TestDataSet --> InputFiles
    TestDataSet --> OutputFiles
    ModelsDir --> OldBackups
```

Sources: [onnx/backend/test/runner/__init__.py:254-273]()

### Download and Extraction Process

The `Runner.prepare_model_data()` method manages the download process:

| Step | Action | Method |
|------|--------|--------|
| 1. Check cache | Look for `model.onnx` in `$ONNX_MODELS/{model_name}/` | `prepare_model_data()` |
| 2. Move corrupted | If exists but incomplete, move to `.old.N` backup | `prepare_model_data()` [onnx/backend/test/runner/__init__.py:261-269]() |
| 3. Download | Fetch from `model_test.url` with retry logic | `download_model()` [onnx/backend/test/runner/__init__.py:232-252]() |
| 4. Extract | Safely extract archive using `_extract_model_safe()` | `download_model()` [onnx/backend/test/runner/__init__.py:248]() |
| 5. Return path | Return model directory path | `prepare_model_data()` |

Sources: [onnx/backend/test/runner/__init__.py:232-273]()

### Download with Retry Logic

The `@retry_execute(3)` decorator provides retry logic for network failures:

```python
@retry_execute(3)
def download_model(cls, model_test: TestCase, models_dir: str) -> None:
    # Downloads with 3 retry attempts
    # Waits 5*i seconds between attempts
```

Sources: [onnx/backend/test/runner/__init__.py:40-58, 232-252]()

## Test Data Formats

ONNX backend tests support two data formats: the current protobuf format and a legacy NPZ format.

### Protobuf Format (Current)

The protobuf format stores test data as individual `.pb` files containing serialized Protocol Buffer messages. This is the standard format for ONNX test data.

**File Types:**
- `model.onnx`: ONNX model file (ModelProto)
- `input_N.pb`: Input tensor files (TensorProto, SequenceProto, or OptionalProto)
- `output_N.pb`: Expected output files (TensorProto, SequenceProto, or OptionalProto)

### NPZ Format (Legacy)

The NPZ format stores test data in compressed NumPy array files (`.npz`). This format is deprecated and will be removed in future versions.

**File Structure:**
- `test_data_*.npz`: Compressed archive containing `inputs` and `outputs` arrays

The `Runner._add_model_test()` method handles both formats, processing NPZ files when present and protobuf files otherwise [onnx/backend/test/runner/__init__.py:450-467]().

Sources: [onnx/backend/test/runner/__init__.py:450-467]()

### Loading Protocol Buffer Test Data

The `Runner._load_proto()` method loads test data from protobuf files and handles multiple data types:

```mermaid
graph TB
    LoadProto["_load_proto(proto_filename, target_list, model_type_proto)"]
    ReadFile["Read protobuf file"]
    CheckType["Check model_type_proto field"]
    
    LoadSeq["SequenceProto<br/>ParseFromString()"]
    ToList["numpy_helper.to_list()"]
    
    LoadTensor["TensorProto<br/>ParseFromString()"]
    ToArray["numpy_helper.to_array()"]
    
    LoadOptional["OptionalProto<br/>ParseFromString()"]
    ToOptional["numpy_helper.to_optional()"]
    
    AppendList["Append to target_list"]
    
    LoadProto --> ReadFile
    ReadFile --> CheckType
    
    CheckType -->|"HasField('sequence_type')"| LoadSeq
    CheckType -->|"HasField('tensor_type')"| LoadTensor
    CheckType -->|"HasField('optional_type')"| LoadOptional
    
    LoadSeq --> ToList
    LoadTensor --> ToArray
    LoadOptional --> ToOptional
    
    ToList --> AppendList
    ToArray --> AppendList
    ToOptional --> AppendList
```

Sources: [onnx/backend/test/runner/__init__.py:504-530]()

The method supports:
- **TensorProto**: Standard tensor data converted to `np.ndarray`
- **SequenceProto**: Sequence data converted to Python lists
- **OptionalProto**: Optional data (may be None)
- **MapProto/SparseTensorProto**: Currently unsupported (logs warning)

Sources: [onnx/backend/test/runner/__init__.py:504-530]()

## Test Case Definition with `expect()`

Test cases in ONNX are defined programmatically using the `expect()` function. This function creates a `TestCase` object that specifies an ONNX operator or model along with sample inputs and expected outputs.

### The `expect()` Function

The `expect()` function is the primary interface for defining test cases:

```python
def expect(
    node: onnx.NodeProto | onnx.ModelProto | onnx.FunctionProto,
    inputs: Sequence[np.ndarray],
    outputs: Sequence[np.ndarray],
    name: str,
    **kwargs: Any,
) -> None
```

**Parameters:**
- `node`: The ONNX node, model, or function to test
- `inputs`: List of NumPy arrays representing input tensors
- `outputs`: List of NumPy arrays representing expected output tensors
- `name`: Unique test name (e.g., `"test_abs"`, `"test_add_bcast"`)
- `kwargs`: Additional options like `opset_imports` for specific opset versions

The function internally creates a `TestCase` object and adds it to the `_NodeTestCases` list for later processing [onnx/backend/test/case/node/__init__.py:29, 47-111]().

Sources: [onnx/backend/test/case/node/__init__.py:29, 47-111]()

### Example Usage

Here's a typical test case definition from the operator implementation suite:

```python
node = onnx.helper.make_node(
    "Abs",
    inputs=["x"],
    outputs=["y"],
)
x = np.random.randn(3, 4, 5).astype(np.float32)
y = np.abs(x)

expect(node, inputs=[x], outputs=[y], name="test_abs")
```

This creates a test case that:
1. Defines an `Abs` operator node
2. Generates random input data
3. Computes expected output using NumPy
4. Registers the test with the name `"test_abs"`

Sources: [onnx/backend/test/case/node/__init__.py:47-111]()

## Dummy Data Generation for Light Tests

Light tests use local model files without pre-generated test data. The `Runner.generate_dummy_data()` method generates random input data at runtime.

### Dummy Data Generation Method

```python
@staticmethod
def generate_dummy_data(
    x: ValueInfoProto,
    seed: int = 0,
    name: str = "",
    random: bool = False
) -> np.ndarray
```

**Parameters:**
- `x`: Input definition from `ValueInfoProto`
- `seed`: Random seed for reproducibility
- `name`: Model name (for error messages)
- `random`: If True, use random values; if False, use sequential values

**Behavior:**
- Currently supports only float tensors (`elem_type == 1`)
- Extracts shape from `x.type.tensor_type.shape.dim`
- Uses `dim_value` if available, otherwise defaults to 1
- Generates either random data (`np.random.default_rng(seed).random()`) or sequential data (`np.arange(n).reshape(shape) / n`)

Sources: [onnx/backend/test/runner/__init__.py:316-340]()

### Light Test Execution Flow

```mermaid
graph TB
    CheckURL["Check if model_test.url starts with<br/>'onnx/backend/test/data/light/'"]
    
    subgraph "Light Test Path"
        LocalPath["Construct local path:<br/>onnx/backend/test/data/light/..."]
        CheckExists["Check if model.onnx exists locally"]
        CreateModelDir["Create model_dir in<br/>$ONNX_MODELS/light/"]
        SetUseDummy["use_dummy = True"]
    end
    
    subgraph "Standard Test Path"
        PrepareData["Call prepare_model_data()<br/>(download if needed)"]
        SetStandard["use_dummy = False"]
    end
    
    LoadModel["Load model.onnx"]
    CheckDummy{"use_dummy?"}
    
    subgraph "Generate Dummy Data"
        CreateTestDir["Create test_data_set_0/"]
        IterateInputs["For each graph.input"]
        GenDummyData["generate_dummy_data()<br/>(seed=0, random=False)"]
        SaveInputPB["Save input_N.pb"]
        RunReference["Run ReferenceEvaluator"]
        SaveOutputPB["Save output_N.pb"]
    end
    
    subgraph "Load Existing Data"
        GlobTestSets["Glob test_data_set*"]
        LoadInputPB["Load input_*.pb"]
        LoadOutputPB["Load output_*.pb"]
    end
    
    PrepareBackend["backend.prepare(model, device)"]
    RunBackend["prepared_model.run(inputs)"]
    AssertOutputs["assert_similar_outputs()"]
    
    CheckURL -->|"Yes"| LocalPath
    CheckURL -->|"No"| PrepareData
    
    LocalPath --> CheckExists
    CheckExists --> CreateModelDir
    CreateModelDir --> SetUseDummy
    
    PrepareData --> SetStandard
    
    SetUseDummy --> LoadModel
    SetStandard --> LoadModel
    
    LoadModel --> PrepareBackend
    
    LoadModel --> CheckDummy
    CheckDummy -->|"True"| CreateTestDir
    CheckDummy -->|"False"| GlobTestSets
    
    CreateTestDir --> IterateInputs
    IterateInputs --> GenDummyData
    GenDummyData --> SaveInputPB
    SaveInputPB --> RunReference
    RunReference --> SaveOutputPB
    
    GlobTestSets --> LoadInputPB
    GlobTestSets --> LoadOutputPB
    
    SaveOutputPB --> RunBackend
    LoadOutputPB --> RunBackend
    
    RunBackend --> AssertOutputs
```

Sources: [onnx/backend/test/runner/__init__.py:346-492]()

### Why Dummy Data Generation?

Light tests include large models (e.g., `test_bvlc_alexnet`) where storing pre-computed test data would be impractical. The dummy data approach:
- Reduces repository size
- Uses reference evaluation to compute expected outputs at runtime
- Generates deterministic inputs for reproducible testing
- Avoids slow pre-computation of large model outputs

Sources: [onnx/backend/test/runner/__init__.py:396-402]()

## Test Data Directory Structure

Test data is organized in a hierarchical directory structure by test category.

### Directory Organization

```
onnx/backend/test/data/
├── node/                          # Node operator tests
│   ├── test_abs/
│   │   ├── model.onnx
│   │   └── test_data_set_0/
│   │       ├── input_0.pb
│   │       └── output_0.pb
│   ├── test_add/
│   │   ├── model.onnx
│   │   └── test_data_set_0/
│   │       ├── input_0.pb
│   │       ├── input_1.pb
│   │       └── output_0.pb
│   └── ...
├── light/                         # Light tests (local models)
│   ├── test_bvlc_alexnet/
│   │   └── model.onnx            # No pre-generated test data
│   └── ...
├── real/                          # Real-world models
│   └── ...                        # Downloaded from remote URLs
├── simple/                        # Simple end-to-end models
│   └── ...
├── pytorch-converted/             # PyTorch exported models
│   └── ...
└── pytorch-operator/              # PyTorch operator tests
    └── ...
```

Each test category is loaded separately using `load_model_tests(kind)` [onnx/backend/test/loader/__init__.py:25-35]():

```python
for rt in load_model_tests(kind="node"):
    self._add_model_test(rt, "Node")

for rt in load_model_tests(kind="real"):
    self._add_model_test(rt, "Real")

for rt in load_model_tests(kind="simple"):
    self._add_model_test(rt, "Simple")

for ct in load_model_tests(kind="pytorch-converted"):
    self._add_model_test(ct, "PyTorchConverted")

for ot in load_model_tests(kind="pytorch-operator"):
    self._add_model_test(ot, "PyTorchOperator")
```

Sources: [onnx/backend/test/runner/__init__.py:81-94](), [onnx/backend/test/loader/__init__.py:25-35]()

### Test Data Set Structure

Each test directory may contain multiple test data sets for the same model:

```
test_model_name/
├── model.onnx
├── test_data_set_0/
│   ├── input_0.pb
│   ├── input_1.pb
│   ├── output_0.pb
│   └── output_1.pb
├── test_data_set_1/              # Optional: additional test sets
│   ├── input_0.pb
│   ├── input_1.pb
│   ├── output_0.pb
│   └── output_1.pb
└── ...
```

The `Runner._add_model_test()` method iterates through all `test_data_set*` directories using path utilities and globting [onnx/backend/test/runner/__init__.py:469-491]().

Sources: [onnx/backend/test/runner/__init__.py:341-503]()

## Test Execution Data Flow

The complete test execution involves loading models, preparing test data, running the backend, and comparing outputs.

### Test Execution Pipeline

```mermaid
graph TB
    subgraph "Test Discovery"
        LoadTests["load_model_tests(kind)"]
        CreateTestCase["Create TestCase object"]
        AddTest["_add_model_test()"]
    end
    
    subgraph "Test Preparation"
        CheckURL["Check test.url"]
        IsLight{"Is light test?"}
        DownloadModel["prepare_model_data()<br/>Download + Cache"]
        LocalPath["Use local path"]
    end
    
    subgraph "Model Loading"
        LoadModel["onnx.load(model.onnx)"]
        CheckCompat["backend.is_compatible(model)"]
        PrepareModel["backend.prepare(model, device)"]
    end
    
    subgraph "Test Data Loading"
        CheckDummy{"use_dummy?"}
        GenDummy["generate_dummy_data()"]
        RunRef["Reference evaluation"]
        SaveDummy["Save generated data"]
        GlobSets["glob test_data_set*"]
        LoadProto["_load_proto() for each input/output"]
    end
    
    subgraph "Execution & Validation"
        RunBackend["prepared_model.run(inputs)"]
        AssertOutputs["assert_similar_outputs()<br/>rtol/atol comparison"]
    end
    
    LoadTests --> CreateTestCase
    CreateTestCase --> AddTest
    
    AddTest --> CheckURL
    CheckURL --> IsLight
    IsLight -->|"Yes"| LocalPath
    IsLight -->|"No"| DownloadModel
    
    LocalPath --> LoadModel
    DownloadModel --> LoadModel
    
    LoadModel --> CheckCompat
    CheckCompat --> PrepareModel
    
    LoadModel --> CheckDummy
    CheckDummy -->|"True"| GenDummy
    CheckDummy -->|"False"| GlobSets
    
    GenDummy --> RunRef
    RunRef --> SaveDummy
    GlobSets --> LoadProto
    
    PrepareModel --> RunBackend
    SaveDummy --> RunBackend
    LoadProto --> RunBackend
    
    RunBackend --> AssertOutputs
```

Sources: [onnx/backend/test/runner/__init__.py:341-492]()

### Output Comparison Logic

The `Runner.assert_similar_outputs()` method compares backend outputs against reference outputs:

**Comparison Strategy:**
- Uses `np.testing.assert_allclose()` with configurable `rtol` (relative tolerance) and `atol` (absolute tolerance)
- Recursively handles nested sequences (lists/tuples)
- Validates shape matches before value comparison
- Special handling for string tensors (object dtype) - exact match required
- Reports detailed error messages including test name

**Default Tolerances:**
- Most tests use model-specific `rtol` and `atol` from `TestCase`
- Can be overridden via test keyword parameters

Sources: [onnx/backend/test/runner/__init__.py:186-231]()

## Test Case Categories

The ONNX backend test suite includes several categories with different data management strategies.

### Test Category Characteristics

| Category | Directory | Data Source | Caching | Dummy Data | Description |
|----------|-----------|-------------|---------|------------|-------------|
| **Node Tests** | `data/node/` | Pre-generated | No | No | Individual operator tests with pre-computed inputs/outputs |
| **Light Tests** | `data/light/` | Local files | Yes | Yes | Large models with runtime-generated test data |
| **Real Tests** | `data/real/` | Remote URLs | Yes | No | Real-world pre-trained models downloaded on demand |
| **Simple Tests** | `data/simple/` | Pre-generated | No | No | Simple end-to-end model tests |
| **PyTorch Converted** | `data/pytorch-converted/` | Remote URLs | Yes | No | Models exported from PyTorch framework |
| **PyTorch Operator** | `data/pytorch-operator/` | Remote URLs | Yes | No | PyTorch-specific operator tests |

Sources: [onnx/backend/test/runner/__init__.py:81-94, 346-380]()

### Light Tests vs. Downloaded Tests

**Light Tests:**
- Model files stored locally in repository
- URL starts with `"onnx/backend/test/data/light/"`
- Test data generated at runtime using `generate_dummy_data()` and reference calculation
- Avoids storing large pre-computed tensor files in version control
- Cached in `$ONNX_MODELS/light/`

**Downloaded Tests:**
- Model files downloaded from remote URLs
- Cached in `$ONNX_MODELS/` to avoid repeated downloads
- Test data pre-computed and included in downloaded archive
- Uses `retry_execute(3)` decorator for network resilience

Sources: [onnx/backend/test/runner/__init__.py:81-94, 232-252, 346-380]()

## Tensor Conversion and Storage

NumPy arrays are converted to ONNX Protocol Buffer format for storage and transmission.

### NumPy to Protobuf Conversion

The `numpy_helper` module provides bidirectional conversion:

```python
# Converting NumPy array to TensorProto
tensor_proto = onnx.numpy_helper.from_array(numpy_array, name="input_0")

# Converting TensorProto back to NumPy array
numpy_array = onnx.numpy_helper.to_array(tensor_proto)

# Converting lists to SequenceProto
sequence_proto = onnx.numpy_helper.from_list(python_list)
python_list = onnx.numpy_helper.to_list(sequence_proto)

# Converting optional values to OptionalProto
optional_proto = onnx.numpy_helper.from_optional(value)
value = onnx.numpy_helper.to_optional(optional_proto)
```

The `_load_proto()` method uses these conversions when loading test data [onnx/backend/test/runner/__init__.py:504-530]().

Sources: [onnx/backend/test/runner/__init__.py:504-530]()

### Protobuf Message Types

**TensorProto Fields:**
- `dims`: Shape dimensions (list of integers)
- `data_type`: Element type (enum value)
- `raw_data` or typed fields: Actual tensor data
- `name`: Tensor identifier

**SequenceProto:**
- Used for sequence types (lists of tensors)
- Converted via `numpy_helper.to_list()`

**OptionalProto:**
- Used for optional types (may contain None)
- Converted via `numpy_helper.to_optional()`

Sources: [onnx/backend/test/runner/__init__.py:504-530]()

### Saving Test Data

When generating dummy data, arrays are converted and saved [onnx/backend/test/runner/__init__.py:420-426]():

```python
# From _add_model_test() for light tests
value = self.generate_dummy_data(x, seed=0, name=model_test.model_name, random=False)
with open(name, "wb") as f:
    f.write(onnx.numpy_helper.from_array(value).SerializeToString())
```

Sources: [onnx/backend/test/runner/__init__.py:420-426]()

## Backend Compatibility and ONNX_ML Support

The test framework includes checks for backend compatibility and ONNX-ML operator support.

### ONNX-ML Test Filtering

Tests involving `ai.onnx.ml` domain operators are automatically skipped when ONNX is built without ML support:

```python
if not ONNX_ML and "ai_onnx_ml" in model_dir:
    return  # Skip ML tests when ONNX_ML=0
```

The `ONNX_ML` constant is imported from the main `onnx` module and reflects the build configuration [onnx/backend/test/runner/__init__.py:381-382]().

Sources: [onnx/backend/test/runner/__init__.py:381-382]()

### Backend Compatibility Checks

Backends can implement `is_compatible()` to indicate which models they support:

```python
if (
    hasattr(self.backend, "is_compatible")
    and callable(self.backend.is_compatible)
    and not self.backend.is_compatible(model)
):
    raise unittest.SkipTest("Not compatible with backend")
```

This allows backends to gracefully skip tests for unsupported features (e.g., specific operators, opset versions, or model structures) [onnx/backend/test/runner/__init__.py:386-391]().

Sources: [onnx/backend/test/runner/__init__.py:381-391]()

## Environment Configuration

Test data management behavior can be configured via environment variables.

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `ONNX_HOME` | `~/.onnx` | Root directory for ONNX cache data |
| `ONNX_MODELS` | `$ONNX_HOME/models` | Directory for cached model files |

### Usage Example

```bash
# Use custom cache directory
export ONNX_HOME=/tmp/onnx_cache
export ONNX_MODELS=/data/onnx_models

# Run backend tests
pytest onnx/backend/test/
```

The `prepare_model_data()` method reads these variables to determine cache locations [onnx/backend/test/runner/__init__.py:254-259]().

Sources: [onnx/backend/test/runner/__init__.py:254-273]()

## Test Naming Conventions

Test names follow specific conventions for consistency:

| Pattern | Example | Purpose |
|---------|---------|---------|
| `test_{op}` | `test_abs` | Basic operator test |
| `test_{op}_{variant}` | `test_add_bcast` | Variant with specific behavior |
| `test_{op}_{dtype}` | `test_add_int8` | Type-specific test |
| `test_{op}_{feature}` | `test_transpose_preexisting` | Feature-specific test |
| `test_{op}_example` | `test_acos_example` | Documentation example |

Test names must:
- Be unique across the test suite
- Use lowercase with underscores
- Start with `"test_"`
- Be valid Python identifiers

Sources: [onnx/backend/test/case/node/__init__.py:47-111]()

## Summary

The ONNX test case generation system provides:

1. **`expect()` Function**: Simple API for defining test cases with nodes, inputs, and outputs [onnx/backend/test/case/node/__init__.py:22-41]()
2. **Protobuf Serialization**: Test data stored as `.onnx` and `.pb` files for portability [onnx/backend/test/cmd_tools.py:43-112]()
3. **`generate-data` Command**: Automated conversion from in-memory test cases to disk files [onnx/backend/test/cmd_tools.py:18-114]()
4. **Structured Organization**: Clear directory hierarchy for different test categories [onnx/backend/test/loader/__init__.py:13-78]()
5. **Multiple Test Types**: Support for node tests, real models, and converted models [onnx/backend/test/loader/__init__.py:18-78]()

This system enables comprehensive operator testing while maintaining version control over test data and making it easy for backend implementations to validate their ONNX compliance.

Sources: [onnx/backend/test/case/node/__init__.py:22-41](), [onnx/backend/test/cmd_tools.py:18-114](), [onnx/backend/test/loader/__init__.py:13-78]()

---

# Page: Test Coverage Reporting

# Test Coverage Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Changelog.md](docs/Changelog.md)
- [docs/Operators.md](docs/Operators.md)
- [docs/TestCoverage-ml.md](docs/TestCoverage-ml.md)
- [docs/TestCoverage.md](docs/TestCoverage.md)
- [onnx/backend/base.py](onnx/backend/base.py)
- [onnx/backend/test/report/__init__.py](onnx/backend/test/report/__init__.py)
- [onnx/backend/test/report/coverage.py](onnx/backend/test/report/coverage.py)
- [onnx/backend/test/runner/__init__.py](onnx/backend/test/runner/__init__.py)
- [onnx/backend/test/stat_coverage.py](onnx/backend/test/stat_coverage.py)
- [onnx/defs/math/defs.cc](onnx/defs/math/defs.cc)
- [onnx/defs/math/old.cc](onnx/defs/math/old.cc)
- [onnx/defs/nn/defs.cc](onnx/defs/nn/defs.cc)
- [onnx/defs/nn/old.cc](onnx/defs/nn/old.cc)
- [onnx/defs/operator_sets.h](onnx/defs/operator_sets.h)
- [onnx/defs/tensor/defs.cc](onnx/defs/tensor/defs.cc)
- [onnx/defs/tensor/old.cc](onnx/defs/tensor/old.cc)

</details>



## Purpose and Scope

This document explains ONNX's test coverage reporting system, which tracks which operators, attributes, and models are exercised by the backend test suite. The coverage system integrates with pytest to collect test execution data and generates comprehensive markdown reports showing which ONNX operators have test coverage.

For information about the backend test framework itself, see [Backend Test Framework Architecture](#7.1). For details on implementing backends, see [Implementing an ONNX Backend](#7.2). For test case generation, see [Test Case Generation and Data Management](#7.3).

Sources: [onnx/backend/test/runner/__init__.py:61-185](), [onnx/backend/test/report/__init__.py:1-50]()

## System Architecture

```mermaid
graph TB
    subgraph "Test Execution Layer"
        Runner["Runner<br/>[onnx/backend/test/runner/__init__.py:61-185]"]
        enable["enable_report()<br/>[onnx/backend/test/runner/__init__.py:114-120]"]
        TestItem["TestItem<br/>func + proto"]
    end
    
    subgraph "Pytest Integration"
        marker["@onnx_coverage marker<br/>[onnx/backend/test/report/__init__.py:21-28]"]
        hook_call["pytest_runtest_call<br/>[onnx/backend/test/report/__init__.py:30-34]"]
        hook_report["pytest_runtest_logreport<br/>[onnx/backend/test/report/__init__.py:37-40]"]
        hook_summary["pytest_terminal_summary<br/>[onnx/backend/test/report/__init__.py:43-50]"]
    end
    
    subgraph "Coverage Collection"
        Coverage["Coverage<br/>[onnx/backend/test/report/coverage.py:72-99]"]
        NodeCoverage["NodeCoverage<br/>[onnx/backend/test/report/coverage.py:37-52]"]
        AttrCoverage["AttrCoverage<br/>[onnx/backend/test/report/coverage.py:20-35]"]
        ModelCoverage["ModelCoverage<br/>[onnx/backend/test/report/coverage.py:54-70]"]
    end
    
    subgraph "Report Generation"
        stat_coverage["stat_coverage.py<br/>main script"]
        gen_node["gen_node_test_coverage<br/>[onnx/backend/test/stat_coverage.py:40-150]"]
        gen_model["gen_model_test_coverage<br/>[onnx/backend/test/stat_coverage.py:152-254]"]
        TestCoverageMD["TestCoverage.md<br/>docs/TestCoverage.md"]
    end
    
    Runner --> enable
    enable --> marker
    marker --> TestItem
    
    TestItem --> hook_call
    hook_call --> hook_report
    hook_report --> Coverage
    
    Coverage --> NodeCoverage
    Coverage --> AttrCoverage
    Coverage --> ModelCoverage
    
    hook_summary --> Coverage
    Coverage --> stat_coverage
    stat_coverage --> gen_node
    stat_coverage --> gen_model
    gen_node --> TestCoverageMD
    gen_model --> TestCoverageMD
```

**Coverage Tracking Flow**

The system operates in two modes: runtime pytest integration for live coverage tracking, and static analysis via `stat_coverage.py` for documentation generation.

Sources: [onnx/backend/test/runner/__init__.py:61-185](), [onnx/backend/test/report/__init__.py:1-50](), [onnx/backend/test/report/coverage.py:72-262](), [onnx/backend/test/stat_coverage.py:1-299]()

## Enabling Coverage Reporting

Coverage reporting is enabled by calling `enable_report()` on the `Runner` instance [onnx/backend/test/runner/__init__.py:114-120]():

```python
backend_test = onnx.backend.test.BackendTest(MyBackend, __name__)
backend_test.enable_report()
```

The `enable_report()` method decorates all test functions with the `@pytest.mark.onnx_coverage` marker, which triggers pytest hooks during test execution:

```python
def enable_report(self) -> Runner:
    import pytest  # noqa: PLC0415

    for category, items_map in self._test_items.items():
        for item in items_map.values():
            item.func = pytest.mark.onnx_coverage(item.proto, category)(item.func)
    return self
```

Each `TestItem` contains the test function `func` and the associated model or node protocol buffer (`proto`).

Sources: [onnx/backend/test/runner/__init__.py:114-120]()

## Pytest Hook Integration

```mermaid
sequenceDiagram
    participant Test as "pytest test execution"
    participant Hook as "pytest hooks<br/>[onnx/backend/test/report/__init__.py]"
    participant Marks as "_marks dict"
    participant Cov as "Coverage instance<br/>[onnx/backend/test/report/coverage.py]"
    participant Report as "Terminal Reporter"
    
    Test->>Hook: test execution starts
    Hook->>Hook: pytest_runtest_call
    Hook->>Marks: store mark with nodeid
    
    Test->>Test: test passes/fails
    Test->>Hook: pytest_runtest_logreport
    
    alt test passed
        Hook->>Marks: lookup mark by nodeid
        Hook->>Cov: add_proto(proto, bucket="passed")
    end
    
    Note over Hook,Cov: After all tests complete
    
    Hook->>Hook: pytest_terminal_summary
    Hook->>Marks: iterate all marks
    Hook->>Cov: add_proto(proto, bucket="loaded")
    Cov->>Report: report_text(terminalreporter)
```

**Pytest Hook Execution Flow**

The coverage system uses three pytest hooks defined in [onnx/backend/test/report/__init__.py]():
- `pytest_runtest_call`: Executed when each test is called, storing the coverage mark indexed by `nodeid`.
- `pytest_runtest_logreport`: Executed after test completion, adding the proto to the `"passed"` bucket if successful.
- `pytest_terminal_summary`: Executed after all tests complete, adding all marked tests to the `"loaded"` bucket and generating terminal output.

Sources: [onnx/backend/test/report/__init__.py:1-50]()

## Coverage Data Model

```mermaid
classDiagram
    class Coverage {
        +dict~str,dict~ buckets
        +dict~str,dict~ models
        +add_node(node, bucket)
        +add_graph(graph, bucket)
        +add_model(model, bucket, is_model)
        +add_proto(proto, bucket, is_model)
        +report_text(writer)
        +report_csv(all_ops, passed, experimental)
    }
    
    class NodeCoverage {
        +str op_type
        +dict~str,AttrCoverage~ attr_coverages
        +OpSchema schema
        +add(node)
    }
    
    class AttrCoverage {
        +str name
        +set~str~ values
        +add(attr)
    }
    
    class ModelCoverage {
        +str name
        +GraphProto graph
        +dict~str,NodeCoverage~ node_coverages
        +add(model)
    }
    
    Coverage --> NodeCoverage : buckets["passed/loaded"]
    Coverage --> ModelCoverage : models["passed/loaded"]
    NodeCoverage --> AttrCoverage : attr_coverages
    ModelCoverage --> NodeCoverage : node_coverages
```

**Coverage Class Hierarchy**

The top-level `Coverage` class [onnx/backend/test/report/coverage.py:72-99]() maintains buckets for loaded and passed entities, tracking operator and attribute usage through `NodeCoverage` [onnx/backend/test/report/coverage.py:37-52](), `AttrCoverage` [onnx/backend/test/report/coverage.py:20-35](), and `ModelCoverage` [onnx/backend/test/report/coverage.py:54-70]().

Sources: [onnx/backend/test/report/coverage.py:20-99]()

## Static Coverage Report Generation

The static report generator (`stat_coverage.py`) builds markdown coverage documentation without running the test suite [onnx/backend/test/stat_coverage.py:272-296]():

```bash
python onnx/backend/test/stat_coverage.py
```

This generates:
- `docs/TestCoverage.md` (Core ONNX operators)
- `docs/TestCoverage-ml.md` (ML operators)

Key functions include `gen_node_test_coverage` [onnx/backend/test/stat_coverage.py:40-150]() and `gen_model_test_coverage` [onnx/backend/test/stat_coverage.py:152-254](), which collate test snippets and model metadata against operator schemas.

Sources: [onnx/backend/test/stat_coverage.py:1-299]()

## CSV Report Generation for Backend Scoreboard

When the `CSVDIR` environment variable is set, the coverage system generates CSV files (`nodes.csv`, `models.csv`, `metadata.csv`) used by the ONNX Backend Scoreboard [onnx/backend/test/report/coverage.py:147-262]().

```bash
export CSVDIR=./coverage_reports
export BACKEND=MyBackendName
pytest onnx/test/test_backend_reference.py
```

This merges the current backend run status with existing CSV records to maintain cross-backend test parity.

Sources: [onnx/backend/test/report/coverage.py:147-262]()

---

# Page: C++ and Python Unit Tests

# C++ and Python Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [docs/AssuranceCase.md](docs/AssuranceCase.md)
- [docs/ReleaseVerification.md](docs/ReleaseVerification.md)
- [onnx/backend/test/case/node/groupedmatmul.py](onnx/backend/test/case/node/groupedmatmul.py)
- [onnx/fuzz/README.md](onnx/fuzz/README.md)
- [onnx/fuzz/fuzz_compose.py](onnx/fuzz/fuzz_compose.py)
- [onnx/fuzz/fuzz_external_data.py](onnx/fuzz/fuzz_external_data.py)
- [onnx/fuzz/make_seed_corpus.py](onnx/fuzz/make_seed_corpus.py)
- [tests/cpp/function_context_test.cc](tests/cpp/function_context_test.cc)
- [tests/cpp/function_verify_test.cc](tests/cpp/function_verify_test.cc)
- [tests/cpp/parser_test.cc](tests/cpp/parser_test.cc)
- [tests/cpp/shape_inference_test.cc](tests/cpp/shape_inference_test.cc)
- [tests/cpp/tensor_test.cc](tests/cpp/tensor_test.cc)
- [tests/python/basic_test.py](tests/python/basic_test.py)
- [tests/python/data_propagation_test.py](tests/python/data_propagation_test.py)
- [tests/python/function_inference_test.py](tests/python/function_inference_test.py)
- [tests/python/inference_function_test.py](tests/python/inference_function_test.py)
- [tests/python/printer_test.py](tests/python/printer_test.py)
- [tests/python/shape_inference_test_utils.py](tests/python/shape_inference_test_utils.py)

</details>



## Purpose and Scope

This section documents the testing architecture, validation suites, fuzzing harnesses, and security assurance documentation for the ONNX core repository (`https://github.com/onnx/onnx`). Specifically, it covers:
- **C++ Unit Tests (`tests/cpp`)**: Google Test (`gtest`) suites validating parsers, shape inference engines, and function evaluation contexts.
- **Python Unit Tests (`tests/python`)**: Pytest suites covering text serialization/parsing, type propagation, function inference, and data propagation.
- **Fuzzing Harnesses (`onnx/fuzz`)**: Atheris/libFuzzer-based fuzz targets testing robustness against malformed protobufs, external-data paths, graph composition, and textual syntax.
- **Security Assurance Case (`docs/AssuranceCase.md`)**: Architectural security properties, threat models, CWE mitigations, and dynamic/static analysis methodology.

---

## 1. C++ Unit Testing Infrastructure (`tests/cpp`)

The C++ unit tests reside in `tests/cpp/` and are built using the Google Test framework (`gtest`). They test low-level core components directly without Python bindings overhead, including `OnnxParser`, shape inference routines, operator verification, and context-dependent function builders.

### Key C++ Test Suites

* **`ParserTest`**: Validates the textual parser (`OnnxParser`), string literal escaping, non-null-terminated string views, type specifications (`TypeProto`), and tensor initializers [tests/cpp/parser_test.cc:1-189]().
* **`ShapeInferenceTest`**: Tests shape merging logic (`mergeInShapeInfo`), preference order between concrete values and symbolic parameters, and multi-dimensional tensor shape combination [tests/cpp/shape_inference_test.cc:1-240]().
* **`FunctionAPITest`**: Verifies context-dependent function builder implementations, lexical scope resolution, and checker validation for custom operator functions (`CustomFuncFloat`, `CustomFunction`) [tests/cpp/function_context_test.cc:1-162]().
* **`FunctionVerifyTest`**: Performs partial type-checking of function bodies defined in the operator schema registry across versioned namespaces [tests/cpp/function_verify_test.cc:1-169]().

### C++ Test Suite Architecture

```mermaid
Title: C++ Unit Test Suites to Core C++ Code Entities
graph TD
  subgraph CppTests ["tests/cpp Test Suites"]
    PT["ParserTest"]
    SIT["ShapeInferenceTest"]
    FAT["FunctionAPITest"]
    FVT["FunctionVerifyTest"]
  end
  subgraph CodeEntities ["Core C++ Entities"]
    OP["OnnxParser"]
    SI["mergeInShapeInfo"]
    FC["FunctionBodyBuildContextImpl"]
    CS["OpSchemaRegistry"]
  end
  PT -->| "exercises" | OP
  SIT -->| "exercises" | SI
  FAT -->| "exercises" | FC
  FVT -->| "exercises" | CS
```

Sources: [tests/cpp/parser_test.cc:1-189](), [tests/cpp/shape_inference_test.cc:1-240](), [tests/cpp/function_context_test.cc:1-162](), [tests/cpp/function_verify_test.cc:1-169]()

---

## 2. Python Unit Testing Infrastructure (`tests/python`)

The Python test suite uses `pytest` to validate high-level API correctness, model validation, conversion utilities, type propagation, and the reference evaluator.

### Key Python Test Modules

* **`tests/python/printer_test.py`**: Validates `printer.to_text()` and `parser.parse_graph()` round-trip fidelity, opaque types, quoted symbolic dimensions, and raw initializers [tests/python/printer_test.py:1-168]().
* **`tests/python/function_inference_test.py`**: Tests `infer_function_output_types()` on local function definitions with various input type constraints and attribute mappings [tests/python/function_inference_test.py:1-130]().
* **`tests/python/inference_function_test.py`**: Exercises node-level shape and type inference (`infer_node_outputs`) for core operators (`Add`, `Clip`, `Reshape`, `Scan`) under different broadcasting and symbolic dimension configurations [tests/python/inference_function_test.py:1-205]().
* **`tests/python/data_propagation_test.py`**: Verifies compile-time shape computation and constant folding via data propagation through operators like `Expand`, `ConstantOfShape`, and nested function calls [tests/python/data_propagation_test.py:1-187]().

### Python Pytest to API Mapping

```mermaid
Title: Python Pytest Suites to ONNX Python APIs
graph TD
  subgraph PyTests ["tests/python Pytest Modules"]
    TP["printer_test.py"]
    TFI["function_inference_test.py"]
    TIF["inference_function_test.py"]
    TDP["data_propagation_test.py"]
  end
  subgraph PythonAPIs ["ONNX Python APIs"]
    P_TP["onnx.printer.to_text"]
    P_PARSER["onnx.parser.parse_graph"]
    P_SI["onnx.shape_inference.infer_function_output_types"]
    P_INO["onnx.shape_inference.infer_node_outputs"]
  end
  TP -->| "calls" | P_TP
  TP -->| "calls" | P_PARSER
  TFI -->| "calls" | P_SI
  TIF -->| "calls" | P_INO
  TDP -->| "calls" | P_INO
```

Sources: [tests/python/printer_test.py:1-168](), [tests/python/function_inference_test.py:1-130](), [tests/python/inference_function_test.py:1-205](), [tests/python/data_propagation_test.py:1-187]()

---

## 3. Fuzzing Infrastructure and Harnesses (`onnx/fuzz`)

The repository includes Atheris-based Python fuzz targets under `onnx/fuzz/` that are continuously executed by OSS-Fuzz and via regression checks in CI (`.github/workflows/fuzz.yml`) [onnx/fuzz/README.md:1-39, .github/workflows/fuzz.yml:1-136]().

### Fuzz Harness Summary

| Harness File | Target Entry Point | Input Strategy & Toggle Mechanics |
|---|---|---|
| `fuzz_checker.py` | `checker.check_model` | Raw bytes parsed as protobuf `ModelProto`. |
| `fuzz_compose.py` | `compose.merge_models` | 4-byte length-prefix split or structured builder; toggle bits select prefix addition and `io_map` generation [onnx/fuzz/README.md:97-111](). |
| `fuzz_external_data.py` | External-data metadata, read/write helpers, `ModelContainer` | Structured bytes + disposable workspace fixtures testing path normalization, symlinks, and directory escapes [onnx/fuzz/README.md:112-131](). |
| `fuzz_model_loader.py` | `load_model_from_string` + `checker.check_model` | Raw bytes parsed into model loader. |
| `fuzz_parser.py` | `parser.parse_model` | UTF-8 text strings conforming to ONNX textual syntax [onnx/fuzz/README.md:1-22](). |
| `fuzz_shape_inference.py` | `shape_inference.infer_shapes` | Raw bytes or structured ModelProto; toggle byte selects `strict_mode`, `check_type`, and subgraph traversal [onnx/fuzz/README.md:83-96](). |
| `fuzz_version_converter.py`| `version_converter.convert_version` | Raw bytes parsed as protobuf `ModelProto`. |
| `make_seed_corpus.py` | Seed generator script | Generates valid seed zip corpora for OSS-Fuzz [onnx/fuzz/make_seed_corpus.py:1-216](). |

Sources: [onnx/fuzz/README.md:1-138](), [onnx/fuzz/make_seed_corpus.py:1-216](), [.github/workflows/fuzz.yml:1-135]()

---

## 4. Security Assurance Case (`docs/AssuranceCase.md`)

ONNX maintains a formal security assurance case supporting its OpenSSF Best Practices Badge application [docs/AssuranceCase.md:1-14]().

### Threat Model & Scope
- **In Scope**: Memory-safe parsing of untrusted protobuf bytes, type/shape inference execution, version conversion, model validation (`onnx.checker.check_model`), and external-data path normalization [docs/AssuranceCase.md:16-54]().
- **Out of Scope**: Resource exhaustion (DoS) from inference/validation utilities, production execution of untrusted models via the pure-Python reference evaluator, and transitive dependency upstream vulnerabilities [docs/AssuranceCase.md:16-54]().

### Common Weaknesses (CWE) Mitigations

| CWE Category | Mitigation Strategy |
|---|---|
| **CWE-787/125** (Out-of-bounds R/W) | Modern C++ (`std::vector`, RAII); AddressSanitizer (ASan) in CI [docs/AssuranceCase.md:72](). |
| **CWE-20** (Input Validation) | Protobuf wire-format checks; explicit best-effort semantic validation via `onnx.checker.check_model` [docs/AssuranceCase.md:73](). |
| **CWE-416** (Use After Free) | Smart pointers (`unique_ptr`, `shared_ptr`); ASan/MSan in CI [docs/AssuranceCase.md:74](). |
| **CWE-190** (Integer Overflow) | Checked size arithmetic in tensor allocation; UndefinedBehaviorSanitizer (UBSan) in CI [docs/AssuranceCase.md:75](). |
| **CWE-22** (Path Traversal) | External-data paths validated and normalized; restriction to model directory [docs/AssuranceCase.md:76](). |
| **CWE-78** (Command Injection) | Zero shell execution or `system()`/`exec()` usage in ONNX Core [docs/AssuranceCase.md:77](). |

Sources: [docs/AssuranceCase.md:1-115]()

---

## Sources

- [docs/AssuranceCase.md:1-115]()
- [onnx/fuzz/README.md:1-138]()
- [onnx/fuzz/make_seed_corpus.py:1-216]()
- [.github/workflows/fuzz.yml:1-135]()
- [tests/cpp/parser_test.cc:1-189]()
- [tests/cpp/shape_inference_test.cc:1-240]()
- [tests/cpp/function_context_test.cc:1-162]()
- [tests/cpp/function_verify_test.cc:1-169]()
- [tests/python/printer_test.py:1-168]()
- [tests/python/function_inference_test.py:1-130]()
- [tests/python/inference_function_test.py:1-205]()
- [tests/python/data_propagation_test.py:1-187]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lintrunner.toml](.lintrunner.toml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ONNXConfig.cmake.in](cmake/ONNXConfig.cmake.in)
- [cmake/ONNXConfigVersion.cmake.in](cmake/ONNXConfigVersion.cmake.in)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [cmake/external/googletest.cmake](cmake/external/googletest.cmake)
- [cmake/summary.cmake](cmake/summary.cmake)
- [cmake/unittest.cmake](cmake/unittest.cmake)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)

</details>



This page documents the high-level architecture of the CMake-based build system and Python packaging infrastructure used in the ONNX repository. ONNX utilizes a dual C++ and Python build architecture coordinated via CMake [CMakeLists.txt:1-4](), `scikit-build-core` [pyproject.toml:5-7](), and environment managers like `pixi` [pixi.toml:5-10](). 

The build system handles protocol buffer code generation, C++ library compilation, Python extension binding via `nanobind`, compiler hardening, and multi-platform packaging. 

```mermaid
graph TD
    subgraph "Build Orchestration"
        A1["pyproject.toml"] -->|Configures| B1["scikit_build_core.build"]
        A2["CMakeLists.txt"] -->|Coordinates| B2["cmake/Utils.cmake"]
    end

    subgraph "Code Generation & Compilers"
        C1["onnx/gen_proto.py"] -->|Generates| D1["Proto Sources"]
        C2["CMake CXX Standard"] -->|Compiles| D2["onnx Target Library"]
    end

    subgraph "Python Integration"
        E1["nanobind"] -->|Exports| F1["onnx_cpp2py_export"]
        E2["sbom.cdx.json"] -->|Embeds SBOM| F2["Wheel Packaging"]
    end

    B1 --> C2
    B2 --> D2
    D2 --> F1
```
Sources: [CMakeLists.txt:1-4](), [pyproject.toml:5-7](), [cmake/Utils.cmake:3-32](), [pixi.toml:5-10]()

---

## 8.1. CMake Build Configuration

The core C++ configuration is anchored by `CMakeLists.txt`, which establishes minimum version requirements (`CMake 3.26+`), policy settings, and configurable feature flags [CMakeLists.txt:2-56](). CMake options control features such as traditional ML support (`ONNX_ML`) [CMakeLists.txt:63-70](), compiler warnings as errors (`ONNX_WERROR`) [CMakeLists.txt:44](), code coverage (`ONNX_COVERAGE`) [CMakeLists.txt:45](), and OpenSSF-compliant compiler hardening via `cmake/Utils.cmake` [cmake/Utils.cmake:34-138](). Configuration summaries are emitted via `cmake/summary.cmake` [cmake/summary.cmake:1-90]().

For detailed documentation on configuration flags, hardening policies, and targets, see [CMake Build Configuration](#8.1).

Sources: [CMakeLists.txt:2-70](), [cmake/Utils.cmake:34-138](), [cmake/summary.cmake:1-90]()

---

## 8.2. Protocol Buffer Code Generation

ONNX relies heavily on Protocol Buffers to represent models, graphs, and nodes. The build pipeline invokes `gen_proto.py` to translate `.proto` definitions into generated C++ headers/sources and Python modules, supporting conditional compilation paths and proto3 verification options (`ONNX_VERIFY_PROTO3`) [CMakeLists.txt:72-79](), [pixi.toml:32-34]().

For detailed documentation on protobuf code generation scripts, custom protoc execution, and target integration, see [Protocol Buffer Code Generation](#8.2).

Sources: [CMakeLists.txt:72-79](), [pixi.toml:32-34]()

---

## 8.3. Python Extension Building

Python bindings and extension modules are packaged using `scikit-build-core` as specified in `pyproject.toml` [pyproject.toml:5-7](). The build workflow compiles high-performance C++ bindings using `nanobind` [pixi.toml:90]() into the `onnx_cpp2py_export` module while targeting stable ABI features (`ABI3`) for cross-version Python wheel compatibility [pyproject.toml:49]().

For detailed documentation on extension targets, packaging metadata, and `scikit-build-core` integration, see [Python Extension Building](#8.3).

Sources: [pyproject.toml:5-7](), [pyproject.toml:49](), [pixi.toml:90]()

---

## 8.4. Platform-Specific Build Configuration

ONNX compiles across diverse operating systems and target environments. Build logic accommodates Linux `manylinux` container standards [pyproject.toml:102-105](), Windows MSVC runtime selection (`ONNX_USE_MSVC_STATIC_RUNTIME`) [CMakeLists.txt:57-59](), macOS `universal2` architectures [pyproject.toml:106-108](), and WebAssembly/Pyodide (`cp314-pyodide_wasm32`) [pyproject.toml:95-96]().

For detailed documentation on platform-specific toolchains, deployment targets, and cross-compilation quirks, see [Platform-Specific Build Configuration](#8.4).

Sources: [CMakeLists.txt:57-59](), [pyproject.toml:95-108]()

---

## 8.5. Dependency Management and Requirements

Dependencies are specified through `pyproject.toml` [pyproject.toml:23-28]() and managed across environments via `pixi.toml` [pixi.toml:5-10](). Software supply chain transparency is enforced via an embedded Software Bill of Materials (`sbom.cdx.json`), queried programmatically in CMake via `sbom_get_dep` helpers [cmake/Utils.cmake:3-32](), alongside automated updates via Dependabot and Renovate [docs/CIPipelines.md:46]().

For detailed documentation on requirement files, lockfiles, SBOM generation, and vulnerability scanning, see [Dependency Management and Requirements](#8.5).

Sources: [pyproject.toml:23-28](), [pixi.toml:5-10](), [cmake/Utils.cmake:3-32](), [docs/CIPipelines.md:46]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ONNXConfig.cmake.in](cmake/ONNXConfig.cmake.in)
- [cmake/ONNXConfigVersion.cmake.in](cmake/ONNXConfigVersion.cmake.in)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [cmake/external/googletest.cmake](cmake/external/googletest.cmake)
- [cmake/summary.cmake](cmake/summary.cmake)
- [cmake/unittest.cmake](cmake/unittest.cmake)

</details>



## Purpose and Scope

This document details the CMake build configuration system for the ONNX repository, rooted at `CMakeLists.txt` [CMakeLists.txt:1-4]() and supported by auxiliary modules in the `cmake/` directory. It defines how the ONNX C++ library, protobuf targets, compiler hardening options, unit test suites [cmake/unittest.cmake:1-42](), and package export configurations are specified and managed across platforms.

Sources: [CMakeLists.txt:1-4](), [cmake/Utils.cmake:1-38](), [cmake/unittest.cmake:1-42]()

---

## Core CMake Configuration and Policies (`CMakeLists.txt`)

The ONNX build system requires CMake version 3.26 or higher [CMakeLists.txt:2-2]() and defines the CXX project language [CMakeLists.txt:4-4](). It establishes several CMake policies to ensure modern build behavior:
- `CMP0063` (NEW): Honors visibility properties for all target types [CMakeLists.txt:7-8]().
- `CMP0094` (NEW): Uses `LOCATION` for `FindPython3` and `FindPython` lookup strategy [CMakeLists.txt:9-10]().
- `CMP0171` (NEW): Allows protoc-generated proto sources to be added to built-in codegen targets (CMake 3.31+) [CMakeLists.txt:11-15]().

It automatically defaults the build type to `Release` if not explicitly specified for single-configuration generators [CMakeLists.txt:17-27](), and populates `BUILD_DATE` using CMake's `string(TIMESTAMP ... UTC)` [CMakeLists.txt:29-32]() adhering to reproducible build standards. The default C++ standard is set to C++17 (`CMAKE_CXX_STANDARD 17`) [CMakeLists.txt:81-87]().

```mermaid
graph TD
    subgraph "Code Entity Space: CMakeLists.txt Configuration Flow"
        A["cmake_minimum_required(VERSION 3.26)"] --> B["project(onnx LANGUAGES CXX)"]
        B --> C["cmake_policy(SET CMP0063 NEW)"]
        B --> D["cmake_policy(SET CMP0094 NEW)"]
        B --> E["cmake_policy(SET CMP0171 NEW)"]
        E --> F["Check CMAKE_BUILD_TYPE (Default: Release)"]
        F --> G["Set CMAKE_CXX_STANDARD (17+)"]
    end
```

Sources: [CMakeLists.txt:2-87]()

---

## Build Options and Flags

ONNX provides granular control over the build via CMake options defined in `CMakeLists.txt`. 

### Summary of Build Options

| Option | Description | Default | File Reference |
|--------|-------------|---------|----------------|
| `ONNX_BUILD_PYTHON` | Build Python binaries/extensions | `OFF` | [CMakeLists.txt:40]() |
| `ONNX_BUILD_CUSTOM_PROTOBUF` | Build and use ONNX's own protobuf | `OFF` | [CMakeLists.txt:41]() |
| `ONNX_USE_PROTOBUF_SHARED_LIBS` | Build ONNX using protobuf shared library | `OFF` | [CMakeLists.txt:42]() |
| `ONNX_GEN_PB_TYPE_STUBS` | Generate protobuf python type stubs | `ON` | [CMakeLists.txt:43]() |
| `ONNX_WERROR` | Build with compiler warnings as errors | `OFF` | [CMakeLists.txt:44]() |
| `ONNX_COVERAGE` | Build with coverage instrumentation | `OFF` | [CMakeLists.txt:45]() |
| `ONNX_BUILD_TESTS` | Build ONNX C++ API Tests (`onnx_gtests`) | `OFF` | [CMakeLists.txt:46]() |
| `ONNX_USE_ASAN` | Build ONNX with AddressSanitizer | `OFF` | [CMakeLists.txt:47]() |
| `ONNX_USE_TSAN` | Build ONNX with ThreadSanitizer | `OFF` | [CMakeLists.txt:48]() |
| `ONNX_USE_TYPESAN` | Build ONNX with TypeSanitizer | `OFF` | [CMakeLists.txt:49]() |
| `ONNX_HARDENING` | Build with compiler hardening flags (OpenSSF) | `OFF` | [CMakeLists.txt:50]() |
| `ONNX_USE_LITE_PROTO` | Use lite protobuf instead of full | `OFF` | [CMakeLists.txt:51]() |
| `ONNX_DISABLE_EXCEPTIONS` | Disable C++ exception handling | `OFF` | [CMakeLists.txt:52]() |
| `ONNX_DISABLE_STATIC_REGISTRATION` | Disable static registration for operator schemas | `OFF` | [CMakeLists.txt:53]() |
| `ONNX_USE_UNITY_BUILD` | Enable Unity (Jumbo) build | `OFF` | [CMakeLists.txt:54]() |
| `ONNX_PYODIDE_BUILD` | Build ONNX for Pyodide/Emscripten (`wasm32`) | `OFF` | [CMakeLists.txt:55]() |
| `ONNX_INSTALL` | Install targets, headers, and CMake config files | `ON` | [CMakeLists.txt:56]() |
| `ONNX_ML` | Enable traditional ML API (`ai.onnx.ml`) | Environment or `ON` | [CMakeLists.txt:63-70]() |
| `ONNX_VERIFY_PROTO3` | Generate code by proto3 schema | Environment or `OFF` | [CMakeLists.txt:72-79]() |
| `ONNX_USE_MSVC_STATIC_RUNTIME` | Build with MSVC static runtime (Windows only) | `OFF` | [CMakeLists.txt:57-59]() |

Sources: [CMakeLists.txt:40-79]()

---

## Compiler Hardening Flags and OpenSSF Guidelines (`cmake/Utils.cmake`)

When `ONNX_HARDENING` is enabled, the helper function `add_onnx_hardening_flags(target)` defined in `cmake/Utils.cmake` [cmake/Utils.cmake:36-138]() applies rigorous compiler and linker security hardening flags aligned with OpenSSF guidelines.

- **MSVC Hardening**: Applies compile options `/GS` (buffer security checks), `/guard:cf` (Control Flow Guard), `/sdl` (Security Development Lifecycle checks), and linker options `/DYNAMICBASE` (ASLR), `/NXCOMPAT` (DEP), `/guard:cf`, and `/CETCOMPAT` (shadow stack on x86/x64 Visual Studio 2019+) [cmake/Utils.cmake:41-57]().
- **GCC/Clang Hardening**: Applies `-Wformat`, `-Wformat=2`, `-Wimplicit-fallthrough`, `-Werror=format-security`, `-fstack-protector-strong`, `-fno-delete-null-pointer-checks`, `-fno-strict-overflow`, `-fno-strict-aliasing`, `-ftrivial-auto-var-init=zero`, `-Wbidi-chars=any`, `-D_FORTIFY_SOURCE=3` (when not using ASAN), `_GLIBCXX_ASSERTIONS`, stack-clash protection, control-flow protection (`-fcf-protection=full`), and ELF linker flags (`-Wl,-z,noexecstack`, `-Wl,-z,relro`, `-Wl,-z,now`) [cmake/Utils.cmake:58-137]().

Additionally, `add_msvc_runtime_flag(lib)` configures the MSVC runtime library property (`MultiThreaded` vs `MultiThreadedDLL`) respecting `ONNX_USE_MSVC_STATIC_RUNTIME` or `CMAKE_MSVC_RUNTIME_LIBRARY` [cmake/Utils.cmake:144-160]().

```mermaid
graph TD
    subgraph "Code Entity Space: cmake/Utils.cmake Hardening"
        H["add_onnx_hardening_flags(target)"] --> Cond{"MSVC Compiler?"}
        Cond -- Yes --> MSVC_OPTS["Apply /GS /guard:cf /sdl /DYNAMICBASE /NXCOMPAT /CETCOMPAT"]
        Cond -- No --> GCC_OPTS["Apply -fstack-protector-strong -Wformat=2 -ftrivial-auto-var-init=zero -D_FORTIFY_SOURCE=3"]
        GCC_OPTS --> Linker["Apply -Wl,-z,noexecstack -Wl,-z,relro -Wl,-z,now"]
    end
```

Sources: [cmake/Utils.cmake:36-160]()

---

## Configuration Summary and Diagnostics (`cmake/summary.cmake`)

To aid in debugging build configurations, `cmake/summary.cmake` [cmake/summary.cmake:1-90]() provides the function `onnx_print_configuration_summary()` [cmake/summary.cmake:4-90](). It outputs a detailed log of CMake version, system name, C++ compiler path and version, build type, installation prefix, ONNX version, `ONNX_NAMESPACE`, protocol buffer configurations, compiler options, definitions, link libraries, and Python environment parameters.

Sources: [cmake/summary.cmake:1-90]()

---

## C++ Testing and Unit Test Integration (`cmake/unittest.cmake`)

When `ONNX_BUILD_TESTS` is enabled, `cmake/unittest.cmake` [cmake/unittest.cmake:1-42]() compiles the comprehensive C++ test suite executable named `onnx_gtests` (`${PROJECT_NAME}_gtests`) [cmake/unittest.cmake:6-25](). It aggregates core test sources under `tests/cpp/` including checker tests, IR tests, shape inference tests, parser tests, and version converter tests [cmake/unittest.cmake:7-24](), linking against the `onnx` library, threading libraries, and GoogleTest (`GTest::gtest` / `gtest`) [cmake/unittest.cmake:26-32](). XML test reports can be optionally generated via `--gtest_output` when `ONNXGENERATE_TEST_REPORTS` is set [cmake/unittest.cmake:34-40]().

GoogleTest itself is fetched and integrated via `cmake/external/googletest.cmake` using `FetchContent` [cmake/external/googletest.cmake:1-14]().

Sources: [cmake/unittest.cmake:1-42](), [cmake/external/googletest.cmake:1-14]()

---

## Package Configuration and Export (`cmake/ONNXConfig.cmake.in`)

For downstream consumption by other CMake-based projects, ONNX generates package configuration files using templates:
- `cmake/ONNXConfig.cmake.in` [cmake/ONNXConfig.cmake.in:1-12](): Defines package version metadata [cmake/ONNXConfig.cmake.in:5](), conditionally locates `Protobuf` config packages if static linking is used [cmake/ONNXConfig.cmake.in:7-9](), and includes `ONNXTargets.cmake` [cmake/ONNXConfig.cmake.in:12]().
- `cmake/ONNXConfigVersion.cmake.in` [cmake/ONNXConfigVersion.cmake.in:1-11](): Sets compatibility bounds for `find_package` version checking [cmake/ONNXConfigVersion.cmake.in:1-11]().

Sources: [cmake/ONNXConfig.cmake.in:1-12](), [cmake/ONNXConfigVersion.cmake.in:1-11]()

---

# Page: Protocol Buffer Code Generation

# Protocol Buffer Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx/gen_proto.py](onnx/gen_proto.py)
- [workflow_scripts/protobuf/build_protobuf_unix.sh](workflow_scripts/protobuf/build_protobuf_unix.sh)
- [workflow_scripts/protobuf/build_protobuf_win.ps1](workflow_scripts/protobuf/build_protobuf_win.ps1)

</details>



## Purpose and Scope

This page describes the protobuf code generation system in ONNX, which transforms template `.in.proto` files into concrete `.proto` and `.proto3` files, then compiles them into C++ and Python bindings via the Protocol Buffers compiler (`protoc`). This system handles conditional compilation for ONNX-ML features via `process_ifs()`, namespace customization via `process_package_name()`, and generates both Protocol Buffers v2 and v3 compatible outputs.

For information about the protobuf schema definitions themselves, see [Protocol Buffer Schema](#2.1). For details on the build system that invokes this code generation, see [CMake Build Configuration](#8.1).

Sources: `[onnx/gen_proto.py:1-199]()`, `[CMakeLists.txt:302-393]()`

## Overview of the Protobuf Code Generation Pipeline

The ONNX protobuf code generation follows a multi-stage pipeline managed by `[onnx/gen_proto.py]()` and integrated through `[CMakeLists.txt]()` custom commands.

```mermaid
flowchart TB
    subgraph "Source Files"
        TEMPLATE["onnx.in.proto<br/>onnx-operators.in.proto<br/>onnx-data.in.proto"]
    end
    
    subgraph "gen_proto.py Processing Pipeline"
        GEN_PROTO["onnx/gen_proto.py:convert()"]
        PROCESS_IFS["onnx/gen_proto.py:process_ifs()"]
        PROCESS_PKG["onnx/gen_proto.py:process_package_name()"]
        CONVERT_PROTO3["onnx/gen_proto.py:convert_to_proto3()"]
    end
    
    subgraph "Generated Proto Files"
        PROTO2["onnx.proto<br/>onnx-ml.proto"]
        PROTO3["onnx.proto3<br/>onnx-ml.proto3"]
    end
    
    subgraph "protoc Compilation"
        PROTOC["onnx/gen_proto.py:gen_proto3_code()<br/>or CMake protoc target"]
    end
    
    subgraph "Generated Code"
        CPP["onnx.pb.cc<br/>onnx.pb.h"]
        PYTHON["onnx_pb2.py<br/>onnx_pb2.pyi"]
    end
    
    TEMPLATE --> GEN_PROTO
    GEN_PROTO --> PROCESS_IFS
    PROCESS_IFS --> PROCESS_PKG
    PROCESS_PKG --> PROTO2
    PROCESS_PKG --> CONVERT_PROTO3
    CONVERT_PROTO3 --> PROTO3
    
    PROTO2 --> PROTOC
    PROTO3 --> PROTOC
    PROTOC --> CPP
    PROTOC --> PYTHON
```

Sources: `[onnx/gen_proto.py:1-199]`, `[CMakeLists.txt:302-393]()`

## Template Proto Files and Conditional Compilation

ONNX uses template `.in.proto` files with special preprocessing directives to support conditional compilation (`ONNX-ML`) and namespace customization.

### Conditional Compilation Directives

The preprocessor function `[onnx/gen_proto.py:41-60]()` (`process_ifs`) parses lines matching `[onnx/gen_proto.py:36-38]()` (`IF_ONNX_ML_REGEX`, `ELSE_ONNX_ML_REGEX`, `ENDIF_ONNX_ML_REGEX`) to include or exclude blocks based on the `onnx_ml` flag.

```mermaid
flowchart LR
    IF["// #if ONNX-ML"]
    ELSE["// #else"]
    ENDIF["// #endif"]
    
    IF --> CONTENT_ML["ML-specific content<br/>included when onnx_ml=True"]
    IF --> ELSE
    ELSE --> CONTENT_BASE["Base content<br/>included when onnx_ml=False"]
    CONTENT_ML --> ENDIF
    CONTENT_BASE --> ENDIF
```

Sources: `[onnx/gen_proto.py:36-60]()`

## The gen_proto.py Script

The script `[onnx/gen_proto.py]()` provides functions to translate template files into concrete schema definitions and invoke `protoc`.

### Core Functions

```mermaid
flowchart TB
    CONVERT["onnx/gen_proto.py:convert()"]
    TRANSLATE["onnx/gen_proto.py:translate()"]
    
    PROCESS_IFS["onnx/gen_proto.py:process_ifs()"]
    PROCESS_PKG["onnx/gen_proto.py:process_package_name()"]
    CONVERT_P3["onnx/gen_proto.py:convert_to_proto3()"]
    GEN_PB3["onnx/gen_proto.py:gen_proto3_code()"]
    
    CONVERT --> TRANSLATE
    TRANSLATE --> PROCESS_IFS
    PROCESS_IFS --> PROCESS_PKG
    PROCESS_PKG --> CONVERT_P3
    CONVERT --> GEN_PB3
```

- `[onnx/gen_proto.py:41-60]()`: `process_ifs` filters lines conditionally using regular expression checks.
- `[onnx/gen_proto.py:67-81]()`: `process_package_name` replaces `{PACKAGE_NAME}` placeholders and adapts import statements for customized namespaces (`ML_REGEX`, `IMPORT_REGEX`).
- `[onnx/gen_proto.py:87-108]()`: `convert_to_proto3` rewrites `syntax = "proto2";` to `proto3`, strips `optional` keywords, and adjusts `.proto` import suffixes.
- `[onnx/gen_proto.py:110-117]()`: `gen_proto3_code` invokes the `protoc` executable subprocess with appropriate include paths and output directories.
- `[onnx/gen_proto.py:136-199]()`: `convert` coordinates reading `.in.proto`, writing `.proto` and `.proto3` variants, optional lite runtime configuration (`LITE_OPTION`), and header remapping for renamed packages.

Sources: `[onnx/gen_proto.py:41-199]()`

## CMake Integration and Protoc Compilation

CMake orchestrates protobuf code generation via `[CMakeLists.txt]()` using custom commands and helper functions like `RELATIVE_PROTOBUF_GENERATE_CPP`.

### Build Flow and Protoc Resolution

When `protoc` is not present on the system path, ONNX can download and build Protocol Buffers and Abseil from source (e.g. via scripts like `[workflow_scripts/protobuf/build_protobuf_unix.sh:1-48]()` and `[workflow_scripts/protobuf/build_protobuf_win.ps1:1-33]()`).

```mermaid
flowchart TB
    CMAKE_START["CMakeLists.txt<br/>RELATIVE_PROTOBUF_GENERATE_CPP()"]
    
    subgraph "Custom Command Execution"
        GEN_PROTO_CMD["add_custom_command<br/>Run onnx/gen_proto.py"]
        GEN_FILES["Generated .proto / .proto3"]
        PROTOC_CMD["add_custom_command<br/>Run protoc compiler"]
        OUTPUT["Generated .pb.cc / .pb.h / _pb2.py"]
    end
    
    PROTO_OBJECT["onnx_proto_object<br/>OBJECT library"]
    
    CMAKE_START --> GEN_PROTO_CMD
    GEN_PROTO_CMD --> GEN_FILES
    GEN_FILES --> PROTOC_CMD
    PROTOC_CMD --> OUTPUT
    OUTPUT --> PROTO_OBJECT
```

Sources: `[CMakeLists.txt:302-393]()`, `[workflow_scripts/protobuf/build_protobuf_unix.sh:1-49]`, `[workflow_scripts/protobuf/build_protobuf_win.ps1:1-33]()`

## Generated Artifacts and Build Integration

The complete generation process deposits C++ and Python binding files into build directories before packaging them into object libraries or python wheels.

### Artifact Hierarchy

```mermaid
flowchart TB
    subgraph "Templates"
        TMPL_ONNX["onnx/onnx.in.proto"]
    end
    
    subgraph "Generated Protos"
        PROTO_ONNX["onnx.proto / onnx-ml.proto"]
        PROTO3_ONNX["onnx.proto3 / onnx-ml.proto3"]
    end
    
    subgraph "Generated Code"
        CPP_ONNX["onnx.pb.cc<br/>onnx.pb.h"]
        PY_ONNX["onnx_pb2.py<br/>onnx_pb2.pyi"]
    end
    
    subgraph "Libraries"
        PROTO_OBJ["onnx_proto_object<br/>OBJECT library"]
    end
    
    TMPL_ONNX --> PROTO_ONNX
    TMPL_ONNX --> PROTO3_ONNX
    PROTO_ONNX --> CPP_ONNX
    PROTO_ONNX --> PY_ONNX
    CPP_ONNX --> PROTO_OBJ
```

Sources: `[CMakeLists.txt:395-460]()`, `[onnx/gen_proto.py:136-199]()`

---

# Page: Python Extension Building

# Python Extension Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lintrunner.toml](.lintrunner.toml)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)

</details>



## Purpose and Scope

This document details how ONNX builds its Python extensions using `scikit-build-core` as the modern build backend, integrating CMake with `nanobind` to compile C++ routines and expose them via the `onnx_cpp2py_export` extension module [pyproject.toml:5-8](), [onnx/shape_inference.py:16](). 

Sources: `[pyproject.toml:5-8]()`, `[pixi.toml:90-95]`, `[onnx/shape_inference.py:16-16]()`

## Packaging with `scikit-build-core` and `pyproject.toml`

ONNX uses `scikit-build-core` (`scikit_build_core.build`) specified in `pyproject.toml` to manage the compilation of C++ extensions and bundling of Python wheels [pyproject.toml:5-8](). The build system dependencies mandate `scikit-build-core>=0.11` and `protobuf==6.31.1` [pyproject.toml:6](). 

CMake configurations and feature flags are injected via `[tool.scikit-build.cmake.define]` in `pyproject.toml` [pyproject.toml:69-79]() and include options such as:
- `ONNX_BUILD_PYTHON = "ON"`: Enables building the Python extension modules [pyproject.toml:70]()
- `ONNX_ML = "ON"`: Enables traditional machine learning operators [pyproject.toml:72]()
- `ONNX_NAMESPACE = "onnx"`: Configures the C++ root namespace [pyproject.toml:73]()
- `ONNX_BUILD_TESTS`: Controls whether C++ unit tests are compiled [pyproject.toml:74]()

```mermaid
flowchart TB
    subgraph "Python Packaging Configuration"
        py["pyproject.toml"]
        sk["scikit_build_core.build"]
    end
    subgraph "CMake Integration"
        cm["CMakeLists.txt"]
        cc["onnx/cpp2py_export.cc"]
    end
    subgraph "Extension Artifact"
        mod["onnx.onnx_cpp2py_export"]
    end
    py --> sk
    sk --> cm
    cm --> cc
    cc --> mod
```

Sources: `[pyproject.toml:5-79]()`

## The `onnx_cpp2py_export` Native Module and `nanobind` Integration

The core bindings bridging Python and C++ are implemented in `onnx/cpp2py_export.cc` utilizing `nanobind` [onnx/cpp2py_export.cc:5-14](). To eliminate boilerplate when translating between Python protocol buffer objects and C++ `Message` instances, a generic type caster macro `ONNX_DEFINE_TYPE_CASTER` is defined [onnx/cpp2py_export.cc:41-74]().

This macro specializes `nanobind::detail::type_caster` for ONNX protocol buffer classes like `AttributeProto`, `TypeProto`, `TensorProto`, `NodeProto`, `GraphProto`, and `ModelProto` [onnx/cpp2py_export.cc:77-86]().

- **`from_python`**: Validates that the Python object implements `SerializeToString`, serializes it to a byte stream, and parses it into the target C++ proto object via `ParseProtoFromPyBytes` [onnx/cpp2py_export.cc:47-53]().
- **`from_cpp`**: Serializes the C++ proto via `SerializeAsString()`, imports the `"onnx"` module in Python, instantiates the matching Python proto class, and invokes `ParseFromString` [onnx/cpp2py_export.cc:61-69]().

```mermaid
flowchart LR
    subgraph "Python Space"
        pyProto["Python Proto Object"]
    end
    subgraph "onnx/cpp2py_export.cc"
        tc["type_caster<ProtoType>"]
        ser["SerializeToString() / ParseFromString()"]
    end
    subgraph "C++ Space"
        cppProto["ONNX_NAMESPACE::ProtoType"]
    end
    pyProto -->|"from_python()"| tc
    tc --> ser
    ser --> cppProto
    cppProto -->|"from_cpp()"| ser
    ser --> tc
    tc --> pyProto
```

Sources: `[onnx/cpp2py_export.cc:41-86]()`

## Python Limited API (ABI3) Support

To support binary compatibility across multiple minor versions of CPython without requiring separate wheel recompilation for each version, the package configures the Python Limited API (Stable ABI) where applicable. In `pyproject.toml`, the wheel packaging configuration specifies `wheel.py-api = "cp312"`, enabling stable ABI tagging for Python 3.12 and later [pyproject.toml:49](). Platform-specific exceptions (such as FreeBSD, where the stable ABI is unsupported) apply overrides to clear `wheel.py-api` [pyproject.toml:81-84]().

Sources: `[pyproject.toml:49-84]()`

## Generated Python Bindings and Type Stubs (`.pyi`)

The build pipeline generates not only the native compiled extension binaries (`.so` or `.pyd`), but also generates protocol buffer Python modules (`*_pb2.py`) and associated type stubs (`*.pyi`) for static analysis [pixi.toml:12-20](). 

Python components import these exported interfaces directly. For example, `onnx/shape_inference.py` loads `onnx.onnx_cpp2py_export.shape_inference as C` to execute underlying C++ shape propagation [onnx/shape_inference.py:16](), and `onnx/defs/__init__.py` loads `onnx.onnx_cpp2py_export.defs as C` for the operator schema registry [onnx/defs/__init__.py:25]().

Sources: `[onnx/shape_inference.py:16-18]`, `[onnx/defs/__init__.py:25-27]`, `[pixi.toml:12-20]()`

---

# Page: Platform-Specific Build Configuration

# Platform-Specific Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/preview_source_dist_test.yml](.github/workflows/preview_source_dist_test.yml)
- [.github/workflows/release_linux_cibw.yml](.github/workflows/release_linux_cibw.yml)
- [.github/workflows/release_macos_cibw.yml](.github/workflows/release_macos_cibw.yml)
- [.github/workflows/release_pyodide_cibw.yml](.github/workflows/release_pyodide_cibw.yml)
- [.github/workflows/release_windows_cibw.yml](.github/workflows/release_windows_cibw.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ONNXConfig.cmake.in](cmake/ONNXConfig.cmake.in)
- [cmake/ONNXConfigVersion.cmake.in](cmake/ONNXConfigVersion.cmake.in)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [cmake/external/googletest.cmake](cmake/external/googletest.cmake)
- [cmake/summary.cmake](cmake/summary.cmake)
- [cmake/unittest.cmake](cmake/unittest.cmake)

</details>



## Purpose and Scope

This document specifies the platform-specific build configurations, compiler flags, architecture selections, runtime library linking, and cross-compilation settings used to compile ONNX across Linux (`manylinux`), Windows (`MSVC`), macOS (`Universal2`), and Pyodide/WebAssembly (`wasm32`). 

For general CMake build configuration options, see [CMake Build Configuration](#8.1). For Python extension packaging details, see [Python Extension Building](#8.3).

Sources: [CMakeLists.txt:1-180](), [.github/workflows/create_release.yml:1-100]()

---

## Platform Detection and Build Matrix

ONNX orchestrates multi-platform releases via GitHub Actions workflow definitions and CMake configuration logic. The build matrix targets distinct host and target combinations using `cibuildwheel` and custom toolchain configurations.

```mermaid
graph TB
    subgraph "Code Entity Space"
        CMake["CMakeLists.txt<br/>CMAKE_SYSTEM_NAME<br/>ONNX_PYODIDE_BUILD"]
        Utils["cmake/Utils.cmake<br/>add_onnx_hardening_flags<br/>add_msvc_runtime_flag"]
        LinuxCI[".github/workflows/release_linux_cibw.yml"]
        WinCI[".github/workflows/release_windows_cibw.yml"]
        MacCI[".github/workflows/release_macos_cibw.yml"]
        PyodideCI[".github/workflows/release_pyodide_cibw.yml"]
    end

    subgraph "Natural Language Space"
        Linux["Linux (manylinux)<br/>x86_64, aarch64"]
        Windows["Windows (MSVC)<br/>win_amd64, win32, win_arm64"]
        MacOS["macOS (Universal2)<br/>arm64;x86_64"]
        WASM["Pyodide / WASM<br/>wasm32"]
    end

    LinuxCI -->|"Invokes cibuildwheel"| Linux
    WinCI -->|"Invokes cibuildwheel"| Windows
    MacCI -->|"Invokes cibuildwheel"| MacOS
    PyodideCI -->|"Invokes cibuildwheel"| WASM
    CMake --> Utils
    Linux --> CMake
    Windows --> CMake
    MacOS --> CMake
    WASM --> CMake
```

Sources: [CMakeLists.txt:1-60](), [.github/workflows/release_linux_cibw.yml:24-38](), [.github/workflows/release_windows_cibw.yml:24-39](), [.github/workflows/release_macos_cibw.yml:24-33](), [.github/workflows/release_pyodide_cibw.yml:24-26]()

---

## Linux Build Configuration (`manylinux`)

Linux releases are compiled inside `manylinux` containers using `cibuildwheel`, targeting both `x86_64` and `aarch64` architectures.

### Workflow and Environment Setup
The Linux release workflow [.github/workflows/release_linux_cibw.yml:1-126]() downloads host `protoc` compilers and matching protobuf source trees specified in `sbom.cdx.json` [cmake/Utils.cmake:7-32](). 

```mermaid
graph LR
    subgraph "Code Entity Space"
        SBOM["sbom.cdx.json"]
        Util["sbom_get_dep()"]
        Cibw[".github/workflows/release_linux_cibw.yml"]
        CMakeList["CMakeLists.txt"]
    end

    SBOM --> Util
    Util --> Cibw
    Cibw -->|"CMAKE_ARGS"| CMakeList
```

Sources: [.github/workflows/release_linux_cibw.yml:45-113](), [cmake/Utils.cmake:7-32]()

### Compiler Flags and Hardening
On non-MSVC platforms, standard warning flags, position-independent code (`-fPIC`), and hardening options are enforced [CMakeLists.txt:103-111](), [cmake/Utils.cmake:59-138]().
- `CMAKE_POSITION_INDEPENDENT_CODE` is set to `ON` [CMakeLists.txt:34-37]().
- Stack clash protection, control-flow protection (`-fcf-protection=full`), and branch protection (`-mbranch-protection=standard`) are conditionally added via `add_onnx_hardening_flags` [cmake/Utils.cmake:36-138]().

Sources: [CMakeLists.txt:103-111](), [cmake/Utils.cmake:36-138]()

---

## Windows Build Configuration (`MSVC`)

Windows builds use the Microsoft Visual C++ compiler (`MSVC`) across multiple architectures (`win_amd64`, `win32`, `win_arm64`) [.github/workflows/release_windows_cibw.yml:28-38]().

### Runtime Library and Exception Handling
The option `ONNX_USE_MSVC_STATIC_RUNTIME` determines whether targets link against the static or dynamic MSVC runtime library [CMakeLists.txt:57-59](). The function `add_msvc_runtime_flag` configures `MSVC_RUNTIME_LIBRARY` properties [cmake/Utils.cmake:140-160]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Opt["ONNX_USE_MSVC_STATIC_RUNTIME"]
        Func["add_msvc_runtime_flag()"]
        CMake["CMakeLists.txt"]
    end

    CMake --> Opt
    Opt --> Func
    Func -->|"MultiThreaded / MultiThreadedDLL"| MSVC["MSVC Target Properties"]
```

Sources: [CMakeLists.txt:57-59](), [cmake/Utils.cmake:140-160]()

### MSVC Compile Options
When compiling with MSVC, exception handling (`/EHsc`), multi-processor compilation (`/MP`), and UTF-8 source encoding (`/utf-8`) are enabled [CMakeLists.txt:117-129]():
```cmake
if(MSVC)
  if(NOT ONNX_DISABLE_EXCEPTIONS)
    string(APPEND CMAKE_CXX_FLAGS " /EHsc /wd26812")
  endif()
  add_compile_options(/MP /utf-8 /nologo)
endif()
```
Sources: [CMakeLists.txt:117-129]()

---

## macOS Build Configuration (`Universal2`)

macOS builds produce Universal2 wheels (`macosx_universal2`) containing both `arm64` and `x86_64` machine code [.github/workflows/release_macos_cibw.yml:25-33]().

### Deployment Targets and Architectures
- `MACOSX_DEPLOYMENT_TARGET` is set to `13.3` in the release workflow environment [._github/workflows/release_macos_cibw.yml:101]().
- `CMAKE_OSX_ARCHITECTURES` coordinates Universal2 compilation.
- Protobuf is fetched and built using a host-matching `protoc` binary extracted from pre-compiled protobuf distribution archives [.github/workflows/release_macos_cibw.yml:55-74]().

Sources: [.github/workflows/release_macos_cibw.yml:55-108]()

---

## Pyodide / WebAssembly Build Configuration (`wasm32`)

ONNX supports building for Pyodide and Emscripten (`wasm32`) via the `ONNX_PYODIDE_BUILD` CMake option [.github/workflows/release_pyodide_cibw.yml:99](), [CMakeLists.txt:55]().

### Build Parameters
The Pyodide workflow [.github/workflows/release_pyodide_cibw.yml:1-108]() configures `cibuildwheel` with `CIBW_PLATFORM: pyodide`:
- `-DONNX_PYODIDE_BUILD=ON`
- `-DONNX_USE_LITE_PROTO=ON`
- Deprecated compiler warnings are suppressed for WebAssembly compatibility: `-DCMAKE_CXX_FLAGS='-Wno-error=deprecated-builtins -Wno-error=deprecated-pragma'` [.github/workflows/release_pyodide_cibw.yml:95-103]().

Sources: [CMakeLists.txt:55](), [.github/workflows/release_pyodide_cibw.yml:86-104]()

---

## Platform-Specific Hardening Flags and OpenSSF Guidelines

Security hardening flags are implemented across platforms via `add_onnx_hardening_flags` in [cmake/Utils.cmake:36-138]() when `ONNX_HARDENING=ON` [CMakeLists.txt:50]().

- **MSVC Hardening**: Adds `/GS`, `/guard:cf`, `/sdl` compilation flags and `/DYNAMICBASE`, `/NXCOMPAT`, `/guard:cf`, and `/CETCOMPAT` linking flags [cmake/Utils.cmake:41-57]().
- **Linux Hardening**: Adds `-fstack-protector-strong`, `-U_FORTIFY_SOURCE`, `-D_FORTIFY_SOURCE=3`, `-Wl,-z,noexecstack`, `-Wl,-z,relro`, and `-Wl,-z,now` [cmake/Utils.cmake:59-136]().

Sources: [CMakeLists.txt:50](), [cmake/Utils.cmake:36-138]()

---

## Reproducible Builds and `SOURCE_DATE_EPOCH`

To support reproducible builds, ONNX respects `SOURCE_DATE_EPOCH` in [CMakeLists.txt:29-32]():
```string(TIMESTAMP BUILD_DATE "%Y-%m-%d" UTC)```
CMake's `string(TIMESTAMP)` automatically reads `SOURCE_DATE_EPOCH`, avoiding shell-out discrepancies between GNU and BSD `date` implementations. Workflows populate `SOURCE_DATE_EPOCH` from the latest git commit timestamp [.github/workflows/release_linux_cibw.yml:97]().

Sources: [CMakeLists.txt:29-32](), [.github/workflows/release_linux_cibw.yml:97]()

---

# Page: Dependency Management and Requirements

# Dependency Management and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/verify-sha256/action.yml](.github/actions/verify-sha256/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.lintrunner.toml](.lintrunner.toml)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [renovate.json5](renovate.json5)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)
- [sbom.cdx.json](sbom.cdx.json)

</details>



## Purpose and Scope

This document describes the dependency management system in the ONNX repository, covering how Python dependencies are organized, specified, and automatically updated via Dependabot and Renovate. It explains the purpose of requirements files, `pyproject.toml` configurations, Pixi workspace environments (`pixi.toml` and `pixi.lock`), the Software Bill of Materials (`sbom.cdx.json`), and automated update bots.

For C++ build-time requirements and CMake configuration, see [CMake Build Configuration](). For Python packaging and wheel building, see [Python Extension Building]().

Sources: [pyproject.toml](), [pixi.toml](), [docs/CIPipelines.md]()

## Dependency Organization Overview

The ONNX repository organizes dependencies into multiple layers depending on whether they are runtime components, development tools, linting packages, or pinned C++/SBOM items.

```mermaid
graph TB
    subgraph "Dependency Specification Files"
        ReqTxt["requirements.txt<br/>Runtime dependencies"]
        DevReq["requirements-dev.txt<br/>Development tools & test suite"]
        LintReq["requirements-lintrunner.txt<br/>Exact linter pins"]
        PyProj["pyproject.toml<br/>Project metadata & build-system"]
        PixiCfg["pixi.toml & pixi.lock<br/>Conda workspace & environments"]
        SBOM["sbom.cdx.json<br/>CycloneDX 1.7 SBOM manifest"]
    end
    
    subgraph "Automation & Updaters"
        Dependabot[".github/dependabot.yml<br/>Monthly pip & GitHub Actions updates"]
        Renovate["renovate.json5<br/>Pixi lockfile, nanobind, googletest, manylinux"]
    end
    
    subgraph "Usage & Build"
        EndUser["pip install onnx"]
        DevSetup["pip install -e .[dev] / Pixi tasks"]
        CI["CI Workflows & Releases"]
    end
    
    PyProj --> EndUser
    ReqTxt --> PyProj
    DevReq --> DevSetup
    LintReq --> DevSetup
    PixiCfg --> DevSetup
    SBOM --> CI
    
    Dependabot --> ReqTxt
    Dependabot --> DevReq
    Renovate --> PixiCfg
    Renovate --> SBOM
```

Sources: [pyproject.toml](), [pixi.toml](), [renovate.json5](), [.github/dependabot.yml](), [sbom.cdx.json]()

## Runtime Dependencies

Runtime dependencies are specified in `pyproject.toml` and `requirements.txt`, requiring Python `>=3.11` [pyproject.toml:22]().

### Dependency Specifications

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `numpy` | `>=1.26` | Array operations, tensor data handling [pyproject.toml:24]() |
| `protobuf` | `>=6.31.1` | Protocol buffer serialization [pyproject.toml:25]() |
| `typing_extensions` | `>=4.7.1` | Backported typing features [pyproject.toml:26]() |
| `ml_dtypes` | `>=0.5.4` | Extended dtypes (bfloat16, float8) [pyproject.toml:27]() |

### Version Pinning Strategy and Dependabot Exclusions

The project uses minimum version constraints (`>=`) for standard runtime packages to ensure broad compatibility. However, critical core packages are explicitly excluded from automatic Dependabot updates to prevent breaking parser/serialization changes [.github/dependabot.yml:18-23]():
- `numpy`
- `protobuf`
- `typing_extensions`
- `ml_dtypes`

Sources: [pyproject.toml:23-28](), [.github/dependabot.yml:18-23]()

## Development and Linting Dependencies

### Development Dependencies

Development dependencies are defined in `requirements-dev.txt` and include testing and build frameworks.

```mermaid
graph LR
    subgraph "Development Stack"
        Build["build"]
        Numpy["numpy>=1.26"]
        Protobuf["protobuf>=6.33.1"]
        Pytest["pytest"]
        PytestCov["pytest-cov"]
        PytestXdist["pytest-xdist"]
        Lintrunner["lintrunner>=0.13.1"]
        LintAdapters["lintrunner-adapters>=0.14.1"]
        Pillow["Pillow>=12.2.0"]
    end
    Build --> Pytest
    Lintrunner --> LintAdapters
```

Sources: [requirements-dev.txt:1-12]()

### Linting Dependencies

Code quality tools are pinned to exact versions in `requirements-lintrunner.txt` to guarantee identical check results across developer machines and CI pipelines.

| Tool | Version Pin | Purpose |
|------|-------------|---------|
| `lintrunner-adapters` | `>=0.14.1` | Adapter framework integration [requirements-lintrunner.txt:2]() |
| `ruff` | `==0.16.8` | Fast Python linter and formatter [requirements-lintrunner.txt:4]() |
| `mypy` | `==2.3.1` | Static type checker [requirements-lintrunner.txt:6]() |
| `types-protobuf` | `==6.32.1.20260221` | Type stubs for protocol buffers [requirements-lintrunner.txt:7]() |
| `clang-format` | `==23.1.1` | C++ code formatter [requirements-lintrunner.txt:9]() |
| `editorconfig-checker` | `==3.11.1` | Whitespace and line ending checks [requirements-lintrunner.txt:11]() |

Sources: [requirements-lintrunner.txt:1-11](), [.lintrunner.toml:37-221]()

## Project Configuration in pyproject.toml and Pixi

The project uses `pyproject.toml` with `scikit-build-core` as the build backend [pyproject.toml:5-7]() and supports `pixi` for conda-based cross-platform environment management [pixi.toml:5-10]().

### Build System Requirements
```toml
[build-system]
requires = ["scikit-build-core>=0.11", "protobuf==6.31.1"]
build-backend = "scikit_build_core.build"
```
[pyproject.toml:5-7]()

### Pixi Workspace Configuration
`pixi.toml` manages environments for platforms `osx-arm64`, `linux-64`, `linux-aarch64`, and `win-64` [pixi.toml:5-10](). It defines feature sets for development, linting (`lint`, `lintrunner`, `clang-tools`), documentation (`docs`), link checking (`link-checker`), license compliance (`reuse`), and downstream ONNX Runtime integration tests (`ort`) [pixi.toml:11-202]().

Sources: [pyproject.toml:1-94](), [pixi.toml:1-202]()

## Software Bill of Materials (SBOM)

ONNX embeds a CycloneDX SBOM (`sbom.cdx.json`) conforming to spec version `1.7` [sbom.cdx.json:1-5]() in generated distributions [docs/CIPipelines.md:59]().

```mermaid
graph TB
    subgraph "sbom.cdx.json"
        Root["onnx library (purl: pkg:pypi/onnx)"]
        Abseil["abseil-cpp (v20250127.0)"]
        Protobuf["protobuf (v31.1)"]
        ProtocBinaries["protoc binaries<br/>(linux, osx, win)"]
        Nanobind["nanobind (v2.15.0)"]
    end
    Root --> Abseil
    Root --> Protobuf
    Root --> ProtocBinaries
    Root --> Nanobind
```

Sources: [sbom.cdx.json:1-151](), [docs/CIPipelines.md:59]()

## Automated Dependency Updates: Dependabot and Renovate

The repository divides maintenance duties between **Dependabot** and **Renovate**:
- **Dependabot** (`.github/dependabot.yml`): Handles standard `pip` ecosystem updates (monthly, with a 7-day cooldown and ignored core packages) and GitHub Actions workflow updates [.github/dependabot.yml:10-40]().
- **Renovate** (`renovate.json5`): Manages specialized dependencies not handled by Dependabot, including manylinux Docker images, `nanobind` versions inside `sbom.cdx.json`, `googletest` release tarballs in CMake files, and monthly `pixi.lock` maintenance [renovate.json5:11-104]().

```mermaid
graph TB
    subgraph "Automation Tools"
        Dep[".github/dependabot.yml<br/>pip ecosystem + github-actions"]
        Ren["renovate.json5<br/>pixi.lock, manylinux, nanobind, googletest"]
    end
    subgraph "Target Files"
        ReqFiles["requirements.txt<br/>requirements-dev.txt"]
        Workflows[".github/workflows/*.yml"]
        PixiLock["pixi.lock"]
        SBOMFile["sbom.cdx.json"]
        GTestCMake["cmake/external/googletest.cmake"]
    end
    Dep --> ReqFiles
    Dep --> Workflows
    Ren --> PixiLock
    Ren --> SBOMFile
    Ren --> GTestCMake
```

Sources: [.github/dependabot.yml:1-40](), [renovate.json5:1-105]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/preview_source_dist_test.yml](.github/workflows/preview_source_dist_test.yml)
- [.github/workflows/release_linux_cibw.yml](.github/workflows/release_linux_cibw.yml)
- [.github/workflows/release_macos_cibw.yml](.github/workflows/release_macos_cibw.yml)
- [.github/workflows/release_pyodide_cibw.yml](.github/workflows/release_pyodide_cibw.yml)
- [.github/workflows/release_sdist.yml](.github/workflows/release_sdist.yml)
- [.github/workflows/release_windows_cibw.yml](.github/workflows/release_windows_cibw.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/win_no_exception_ci.yml](.github/workflows/win_no_exception_ci.yml)

</details>



This document provides a high-level overview of ONNX's continuous integration, automated testing, code quality enforcement, release orchestration, and security compliance workflows. The ONNX repository utilizes GitHub Actions to automate code validation, cross-platform wheel building, security scanning, and package publishing.

For information about the underlying build system (CMake configuration, protobuf code generation, Python extensions), see [Build System](#8). For details on the test execution framework, see [Testing ONNX Models and Backends](#7).

## Big Picture: CI/CD Architecture

The ONNX automation pipeline is structured into several interconnected workflows that handle everything from pull request validation to weekly previews and official PyPI releases.

```mermaid
graph TB
    PR["Pull Request / Push"] --> MainCI["Main CI Workflow<br/>.github/workflows/main.yml"]
    PR --> Lint["Lint & Style Check<br/>.github/workflows/lint.yml"]
    PR --> CodeQL["Security Analysis<br/>.github/workflows/codeql.yml"]
    
    MainBranch["Push to main / rel-* / Schedule"] --> Release["Release Orchestration<br/>.github/workflows/create_release.yml"]
    
    Release --> LinuxBuild["Linux Release<br/>.github/workflows/release_linux_cibw.yml"]
    Release --> WinBuild["Windows Release<br/>.github/workflows/release_windows_cibw.yml"]
    Release --> MacBuild["macOS Release<br/>.github/workflows/release_macos_cibw.yml"]
    Release --> PyodideBuild["Pyodide Build<br/>.github/workflows/release_pyodide_cibw.yml"]
    Release --> SdistBuild["Source Dist<br/>.github/workflows/release_sdist.yml"]
    
    LinuxBuild --> Attest["SLSA Provenance<br/>actions/attest-build-provenance"]
    WinBuild --> Attest
    MacBuild --> Attest
    
    Attest --> Publish["PyPI / TestPyPI Publishing"]
```

**Sources**: [.github/workflows/main.yml:1-35](), [.github/workflows/lint.yml:5-22](), [.github/workflows/codeql.yml:1-17](), [.github/workflows/create_release.yml:5-60]()

---

## 9.1 Continuous Integration Workflows

The continuous integration pipeline validates every pull request and push across a comprehensive test matrix covering multiple operating systems, architectures, and Python versions (including free-threaded variants and release candidates). Workflows such as `.github/workflows/main.yml` execute test suites, build debug configurations with sanitizers, and verify static code expectations.

For detailed documentation on the main CI workflow, the test matrix (OS/Python/Architecture), pixi builds, downstream ONNX Runtime compatibility checks, and platform-specific testing configurations, see [Continuous Integration Workflows](#9.1).

**Sources**: [.github/workflows/main.yml:33-131](), [.github/workflows/win_no_exception_ci.yml:20-81]()

---

## 9.2 Release Orchestration and PyPI Publishing

Release orchestration manages the complex task of compiling binary wheels across diverse target environments (`cibuildwheel`), generating source distributions, building WebAssembly/Pyodide packages, producing SLSA build provenance attestations, and safely publishing to PyPI or TestPyPI via OpenSSF OIDC trusted publishers.

For detailed documentation on release workflows (`.github/workflows/create_release.yml`, `.github/workflows/release_linux_cibw.yml`, etc.), platform wheel compilation, artifact management, build provenance attestation, and publishing pipelines, see [Release Orchestration and PyPI Publishing](#9.2).

**Sources**: [.github/workflows/create_release.yml:70-151](), [.github/workflows/release_linux_cibw.yml:24-118](), [.github/workflows/release_sdist.yml:23-66]()

---

## 9.3 Code Quality and Linting Infrastructure

To maintain high code standards, the repository uses strict static analysis and formatting checks. The linting infrastructure runs tools such as `lintrunner`, `ruff`, `mypy`, `clang-format`, and `clang-tidy`, alongside custom repository scripts that verify auto-generated protocol buffer files, documentation, and operator code coverage.

For detailed documentation on `lintrunner` integration, style enforcement, pre-commit hooks, and custom tools under `tools/` and `onnx/defs/gen_doc.py`, see [Code Quality and Linting Infrastructure](#9.3).

**Sources**: [.github/workflows/lint.yml:38-118]()

---

## 9.4 Security and Compliance Automation

Security and compliance are continuously verified through automated scanning tools. This includes GitHub CodeQL code scanning for C++ and Python, OpenSSF Scorecard supply-chain security evaluation, CycloneDX Software Bill of Materials (SBOM) validation, and dependency reviews.

For detailed documentation on CodeQL analysis (`.github/workflows/codeql.yml`), OpenSSF Scorecard (`.github/workflows/scorecard.yml`), REUSE compliance, vulnerability scanning, and fuzzing workflows, see [Security and Compliance Automation](#9.4).

**Sources**: [.github/workflows/codeql.yml:26-88](), [.github/workflows/scorecard.yml:15-48](), [.github/workflows/lint.yml:23-37]()

---

# Page: Continuous Integration Workflows

# Continuous Integration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_urls.yml](.github/workflows/check_urls.yml)
- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dco_merge_group.yml](.github/workflows/dco_merge_group.yml)
- [.github/workflows/downstream_onnxruntime.yml](.github/workflows/downstream_onnxruntime.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pixi_build.yml](.github/workflows/pixi_build.yml)
- [.github/workflows/release_sdist.yml](.github/workflows/release_sdist.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/win_no_exception_ci.yml](.github/workflows/win_no_exception_ci.yml)

</details>



This document describes the GitHub Actions-based continuous integration system that validates, tests, and builds the ONNX project. The CI workflows ensure code quality, security, and correctness across multiple platforms, Python versions, architectures, and build configurations.

For release orchestration and PyPI publishing workflows, see [Release Orchestration and PyPI Publishing](#9.2). For code quality tooling details, see [Code Quality and Linting Infrastructure](#9.3). For security scanning specifics, see [Security and Compliance Automation](#9.4).

## Workflow Architecture Overview

The CI system consists of specialized workflows triggered by pushes, pull requests, merge groups, schedules, and manual dispatches [.github/workflows/main.yml:15-24](), [.github/workflows/pixi_build.yml:7-12](), [.github/workflows/downstream_onnxruntime.yml:9-18](). 

### Workflow Inventory

```mermaid
graph TB
    subgraph "Core & Matrix Workflows"
        MainCI["main.yml<br/>Primary CI Pipeline<br/>Multi-platform matrix"]
        PixiCI["pixi_build.yml<br/>Pixi Environments<br/>gtest/pytest across OS"]
    end
    
    subgraph "Integration & Specialized Workflows"
        ORT["downstream_onnxruntime.yml<br/>ORT Integration Check<br/>Weekly & labeled PRs"]
        NoExcept["win_no_exception_ci.yml<br/>Windows Exception-Free<br/>Selective schema loading"]
        ClangTidy["clang-tidy.yml<br/>C++ Static Analysis<br/>pixi clang-tools"]
        Lint["lint.yml<br/>Code Quality & SBOM<br/>lintrunner & check-jsonschema"]
    end
    
    subgraph "Security & Release"
        CodeQL["codeql.yml<br/>Security Scanning<br/>C++/Python/Actions"]
        Scorecard["scorecard.yml<br/>OpenSSF Scorecard<br/>Supply chain security"]
        Sdist["release_sdist.yml<br/>Source Distribution<br/>tarball generation"]
    end
    
    MainCI --> ORT
    PixiCI --> MainCI
    Lint --> MainCI
    
    style MainCI fill:#f9f9f9,stroke:#333,stroke-width:3px
    style PixiCI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ORT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/main.yml:1-317](), [.github/workflows/pixi_build.yml:1-124](), [.github/workflows/downstream_onnxruntime.yml:1-85](), [.github/workflows/clang-tidy.yml:1-40](), [.github/workflows/win_no_exception_ci.yml:1-81](), [.github/workflows/lint.yml:1-118]()

---

## Main CI Workflow (`main.yml`) and Test Matrix

The primary continuous integration workflow defined in [.github/workflows/main.yml]() validates code changes across operating systems, Python versions (including free-threaded variants), protobuf source types, and compilation flags.

### Test Matrix and Configuration

The `test` job runs across a matrix of operating systems and Python versions, with specialized include entries covering external protobuf, clang-cl, sanitizers, and thread sanitization (TSAN) [.github/workflows/main.yml:33-131]().

| Dimension | Supported Values / Configurations |
|-----------|----------------------------------|
| **Operating Systems** | `ubuntu-24.04`, `windows-latest`, `macos-latest`, `windows-2022` [.github/workflows/main.yml:38,96]() |
| **Python Versions** | `3.11`, `3.14`, `3.14t`, `3.15`, `3.15t` (free-threaded) [.github/workflows/main.yml:44]() |
| **Protobuf Source** | `Internal` (FetchContent / `build_protobuf_unix.sh`) vs `External` (system/apt or custom install) [.github/workflows/main.yml:43,90,150-177]() |
| **Debug & Sanitizers** | Debug builds (`debug_build=1`) with AddressSanitizer (ASAN) or ThreadSanitizer (TSAN) on free-threaded Python (`3.14t`) [.github/workflows/main.yml:7-13,64-81]() |
| **Compilers** | MSVC, Clang, and `clang-cl` via `-T ClangCL` on Windows [.github/workflows/main.yml:57-62]() |

### Main CI Pipeline Flow

```mermaid
graph TD
    Trigger["Workflow Trigger<br/>push/PR/schedule"] --> Checkout["actions/checkout<br/>no persist-credentials"]
    Checkout --> SetupPython["setup-python<br/>Version matrix"]
    SetupPython --> ProtoCheck{"Protobuf Type?"}
    
    ProtoCheck -->|External Linux| AptProto["apt-get install<br/>libprotobuf-dev protobuf-compiler"]
    ProtoCheck -->|External Mac/Win| ScriptProto["build_protobuf_unix.sh<br/>build_protobuf_win.ps1"]
    ProtoCheck -->|Internal| BuildONNX
    
    AptProto --> BuildONNX["Build & Install ONNX<br/>pip install -e ."]
    ScriptProto --> BuildONNX
    
    BuildONNX --> TestExec["Run Pytest & Gtests<br/>--cov=onnx --cov-report=xml<br/>onnx_gtests"]
    TestExec --> UploadCov["Upload to Codecov<br/>codecov-action"]
```

Sources: [.github/workflows/main.yml:132-235]()

---

## Pixi Builds and Environment Testing (`pixi_build.yml`)

In addition to standard pip-based workflows, ONNX utilizes `pixi` for robust dependency management and cross-platform environment isolation [.github/workflows/pixi_build.yml:1-124]().

### Pixi Workflow Jobs

1. **`pre-commit-hooks`**: Runs installation and linting checks on `ubuntu-24.04-arm` and `windows-2022` using pixi environments `default` and `reuse` [.github/workflows/pixi_build.yml:21-44]().
2. **`xcode-build`**: Guards against regressions in CMake's Xcode generator on `macos-latest` (crucial for downstream consumers like ONNX Runtime building iOS/macOS frameworks) [.github/workflows/pixi_build.yml:45-66]().
3. **`install-and-test`**: Executes installations, `pip check`, C++ gtests (`pixi run -e <env> gtest`), and Python pytest suites (`pixi run -e <env> pytest`) across multiple environments (`default` and `oldies`) on diverse runners (`ubuntu-24.04-arm`, `ubuntu-latest`, `macos-latest`, `windows-2022`) [.github/workflows/pixi_build.yml:67-102]().

```mermaid
graph TB
    PixiTrigger["Pixi CI Trigger<br/>push/PR"] --> PreCommit["pre-commit-hooks job<br/>ubuntu-24.04-arm, windows-2022<br/>default & reuse envs"]
    PixiTrigger --> XcodeBuild["xcode-build job<br/>macos-latest<br/>Xcode generator regression test"]
    PixiTrigger --> InstallTest["install-and-test job<br/>default & oldies environments<br/>gtests & pytest execution"]
    
    InstallTest --> IssueCheck{Failure on main?}
    IssueCheck -->|Yes| CreateIssue["github-script API<br/>Create/update GitHub Issue<br/>Label: [bot] pixi CI"]
```

Sources: [.github/workflows/pixi_build.yml:21-124]()

---

## Downstream Integration Checks (`downstream_onnxruntime.yml`)

To verify that ONNX changes do not break major downstream consumers, the CI runs weekly integration checks and on-demand PR checks against Microsoft ONNX Runtime (`microsoft/onnxruntime`) [.github/workflows/downstream_onnxruntime.yml:1-85]().

### Integration Workflow Execution

```mermaid
graph LR
    Trigger["Weekly Schedule /<br/>Labeled PR ('run onnxruntime CI')"] --> CheckoutBoth["Checkout this ONNX branch<br/>Checkout microsoft/onnxruntime main"]
    CheckoutBoth --> SetupPixi["Setup pixi with ort environment<br/>manifest-path: onnx/pixi.toml"]
    SetupPixi --> BuildORT["pixi run -e ort build-onnxruntime<br/>Build ORT against local ONNX"]
    BuildORT --> TestORT["pixi run -e ort test-onnxruntime<br/>Run integration test suite"]
    TestORT --> FailureCheck{Failure on main?}
    FailureCheck -->|Yes| BotIssue["Create GitHub Issue<br/>Label: [bot] onnxruntime integration test"]
```

Sources: [.github/workflows/downstream_onnxruntime.yml:27-85]()

---

## Platform-Specific and Specialized Testing

### Windows Exception-Free CI (`win_no_exception_ci.yml`)
Validates building and testing ONNX binaries on `windows-2022` with C++ exceptions disabled (`ONNX_DISABLE_EXCEPTIONS=ON`) and tests selective schema loading via non-static registration (`ONNX_DISABLE_STATIC_REGISTRATION=ON`) [.github/workflows/win_no_exception_ci.yml:21-81]().

### C++ Static Analysis (`clang-tidy.yml`)
Runs `run-clang-tidy` on `ubuntu-24.04-arm` using pixi environments `default` and `clang-tools` to enforce strict C++ static code analysis [.github/workflows/clang-tidy.yml:21-40]().

### Linting and SBOM Validation (`lint.yml`)
Enforces formatting, style, and software bill of materials correctness:
- **`validate-sbom`**: Validates `sbom.cdx.json` against CycloneDX 1.7 schema and OpenVEX documents using `check-jsonschema` [.github/workflows/lint.yml:23-37]().
- **`enforce-style`**: Initializes `lintrunner`, executes linters across the repository, converts outputs to SARIF (`lintrunner_adapters to-sarif`), uploads results to GitHub Security, and verifies that auto-generated files (`gen_doc.py`, `gen_proto.py`, `stat_coverage.py`) are fully up-to-date [.github/workflows/lint.yml:38-118]().

Sources: [.github/workflows/win_no_exception_ci.yml:1-81](), [.github/workflows/clang-tidy.yml:1-40](), [.github/workflows/lint.yml:1-118]()

---

# Page: Release Orchestration and PyPI Publishing

# Release Orchestration and PyPI Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/preview_source_dist_test.yml](.github/workflows/preview_source_dist_test.yml)
- [.github/workflows/release_linux_cibw.yml](.github/workflows/release_linux_cibw.yml)
- [.github/workflows/release_macos_cibw.yml](.github/workflows/release_macos_cibw.yml)
- [.github/workflows/release_pyodide_cibw.yml](.github/workflows/release_pyodide_cibw.yml)
- [.github/workflows/release_windows_cibw.yml](.github/workflows/release_windows_cibw.yml)
- [README.md](README.md)
- [RELEASE-MANAGEMENT.md](RELEASE-MANAGEMENT.md)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/OnnxReleases.md](docs/OnnxReleases.md)
- [docs/Versioning.md](docs/Versioning.md)

</details>



## Purpose and Scope

This document describes the release orchestration system that builds, tests, and publishes ONNX packages to PyPI and TestPyPI. The release pipeline handles multi-platform wheel builds via `cibuildwheel` across Linux, Windows, macOS, and Pyodide, source distributions (`sdist`), security hardening, cryptographic checksum verification, SLSA provenance attestation, and controlled publishing using OpenID Connect (OIDC).

For details on the underlying build system, see [Build System](#8). For continuous integration workflows, see [Continuous Integration Workflows](#9.1).

## System Overview and Orchestration Architecture

The release orchestration is anchored by the GitHub Actions workflow `[.github/workflows/create_release.yml]()`. It triggers on weekly schedules, manual dispatches (`workflow_dispatch`), and branch pushes/pull requests. It coordinates parallel platform jobs, manages artifact collection, generates build provenance, and executes publishing gates.

```mermaid
graph TB
    Trigger["TriggerEvents<br/>[.github/workflows/create_release.yml:6-59]()"]
    Orchestrator["Orchestrator<br/>[.github/workflows/create_release.yml:68-100]()"]
    
    subgraph "PlatformWorkflows"
        Linux["call-linux<br/>[.github/workflows/release_linux_cibw.yml:1-126]()"]
        Win["call-win<br/>[.github/workflows/release_windows_cibw.yml:1-140]()"]
        Mac["call-mac<br/>[.github/workflows/release_macos_cibw.yml:1-122]()"]
        Pyodide["call-pyodide<br/>[.github/workflows/release_pyodide_cibw.yml:1-108]()"]
        Sdist["call-sdist<br/>[.github/workflows/create_release.yml:94-100]()"]
    end
    
    Attestation["attest_ci_build_artifacts<br/>[.github/workflows/create_release.yml:101-151]()"]
    PublishCheck["check_for_publish_release_build_to_pypi<br/>[.github/workflows/create_release.yml:152-184]()"]
    
    Trigger --> Orchestrator
    Orchestrator --> Linux
    Orchestrator --> Win
    Orchestrator --> Mac
    Orchestrator --> Pyodide
    Orchestrator --> Sdist
    
    Linux --> Attestation
    Win --> Attestation
    Mac --> Attestation
    Pyodide --> Attestation
    Sdist --> Attestation
    
    Attestation --> PublishCheck
```

**Sources:** [.github/workflows/create_release.yml:1-184](), [.github/workflows/release_linux_cibw.yml:1-126](), [.github/workflows/release_windows_cibw.yml:1-140](), [.github/workflows/release_macos_cibw.yml:1-122](), [.github/workflows/release_pyodide_cibw.yml:1-108]()

## Orchestration Workflow: create_release.yml

The `[.github/workflows/create_release.yml]()` file manages workflow inputs and orchestrates the dispatch of build jobs.

### Workflow Inputs and Build Modes

Manual dispatches (`workflow_dispatch`) accept configuration inputs determining preview vs. release behavior and publication targets:

```mermaid
graph LR
    WorkflowDispatch["workflow_dispatch<br/>[.github/workflows/create_release.yml:18-60]()"]
    
    Mode["build_mode<br/>release | preview"]
    PubPypi["publish_pypi_release<br/>yes | no"]
    PubTestPypi["publish_testpypi_release<br/>yes | no"]
    PubWeekly["publish_pypi_weekly<br/>yes | no"]
    
    WorkflowDispatch --> Mode
    WorkflowDispatch --> PubPypi
    WorkflowDispatch --> PubTestPypi
    WorkflowDispatch --> PubWeekly
```

**Sources:** [.github/workflows/create_release.yml:18-60]()

## Platform-Specific Build Workflows using cibuildwheel

Platform builds leverage `cibuildwheel` integrated with custom setup steps for fetching exact protobuf dependencies matching `sbom.cdx.json` [/.github/workflows/release_linux_cibw.yml:45-46]().

### Linux Releases

Linux wheels are built using `[.github/workflows/release_linux_cibw.yml]()`, targeting manylinux containers for x86_64 and aarch64 architectures across standard Python versions and free-threaded builds (`cp314t`, `cp315t`).

```mermaid
graph TB
    LinuxWorkflow["LinuxReleaseWorkflow<br/>[.github/workflows/release_linux_cibw.yml:5-37]()"]
    ReadSBOM["ReadProtobufVersion<br/>[.github/workflows/release_linux_cibw.yml:45-46]()"]
    PreviewCheck["SetPreviewVersion<br/>[.github/workflows/release_linux_cibw.yml:52-58]()"]
    ProtocDL["DownloadProtoc<br/>[.github/workflows/release_linux_cibw.yml:59-67]()"]
    VerifySha["VerifyProtocChecksum<br/>[.github/workflows/release_linux_cibw.yml:68-73]()"]
    Cibw["BuildWheels<br/>pypa/cibuildwheel<br/>[.github/workflows/release_linux_cibw.yml:99-113]()"]
    Validate["ValidateWheel<br/>abi3audit & check-wheel-contents<br/>[.github/workflows/release_linux_cibw.yml:119-126]()"]
    
    LinuxWorkflow --> ReadSBOM
    ReadSBOM --> PreviewCheck
    PreviewCheck --> ProtocDL
    ProtocDL --> VerifySha
    VerifySha --> Cibw
    Cibw --> Validate
```

**Sources:** [.github/workflows/release_linux_cibw.yml:1-126]()

### Windows Releases

Windows builds are defined in `[.github/workflows/release_windows_cibw.yml]()` covering `win_amd64`, `win32`, and `win_arm64` targets. Protobuf is compiled from source via CMake arguments referencing `sbom.cdx.json` [/.github/workflows/release_windows_cibw.yml:46-48]().

**Sources:** [.github/workflows/release_windows_cibw.yml:1-140]()

### macOS Releases

macOS Universal2 wheels are constructed via `[.github/workflows/release_macos_cibw.yml]()` on `macos-14` runners, setting `CMAKE_OSX_ARCHITECTURES="arm64;x86_64"` and hardening flags.

**Sources:** [.github/workflows/release_macos_cibw.yml:1-122]()

### Pyodide Builds

WebAssembly (WASM) packaging is handled by `[.github/workflows/release_pyodide_cibw.yml]()`, configuring `CIBW_PLATFORM: pyodide` and `-DONNX_PYODIDE_BUILD=ON` during CMake invocation.

**Sources:** [.github/workflows/release_pyodide_cibw.yml:1-108]()

## Artifact Management and SLSA Provenance Attestation

Once all platform builders complete, the `attest_ci_build_artifacts` job in `[.github/workflows/create_release.yml:101-151]()` downloads all wheel and source distribution artifacts and generates SLSA (Supply-chain Levels for Software Artifacts) build provenance attestations using `actions/attest-build-provenance`.

```mermaid
graph TB
    DownloadWheels["DownloadWheels<br/>actions/download-artifact<br/>[.github/workflows/create_release.yml:126-130]()"]
    DownloadSdist["DownloadSdist<br/>actions/download-artifact<br/>[.github/workflows/create_release.yml:132-136]()"]
    GenerateAttestation["GenerateSLSAProvenance<br/>actions/attest-build-provenance<br/>[.github/workflows/create_release.yml:138-144]()"]
    UploadBundle["UploadAttestationBundle<br/>actions/upload-artifact<br/>[.github/workflows/create_release.yml:145-151]()"]
    
    DownloadWheels --> GenerateAttestation
    DownloadSdist --> GenerateAttestation
    GenerateAttestation --> UploadBundle
```

**Sources:** [.github/workflows/create_release.yml:101-151]()

## Build Modes, Package Naming, and Version Validation

The build system inspects `VERSION_NUMBER` [VERSION_NUMBER:1-1]() and `pyproject.toml` to control distribution metadata:

- **Release Mode**: Produces official `onnx` packages with versions matching `VERSION_NUMBER` (e.g., `1.24.0` or release candidates like `1.24.0rc1`).
- **Preview / Weekly Mode**: Dynamically alters package name to `onnx-weekly` [/.github/workflows/release_linux_cibw.yml:52-58]() and appends development datestamps (`.devYYYYMMDD`) to `VERSION_NUMBER`.

Version validation jobs check that the branch name (`rel-X.Y`) strictly corresponds to the contents of `VERSION_NUMBER` before authorizing deployment to production PyPI [/.github/workflows/create_release.yml:175-184]().

**Sources:** [VERSION_NUMBER:1-1](), [.github/workflows/create_release.yml:152-184](), [.github/workflows/release_linux_cibw.yml:52-58]()

## Testing Strategy and ABI3 Verification

Prior to artifact upload, wheels undergo rigorous inspection and verification:

1. **Wheel Content Inspection**: `check-wheel-contents` validates package structure.
2. **ABI3 Compatibility Audit**: `abi3audit` ensures that Limited API wheels conform to C-API stable ABI requirements [/.github/workflows/release_linux_cibw.yml:119-126](), [/.github/workflows/release_macos_cibw.yml:115-122](), [/.github/workflows/release_windows_cibw.yml:133-140]().
3. **Smoke Testing**: Execution of test commands within `cibuildwheel` environments (e.g., Pyodide test command [/.github/workflows/release_pyodide_cibw.yml:92-93]()).

**Sources:** [.github/workflows/release_linux_cibw.yml:119-126](), [.github/workflows/release_macos_cibw.yml:115-122](), [.github/workflows/release_windows_cibw.yml:133-140](), [.github/workflows/release_pyodide_cibw.yml:92-93]()

## PyPI and TestPyPI Publishing

Publishing jobs leverage OIDC tokens (`id-token: write`) to securely publish to PyPI and TestPyPI without hardcoded credentials. Environments are isolated into `pypi-release`, `testpypi-release`, `pypi-weekly`, and `testpypi-weekly`.

**Sources:** [.github/workflows/create_release.yml:120-124]()

---

# Page: Code Quality and Linting Infrastructure

# Code Quality and Linting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.lintrunner.toml](.lintrunner.toml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSES/BSD-2-Clause.txt](LICENSES/BSD-2-Clause.txt)
- [NOTICE](NOTICE)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [docs/proposals/0002-NLP-in-ONNX-proposal.md](docs/proposals/0002-NLP-in-ONNX-proposal.md)
- [docs/proposals/0007-ShardingFormalism.md](docs/proposals/0007-ShardingFormalism.md)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)
- [tools/check_namespace.py](tools/check_namespace.py)
- [tools/check_notice.py](tools/check_notice.py)

</details>



## Purpose and Scope

This document describes the code quality and linting infrastructure for the ONNX repository. It covers the `lintrunner` orchestration system, individual linters (`ruff`, `mypy`, `clang-format`, `clang-tidy`), pre-commit hooks, and custom repository scripts (`tools/check_namespace.py`, `tools/check_notice.py`, `tools/pretty_clang_tidy.py`) [pixi.toml:57](), [.pre-commit-config.yaml:65-88](). For information about broader CI/CD workflows, see [Continuous Integration Workflows](#9.1).

Sources: [.lintrunner.toml:1-221](), [.pre-commit-config.yaml:1-111](), [pixi.toml:47-67]()

## Linting Infrastructure Overview

The ONNX repository uses `lintrunner` as a centralized orchestration tool managing multiple linters through a unified interface [__lintrunner.toml:1-12](). Additionally, `pre-commit` hooks are provided to mirror local checks with CI expectations [.pre-commit-config.yaml:1-111]().

```mermaid
graph TB
    Developer["Developer"]
    LintrunnerCLI["lintrunner"]
    PreCommit["pre-commit"]
    
    subgraph "Config Layer"
        LintConfig[".lintrunner.toml"]
        PyProject["pyproject.toml"]
        ReqLint["requirements-lintrunner.txt"]
    end
    
    subgraph "Adapters and Linters"
        Ruff["ruff==0.16.8"]
        Mypy["mypy==2.3.1"]
        ClangFormat["clang-format==23.1.1"]
        CustomTools["tools/check_namespace.py<br/>tools/check_notice.py"]
    end
    
    Developer --> LintrunnerCLI
    Developer --> PreCommit
    LintrunnerCLI --> LintConfig
    PreCommit --> PyProject
    LintConfig --> Ruff
    LintConfig --> Mypy
    LintConfig --> ClangFormat
    PreCommit --> CustomTools
    ReqLint --> Ruff
    ReqLint --> Mypy
```
Sources: [.lintrunner.toml:1-221](), [requirements-lintrunner.txt:1-11](), [.pre-commit-config.yaml:1-111]()

## Lintrunner Configuration and Orchestration

The lintrunner system is configured in `.lintrunner.toml`, which defines linters, file inclusion/exclusion patterns, and execution commands [.lintrunner.toml:37-221](). Dependencies are version-pinned in `requirements-lintrunner.txt`:

| Tool | Version | Purpose |
|------|---------|---------|
| `lintrunner-adapters` | `>=0.14.1` | Adapter framework |
| `ruff` | `==0.16.8` | Python linting and formatting |
| `mypy` | `==2.3.1` | Static type checking |
| `types-protobuf` | `==6.32.1.20260221` | Protobuf stubs for mypy |
| `clang-format` | `==23.1.1` | C++ formatting |
| `editorconfig-checker` | `==3.11.1` | Whitespace validation |

Sources: [requirements-lintrunner.txt:1-11](), [.lintrunner.toml:37-221]()

## Python Linting with Ruff

Ruff is configured in `pyproject.toml` to enforce code quality, style, and import organization across Python files and stubs [pyproject.toml:168-225](). It covers pycodestyle (`E`, `W`), Pyflakes (`F`), flake8 plugins (`B`, `C4`, `UP`, `SIM`, etc.), and modern NumPy rules (`NPY`) [pyproject.toml:172-211]().

Sources: [pyproject.toml:168-225](), [.lintrunner.toml:38-67]()

## Type Checking with MyPy

Static typing is enforced using `mypy` with strict settings configured in `pyproject.toml` [pyproject.toml:117-154](). Generated protocol buffer modules (`*_pb2.py`, etc.) are ignored to prevent stub mismatches [pyproject.toml:143-154]().

Sources: [pyproject.toml:117-154](), [.lintrunner.toml:68-100]()

## C++ Formatting and Static Analysis

C++ source files (`.cc`, `.h`) are formatted using `clang-format` via `lintrunner` and `pre-commit` [.lintrunner.toml:155-183](), [.pre-commit-config.yaml:56-62](). 

For static analysis with `clang-tidy`, ONNX provides `tools/pretty_clang_tidy.py` to wrap `run-clang-tidy` invocations cleanly with custom warning suppression and filtering [pixi.toml:47-67]().

Sources: [.lintrunner.toml:155-183](), [pixi.toml:47-67]()

## Custom Repository Tools

ONNX implements several custom validation tools in the `tools/` directory:

1. **Namespace Check (`tools/check_namespace.py`)**: Enforces that C++ code does not hardcode the `onnx` namespace directly, permitting dynamic namespacing for embedding libraries [.pre-commit-config.yaml:63-68]().
2. **Notice Check (`tools/check_notice.py`)**: Verifies that the repository `NOTICE` file correctly synchronizes with the SBOM metadata (`sbom.cdx.json`) [.pre-commit-config.yaml:86-92]().
3. **Pretty Clang-Tidy (`tools/pretty_clang_tidy.py`)**: Formats and structures output when executing `clang-tidy` checks [pixi.toml:47-67]().

Sources: [.pre-commit-config.yaml:63-92](), [pixi.toml:47-67]()

## Pre-Commit Integration

Developers can install pre-commit hooks via `prek` or standard `pre-commit` configured in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-111](), [pixi.toml:69-74](). Hooks automatically run Ruff, Mypy, Clang-Format, Typos, REUSE checks, and custom namespace/notice scripts before committing changes [.pre-commit-config.yaml:21-111]().

Sources: [.pre-commit-config.yaml:1-111](), [pixi.toml:69-74]()

## Running Linters Locally

Local execution can be performed via `lintrunner` or `pixi`:

```bash
# Initialize lintrunner dependencies
lintrunner init

# Run all linters against modified files
lintrunner

# Run all linters across the entire codebase
lintrunner --all-files

# Auto-fix fixable lint errors
lintrunner -a
```

Sources: [.lintrunner.toml:1-35](), [pixi.toml:72-80]()

---

# Page: Security and Compliance Automation

# Security and Compliance Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.vex/onnx.openvex.json](.vex/onnx.openvex.json)
- [REUSE.toml](REUSE.toml)
- [SECURITY.md](SECURITY.md)
- [docs/AssuranceCase.md](docs/AssuranceCase.md)
- [docs/ExternalDataSecurity.md](docs/ExternalDataSecurity.md)
- [docs/ReleaseVerification.md](docs/ReleaseVerification.md)
- [onnx/fuzz/README.md](onnx/fuzz/README.md)
- [onnx/fuzz/fuzz_compose.py](onnx/fuzz/fuzz_compose.py)
- [onnx/fuzz/fuzz_external_data.py](onnx/fuzz/fuzz_external_data.py)
- [onnx/fuzz/make_seed_corpus.py](onnx/fuzz/make_seed_corpus.py)

</details>



## Purpose and Scope

This document covers the automated security, compliance, validation, and fuzzing systems in the ONNX repository (`onnx/onnx`). These systems ensure code security, memory safety, license compliance, supply chain integrity, vulnerability management, and documentation quality through continuous monitoring and automated checks.

The scope includes:
- **Security Policy & Assurance Case**: Threat models, Common Weaknesses Mitigated, and SLSA Build Level 2 attestations (`SECURITY.md`, `docs/AssuranceCase.md`)
- **Static Analysis & CodeQL**: Semantic analysis and security linting (`.github/workflows/clang_tidy_review.yml`)
- **Supply Chain Security**: OpenSSF Scorecard, Dependabot, Dependency Review, and VEX statements (`.github/workflows/dependency-review.yml`, `.vex/onnx.openvex.json`)
- **License Compliance**: REUSE specification enforcement (`REUSE.toml`, `.github/workflows/reuse.yml`)
- **Fuzzing Infrastructure**: Atheris-based Python fuzz targets, seed generation, and CI regression checks (`onnx/fuzz/README.md`, `.github/workflows/fuzz.yml`, `onnx/fuzz/fuzz_external_data.py`, `onnx/fuzz/fuzz_compose.py`, `onnx/fuzz/make_seed_corpus.py`)
- **External Data Security**: 4-layer defense-in-depth model for file paths and attributes (`docs/ExternalDataSecurity.md`)
- **Documentation Validation**: Automated URL checking (`.github/workflows/check_urls.yml`)

Sources: `[SECURITY.md:1-83]()`, `[docs/AssuranceCase.md:1-115]()`

---

## Security Policy and Assurance Case

The ONNX project maintains a structured security policy (`SECURITY.md`) and a comprehensive security assurance case (`docs/AssuranceCase.md`) that supports its OpenSSF Best Practices Badge and SLSA Build Level 2 compliance.

### Threat Model and Secure Design Principles

The ONNX Core threat model (`docs/AssuranceCase.md`) focuses on three core vectors:
1. **Malicious model file**: Untrusted ONNX/protobuf bytes supplied for parsing, validation, shape inference, or version conversion. Memory safety while parsing and validating is in scope, while denial of service (resource exhaustion) from those utilities and the reference runtime executing untrusted models are out of scope.
2. **Supply chain**: Compromise of dependencies, build pipelines, or published wheels (`onnx` on PyPI). Wheel integrity and statically compiled components are in scope.
3. **External data references**: Malicious models referencing external tensor data via attacker-controlled file paths attempting traversal outside the model directory. Path normalization and containment are strictly enforced.

Following Saltzer & Schroeder principles, ONNX Core applies **Economy of Mechanism** (protobuf serialization, centralized validation in `onnx/checker.cc`), **Least Privilege**, and **Complete Mediation** (`docs/AssuranceCase.md:55-66`). Common weaknesses (CWE-787 out-of-bounds read/write, CWE-20 input validation, CWE-416 use-after-free, CWE-22 path traversal) are mitigated via modern C++, ASan/UBSan testing, and rigorous bounds checks (`docs/AssuranceCase.md:68-80`).

Sources: `[docs/AssuranceCase.md:31-80]()`, `[SECURITY.md:44-48]()`

---

## CodeQL Analysis and Clang-Tidy Security Split Workflow

CodeQL performs semantic code analysis to detect security vulnerabilities in C++ and Python code. In addition, `clang-tidy` runs under a strict security **split workflow pattern** for PRs originating from forks.

```mermaid
graph TB
    subgraph "ForkContext"
        PR["PullRequest from Fork"]
        ReviewWorkflow["clang_tidy_review.yml<br/>Runs static analysis"]
        Artifacts["Upload Analysis Artifacts"]
    end
    
    subgraph "BaseContext"
        WorkflowRun["workflow_run trigger"]
        PostWorkflow["clang_tidy_review_post.yml<br/>Posts review annotations"]
        Permissions["pull-requests: write"]
    end
    
    PR --> ReviewWorkflow
    ReviewWorkflow --> Artifacts
    Artifacts --> WorkflowRun
    WorkflowRun --> PostWorkflow
    PostWorkflow --> Permissions
    
    style PR fill:none,stroke:#000,stroke-width:1px
    style ReviewWorkflow fill:none,stroke:#000,stroke-width:1px
    style PostWorkflow fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Clang-Tidy Security Split Workflow Architecture*

Sources: `[.github/workflows/clang_tidy_review.yml:1-38]()`, `[.github/workflows/clang_tidy_review_post.yml:1-36]()`

---

## Supply Chain Security and Dependency Review

ONNX release artifacts (wheels and source distributions) meet **SLSA Build Level 2**, featuring signed provenance attestations generated by GitHub Actions and stored in GitHub's attestation store (`SECURITY.md:50-52`).

### Dependency Review Workflow

The dependency review workflow blocks pull requests that introduce vulnerable or non-compliant dependencies.

```mermaid
graph LR
    PR["pull_request event"] --> DepWorkflow["dependency-review.yml"]
    DepWorkflow --> Checkout["actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"]
    Checkout --> Action["actions/dependency-review-action@2f920dad77d7f4f2ea876b66287b896de40dda79"]
    Action --> Scan["Scan Dependency Tree for Vulnerabilities"]
    Scan --> Result{Vulnerable?}
    Result -->|Yes| Block["Block PR Merge"]
    Result -->|No| Pass["Allow Merge"]

    style PR fill:none,stroke:#000,stroke-width:1px
    style Action fill:none,stroke:#000,stroke-width:1px
    style Scan fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Dependency Review Automation Flow*

Sources: `[.github/workflows/dependency-review.yml:1-23]`, `[SECURITY.md:50-70]()`

---

## REUSE License Compliance

The REUSE specification ensures consistent copyright and license information across all repository files.

```mermaid
graph LR
    PR["Push or Pull Request"] --> REUSEWorkflow["reuse.yml"]
    REUSEWorkflow --> Checkout["Checkout Repository"]
    Checkout --> REUSEAction["fsfe/reuse-action"]
    REUSEAction --> Validate["Validate SPDX Headers & LICENSES/"]
    Validate --> Pass["✓ Compliant"]
    Validate --> Fail["✗ Non-Compliant (Block Merge)"]

    style PR fill:none,stroke:#000,stroke-width:1px
    style REUSEAction fill:none,stroke:#000,stroke-width:1px
    style Validate fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: REUSE License Validation Pipeline*

Sources: `[REUSE.toml:1-10]`, `[.github/workflows/reuse.yml:1-21]`

---

## Fuzzing Workflow and Harnesses

The repository includes a suite of Python-based `atheris` fuzz targets located under `onnx/fuzz/` that are continuously executed by Google's OSS-Fuzz infrastructure and validated via `.github/workflows/fuzz.yml` (`onnx/fuzz/README.md:1-10`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Fuzzing Concepts & CI"]
        Smoke["PR Smoke Test"]
        Nightly["Nightly Schedule"]
        OSS["OSS-Fuzz Continuous Campaign"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Checker["onnx/fuzz/fuzz_checker.py<br/>onnx.checker.check_model"]
        Loader["onnx/fuzz/fuzz_model_loader.py<br/>onnx.load_model_from_string"]
        Parser["onnx/fuzz/fuzz_parser.py<br/>onnx.parser.parse_model"]
        ShapeInf["onnx/fuzz/fuzz_shape_inference.py<br/>onnx.shape_inference.infer_shapes"]
        VersionConv["onnx/fuzz/fuzz_version_converter.py<br/>onnx.version_converter.convert_version"]
        Compose["onnx/fuzz/fuzz_compose.py<br/>onnx.compose.merge_models"]
        ExtData["onnx/fuzz/fuzz_external_data.py<br/>external_data_helper._open_external_data_fd"]
        SeedGen["onnx/fuzz/make_seed_corpus.py<br/>_make_model / _PARSER_SEEDS"]
    end

    Smoke --> Checker
    Smoke --> Loader
    Smoke --> Parser
    Smoke --> ShapeInf
    Smoke --> VersionConv
    Smoke --> Compose
    Smoke --> ExtData
    SeedGen --> Checker
    SeedGen --> Parser

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 4: Fuzzing Natural Language to Code Entity Mapping*

### Fuzz Harness Details

| Harness File | Target Function / Module | Input Strategy & Toggle Bytes |
|--------------|-------------------------|--------------------------------|
| `onnx/fuzz/fuzz_checker.py` | `checker.check_model` | Raw bytes → Protobuf parser |
| `onnx/fuzz/fuzz_compose.py` | `compose.merge_models` | Trailing toggle byte: `0x01` (prefix), `0x04` (structured builder vs raw length-prefixed), `0x08` (random io_map) (`onnx/fuzz/README.md:97-110`) |
| `onnx/fuzz/fuzz_external_data.py` | `external_data_helper`, `ModelContainer` | 6-byte header selecting operation/location, with disposable workspace filesystem sandbox and sentinel tracking (`onnx/fuzz/README.md:112-131`, `onnx/fuzz/fuzz_external_data.py:65-81`) |
| `onnx/fuzz/fuzz_model_loader.py` | `load_model_from_string` + `checker.check_model` | Raw bytes → Protobuf parser |
| `onnx/fuzz/fuzz_parser.py` | `parser.parse_model` | UTF-8 text (ONNX text format syntax) (`onnx/fuzz/README.md:18`) |
| `onnx/fuzz/fuzz_shape_inference.py` | `shape_inference.infer_shapes` | Toggle byte bits: `0x01` (`strict_mode`), `0x02` (`check_type`), `0x04` (structured model builder with If/Loop/Scan subgraphs) (`onnx/fuzz/README.md:83-96`) |
| `onnx/fuzz/fuzz_version_converter.py` | `version_converter.convert_version` | Raw bytes → Protobuf parser |
| `onnx/fuzz/make_seed_corpus.py` | `_make_model`, `_PARSER_SEEDS`, `_si_linear` | Seed zip generator for OSS-Fuzz (`onnx/fuzz/make_seed_corpus.py:16-183`) |

Sources: `[onnx/fuzz/README.md:1-139]`, `[.github/workflows/fuzz.yml:1-135]`, `[onnx/fuzz/fuzz_external_data.py:1-81]`, `[onnx/fuzz/fuzz_compose.py:1-138]`, `[onnx/fuzz/make_seed_corpus.py:1-76]`

---

## External Data Security and VEX

### 4-Layer Defense-in-Depth for External Data

When loading or saving external data files (`docs/ExternalDataSecurity.md:1-58`), ONNX enforces four defense layers:
1. **Canonical Path Containment**: `std::filesystem::weakly_canonical()` resolves paths and verifies containment in base directory (`docs/ExternalDataSecurity.md:24-28`).
2. **Symlink Detection**: `std::filesystem::is_symlink()` rejects final-component symlinks (`docs/ExternalDataSecurity.md:31-35`).
3. **Secure File Open with Post-Open Verification**: Platform-specific strategies (`openat2` on Linux 5.6+, `openat` with `O_RESOLVE_BENEATH` on FreeBSD/macOS, `open(O_NOFOLLOW)` POSIX fallback, and Windows `CreateFileW` with reparse point checks and inode comparisons) (`docs/ExternalDataSecurity.md:36-45`).
4. **Pre-Open Hardlink Count Check**: `std::filesystem::hard_link_count() > 1` rejects multi-hardlink files prior to opening (`docs/ExternalDataSecurity.md:49-54`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["External Data Security Model"]
        Threat["Malicious External Data Path<br/>(Symlink / Hardlink / Traversal)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Resolve["onnx/checker.cc<br/>resolve_external_data_location"]
        OpenExt["onnx/checker.cc<br/>open_external_data"]
        TensorLoad["onnx/external_data_helper.py<br/>load_external_data_for_tensor"]
        ModelCont["onnx/model_container.py<br/>ModelContainer._load_large_initializers"]
    end

    Threat --> Resolve
    Resolve --> OpenExt
    OpenExt --> TensorLoad
    OpenExt --> ModelCont

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 5: External Data Security Architecture Mapping*

### Vulnerability Exploitability eXchange (VEX)

Vulnerability scanners parsing OpenVEX input consume `.vex/onnx.openvex.json` to suppress false positive findings in dependencies (such as `protobuf`) where the vulnerable code path is unused by ONNX (`SECURITY.md:75-78`, `.vex/onnx.openvex.json:1-30`).

Sources: `[docs/ExternalDataSecurity.md:1-67]`, `[.vex/onnx.openvex.json:1-30]`, `[SECURITY.md:75-78]`

---

## Documentation and Link Validation

The URL checking workflow automatically validates all hyperlinks across repository code, documentation, and community folders (`.github/workflows/check_urls.yml:1-59`). It scans `.md`, `.py`, `.rst`, `.ipynb`, `.cc`, `.h`, and `.cpp` files with configured timeouts (2s for code/community, 10s for docs) and retry logic.

Sources: `[.github/workflows/check_urls.yml:1-59]`

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [docs/AddNewOp.md](docs/AddNewOp.md)
- [docs/DimensionDenotation.md](docs/DimensionDenotation.md)
- [docs/ManagingExperimentalOps.md](docs/ManagingExperimentalOps.md)
- [docs/MetadataProps.md](docs/MetadataProps.md)
- [docs/ShapeInference.md](docs/ShapeInference.md)
- [docs/TypeDenotation.md](docs/TypeDenotation.md)

</details>



This developer guide serves as a high-level entry point for contributors to the ONNX project, providing an overview of contribution workflows, operator creation processes, documentation generation, and automation guidelines. As an open standard format for machine learning models [CLAUDE.md:7-9](), ONNX requires deliberate and standardized contributions. 

For comprehensive, step-by-step instructions on defining new operators, see [Adding New Operators](#10.1). For details on generating operator reference documentation, see [Operator Documentation Generation](#10.2). For complete guidelines on the contribution process and development workflows, see [Contributing Guidelines and Development Workflow](#10.3). For information on automated contributor tooling and agent instructions, see [AI Agent Skills and Instructions](#10.4).

Sources: [CLAUDE.md:7-9](), [CONTRIBUTING.md:7-38]()

## Adding New Operators

Adding a new operator or updating an existing operator version involves defining its schema, implementing type and shape inference functions, writing reference implementations, and adding backend tests [docs/AddNewOp.md:36-60](). Operators must balance generality and implementation complexity, adhering to established framework semantics (such as NumPy) where applicable [docs/AddNewOp.md:51-60](). Contributors must modify specific C++ and Python source files, such as registering the schema under `onnx/defs/<domain>/defs.cc` and providing a reference implementation in `onnx/reference/ops/op_<lowercase_name>.py` [docs/AddNewOp.md:65-76]().

For detailed step-by-step instructions, schema definition rules, inference functions, and test requirements, see [Adding New Operators](#10.1).

**Diagram: Operator Addition and Implementation Architecture**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Prop["Operator Proposal & Model Motivation"]
        Spec["Framework Semantics & Design"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SchemaDef[""onnx/defs/<domain>/defs.cc"" -->|"Register via"| OpReg[""ONNX_OPERATOR_SET_SCHEMA""]
        InfFunc[""TypeAndShapeInferenceFunction"""]
        RefImpl[""onnx/reference/ops/op_<lowercase_name>.py"" -->|"Implements"| OpRun[""OpRun base class""]
        Tests[""onnx/backend/test/case/node/<lowercase_name>.py"""]
    end

    Prop --> SchemaDef
    Spec --> InfFunc
    SchemaDef --> RefImpl
    RefImpl --> Tests
```
Sources: [docs/AddNewOp.md:36-79](), [CONTRIBUTING.md:39-44]()

## Operator Documentation Generation

ONNX maintains synchronization between core C++ operator schemas and its markdown documentation through automated generation pipelines [CONTRIBUTING.md:119-136](). The build and documentation systems extract operator metadata, type constraints, attribute descriptions, and code examples directly from `OpSchema` definitions to produce comprehensive references like `docs/Operators.md` and `docs/Changelog.md` [CLAUDE.md:68-76](). Contributors must never edit these markdown files manually; instead, they update the underlying C++ sources and invoke the generation scripts [CLAUDE.md:68-76]().

For details on `gen_doc.py`, documentation update scripts, and automatic Markdown generation from schemas, see [Operator Documentation Generation](#10.2).

**Diagram: Documentation Generation Pipeline**
```mermaid
flowchart LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        Defs[""onnx/defs/""] -->|"OpSchema Registry"| GenDoc[""onnx/defs/gen_doc.py""]
        Snippets[""onnx/backend/test/""] -->|"Code Snippets"| GenDoc
    end

    subgraph OutputSpace ["Generated Documentation"]
        GenDoc --> OpMD[""docs/Operators.md""]
        GenDoc --> ChangeMD[""docs/Changelog.md""]
        GenDoc --> CovMD[""docs/TestCoverage.md""]
    end
```
Sources: [CONTRIBUTING.md:119-136](), [CLAUDE.md:68-76]()

## Contributing Guidelines and Development Workflow

Contributing code to ONNX involves following established community standards, code quality checks, and pull request workflows [CONTRIBUTING.md:50-81](). The project provides a reproducible development environment via the cross-platform [Pixi package manager](https://prefix.dev/) (`pixi.toml`), which manages editable package installations, C++ building, and test suite executions [INSTALL.md:39-60](), [CONTRIBUTING.md:54-81](). Code quality is strictly enforced using `lintrunner`, which orchestrates linters like `ruff`, `mypy`, and `clang-format` to ensure zero-error states prior to pull request submission [CLAUDE.md:51-60]().

For comprehensive details on the contribution process, PR templates, issue tracking, and testing requirements, see [Contributing Guidelines and Development Workflow](#10.3).

**Diagram: Development and Quality Assurance Workflow**
```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        PixiEnv[""pixi run install"""] --> Build[""Editable Build (.setuptools-cmake-build/)""]
        Build --> EditFiles["Modify C++ / Python Files"]
        EditFiles --> Lint[""lintrunner (ruff, mypy, clang-format)""]
        Lint --> Tests[""pixi run gtest & pixi run pytest""]
    end

    subgraph GitWorkflow ["Version Control"]
        Tests --> Commit["""git commit -s" (DCO Sign-off)"""]
        Commit --> PR["Submit Pull Request using .github/pull_request_template.md"]
    end
```
Sources: [INSTALL.md:39-60](), [CONTRIBUTING.md:54-81](), [CLAUDE.md:51-66]()

## AI Agent Skills and Instructions

To assist automated contributors and AI agents interacting with the codebase, ONNX provides specialized instruction files and task definitions under `.agents/skills`, `.claude/instructions`, `CLAUDE.md`, `AGENTS.md`, and GitHub Copilot configuration files [CLAUDE.md:1-12](), [AGENTS.md:1-12](). These configuration artifacts establish strict norms regarding vendor neutrality, backward compatibility preservation, commit message formatting (Conventional Commits), and step-by-step automated routines for tasks such as adding operators, shape inference functions, and function bodies [.github/copilot-instructions.md:1-18]().

For detailed documentation on agent capabilities, specific skill files, and automated task execution boundaries, see [AI Agent Skills and Instructions](#10.4).

**Diagram: AI Agent Guidance and Instruction Architecture**
```mermaid
flowchart TD
    subgraph InstructionFiles ["Instruction & Agent Spaces"]
        ClaudeMd[""CLAUDE.md""]
        AgentsMd[""AGENTS.md""]
        CopilotInst["".github/copilot-instructions.md""]
        AgentSkills["".agents/skills/ & .claude/instructions/"""]
    end

    subgraph AgentTasks ["Automated Execution"]
        InstructionFiles --> AddOp["Add Operator Task"]
        InstructionFiles --> ShapeInf["Add Shape Inference Task"]
        InstructionFiles --> FuncBody["Add Function Body Task"]
    end

    subgraph QualityGates ["Validation & PR Standards"]
        AddOp --> ConvCommit["Conventional Commits Title Format"]
        ShapeInf --> LintCheck[""lintrunner" Validation"]
        FuncBody --> DCO["DCO Sign-off & PR Template"]
    end
```
Sources: [CLAUDE.md:1-25](), [AGENTS.md:1-25](), [.github/copilot-instructions.md:1-18]()

---

# Page: Adding New Operators

# Adding New Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AddNewOp.md](docs/AddNewOp.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/DimensionDenotation.md](docs/DimensionDenotation.md)
- [docs/ManagingExperimentalOps.md](docs/ManagingExperimentalOps.md)
- [docs/MetadataProps.md](docs/MetadataProps.md)
- [docs/Operators.md](docs/Operators.md)
- [docs/ShapeInference.md](docs/ShapeInference.md)
- [docs/TestCoverage.md](docs/TestCoverage.md)
- [docs/TypeDenotation.md](docs/TypeDenotation.md)
- [onnx/defs/math/defs.cc](onnx/defs/math/defs.cc)
- [onnx/defs/math/old.cc](onnx/defs/math/old.cc)
- [onnx/defs/nn/defs.cc](onnx/defs/nn/defs.cc)
- [onnx/defs/nn/old.cc](onnx/defs/nn/old.cc)
- [onnx/defs/operator_sets.h](onnx/defs/operator_sets.h)
- [onnx/defs/tensor/defs.cc](onnx/defs/tensor/defs.cc)
- [onnx/defs/tensor/old.cc](onnx/defs/tensor/old.cc)

</details>



This document provides a comprehensive, step-by-step technical guide for defining and contributing new operators to the ONNX standard. It details schema definitions, type and shape inference functions, function bodies, reference implementations, test authoring, and versioning considerations.

Sources: [docs/AddNewOp.md:1-42]()

---

## 1. Development Workflow and Codebase Mapping

Adding a new operator requires touching several core areas of the ONNX repository, bridging the conceptual operator specification to concrete C++ schemas and Python test harnesses.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL1["Operator Proposal & Spec"] --> NL2["Mathematical Definition"]
    end

    subgraph "Code Entity Space"
        NL2 --> CE1["Schema Definition\nonnx/defs/<domain>/defs.cc"]
        CE1 --> CE2["Set Registration\nonnx/defs/operator_sets.h"]
        CE1 --> CE3["Shape Inference\nTypeAndShapeInferenceFunction"]
        CE1 --> CE4["Function Body\nSetContextDependentFunctionBodyBuilder"]
        
        CE1 --> CE5["Python Reference\nonnx/reference/ops/op_<name>.py"]
        CE1 --> CE6["Node Backend Tests\nonnx/backend/test/case/node/<name>.py"]
        CE1 --> CE7["Version Conversion Tests\ntests/python/version_converter/"]
    end

    style NL1 fill:none
    style CE1 fill:none
```
*Diagram 1: Bridging Natural Language Operator Proposals to Code Entity Space*

Sources: [docs/AddNewOp.md:43-79]()

---

## 2. Operator Schema Definition and Registration

Operators are formally specified using the `OpSchema` builder pattern inside domain-specific source files under `onnx/defs/`.

### Schema Structure and Components

An `OpSchema` encapsulates inputs, outputs, attributes, type constraints, and inference logic.

```cpp
ONNX_OPERATOR_SET_SCHEMA(
    Cast,
    28,
    OpSchema()
        .SetDoc(kDoc_Cast_ver24)
        .Attr(
            "to",
            "The data type to which the elements of the input tensor are cast.",
            AttributeProto::INT)
        .Input(0, "input", "Input tensor to be cast.", "T1", OpSchema::Single, true, 1, OpSchema::Differentiable)
        .Output(0, "output", "Output tensor.", "T2", OpSchema::Single, true, 1, OpSchema::Differentiable)
        .TypeConstraint("T1", OpSchema::all_non_complex_tensor_types_ir14(), "Constrain input types.")
        .TypeConstraint("T2", OpSchema::all_non_complex_tensor_types_ir14(), "Constrain output types.")
        .TypeAndShapeInferenceFunction([](InferenceContext& ctx) {
          propagateElemTypeFromAttributeToOutput(ctx, "to", 0);
          if (hasNInputShapes(ctx, 1)) {
            propagateShapeFromInputToOutput(ctx, 0, 0);
          }
        }));
```

Sources: [onnx/defs/tensor/defs.cc:22-75](), [onnx/defs/schema.h:147-303]()

### Domain Subdirectories

New operator schemas must be added to the appropriate domain folder under `onnx/defs/`:
- `onnx/defs/math/`: Arithmetic and math operators (`onnx/defs/math/defs.cc`)
- `onnx/defs/nn/`: Neural network layers (`onnx/defs/nn/defs.cc`)
- `onnx/defs/tensor/`: Tensor manipulation (`onnx/defs/tensor/defs.cc`)
- Other domains: `logical/`, `reduction/`, `rnn/`, `sequence/`, `image/`, `text/`, `quantization/`, `controlflow/`, `optional/`, `traditionalml/`, `training/`

Sources: [docs/AddNewOp.md:67-79]()

Sources for section: [onnx/defs/tensor/defs.cc:22-75](), [onnx/defs/schema.h:147-303](), [docs/AddNewOp.md:67-79]()

---

## 3. Type and Shape Inference Implementation

Shape inference allows ONNX graphs to propagate tensor ranks and dimensions statically at compile time using `InferenceContext`.

### Inference Control Flow and Context

```mermaid
flowchart TD
    subgraph "Inference Execution Space"
        IC["InferenceContext ctx"] --> CHK{"hasNInputShapes(ctx, 1)?"}
        CHK -- Yes --> PROP["propagateShapeFromInputToOutput(ctx, 0, 0)"]
        CHK -- No --> DYN["Treat as Dynamic / Unknown Shape"]
        PROP --> OUT["Update ctx.getOutputType(0)"]
    end

    style IC fill:none
    style OUT fill:none
```
*Diagram 2: Shape Inference Data Flow via InferenceContext*

### Implementing `TypeAndShapeInferenceFunction`

Type inference is normally handled automatically via shared type constraint variables (e.g., `"T"`). Explicit type inference via `propagateElemTypeFromInputToOutput` or attribute mapping is used when output types depend on attributes (like `Cast`) or heterogeneous variadic inputs.

```cpp
.TypeAndShapeInferenceFunction([](InferenceContext& ctx) {
  propagateElemTypeFromInputToOutput(ctx, 0, 0);
  if (hasNInputShapes(ctx, 2))
    bidirectionalBroadcastShapeInference(
        ctx.getInputType(0)->tensor_type().shape(),
        ctx.getInputType(1)->tensor_type().shape(),
        *ctx.getOutputType(0)->mutable_tensor_type()->mutable_shape());
})
```

Sources: [onnx/defs/math/defs.cc:90-97](), [docs/ShapeInference.md:74-120]()

### Partial Data Propagation

For operators that support constant folding or compile-time shape calculations, implement a `PartialDataPropagationFunction`:

```cpp
.PartialDataPropagationFunction([](DataPropagationContext& ctx) {
  PropagateShapeDataFromInputToOutput(ctx, 0);
})
```

Sources: [onnx/defs/tensor/defs.cc:73-75](), [onnx/defs/math/defs.cc:104-106]()

Sources for section: [onnx/defs/math/defs.cc:90-106](), [docs/ShapeInference.md:74-120]()

---

## 4. Function Bodies and Operator Composition

If an operator can be expressed in terms of more primitive ONNX operators, it should be defined as a **Function** rather than a primitive kernel. Functions can be static or context-dependent.

### Context-Dependent Function Builders

For operators whose expansion depends on input types or runtime attributes, use `SetContextDependentFunctionBodyBuilder`:

```cpp
.SetContextDependentFunctionBodyBuilder(
    [](const FunctionBodyBuildContext& ctx, const OpSchema& schema, FunctionProto& functionProto) -> bool {
      auto target_type = ctx.getInputType(1);
      if ((target_type == nullptr) || (!target_type->has_tensor_type())) {
        return false;
      }
      auto target_elt_type = target_type->tensor_type().elem_type();
      FunctionBuilder builder(functionProto);
      builder.Add(MakeString(
                      "output = Cast <to= ",
                      static_cast<int64_t>(target_elt_type),
                      ", saturate: int = @saturate> (input)")
                      .c_str());
      schema.BuildFunction(functionProto);
      return true;
    })
```

Sources: [onnx/defs/tensor/defs.cc:133-149](), [docs/AddNewOp.md:32-33]()

Sources for section: [onnx/defs/tensor/defs.cc:133-149](), [docs/AddNewOp.md:32-33]()

---

## 5. Reference Implementations and Testing

Every new operator requires a pure-Python reference implementation and node backend test cases to validate semantics.

### Reference Implementation Architecture

Reference implementations reside under `onnx/reference/ops/op_<lowercase_name>.py`. They execute operator logic using NumPy arrays to serve as the ground-truth evaluator.

```mermaid
flowchart TD
    subgraph "Reference Evaluation Space"
        REF["ReferenceEvaluator"] --> DISP["OpRun Subclass"]
        DISP --> NUMPY["NumPy Execution\nonnx/reference/ops/op_*.py"]
        NUMPY --> RES["Expected Tensors"]
    end

    subgraph "Test Execution Space"
        TEST["Node Test Case\nonnx/backend/test/case/node/*.py"] --> EXPR["expect(node, inputs, outputs)"]
        EXPR --> RUN["Backend Test Runner"]
    end

    style REF fill:none
    style TEST fill:none
```
*Diagram 3: Operator Reference Implementation and Testing Workflow*

Sources: [docs/AddNewOp.md:73-94](), [docs/TestCoverage.md:18-36]()

### Node Test Authoring

Create node test cases under `onnx/backend/test/case/node/<lowercase_name>.py`:

```python
node = onnx.helper.make_node(
    "Abs",
    inputs=["x"],
    outputs=["y"],
)
x = np.random.randn(3, 4, 5).astype(np.float32)
y = np.abs(x)

expect(node, inputs=[x], outputs=[y], name="test_abs")
```

Sources: [docs/TestCoverage.md:25-34]()

### Version Conversion Tests

Add automatic upgrade and downgrade test wrappers to ensure the version converter handles future opset modifications:
- Upgrade test: `tests/python/version_converter/automatic_upgrade_test.py`
- Downgrade test: `tests/python/version_converter/automatic_downgrade_test.py`

Sources: [docs/AddNewOp.md:92-94]()

Sources for section: [docs/AddNewOp.md:73-94](), [docs/TestCoverage.md:25-34]()

---

## 6. Checklist for Adding a New Operator

1. [ ] Propose the operator and confirm it cannot be composed as an existing function.
2. [ ] Define the `OpSchema` in `onnx/defs/<domain>/defs.cc`.
3. [ ] Register the schema class in `onnx/defs/operator_sets.h`.
4. [ ] Implement type and shape inference via `.TypeAndShapeInferenceFunction(...)`.
5. [ ] Provide a function body via `.SetContextDependentFunctionBodyBuilder(...)` if it is a composite operator.
6. [ ] Implement a pure-Python reference operator under `onnx/reference/ops/`.
7. [ ] Add node test cases under `onnx/backend/test/case/node/`.
8. [ ] Add version conversion regression tests.
9. [ ] Run documentation generation scripts to update markdown specs.

Sources: [docs/AddNewOp.md:36-99]()

---

# Page: Operator Documentation Generation

# Operator Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Changelog-ml.md](docs/Changelog-ml.md)
- [docs/Operators-ml.md](docs/Operators-ml.md)
- [docs/docsgen/Makefile](docs/docsgen/Makefile)
- [docs/docsgen/source/api/classes.md](docs/docsgen/source/api/classes.md)
- [docs/docsgen/source/api/external_data_helper.md](docs/docsgen/source/api/external_data_helper.md)
- [docs/docsgen/source/api/helper.md](docs/docsgen/source/api/helper.md)
- [docs/docsgen/source/api/numpy_helper.md](docs/docsgen/source/api/numpy_helper.md)
- [docs/docsgen/source/api/parser.md](docs/docsgen/source/api/parser.md)
- [docs/docsgen/source/api/reference.md](docs/docsgen/source/api/reference.md)
- [docs/docsgen/source/api/serialization.md](docs/docsgen/source/api/serialization.md)
- [docs/docsgen/source/api/shape_inference.md](docs/docsgen/source/api/shape_inference.md)
- [docs/docsgen/source/conf.py](docs/docsgen/source/conf.py)
- [docs/docsgen/source/extra/llms.txt](docs/docsgen/source/extra/llms.txt)
- [docs/docsgen/source/onnx_sphinx.py](docs/docsgen/source/onnx_sphinx.py)
- [docs/docsgen/source/technical/index.md](docs/docsgen/source/technical/index.md)
- [onnx/defs/gen_doc.py](onnx/defs/gen_doc.py)
- [onnx/defs/traditionalml/defs.cc](onnx/defs/traditionalml/defs.cc)
- [onnx/defs/traditionalml/old.cc](onnx/defs/traditionalml/old.cc)
- [tools/update_doc.bat](tools/update_doc.bat)
- [tools/update_doc.sh](tools/update_doc.sh)

</details>



This page documents the operator documentation generation system in ONNX, covering the `gen_doc.py` script, automated update helper scripts (`update_doc.sh`), the Sphinx-based documentation site generation via `onnx_sphinx.py`, and the automated Markdown generation pipeline from C++ operator schemas.

## Overview and Purpose

The ONNX operator documentation generation system bridges C++ operator schema definitions with human-readable documentation. Because operators are the core of ONNX, keeping documentation synchronized with code changes is critical. The pipeline extracts operator metadata, type constraints, attributes, inputs, outputs, and sample code directly from the codebase.

| Output File / Site | Purpose | Generation Source |
|--------------------|---------|-------------------|
| `docs/Operators.md` | Complete operator reference for `ai.onnx` domain | `onnx/defs/gen_doc.py` querying `OpSchemaRegistry` |
| `docs/Changelog.md` | Version history showing schema changes across opsets | `onnx/defs/gen_doc.py` processing historical schemas |
| `docs/Operators-ml.md` | ML operator reference for `ai.onnx.ml` domain | `onnx/defs/gen_doc.py` with `ONNX_ML=1` |
| Sphinx HTML Site | Rendered documentation with interactive tabs and code execution | `docs/docsgen/source/onnx_sphinx.py` and `conf.py` |

Sources: [docs/Operators-ml.md:1-6](), [onnx/defs/gen_doc.py:1-50](), [docs/docsgen/source/onnx_sphinx.py:1-40]()

## Documentation Generation Pipeline

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        CPP_DEFS["onnx/defs/tensor/defs.cc
        ONNX_OPERATOR_SET_SCHEMA"]
        REGISTRY["ONNX_NAMESPACE::OpSchemaRegistry
        Singleton storing OpSchema"]
        CPP2PY["onnx_cpp2py_export.cc
        nanobind bindings"]
    end

    subgraph "Generation Script Space"
        GEN_DOC["onnx/defs/gen_doc.py
        Main doc generator script"]
        SNIPPETS["onnx/backend/test/case/
        collect_snippets()"]
    end

    subgraph "Natural Language Space"
        OP_MD["docs/Operators.md
        Operator Schemas"]
        CHANGE_MD["docs/Changelog.md
        Operator Changelog"]
        SPHINX_SITE["docs/docsgen/
        Sphinx HTML Documentation"]
    end

    CPP_DEFS -->|"registers into"| REGISTRY
    REGISTRY -->|"exposed via"| CPP2PY
    CPP2PY -->|"queried by"| GEN_DOC
    SNIPPETS -->|"embedded in"| GEN_DOC
    GEN_DOC -->|"generates"| OP_MD
    GEN_DOC -->|"generates"| CHANGE_MD
    GEN_DOC -->|"renders via"| SPHINX_SITE
```

**Documentation Pipeline Architecture**: Bridges code entities (`OpSchemaRegistry`, `onnx_cpp2py_export.cc`, `gen_doc.py`) with natural language documentation (`Operators.md`, `Changelog.md`, and Sphinx HTML).

Sources: [onnx/defs/gen_doc.py:14-25](), [onnx/defs/tensor/defs.cc:102-120]()

## The gen_doc.py Script

The `onnx/defs/gen_doc.py` script serves as the primary generator for Markdown documentation files. It interacts with the Python bindings of the `OpSchemaRegistry` to collect all operator definitions.

### Key Functions and Data Flow

```mermaid
flowchart TB
    subgraph "Script Execution onnx/defs/gen_doc.py"
        GET_SCHEMAS["defs.get_all_schemas()"]
        GROUP["Group by domain & name
        defaultdict[str, defaultdict[str, list[OpSchema]]]"]
        LOOP["Iterate versions sorted by since_version"]
        FORMAT["display_schema(schema, versions, changelog)"]
    end

    subgraph "Format Helpers"
        ATTR_FMT["display_attr_type(attr_type)"]
        PARAM_FMT["generate_formal_parameter_tags(formal_parameter)"]
        VER_FMT["display_version_link(name, version, changelog)"]
    end

    GET_SCHEMAS --> GROUP
    GROUP --> LOOP
    LOOP --> FORMAT
    FORMAT --> ATTR_FMT
    FORMAT --> PARAM_FMT
    FORMAT --> VER_FMT
```

**Schema Formatting Flow**: The script retrieves schemas, groups them by domain and operator name, and delegates formatting to helper functions like `display_schema` and `display_attr_type`.

Sources: [onnx/defs/gen_doc.py:27-140]()

### Core Helper Functions in gen_doc.py

| Function Name | Location | Role |
|---------------|----------|------|
| `display_number(v: int)` | [onnx/defs/gen_doc.py:27-30]() | Renders operator arity or `&#8734;` for infinite max inputs/outputs. |
| `should_render_domain(domain: str, output: str)` | [onnx/defs/gen_doc.py:33-38]() | Filters domains (`ai.onnx.ml` vs default) based on target output. |
| `format_name_with_domain(domain: str, schema_name: str)` | [onnx/defs/gen_doc.py:40-43]() | Prefixes operator name with domain if non-empty. |
| `display_attr_type(v: OpSchema.AttrType)` | [onnx/defs/gen_doc.py:54-60]() | Converts `OpSchema.AttrType` enums into human-readable strings (e.g. `list of floats`). |
| `generate_formal_parameter_tags(formal_parameter)` | [onnx/defs/gen_doc.py:80-101]() | Appends tags like `optional`, `variadic`, `differentiable`. |
| `display_schema(...)` | [onnx/defs/gen_doc.py:103-197]() | Builds the complete Markdown section for a specific operator version. |

Sources: [onnx/defs/gen_doc.py:27-197]()

## Automated Documentation Updates with update_doc.sh

To ensure documentation remains in sync with code modifications, the repository provides the `tools/update_doc.sh` script (and its Windows counterpart `tools/update_doc.bat`).

```mermaid
flowchart TB
    subgraph "Execution Script tools/update_doc.sh"
        CHECK["Check python and root folder"]
        INSTALL["pip install -e . --no-build-isolation"]
        STAT["python onnx/backend/test/stat_coverage.py"]
        GEN["python onnx/defs/gen_doc.py"]
    end

    CHECK --> INSTALL
    INSTALL --> STAT
    STAT --> GEN
```

**Update Script Flow**: Recompiles the package in-place, updates test coverage statistics, and invokes `gen_doc.py` to refresh all operator documentation.

Sources: [tools/update_doc.sh:1-32]()

## Sphinx Documentation Site and onnx_sphinx.py

The Sphinx documentation site located under `docs/docsgen/` provides an advanced HTML rendering of the documentation. It uses a custom Sphinx extension `docs/docsgen/source/onnx_sphinx.py` and configuration `docs/docsgen/source/conf.py`.

### Sphinx Architecture and Code Mapping

```mermaid
flowchart TB
    subgraph "Sphinx Extension onnx_sphinx.py"
        OPS_TEMPLATE["_get_ops_template()
        Jinja2 template for operator pages"]
        MAIN_TEMPLATE["_get_main_template()
        Jinja2 template for index page"]
        DIFF_TEMPLATE["_get_diff_template()
        diff2html integration for op version changes"]
    end

    subgraph "Sphinx Configuration conf.py"
        CONF["conf.py
        Extensions: myst_parser, sphinx_copybutton, sphinx_tabs
        max_opset determination"]
    end

    subgraph "Sphinx Output"
        HTML["HTML Documentation Pages
        Structured with tabs and search"]
    end

    OPS_TEMPLATE --> HTML
    MAIN_TEMPLATE --> HTML
    DIFF_TEMPLATE --> HTML
    CONF --> HTML
```

**Sphinx Extension Architecture**: Illustrates how `onnx_sphinx.py` leverages Jinja2 templates (`_get_ops_template`, `_get_main_template`, `_get_diff_template`) and `conf.py` to build the documentation site.

Sources: [docs/docsgen/source/onnx_sphinx.py:44-237](), [docs/docsgen/source/conf.py:25-108]()

### Key Components of onnx_sphinx.py

- **`REPO_DOCS_EXCLUDE`**: Set of repository Markdown files excluded from direct Sphinx compilation to prevent duplication [docs/docsgen/source/onnx_sphinx.py:31-41]().
- **Jinja2 Templates**:
  - `_get_diff_template()`: Generates HTML/JS diff views using `diff2html` to compare operator schema version changes [docs/docsgen/source/onnx_sphinx.py:44-80]().
  - `_get_ops_template()`: Renders operator schemas into detailed reStructuredText/Markdown sections including version tables, type constraints, and Python examples [docs/docsgen/source/onnx_sphinx.py:83-193]().
  - `_get_main_template()`: Renders the primary operator index page with Sphinx tabs (`sphinx_tabs.tabs`) [docs/docsgen/source/onnx_sphinx.py:196-231]().

Sources: [docs/docsgen/source/onnx_sphinx.py:31-237]()

## Automatic Markdown Generation from Schemas

Operators defined in C++ using macros like `ONNX_OPERATOR_SET_SCHEMA` [onnx/defs/traditionalml/defs.cc:18-21]() or `ONNX_ML_OPERATOR_SET_SCHEMA` include documentation strings (e.g., `kDoc_ArrayFeatureExtractor_ver1`) [onnx/defs/traditionalml/defs.cc:22]() sourced from `onnx/defs/doc_strings.h`.

When `gen_doc.py` executes:
1. It queries `defs.get_all_schemas()` which retrieves instances of `OpSchema` registered via the C++ `OpSchemaRegistry`.
2. Attributes, inputs, outputs, and type constraints are inspected programmatically.
3. Code snippets are matched from `collect_snippets()` [onnx/defs/gen_doc.py:22]() to populate the **Examples** section in Markdown files.
4. Output files such as `docs/Operators.md` [docs/Operators-ml.md:1-5]() and `docs/Changelog.md` [docs/Changelog-ml.md:1-5]() are overwritten with freshly generated content.

Sources: [onnx/defs/gen_doc.py:14-25](), [onnx/defs/traditionalml/defs.cc:18-78]()

---

# Page: Contributing Guidelines and Development Workflow

# Contributing Guidelines and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/operator.md](.github/ISSUE_TEMPLATE/operator.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)

</details>



## Purpose and Scope

This document describes the development workflow, code quality standards, issue templates, pull request process, and testing requirements for ONNX contributors. It covers practical steps from setting up a development environment using [`pixi`](INSTALL.md)() or manual builds to submitting contributions that adhere to the repository's code conventions, linting rules, and auto-generation pipelines.

For information about adding new operators, see [Adding New Operators](#10.1). For operator documentation generation, see [Operator Documentation Generation](#10.2). For CI workflows, see [Continuous Integration Workflows](#9.1).

Sources: [CONTRIBUTING.md:1-53](), [CLAUDE.md:1-25]()

## Development Environment Setup

Contributors must configure their local environment with the required build tools, package managers, and linting suites before submitting code changes.

### Pixi-Based Development

The recommended, reproducible development environment relies on [`pixi`](INSTALL.md)() (a cross-platform package manager built on conda-forge). The [`pixi.toml`](INSTALL.md)() file defines standard development tasks.

```bash
# Compile and install the C++ extension and Python package in editable mode
pixi run install

# Install pre-commit hooks matching CI
pixi run pre-commit-install

# Run gtest and pytest suites
pixi run gtest
pixi run pytest
```

Sources: [INSTALL.md:39-60](), [CONTRIBUTING.md:54-82]()

### Manual Source Build

Without `pixi`, developers can build ONNX manually following `INSTALL.md`. Prerequisites include a C++17 compiler and Protocol Buffers (pinned to `v31.1` in [`sbom.cdx.json`](sbom.cdx.json) for C++ and `6.31.1` in [`pyproject.toml`](pyproject.toml) for Python).

```bash
# Uninstall existing versions
pip uninstall onnx

# Development install from source root
pip install -e . -v

# Build with C++ tests enabled
ONNX_BUILD_TESTS=1 pip install -e . -v
```

Sources: [INSTALL.md:62-100](), [CLAUDE.md:26-36]()

### Development Workflow and Code Entities

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DevSetup["Environment Setup & Pixi Tasks"]
        CodeChanges["Code Implementation & PR Submission"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PixiConfig["pixi.toml"]
        PyProj["pyproject.toml"]
        LintRunner["tools/lintrunner"]
        CIWorkflow[".github/workflows/lint.yml"]
        GenDoc["onnx/defs/gen_doc.py"]
        GenProto["onnx/gen_proto.py"]
    end

    DevSetup -->|"configures"| PixiConfig
    DevSetup -->|"pins versions"| PyProj
    CodeChanges -->|"runs linters via"| LintRunner
    CodeChanges -->|"validated by"| CIWorkflow
    CodeChanges -->|"updates schemas"| GenDoc
    CodeChanges -->|"updates protos"| GenProto
```

Diagram: Bridging Development Workflows to Code Entities

Sources: [INSTALL.md:39-48](), [CONTRIBUTING.md:54-81](), [.github/workflows/lint.yml:1-50]()

## Code Quality Standards and Linting Infrastructure

### Required Linting Tools

The project enforces strict style guidelines using `lintrunner` alongside several underlying quality checkers:

- [`lintrunner`](INSTALL.md)() (>=0.10.7): Orchestrates linters across the codebase.
- [`ruff`](pyproject.toml)() (0.14.3): Python linting and formatting targeting Python 3.10+.
- [`mypy`](pyproject.toml)() (1.18.2): Static type checking with strict flags (`strict_optional = true`, `check_untyped_defs = true`).
- [`clang-format`](INSTALL.md)() (21.1.2): C++ code formatting (120-character line length limit).
- [`editorconfig-checker`](INSTALL.md)() (3.4.1): Editor configuration validation.

Sources: [requirements-lintrunner.txt:1-11](), [pyproject.toml:61-175]()

### Lintrunner Execution

```bash
# Initialize lintrunner (first-time setup)
lintrunner init

# Run linters on changed files
lintrunner

# Run all linters across all files
lintrunner --all-files

# Auto-fix fixable issues
lintrunner -a
```

Sources: [CLAUDE.md:51-60](), [CONTRIBUTING.md:79]()

### Linting Orchestration Flow

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Developer["Developer Execution"]
        AutomatedCI["GitHub Actions Validation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Init["lintrunner init"]
        Run["lintrunner --all-files"]
        RuffCheck["onnx/defs/ruff (pyproject.toml)"]
        MypyCheck["onnx/shape_inference.py (mypy)"]
        ClangCheck["onnx/common/ (clang-format)"]
    end

    Developer -->|"executes"| Init
    Init -->|"runs"| Run
    Run --> RuffCheck
    Run --> MypyCheck
    Run --> ClangCheck
    AutomatedCI -->|".github/workflows/lint.yml"| Run
```

Diagram: Lintrunner Orchestration Flow and Code Entities

Sources: [.github/workflows/lint.yml:1-118](), [CLAUDE.md:51-60]()

## Code Conventions and Project Norms

Contributors must observe the following repository rules:

- **Code of Conduct**: All code, comments, commit messages, and PR descriptions must be professional and welcoming.
- **Vendor-Neutrality**: Do not favor specific frameworks, runtimes, or hardware.
- **Backward Compatibility**: Preserve backward compatibility across the spec, proto schemas, and public APIs.
- **Python Imports & Annotations**: All Python files require `from __future__ import annotations` and absolute imports from `onnx`.
- **Copyright Headers**: All files must start with `# Copyright (c) ONNX Project Contributors` and `# SPDX-License-Identifier: Apache-2.0`.
- **DCO Sign-Off**: Every commit must carry a Developer Certificate of Origin sign-off (`git commit -s`).

Sources: [CLAUDE.md:15-67]()

## Issue Templates and Pull Request Workflow

### Issue Templates

Issues should be filed using the dedicated templates provided under `.github/ISSUE_TEMPLATE/`:
- [`bug.md`](.github/ISSUE_TEMPLATE/bug.md): For reporting bugs, environment info, and reproduction steps.
- [`operator.md`](.github/ISSUE_TEMPLATE/operator.md): For proposing new operators, justification, and composition checks.
- [`question.md`](.github/ISSUE_TEMPLATE/question.md): For general usage questions and model opset queries.

Non-trivial security vulnerabilities must be reported privately via GitHub Security Advisories rather than public issues (see [`SECURITY.md`](CONTRIBUTING.md) policies).

Sources: [CONTRIBUTING.md:46-49](), [.github/ISSUE_TEMPLATE/bug.md:1-42](), [.github/ISSUE_TEMPLATE/operator.md:1-24](), [.github/ISSUE_TEMPLATE/question.md:1-24]()

### Pull Request Structure

Pull requests must follow the template structure defined in [`.github/pull_request_template.md`](.github/pull_request_template.md), providing motivation, context, linked issues, and an un-checked review acknowledgment checkbox.

For agent-authored PRs, titles must follow [Conventional Commits](https://www.conventionalcommits.org/) (`<type>(<scope>): <description>`), and at least one `topic:` or `module:` label must be attached as enforced by `check_pr_label.yml`.

Sources: [.github/pull_request_template.md:1-9](), [.github/copilot-instructions.md:1-27]()

## Auto-Generated Files Maintenance

Various files are auto-generated from sources of truth. CI verifies that these files remain up to date. Developers must run the appropriate regeneration scripts before submitting changes:

| Generated File | Source of Truth | Regeneration Script |
|---|---|---|
| [`docs/Operators.md`](CLAUDE.md), [`docs/Changelog.md`](CLAUDE.md) | Op schemas in `onnx/defs/` | `python onnx/defs/gen_doc.py` |
| [`onnx/*_pb2.py`](CLAUDE.md), [`onnx/*_pb.h`](CLAUDE.md) | [`onnx/onnx.in.proto`](CONTRIBUTING.md), [`onnx/onnx-ml.in.proto`](CLAUDE.md) | `python onnx/gen_proto.py` |
| [`docs/TestCoverage.md`](CLAUDE.md) | Backend test framework | `python onnx/backend/test/stat_coverage.py` |

To update operator docs and changelogs with traditional ML support enabled:
```pwsh
$env:ONNX_ML = "1"
pip install -e . -v
python onnx/defs/gen_doc.py
```

Sources: [CONTRIBUTING.md:115-150](), [CLAUDE.md:68-86]()

## Testing Requirements and Execution

All PRs must pass the test suites across platforms:
- **Python Tests**: Executed via [`pytest`](CLAUDE.md)() across `tests/` and `onnx/test/`.
- **C++ Google Tests**: Compiled via CMake with `ONNX_BUILD_TESTS=1` and executed via `onnx_gtests` / `onnx_gtests.exe`.
- **Backend Tests**: Validate operator reference implementations and shape inference rules.

```bash
# Run Python test suite
pytest

# Run C++ tests (Linux/macOS)
LD_LIBRARY_PATH=./.setuptools-cmake-build/ .setuptools-cmake-build/onnx_gtests

# Run C++ tests (Windows)
.setuptools-cmake-build\Release\onnx_gtests.exe
```

Sources: [INSTALL.md:49-60](), [CLAUDE.md:37-50]()

## Version Management

Release and version data are tracked across core files:
- [`VERSION_NUMBER`](INSTALL.md): Defines the target release version.
- [`onnx/common/version.h`](INSTALL.md): Defines `LAST_RELEASE_VERSION`.
- [`onnx/helper.py`](INSTALL.md): Contains `VERSION_TABLE` mapping release versions to IR versions and opset versions (`ai.onnx`, `ai.onnx.ml`, `ai.onnx.training`).

Sources: [INSTALL.md:68](), [onnx/common/version.h:1-15](), [onnx/helper.py:46-131]()

Sources: [CONTRIBUTING.md:1-150](), [INSTALL.md:1-100](), [CLAUDE.md:1-95]()

---

# Page: AI Agent Skills and Instructions

# AI Agent Skills and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-function-body/SKILL.md](.agents/skills/add-function-body/SKILL.md)
- [.agents/skills/add-op/SKILL.md](.agents/skills/add-op/SKILL.md)
- [.agents/skills/add-shape-inference/SKILL.md](.agents/skills/add-shape-inference/SKILL.md)
- [.agents/skills/onnxtxt/SKILL.md](.agents/skills/onnxtxt/SKILL.md)
- [.claude/instructions/add-function-body.md](.claude/instructions/add-function-body.md)
- [.claude/instructions/add-op.md](.claude/instructions/add-op.md)
- [.claude/instructions/add-shape-inference.md](.claude/instructions/add-shape-inference.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/onnx-defs.instructions.md](.github/instructions/onnx-defs.instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [docs/AddFunctionBody.md](docs/AddFunctionBody.md)

</details>



This page documents the auxiliary configuration files, repository instructions, IDE assistant wrappers, and modular agent skills (`.agents/skills/`, `.claude/instructions/`, `CLAUDE.md`, `AGENTS.md`, and `.github/copilot-instructions.md`) that guide automated contributors, AI coding agents, and human developers through complex repository tasks such as defining new operators (`add-op`), implementing static shape inference (`add-shape-inference`), and composing operators via decomposition rules (`add-function-body`).

---

## 1. Global Project Guidelines (`CLAUDE.md`, `AGENTS.md`, Copilot Instructions)

To maintain consistency across human and automated contributions, the ONNX repository establishes explicit operational rules at its root directory. These files serve as the primary entry points for both humans and AI agents before any code modification occurs.

- **`CLAUDE.md` and `AGENTS.md`**: These root-level documents define the project's core norms, build procedures, testing commands, linting protocols, and auto-generated file linkages `[CLAUDE.md:1-95]()`, `[AGENTS.md:1-96]`. They emphasize vendor-neutrality, backward compatibility, and strict adherence to the ONNX specification.
- **`.github/copilot-instructions.md`**: Provides specific prompt engineering guidelines for GitHub Copilot and automated agents, establishing standards for pull request titles using Conventional Commits (`<type>(<scope>): <description>`), mandatory PR label requirements (`[.github/copilot-instructions.md:1-27]()`), and pixi-based linter execution (`[.github/copilot-instructions.md:28-38]()`).

### Core Development Commands Defined in Guides

| Operation | Command | Description |
|---|---|---|
| Editable Install | `pixi run install` or `pip install -e . -v` [CLAUDE.md:29]() | Builds native C++ nanobind extensions and installs python package. |
| Test Suite | `pytest` / `pixi run pytest` [CLAUDE.md:33-40]() | Executes Python unit tests under `tests/`. |
| C++ Testing | `pixi run gtest` [INSTALL.md:52]() | Compiles and executes Google Test suites. |
| Linting | `lintrunner` or `pixi run lint` [CLAUDE.md:53-57](), [.github/copilot-instructions.md:33-38]() | Runs `ruff`, `mypy`, `clang-format`, and namespace checks. |
| Doc Generation | `python onnx/defs/gen_doc.py` [CONTRIBUTING.md:127]() | Automatically refreshes operator Markdown documentation. |

Sources: `[CLAUDE.md:1-95]()`, `[AGENTS.md:1-96]`, `[INSTALL.md:39-60]()`, `[CONTRIBUTING.md:115-136]()`, `[.github/copilot-instructions.md:1-38]()`

---

## 2. Agent Skill Architecture (`.agents/skills/`)

The `.agents/skills/` directory houses modular, task-specific skill definitions. Each skill resides in its own subdirectory containing a `SKILL.md` file with YAML frontmatter specifying its name and natural-language description, followed by procedural guidance, file location maps, common code patterns, and verification scripts `[ .agents/skills/add-op/SKILL.md:1-100]()`, `[ .agents/skills/add-shape-inference/SKILL.md:1-141]()`, `[ .agents/skills/add-function-body/SKILL.md:1-121]()`.

```
.agents/
└── skills/
    ├── add-op/
    │   └── SKILL.md
    ├── add-shape-inference/
    │   └── SKILL.md
    ├── add-function-body/
    │   └── SKILL.md
    └── onnxtxt/
        └── SKILL.md
```

### Skill Definition Structure
Every skill file defines:
1. **File Location Mapping**: Exact file paths where modifications must be applied (e.g., C++ operator schema definitions, test files, and adapter modules).
2. **Code Style Conventions**: Mandatory idioms, such as preferring named static helper functions over inline lambdas in schema macros to ensure debugger breakpoint reliability `[ .agents/skills/add-op/SKILL.md:61-77]()`.
3. **Post-Execution Validation**: Specific commands to regenerate documentation, run test suites, and execute lint checks `[ .agents/skills/add-op/SKILL.md:83-90]()`.

Sources: `[ .agents/skills/add-op/SKILL.md:1-100]()`, `[ .agents/skills/add-shape-inference/SKILL.md:1-141]()`, `[ .agents/skills/add-function-body/SKILL.md:1-121]()`

---

## 3. Natural Language Space to Code Entity Space Mapping

The following architectural diagrams bridge high-level agent tasks (Natural Language Space) directly to concrete code entities, files, and validation routines in the ONNX codebase (Code Entity Space).

Diagram 1: Operator Authoring and Shape Inference Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A1["Add New Operator Task"]
        A2["Add Type and Shape Inference Task"]
        A3["Add Operator Function Body Task"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B1["onnx/defs/<domain>/defs.cc"]
        B2["onnx/defs/operator_sets.h"]
        B3["onnx/defs/<domain>/old.cc"]
        B4["onnx/defs/shape_inference.h"]
        B5["tests/python/shape_inference_test.py"]
        B6["onnx/reference/ops/op_<name>.py"]
        B7["onnx/backend/test/case/node/<name>.py"]
    end

    A1 -->|Defines Schema| B1
    A1 -->|Registers Set| B2
    A1 -->|Archives Previous Version| B3
    A1 -->|Reference Impl| B6
    A1 -->|Node Test Case| B7

    A2 -->|Inference Function| B1
    A2 -->|Helper Utilities| B4
    A2 -->|Parameter Sweep Tests| B5

    A3 -->|Inline FunctionBody| B1
    A3 -->|Context Builder| B1
```

Sources: `[ .agents/skills/add-op/SKILL.md:8-22]()`, `[ .agents/skills/add-shape-inference/SKILL.md:8-15]()`, `[ .agents/skills/add-function-body/SKILL.md:8-15]()`

Diagram 2: Agent Guidance and Validation Pipeline

```mermaid
graph TD
    subgraph AgentGuidanceSpace ["Agent Guidance Files"]
        C1["CLAUDE.md"]
        C2["AGENTS.md"]
        C3[".github/copilot-instructions.md"]
        C4[".claude/instructions/"]
    end

    subgraph AutomationAndExecution ["Validation Pipeline"]
        D1["lintrunner"]
        D2["python onnx/defs/gen_doc.py"]
        D3["python onnx/backend/test/stat_coverage.py"]
        D4["pytest"]
        D5["onnx_gtests"]
    end

    C1 -->|Enforces Rules| D1
    C2 -->|Defines Build Specs| D4
    C3 -->|Validates PR Titles| D1
    C4 -->|Directs Workflows| D2
    D1 --> D4
    D2 --> D5
```

Sources: `[CLAUDE.md:1-95]()`, `[.github/copilot-instructions.md:1-38]()`, `[CONTRIBUTING.md:115-146]()`

---

## 4. Detailed Task Workflows

### 4.1. Adding or Updating Operators (`add-op`)
The `add-op` skill governs the creation of new operator definitions or updating existing operators to new opset versions `[ .agents/skills/add-op/SKILL.md:1-44]()`.
- **Schema Definition**: Registered via `ONNX_OPERATOR_SET_SCHEMA` macro in `onnx/defs/<domain>/defs.cc` `[ .agents/skills/add-op/SKILL.md:27-43]()`.
- **Versioning**: When updating an operator, the existing schema must be migrated to `old.cc` within the domain subdirectory *before* introducing the new version in `defs.cc` `[ .agents/skills/add-op/SKILL.md:45-52]()`.
- **Doc Regeneration**: After schema changes, documentation must be regenerated using `python onnx/defs/gen_doc.py` `[CONTRIBUTING.md:119-135]()`, `[ .agents/skills/add-op/SKILL.md:86]()`.

Sources: `[CONTRIBUTING.md:39-50, 119-136]()`, `[ .agents/skills/add-op/SKILL.md:1-100]()`

### 4.2. Shape and Type Inference (`add-shape-inference`)
The `add-shape-inference` skill standardizes how `InferenceContext` evaluates tensor dimensions and data types at compile time `[ .agents/skills/add-shape-inference/SKILL.md:1-52]()`.
- **Key Helper Functions**:
  - `propagateElemTypeFromInputToOutput(ctx, in, out)` `[ .agents/skills/add-shape-inference/SKILL.md:77]()`
  - `hasNInputShapes(ctx, n)` `[ .agents/skills/add-shape-inference/SKILL.md:80]()`
  - `bidirectionalBroadcastShapeInference(L, R, out)` `[ .agents/skills/add-shape-inference/SKILL.md:82]()`
- **Robustness Rules**: Always check `hasNInputShapes` before querying dimensions, verify `has_dim_value()` before accessing `dim_value()`, and leave unknown dimensions unset rather than throwing execution failures `[ .agents/skills/add-shape-inference/SKILL.md:126-133]()`.

Sources: `[ .agents/skills/add-shape-inference/SKILL.md:1-141]()`

### 4.3. Operator Decomposition via Function Bodies (`add-function-body`)
The `add-function-body` skill defines how complex operators decompose into simpler sub-graphs using ONNX text format (`onnxtxt`) `[ .agents/skills/add-function-body/SKILL.md:1-48]()`.
- **Methods**:
  1. *String-Based*: Embedded directly in the schema via `.FunctionBody(R"ONNX(...)ONNX")` `[ .agents/skills/add-function-body/SKILL.md:16-31]()`.
  2. *Context-Dependent*: Implemented via `SetContextDependentFunctionBodyBuilder` utilizing `FunctionBuilder` to construct dynamic decompositions based on runtime attributes `[ .agents/skills/add-function-body/SKILL.md:49-67]()`.
- **Validation**: Context-dependent builders must explicitly finalize by calling `schema.BuildFunction(functionProto)` and returning `true` `[ .agents/skills/add-function-body/SKILL.md:61, 115]()`.

Sources: `[ .agents/skills/add-function-body/SKILL.md:1-121]()`

---

## 5. Editor Integration and Assistant Instructions (`.claude/instructions/`)

To support modular integration with AI interfaces (such as Claude Code and IDE extensions), the repository maintains lightweight instruction wrappers under `.claude/instructions/` `[ .claude/instructions/add-op.md:1-13]()`, `[ .claude/instructions/add-shape-inference/SKILL.md:1-15]()`, `[ .claude/instructions/add-function-body/SKILL.md:1-13]()`.

These files serve as redirectors that link AI prompts directly to the canonical `.agents/skills/` directories and official documentation (`docs/AddNewOp.md`, `docs/ShapeInference.md`, `docs/AddFunctionBody.md`), ensuring that agents immediately locate relevant code structures, test harness patterns, and post-execution linting routines.

Sources: `[ .claude/instructions/add-op.md:1-13]()`, `[ .claude/instructions/add-shape-inference/SKILL.md:1-15]()`, `[ .claude/instructions/add-function-body/SKILL.md:1-13]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lintrunner.toml](.lintrunner.toml)
- [README.md](README.md)
- [RELEASE-MANAGEMENT.md](RELEASE-MANAGEMENT.md)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [docs/IR.md](docs/IR.md)
- [docs/OnnxReleases.md](docs/OnnxReleases.md)
- [docs/Versioning.md](docs/Versioning.md)
- [onnx/cpp2py_export.cc](onnx/cpp2py_export.cc)
- [onnx/defs/__init__.py](onnx/defs/__init__.py)
- [onnx/defs/data_type_utils.cc](onnx/defs/data_type_utils.cc)
- [onnx/defs/data_type_utils.h](onnx/defs/data_type_utils.h)
- [onnx/defs/schema.cc](onnx/defs/schema.cc)
- [onnx/defs/schema.h](onnx/defs/schema.h)
- [onnx/onnx-ml.proto](onnx/onnx-ml.proto)
- [onnx/onnx-ml.proto3](onnx/onnx-ml.proto3)
- [onnx/onnx.in.proto](onnx/onnx.in.proto)
- [onnx/onnx.proto](onnx/onnx.proto)
- [onnx/onnx.proto3](onnx/onnx.proto3)
- [onnx/onnx_cpp2py_export/defs.pyi](onnx/onnx_cpp2py_export/defs.pyi)
- [onnx/onnx_cpp2py_export/shape_inference.pyi](onnx/onnx_cpp2py_export/shape_inference.pyi)
- [onnx/shape_inference.py](onnx/shape_inference.py)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the ONNX repository (`https://github.com/onnx/onnx`). It maps natural language architecture and development concepts directly to their underlying C++ and Python code entities.

---

## 1. Core Architectural Concepts

### IR Version (Intermediate Representation Version)
The ONNX Intermediate Representation version controls the schema specification version of the serialized protocol buffer structures (`ModelProto`, `GraphProto`, `NodeProto`, etc.). It uses monotonically increasing version integers defined in the `Version` enumeration.
* **Code Reference:** `onnx/onnx.proto:50-130` [onnx/onnx.proto:50-130]()

### Opset (Operator Set)
An Operator Set defines a collection of operators, their semantic behaviors, and their supported versions within a specific namespace (domain such as `ai.onnx` or `ai.onnx.ml`). Every ONNX model imports one or more opsets via `opset_import`.
* **Code Reference:** `onnx/onnx.proto:67-68` [onnx/onnx.proto:67-68]()

### Since Version
An attribute on an operator schema indicating the exact operator set version in which an operator was introduced and stabilized. Downstream runtimes must support at least the specified `since_version` to execute the operator.
* **Code Reference:** `onnx/defs/schema.h:149` [onnx/defs/schema.h:149]()

### OpSchema
The primary C++ class responsible for recording and enforcing the schema definition of an operator, including its name, inputs, outputs, type constraints, attributes, and shape inference hooks.
* **Code Reference:** `onnx/defs/schema.h:147-180` [onnx/defs/schema.h:147-180]()

### FormalParameter
A representation of an operator's formal input or output parameter within an `OpSchema`, including parameter name, allowed data types (`DataTypeSet`), arity options (`Single`, `Optional`, `Variadic`), and homogeneity requirements.
* **Code Reference:** `onnx/defs/schema.h:184-193` [onnx/defs/schema.h:184-193]()

### Shape and Data Propagation (Inference)
The compile-time analysis system that computes output tensor shapes and data types given input shapes and types using `InferenceContext` without executing the underlying operator runtime.
* **Code Reference:** `onnx/defs/schema.h:115-182` [onnx/defs/schema.h:115-182]()

```mermaid
graph TD
    A["ModelProto"] -->|"contains"| B["GraphProto"]
    B -->|"contains nodes"| C["NodeProto"]
    C -->|"validated by"| D["OpSchema"]
    D -->|"has formal parameters"| E["FormalParameter"]
    D -->|"runs inference via"| F["InferenceContext"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
    end
```
*Sources: `onnx/onnx.proto:50-130` [onnx/onnx.proto:50-130](), `onnx/defs/schema.h:115-193` [onnx/defs/schema.h:115-193]()*

---

## 2. Transformation and Validation Jargon

### Version Adapter
A component located in the version converter subsystem responsible for upgrading or downgrading models between different operator set versions by transforming node attributes, inputs, or replacing deprecated operators with equivalent subgraphs.
* **Code Reference:** `onnx/version_converter/convert.h` [onnx/version_converter/convert.h:1-50]()

### Backend Test Framework
A standardized test harness used to validate execution correctness of ONNX models and individual operator nodes across various runtime implementations by comparing outputs against reference inputs and expected reference evaluator outputs.
* **Code Reference:** `onnx/backend/test/` [onnx/backend/test/]()

```mermaid
graph LR
    A["Version Converter API"] -->|"invokes"| B["BaseConverter"]
    B -->|"applies"| C["Version Adapter"]
    D["Backend Test Runner"] -->|"executes"| E["BackendRep"]

    subgraph "Verification & Transformation Space"
        A
        B
        C
        D
        E
    end
```
*Sources: `onnx/cpp2py_export.cc:32-33` [onnx/cpp2py_export.cc:32-33]()*

---

## 3. Tooling, Build, and CI/CD Jargon

### Lintrunner
A unified code-linting orchestration tool that manages external linters and formatters (such as `ruff`, `mypy`, `clang-format`, and `editorconfig-checker`) to enforce repository-wide code style and static analysis standards.
* **Code Reference:** `requirements-lintrunner.txt:1-12` [requirements-lintrunner.txt:1-11]()

### Pixi
A cross-platform package management tool built on top of `conda` ecosystems, used in ONNX development workflows to specify, lock, and reproduce development environments and build dependencies.
* **Code Reference:** `pixi.toml` [pixi.toml:1-50]()

### cibuildwheel
A specialized build automation tool used in GitHub Actions release workflows to orchestrate building, testing, and packaging binary Python wheels across diverse platforms (Linux manylinux, macOS universal2, Windows, and Pyodide).
* **Code Reference:** `pyproject.toml:98-109` [pyproject.toml:98-109]()

### SBOM (Software Bill of Materials)
A machine-readable inventory of software components, libraries, and license information generated during packaging and release workflows (CycloneDX format) to ensure supply chain transparency and compliance.
* **Code Reference:** `pyproject.toml:55` [pyproject.toml:55]()

```mermaid
graph TD
    A["Pixi Environment Manager"] -->|"manages dependencies in"| B["pixi.toml"]
    C["Lintrunner Orchestrator"] -->|"runs linters from"| D["requirements-lintrunner.txt"]
    E["cibuildwheel Automation"] -->|"packages wheels via"| F["pyproject.toml"]
    F -->|"generates"| G["sbom.cdx.json"]

    subgraph "Tooling & CI Entity Space"
        A
        B
        C
        D
        E
        F
        G
    end
```
*Sources: `requirements-lintrunner.txt:1-12` [requirements-lintrunner.txt:1-11](), `pyproject.toml:55-109` [pyproject.toml:55-109]()*