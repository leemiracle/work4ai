<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/doxygen-docs-publish.yml](.github/workflows/doxygen-docs-publish.yml)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/ONNXAI.md](docs/ONNXAI.md)
- [docs/Workflow.md](docs/Workflow.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_data/navigation.yml](docs/_data/navigation.yml)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/assets/css/style.scss](docs/assets/css/style.scss)
- [docs/assets/img/onnx-mlir-logo.png](docs/assets/img/onnx-mlir-logo.png)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to ONNX-MLIR: its purpose as a compiler for ONNX models using the MLIR infrastructure, and a summary of the compilation pipeline from ONNX to executable code. It acts as the parent overview page connecting high-level concepts to detailed architectural and practical guides.

For detailed information, please refer to the child pages:
- **System Architecture**: Describe the multi-layer architecture from ONNX dialect through Krnl dialect to LLVM, explaining the role of each layer and how they interact. See [System Architecture](#1.1).
- **Quick Start and Examples**: Walk through compiling and running a model end to end (mnist example, docs/doc_example, RunONNXModel.py, PyRuntime), including Docker images for trying ONNX-MLIR. See [Quick Start and Examples](#1.2).

Sources: [README.md:1-22](), [docs/ONNXAI.md:1-8]()

## What is ONNX-MLIR?

ONNX-MLIR is an open-source compiler technology designed to transform valid Open Neural Network Exchange (ONNX) computation graphs into optimized native code (shared libraries, object files, LLVM bytecode, or JAR archives) with minimal runtime support. It implements the [ONNX standard](https://github.com/onnx/onnx#readme) and leverages the underlying LLVM/MLIR compiler infrastructure.

The project contributes an ONNX dialect suitable for integration into other ML tools, compiler interfaces, the `onnx-mlir` driver tool, and a robust multi-language runtime environment supporting Python, C, C++, and Java bindings.

Sources: [README.md:4-22](), [docs/ONNXAI.md:5-8]()

## Compilation Pipeline Overview

The compilation pipeline ingests ONNX models in protobuf or text format, parses them via `FrontendDialectTransformer` into the ONNX dialect, optimizes the graph through canonicalization, constant propagation, and shape inference, and subsequently lowers operations through the Krnl dialect down to LLVM IR and machine code.

Diagram: Compilation Pipeline High-Level Flow
```mermaid
graph TB
    subgraph "Frontend Layer"
        ONNX["ONNX Model (.onnx)"] --> IMPORT["FrontendDialectTransformer"]
    end
    
    subgraph "ONNX Dialect & Optimization"
        IMPORT --> ONNX_OPS["ONNX Dialect<br/>src/Dialect/ONNX/"]
        ONNX_OPS --> OPT["Optimization Passes<br/>Shape Inference, Canonicalization,<br/>Constant Propagation"]
    end
    
    subgraph "Lowering & Code Generation"
        OPT --> KRNL_OPS["Krnl Dialect<br/>src/Dialect/Krnl/"]
        KRNL_OPS --> AFFINE["Affine / SCF / MemRef"]
        AFFINE --> LLVM_IR["LLVM IR / Dialect"]
        LLVM_IR --> TARGET["Executable Output<br/>(.so, .dll, .o, .jar)"]
    end

    style ONNX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ONNX_OPS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KRNL_OPS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LLVM_IR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:17-22](), [src/Compiler/CompilerUtils.cpp:702-736]()

## Subsystem Navigation

For in-depth technical documentation and hands-on usage guides, explore the child pages below:

- **1.1. System Architecture**: For detailed breakdowns of the multi-layer architecture from ONNX dialect through Krnl dialect to LLVM, pass management, and layer interactions, see [System Architecture](#1.1).
- **1.2. Quick Start and Examples**: For end-to-end instructions on building, running models (such as the MNIST example), using `RunONNXModel.py`, leveraging `PyRuntime`, and utilizing Docker images, see [Quick Start and Examples](#1.2).

Sources: [.circleci/config.yml:35-56](), [docs/Workflow.md:164-177]()

---

