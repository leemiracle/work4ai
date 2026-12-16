<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 1 Introduction to ONNX · fetched 2026-11-19 -->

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

