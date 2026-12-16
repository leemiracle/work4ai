<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 6 MLIR and Infrastructure · fetched 2026-11-17 -->

# MLIR and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/lib/Driver/ToolChains/HIPUtility.cpp](clang/lib/Driver/ToolChains/HIPUtility.cpp)
- [clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-host-datalayout.c](clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-host-datalayout.c)
- [clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-image.c](clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-image.c)
- [clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-llvm-help.c](clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper-llvm-help.c)
- [clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper.c](clang/test/OffloadTools/clang-linker-wrapper/linker-wrapper.c)
- [clang/tools/clang-linker-wrapper/CMakeLists.txt](clang/tools/clang-linker-wrapper/CMakeLists.txt)
- [clang/tools/clang-linker-wrapper/ClangLinkerWrapper.cpp](clang/tools/clang-linker-wrapper/ClangLinkerWrapper.cpp)
- [clang/utils/TableGen/ClangDataCollectorsEmitter.cpp](clang/utils/TableGen/ClangDataCollectorsEmitter.cpp)
- [lldb/include/lldb/Symbol/TypeMap.h](lldb/include/lldb/Symbol/TypeMap.h)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangExpressionParser.cpp](lldb/source/Plugins/ExpressionParser/Clang/ClangExpressionParser.cpp)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.cpp](lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.cpp)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.h](lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.h)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangUtilityFunction.h](lldb/source/Plugins/ExpressionParser/Clang/ClangUtilityFunction.h)
- [lldb/source/Plugins/SymbolFile/DWARF/DWARFFormValue.h](lldb/source/Plugins/SymbolFile/DWARF/DWARFFormValue.h)
- [llvm/docs/TableGen/BackGuide.md](llvm/docs/TableGen/BackGuide.md)
- [llvm/docs/TableGen/ProgRef.md](llvm/docs/TableGen/ProgRef.md)
- [llvm/include/llvm/TableGen/Record.h](llvm/include/llvm/TableGen/Record.h)
- [llvm/lib/Frontend/Offloading/OffloadWrapper.cpp](llvm/lib/Frontend/Offloading/OffloadWrapper.cpp)
- [llvm/lib/Frontend/Offloading/Utility.cpp](llvm/lib/Frontend/Offloading/Utility.cpp)
- [llvm/lib/TableGen/DetailedRecordsBackend.cpp](llvm/lib/TableGen/DetailedRecordsBackend.cpp)
- [llvm/lib/TableGen/JSONBackend.cpp](llvm/lib/TableGen/JSONBackend.cpp)
- [llvm/lib/TableGen/Record.cpp](llvm/lib/TableGen/Record.cpp)
- [llvm/lib/TableGen/TGParser.cpp](llvm/lib/TableGen/TGParser.cpp)
- [llvm/lib/TableGen/TGParser.h](llvm/lib/TableGen/TGParser.h)
- [llvm/test/TableGen/detailed-records.td](llvm/test/TableGen/detailed-records.td)
- [llvm/test/TableGen/field-keyword.td](llvm/test/TableGen/field-keyword.td)
- [llvm/test/TableGen/template-arg-default-scope.td](llvm/test/TableGen/template-arg-default-scope.td)
- [llvm/test/TableGen/template-arg-duplicate.td](llvm/test/TableGen/template-arg-duplicate.td)
- [llvm/test/tools/llvm-offload-wrapper/coff-opt-ref.ll](llvm/test/tools/llvm-offload-wrapper/coff-opt-ref.ll)
- [llvm/test/tools/llvm-offload-wrapper/offload-wrapper.ll](llvm/test/tools/llvm-offload-wrapper/offload-wrapper.ll)
- [llvm/utils/TableGen/CTagsEmitter.cpp](llvm/utils/TableGen/CTagsEmitter.cpp)
- [mlir/include/mlir/Dialect/Tensor/IR/TensorOps.td](mlir/include/mlir/Dialect/Tensor/IR/TensorOps.td)
- [mlir/include/mlir/Dialect/Utils/ReshapeOpsUtils.h](mlir/include/mlir/Dialect/Utils/ReshapeOpsUtils.h)
- [mlir/include/mlir/Dialect/Utils/StaticValueUtils.h](mlir/include/mlir/Dialect/Utils/StaticValueUtils.h)
- [mlir/include/mlir/Dialect/Vector/IR/Vector.td](mlir/include/mlir/Dialect/Vector/IR/Vector.td)
- [mlir/include/mlir/IR/MLIRContext.h](mlir/include/mlir/IR/MLIRContext.h)
- [mlir/include/mlir/IR/Operation.h](mlir/include/mlir/IR/Operation.h)
- [mlir/include/mlir/IR/OperationSupport.h](mlir/include/mlir/IR/OperationSupport.h)
- [mlir/include/mlir/IR/PatternMatch.h](mlir/include/mlir/IR/PatternMatch.h)
- [mlir/include/mlir/IR/Value.h](mlir/include/mlir/IR/Value.h)
- [mlir/include/mlir/IR/ValueRange.h](mlir/include/mlir/IR/ValueRange.h)
- [mlir/include/mlir/Transforms/DialectConversion.h](mlir/include/mlir/Transforms/DialectConversion.h)
- [mlir/lib/Conversion/VectorToSCF/VectorToSCF.cpp](mlir/lib/Conversion/VectorToSCF/VectorToSCF.cpp)
- [mlir/lib/Dialect/Arith/Transforms/EmulateUnsupportedFloats.cpp](mlir/lib/Dialect/Arith/Transforms/EmulateUnsupportedFloats.cpp)
- [mlir/lib/Dialect/Arith/Transforms/UnsignedWhenEquivalent.cpp](mlir/lib/Dialect/Arith/Transforms/UnsignedWhenEquivalent.cpp)
- [mlir/lib/Dialect/GPU/Transforms/DecomposeMemRefs.cpp](mlir/lib/Dialect/GPU/Transforms/DecomposeMemRefs.cpp)
- [mlir/lib/Dialect/MemRef/IR/MemRefOps.cpp](mlir/lib/Dialect/MemRef/IR/MemRefOps.cpp)
- [mlir/lib/Dialect/MemRef/Transforms/ElideReinterpretCast.cpp](mlir/lib/Dialect/MemRef/Transforms/ElideReinterpretCast.cpp)
- [mlir/lib/Dialect/MemRef/Transforms/ExpandStridedMetadata.cpp](mlir/lib/Dialect/MemRef/Transforms/ExpandStridedMetadata.cpp)
- [mlir/lib/Dialect/SCF/IR/SCF.cpp](mlir/lib/Dialect/SCF/IR/SCF.cpp)
- [mlir/lib/Dialect/Tensor/IR/TensorOps.cpp](mlir/lib/Dialect/Tensor/IR/TensorOps.cpp)
- [mlir/lib/Dialect/Utils/StaticValueUtils.cpp](mlir/lib/Dialect/Utils/StaticValueUtils.cpp)
- [mlir/lib/Dialect/Vector/IR/VectorOps.cpp](mlir/lib/Dialect/Vector/IR/VectorOps.cpp)
- [mlir/lib/IR/AsmPrinter.cpp](mlir/lib/IR/AsmPrinter.cpp)
- [mlir/lib/IR/BuiltinTypes.cpp](mlir/lib/IR/BuiltinTypes.cpp)
- [mlir/lib/IR/MLIRContext.cpp](mlir/lib/IR/MLIRContext.cpp)
- [mlir/lib/IR/OperationSupport.cpp](mlir/lib/IR/OperationSupport.cpp)
- [mlir/lib/IR/PatternMatch.cpp](mlir/lib/IR/PatternMatch.cpp)
- [mlir/lib/IR/Value.cpp](mlir/lib/IR/Value.cpp)
- [mlir/lib/Tools/mlir-tblgen/MlirTblgenMain.cpp](mlir/lib/Tools/mlir-tblgen/MlirTblgenMain.cpp)
- [mlir/lib/Tools/tblgen-lsp-server/TableGenServer.cpp](mlir/lib/Tools/tblgen-lsp-server/TableGenServer.cpp)
- [mlir/lib/Transforms/Utils/DialectConversion.cpp](mlir/lib/Transforms/Utils/DialectConversion.cpp)
- [mlir/test/Conversion/MemRefToSPIRV/memref-to-spirv.mlir](mlir/test/Conversion/MemRefToSPIRV/memref-to-spirv.mlir)
- [mlir/test/Conversion/VectorToSCF/vector-to-scf.mlir](mlir/test/Conversion/VectorToSCF/vector-to-scf.mlir)
- [mlir/test/Dialect/GPU/decompose-memrefs.mlir](mlir/test/Dialect/GPU/decompose-memrefs.mlir)
- [mlir/test/Dialect/MemRef/canonicalize.mlir](mlir/test/Dialect/MemRef/canonicalize.mlir)
- [mlir/test/Dialect/MemRef/elide-reinterpret-cast-load.mlir](mlir/test/Dialect/MemRef/elide-reinterpret-cast-load.mlir)
- [mlir/test/Dialect/MemRef/invalid.mlir](mlir/test/Dialect/MemRef/invalid.mlir)
- [mlir/test/Dialect/SCF/canonicalize.mlir](mlir/test/Dialect/SCF/canonicalize.mlir)
- [mlir/test/Dialect/SCF/trip_count.mlir](mlir/test/Dialect/SCF/trip_count.mlir)
- [mlir/test/Dialect/Tensor/canonicalize.mlir](mlir/test/Dialect/Tensor/canonicalize.mlir)
- [mlir/test/Dialect/Tensor/invalid.mlir](mlir/test/Dialect/Tensor/invalid.mlir)
- [mlir/test/Dialect/Tensor/ops.mlir](mlir/test/Dialect/Tensor/ops.mlir)
- [mlir/test/Dialect/Vector/canonicalize.mlir](mlir/test/Dialect/Vector/canonicalize.mlir)
- [mlir/test/Dialect/Vector/invalid.mlir](mlir/test/Dialect/Vector/invalid.mlir)
- [mlir/test/Dialect/Vector/vector-transferop-opt.mlir](mlir/test/Dialect/Vector/vector-transferop-opt.mlir)
- [mlir/test/Pass/ir-printing-always-use-aliases.mlir](mlir/test/Pass/ir-printing-always-use-aliases.mlir)
- [mlir/test/mlir-tblgen/op-attribute.td](mlir/test/mlir-tblgen/op-attribute.td)
- [mlir/test/mlir-tblgen/op-decl-and-defs.td](mlir/test/mlir-tblgen/op-decl-and-defs.td)
- [mlir/test/mlir-tblgen/op-operand.td](mlir/test/mlir-tblgen/op-operand.td)
- [mlir/test/tblgen-lsp-server/value-references.test](mlir/test/tblgen-lsp-server/value-references.test)
- [mlir/tools/mlir-tblgen/OpDefinitionsGen.cpp](mlir/tools/mlir-tblgen/OpDefinitionsGen.cpp)
- [mlir/tools/mlir-tblgen/OpFormatGen.h](mlir/tools/mlir-tblgen/OpFormatGen.h)
- [mlir/tools/mlir-tblgen/OpGenHelpers.cpp](mlir/tools/mlir-tblgen/OpGenHelpers.cpp)
- [mlir/unittests/IR/PatternMatchTest.cpp](mlir/unittests/IR/PatternMatchTest.cpp)
- [utils/bazel/llvm-project-overlay/clang/BUILD.bazel](utils/bazel/llvm-project-overlay/clang/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/clang/unittests/BUILD.bazel](utils/bazel/llvm-project-overlay/clang/unittests/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/flang/lib/Optimizer/HLFIR/Transforms/BUILD.bazel](utils/bazel/llvm-project-overlay/flang/lib/Optimizer/HLFIR/Transforms/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/flang/lib/Optimizer/OpenACC/Support/BUILD.bazel](utils/bazel/llvm-project-overlay/flang/lib/Optimizer/OpenACC/Support/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/flang/lib/Optimizer/OpenACC/Transforms/BUILD.bazel](utils/bazel/llvm-project-overlay/flang/lib/Optimizer/OpenACC/Transforms/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/flang/unittests/BUILD.bazel](utils/bazel/llvm-project-overlay/flang/unittests/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/lldb/BUILD.bazel](utils/bazel/llvm-project-overlay/lldb/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/lldb/source/Plugins/BUILD.bazel](utils/bazel/llvm-project-overlay/lldb/source/Plugins/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/lldb/source/Plugins/plugin_config.bzl](utils/bazel/llvm-project-overlay/lldb/source/Plugins/plugin_config.bzl)
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/test/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/test/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/test/Dialect/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/test/Dialect/BUILD.bazel)

