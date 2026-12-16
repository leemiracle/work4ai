<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/docs/ReleaseNotes.md](clang/docs/ReleaseNotes.md)
- [clang/include/clang/AST/Stmt.h](clang/include/clang/AST/Stmt.h)
- [clang/include/clang/Basic/BuiltinHeaders.def](clang/include/clang/Basic/BuiltinHeaders.def)
- [clang/include/clang/Basic/DiagnosticASTKinds.td](clang/include/clang/Basic/DiagnosticASTKinds.td)
- [clang/lib/AST/ByteCode/Compiler.cpp](clang/lib/AST/ByteCode/Compiler.cpp)
- [clang/lib/AST/ByteCode/Interp.cpp](clang/lib/AST/ByteCode/Interp.cpp)
- [clang/lib/AST/ByteCode/Interp.h](clang/lib/AST/ByteCode/Interp.h)
- [clang/lib/AST/ByteCode/InterpBuiltin.cpp](clang/lib/AST/ByteCode/InterpBuiltin.cpp)
- [clang/lib/AST/ByteCode/InterpHelpers.h](clang/lib/AST/ByteCode/InterpHelpers.h)
- [clang/lib/AST/ByteCode/MemberPointer.h](clang/lib/AST/ByteCode/MemberPointer.h)
- [clang/lib/AST/ByteCode/Opcodes.td](clang/lib/AST/ByteCode/Opcodes.td)
- [clang/lib/AST/ByteCode/Pointer.cpp](clang/lib/AST/ByteCode/Pointer.cpp)
- [clang/lib/AST/ByteCode/Pointer.h](clang/lib/AST/ByteCode/Pointer.h)
- [clang/lib/AST/ExprConstant.cpp](clang/lib/AST/ExprConstant.cpp)
- [clang/lib/AST/JSONNodeDumper.cpp](clang/lib/AST/JSONNodeDumper.cpp)
- [clang/lib/AST/Stmt.cpp](clang/lib/AST/Stmt.cpp)
- [clang/lib/Sema/SemaChecking.cpp](clang/lib/Sema/SemaChecking.cpp)
- [clang/test/AST/ByteCode/builtin-functions.cpp](clang/test/AST/ByteCode/builtin-functions.cpp)
- [clang/test/AST/ByteCode/cxx23.cpp](clang/test/AST/ByteCode/cxx23.cpp)
- [clang/test/AST/ByteCode/records.cpp](clang/test/AST/ByteCode/records.cpp)
- [clang/test/Analysis/cstring-syntax.c](clang/test/Analysis/cstring-syntax.c)
- [clang/test/Analysis/std-c-library-functions-arg-constraints.c](clang/test/Analysis/std-c-library-functions-arg-constraints.c)
- [clang/test/Analysis/stream-noopen.c](clang/test/Analysis/stream-noopen.c)
- [clang/test/CodeGen/AArch64/fpm-helpers.c](clang/test/CodeGen/AArch64/fpm-helpers.c)
- [clang/test/CodeGen/pr4349.c](clang/test/CodeGen/pr4349.c)
- [clang/test/Driver/print-supported-extensions-riscv.c](clang/test/Driver/print-supported-extensions-riscv.c)
- [clang/test/Driver/riscv-profiles.c](clang/test/Driver/riscv-profiles.c)
- [clang/test/Preprocessor/riscv-target-features.c](clang/test/Preprocessor/riscv-target-features.c)
- [clang/test/Sema/aarch64-fpm-helpers.c](clang/test/Sema/aarch64-fpm-helpers.c)
- [clang/test/Sema/attr-diagnose-as-builtin.c](clang/test/Sema/attr-diagnose-as-builtin.c)
- [clang/test/Sema/builtins.c](clang/test/Sema/builtins.c)
- [clang/test/Sema/warn-fortify-source.c](clang/test/Sema/warn-fortify-source.c)
- [clang/test/Sema/warn-strlcpycat-size.c](clang/test/Sema/warn-strlcpycat-size.c)
- [clang/test/SemaCXX/new-delete.cpp](clang/test/SemaCXX/new-delete.cpp)
- [clang/test/SemaCXX/vector-shuffle.cpp](clang/test/SemaCXX/vector-shuffle.cpp)
- [clang/utils/TableGen/NeonEmitter.cpp](clang/utils/TableGen/NeonEmitter.cpp)
- [lld/test/ELF/riscv-attributes.s](lld/test/ELF/riscv-attributes.s)
- [llvm/docs/LangRef.md](llvm/docs/LangRef.md)
- [llvm/docs/RISCVUsage.md](llvm/docs/RISCVUsage.md)
- [llvm/docs/ReleaseNotes.md](llvm/docs/ReleaseNotes.md)
- [llvm/include/llvm/AsmParser/LLToken.h](llvm/include/llvm/AsmParser/LLToken.h)
- [llvm/include/llvm/Bitcode/LLVMBitCodes.h](llvm/include/llvm/Bitcode/LLVMBitCodes.h)
- [llvm/include/llvm/IR/Instructions.h](llvm/include/llvm/IR/Instructions.h)
- [llvm/include/llvm/IR/ModuleSummaryIndex.h](llvm/include/llvm/IR/ModuleSummaryIndex.h)
- [llvm/include/llvm/IR/Verifier.h](llvm/include/llvm/IR/Verifier.h)
- [llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h](llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h)
- [llvm/lib/Analysis/InlineCost.cpp](llvm/lib/Analysis/InlineCost.cpp)
- [llvm/lib/Analysis/ModuleSummaryAnalysis.cpp](llvm/lib/Analysis/ModuleSummaryAnalysis.cpp)
- [llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp](llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp)
- [llvm/lib/AsmParser/LLLexer.cpp](llvm/lib/AsmParser/LLLexer.cpp)
- [llvm/lib/AsmParser/LLParser.cpp](llvm/lib/AsmParser/LLParser.cpp)
- [llvm/lib/Bitcode/Reader/BitcodeReader.cpp](llvm/lib/Bitcode/Reader/BitcodeReader.cpp)
- [llvm/lib/Bitcode/Writer/BitcodeWriter.cpp](llvm/lib/Bitcode/Writer/BitcodeWriter.cpp)
- [llvm/lib/IR/AsmWriter.cpp](llvm/lib/IR/AsmWriter.cpp)
- [llvm/lib/IR/Verifier.cpp](llvm/lib/IR/Verifier.cpp)
- [llvm/lib/Support/RISCVISAUtils.cpp](llvm/lib/Support/RISCVISAUtils.cpp)
- [llvm/lib/Target/RISCV/RISCVFeatures.td](llvm/lib/Target/RISCV/RISCVFeatures.td)
- [llvm/lib/Target/RISCV/RISCVProfiles.td](llvm/lib/Target/RISCV/RISCVProfiles.td)
- [llvm/lib/Target/RISCV/RISCVSystemOperands.td](llvm/lib/Target/RISCV/RISCVSystemOperands.td)
- [llvm/lib/TargetParser/RISCVISAInfo.cpp](llvm/lib/TargetParser/RISCVISAInfo.cpp)
- [llvm/lib/Transforms/IPO/FunctionImport.cpp](llvm/lib/Transforms/IPO/FunctionImport.cpp)
- [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp](llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp)
- [llvm/lib/Transforms/IPO/SCCP.cpp](llvm/lib/Transforms/IPO/SCCP.cpp)
- [llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll](llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll)
- [llvm/test/Assembler/flags.ll](llvm/test/Assembler/flags.ll)
- [llvm/test/Assembler/thinlto-summary.ll](llvm/test/Assembler/thinlto-summary.ll)
- [llvm/test/Bitcode/compatibility.ll](llvm/test/Bitcode/compatibility.ll)
- [llvm/test/Bitcode/flags.ll](llvm/test/Bitcode/flags.ll)
- [llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll](llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll)
- [llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll](llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll)
- [llvm/test/CodeGen/RISCV/attributes.ll](llvm/test/CodeGen/RISCV/attributes.ll)
- [llvm/test/CodeGen/RISCV/features-info.ll](llvm/test/CodeGen/RISCV/features-info.ll)
- [llvm/test/MC/RISCV/attribute-arch.s](llvm/test/MC/RISCV/attribute-arch.s)
- [llvm/test/MC/RISCV/machine-csr-names.s](llvm/test/MC/RISCV/machine-csr-names.s)
- [llvm/test/MC/RISCV/rvy-build-attributes.s](llvm/test/MC/RISCV/rvy-build-attributes.s)
- [llvm/test/MC/RISCV/supervisor-csr-names.s](llvm/test/MC/RISCV/supervisor-csr-names.s)
- [llvm/test/ThinLTO/X86/distributed_indexes.ll](llvm/test/ThinLTO/X86/distributed_indexes.ll)
- [llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll](llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll)
- [llvm/test/ThinLTO/X86/import_callee_declaration.ll](llvm/test/ThinLTO/X86/import_callee_declaration.ll)
- [llvm/test/ThinLTO/X86/local_name_conflict_var.ll](llvm/test/ThinLTO/X86/local_name_conflict_var.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll](llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import.ll](llvm/test/ThinLTO/X86/memprof-icp-import.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-local.ll](llvm/test/ThinLTO/X86/memprof-icp-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll)
- [llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll](llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll)
- [llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll](llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll)
- [llvm/test/Transforms/SCCP/assume-equality-pointers.ll](llvm/test/Transforms/SCCP/assume-equality-pointers.ll)
- [llvm/test/Verifier/tbaa-cyclic-access-type.ll](llvm/test/Verifier/tbaa-cyclic-access-type.ll)
- [llvm/test/Verifier/tbaa-struct.ll](llvm/test/Verifier/tbaa-struct.ll)
- [llvm/test/Verifier/va_arg-aggregate.ll](llvm/test/Verifier/va_arg-aggregate.ll)
- [llvm/test/tools/llvm-objdump/ELF/RISCV/unknown-arch-attr.test](llvm/test/tools/llvm-objdump/ELF/RISCV/unknown-arch-attr.test)
- [llvm/unittests/Bitcode/BitReaderTest.cpp](llvm/unittests/Bitcode/BitReaderTest.cpp)
- [llvm/unittests/TargetParser/RISCVISAInfoTest.cpp](llvm/unittests/TargetParser/RISCVISAInfoTest.cpp)
- [mlir/include/mlir/Target/LLVMIR/ModuleImport.h](mlir/include/mlir/Target/LLVMIR/ModuleImport.h)
- [mlir/test/Target/LLVMIR/Import/function-metadata.ll](mlir/test/Target/LLVMIR/Import/function-metadata.ll)
- [mlir/test/Target/LLVMIR/Import/global-variables.ll](mlir/test/Target/LLVMIR/Import/global-variables.ll)
- [mlir/test/Target/LLVMIR/Import/import-failure.ll](mlir/test/Target/LLVMIR/Import/import-failure.ll)

