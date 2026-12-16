<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [doc/examples/README.md](doc/examples/README.md)
- [doc/examples/mnist_mlp/CMakeLists.txt](doc/examples/mnist_mlp/CMakeLists.txt)
- [doc/sphinx/ngraph_theme/static/css/theme.css](doc/sphinx/ngraph_theme/static/css/theme.css)
- [doc/sphinx/source/buildlb.rst](doc/sphinx/source/buildlb.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/core/constructing-graphs/import.rst](doc/sphinx/source/core/constructing-graphs/import.rst)
- [doc/sphinx/source/frameworks/index.rst](doc/sphinx/source/frameworks/index.rst)
- [doc/sphinx/source/glossary.rst](doc/sphinx/source/glossary.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/ops/index.rst](doc/sphinx/source/ops/index.rst)
- [doc/sphinx/source/project/release-notes.rst](doc/sphinx/source/project/release-notes.rst)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op_is.cpp](test/op_is.cpp)

</details>



This document provides a technical overview of the nGraph deep learning compiler framework, covering its core architecture, build system, and execution model. nGraph is designed to accelerate deep learning workloads by providing a unified intermediate representation that can optimize computational graphs from various frameworks (TensorFlow, ONNX) and execute them efficiently on different hardware backends (CPU, GPU, specialized accelerators).