</details>



## Purpose and Scope

This document describes the MLIR (Multi-Level Intermediate Representation) framework and the supporting infrastructure used to build and deploy the LLVM project. This includes the Bazel and CMake build systems, TableGen-based code generation, IR translation and import pipelines, and runtime libraries like `llvm-libc`.

MLIR is a modular compiler infrastructure designed to address software fragmentation, improve compilation speed, and enable domain-specific optimizations through extensible dialects.

* For detailed information about MLIR dialects, TableGen code generation (`mlir-tblgen`), the C API, Python bindings with `nanobind`, and the Bazel build overlay system, see [MLIR Dialects and Bazel Build System](#6.1).
* For GPU and accelerator dialects such as OpenACC, NVVM/ROCDL, and Intel XeGPU workgroup/subgroup distribution, see [MLIR GPU and Accelerator Dialects](#6.2).
* For the `llvm-libc` math library implementation, FPUtil bit-level manipulation, Unicode utilities, and the `hdrgen` system, see [LLVM libc Math Library](#6.3).

*Sources:*
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-28]()

---

## MLIR Framework Architecture

The MLIR framework is structured around a flexible core intermediate representation and an extensible dialect ecosystem. The foundational abstractions are defined in the `IR` library and exposed via C++ classes and TableGen definitions.

### Core IR and Dialect System

The core IR is built upon four primary abstractions: `mlir::Operation`, `mlir::Type`, `mlir::Attribute`, and `mlir::Region` containing `mlir::Block` structures. The `Builtin` dialect establishes the fundamental types, locations, and attributes (such as `BuiltinAttributes.td` and `BuiltinTypes.td`) required by all dialects. For deeper details on specific dialects like Arith, Tensor, MemRef, SCF, Linalg, and Vector, see [MLIR Dialects and Bazel Build System](#6.1).

| Component | Description | Key Code Entities |
|-----------|-------------|-------------------|
| **Operations** | Computational units with operands, results, regions, and attributes | `mlir::Operation`, `OpBaseTdFiles` [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:109-109]() |
| **Types** | Strong typing system including integer, float, memref, and tensor types | `mlir::Type`, `BuiltinTypes.td` [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:173-173]() |
| **Attributes** | Compile-time constant values attached to operations | `mlir::Attribute`, `BuiltinAttributes.td` [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:168-168]() |
| **Regions** | Hierarchical control-flow nesting structures | `mlir::Region`, `mlir::Block`, `scf::ForOp` [mlir/lib/Dialect/SCF/IR/SCF.cpp:89-89]() |
| **Bytecode** | Efficient binary serialization format for MLIR modules | `BuiltinDialectBytecode.td` [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:188-194]() |

*Sources:*
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:164-184]()
- [mlir/lib/Dialect/SCF/IR/SCF.cpp:79-92]()

### TableGen Code Generation Infrastructure

MLIR relies heavily on `mlir-tblgen` to process declarative `.td` specifications and generate C++ boilerplate. This includes dialect definitions, operation verifiers, builders, and parser/printer methods. For complete documentation on TableGen-based generation for attributes, types, and operations, refer to [MLIR Dialects and Bazel Build System](#6.1).

```mermaid
graph TB
    subgraph "InputSpace"
        TD["BuiltinDialect.td<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:165-174]"]
        ATTR["BuiltinAttributes.td<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:168-168]"]
        OP_FORMAT_TD["OpAsmInterface.td<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:128-128]"]
    end
    
    subgraph "Tooling"
        TBL["mlir-tblgen<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:107-107]"]
    end
    
    subgraph "CodeEntitySpace"
        HDR["BuiltinDialect.h.inc<br/>(-gen-dialect-decls)"]
        CPP["BuiltinDialect.cpp.inc<br/>(-gen-dialect-defs)"]
        OP_ASM_H_INC["OpAsmOpInterface.h.inc<br/>(-gen-op-interface-decls)"]
    end
    
    TD --> TBL
    ATTR --> TBL
    OP_FORMAT_TD --> TBL
    TBL --> HDR
    TBL --> CPP
    TBL --> OP_ASM_H_INC
```
*Diagram: TableGen generation pipeline bridging declarative `.td` files to C++ generated include headers.*

*Sources:*
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:107-140]()
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:165-203]()

---

## Build System Infrastructure (Bazel and CMake)

The LLVM project supports dual build systems: the primary CMake system and an extensive Bazel overlay located under `utils/bazel/llvm-project-overlay/`. The Bazel build system provides fine-grained dependency tracking, hermetic builds, and parallel test execution via `lit`.

### Bazel Build Targets and Configuration

The Bazel configuration defines top-level targets for building MLIR libraries, tools, and test suites. The configuration rules manage settings like `enable_cuda` and expensive pattern checks [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:44-62]. For further details on the Bazel build overlay and C API / Python bindings, see [MLIR Dialects and Bazel Build System](#6.1).

| Bazel Target | Purpose | Code Reference |
|--------------|---------|----------------|
| `:config` | Generates `mlir-config.h` configuration header | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:84-89]() |
| `:mlir-tblgen` | TableGen code generator executable | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:107-107]() |
| `BuiltinDialectIncGen` | Generates Builtin dialect declarations and definitions | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:197-203]() |

