<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 7 Flang Fortran Compiler · fetched 2026-11-17 -->

# Flang Fortran Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Options/FlangOptions.td](clang/include/clang/Options/FlangOptions.td)
- [clang/lib/Driver/ToolChains/Flang.cpp](clang/lib/Driver/ToolChains/Flang.cpp)
- [flang-rt/test/Driver/implicit-module-prefix.f90](flang-rt/test/Driver/implicit-module-prefix.f90)
- [flang/docs/Extensions.md](flang/docs/Extensions.md)
- [flang/docs/ReleaseNotes.md](flang/docs/ReleaseNotes.md)
- [flang/include/flang/Frontend/CodeGenOptions.def](flang/include/flang/Frontend/CodeGenOptions.def)
- [flang/include/flang/Lower/OpenACC.h](flang/include/flang/Lower/OpenACC.h)
- [flang/include/flang/Lower/SymbolMap.h](flang/include/flang/Lower/SymbolMap.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td)
- [flang/include/flang/Optimizer/HLFIR/Passes.td](flang/include/flang/Optimizer/HLFIR/Passes.td)
- [flang/include/flang/Optimizer/Passes/CommandLineOpts.h](flang/include/flang/Optimizer/Passes/CommandLineOpts.h)
- [flang/include/flang/Semantics/scope.h](flang/include/flang/Semantics/scope.h)
- [flang/include/flang/Semantics/semantics.h](flang/include/flang/Semantics/semantics.h)
- [flang/include/flang/Semantics/symbol.h](flang/include/flang/Semantics/symbol.h)
- [flang/include/flang/Support/Fortran-features.h](flang/include/flang/Support/Fortran-features.h)
- [flang/include/flang/Tools/CrossToolHelpers.h](flang/include/flang/Tools/CrossToolHelpers.h)
- [flang/lib/Frontend/CompilerInvocation.cpp](flang/lib/Frontend/CompilerInvocation.cpp)
- [flang/lib/Lower/Bridge.cpp](flang/lib/Lower/Bridge.cpp)
- [flang/lib/Lower/SymbolMap.cpp](flang/lib/Lower/SymbolMap.cpp)
- [flang/lib/Optimizer/Builder/CMakeLists.txt](flang/lib/Optimizer/Builder/CMakeLists.txt)
- [flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp](flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp](flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/InlineHLFIRAssign.cpp](flang/lib/Optimizer/HLFIR/Transforms/InlineHLFIRAssign.cpp)
- [flang/lib/Optimizer/Passes/CommandLineOpts.cpp](flang/lib/Optimizer/Passes/CommandLineOpts.cpp)
- [flang/lib/Optimizer/Passes/Pipelines.cpp](flang/lib/Optimizer/Passes/Pipelines.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp)
- [flang/lib/Optimizer/Transforms/FunctionAttr.cpp](flang/lib/Optimizer/Transforms/FunctionAttr.cpp)
- [flang/lib/Semantics/check-declarations.cpp](flang/lib/Semantics/check-declarations.cpp)
- [flang/lib/Semantics/mod-file.cpp](flang/lib/Semantics/mod-file.cpp)
- [flang/lib/Semantics/resolve-directives.cpp](flang/lib/Semantics/resolve-directives.cpp)
- [flang/lib/Semantics/resolve-names.cpp](flang/lib/Semantics/resolve-names.cpp)
- [flang/lib/Semantics/semantics.cpp](flang/lib/Semantics/semantics.cpp)
- [flang/lib/Semantics/symbol.cpp](flang/lib/Semantics/symbol.cpp)
- [flang/lib/Support/Fortran-features.cpp](flang/lib/Support/Fortran-features.cpp)
- [flang/test/CMakeLists.txt](flang/test/CMakeLists.txt)
- [flang/test/Driver/array-runtime.f90](flang/test/Driver/array-runtime.f90)
- [flang/test/Driver/bbc-openmp-target-context.f90](flang/test/Driver/bbc-openmp-target-context.f90)
- [flang/test/Driver/fixed-line-length.f90](flang/test/Driver/fixed-line-length.f90)
- [flang/test/Driver/implicit-module-prefix.f90](flang/test/Driver/implicit-module-prefix.f90)
- [flang/test/Driver/mlir-debug-pass-pipeline.f90](flang/test/Driver/mlir-debug-pass-pipeline.f90)
- [flang/test/Driver/mlir-omp-pass-pipeline.f90](flang/test/Driver/mlir-omp-pass-pipeline.f90)
- [flang/test/Driver/mlir-pass-pipeline.f90](flang/test/Driver/mlir-pass-pipeline.f90)
- [flang/test/Driver/version-loops-trip-count.f90](flang/test/Driver/version-loops-trip-count.f90)
- [flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir](flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir)
- [flang/test/Fir/CUDA/cuda-data-transfer.fir](flang/test/Fir/CUDA/cuda-data-transfer.fir)
- [flang/test/Fir/CUDA/cuda-device-is-active.mlir](flang/test/Fir/CUDA/cuda-device-is-active.mlir)
- [flang/test/Fir/CUDA/cuda-global-addr.mlir](flang/test/Fir/CUDA/cuda-global-addr.mlir)
- [flang/test/Fir/cuf.mlir](flang/test/Fir/cuf.mlir)
- [flang/test/HLFIR/declare-codegen-loc.fir](flang/test/HLFIR/declare-codegen-loc.fir)
- [flang/test/Integration/OpenMP/parallel-private-reduction-worstcase.f90](flang/test/Integration/OpenMP/parallel-private-reduction-worstcase.f90)
- [flang/test/Integration/debug-prologue-end.f90](flang/test/Integration/debug-prologue-end.f90)
- [flang/test/Integration/loop-tripcount-versioning.f90](flang/test/Integration/loop-tripcount-versioning.f90)
- [flang/test/Lower/CUDA/cuda-return01.cuf](flang/test/Lower/CUDA/cuda-return01.cuf)
- [flang/test/Lower/CUDA/cuda-return02.cuf](flang/test/Lower/CUDA/cuda-return02.cuf)
- [flang/test/Lower/CUDA/scalar-to-array-assign-device-O0.cuf](flang/test/Lower/CUDA/scalar-to-array-assign-device-O0.cuf)
- [flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90](flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90)
- [flang/test/Lower/OpenACC/acc-routine-bind-cuda-modfile.cuf](flang/test/Lower/OpenACC/acc-routine-bind-cuda-modfile.cuf)
- [flang/test/Lower/OpenMP/Todo/assumes.f90](flang/test/Lower/OpenMP/Todo/assumes.f90)
- [flang/test/Lower/OpenMP/assumption-noopenmp-submodule.f90](flang/test/Lower/OpenMP/assumption-noopenmp-submodule.f90)
- [flang/test/Lower/OpenMP/assumption.f90](flang/test/Lower/OpenMP/assumption.f90)
- [flang/test/Lower/OpenMP/masked_taskloop.f90](flang/test/Lower/OpenMP/masked_taskloop.f90)
- [flang/test/Lower/if-loc.f90](flang/test/Lower/if-loc.f90)
- [flang/test/Lower/implicit-module-prefix-shadow.f90](flang/test/Lower/implicit-module-prefix-shadow.f90)
- [flang/test/Lower/implicit-module-prefix.f90](flang/test/Lower/implicit-module-prefix.f90)
- [flang/test/Lower/main_location.f90](flang/test/Lower/main_location.f90)
- [flang/test/Lower/specification-part-loc.f90](flang/test/Lower/specification-part-loc.f90)
- [flang/test/Parser/OpenMP/assumption.f90](flang/test/Parser/OpenMP/assumption.f90)
- [flang/test/Semantics/CUDA/cuf-use-cublas-blas-generic.cuf](flang/test/Semantics/CUDA/cuf-use-cublas-blas-generic.cuf)
- [flang/test/Semantics/CUDA/cuf03.cuf](flang/test/Semantics/CUDA/cuf03.cuf)
- [flang/test/Semantics/OpenMP/declarative-directive01.f90](flang/test/Semantics/OpenMP/declarative-directive01.f90)
- [flang/test/Semantics/OpenMP/defaultmap-clause-none.f90](flang/test/Semantics/OpenMP/defaultmap-clause-none.f90)
- [flang/test/Semantics/OpenMP/local-variables-3.f90](flang/test/Semantics/OpenMP/local-variables-3.f90)
- [flang/test/Semantics/OpenMP/local-variables-4.f90](flang/test/Semantics/OpenMP/local-variables-4.f90)
- [flang/test/Semantics/OpenMP/task-implicit-save-01.f90](flang/test/Semantics/OpenMP/task-implicit-save-01.f90)
- [flang/test/Semantics/OpenMP/task-implicit-save-02.f90](flang/test/Semantics/OpenMP/task-implicit-save-02.f90)
- [flang/test/Semantics/bind-c20.f90](flang/test/Semantics/bind-c20.f90)
- [flang/test/Semantics/bind-c21.f90](flang/test/Semantics/bind-c21.f90)
- [flang/test/Semantics/bind-c22.f90](flang/test/Semantics/bind-c22.f90)
- [flang/test/Semantics/elemental04.f90](flang/test/Semantics/elemental04.f90)
- [flang/test/Semantics/modfile89.f90](flang/test/Semantics/modfile89.f90)
- [flang/test/Semantics/resolve133.f90](flang/test/Semantics/resolve133.f90)
- [flang/tools/bbc/bbc.cpp](flang/tools/bbc/bbc.cpp)
- [mlir/test/Conversion/FuncToLLVM/convert-funcs.mlir](mlir/test/Conversion/FuncToLLVM/convert-funcs.mlir)