For information about specific frontend integrations, see [Frontend Systems](#3). For details about optimization passes and transformations, see [Optimization System](#4). For backend-specific implementation details, see [Backend and Execution](#5).

## System Architecture

nGraph follows a layered architecture where computational graphs flow from frontend frameworks through optimization passes to backend execution engines. The system is built around a core graph representation using `Function` and `Node` classes, with extensive operation support and pluggable backend architecture.

### Core System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        ONNX["ONNX Import<br/>ngraph::onnx_import"]
        PythonAPI["Python API<br/>pyngraph module"]
        Serialization["Graph Serialization<br/>ngraph::serialize()"]
    end
    
    subgraph "Core nGraph Library"
        Function["ngraph::Function<br/>Computational Graph"]
        Node["ngraph::Node<br/>Operation Nodes"]
        Factory["ngraph::NodeFactory<br/>Operation Registry"]
        OpSet["Operation Sets<br/>opset/*.hpp"]
    end
    
    subgraph "Optimization Pipeline"
        PassManager["ngraph::pass::Manager"]
        ConstantFolding["ngraph::pass::ConstantFolding"]
        AlgebraicSimplification["ngraph::pass::AlgebraicSimplification"]
        PatternMatcher["ngraph::pattern::Matcher"]
    end
    
    subgraph "Backend Layer"
        BackendManager["ngraph::runtime::BackendManager"]
        CPUBackend["CPU_Backend"]
        INTBackend["INTBackend"]
        Executable["ngraph::runtime::Executable"]
    end
    
    subgraph "Build System"
        RootCMake["CMakeLists.txt"]
        NgraphCMake["src/ngraph/CMakeLists.txt"]
        OpVersionTable["op_version_tbl.hpp"]
    end
    
    ONNX --> Function
    PythonAPI --> Function
    Serialization --> Function
    
    Function --> Node
    Factory --> Node
    OpSet --> Factory
    
    Function --> PassManager
    PassManager --> ConstantFolding
    PassManager --> AlgebraicSimplification
    PassManager --> PatternMatcher
    
    PassManager --> BackendManager
    BackendManager --> CPUBackend
    BackendManager --> INTBackend
    CPUBackend --> Executable
    INTBackend --> Executable
    
    RootCMake --> NgraphCMake
    NgraphCMake --> OpVersionTable
    OpVersionTable --> Factory
```

**Sources:** [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:1-865](), [src/ngraph/ngraph.hpp:1-101](), [src/ngraph/serializer.cpp:1-100]()

### Build System Architecture

The nGraph build system is based on CMake and manages external dependencies, code generation, and multi-backend compilation. The system generates operation dispatch tables and embedded resources at build time.

```mermaid
graph TD
    subgraph "Top-Level Build Configuration"
        RootCMake["CMakeLists.txt<br/>Project Configuration"]
        ExternalDeps["cmake/external/*.cmake<br/>Dependency Management"]
        BuildFlags["NGRAPH_*_ENABLE flags<br/>Feature Selection"]
    end
    
    subgraph "Core Library Build"
        NgraphCMake["src/ngraph/CMakeLists.txt<br/>Core Library Target"]
        CodegenCMake["src/ngraph/codegen/CMakeLists.txt<br/>Code Generation"]
        RuntimeCMake["src/ngraph/runtime/CMakeLists.txt<br/>Backend Support"]
    end
    
    subgraph "Generated Components"
        OpVersionTable["op_version_tbl.hpp<br/>Operation Dispatch"]
        VersionHeader["version.hpp<br/>Version Information"]
        ResourceHeaders["header_resource.hpp<br/>Embedded Resources"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM/Clang<br/>JIT Compilation"]
        DNNL["DNNL (oneDNN)<br/>Optimized Kernels"]
        TBB["Intel TBB<br/>Threading"]
        ONNX["ONNX<br/>Model Format"]
        JSON["nlohmann_json<br/>Serialization"]
    end
    
    subgraph "Output Libraries"
        NgraphLib["libngraph.so/.a<br/>Core Library"]
        BackendLibs["Backend Libraries<br/>cpu_backend, interpreter_backend"]
        PythonExt["_pyngraph.so<br/>Python Extension"]
    end
    
    RootCMake --> ExternalDeps
    RootCMake --> BuildFlags
    RootCMake --> NgraphCMake
    
    NgraphCMake --> CodegenCMake
    NgraphCMake --> RuntimeCMake
    NgraphCMake --> OpVersionTable
    NgraphCMake --> VersionHeader
    NgraphCMake --> ResourceHeaders
    
    ExternalDeps --> LLVM
    ExternalDeps --> DNNL
    ExternalDeps --> TBB
    ExternalDeps --> ONNX
    ExternalDeps --> JSON
    
    NgraphCMake --> NgraphLib
    RuntimeCMake --> BackendLibs
    RootCMake --> PythonExt
    
    LLVM --> CodegenCMake
    DNNL --> NgraphLib
    TBB --> NgraphLib
```

**Sources:** [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:700-730](), [src/ngraph/CMakeLists.txt:17-689]()

## Core Graph Representation

The nGraph library represents computational graphs using the `Function` class, which contains a directed acyclic graph of `Node` objects representing operations. Each node has typed inputs and outputs, with automatic shape and type inference.

| Component | Class | Purpose |
|-----------|-------|---------|
| Computational Graph | `ngraph::Function` | Top-level container for graph |
| Operations | `ngraph::Node` | Individual computation nodes |
| Parameters | `ngraph::op::v0::Parameter` | Graph input placeholders |
| Results | `ngraph::op::v0::Result` | Graph output nodes |
| Constants | `ngraph::op::v0::Constant` | Constant data nodes |

The operation system supports over 200 operations across multiple opsets, with automatic versioning and dispatch through the generated `op_version_tbl.hpp`. Operations are organized by version (`v0`, `v1`, `v3`) and functionality (arithmetic, logical, convolution, etc.).

**Sources:** [src/ngraph/function.hpp](), [src/ngraph/node.hpp](), [src/ngraph/ops.hpp:1-197](), [src/ngraph/CMakeLists.txt:700-721]()

## Runtime Execution Model

nGraph executes computational graphs through a backend abstraction layer. The `BackendManager` loads and manages different execution engines, each implementing the `Backend` interface. The reference implementation is the `INTExecutable` interpreter backend.

```mermaid
graph LR
    subgraph "Execution Flow"
        Function["ngraph::Function<br/>Input Graph"]
        Backend["Backend Interface<br/>runtime::Backend"]
        Executable["Executable Interface<br/>runtime::Executable"]
        Tensors["runtime::Tensor<br/>Input/Output Data"]
    end
    
    subgraph "Backend Implementations"
        INTBackend["INTBackend<br/>Reference Interpreter"]
        CPUBackend["CPU_Backend<br/>Optimized CPU"]
        INTExecutable["INTExecutable<br/>Direct Execution"]
        CPUExecutable["CPU_Executable<br/>Compiled Code"]
    end
    
    subgraph "Optimization Passes"
        PassManager["pass::Manager<br/>Pass Pipeline"]
        ConstantFolding["pass::ConstantFolding<br/>Constant Optimization"]
        FusedOpDecomp["pass::FusedOpDecomposition<br/>Op Lowering"]
    end
    
    Function --> PassManager
    PassManager --> ConstantFolding
    PassManager --> FusedOpDecomp
    PassManager --> Backend
    
    Backend --> INTBackend
    Backend --> CPUBackend
    
    INTBackend --> INTExecutable
    CPUBackend --> CPUExecutable
    
    INTExecutable --> Executable
    CPUExecutable --> Executable
    
    Executable --> Tensors
```

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:157-298](), [src/ngraph/runtime/interpreter/int_executable.cpp:119-249](), [src/ngraph/runtime/backend_manager.cpp](), [src/ngraph/runtime/backend.hpp]()

The interpreter backend (`INTExecutable`) provides a reference implementation that executes operations directly using CPU kernels in the `runtime::reference` namespace. It supports comprehensive operation coverage with type dispatch through template specialization.

**Sources:** [src/ngraph/runtime/interpreter/int_executable.hpp:298-1000](), [src/ngraph/runtime/interpreter/int_executable.cpp:251-278]()

---