```mermaid
graph LR
    subgraph "BazelTargets"
        CFG[":config<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:84-89]"]
        INC["BuiltinDialectIncGen<br/>[utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:197-203]"]
    end
    
    subgraph "GeneratedArtifacts"
        H1["include/mlir/Config/mlir-config.h"]
        H2["include/mlir/IR/BuiltinDialect.h.inc"]
    end
    
    CFG --> H1
    INC --> H2
```
*Diagram: Mapping Bazel build rules to generated source headers.*

*Sources:*
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:64-89]()
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:197-203]()

---

## LLVM IR Translation and Memory Optimization

MLIR provides robust bi-directional translation between the LLVM dialect and classic LLVM IR via `ModuleImport` and `ModuleTranslation`. Additionally, optimization passes like memory slot promotion bridge high-level memory allocations to SSA values.

### LLVM IR Import and Export

The `ModuleImport` class imports LLVM IR modules into MLIR's LLVM dialect, mapping instructions, metadata, and debug info. Conversely, `ModuleTranslation` translates MLIR LLVM dialect operations back into LLVM IR. For details on how imports, translations, and Arith dialect canonicalizations are structured, see [MLIR Dialects and Bazel Build System](#6.1).

```mermaid
graph TB
    subgraph "InputSpace"
        LLVM_IR_MODULE["LLVM IR Module (.ll)"]
        MLIR_LLVM_DIALECT["MLIR LLVM Dialect Ops"]
    end
    
    subgraph "TranslationComponents"
        MODULE_IMPORT["ModuleImport"]
        MODULE_TRANSLATION["ModuleTranslation"]
    end
    
    subgraph "OutputSpace"
        MLIR_MODULE["MLIR Module"]
        LLVM_IR_OUTPUT["LLVM IR Output"]
    end
    
    LLVM_IR_MODULE --> MODULE_IMPORT
    MODULE_IMPORT --> MLIR_MODULE
    MLIR_MODULE --> MODULE_TRANSLATION
    MODULE_TRANSLATION --> LLVM_IR_OUTPUT
```
*Diagram: LLVM IR to MLIR LLVM Dialect translation pipeline.*

*Sources:*
- [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-28]()
- [mlir/lib/Dialect/SCF/IR/SCF.cpp:79-92]()

---