</details>



The LLVM Project is a modular compiler infrastructure that transforms source code written in multiple languages (such as C, C++, Fortran, CUDA, OpenCL, HLSL) into optimized machine code for a wide range of hardware targets [llvm/docs/ReleaseNotes.md:17-23](). This page provides a high-level overview of the entire compilation pipeline, describing how source code moves through frontends, intermediate representations, optimization passes, and backend code generation, along with an introduction to the main components and key supporting tools [llvm/docs/LangRef.md:10-16]().

For in-depth instructions on how to build LLVM using CMake or Bazel, details on build configuration, test workflows, and runtimes, see [Getting Started and Build System](#1.1). For extensive documentation of LLVM IR, the core IR classes, verification, and the link-time optimization framework, see [LLVM IR Reference and Core IR Infrastructure](#1.2).

Sources: [llvm/docs/ReleaseNotes.md:17-23](), [llvm/docs/LangRef.md:10-16]()

## Compilation Pipeline Architecture

LLVM employs a classic multi-stage compiler architecture consisting of frontends that parse source code into intermediate representations, a middle-end optimizer that performs platform-independent transformations, and target-specific backends that emit machine code [llvm/docs/LangRef.md:10-15]().

For C-family languages, the primary frontend is **Clang**, which translates ASTs into LLVM IR or Clang IR (CIR) [clang/lib/AST/ByteCode/Compiler.cpp:1-25](). For Fortran, **Flang** parses source files and lowers them via Fortran IR (FIR) [clang/lib/AST/ByteCode/Interp.cpp:1-20]().

Diagram: Compilation Pipeline Dataflow and Subsystems
```mermaid
graph TB
    subgraph Frontends
        Clang["clang_CompilerInstance"]
        Flang["flang_CompilerInvocation"]
    end
    
    subgraph Frontend_Infrastructure
        Parser["clang_Parser"]
        AST["clang_ASTContext"]
        Sema["clang_Sema"]
    end
    
    subgraph Intermediate_Representations
        CIR["mlir_ModuleOp_CIR"]
        FIR["mlir_ModuleOp_FIR"]
        LLVMIR["llvm_Module"]
    end
    
    subgraph LLVM_Middle_End
        PassManager["llvm_PassBuilder"]
        LoopVectorizer["llvm_LoopVectorizePass"]
        InstCombine["llvm_InstCombinePass"]
    end
    
    subgraph Target_Backends
        ISel["llvm_SelectionDAGISel"]
        X86["llvm_X86TargetLowering"]
        RISCV["llvm_RISCVTargetLowering"]
        AArch64["llvm_AArch64TargetLowering"]
    end

    Clang --> Parser
    Flang --> Parser
    Parser --> AST
    AST --> Sema
    
    Sema --> CIR
    Sema --> LLVMIR
    AST --> FIR
    
    CIR --> LLVMIR
    FIR --> LLVMIR
    
    LLVMIR --> PassManager
    PassManager --> LoopVectorizer
    PassManager --> InstCombine
    
    LoopVectorizer --> ISel
    InstCombine --> ISel
    
    ISel --> X86
    ISel --> RISCV
    ISel --> AArch64
```

Sources: [clang/lib/AST/ByteCode/Compiler.cpp:1-25](), [llvm/docs/LangRef.md:10-15]()

## Clang Frontend

The Clang frontend handles parsing, semantic analysis, and AST construction for C, C++, and Objective-C languages [clang/lib/AST/ByteCode/Interp.cpp:1-25](). Managed by `clang::CompilerInstance`, it coordinates lexing, preprocessing, and the `clang::Sema` semantic analysis layer [clang/lib/Sema/SemaChecking.cpp:1-25]().

Clang supports both traditional IR generation and an MLIR-based Clang Intermediate Representation (CIR) [clang/lib/AST/ByteCode/Interp.h:1-25](). For details on the semantic analysis infrastructure, lifetime safety analysis, driver, and tools, refer to the Clang subsystem sections.

Sources: [clang/lib/AST/ByteCode/Interp.cpp:1-25](), [clang/lib/Sema/SemaChecking.cpp:1-25]()

## LLVM IR and Optimization Passes

LLVM IR (`llvm::Module`) is a typed, SSA-based intermediate representation designed for high-level optimizations and low-level code generation [llvm/docs/LangRef.md:10-18](). The `llvm::Verifier` class validates module well-formedness and SSA invariants [llvm/lib/IR/Verifier.cpp:1-48]().

The optimization pipeline is driven by `llvm::PassBuilder`, applying transformations such as instruction combination, loop vectorization, and memory profiling optimization [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp:1-25](). For details on IR structure, verifier rules, and LTO, see [LLVM IR Reference and Core IR Infrastructure](#1.2).

Diagram: Core IR and Verification Entity Mapping
```mermaid
classDiagram
    class llvm_Module {
        +FunctionList
        +GlobalVariableList
    }
    class llvm_Verifier {
        +bool verifyModule(llvm_Module M)
    }
    class llvm_IRBuilder {
        +Instruction createAdd()
    }
    class llvm_Instruction {
        +Opcode
        +Operands
    }

    llvm_Module --> llvm_Verifier : "verified by"
    llvm_IRBuilder --> llvm_Instruction : "builds instructions"
    llvm_Instruction --> llvm_Module : "belongs to"
```

Sources: [llvm/docs/LangRef.md:10-18](), [llvm/lib/IR/Verifier.cpp:1-48](), [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp:1-25]()

## Backend Code Generation

Backend code generation translates LLVM IR into machine instructions through instruction selection frameworks like `llvm::SelectionDAGISel` and GlobalISel [llvm/docs/ReleaseNotes.md:175-180](). Target-specific lowering is defined by subclasses of `TargetLowering`, such as `llvm::RISCVTargetLowering` [clang/lib/Sema/SemaChecking.cpp:60-85]().

Backends are modular and extensible, supporting targets like X86, AArch64, RISC-V, AMDGPU, and more. For details on instruction selection frameworks and backend architecture, refer to sections 4 and 5.

Diagram: Backend Instruction Selection and Lowering Entities
```mermaid
classDiagram
    class llvm_Module {
        +FunctionList
        +GlobalVariableList
    }
    class llvm_Verifier {
        +bool verifyModule(llvm_Module M)
    }
    class llvm_SelectionDAGISel {
        +void SelectInstructions()
    }
    class llvm_RISCVTargetLowering {
        +LowerRISCVTargetSpecific()
    }

    llvm_Module --> llvm_Verifier : "verified by"
    llvm_Module --> llvm_SelectionDAGISel : "lowered by"
    llvm_SelectionDAGISel --> llvm_RISCVTargetLowering : "uses target lowering"
```

Sources: [llvm/docs/ReleaseNotes.md:175-180](), [llvm/lib/IR/Verifier.cpp:1-48]()

## Supporting Components and Tools

The LLVM project includes a wide ecosystem of tools and libraries including MLIR infrastructure, the LLD linker, LLDB debugger, compiler-rt sanitizers, libc++, and Flang [llvm/docs/ReleaseNotes.md:17-35](). These components provide complete toolchain capabilities across diverse platforms.

Sources: [llvm/docs/ReleaseNotes.md:17-35]()

---

This overview page introduces the major subsystems of the LLVM project, illustrating how the components relate and interact. For detailed technical documentation on each area, please refer to the child pages listed in the wiki table of contents.

---

