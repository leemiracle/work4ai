<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 11 Glossary · fetched 2026-11-19 -->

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