</details>



The Flang Fortran compiler is a ground-up implementation of a Fortran frontend and optimizer within the LLVM project. It is designed to handle modern Fortran standards and integrates deeply with the MLIR (Multi-Level Intermediate Representation) framework to provide high-level optimizations before lowering to LLVM IR.

This is a PARENT page. For detailed technical information, refer to the child pages:
- [Flang Semantics and Expression Evaluation](#7.1)
- [Flang FIR Dialect and Lowering](#7.2)

---

### Compilation Pipeline Overview

The Flang compilation process follows a multi-stage pipeline managed by the driver (`Flang.cpp` [clang/lib/Driver/ToolChains/Flang.cpp:1-40]()) and frontend invocation infrastructure (`CompilerInvocation.cpp` [flang/lib/Frontend/CompilerInvocation.cpp:1-55]()):
1.  **Frontend & Parsing**: Parsing and semantic analysis of Fortran source code via `parser::Parsing` and `semantics::ResolveNamesVisitor` [flang/lib/Semantics/resolve-names.cpp:64-153]().
2.  **Lowering**: Converting the Fortran AST and expression representations into MLIR dialects via the `Bridge` [flang/lib/Lower/Bridge.cpp:1-25]() and frontend action handlers [flang/lib/Frontend/CompilerInvocation.cpp:1-55]().
3.  **Optimization**: Performing high-level Fortran-specific optimizations using the HLFIR and FIR dialects.
4.  **CodeGen**: Lowering MLIR dialects to LLVM IR for final machine code generation.

Title: "Flang Compilation Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Src["Fortran Source Code"] --> Parse["Source Parser"]
        Parse --> Semantics["Semantic Analysis"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Src --> ParserParsing["parser::Parsing"]
        ParserParsing --> ResolveNames["semantics::ResolveNamesVisitor"]
        ResolveNames --> BridgeCpp["Fortran::lower::lowerToMLIR"]
        BridgeCpp --> HLFIR["hlfir Dialect"]
        HLFIR --> FIR["fir Dialect"]
        FIR --> GenLLVM["mlir::translateModuleToLLVMIR"]
    end

    Semantics -.-> ResolveNames
```
Sources: [clang/lib/Driver/ToolChains/Flang.cpp:1-40](), [flang/lib/Frontend/CompilerInvocation.cpp:1-55](), [flang/lib/Lower/Bridge.cpp:1-25](), [flang/lib/Semantics/resolve-names.cpp:64-153]()

---

### Semantics and Expression Evaluation

Flang's semantic analysis ensures that the source program conforms to the Fortran language standard and manages language extensions defined in `Fortran-features.h` [flang/include/flang/Support/Fortran-features.h:17-66]() and `Extensions.md` [flang/docs/Extensions.md:1-30](). This phase includes name resolution, type checking, implicit rule handling via `ImplicitRules` [flang/lib/Semantics/resolve-names.cpp:71-108](), and the evaluation of complex Fortran expressions.

*   **Name Resolution**: The `ResolveNamesVisitor` and `ScopeHandler` associate identifiers with `Symbol` objects and manage scopes within `SemanticsContext` [flang/lib/Semantics/resolve-names.cpp:64-153](), [flang/include/flang/Semantics/semantics.h:67-125]().
*   **Expression Analysis**: Handles intrinsic functions, operator overloading, and array constructors.
*   **Directive Resolution**: Validates OpenACC and OpenMP directives, checking for valid nesting and clause usage via `DirectiveAttributeVisitor` [flang/lib/Semantics/resolve-directives.cpp:38-74]().

For detailed information, see [Flang Semantics and Expression Evaluation](#7.1).

Title: "Flang Semantics Code Entities"
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        RNV["semantics::ResolveNamesVisitor"] --> SH["semantics::ScopeHandler"]
        SH --> SC["semantics::SemanticsContext"]
        ADV["semantics::DirectiveAttributeVisitor"] --> OMP["semantics::OmpStructureChecker"]
        ADV --> ACC["semantics::AccAttributeVisitor"]
    end
```
Sources: [flang/lib/Semantics/resolve-names.cpp:64-153](), [flang/lib/Semantics/resolve-directives.cpp:38-74](), [flang/include/flang/Support/Fortran-features.h:17-66]()

---

### FIR and HLFIR Dialects and Lowering

Flang utilizes two primary MLIR dialects to represent Fortran code at different levels of abstraction before lowering to LLVM IR:

| Dialect | Role | Key Components |
| :--- | :--- | :--- |
| **HLFIR** | High-Level FIR | Represents Fortran-specific constructs like array expressions and operations as first-class objects. |
| **FIR** | Fortran IR | Models Fortran's memory model, including pointers, allocatables, and descriptors (`fir.box`). |

Lowering from the parse tree (PFT) and AST to FIR is orchestrated by `Bridge.cpp` [flang/lib/Lower/Bridge.cpp:1-35](), utilizing builders such as `PFTBuilder` and expression converters. Pass pipelines are structured in `Pipelines.cpp` [flang/lib/Optimizer/Passes/Pipelines.cpp:1-50]().

For details on the IR structure, lowering pass pipelines, and code generation, see [Flang FIR Dialect and Lowering](#7.2).

Sources: [flang/lib/Lower/Bridge.cpp:1-35](), [flang/lib/Optimizer/Passes/Pipelines.cpp:1-50]()

---

### OpenMP, OpenACC, and CUDA Fortran Support

Flang provides robust support for parallel programming models and accelerators through integrated lowering to MLIR dialects (`omp`, `acc`, and CUF extensions).

*   **OpenMP/OpenACC Lowering**: The compiler checks for valid loop nesting, clause parsing, and data movement operations during semantic analysis and lowering [flang/lib/Semantics/resolve-directives.cpp:38-74]().
*   **CUDA Fortran (CUF)**: Attributes such as `attributes(device)` and `attributes(global)` are supported for GPU target compilation workflows. Operations like `cuf.alloc` [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td:37-79]() and `cuf.data_transfer` are generated for device memory management and managed data assignments. Pass conversions are handled in `CUFOpConversion.cpp` [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp:44-72]().

Sources: [flang/lib/Semantics/resolve-directives.cpp:38-74](), [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td:37-79](), [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp:44-72]()

---

### Runtime Library (flang-rt)

The `flang-rt` library provides the necessary runtime support for Fortran programs at execution time, including:
*   **IO and Namelists**: Support for READ/WRITE statements, formatted/unformatted I/O, and namelist processing.
*   **Intrinsics and Memory Management**: Allocation logic for Fortran descriptors and mathematical operations.

Sources: [flang/lib/Lower/Bridge.cpp:1-47]()

---

