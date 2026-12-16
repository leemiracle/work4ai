<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 3 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/Accelerator.cpp](src/Accelerators/Accelerator.cpp)
- [src/Accelerators/Accelerator.hpp](src/Accelerators/Accelerator.hpp)
- [src/Accelerators/CMakeLists.txt](src/Accelerators/CMakeLists.txt)
- [src/Accelerators/NNPA/NNPAAccelerator.hpp](src/Accelerators/NNPA/NNPAAccelerator.hpp)
- [src/Compiler/CMakeLists.txt](src/Compiler/CMakeLists.txt)
- [src/Compiler/CompilerOptions.cpp](src/Compiler/CompilerOptions.cpp)
- [src/Compiler/CompilerOptions.hpp](src/Compiler/CompilerOptions.hpp)
- [src/Compiler/CompilerPasses.cpp](src/Compiler/CompilerPasses.cpp)
- [src/Compiler/CompilerPasses.hpp](src/Compiler/CompilerPasses.hpp)
- [src/Compiler/CompilerUtils.cpp](src/Compiler/CompilerUtils.cpp)
- [src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp](src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp)
- [src/Pass/Passes.hpp](src/Pass/Passes.hpp)
- [src/Tools/onnx-mlir-opt/CMakeLists.txt](src/Tools/onnx-mlir-opt/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp](src/Tools/onnx-mlir-opt/RegisterPasses.cpp)
- [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp](src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp)
- [src/Tools/onnx-mlir-reduce/CMakeLists.txt](src/Tools/onnx-mlir-reduce/CMakeLists.txt)
- [src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp](src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp)
- [src/Transform/CMakeLists.txt](src/Transform/CMakeLists.txt)
- [src/onnx-mlir.cpp](src/onnx-mlir.cpp)
- [test/mlir/driver/compile_phases.mlir](test/mlir/driver/compile_phases.mlir)
- [test/mlir/driver/static_quantization.mlir](test/mlir/driver/static_quantization.mlir)

</details>



The purpose of this page is to provide a high-level overview of the complete compilation flow in `onnx-mlir`, starting from ONNX model input, passing through optimization and lowering stages, and culminating in executable output. As a parent page, this document summarizes major architectural components and links to dedicated child pages for deep technical details.

Sources: [src/Compiler/CompilerUtils.cpp:1-57](), [src/onnx-mlir.cpp:1-164]()

```mermaid
flowchart TD
    subgraph Pipeline ["Compilation Pipeline Flow"]
        direction LR
        in["ONNX Model"] --> import["3.1 ONNX Model Import"]
        import --> passes["3.3 Pass Management & Opts"]
        passes --> driver["3.2 Compiler Driver"]
        driver --> exec["Executable Output"]
    end
    lib["3.4 Compiler as Library"] -.-> import
```
Sources: [src/onnx-mlir.cpp:115-164](), [src/Compiler/CompilerPasses.cpp:83-106]()

---

## Overview of the Compilation Flow

The `onnx-mlir` compiler transforms machine learning models defined in the ONNX format into optimized native binaries, shared libraries, or integration packages (such as JNI/JAR files). The compiler driver orchestrates this through several distinct phases: loading the model, running optimization passes across multiple MLIR dialects (ONNX, Krnl, Affine, SCF, LLVM), translating to LLVM IR, and invoking system tools (`opt` and `llc`) to emit code.

Sources: [src/onnx-mlir.cpp:115-164](), [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp:122-196]()

---

## 3.1 ONNX Model Import

The compilation pipeline begins by parsing ONNX protobuf models and translating them into MLIR operations within the ONNX dialect. This stage handles external data loading, setting up entry functions, and applying model input shape overrides or dimension parameterizations.

For details, see [ONNX Model Import](#3.1).

Sources: [src/Compiler/CompilerUtils.cpp:163-194](), [src/onnx-mlir.cpp:115-128]()

---

## 3.2 Compiler Driver and Options

The command-line interface is driven by `onnx-mlir`, alongside companion utilities like `onnx-mlir-opt`, `onnx-mlir-reduce`, and language server tools. These drivers parse configuration files, handle environment variables (such as `ONNX_MLIR_FLAGS`), manage compilation emission targets (`--EmitObj`, `--EmitLib`, `--EmitJNI`), and govern verbosity and output preservation.

For details, see [Compiler Driver and Options](#3.2).

Sources: [src/Compiler/CompilerOptions.cpp:30-118](), [src/onnx-mlir.cpp:29-65]()

---

## 3.3 Pass Management

Transformation and lowering logic is managed through the MLIR `PassManager` architecture. This infrastructure registers and sequences optimization passes, handles pass configurations, and implements dual compilation paths—such as the traditional Krnl-based lowering versus selective Linalg-based conversion paths.

For details, see [Pass Management](#3.3).

Sources: [src/Compiler/CompilerPasses.cpp:56-118](), [src/Pass/Passes.hpp:30-146]()

---

## 3.4 Embedding the Compiler as a Library

Beyond command-line usage, `onnx-mlir` exposes C and C++ compiler APIs (`include/onnx-mlir/Compiler/OnnxMlirCompiler.h` and `OMCompilerTypes.h`) centered around functions like `OMCompile`, allowing host applications to embed the compilation pipeline directly. Python bindings also wrap these interfaces for runtime model compilation.

For details, see [Embedding the Compiler as a Library](#3.4).

Sources: [src/Compiler/CompilerOptions.hpp:18-62](), [src/Compiler/CMakeLists.txt:181-195]()

---

