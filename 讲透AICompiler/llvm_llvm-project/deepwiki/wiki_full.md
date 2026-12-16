# Page: Overview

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

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/libcxx-benchmark-cron.yml](.github/workflows/libcxx-benchmark-cron.yml)
- [.github/workflows/libcxx-lnt-pipeline-libstdcxx.yml](.github/workflows/libcxx-lnt-pipeline-libstdcxx.yml)
- [.github/workflows/libcxx-lnt-pipeline.yml](.github/workflows/libcxx-lnt-pipeline.yml)
- [.github/workflows/libcxx-lnt-refine-commits.yml](.github/workflows/libcxx-lnt-refine-commits.yml)
- [.github/workflows/libcxx-pr-benchmark.yml](.github/workflows/libcxx-pr-benchmark.yml)
- [.github/workflows/libcxx-pr-conformance-tests.yaml](.github/workflows/libcxx-pr-conformance-tests.yaml)
- [.github/workflows/libcxx-pr-test-tools.yml](.github/workflows/libcxx-pr-test-tools.yml)
- [.github/workflows/libcxx-run-ab-benchmarks.yml](.github/workflows/libcxx-run-ab-benchmarks.yml)
- [.github/workflows/libcxx-run-benchmarks.yml](.github/workflows/libcxx-run-benchmarks.yml)
- [.github/workflows/libcxx-run-libstdcxx-benchmarks.yml](.github/workflows/libcxx-run-libstdcxx-benchmarks.yml)
- [.github/workflows/lnt-submit.requirements.lock.txt](.github/workflows/lnt-submit.requirements.lock.txt)
- [.github/workflows/lnt-submit.requirements.txt](.github/workflows/lnt-submit.requirements.txt)
- [.github/workflows/lnt-submit.yml](.github/workflows/lnt-submit.yml)
- [libcxx/test/configs/installed-libc++.cfg.in](libcxx/test/configs/installed-libc++.cfg.in)
- [libcxx/utils/ci/lnt/README.md](libcxx/utils/ci/lnt/README.md)
- [libcxx/utils/ci/lnt/common.py](libcxx/utils/ci/lnt/common.py)
- [libcxx/utils/ci/lnt/detect-changepoints](libcxx/utils/ci/lnt/detect-changepoints)
- [libcxx/utils/ci/lnt/dispatch-benchmarks](libcxx/utils/ci/lnt/dispatch-benchmarks)
- [libcxx/utils/ci/lnt/machines.json](libcxx/utils/ci/lnt/machines.json)
- [libcxx/utils/ci/lnt/plan-benchmarks](libcxx/utils/ci/lnt/plan-benchmarks)
- [libcxx/utils/ci/lnt/requirements.txt](libcxx/utils/ci/lnt/requirements.txt)
- [libcxx/utils/ci/lnt/run-benchmarks](libcxx/utils/ci/lnt/run-benchmarks)
- [libcxx/utils/ci/lnt/run-libstdcxx-benchmarks](libcxx/utils/ci/lnt/run-libstdcxx-benchmarks)
- [libcxx/utils/ci/lnt/schemas/libcxx.json](libcxx/utils/ci/lnt/schemas/libcxx.json)
- [libcxx/utils/ci/lnt/schemas/libstdcxx.json](libcxx/utils/ci/lnt/schemas/libstdcxx.json)
- [libcxx/utils/ci/lnt/select-anchor-commits](libcxx/utils/ci/lnt/select-anchor-commits)
- [libcxx/utils/ci/run-buildbot](libcxx/utils/ci/run-buildbot)
- [libcxx/utils/test-at-commit](libcxx/utils/test-at-commit)
- [llvm/cmake/config-ix.cmake](llvm/cmake/config-ix.cmake)
- [llvm/docs/CommandLine.md](llvm/docs/CommandLine.md)
- [llvm/include/llvm/ADT/BoolOrDefault.h](llvm/include/llvm/ADT/BoolOrDefault.h)
- [llvm/include/llvm/Config/config.h.cmake](llvm/include/llvm/Config/config.h.cmake)
- [llvm/include/llvm/Option/LibraryOptions.h](llvm/include/llvm/Option/LibraryOptions.h)
- [llvm/include/llvm/Option/LibraryOptions.td](llvm/include/llvm/Option/LibraryOptions.td)
- [llvm/include/llvm/Support/CommandLine.h](llvm/include/llvm/Support/CommandLine.h)
- [llvm/include/llvm/TargetParser/CMakeLists.txt](llvm/include/llvm/TargetParser/CMakeLists.txt)
- [llvm/include/module.install.modulemap](llvm/include/module.install.modulemap)
- [llvm/lib/MC/MCAsmInfo.cpp](llvm/lib/MC/MCAsmInfo.cpp)
- [llvm/lib/MC/MCAsmInfoXCOFF.cpp](llvm/lib/MC/MCAsmInfoXCOFF.cpp)
- [llvm/lib/MC/MCCLOptions.cpp](llvm/lib/MC/MCCLOptions.cpp)
- [llvm/lib/MC/MCCLOptions.h](llvm/lib/MC/MCCLOptions.h)
- [llvm/lib/MC/MCCLOptions.td](llvm/lib/MC/MCCLOptions.td)
- [llvm/lib/MC/MCLFI.cpp](llvm/lib/MC/MCLFI.cpp)
- [llvm/lib/MC/MCSchedule.cpp](llvm/lib/MC/MCSchedule.cpp)
- [llvm/lib/MC/MCTargetOptions.cpp](llvm/lib/MC/MCTargetOptions.cpp)
- [llvm/lib/Option/LibraryOptions.cpp](llvm/lib/Option/LibraryOptions.cpp)
- [llvm/lib/Support/CommandLine.cpp](llvm/lib/Support/CommandLine.cpp)
- [llvm/lib/Support/PrettyStackTrace.cpp](llvm/lib/Support/PrettyStackTrace.cpp)
- [llvm/lib/Support/Valgrind.cpp](llvm/lib/Support/Valgrind.cpp)
- [llvm/lib/Target/AArch64/AArch64TargetParserDef.td](llvm/lib/Target/AArch64/AArch64TargetParserDef.td)
- [llvm/lib/Target/ARM/ARMSubtarget.h](llvm/lib/Target/ARM/ARMSubtarget.h)
- [llvm/lib/Target/ARM/CMakeLists.txt](llvm/lib/Target/ARM/CMakeLists.txt)
- [llvm/lib/Target/PowerPC/PPCTargetParserDef.td](llvm/lib/Target/PowerPC/PPCTargetParserDef.td)
- [llvm/test/MC/AArch64/LFI/abi-note.s](llvm/test/MC/AArch64/LFI/abi-note.s)
- [llvm/test/MC/X86/LFI/abi-note.s](llvm/test/MC/X86/LFI/abi-note.s)
- [llvm/tools/llc/CMakeLists.txt](llvm/tools/llc/CMakeLists.txt)
- [llvm/tools/llc/lib/CMakeLists.txt](llvm/tools/llc/lib/CMakeLists.txt)
- [llvm/tools/llc/lib/NewPMDriver.h](llvm/tools/llc/lib/NewPMDriver.h)
- [llvm/tools/llc/llc.cpp](llvm/tools/llc/llc.cpp)
- [llvm/unittests/Option/LibraryOptionsTest.cpp](llvm/unittests/Option/LibraryOptionsTest.cpp)
- [llvm/unittests/Option/LibraryOpts.td](llvm/unittests/Option/LibraryOpts.td)
- [llvm/unittests/Support/CommandLineTest.cpp](llvm/unittests/Support/CommandLineTest.cpp)
- [llvm/utils/TableGen/Basic/OptionParserEmitter.cpp](llvm/utils/TableGen/Basic/OptionParserEmitter.cpp)
- [llvm/utils/gn/build/BUILD.gn](llvm/utils/gn/build/BUILD.gn)
- [llvm/utils/gn/build/BUILDCONFIG.gn](llvm/utils/gn/build/BUILDCONFIG.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn)
- [llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn](llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn)
- [llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn](llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/include/BUILD.gn](llvm/utils/gn/secondary/libcxx/include/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/src/BUILD.gn](llvm/utils/gn/secondary/libcxx/src/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/include/llvm/Config/BUILD.gn](llvm/utils/gn/secondary/llvm/include/llvm/Config/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/include/llvm/TargetParser/BUILD.gn](llvm/utils/gn/secondary/llvm/include/llvm/TargetParser/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/Target/ARM/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/Target/ARM/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/Target/ARM/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/Target/ARM/BUILD.gn)
- [mlir/test/Dialect/SparseTensor/external_direct.mlir](mlir/test/Dialect/SparseTensor/external_direct.mlir)
- [utils/bazel/.bazelrc](utils/bazel/.bazelrc)
- [utils/bazel/.bazelversion](utils/bazel/.bazelversion)
- [utils/bazel/MODULE.bazel](utils/bazel/MODULE.bazel)
- [utils/bazel/MODULE.bazel.lock](utils/bazel/MODULE.bazel.lock)
- [utils/bazel/README.md](utils/bazel/README.md)
- [utils/bazel/extensions.bzl](utils/bazel/extensions.bzl)
- [utils/bazel/linux_uapi.bzl](utils/bazel/linux_uapi.bzl)
- [utils/bazel/llvm-project-overlay/lld/test/BUILD.bazel](utils/bazel/llvm-project-overlay/lld/test/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/llvm/BUILD.bazel](utils/bazel/llvm-project-overlay/llvm/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/llvm/config.bzl](utils/bazel/llvm-project-overlay/llvm/config.bzl)
- [utils/bazel/llvm-project-overlay/llvm/include/llvm/Config/config.h](utils/bazel/llvm-project-overlay/llvm/include/llvm/Config/config.h)
- [utils/bazel/llvm-project-overlay/llvm/lit_test.bzl](utils/bazel/llvm-project-overlay/llvm/lit_test.bzl)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch2/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch2/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch3/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch3/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch4/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch4/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch5/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch5/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch6/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch6/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch7/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/toy/Ch7/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/mlir/examples/transform/Ch2/BUILD.bazel](utils/bazel/llvm-project-overlay/mlir/examples/transform/Ch2/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/third-party/BUILD.bazel](utils/bazel/llvm-project-overlay/third-party/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/third-party/cc_library_wrapper.bzl](utils/bazel/llvm-project-overlay/third-party/cc_library_wrapper.bzl)
- [utils/bazel/llvm_configs/config.h.cmake](utils/bazel/llvm_configs/config.h.cmake)
- [utils/bazel/tools/compile_commands/BUILD.bazel](utils/bazel/tools/compile_commands/BUILD.bazel)
- [utils/bazel/tools/compile_commands/build.patch](utils/bazel/tools/compile_commands/build.patch)
- [utils/bazel/tools/compile_commands/generate_compile_commands.patch](utils/bazel/tools/compile_commands/generate_compile_commands.patch)

</details>



This page documents the multi-faceted build infrastructure of the LLVM project, covering CMake, Bazel, and GN build systems, the management of top-level directories (`runtimes/` and `cmake/`), CI/CD release workflows, and the test execution framework.

---

## 1. CMake Build System and Core Directories

CMake serves as the primary and central build system for LLVM and its related projects. It coordinates subprojects such as Clang, LLD, MLIR, and target-specific runtime libraries (e.g., libc++, compiler-rt). The build is hierarchically organized, and key orchestrations occur in `llvm/CMakeLists.txt` and `llvm/runtimes/CMakeLists.txt` [llvm/CMakeLists.txt:1-138](), [llvm/runtimes/CMakeLists.txt:1-54]().

### 1.1 Project vs. Runtime Builds

LLVM's build process distinguishes _projects_ from _runtimes_:

- **Projects** represent compiler tools and frontends, built using the system's native or configured host compiler. These include projects like `clang`, `lld`, `bolt`, `mlir`, and more. The list of enabled projects is controlled via the `LLVM_ENABLE_PROJECTS` CMake variable, which is a semicolon-separated list [llvm/CMakeLists.txt:1-138]().

- **Runtimes** are libraries that are compiled by the newly built Clang compiler itself rather than the host compiler. These include libraries like `libc`, `libcxx`, `libcxxabi`, `compiler-rt`, and `openmp`. The runtimes build is orchestrated in the secondary pass within the `runtimes` directory and controlled via the `LLVM_ENABLE_RUNTIMES` variable [llvm/runtimes/CMakeLists.txt:1-54]().

This separation ensures a clean bootstrap process and proper dependencies between the frontend compiler and runtime libraries.

### 1.2 Top-Level Directories: `cmake/` and `runtimes/`

- **`cmake/` directory**: Contains common, reusable CMake modules used by LLVM and its subprojects. This includes core build logic such as option handling, policy definitions, and external project integration. For example, `HandleLLVMOptions.cmake` manages global options and compiler/linker flags consistently across the build [llvm/cmake/modules/HandleLLVMOptions.cmake:1-111](). Other notable modules include `LLVMExternalProjectUtils.cmake` which provides abstractions for adding external or runtimes projects, and `GetTripleCMakeSystemName.cmake` which resolves system triplets.

- **`runtimes/` directory**: Implements the bootstrapping build system for runtimes libraries. It invokes the newly built Clang compiler as a toolchain to build runtime components. The `runtimes/CMakeLists.txt` file uses `LLVMExternalProjectUtils` to define secondary builds for `libcxxabi`, `libcxx`, `compiler-rt`, and others. It supports multi-target builds where runtimes can be built for several target triples indicated by `LLVM_RUNTIME_TARGETS` [llvm/runtimes/CMakeLists.txt:1-54]().

This top-level structure modularizes the build and optimizes bootstrapping correctness for runtime libraries.

Sources: [llvm/CMakeLists.txt:1-138](), [llvm/runtimes/CMakeLists.txt:1-54](), [llvm/cmake/modules/HandleLLVMOptions.cmake:1-111]()

---

### 1.3 Key CMake Options and `HandleLLVMOptions.cmake`

The central module for build configuration interpretation is `HandleLLVMOptions.cmake`. It performs:

- Parsing and setting of essential options for build features (e.g., assertions, LTO, parallel jobs).

- Controls assertion enabling through the `LLVM_ENABLE_ASSERTIONS` option. When set, this not only enables assertions across LLVM but also enforces additional hardening checks in libraries like libc++ and libstdc++ [llvm/cmake/modules/HandleLLVMOptions.cmake:113-154]().

- Controls Link-Time Optimization (`LLVM_ENABLE_LTO`), which can be set to `Thin`, `Full`, or disabled. This allows fine-grained control of global optimization across units [llvm/cmake/modules/HandleLLVMOptions.cmake:32-33]().

- Sets parallel job limits for compilation, linking, and tablegen generation through `LLVM_PARALLEL_COMPILE_JOBS`, `LLVM_PARALLEL_LINK_JOBS`, and `LLVM_PARALLEL_TABLEGEN_JOBS` respectively. This helps constrain CPU and memory usage especially under the Ninja generator [llvm/cmake/modules/HandleLLVMOptions.cmake:37-111]().

By centralizing these global options, LLVM ensures consistent build behavior regardless of project or runtime boundaries.

Sources: [llvm/cmake/modules/HandleLLVMOptions.cmake:1-154]()

---

## 2. Bazel Build System (Overlay)

LLVM supports the Bazel build system as an overlay layered atop the standard LLVM source tree. This offers an alternative to CMake and GN for users and integrators preferring Bazel's build model.

### 2.1 Core LLVM Bazel Overlay and Configuration

The Bazel overlay lives under `utils/bazel/llvm-project-overlay/` and is structured to expose modular Bazel `BUILD.bazel` files per LLVM subdirectory (e.g., `llvm/`, `clang/`).

Within `utils/bazel/llvm-project-overlay/llvm/BUILD.bazel`, the Bazel targets for LLVM core and its components are declared. These include build flags, platform-specific defines, and dynamic generation of target-related headers:

- The `enum_targets_gen` rules dynamically generate `.def` files such as `Targets.def`, `AsmPrinters.def`, and `AsmParsers.def`, based on the configured `llvm_targets` array [utils/bazel/llvm-project-overlay/llvm/BUILD.bazel:147-204]().

- Platform defines and native architecture macros are computed in `config.bzl`. The `llvm_config_defines` variable maps platform labels (e.g., `//llvm:darwin_arm64`, `//llvm:linux_aarch64`) to C preprocessor defines necessary for platform-specific compilation [utils/bazel/llvm-project-overlay/llvm/config.bzl:1-179]().

This layering ensures the Bazel build reflects the LLVM build target configuration closely.

### 2.2 Clang and MLIR TableGen Integration

Bazel build rules efficiently handle TableGen-based code generation within Clang and MLIR overlays:

- `clang-tblgen` is a Bazel `cc_binary` built from diagnostic description files (`Diagnostic.td`) and TableGen components [utils/bazel/llvm-project-overlay/clang/BUILD.bazel:1-115](). It produces generated C++ includes for diagnostics enums and groups via `gentbl_cc_library` rules.

- MLIR dialects utilize `mlir-tblgen` (`gentbl_cc_library`) rules to automatically generate code for operation definitions, attribute/type specifications, and dialect canonicalizations, facilitating modular dialect development [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-110]().

Sources: [utils/bazel/llvm-project-overlay/llvm/BUILD.bazel:147-204](), [utils/bazel/llvm-project-overlay/llvm/config.bzl:1-179]()

---

## 3. GN Build System

LLVM includes a GN build system that parallels the targets and layout of CMake but is optimized for rapid Chromium-style builds. GN is suitable for developers performing iterative workflows, especially on supported host platforms.

Targets and libraries under GN (`BUILD.gn`) tend to match CMake target boundaries, and GN utilities assist in synchronizing build configurations for multi-toolchain cross-compilation scenarios. For instance, `libcxx/include/BUILD.gn` defines target configurations and header synchronization actions using `write_cmake_config` [llvm/utils/gn/secondary/libcxx/include/BUILD.gn:1-79]().

Sources: [llvm/utils/gn/secondary/libcxx/include/BUILD.gn:1-79]()

---

## 4. CI/CD Workflows and Release Pipelines

LLVM leverages GitHub Actions workflows for Continuous Integration, conformance testing, and Release engineering:

- `.github/workflows/libcxx-pr-conformance-tests.yaml` defines multi-stage conformance test workflows for `libc++`, `libc++abi`, and `libunwind` []. It organizes jobs into smoke tests (Stages 1 & 2) and comprehensive configurations (Stage 3) with matrix expansion across compiler versions and standard revisions [..github/workflows/libcxx-pr-conformance-tests.yaml:1-184]().

- Release engineering workflows prepare, build, package, and upload LLVM release binaries across multiple platforms (Linux, macOS, Windows, ARM variants) using dynamic CMake options.

Sources: [.github/workflows/libcxx-pr-conformance-tests.yaml:1-184]()

---

## 5. Testing Infrastructure and Lit

The LLVM integrated tester, `lit`, combined with `FileCheck`, powers test discovery and execution:

- Tests are invoked using build targets like `ninja check-all` or subsystem-specific targets (`check-llvm`, `check-clang`, etc.).
- `lit.cfg.py` scripts configure test environments, specify test file matching, and establish compiler and runtime dependencies.
- Diagnostic filtering and output verbosity for test failures are managed via environment variables like `FILECHECK_OPTS`.

Sources: [llvm/CMakeLists.txt:1-138]()

---

## 6. Build System Architecture Diagrams

### Diagram 1: CMake Build Data Flow and External Project Add

This diagram bridges the conceptual build orchestration system to concrete CMake functions and modules in the codebase, illustrating the relationship between the LLVM root build configuration, runtime secondary build, and project utilities.

Title: "CMake Build Orchestration and External Project Flow"
```mermaid
graph TD
    RootCMake["llvm/CMakeLists.txt"]
    RuntimesCMake["llvm/runtimes/CMakeLists.txt"]
    ExternalUtils["LLVMExternalProjectUtils.cmake"]
    BuiltinsFunc["builtin_default_target()"]
    RegisterComp["runtime_register_component()"]

    RootCMake --> RuntimesCMake
    RuntimesCMake --> ExternalUtils
    ExternalUtils --> BuiltinsFunc
    ExternalUtils --> RegisterComp

    subgraph CodeEntitySpace ["Code Entity Space"]
        RootCMake
        RuntimesCMake
        ExternalUtils
        BuiltinsFunc
        RegisterComp
    end
```

Sources: [llvm/CMakeLists.txt:1-138](), [llvm/runtimes/CMakeLists.txt:1-54]()

---

### Diagram 2: Bazel Overlay Target Generation Pipeline

This diagram connects high-level Bazel build declarations to their corresponding workspace overlay configurations and rule functions, highlighting how system-level concepts map into Bazel code entities.

Title: "Bazel Overlay Configuration and Target Generation Pipeline"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["System Concept Space"]
        ConfigLayer["Platform and Build Configuration"]
        LlvmOverlay["LLVM Core Overlay"]
        ClangOverlay["Clang Overlay and TableGen"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        ConfigDef["llvm_config_defines @ utils/bazel/llvm-project-overlay/llvm/config.bzl"]
        EnumGen["enum_targets_gen Rule @ utils/bazel/llvm-project-overlay/llvm/BUILD.bazel"]
        TblGen["gentbl_cc_library & clang-tblgen @ utils/bazel/llvm-project-overlay/clang/BUILD.bazel"]
    end
    
    ConfigLayer --> ConfigDef
    LlvmOverlay --> EnumGen
    ClangOverlay --> TblGen
```

Sources: [utils/bazel/llvm-project-overlay/llvm/config.bzl:1-179](), [utils/bazel/llvm-project-overlay/llvm/BUILD.bazel:147-204]()

---

# Summary

- LLVM's primary build system is driven by CMake with strict separation between tool projects and runtimes.
- The `cmake/` and `runtimes/` top-level directories organize shared build modules and runtime bootstrapping.
- `HandleLLVMOptions.cmake` centralizes global option handling including assertions, LTO, and parallelism.
- Bazel is supported via an overlay in `utils/bazel/llvm-project-overlay/`, featuring target definition generation and TableGen integration.
- GN offers a rapid build path with Chromium-style configuration.
- CI/CD is implemented via rich GitHub workflows that automate building, testing, and releasing binaries over multiple platforms.
- Testing infrastructure relies on `lit` and `FileCheck` for integrated, repeatable tests across subprojects.

Sources:  
[llvm/CMakeLists.txt:1-138](), [llvm/runtimes/CMakeLists.txt:1-54](), [llvm/cmake/modules/HandleLLVMOptions.cmake:1-154](),  
[utils/bazel/llvm-project-overlay/llvm/BUILD.bazel:147-204](), [utils/bazel/llvm-project-overlay/llvm/config.bzl:1-179](),  
[llvm/utils/gn/secondary/libcxx/include/BUILD.gn:1-79](),  
[.github/workflows/libcxx-pr-conformance-tests.yaml:1-184]()

---

# Page: LLVM IR Reference and Core IR Infrastructure

# LLVM IR Reference and Core IR Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/lib/CodeGen/CGBuilder.h](clang/lib/CodeGen/CGBuilder.h)
- [clang/test/CodeGenCXX/strict-vtable-pointers.cpp](clang/test/CodeGenCXX/strict-vtable-pointers.cpp)
- [clang/utils/TableGen/ClangDataCollectorsEmitter.cpp](clang/utils/TableGen/ClangDataCollectorsEmitter.cpp)
- [llvm/bindings/ocaml/executionengine/executionengine_ocaml.c](llvm/bindings/ocaml/executionengine/executionengine_ocaml.c)
- [llvm/bindings/ocaml/executionengine/llvm_executionengine.ml](llvm/bindings/ocaml/executionengine/llvm_executionengine.ml)
- [llvm/bindings/ocaml/executionengine/llvm_executionengine.mli](llvm/bindings/ocaml/executionengine/llvm_executionengine.mli)
- [llvm/bindings/ocaml/llvm/llvm.ml](llvm/bindings/ocaml/llvm/llvm.ml)
- [llvm/bindings/ocaml/llvm/llvm.mli](llvm/bindings/ocaml/llvm/llvm.mli)
- [llvm/bindings/ocaml/llvm/llvm_ocaml.c](llvm/bindings/ocaml/llvm/llvm_ocaml.c)
- [llvm/bindings/ocaml/llvm/llvm_ocaml.h](llvm/bindings/ocaml/llvm/llvm_ocaml.h)
- [llvm/bindings/ocaml/target/llvm_target.ml](llvm/bindings/ocaml/target/llvm_target.ml)
- [llvm/bindings/ocaml/target/llvm_target.mli](llvm/bindings/ocaml/target/llvm_target.mli)
- [llvm/bindings/ocaml/target/target_ocaml.c](llvm/bindings/ocaml/target/target_ocaml.c)
- [llvm/docs/LangRef.md](llvm/docs/LangRef.md)
- [llvm/docs/TableGen/BackGuide.md](llvm/docs/TableGen/BackGuide.md)
- [llvm/docs/TableGen/ProgRef.md](llvm/docs/TableGen/ProgRef.md)
- [llvm/include/llvm-c/Core.h](llvm/include/llvm-c/Core.h)
- [llvm/include/llvm/ADT/DenseMap.h](llvm/include/llvm/ADT/DenseMap.h)
- [llvm/include/llvm/AsmParser/LLToken.h](llvm/include/llvm/AsmParser/LLToken.h)
- [llvm/include/llvm/Bitcode/LLVMBitCodes.h](llvm/include/llvm/Bitcode/LLVMBitCodes.h)
- [llvm/include/llvm/CodeGen/AsmPrinter.h](llvm/include/llvm/CodeGen/AsmPrinter.h)
- [llvm/include/llvm/IR/Constant.h](llvm/include/llvm/IR/Constant.h)
- [llvm/include/llvm/IR/Constants.h](llvm/include/llvm/IR/Constants.h)
- [llvm/include/llvm/IR/DerivedTypes.h](llvm/include/llvm/IR/DerivedTypes.h)
- [llvm/include/llvm/IR/IRBuilder.h](llvm/include/llvm/IR/IRBuilder.h)
- [llvm/include/llvm/IR/Instructions.h](llvm/include/llvm/IR/Instructions.h)
- [llvm/include/llvm/IR/ModuleSummaryIndex.h](llvm/include/llvm/IR/ModuleSummaryIndex.h)
- [llvm/include/llvm/IR/Type.h](llvm/include/llvm/IR/Type.h)
- [llvm/include/llvm/IR/ValueHandle.h](llvm/include/llvm/IR/ValueHandle.h)
- [llvm/include/llvm/IR/Verifier.h](llvm/include/llvm/IR/Verifier.h)
- [llvm/include/llvm/SandboxIR/Constant.h](llvm/include/llvm/SandboxIR/Constant.h)
- [llvm/include/llvm/SandboxIR/Context.h](llvm/include/llvm/SandboxIR/Context.h)
- [llvm/include/llvm/SandboxIR/Instruction.h](llvm/include/llvm/SandboxIR/Instruction.h)
- [llvm/include/llvm/SandboxIR/Module.h](llvm/include/llvm/SandboxIR/Module.h)
- [llvm/include/llvm/SandboxIR/Type.h](llvm/include/llvm/SandboxIR/Type.h)
- [llvm/include/llvm/SandboxIR/Utils.h](llvm/include/llvm/SandboxIR/Utils.h)
- [llvm/include/llvm/TableGen/Record.h](llvm/include/llvm/TableGen/Record.h)
- [llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h](llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h)
- [llvm/include/llvm/Transforms/InstCombine/InstCombiner.h](llvm/include/llvm/Transforms/InstCombine/InstCombiner.h)
- [llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/InstrMaps.h](llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/InstrMaps.h)
- [llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Legality.h](llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Legality.h)
- [llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Passes/BundleVec.h](llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Passes/BundleVec.h)
- [llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Passes/LoadStoreVec.h](llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/Passes/LoadStoreVec.h)
- [llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/VecUtils.h](llvm/include/llvm/Transforms/Vectorize/SandboxVectorizer/VecUtils.h)
- [llvm/lib/Analysis/InlineCost.cpp](llvm/lib/Analysis/InlineCost.cpp)
- [llvm/lib/Analysis/ModuleSummaryAnalysis.cpp](llvm/lib/Analysis/ModuleSummaryAnalysis.cpp)
- [llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp](llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp)
- [llvm/lib/AsmParser/LLLexer.cpp](llvm/lib/AsmParser/LLLexer.cpp)
- [llvm/lib/AsmParser/LLParser.cpp](llvm/lib/AsmParser/LLParser.cpp)
- [llvm/lib/Bitcode/Reader/BitcodeReader.cpp](llvm/lib/Bitcode/Reader/BitcodeReader.cpp)
- [llvm/lib/Bitcode/Writer/BitcodeWriter.cpp](llvm/lib/Bitcode/Writer/BitcodeWriter.cpp)
- [llvm/lib/CodeGen/AsmPrinter/DwarfUnit.cpp](llvm/lib/CodeGen/AsmPrinter/DwarfUnit.cpp)
- [llvm/lib/CodeGen/AsmPrinter/DwarfUnit.h](llvm/lib/CodeGen/AsmPrinter/DwarfUnit.h)
- [llvm/lib/IR/AsmWriter.cpp](llvm/lib/IR/AsmWriter.cpp)
- [llvm/lib/IR/Constants.cpp](llvm/lib/IR/Constants.cpp)
- [llvm/lib/IR/Core.cpp](llvm/lib/IR/Core.cpp)
- [llvm/lib/IR/IRBuilder.cpp](llvm/lib/IR/IRBuilder.cpp)
- [llvm/lib/IR/IROptions.td](llvm/lib/IR/IROptions.td)
- [llvm/lib/IR/LLVMContextImpl.h](llvm/lib/IR/LLVMContextImpl.h)
- [llvm/lib/IR/Value.cpp](llvm/lib/IR/Value.cpp)
- [llvm/lib/IR/Verifier.cpp](llvm/lib/IR/Verifier.cpp)
- [llvm/lib/SandboxIR/Constant.cpp](llvm/lib/SandboxIR/Constant.cpp)
- [llvm/lib/SandboxIR/Context.cpp](llvm/lib/SandboxIR/Context.cpp)
- [llvm/lib/SandboxIR/Instruction.cpp](llvm/lib/SandboxIR/Instruction.cpp)
- [llvm/lib/TableGen/DetailedRecordsBackend.cpp](llvm/lib/TableGen/DetailedRecordsBackend.cpp)
- [llvm/lib/TableGen/JSONBackend.cpp](llvm/lib/TableGen/JSONBackend.cpp)
- [llvm/lib/TableGen/Record.cpp](llvm/lib/TableGen/Record.cpp)
- [llvm/lib/TableGen/TGParser.cpp](llvm/lib/TableGen/TGParser.cpp)
- [llvm/lib/TableGen/TGParser.h](llvm/lib/TableGen/TGParser.h)
- [llvm/lib/Target/Hexagon/HexagonLoopIdiomRecognition.cpp](llvm/lib/Target/Hexagon/HexagonLoopIdiomRecognition.cpp)
- [llvm/lib/Transforms/IPO/FunctionImport.cpp](llvm/lib/Transforms/IPO/FunctionImport.cpp)
- [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp](llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp)
- [llvm/lib/Transforms/IPO/SCCP.cpp](llvm/lib/Transforms/IPO/SCCP.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineNegator.cpp](llvm/lib/Transforms/InstCombine/InstCombineNegator.cpp)
- [llvm/lib/Transforms/Instrumentation/BoundsChecking.cpp](llvm/lib/Transforms/Instrumentation/BoundsChecking.cpp)
- [llvm/lib/Transforms/Vectorize/SandboxVectorizer/Legality.cpp](llvm/lib/Transforms/Vectorize/SandboxVectorizer/Legality.cpp)
- [llvm/lib/Transforms/Vectorize/SandboxVectorizer/Passes/BundleVec.cpp](llvm/lib/Transforms/Vectorize/SandboxVectorizer/Passes/BundleVec.cpp)
- [llvm/lib/Transforms/Vectorize/SandboxVectorizer/Passes/LoadStoreVec.cpp](llvm/lib/Transforms/Vectorize/SandboxVectorizer/Passes/LoadStoreVec.cpp)
- [llvm/lib/Transforms/Vectorize/SandboxVectorizer/VecUtils.cpp](llvm/lib/Transforms/Vectorize/SandboxVectorizer/VecUtils.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanDominatorTree.h](llvm/lib/Transforms/Vectorize/VPlanDominatorTree.h)
- [llvm/test/Analysis/BasicAA/dereferenceable.ll](llvm/test/Analysis/BasicAA/dereferenceable.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/early-exit-runtime-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/early-exit-runtime-checks.ll)
- [llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll](llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll)
- [llvm/test/Analysis/ValueTracking/deref-abstract-gc.ll](llvm/test/Analysis/ValueTracking/deref-abstract-gc.ll)
- [llvm/test/Analysis/ValueTracking/memory-dereferenceable.ll](llvm/test/Analysis/ValueTracking/memory-dereferenceable.ll)
- [llvm/test/Assembler/flags.ll](llvm/test/Assembler/flags.ll)
- [llvm/test/Assembler/thinlto-summary.ll](llvm/test/Assembler/thinlto-summary.ll)
- [llvm/test/Bindings/OCaml/analysis.ml](llvm/test/Bindings/OCaml/analysis.ml)
- [llvm/test/Bindings/OCaml/core.ml](llvm/test/Bindings/OCaml/core.ml)
- [llvm/test/Bindings/OCaml/debuginfo.ml](llvm/test/Bindings/OCaml/debuginfo.ml)
- [llvm/test/Bindings/OCaml/executionengine.ml](llvm/test/Bindings/OCaml/executionengine.ml)
- [llvm/test/Bindings/OCaml/linker.ml](llvm/test/Bindings/OCaml/linker.ml)
- [llvm/test/Bindings/OCaml/passbuilder.ml](llvm/test/Bindings/OCaml/passbuilder.ml)
- [llvm/test/Bindings/llvm-c/echo.ll](llvm/test/Bindings/llvm-c/echo.ll)
- [llvm/test/Bitcode/compatibility.ll](llvm/test/Bitcode/compatibility.ll)
- [llvm/test/Bitcode/flags.ll](llvm/test/Bitcode/flags.ll)
- [llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll](llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll)
- [llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll](llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll)
- [llvm/test/CodeGen/AMDGPU/addrspacecast-barrier.ll](llvm/test/CodeGen/AMDGPU/addrspacecast-barrier.ll)
- [llvm/test/CodeGen/AMDGPU/barrier-addrspace-dereference.ll](llvm/test/CodeGen/AMDGPU/barrier-addrspace-dereference.ll)
- [llvm/test/CodeGen/AMDGPU/null-named-barrier-gv.ll](llvm/test/CodeGen/AMDGPU/null-named-barrier-gv.ll)
- [llvm/test/CodeGen/AMDGPU/promote-alloca-byte-ptr-cast.ll](llvm/test/CodeGen/AMDGPU/promote-alloca-byte-ptr-cast.ll)
- [llvm/test/CodeGen/AMDGPU/promote-alloca-loadstores.ll](llvm/test/CodeGen/AMDGPU/promote-alloca-loadstores.ll)
- [llvm/test/DebugInfo/AMDGPU/dwarfdump-address-spaces.ll](llvm/test/DebugInfo/AMDGPU/dwarfdump-address-spaces.ll)
- [llvm/test/DebugInfo/AMDGPU/pointer-address-space.ll](llvm/test/DebugInfo/AMDGPU/pointer-address-space.ll)
- [llvm/test/DebugInfo/Generic/subrange_type.ll](llvm/test/DebugInfo/Generic/subrange_type.ll)
- [llvm/test/DebugInfo/Generic/subrange_type_128.ll](llvm/test/DebugInfo/Generic/subrange_type_128.ll)
- [llvm/test/TableGen/detailed-records.td](llvm/test/TableGen/detailed-records.td)
- [llvm/test/TableGen/field-keyword.td](llvm/test/TableGen/field-keyword.td)
- [llvm/test/TableGen/template-arg-default-scope.td](llvm/test/TableGen/template-arg-default-scope.td)
- [llvm/test/TableGen/template-arg-duplicate.td](llvm/test/TableGen/template-arg-duplicate.td)
- [llvm/test/ThinLTO/X86/distributed_indexes.ll](llvm/test/ThinLTO/X86/distributed_indexes.ll)
- [llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll](llvm/test/ThinLTO/X86/import-declaration-indirect-export.ll)
- [llvm/test/ThinLTO/X86/import_callee_declaration.ll](llvm/test/ThinLTO/X86/import_callee_declaration.ll)
- [llvm/test/ThinLTO/X86/local_name_conflict_var.ll](llvm/test/ThinLTO/X86/local_name_conflict_var.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll](llvm/test/ThinLTO/X86/memprof-icp-import-imported-caller.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-import.ll](llvm/test/ThinLTO/X86/memprof-icp-import.ll)
- [llvm/test/ThinLTO/X86/memprof-icp-local.ll](llvm/test/ThinLTO/X86/memprof-icp-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect-local.ll)
- [llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll](llvm/test/ThinLTO/X86/memprof-tailcall-indirect.ll)
- [llvm/test/Transforms/ArgumentPromotion/align.ll](llvm/test/Transforms/ArgumentPromotion/align.ll)
- [llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll](llvm/test/Transforms/AtomicExpand/AMDGPU/expand-atomic-i16.ll)
- [llvm/test/Transforms/Attributor/nofpclass.ll](llvm/test/Transforms/Attributor/nofpclass.ll)
- [llvm/test/Transforms/InstCombine/freeze.ll](llvm/test/Transforms/InstCombine/freeze.ll)
- [llvm/test/Transforms/InstCombine/inbounds-gep.ll](llvm/test/Transforms/InstCombine/inbounds-gep.ll)
- [llvm/test/Transforms/InstCombine/loadstore-metadata.ll](llvm/test/Transforms/InstCombine/loadstore-metadata.ll)
- [llvm/test/Transforms/InstCombine/negated-bitmask.ll](llvm/test/Transforms/InstCombine/negated-bitmask.ll)
- [llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll](llvm/test/Transforms/InstCombine/struct-assign-tbaa.ll)
- [llvm/test/Transforms/InstSimplify/ConstProp/cttz-elts.ll](llvm/test/Transforms/InstSimplify/ConstProp/cttz-elts.ll)
- [llvm/test/Transforms/InstSimplify/freeze.ll](llvm/test/Transforms/InstSimplify/freeze.ll)
- [llvm/test/Transforms/JumpThreading/guards.ll](llvm/test/Transforms/JumpThreading/guards.ll)
- [llvm/test/Transforms/LICM/hoist-alloc.ll](llvm/test/Transforms/LICM/hoist-alloc.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll)
- [llvm/test/Transforms/SCCP/assume-equality-pointers.ll](llvm/test/Transforms/SCCP/assume-equality-pointers.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/BundleVec/aux_arg.ll](llvm/test/Transforms/SandboxVectorizer/Passes/BundleVec/aux_arg.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/Common/alignment.ll](llvm/test/Transforms/SandboxVectorizer/Passes/Common/alignment.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/AMDGPU/basic.ll](llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/AMDGPU/basic.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec.ll](llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec_load_seeds.ll](llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec_load_seeds.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec_mixed_types.ll](llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/load_store_vec_mixed_types.ll)
- [llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/propagate_metadata.ll](llvm/test/Transforms/SandboxVectorizer/Passes/LoadStoreVec/propagate_metadata.ll)
- [llvm/test/Verifier/operand-bundles.ll](llvm/test/Verifier/operand-bundles.ll)
- [llvm/test/Verifier/tbaa-cyclic-access-type.ll](llvm/test/Verifier/tbaa-cyclic-access-type.ll)
- [llvm/test/Verifier/tbaa-struct.ll](llvm/test/Verifier/tbaa-struct.ll)
- [llvm/test/Verifier/va_arg-aggregate.ll](llvm/test/Verifier/va_arg-aggregate.ll)
- [llvm/test/tools/llubi/alloca_addr_overflow.ll](llvm/test/tools/llubi/alloca_addr_overflow.ll)
- [llvm/test/tools/llubi/alloca_max_object_size.ll](llvm/test/tools/llubi/alloca_max_object_size.ll)
- [llvm/test/tools/llubi/assume_func_addr.ll](llvm/test/tools/llubi/assume_func_addr.ll)
- [llvm/test/tools/llubi/bitcast_be.ll](llvm/test/tools/llubi/bitcast_be.ll)
- [llvm/test/tools/llubi/bitcast_le.ll](llvm/test/tools/llubi/bitcast_le.ll)
- [llvm/test/tools/llubi/byval_max_object_size.ll](llvm/test/tools/llubi/byval_max_object_size.ll)
- [llvm/test/tools/llubi/gep.ll](llvm/test/tools/llubi/gep.ll)
- [llvm/test/tools/llubi/global_max_object_size.ll](llvm/test/tools/llubi/global_max_object_size.ll)
- [llvm/test/tools/llubi/intr_experimental_vector.ll](llvm/test/tools/llubi/intr_experimental_vector.ll)
- [llvm/test/tools/llubi/intr_int_arith.ll](llvm/test/tools/llubi/intr_int_arith.ll)
- [llvm/test/tools/llubi/intr_masked_expandload.ll](llvm/test/tools/llubi/intr_masked_expandload.ll)
- [llvm/test/tools/llubi/intr_masked_expandload_ub.ll](llvm/test/tools/llubi/intr_masked_expandload_ub.ll)
- [llvm/test/tools/llubi/intr_masked_gather.ll](llvm/test/tools/llubi/intr_masked_gather.ll)
- [llvm/test/tools/llubi/intr_masked_gather_ub.ll](llvm/test/tools/llubi/intr_masked_gather_ub.ll)
- [llvm/test/tools/llubi/intr_masked_load.ll](llvm/test/tools/llubi/intr_masked_load.ll)
- [llvm/test/tools/llubi/intr_masked_load_index_width.ll](llvm/test/tools/llubi/intr_masked_load_index_width.ll)
- [llvm/test/tools/llubi/intr_masked_load_ub.ll](llvm/test/tools/llubi/intr_masked_load_ub.ll)
- [llvm/test/tools/llubi/intr_masked_store.ll](llvm/test/tools/llubi/intr_masked_store.ll)
- [llvm/test/tools/llubi/intr_masked_store_ub.ll](llvm/test/tools/llubi/intr_masked_store_ub.ll)
- [llvm/test/tools/llubi/lib_malloc_max_object_size.ll](llvm/test/tools/llubi/lib_malloc_max_object_size.ll)
- [llvm/test/tools/llubi/non_byte_size_ptr.ll](llvm/test/tools/llubi/non_byte_size_ptr.ll)
- [llvm/tools/llubi/lib/Context.cpp](llvm/tools/llubi/lib/Context.cpp)
- [llvm/tools/llubi/lib/Context.h](llvm/tools/llubi/lib/Context.h)
- [llvm/tools/llubi/lib/Interpreter.cpp](llvm/tools/llubi/lib/Interpreter.cpp)
- [llvm/tools/llubi/lib/Value.h](llvm/tools/llubi/lib/Value.h)
- [llvm/tools/llvm-c-test/echo.cpp](llvm/tools/llvm-c-test/echo.cpp)
- [llvm/unittests/Bitcode/BitReaderTest.cpp](llvm/unittests/Bitcode/BitReaderTest.cpp)
- [llvm/unittests/IR/ConstantsTest.cpp](llvm/unittests/IR/ConstantsTest.cpp)
- [llvm/unittests/IR/IRBuilderTest.cpp](llvm/unittests/IR/IRBuilderTest.cpp)
- [llvm/unittests/SandboxIR/SandboxIRTest.cpp](llvm/unittests/SandboxIR/SandboxIRTest.cpp)
- [llvm/unittests/SandboxIR/TypesTest.cpp](llvm/unittests/SandboxIR/TypesTest.cpp)
- [llvm/unittests/Transforms/Vectorize/SandboxVectorizer/LegalityTest.cpp](llvm/unittests/Transforms/Vectorize/SandboxVectorizer/LegalityTest.cpp)
- [llvm/unittests/Transforms/Vectorize/SandboxVectorizer/VecUtilsTest.cpp](llvm/unittests/Transforms/Vectorize/SandboxVectorizer/VecUtilsTest.cpp)
- [llvm/utils/LLVMVisualizers/llvm.natvis](llvm/utils/LLVMVisualizers/llvm.natvis)
- [llvm/utils/TableGen/CTagsEmitter.cpp](llvm/utils/TableGen/CTagsEmitter.cpp)
- [llvm/utils/gdb-scripts/prettyprinters.py](llvm/utils/gdb-scripts/prettyprinters.py)
- [llvm/utils/lldbDataFormatters.py](llvm/utils/lldbDataFormatters.py)
- [mlir/include/mlir/Target/LLVMIR/ModuleImport.h](mlir/include/mlir/Target/LLVMIR/ModuleImport.h)
- [mlir/lib/Tools/mlir-tblgen/MlirTblgenMain.cpp](mlir/lib/Tools/mlir-tblgen/MlirTblgenMain.cpp)
- [mlir/lib/Tools/tblgen-lsp-server/TableGenServer.cpp](mlir/lib/Tools/tblgen-lsp-server/TableGenServer.cpp)
- [mlir/test/Target/LLVMIR/Import/function-metadata.ll](mlir/test/Target/LLVMIR/Import/function-metadata.ll)
- [mlir/test/Target/LLVMIR/Import/global-variables.ll](mlir/test/Target/LLVMIR/Import/global-variables.ll)
- [mlir/test/Target/LLVMIR/Import/import-failure.ll](mlir/test/Target/LLVMIR/Import/import-failure.ll)
- [mlir/test/tblgen-lsp-server/value-references.test](mlir/test/tblgen-lsp-server/value-references.test)
- [mlir/tools/mlir-tblgen/OpGenHelpers.cpp](mlir/tools/mlir-tblgen/OpGenHelpers.cpp)
- [polly/include/polly/CodeGen/IRBuilder.h](polly/include/polly/CodeGen/IRBuilder.h)

</details>



This page documents the LLVM Intermediate Representation (IR), the foundational language of the LLVM project, and the core C++ infrastructure used to manipulate, verify, and optimize it. It covers language syntax, core IR classes such as `llvm::IRBuilder<>` [llvm/include/llvm/IR/IRBuilder.h:111-125]() and `llvm::Instruction`, the `llvm::Verifier` pass [llvm/lib/IR/Verifier.cpp:148-151](), intrinsics, coroutine lowering, and the Link-Time Optimization (LTO) framework. It also covers the `sandboxir` safe transformation layer [llvm/unittests/SandboxIR/SandboxIRTest.cpp:59-65](), the Content-Addressable Storage (CAS) infrastructure, the target ABI-classification library (`llvm/lib/ABI/`), and the `llubi` UB-aware interpreter tool (`llvm/tools/llubi/`) [llvm/tools/llubi/lib/Interpreter.cpp:128-135]().

---

## LLVM Intermediate Representation (IR)

LLVM IR is a Static Single Assignment (SSA) based representation providing type safety, low-level operations, and extensibility [llvm/docs/LangRef.md:10-15](). It exists in three equivalent forms: an in-memory C++ object model, an on-disk binary bitcode format, and a human-readable assembly language [llvm/docs/LangRef.md:19-28]().

### Syntax and Identifiers

- **Global Identifiers**: Begin with `@` (functions, global variables) [llvm/docs/LangRef.md:67-68]().
- **Local Identifiers**: Begin with `%` (register names, local values) [llvm/docs/LangRef.md:68-69]().
- **Unnamed Values**: Represented as unsigned numeric values (e.g., `%12`, `@2`) [llvm/docs/LangRef.md:81-82]().
- **Comments**: Delimited by `;` or `/* ... */` [llvm/docs/LangRef.md:125-126]().

LLVM IR emphasizes well-formedness — definitions must dominate all uses, a property enforced by the verification infrastructure [llvm/docs/LangRef.md:44-53]().

### Well-Formedness and Verification

The `llvm::Verifier` pass defined in `llvm/lib/IR/Verifier.cpp` checks modules, functions, and instructions for structural correctness [llvm/lib/IR/Verifier.cpp:1-47](). Key invariants enforced include:
- Binary operators require operands of identical type [llvm/lib/IR/Verifier.cpp:15-16]().
- Memory access instruction indices match their pointer types [llvm/lib/IR/Verifier.cpp:16-17]().
- Arithmetic operations apply only to first-class types [llvm/lib/IR/Verifier.cpp:17-18]().
- PHI nodes must be grouped at the start of basic blocks and have an entry for each predecessor without extras [llvm/lib/IR/Verifier.cpp:23-25]().
- Basic blocks must end with a terminator instruction [llvm/lib/IR/Verifier.cpp:26-27]().
- Function entry blocks cannot have predecessors [llvm/lib/IR/Verifier.cpp:27-28]().

Sources: [llvm/docs/LangRef.md:1-182](), [llvm/lib/IR/Verifier.cpp:1-166]()

---

## Core IR Infrastructure Classes

LLVM IR's in-memory representation is implemented as a hierarchy of C++ classes rooted at `llvm::Value`.

### Instruction and Builder Infrastructure

- `llvm::Instruction`: Subclass of `llvm::User` representing computational operations embedded within a `llvm::BasicBlock` [llvm/lib/IR/Verifier.cpp:28-29]().
- `llvm::IRBuilder<>`: Defined in `llvm/include/llvm/IR/IRBuilder.h`, provides methods to construct instructions with a consistent API, handling insertion points (`IRBuilderBase::InsertPt`), constant folding via `IRBuilderFolder`, and debug location attachment (`StoredDL`) [llvm/include/llvm/IR/IRBuilder.h:111-138]().
- `llvm::LLVMContext`: Manages core global data structures, types, constants, and metadata uniquing via `LLVMContextImpl` [llvm/lib/IR/LLVMContextImpl.h:1-55]().

Sources: [llvm/include/llvm/IR/IRBuilder.h:111-151](), [llvm/lib/IR/LLVMContextImpl.h:1-55]()

---

## Intrinsics Infrastructure

LLVM intrinsics provide built-in operations that map to specialized backend instructions or intrinsic calls. Defined in TableGen files (such as `llvm/include/llvm/IR/Intrinsics.td`), they carry attributes governing memory access behavior:
- `IntrNoMem`: Side-effect free, memory-independent operation.
- `IntrReadMem`: Reads memory but does not write.
- `ImmArg`: Requires an immediate compile-time constant operand.

These attributes allow optimizer passes to reason about aliasing, DCE, and CSE safely.

Sources: [llvm/include/llvm/IR/Intrinsics.td:1-180](), [llvm/lib/IR/Verifier.cpp:98-105]()

---

## Data Flow: IR Construction and Verification

```mermaid
graph TD
    UserCode["C++ Frontend/Transforms"] -- "Calls llvm::IRBuilder" --> IRB["llvm::IRBuilder"]
    IRB -- "Creates" --> Instr["llvm::Instruction"]
    Instr -- "Inserted into" --> BB["llvm::BasicBlock"]
    BB -- "Contained in" --> F["llvm::Function"]
    F -- "Belongs to" --> M["llvm::Module"]
    M -- "Passed to" --> Verifier["llvm::Verifier"]
    Verifier -- "Invokes" --> Visitor["llvm::InstVisitor"]
    Visitor -- "Validates" --> Instr
```

Sources: [llvm/include/llvm/IR/IRBuilder.h:145-163](), [llvm/lib/IR/Verifier.cpp:148-151]()

---

## Coroutine Lowering

LLVM supports coroutine primitives at the IR level, lowered through specialized transformation passes [llvm/lib/IR/Verifier.cpp:131-133]():
- `CoroEarly`: Canonicalizes coroutine intrinsics.
- `CoroSplit`: Splits coroutines into resume, destroy, and cleanup frames.
- `CoroElide`: Eliminates dynamic allocations for non-escaping coroutines.
- `CoroCleanup`: Lowers remaining coroutine intrinsics to target-independent instructions.

Sources: [llvm/lib/IR/Verifier.cpp:131-133]()

---

## Link-Time Optimization (LTO) Framework

LTO and ThinLTO perform whole-program optimizations across module boundaries using summary indices (`llvm::ModuleSummaryIndex`) [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp:33-40]().

```mermaid
graph LR
    Bitcode["LLVM Bitcode Files"] --> LTOObj["llvm::lto::LTO Framework"]
    LTOObj --> Index["llvm::ModuleSummaryIndex"]
    Index --> ThinLink["Thin Link Phase"]
    ThinLink --> Backend["Backend Code Generation"]
    Backend --> Obj["Optimized Object Files"]
```

Sources: [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp:33-40]()

---

## SandboxIR Safe Transformation Layer

`SandboxIR` (`llvm/lib/SandboxIR/`) provides a transactional, lightweight wrapper over LLVM IR classes (`sandboxir::Value`, `sandboxir::Instruction`, `sandboxir::BasicBlock`, `sandboxir::Function`, `sandboxir::Module`) [llvm/unittests/SandboxIR/SandboxIRTest.cpp:16-22](). It supports speculative transformations with rollback capabilities, facilitating complex vectorization and scalar optimizations without polluting core LLVM IR structures [llvm/unittests/SandboxIR/SandboxIRTest.cpp:59-110]().

Sources: [llvm/unittests/SandboxIR/SandboxIRTest.cpp:9-110]()

---

## Content-Addressable Storage (CAS) Infrastructure

`CAS` (`llvm/lib/CAS/`) implements content-addressable storage for compiler inputs, bitcode, and outputs. By keying artifacts on cryptographic hashes of immutable content, it enables robust deterministic caching, incremental compilation, and distributed build scaling.

Sources: [llvm/lib/IR/Verifier.cpp:1-20]()

---

## Target ABI-Classification Library (`llvm/lib/ABI/`)

The target ABI library abstracts calling convention rules and argument classification (mapping compound types to integer, floating-point, or memory passing slots) across architectures, guiding the frontend and code generator during call sequence construction [llvm/tools/llubi/lib/Context.cpp:20-22]().

Sources: [llvm/tools/llubi/lib/Context.cpp:20-22]()

---

## llubi: UB-Aware Interpreter Tool

`llubi` (`llvm/tools/llubi/`) is an interpreter for LLVM IR designed to detect Undefined Behavior (UB), out-of-bounds memory accesses, and poison value propagation [llvm/tools/llubi/lib/Interpreter.cpp:81-123](). It uses an `llvm::InstVisitor`-based evaluation loop (`InstExecutor`) to check runtime constraints like `nonnull`, `align`, `range`, and `noFPClass` attributes [llvm/tools/llubi/lib/Interpreter.cpp:54-79, 125-135]().

Sources: [llvm/tools/llubi/lib/Interpreter.cpp:1-135](), [llvm/tools/llubi/lib/Context.cpp:1-91]()

---

# Summary Diagrams Bridging Role Names to Code Entities

## Diagram 1: Core IR Infrastructure Mapped to Code Entities

```mermaid
graph TD
    LangRef[""LLVM-Language-Reference""] --> IRBuilder[""llvm::IRBuilder""]
    LangRef --> Instruction[""llvm::Instruction""]
    IRBuilder --> Instruction
    Instruction --> Verifier[""llvm::Verifier""]
    Instruction --> Intrinsics[""llvm::Intrinsic""]
    Intrinsics --> Verifier
    Instruction --> CoroutinePasses[""llvm::CoroSplit""]

    subgraph "Code Entity Space"
      IRBuilder
      Instruction
      Verifier
      Intrinsics
      CoroutinePasses
    end
```

Sources: [llvm/docs/LangRef.md:1-30](), [llvm/include/llvm/IR/IRBuilder.h:111-125](), [llvm/lib/IR/Verifier.cpp:148-151]()

## Diagram 2: Extended IR Infrastructure and Tooling Mapped to Code Entities

```mermaid
graph TD
    Context[""llvm::LLVMContext""] --> SandboxIR[""sandboxir::Context""]
    Module[""llvm::Module""] --> LTO[""llvm::lto::LTO""]
    Module --> LLBUI[""llvm::ubi::Context""]
    Context --> LLBUI
    Module --> CAS[""llvm::cas::CAS""]

    subgraph "Extended Infrastructure Code Space"
      SandboxIR
      LTO
      LLBUI
      CAS
    end
```

Sources: [llvm/lib/IR/LLVMContextImpl.h:30-45](), [llvm/unittests/SandboxIR/SandboxIRTest.cpp:59-65](), [llvm/tools/llubi/lib/Context.cpp:20-23]()

---

# References

- LLVM Language Reference Manual: `llvm/docs/LangRef.md` [1-182]()
- Verifier implementation: `llvm/lib/IR/Verifier.cpp` [1-166]()
- IRBuilder header: `llvm/include/llvm/IR/IRBuilder.h` [111-151]()
- SandboxIR unit tests: `llvm/unittests/SandboxIR/SandboxIRTest.cpp` [9-110]()
- llubi interpreter loop: `llvm/tools/llubi/lib/Interpreter.cpp` [1-135]()
- llubi context tracking: `llvm/tools/llubi/lib/Context.cpp` [1-91]()

---

# Page: Clang C/C++/Objective-C Frontend

# Clang C/C++/Objective-C Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang-tools-extra/clangd/FindTarget.cpp](clang-tools-extra/clangd/FindTarget.cpp)
- [clang-tools-extra/clangd/Hover.cpp](clang-tools-extra/clangd/Hover.cpp)
- [clang-tools-extra/clangd/unittests/FindTargetTests.cpp](clang-tools-extra/clangd/unittests/FindTargetTests.cpp)
- [clang-tools-extra/clangd/unittests/HoverTests.cpp](clang-tools-extra/clangd/unittests/HoverTests.cpp)
- [clang/docs/OverflowBehaviorTypes.md](clang/docs/OverflowBehaviorTypes.md)
- [clang/docs/ReleaseNotes.md](clang/docs/ReleaseNotes.md)
- [clang/docs/ReturnAddressAuthenticationHardening.md](clang/docs/ReturnAddressAuthenticationHardening.md)
- [clang/include/clang-c/Index.h](clang/include/clang-c/Index.h)
- [clang/include/clang/AST/ASTContext.h](clang/include/clang/AST/ASTContext.h)
- [clang/include/clang/AST/Decl.h](clang/include/clang/AST/Decl.h)
- [clang/include/clang/AST/NestedNameSpecifier.h](clang/include/clang/AST/NestedNameSpecifier.h)
- [clang/include/clang/AST/NestedNameSpecifierBase.h](clang/include/clang/AST/NestedNameSpecifierBase.h)
- [clang/include/clang/AST/PrettyPrinter.h](clang/include/clang/AST/PrettyPrinter.h)
- [clang/include/clang/AST/RecursiveASTVisitor.h](clang/include/clang/AST/RecursiveASTVisitor.h)
- [clang/include/clang/AST/Stmt.h](clang/include/clang/AST/Stmt.h)
- [clang/include/clang/AST/TypeBase.h](clang/include/clang/AST/TypeBase.h)
- [clang/include/clang/Basic/BuiltinHeaders.def](clang/include/clang/Basic/BuiltinHeaders.def)
- [clang/include/clang/Basic/DiagnosticASTKinds.td](clang/include/clang/Basic/DiagnosticASTKinds.td)
- [clang/include/clang/Basic/LangOptions.h](clang/include/clang/Basic/LangOptions.h)
- [clang/include/clang/Basic/StmtNodes.td](clang/include/clang/Basic/StmtNodes.td)
- [clang/include/clang/Sema/Attr.h](clang/include/clang/Sema/Attr.h)
- [clang/lib/AST/ASTContext.cpp](clang/lib/AST/ASTContext.cpp)
- [clang/lib/AST/ByteCode/Compiler.cpp](clang/lib/AST/ByteCode/Compiler.cpp)
- [clang/lib/AST/ByteCode/DeclOrExpr.h](clang/lib/AST/ByteCode/DeclOrExpr.h)
- [clang/lib/AST/ByteCode/Interp.cpp](clang/lib/AST/ByteCode/Interp.cpp)
- [clang/lib/AST/ByteCode/Interp.h](clang/lib/AST/ByteCode/Interp.h)
- [clang/lib/AST/ByteCode/InterpBuiltin.cpp](clang/lib/AST/ByteCode/InterpBuiltin.cpp)
- [clang/lib/AST/ByteCode/InterpHelpers.h](clang/lib/AST/ByteCode/InterpHelpers.h)
- [clang/lib/AST/ByteCode/MemberPointer.h](clang/lib/AST/ByteCode/MemberPointer.h)
- [clang/lib/AST/ByteCode/Opcodes.td](clang/lib/AST/ByteCode/Opcodes.td)
- [clang/lib/AST/ByteCode/Pointer.cpp](clang/lib/AST/ByteCode/Pointer.cpp)
- [clang/lib/AST/ByteCode/Pointer.h](clang/lib/AST/ByteCode/Pointer.h)
- [clang/lib/AST/Decl.cpp](clang/lib/AST/Decl.cpp)
- [clang/lib/AST/ExprConstant.cpp](clang/lib/AST/ExprConstant.cpp)
- [clang/lib/AST/ItaniumMangle.cpp](clang/lib/AST/ItaniumMangle.cpp)
- [clang/lib/AST/JSONNodeDumper.cpp](clang/lib/AST/JSONNodeDumper.cpp)
- [clang/lib/AST/NestedNameSpecifier.cpp](clang/lib/AST/NestedNameSpecifier.cpp)
- [clang/lib/AST/Stmt.cpp](clang/lib/AST/Stmt.cpp)
- [clang/lib/AST/StmtProfile.cpp](clang/lib/AST/StmtProfile.cpp)
- [clang/lib/AST/TemplateName.cpp](clang/lib/AST/TemplateName.cpp)
- [clang/lib/AST/Type.cpp](clang/lib/AST/Type.cpp)
- [clang/lib/AST/TypePrinter.cpp](clang/lib/AST/TypePrinter.cpp)
- [clang/lib/Sema/SemaBoundsSafety.cpp](clang/lib/Sema/SemaBoundsSafety.cpp)
- [clang/lib/Sema/SemaChecking.cpp](clang/lib/Sema/SemaChecking.cpp)
- [clang/lib/Sema/SemaCodeComplete.cpp](clang/lib/Sema/SemaCodeComplete.cpp)
- [clang/test/AST/ByteCode/builtin-functions.cpp](clang/test/AST/ByteCode/builtin-functions.cpp)
- [clang/test/AST/ByteCode/cxx23.cpp](clang/test/AST/ByteCode/cxx23.cpp)
- [clang/test/AST/ByteCode/records.cpp](clang/test/AST/ByteCode/records.cpp)
- [clang/test/Analysis/cstring-syntax.c](clang/test/Analysis/cstring-syntax.c)
- [clang/test/Analysis/std-c-library-functions-arg-constraints.c](clang/test/Analysis/std-c-library-functions-arg-constraints.c)
- [clang/test/Analysis/stream-noopen.c](clang/test/Analysis/stream-noopen.c)
- [clang/test/CXX/class/class.compare/class.compare.default/p4.cpp](clang/test/CXX/class/class.compare/class.compare.default/p4.cpp)
- [clang/test/CodeGen/AArch64/fpm-helpers.c](clang/test/CodeGen/AArch64/fpm-helpers.c)
- [clang/test/CodeGen/builtin-clear-padding-codegen.c](clang/test/CodeGen/builtin-clear-padding-codegen.c)
- [clang/test/CodeGen/pr4349.c](clang/test/CodeGen/pr4349.c)
- [clang/test/CodeGen/unique-internal-linkage-names.cpp](clang/test/CodeGen/unique-internal-linkage-names.cpp)
- [clang/test/CodeGenCXX/big-endian-oversized-bitfield.cpp](clang/test/CodeGenCXX/big-endian-oversized-bitfield.cpp)
- [clang/test/CodeGenCXX/builtin-clear-padding-codegen.cpp](clang/test/CodeGenCXX/builtin-clear-padding-codegen.cpp)
- [clang/test/CodeGenCXX/mangle-concept.cpp](clang/test/CodeGenCXX/mangle-concept.cpp)
- [clang/test/CodeGenCXX/mangle-cxx2a.cpp](clang/test/CodeGenCXX/mangle-cxx2a.cpp)
- [clang/test/CodeGenCXX/mangle-template.cpp](clang/test/CodeGenCXX/mangle-template.cpp)
- [clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.c](clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.c)
- [clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.cpp](clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.cpp)
- [clang/test/Modules/concept-specialization-deserialization.cppm](clang/test/Modules/concept-specialization-deserialization.cppm)
- [clang/test/Sema/aarch64-fpm-helpers.c](clang/test/Sema/aarch64-fpm-helpers.c)
- [clang/test/Sema/attr-diagnose-as-builtin.c](clang/test/Sema/attr-diagnose-as-builtin.c)
- [clang/test/Sema/attr-overflow-behavior.cpp](clang/test/Sema/attr-overflow-behavior.cpp)
- [clang/test/Sema/builtins.c](clang/test/Sema/builtins.c)
- [clang/test/Sema/overflow-behavior-atomic.c](clang/test/Sema/overflow-behavior-atomic.c)
- [clang/test/Sema/overflow-behavior-qualifiers.c](clang/test/Sema/overflow-behavior-qualifiers.c)
- [clang/test/Sema/redefine_extname.c](clang/test/Sema/redefine_extname.c)
- [clang/test/Sema/redefine_extname.cpp](clang/test/Sema/redefine_extname.cpp)
- [clang/test/Sema/warn-fortify-source.c](clang/test/Sema/warn-fortify-source.c)
- [clang/test/Sema/warn-strlcpycat-size.c](clang/test/Sema/warn-strlcpycat-size.c)
- [clang/test/SemaCXX/MicrosoftExtensions.cpp](clang/test/SemaCXX/MicrosoftExtensions.cpp)
- [clang/test/SemaCXX/make_integer_seq.cpp](clang/test/SemaCXX/make_integer_seq.cpp)
- [clang/test/SemaCXX/new-delete.cpp](clang/test/SemaCXX/new-delete.cpp)
- [clang/test/SemaCXX/sugar-common-types.cpp](clang/test/SemaCXX/sugar-common-types.cpp)
- [clang/test/SemaCXX/vector-shuffle.cpp](clang/test/SemaCXX/vector-shuffle.cpp)
- [clang/test/SemaHLSL/BuiltIns/resource_getpointer-errors.hlsl](clang/test/SemaHLSL/BuiltIns/resource_getpointer-errors.hlsl)
- [clang/unittests/AST/SourceLocationTest.cpp](clang/unittests/AST/SourceLocationTest.cpp)
- [clang/unittests/Serialization/LoadSpecLazilyTest.cpp](clang/unittests/Serialization/LoadSpecLazilyTest.cpp)
- [clang/utils/TableGen/NeonEmitter.cpp](clang/utils/TableGen/NeonEmitter.cpp)

</details>



The Clang frontend is the core component of the LLVM project responsible for compiling C, C++, and Objective-C source code into Intermediate Representation (IR). It provides a modular, library-based architecture utilized across compilation, static analysis, IDE tooling (`clangd`), and source transformation (`clang-format`, `clang-tidy`).

This is a **parent page**. Detailed documentation on specific frontend subsystems is maintained in the following child pages:
- [Semantic Analysis and Lifetime Safety](#2.1) — Documenting the `Sema` layer, lifetime safety analysis (`clang/lib/Analysis/LifetimeSafety/`), attribute processing, overload resolution, template deduction, type handling (`SemaType`), and the constant expression ByteCode interpreter [clang/lib/AST/ASTContext.cpp:14-20]().
- [CIR (Clang Intermediate Representation)](#2.2) — The MLIR-based intermediate representation sitting between Clang AST and LLVM IR, covering CIRGen, ABI lowering, and builtin lowering.
- [Clang Driver, Toolchain, and Frontend Infrastructure](#2.3) — Covering the driver (`Driver.cpp`), toolchains, `CompilerInstance` lifecycle [clang/lib/Frontend/CompilerInstance.cpp:74-114](), preprocessor, dependency scanning, debug info generation (`CGDebugInfo`), traditional CodeGen, and the Scalable Static Analysis Framework (`clang/lib/ScalableStaticAnalysis/`).
- [Clang Static Analyzer and Code Quality Tools](#2.4) — Path-sensitive analysis via `ExprEngine` / `CoreEngine`, `clang-format`, `clang-tidy` checks, and `clangd` (`clang-tools-extra/`).

---

## Compilation Pipeline

The Clang frontend processes source code through a strict pipeline transitioning raw text into tokens, syntactic trees via recursive descent parsing, semantic ASTs, and finally down to IR.

### Clang Compilation Pipeline

```mermaid
graph LR
    Source["SourceFiles"] --> Driver["clang::driver::Driver"]
    Driver --> Preprocessor["clang::Preprocessor"]
    Preprocessor --> Parser["clang::Parser"]
    Parser --> Sema["clang::Sema"]
    Sema --> AST["ASTDeclStmtExpr"]
    
    subgraph "IRGenerationPaths"
        AST --> CodeGen["CodeGenModule"]
        AST --> CIRGen["CIRGenModule"]
    end
    
    CodeGen --> LLVMIR["LLVM IR"]
    CIRGen --> LLVMIR
```

**Clang Compilation Pipeline Entities**

| Stage                    | Component / Class            | Role                                                   | Code Reference                                    |
|--------------------------|-----------------------------|--------------------------------------------------------|--------------------------------------------------|
| Orchestration            | `clang::CompilerInstance`   | Manages diagnostics, target info, file manager, and preprocessor | [clang/lib/Frontend/CompilerInstance.cpp:74-114]() |
| Lexing & Preprocessing   | `clang::Preprocessor`       | Macro expansion, include file resolution, token stream generation | [clang/lib/Lex/Preprocessor.cpp:1-100]()        |
| Parsing                  | `clang::Parser`             | Recursive descent grammar parser for C/C++/ObjC       | [clang/include/clang/Sema/Sema.h:1-50]()         |
| Semantic Analysis        | `clang::Sema`               | Type checking, name lookup, and AST node construction  | [clang/lib/Sema/Sema.cpp:1-100]()                 |
| Tree Transformation      | `clang::TreeTransform`      | Rebuilding AST nodes for template instantiation and substitution | [clang/lib/Sema/TreeTransform.h:71-124]()        |

Sources:  
[clang/lib/Frontend/CompilerInstance.cpp:74-114](), [clang/lib/Lex/Preprocessor.cpp:1-100](), [clang/include/clang/Sema/Sema.h:1-50](), [clang/lib/Sema/Sema.cpp:1-100](), [clang/lib/Sema/TreeTransform.h:71-124]()

---

## Driver, Toolchain, and Frontend Infrastructure

The Clang driver parses command-line arguments defined in `Options.td` and builds the execution jobs required to compile and link programs across host and target environments.

### Clang Driver and Toolchain Architecture

```mermaid
graph TB
    Input["CommandLineArgs"] --> Driver["clang::driver::Driver"]
    
    subgraph "TargetAndToolchain"
        Driver --> Triple["llvm::Triple"]
        Driver --> ToolChain["clang::driver::ToolChain"]
        ToolChain --> Darwin["DarwinToolChain"]
        ToolChain --> MSVC["MSVCConventions"]
        ToolChain --> HIP["HIPSPIRVToolChain"]
    end
    
    subgraph "FrontendExecution"
        Driver --> CI["clang::CompilerInstance"]
        CI --> CInv["clang::CompilerInvocation"]
        CI --> Target["clang::TargetInfo"]
    end
```

**Key Infrastructure Elements:**

- **`CompilerInstance`**: Manages compiler execution state, diagnostics, language and codegen options, and coordinates components like the preprocessor, parser, and code generators [clang/lib/Frontend/CompilerInstance.cpp:74-114]().
- **Toolchains**: Abstract platform-specific tool support, such as Darwin or HIP/SPIRV toolchains.
- **Target Info**: Provides details about target architecture, data layouts, and ABI rules necessary for code generation and diagnostics.

For details, see [Clang Driver, Toolchain, and Frontend Infrastructure](#2.3).

Sources:  
[clang/lib/Frontend/CompilerInstance.cpp:74-171]()

---

## Semantic Analysis and Sema Infrastructure

Semantic analysis is anchored by the `Sema` class, which verifies correctness of declarations, expressions, and statements, performs name lookup, overload resolution, template instantiation, diagnostics, and interacts closely with the persistent `ASTContext` [clang/lib/AST/ASTContext.cpp:14-20]().

### Core Sema Subsystems Overview

| Subsystem           | Main Source File                     | Responsibilities                                                       |
|---------------------|------------------------------------|------------------------------------------------------------------------|
| Declarations        | [clang/lib/Sema/SemaDecl.cpp:1-90]()        | Validation and handling of variable/function/record declarations and scopes               |
| Expressions         | [clang/lib/Sema/SemaExpr.cpp:1-80]()        | Type checking, overload sets, lifetime and ownership checks                        |
| C++ Declarations    | [clang/lib/Sema/SemaDeclCXX.cpp:1-70]()     | Special member functions, default arguments, base class initializers                   |
| Templates           | [clang/lib/Sema/SemaTemplate.cpp:1-50]()    | Template name lookup, deduction, constraint checking, and substitutions                 |
| Instantiation       | [clang/lib/Sema/SemaTemplateInstantiate.cpp:1-50]() | Class and function template instantiation with `TreeTransform`                       |
| Diagnostics         | [clang/include/clang/Basic/DiagnosticSemaKinds.td:1-60]() | Compliance warnings and errors across language standards                               |

The `Sema` class also integrates with lifetime safety analyses detecting use-after-free bugs, unsafe buffer usage, and processes lifetime and ownership attributes embedded in source [clang/lib/Sema/SemaChecking.cpp:1-60]().

For details, see [Semantic Analysis and Lifetime Safety](#2.1).

Sources:  
[clang/lib/Sema/SemaDecl.cpp:1-90](), [clang/lib/Sema/SemaExpr.cpp:1-80](), [clang/lib/Sema/SemaDeclCXX.cpp:1-70](), [clang/lib/Sema/SemaTemplate.cpp:1-50](), [clang/lib/Sema/SemaTemplateInstantiateDecl.cpp:1-50](), [clang/include/clang/Basic/DiagnosticSemaKinds.td:1-60](), [clang/lib/AST/ASTContext.cpp:14-20]()

---

## Intermediate Representation Generation Paths

Clang supports two concurrent paths for lowering the AST into executable code representations:

1. **Traditional IRGen (`CodeGenModule`)**: Direct translation from Clang AST to LLVM IR, including code generation targeting specific architectures, emitting debug info via `CGDebugInfo`, handling ABI lowering, and mangling.

2. **CIR (`CIRGenModule`)**: A new MLIR-based Clang Intermediate Representation that provides a richer representation of C++ features and types before final LLVM IR generation, supporting improved analyses and code generation optimizations.

These two paths co-exist, allowing gradual migration and experimentation with CIR while keeping the mature IRGen path.

For details, see [CIR (Clang Intermediate Representation)](#2.2) and [Clang Driver, Toolchain, and Frontend Infrastructure](#2.3).

Sources:  
[clang/docs/ReleaseNotes.md:31-70]()

---

## Language Standards and Defect Report Tracking

Clang rigorously tracks evolving language standards for C, C++, Objective-C, and OpenCL, and monitors C++ Defect Reports (DRs) to maintain standard compliance [clang/docs/ReleaseNotes.md:31-60]().

- Controls language version and feature support via `LangOptions`.
- Emits compatibility warnings and errors aligned with latest standard versions and planned future versions [clang/include/clang/Basic/DiagnosticSemaKinds.td:15-103]().
- Tracks and implements CWG (Core Working Group) Defect Reports for C++ to conform to evolving language nuances [clang/lib/Decl.cpp:78-105]().

Recent notable breaking changes and adjustments include stricter whitespace handling, removal of deprecated attributes like `[[carries_dependency]]`, and adjustments to ABI-level details for various targets [clang/docs/ReleaseNotes.md:42-105]().

For details, see [Semantic Analysis and Lifetime Safety](#2.1).

Sources:  
[clang/docs/ReleaseNotes.md:31-60](), [clang/include/clang/Basic/DiagnosticSemaKinds.td:15-103](), [clang/lib/Decl.cpp:78-105]()

---

# Bridging Natural Language and Code Entities

### Clang Frontend: Natural Language Concepts to Code Entities

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL1["SourceCodeFiles"]
    NL2["CompilerDriverAndInvocation"]
    NL3["PreprocessingAndTokenization"]
    NL4["ParsingSyntax"]
    NL5["SemanticAnalysisSema"]
    NL6["IRGeneration"]
    NL7["CodeQualityTools"]
  end

  subgraph "CodeEntitySpace"
    CE1["clang::driver::Driver"]
    CE2["clang::CompilerInstance"]
    CE3["clang::Preprocessor"]
    CE4["clang::Parser"]
    CE5["clang::Sema"]
    CE6["CodeGenModule_CIRGenModule"]
    CE7["clangd_clang-format_clang-tidy"]
  end

  NL1 --> CE1
  NL2 --> CE1
  CE1 --> CE2
  NL3 --> CE3
  NL4 --> CE4
  NL5 --> CE5
  NL6 --> CE6
  NL7 --> CE7

  CE2 --> CE3
  CE2 --> CE4
  CE2 --> CE5
  CE2 --> CE6
  CE2 --> CE7
```

Sources:  
[clang/lib/Frontend/CompilerInstance.cpp:74-114](), [clang/lib/Lex/Preprocessor.cpp:1-100]()

### Semantic Analysis Layer: Concepts to Code Entities

```mermaid
graph TB
  subgraph "SemaConcepts"
    C1["DeclarationsVarsFunctionsClasses"]
    C2["ExpressionsAndStatements"]
    C3["TemplatesAndInstantiation"]
    C4["DiagnosticsAndErrorHandling"]
    C5["LifetimeSafetyAndOwnership"]
  end

  subgraph "SemaCodeEntities"
    E1["clang::SemaDecl.cpp"]
    E2["clang::SemaExpr.cpp"]
    E3["clang::SemaTemplate.cpp"]
    E4["clang/include/clang/Basic/DiagnosticSemaKinds.td"]
    E5["clang/lib/Analysis/LifetimeSafety/"]
  end

  C1 --> E1
  C2 --> E2
  C3 --> E3
  C4 --> E4
  C5 --> E5
```

Sources:  
[clang/lib/Sema/SemaChecking.cpp:1-60](), [clang/lib/AST/ASTContext.cpp:14-20]()

---

This overview page links each major Clang frontend component to detailed documentation in child pages, providing a structured approach to exploring the Clang frontend architecture.

For in-depth exploration, please refer to the following child pages:
- [Semantic Analysis and Lifetime Safety](#2.1)
- [CIR (Clang Intermediate Representation)](#2.2)
- [Clang Driver, Toolchain, and Frontend Infrastructure](#2.3)
- [Clang Static Analyzer and Code Quality Tools](#2.4)

---

# Page: Semantic Analysis and Lifetime Safety

# Semantic Analysis and Lifetime Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang-tools-extra/clangd/FindTarget.cpp](clang-tools-extra/clangd/FindTarget.cpp)
- [clang-tools-extra/clangd/Hover.cpp](clang-tools-extra/clangd/Hover.cpp)
- [clang-tools-extra/clangd/unittests/FindTargetTests.cpp](clang-tools-extra/clangd/unittests/FindTargetTests.cpp)
- [clang-tools-extra/clangd/unittests/HoverTests.cpp](clang-tools-extra/clangd/unittests/HoverTests.cpp)
- [clang/docs/OverflowBehaviorTypes.md](clang/docs/OverflowBehaviorTypes.md)
- [clang/docs/ReleaseNotes.md](clang/docs/ReleaseNotes.md)
- [clang/docs/ReturnAddressAuthenticationHardening.md](clang/docs/ReturnAddressAuthenticationHardening.md)
- [clang/include/clang-c/Index.h](clang/include/clang-c/Index.h)
- [clang/include/clang/AST/ASTConcept.h](clang/include/clang/AST/ASTConcept.h)
- [clang/include/clang/AST/ASTContext.h](clang/include/clang/AST/ASTContext.h)
- [clang/include/clang/AST/Decl.h](clang/include/clang/AST/Decl.h)
- [clang/include/clang/AST/DeclCXX.h](clang/include/clang/AST/DeclCXX.h)
- [clang/include/clang/AST/DeclFriend.h](clang/include/clang/AST/DeclFriend.h)
- [clang/include/clang/AST/ExprCXX.h](clang/include/clang/AST/ExprCXX.h)
- [clang/include/clang/AST/ExternalASTSource.h](clang/include/clang/AST/ExternalASTSource.h)
- [clang/include/clang/AST/NestedNameSpecifier.h](clang/include/clang/AST/NestedNameSpecifier.h)
- [clang/include/clang/AST/NestedNameSpecifierBase.h](clang/include/clang/AST/NestedNameSpecifierBase.h)
- [clang/include/clang/AST/PrettyPrinter.h](clang/include/clang/AST/PrettyPrinter.h)
- [clang/include/clang/AST/RecursiveASTVisitor.h](clang/include/clang/AST/RecursiveASTVisitor.h)
- [clang/include/clang/AST/Redeclarable.h](clang/include/clang/AST/Redeclarable.h)
- [clang/include/clang/AST/SemaProxy.h](clang/include/clang/AST/SemaProxy.h)
- [clang/include/clang/AST/Stmt.h](clang/include/clang/AST/Stmt.h)
- [clang/include/clang/AST/TypeBase.h](clang/include/clang/AST/TypeBase.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/Facts.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/Facts.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/FactsGenerator.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/FactsGenerator.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeAnnotations.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeAnnotations.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeSafety.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeSafety.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/LoanPropagation.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/LoanPropagation.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/Loans.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/Loans.h)
- [clang/include/clang/Analysis/Analyses/LifetimeSafety/Origins.h](clang/include/clang/Analysis/Analyses/LifetimeSafety/Origins.h)
- [clang/include/clang/Analysis/Analyses/ThreadSafetyCommon.h](clang/include/clang/Analysis/Analyses/ThreadSafetyCommon.h)
- [clang/include/clang/Basic/Attr.td](clang/include/clang/Basic/Attr.td)
- [clang/include/clang/Basic/AttrDocs.td](clang/include/clang/Basic/AttrDocs.td)
- [clang/include/clang/Basic/BuiltinHeaders.def](clang/include/clang/Basic/BuiltinHeaders.def)
- [clang/include/clang/Basic/DiagnosticASTKinds.td](clang/include/clang/Basic/DiagnosticASTKinds.td)
- [clang/include/clang/Basic/DiagnosticGroups.td](clang/include/clang/Basic/DiagnosticGroups.td)
- [clang/include/clang/Basic/DiagnosticSemaKinds.td](clang/include/clang/Basic/DiagnosticSemaKinds.td)
- [clang/include/clang/Basic/LangOptions.h](clang/include/clang/Basic/LangOptions.h)
- [clang/include/clang/Basic/StmtNodes.td](clang/include/clang/Basic/StmtNodes.td)
- [clang/include/clang/Basic/TokenKinds.def](clang/include/clang/Basic/TokenKinds.def)
- [clang/include/clang/Lex/Lexer.h](clang/include/clang/Lex/Lexer.h)
- [clang/include/clang/Lex/PreprocessingRecord.h](clang/include/clang/Lex/PreprocessingRecord.h)
- [clang/include/clang/Parse/Parser.h](clang/include/clang/Parse/Parser.h)
- [clang/include/clang/Parse/RAIIObjectsForParser.h](clang/include/clang/Parse/RAIIObjectsForParser.h)
- [clang/include/clang/Sema/Attr.h](clang/include/clang/Sema/Attr.h)
- [clang/include/clang/Sema/Sema.h](clang/include/clang/Sema/Sema.h)
- [clang/include/clang/Sema/SemaHLSL.h](clang/include/clang/Sema/SemaHLSL.h)
- [clang/include/clang/Sema/SemaProxy.h](clang/include/clang/Sema/SemaProxy.h)
- [clang/include/clang/Sema/Template.h](clang/include/clang/Sema/Template.h)
- [clang/include/clang/StaticAnalyzer/Core/PathSensitive/CallEvent.h](clang/include/clang/StaticAnalyzer/Core/PathSensitive/CallEvent.h)
- [clang/lib/AST/ASTContext.cpp](clang/lib/AST/ASTContext.cpp)
- [clang/lib/AST/ByteCode/Compiler.cpp](clang/lib/AST/ByteCode/Compiler.cpp)
- [clang/lib/AST/ByteCode/Context.cpp](clang/lib/AST/ByteCode/Context.cpp)
- [clang/lib/AST/ByteCode/Context.h](clang/lib/AST/ByteCode/Context.h)
- [clang/lib/AST/ByteCode/DeclOrExpr.h](clang/lib/AST/ByteCode/DeclOrExpr.h)
- [clang/lib/AST/ByteCode/Disasm.cpp](clang/lib/AST/ByteCode/Disasm.cpp)
- [clang/lib/AST/ByteCode/EvalEmitter.cpp](clang/lib/AST/ByteCode/EvalEmitter.cpp)
- [clang/lib/AST/ByteCode/EvalEmitter.h](clang/lib/AST/ByteCode/EvalEmitter.h)
- [clang/lib/AST/ByteCode/EvalSettings.h](clang/lib/AST/ByteCode/EvalSettings.h)
- [clang/lib/AST/ByteCode/EvaluationResult.cpp](clang/lib/AST/ByteCode/EvaluationResult.cpp)
- [clang/lib/AST/ByteCode/Frame.h](clang/lib/AST/ByteCode/Frame.h)
- [clang/lib/AST/ByteCode/Interp.cpp](clang/lib/AST/ByteCode/Interp.cpp)
- [clang/lib/AST/ByteCode/Interp.h](clang/lib/AST/ByteCode/Interp.h)
- [clang/lib/AST/ByteCode/InterpBuiltin.cpp](clang/lib/AST/ByteCode/InterpBuiltin.cpp)
- [clang/lib/AST/ByteCode/InterpBuiltinObjectSize.cpp](clang/lib/AST/ByteCode/InterpBuiltinObjectSize.cpp)
- [clang/lib/AST/ByteCode/InterpFrame.cpp](clang/lib/AST/ByteCode/InterpFrame.cpp)
- [clang/lib/AST/ByteCode/InterpFrame.h](clang/lib/AST/ByteCode/InterpFrame.h)
- [clang/lib/AST/ByteCode/InterpHelpers.h](clang/lib/AST/ByteCode/InterpHelpers.h)
- [clang/lib/AST/ByteCode/InterpState.cpp](clang/lib/AST/ByteCode/InterpState.cpp)
- [clang/lib/AST/ByteCode/InterpState.h](clang/lib/AST/ByteCode/InterpState.h)
- [clang/lib/AST/ByteCode/MemberPointer.h](clang/lib/AST/ByteCode/MemberPointer.h)
- [clang/lib/AST/ByteCode/Opcodes.td](clang/lib/AST/ByteCode/Opcodes.td)
- [clang/lib/AST/ByteCode/Pointer.cpp](clang/lib/AST/ByteCode/Pointer.cpp)
- [clang/lib/AST/ByteCode/Pointer.h](clang/lib/AST/ByteCode/Pointer.h)
- [clang/lib/AST/ByteCode/Program.cpp](clang/lib/AST/ByteCode/Program.cpp)
- [clang/lib/AST/ByteCode/Record.cpp](clang/lib/AST/ByteCode/Record.cpp)
- [clang/lib/AST/ByteCode/Record.h](clang/lib/AST/ByteCode/Record.h)
- [clang/lib/AST/ByteCode/State.cpp](clang/lib/AST/ByteCode/State.cpp)
- [clang/lib/AST/ByteCode/State.h](clang/lib/AST/ByteCode/State.h)
- [clang/lib/AST/Decl.cpp](clang/lib/AST/Decl.cpp)
- [clang/lib/AST/ExprConstShared.h](clang/lib/AST/ExprConstShared.h)
- [clang/lib/AST/ExprConstant.cpp](clang/lib/AST/ExprConstant.cpp)
- [clang/lib/AST/ItaniumMangle.cpp](clang/lib/AST/ItaniumMangle.cpp)
- [clang/lib/AST/JSONNodeDumper.cpp](clang/lib/AST/JSONNodeDumper.cpp)
- [clang/lib/AST/NestedNameSpecifier.cpp](clang/lib/AST/NestedNameSpecifier.cpp)
- [clang/lib/AST/Stmt.cpp](clang/lib/AST/Stmt.cpp)
- [clang/lib/AST/StmtProfile.cpp](clang/lib/AST/StmtProfile.cpp)
- [clang/lib/AST/TemplateName.cpp](clang/lib/AST/TemplateName.cpp)
- [clang/lib/AST/Type.cpp](clang/lib/AST/Type.cpp)
- [clang/lib/AST/TypePrinter.cpp](clang/lib/AST/TypePrinter.cpp)
- [clang/lib/Analysis/LifetimeSafety/Checker.cpp](clang/lib/Analysis/LifetimeSafety/Checker.cpp)
- [clang/lib/Analysis/LifetimeSafety/Facts.cpp](clang/lib/Analysis/LifetimeSafety/Facts.cpp)
- [clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp](clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp)
- [clang/lib/Analysis/LifetimeSafety/LifetimeAnnotations.cpp](clang/lib/Analysis/LifetimeSafety/LifetimeAnnotations.cpp)
- [clang/lib/Analysis/LifetimeSafety/LifetimeSafety.cpp](clang/lib/Analysis/LifetimeSafety/LifetimeSafety.cpp)
- [clang/lib/Analysis/LifetimeSafety/LiveOrigins.cpp](clang/lib/Analysis/LifetimeSafety/LiveOrigins.cpp)
- [clang/lib/Analysis/LifetimeSafety/LoanPropagation.cpp](clang/lib/Analysis/LifetimeSafety/LoanPropagation.cpp)
- [clang/lib/Analysis/LifetimeSafety/Loans.cpp](clang/lib/Analysis/LifetimeSafety/Loans.cpp)
- [clang/lib/Analysis/LifetimeSafety/Origins.cpp](clang/lib/Analysis/LifetimeSafety/Origins.cpp)
- [clang/lib/Analysis/ThreadSafetyCommon.cpp](clang/lib/Analysis/ThreadSafetyCommon.cpp)
- [clang/lib/CodeGen/CGExprCXX.cpp](clang/lib/CodeGen/CGExprCXX.cpp)
- [clang/lib/Frontend/PrintPreprocessedOutput.cpp](clang/lib/Frontend/PrintPreprocessedOutput.cpp)
- [clang/lib/Interpreter/IncrementalParser.cpp](clang/lib/Interpreter/IncrementalParser.cpp)
- [clang/lib/Lex/Lexer.cpp](clang/lib/Lex/Lexer.cpp)
- [clang/lib/Lex/PPDirectives.cpp](clang/lib/Lex/PPDirectives.cpp)
- [clang/lib/Lex/PPLexerChange.cpp](clang/lib/Lex/PPLexerChange.cpp)
- [clang/lib/Lex/Preprocessor.cpp](clang/lib/Lex/Preprocessor.cpp)
- [clang/lib/Parse/ParseCXXInlineMethods.cpp](clang/lib/Parse/ParseCXXInlineMethods.cpp)
- [clang/lib/Parse/ParseDecl.cpp](clang/lib/Parse/ParseDecl.cpp)
- [clang/lib/Parse/ParseDeclCXX.cpp](clang/lib/Parse/ParseDeclCXX.cpp)
- [clang/lib/Parse/ParseExpr.cpp](clang/lib/Parse/ParseExpr.cpp)
- [clang/lib/Parse/ParseExprCXX.cpp](clang/lib/Parse/ParseExprCXX.cpp)
- [clang/lib/Parse/ParseObjc.cpp](clang/lib/Parse/ParseObjc.cpp)
- [clang/lib/Parse/ParseStmt.cpp](clang/lib/Parse/ParseStmt.cpp)
- [clang/lib/Parse/ParseTentative.cpp](clang/lib/Parse/ParseTentative.cpp)
- [clang/lib/Parse/Parser.cpp](clang/lib/Parse/Parser.cpp)
- [clang/lib/Sema/DeclSpec.cpp](clang/lib/Sema/DeclSpec.cpp)
- [clang/lib/Sema/SemaBoundsSafety.cpp](clang/lib/Sema/SemaBoundsSafety.cpp)
- [clang/lib/Sema/SemaCXXScopeSpec.cpp](clang/lib/Sema/SemaCXXScopeSpec.cpp)
- [clang/lib/Sema/SemaChecking.cpp](clang/lib/Sema/SemaChecking.cpp)
- [clang/lib/Sema/SemaCodeComplete.cpp](clang/lib/Sema/SemaCodeComplete.cpp)
- [clang/lib/Sema/SemaConcept.cpp](clang/lib/Sema/SemaConcept.cpp)
- [clang/lib/Sema/SemaDecl.cpp](clang/lib/Sema/SemaDecl.cpp)
- [clang/lib/Sema/SemaDeclAttr.cpp](clang/lib/Sema/SemaDeclAttr.cpp)
- [clang/lib/Sema/SemaDeclCXX.cpp](clang/lib/Sema/SemaDeclCXX.cpp)
- [clang/lib/Sema/SemaExpr.cpp](clang/lib/Sema/SemaExpr.cpp)
- [clang/lib/Sema/SemaExprCXX.cpp](clang/lib/Sema/SemaExprCXX.cpp)
- [clang/lib/Sema/SemaLifetimeSafety.h](clang/lib/Sema/SemaLifetimeSafety.h)
- [clang/lib/Sema/SemaModule.cpp](clang/lib/Sema/SemaModule.cpp)
- [clang/lib/Sema/SemaTemplate.cpp](clang/lib/Sema/SemaTemplate.cpp)
- [clang/lib/Sema/SemaTemplateDeduction.cpp](clang/lib/Sema/SemaTemplateDeduction.cpp)
- [clang/lib/Sema/SemaTemplateInstantiate.cpp](clang/lib/Sema/SemaTemplateInstantiate.cpp)
- [clang/lib/Sema/SemaTemplateInstantiateDecl.cpp](clang/lib/Sema/SemaTemplateInstantiateDecl.cpp)
- [clang/lib/Sema/SemaTemplateVariadic.cpp](clang/lib/Sema/SemaTemplateVariadic.cpp)
- [clang/lib/Sema/SemaType.cpp](clang/lib/Sema/SemaType.cpp)
- [clang/lib/Serialization/MultiOnDiskHashTable.h](clang/lib/Serialization/MultiOnDiskHashTable.h)
- [clang/test/AST/ByteCode/builtin-functions.cpp](clang/test/AST/ByteCode/builtin-functions.cpp)
- [clang/test/AST/ByteCode/c.c](clang/test/AST/ByteCode/c.c)
- [clang/test/AST/ByteCode/cxx20.cpp](clang/test/AST/ByteCode/cxx20.cpp)
- [clang/test/AST/ByteCode/cxx23.cpp](clang/test/AST/ByteCode/cxx23.cpp)
- [clang/test/AST/ByteCode/cxx2a.cpp](clang/test/AST/ByteCode/cxx2a.cpp)
- [clang/test/AST/ByteCode/invalid.cpp](clang/test/AST/ByteCode/invalid.cpp)
- [clang/test/AST/ByteCode/records.cpp](clang/test/AST/ByteCode/records.cpp)
- [clang/test/AST/HLSL/StructPassing-AST.hlsl](clang/test/AST/HLSL/StructPassing-AST.hlsl)
- [clang/test/AST/static-compound-literals-crash.cpp](clang/test/AST/static-compound-literals-crash.cpp)
- [clang/test/AST/static-compound-literals-reeval.cpp](clang/test/AST/static-compound-literals-reeval.cpp)
- [clang/test/Analysis/cstring-syntax.c](clang/test/Analysis/cstring-syntax.c)
- [clang/test/Analysis/std-c-library-functions-arg-constraints.c](clang/test/Analysis/std-c-library-functions-arg-constraints.c)
- [clang/test/Analysis/stream-noopen.c](clang/test/Analysis/stream-noopen.c)
- [clang/test/C/C23/n3007.c](clang/test/C/C23/n3007.c)
- [clang/test/C/C2y/n3267.c](clang/test/C/C2y/n3267.c)
- [clang/test/CXX/basic/basic.start/basic.start.main/p2.cpp](clang/test/CXX/basic/basic.start/basic.start.main/p2.cpp)
- [clang/test/CXX/class/class.compare/class.compare.default/p4.cpp](clang/test/CXX/class/class.compare/class.compare.default/p4.cpp)
- [clang/test/CXX/drs/cwg13xx.cpp](clang/test/CXX/drs/cwg13xx.cpp)
- [clang/test/CXX/drs/cwg18xx.cpp](clang/test/CXX/drs/cwg18xx.cpp)
- [clang/test/CXX/drs/cwg29xx.cpp](clang/test/CXX/drs/cwg29xx.cpp)
- [clang/test/CXX/temp/temp.constr/temp.constr.normal/p1.cpp](clang/test/CXX/temp/temp.constr/temp.constr.normal/p1.cpp)
- [clang/test/CodeGen/AArch64/fpm-helpers.c](clang/test/CodeGen/AArch64/fpm-helpers.c)
- [clang/test/CodeGen/builtin-clear-padding-codegen.c](clang/test/CodeGen/builtin-clear-padding-codegen.c)
- [clang/test/CodeGen/pr4349.c](clang/test/CodeGen/pr4349.c)
- [clang/test/CodeGen/unique-internal-linkage-names.cpp](clang/test/CodeGen/unique-internal-linkage-names.cpp)
- [clang/test/CodeGenCXX/GH176161.cpp](clang/test/CodeGenCXX/GH176161.cpp)
- [clang/test/CodeGenCXX/GH212106.cpp](clang/test/CodeGenCXX/GH212106.cpp)
- [clang/test/CodeGenCXX/big-endian-oversized-bitfield.cpp](clang/test/CodeGenCXX/big-endian-oversized-bitfield.cpp)
- [clang/test/CodeGenCXX/builtin-clear-padding-codegen.cpp](clang/test/CodeGenCXX/builtin-clear-padding-codegen.cpp)
- [clang/test/CodeGenCXX/gh196469-default-member-init-lambda-capture-copy.cpp](clang/test/CodeGenCXX/gh196469-default-member-init-lambda-capture-copy.cpp)
- [clang/test/CodeGenCXX/gh196469-default-member-init-lambda-cleanup.cpp](clang/test/CodeGenCXX/gh196469-default-member-init-lambda-cleanup.cpp)
- [clang/test/CodeGenCXX/mangle-concept.cpp](clang/test/CodeGenCXX/mangle-concept.cpp)
- [clang/test/CodeGenCXX/mangle-cxx2a.cpp](clang/test/CodeGenCXX/mangle-cxx2a.cpp)
- [clang/test/CodeGenCXX/mangle-template.cpp](clang/test/CodeGenCXX/mangle-template.cpp)
- [clang/test/CodeGenCXX/new-array-cookie-overflow.cpp](clang/test/CodeGenCXX/new-array-cookie-overflow.cpp)
- [clang/test/CodeGenCXX/new_hot_cold.cpp](clang/test/CodeGenCXX/new_hot_cold.cpp)
- [clang/test/CodeGenCXX/operator-new.cpp](clang/test/CodeGenCXX/operator-new.cpp)
- [clang/test/CodeGenHLSL/BasicFeatures/StructPassing.hlsl](clang/test/CodeGenHLSL/BasicFeatures/StructPassing.hlsl)
- [clang/test/CodeGenHLSL/semantics/interpolation-aggregate.hlsl](clang/test/CodeGenHLSL/semantics/interpolation-aggregate.hlsl)
- [clang/test/CodeGenHLSL/semantics/interpolation-spirv.hlsl](clang/test/CodeGenHLSL/semantics/interpolation-spirv.hlsl)
- [clang/test/CodeGenHLSL/semantics/semantic.nested.vs.hlsl](clang/test/CodeGenHLSL/semantics/semantic.nested.vs.hlsl)
- [clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.c](clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.c)
- [clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.cpp](clang/test/DebugInfo/Generic/unique-internal-linkage-names-dwarf.cpp)
- [clang/test/Interpreter/execute.cpp](clang/test/Interpreter/execute.cpp)
- [clang/test/Interpreter/failed-input-keeps-redecls.cpp](clang/test/Interpreter/failed-input-keeps-redecls.cpp)
- [clang/test/Modules/concept-specialization-deserialization.cppm](clang/test/Modules/concept-specialization-deserialization.cppm)
- [clang/test/Modules/include-after-imports-enums.cppm](clang/test/Modules/include-after-imports-enums.cppm)
- [clang/test/Modules/mismatched_global_module_sate.cppm](clang/test/Modules/mismatched_global_module_sate.cppm)
- [clang/test/Parser/GH209503.mm](clang/test/Parser/GH209503.mm)
- [clang/test/Parser/MicrosoftExtensions.cpp](clang/test/Parser/MicrosoftExtensions.cpp)
- [clang/test/Parser/c23-enum-generic-assoc.c](clang/test/Parser/c23-enum-generic-assoc.c)
- [clang/test/Parser/c2y-if-decl-while.c](clang/test/Parser/c2y-if-decl-while.c)
- [clang/test/Parser/cuda-operator-lesslessless.cu](clang/test/Parser/cuda-operator-lesslessless.cu)
- [clang/test/Parser/cxx-condition.cpp](clang/test/Parser/cxx-condition.cpp)
- [clang/test/Parser/cxx0x-attributes.cpp](clang/test/Parser/cxx0x-attributes.cpp)
- [clang/test/Parser/cxx0x-keyword-attributes.cpp](clang/test/Parser/cxx0x-keyword-attributes.cpp)
- [clang/test/ParserHLSL/group_shared.hlsl](clang/test/ParserHLSL/group_shared.hlsl)
- [clang/test/Preprocessor/embed___has_embed_parsing_errors.c](clang/test/Preprocessor/embed___has_embed_parsing_errors.c)
- [clang/test/Preprocessor/embed_parameter_limit.c](clang/test/Preprocessor/embed_parameter_limit.c)
- [clang/test/Sema/LifetimeSafety/annotation-suggestions.cpp](clang/test/Sema/LifetimeSafety/annotation-suggestions.cpp)
- [clang/test/Sema/LifetimeSafety/dangling-field.cpp](clang/test/Sema/LifetimeSafety/dangling-field.cpp)
- [clang/test/Sema/LifetimeSafety/enable-by-single-strict-diag.cpp](clang/test/Sema/LifetimeSafety/enable-by-single-strict-diag.cpp)
- [clang/test/Sema/LifetimeSafety/explicit-object-param-no-crash.cpp](clang/test/Sema/LifetimeSafety/explicit-object-param-no-crash.cpp)
- [clang/test/Sema/LifetimeSafety/invalidations.cpp](clang/test/Sema/LifetimeSafety/invalidations.cpp)
- [clang/test/Sema/LifetimeSafety/nocfg.cpp](clang/test/Sema/LifetimeSafety/nocfg.cpp)
- [clang/test/Sema/LifetimeSafety/noescape-violation.cpp](clang/test/Sema/LifetimeSafety/noescape-violation.cpp)
- [clang/test/Sema/LifetimeSafety/safety.cpp](clang/test/Sema/LifetimeSafety/safety.cpp)
- [clang/test/Sema/aarch64-fpm-helpers.c](clang/test/Sema/aarch64-fpm-helpers.c)
- [clang/test/Sema/attr-diagnose-as-builtin.c](clang/test/Sema/attr-diagnose-as-builtin.c)
- [clang/test/Sema/attr-overflow-behavior.cpp](clang/test/Sema/attr-overflow-behavior.cpp)
- [clang/test/Sema/builtins.c](clang/test/Sema/builtins.c)
- [clang/test/Sema/format-strings-implicit-attributes.c](clang/test/Sema/format-strings-implicit-attributes.c)
- [clang/test/Sema/fp16vec-sema.c](clang/test/Sema/fp16vec-sema.c)
- [clang/test/Sema/large-bit-int.c](clang/test/Sema/large-bit-int.c)
- [clang/test/Sema/nonnull.c](clang/test/Sema/nonnull.c)
- [clang/test/Sema/overflow-behavior-atomic.c](clang/test/Sema/overflow-behavior-atomic.c)
- [clang/test/Sema/overflow-behavior-qualifiers.c](clang/test/Sema/overflow-behavior-qualifiers.c)
- [clang/test/Sema/redefine_extname.c](clang/test/Sema/redefine_extname.c)
- [clang/test/Sema/redefine_extname.cpp](clang/test/Sema/redefine_extname.cpp)
- [clang/test/Sema/types.c](clang/test/Sema/types.c)
- [clang/test/Sema/vector-ops.c](clang/test/Sema/vector-ops.c)
- [clang/test/Sema/warn-fortify-source.c](clang/test/Sema/warn-fortify-source.c)
- [clang/test/Sema/warn-strlcpycat-size.c](clang/test/Sema/warn-strlcpycat-size.c)
- [clang/test/Sema/warn-thread-safety-analysis.c](clang/test/Sema/warn-thread-safety-analysis.c)
- [clang/test/SemaCUDA/cluster_dims.cu](clang/test/SemaCUDA/cluster_dims.cu)
- [clang/test/SemaCXX/MicrosoftExtensions.cpp](clang/test/SemaCXX/MicrosoftExtensions.cpp)
- [clang/test/SemaCXX/aggregate-default-member-initializers.cpp](clang/test/SemaCXX/aggregate-default-member-initializers.cpp)
- [clang/test/SemaCXX/concept-crash-on-diagnostic.cpp](clang/test/SemaCXX/concept-crash-on-diagnostic.cpp)
- [clang/test/SemaCXX/cxx20-default-compare.cpp](clang/test/SemaCXX/cxx20-default-compare.cpp)
- [clang/test/SemaCXX/cxx2b-consteval-propagate.cpp](clang/test/SemaCXX/cxx2b-consteval-propagate.cpp)
- [clang/test/SemaCXX/cxx2c-fold-exprs.cpp](clang/test/SemaCXX/cxx2c-fold-exprs.cpp)
- [clang/test/SemaCXX/cxx2c-pack-indexing.cpp](clang/test/SemaCXX/cxx2c-pack-indexing.cpp)
- [clang/test/SemaCXX/cxx2d-pack-indexing-template.cpp](clang/test/SemaCXX/cxx2d-pack-indexing-template.cpp)
- [clang/test/SemaCXX/delete-non-virtual-dtor.cpp](clang/test/SemaCXX/delete-non-virtual-dtor.cpp)
- [clang/test/SemaCXX/dllexport.cpp](clang/test/SemaCXX/dllexport.cpp)
- [clang/test/SemaCXX/dllimport.cpp](clang/test/SemaCXX/dllimport.cpp)
- [clang/test/SemaCXX/gh196469-default-member-init-lambda-capture.cpp](clang/test/SemaCXX/gh196469-default-member-init-lambda-capture.cpp)
- [clang/test/SemaCXX/make_integer_seq.cpp](clang/test/SemaCXX/make_integer_seq.cpp)
- [clang/test/SemaCXX/new-delete.cpp](clang/test/SemaCXX/new-delete.cpp)
- [clang/test/SemaCXX/paren-list-agg-init.cpp](clang/test/SemaCXX/paren-list-agg-init.cpp)
- [clang/test/SemaCXX/source_location.cpp](clang/test/SemaCXX/source_location.cpp)
- [clang/test/SemaCXX/sugar-common-types.cpp](clang/test/SemaCXX/sugar-common-types.cpp)
- [clang/test/SemaCXX/vector-shuffle.cpp](clang/test/SemaCXX/vector-shuffle.cpp)
- [clang/test/SemaCXX/vector.cpp](clang/test/SemaCXX/vector.cpp)
- [clang/test/SemaCXX/warn-thread-safety-analysis.cpp](clang/test/SemaCXX/warn-thread-safety-analysis.cpp)
- [clang/test/SemaCXX/warn-thread-safety-parsing.cpp](clang/test/SemaCXX/warn-thread-safety-parsing.cpp)
- [clang/test/SemaHLSL/BuiltIns/resource_getpointer-errors.hlsl](clang/test/SemaHLSL/BuiltIns/resource_getpointer-errors.hlsl)
- [clang/test/SemaOpenCL/invalid-pipes-cl2.0.cl](clang/test/SemaOpenCL/invalid-pipes-cl2.0.cl)
- [clang/test/SemaTemplate/GH71595.cpp](clang/test/SemaTemplate/GH71595.cpp)
- [clang/test/SemaTemplate/concepts-lambda.cpp](clang/test/SemaTemplate/concepts-lambda.cpp)
- [clang/test/SemaTemplate/concepts.cpp](clang/test/SemaTemplate/concepts.cpp)
- [clang/test/SemaTemplate/instantiate-var-template.cpp](clang/test/SemaTemplate/instantiate-var-template.cpp)
- [clang/test/SemaTemplate/partial-order.cpp](clang/test/SemaTemplate/partial-order.cpp)
- [clang/test/SemaTemplate/temp_arg_nontype_arg_type.cpp](clang/test/SemaTemplate/temp_arg_nontype_arg_type.cpp)
- [clang/test/SemaTemplate/temp_arg_nontype_ref.cpp](clang/test/SemaTemplate/temp_arg_nontype_ref.cpp)
- [clang/test/SemaTemplate/temp_arg_template_p0522.cpp](clang/test/SemaTemplate/temp_arg_template_p0522.cpp)
- [clang/unittests/AST/SourceLocationTest.cpp](clang/unittests/AST/SourceLocationTest.cpp)
- [clang/unittests/Lex/PPDependencyDirectivesTest.cpp](clang/unittests/Lex/PPDependencyDirectivesTest.cpp)
- [clang/unittests/Sema/CMakeLists.txt](clang/unittests/Sema/CMakeLists.txt)
- [clang/unittests/Sema/LifetimeBoundImplicitThisTest.cpp](clang/unittests/Sema/LifetimeBoundImplicitThisTest.cpp)
- [clang/unittests/Sema/SemaModuleTest.cpp](clang/unittests/Sema/SemaModuleTest.cpp)
- [clang/unittests/Serialization/LoadSpecLazilyTest.cpp](clang/unittests/Serialization/LoadSpecLazilyTest.cpp)
- [clang/utils/TableGen/ClangAttrEmitter.cpp](clang/utils/TableGen/ClangAttrEmitter.cpp)
- [clang/utils/TableGen/NeonEmitter.cpp](clang/utils/TableGen/NeonEmitter.cpp)
- [clang/www/cxx_dr_status.html](clang/www/cxx_dr_status.html)
- [llvm/include/llvm/Frontend/HLSL/SemanticSignatures.h](llvm/include/llvm/Frontend/HLSL/SemanticSignatures.h)
- [llvm/test/CodeGen/SPIRV/capability-SampleRateShading.ll](llvm/test/CodeGen/SPIRV/capability-SampleRateShading.ll)

</details>



## Purpose and Scope

This document describes Clang's semantic analysis (`Sema`) infrastructure, focusing on language validation, type handling, overload resolution, template deduction, constant expression evaluation, and temporal memory safety:

1.  **Core Semantic Analysis**: The `Sema` class (`[clang/include/clang/Sema/Sema.h]()`) and its role in type checking (`SemaType`), overload resolution (`SemaOverload`), template deduction (`SemaTemplateDeduction`), and validation of C/C++ language constructs (`[clang/lib/Sema/SemaDecl.cpp]()`).
2.  **Lifetime Safety Analysis**: CFG-based intra-procedural analysis for detecting use-after-free and dangling pointer/reference bugs located in `clang/lib/Analysis/LifetimeSafety/` using the components `Facts`, `Loans`, `Origins`, `LiveOrigins`, `MovedLoans`, `LoanPropagation`, and the `Checker` (`[clang/lib/Analysis/LifetimeSafety/Checker.cpp]()`).
3.  **Unsafe Buffer Usage & Attributes**: Detection of unsafe pointer/buffer operations alongside attribute processing for `[[clang::lifetimebound]]` and GSL Owner/Pointer annotations (`[[gsl::Owner]]`, `[[gsl::Pointer]]`).
4.  **Constant Expression Evaluation**: The implementation of the C++ constant expression evaluator, including the traditional `ExprConstant` evaluator (`[clang/lib/AST/ExprConstant.cpp]()`) and the new `ByteCode` interpreter constexpr VM (`[clang/lib/AST/ByteCode/Compiler.cpp]()`, `[clang/lib/AST/ByteCode/Interp.cpp]()`).
5.  **C++ Class Semantics and DR Tracking**: Management of C++ class hierarchies, member initialization (`[clang/lib/Sema/SemaDeclCXX.cpp]()`), and tracking of C++ Defect Report (DR) implementation status.

Sources: `[clang/include/clang/Sema/Sema.h:1-40]()`, `[clang/lib/Sema/SemaDecl.cpp:78-88]()`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]()`, `[clang/lib/AST/ExprConstant.cpp:1-33]()`

---

## Semantic Analysis Architecture

### The `Sema` Class and Analysis Integration

Clang's semantic analysis is centralized in the `Sema` class (`[clang/include/clang/Sema/Sema.h]()`), which performs type checking, declaration lookup, and coordinates with analysis-based warnings (`AnalysisBasedWarnings`). Specialized sub-components handle language-specific extensions and target-specific semantics.

**`Sema` Class Hierarchy and Dependencies**

```mermaid
graph TB
    subgraph "Sema Core Layer"
    Sema["Sema"]
    SemaBase["SemaBase"]
    end

    subgraph "Language Modules"
    SemaCUDA["SemaCUDA"]
    SemaOpenMP["SemaOpenMP"]
    SemaObjC["SemaObjC"]
    SemaHLSL["SemaHLSL"]
    SemaRISCV["SemaRISCV"]
    end

    subgraph "Context & Infrastructure"
    ASTContext["ASTContext"]
    Preprocessor["Preprocessor"]
    Diagnostics["DiagnosticsEngine"]
    AnalysisWarnings["AnalysisBasedWarnings"]
    end

    Sema --> SemaCUDA
    Sema --> SemaOpenMP
    Sema --> SemaObjC
    Sema --> SemaHLSL
    Sema --> SemaRISCV

    SemaBase -.->|"inherits"-.-> SemaCUDA
    SemaBase -.->|"inherits"-.-> SemaOpenMP

    Sema --> ASTContext
    Sema --> Preprocessor
    Sema --> Diagnostics
    Sema --> AnalysisWarnings
```

The `Sema` class is the main driver of semantic analysis, responsible for managing the AST context (`ASTContext`), diagnostics, and preprocessing state. It delegates work to specialized submodules here for CUDA, OpenMP, Objective-C, HLSL, and RISC-V.

Sources: `[clang/lib/Sema/SemaDecl.cpp:78-88]`, `[clang/lib/Sema/SemaExpr.cpp:77-109]`, `[clang/lib/Sema/AnalysisBasedWarnings.cpp:15-68]()`

---

### Type Handling (`SemaType`), Overload Resolution, and Template Deduction

Clang's semantic analysis incorporates several subsystems for managing C++ type semantics and template processing:

- **Type Handling (`SemaType.cpp`)**: Converts declared types and qualifiers represented as `TypeLoc` entries into canonical `QualType`s used throughout analysis. Handles dependent types, arrays, pointers, function types, and more.

- **Overload Resolution (`SemaOverload.cpp`)**: Implements the standard overload resolution mechanism. It manages collections of candidate functions (`OverloadCandidateSet`), ranks conversion sequences, and selects the best viable candidate per the C++ standard rules.

- **Template Deduction (`SemaTemplateDeduction.cpp`)**: Facilitates template argument deduction for function templates and class template argument deduction (CTAD). Handles multilevel nested templates and interacts with instantiation contexts.

Sources: `[clang/lib/Sema/SemaDecl.cpp:13-75]`, `[clang/lib/Sema/SemaTemplate.cpp:60-99]`, `[clang/lib/Sema/SemaTemplateDeduction.cpp:1-25]()`

---

## Lifetime Safety Analysis

### Overview and Design

Clang provides a lifetime safety analysis that checks for temporal memory safety bugs such as use-after-free, dangling pointers, and references returned from destructed objects. This analysis is intra-procedural and operates on the control flow graph (CFG). It is implemented in `clang/lib/Analysis/LifetimeSafety/`.

The analysis relies heavily on the concepts of:

- **Origin**: The source memory object or storage location (e.g., variable declaration or parameter).
- **Loan**: A reference or pointer that borrows from an origin.
- **LiveOrigins**: Sets of origins that are live at certain points in the CFG.
- **MovedLoans**: Loans invalidated by move operations.
- **LoanPropagation**: Logic to propagate loans and track their validity across CFG paths.
- **Facts**: Data representing lifetime-related events extracted by the `FactsGenerator` from AST and CFG (`[clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp]()`).

It uses lifetime-bound attributes and GSL annotations to improve the precision of analysis.

```mermaid
graph TB
    subgraph "Lifetime Safety Analysis Engine"
    CFG["CFG"]
    FactsGenerator["FactsGenerator"]
    Checker["Checker"]
    end

    subgraph "Data Components"
    Origins["Origins / LiveOrigins"]
    Loans["Loans / MovedLoans"]
    Propagation["LoanPropagation"]
    end

    CFG --> FactsGenerator
    FactsGenerator --> Origins
    FactsGenerator --> Loans
    Origins --> Propagation
    Loans --> Propagation
    Propagation --> Checker
    Checker --> DiagnosticWarnings["Lifetime Safety Warnings & Errors"]
```

Sources: `[clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp:33-87]`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]()`

---

### Core Data Structures

- **Origins**  
  Represent tracked memory/storage locals. Instances often correspond to `VarDecls`, function parameters, or materialized temporaries (`MaterializeTemporaryExpr`). Origins serve as the anchor points for loans.

- **Loans**  
  Represent references or pointers borrowing from an origin. Loans become invalid once the origin goes out of scope or is nullified (e.g., after destruction). Loan objects track borrow edges and relate to CFG paths.

- **LiveOrigins and MovedLoans**  
  LiveOrigins track currently live memory origins at CFG points, used to detect use-after-free or invalid accesses. MovedLoans keep track of loans invalidated by move operations, helping detect dangling references resulting from moving objects.

- **LoanPropagation**  
  Implements a dataflow algorithm propagating loan reachability and invalidation facts across CFG basic blocks, combining with transfer functions based on statements and control-flow edges.

- **Facts**  
  The `FactsGenerator` emits lifetime-related facts to drive the analysis, such as borrow facts, kill facts (destruction), materialization facts, and so on.

Sources: `[clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp:33-87]`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]()`

---

### Attribute Processing: `[[clang::lifetimebound]]` and GSL Annotations

Clang processes lifetime control attributes to assist and refine lifetime safety analysis:

- `[[clang::lifetimebound]]`: Applied to function parameters or method arguments to indicate that the return value's lifetime is bound (tied) to those parameters’ lifetimes. For example, container member functions returning references that alias an owned container parameter.

- GSL (Guideline Support Library) annotations (`[[gsl::Owner]]` and `[[gsl::Pointer]]`): These mark types as owning or non-owning pointers, enabling Clang's lifetime safety checker to interpret pointer semantics correctly.

Sources: `[clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeAnnotations.h:1-40]`, `[clang/lib/Sema/SemaDeclAttr.cpp:1-50]()`

---

## Unsafe Buffer Usage Warnings

The semantic analysis layer includes checks against unsafe buffer operations (`[clang/lib/Sema/SemaChecking.cpp:1-122]()`). These warnings are designed to proactively detect dubious pointer arithmetic, array indexing, or subscripting patterns that may lead to buffer overflows or memory corruption.

For example, raw pointer subscripting without bounds checks emits warnings encouraging safer code using `std::span` or other safer abstractions.

These diagnostics are emitted in `SemaChecking.cpp` by walking expressions and inspecting certain conditions (e.g., pointer arithmetic on raw pointers and array subscripting).

Sources: `[clang/lib/Sema/SemaChecking.cpp:1-122]`, `[clang/include/clang/Basic/DiagnosticSemaKinds.td:1-50]()`

---

## Constant Expression Evaluation

### Traditional Evaluator (`ExprConstant.cpp`) and ByteCode Interpreter (`clang/lib/AST/ByteCode/`)

Clang evaluates constant expressions with two complementary approaches:

1. **Traditional Evaluator (`ExprConstant.cpp`)**  
   An AST-walking interpreter (`[clang/lib/AST/ExprConstant.cpp:1-33]()`) that attempts constant folding by recursively evaluating subexpressions, managing evaluation contexts with `EvalInfo`, and supporting diagnostics for non-constant constructs.

2. **ByteCode Interpreter (constexpr VM)**  
   A stack-based virtual machine that compiles AST expressions into a bytecode representation to speed up constant evaluation (`[clang/lib/AST/ByteCode/Compiler.cpp:1-65]()`). This interpreter is implemented in the `clang/lib/AST/ByteCode/` directory.

**Bytecode Interpreter Architecture**

| Component            | Responsibility / Role                        | Source File                          |
|----------------------|---------------------------------------------|------------------------------------|
| `Compiler<Emitter>`  | Compiles C++ AST expressions into VM opcodes| `[clang/lib/AST/ByteCode/Compiler.cpp:1-65]()` |
| `InterpState`         | Manages evaluation state, type stack, diagnostics | `[clang/lib/AST/ByteCode/InterpState.h:1-40]()` |
| `InterpFrame`         | Represents an active function call frame in the VM | `[clang/lib/AST/ByteCode/InterpFrame.cpp:1-30]()` |
| `Program`             | Contains global program representation, function descriptors | `[clang/lib/AST/ByteCode/Program.cpp:1-45]()` |
| `Pointer`             | Tracks pointers within the VM, including subobjects and lifetimes | `[clang/lib/AST/ByteCode/Pointer.cpp:1-30]()` |

The bytecode interpreter enables more efficient constant evaluation by pre-processing AST nodes into a compact opcode stream and interpreting them in a deterministic VM. It handles all C++ constructs supported as constexpr.

Sources: `[clang/lib/AST/ByteCode/Compiler.cpp:30-110]`, `[clang/lib/AST/ByteCode/Interp.cpp:1-50]`, `[clang/lib/AST/ByteCode/Interp.h:15-35]()`, `[clang/lib/AST/ExprConstant.cpp:1-33]()`

---

## C++ Class Semantics and Defect Reports

### `SemaDeclCXX` and Class Semantics

`SemaDeclCXX.cpp` implements semantic checks and handling for C++ declarations related to classes:

- **Default Argument Checks**  
  `CheckDefaultArgumentVisitor` verifies that default arguments do not improperly refer to local variables, function parameters, or `this` pointers, which would be illegal. It manages walking default argument expressions and performing these validations reliably.

- **Class Layout and Initialization**  
  Implements handling for virtual base tables, member initializer lists, and access checks. Also facilitates correct semantic handling of special member functions, including implicit constructors, copy/move operations, and destructors.

```mermaid
graph TB
    classCSema["SemaDeclCXX"]
    DecCheck["CheckDefaultArgumentVisitor"]
    ClassLayout["Class Layout & Initialization"]
    SpecialMembers["Special Member Functions"]
    DRTracking["C++ DR Status Tracking"]

    classCSema --> DecCheck
    classCSema --> ClassLayout
    classCSema --> SpecialMembers
```

Sources: `[clang/lib/Sema/SemaDeclCXX.cpp:1-40]`, `[clang/lib/Sema/SemaDeclCXX.cpp:72-150]()`

---

### C++ Defect Report (DR) Status Tracking

Clang maintains an external status document tracking the implementation progress of various C++ Defect Reports (DRs). This document, located in `clang/www/cxx_dr_status.html`, maps CWG defect numbers, relevant standard revisions, and Clang versions where fixes or conformance was achieved.

This resource helps developers and contributors understand which C++ Core Working Group DRs have been addressed in Clang’s semantic analysis.

Sources: `[clang/www/cxx_dr_status.html:1-80]()`

---

## Semantic Diagnostics

Semantic analysis diagnostics are specified in `DiagnosticSemaKinds.td`. This TableGen file defines a broad set of warnings and errors related to semantic issues, such as:

- Type incompatibilities
- C++ standard conformance warnings (C++11/14/17/20/23)
- Loop analyses (e.g., unused variables in loop conditions)
- Absolute value misuse (e.g., taking abs of unsigned types)
- Lifetime safety violations (reported via the LifetimeSafety checker)

A snippet of example groups and warnings:

| Diagnostic Group               | Example Warning / Diagnostic                             |
|-------------------------------|---------------------------------------------------------|
| `DiagnosticSemaKinds.td`       | C++14 compatibility warnings and type errors            |
| `ForLoopAnalysis`              | `warn_variables_not_in_loop_body`                        |
| `AbsoluteValue`                | `warn_unsigned_abs`                                      |

Sources: `[clang/include/clang/Basic/DiagnosticSemaKinds.td:1-120]`, `[clang/lib/Sema/SemaChecking.cpp:1-50]()`

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Sema["Semantic Analysis (Sema)"]
        NL_Lifetime["Lifetime Safety Analysis"]
        NL_ConstEval["Constant Expression Evaluation"]
        NL_ClassSemantics["C++ Class Semantics"]
        NL_Diagnostics["Semantic Diagnostics"]
    end

    subgraph "Clang Codebase Entities"
        Sema["clang/include/clang/Sema/Sema.h\nclang/lib/Sema/"]
        LifetimeSafety["clang/lib/Analysis/LifetimeSafety/\n(Facts, Loans, Origins, Checker)"]
        ByteCodeVM["clang/lib/AST/ByteCode/\nCompiler.cpp, Interp.cpp, Program.cpp"]
        SemaDeclCXX["clang/lib/Sema/SemaDeclCXX.cpp"]
        DiagnosticsTD["clang/include/clang/Basic/DiagnosticSemaKinds.td"]
    end

    NL_Sema --> Sema
    NL_Lifetime --> LifetimeSafety
    NL_ConstEval --> ByteCodeVM
    NL_ClassSemantics --> SemaDeclCXX
    NL_Diagnostics --> DiagnosticsTD
```

Sources: `[clang/include/clang/Sema/Sema.h:1-40]`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]`, `[clang/lib/AST/ByteCode/Compiler.cpp:1-65]`, `[clang/lib/Sema/SemaDeclCXX.cpp:1-40]`, `[clang/include/clang/Basic/DiagnosticSemaKinds.td:1-120]()`

---

# Detailed Diagram: Lifetime Safety Analysis Components and Workflow

```mermaid
flowchart TD
    CFG["ControlFlowGraph"]
    FactsGen["FactsGenerator"]
    Origins["OriginsAndLiveOrigins"]
    Loans["LoansAndMovedLoans"]
    Propagation["LoanPropagation"]
    Checker["Checker"]
    Diagnostics["DiagnosticsForUseAfterFreeAndDanglingPointers"]

    CFG --> FactsGen
    FactsGen --> Origins
    FactsGen --> Loans
    Origins --> Propagation
    Loans --> Propagation
    Propagation --> Checker
    Checker --> Diagnostics
```

Sources: `[clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp:33-87]`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]()`

---

# References and Sources

- Semantic analysis and `Sema` infrastructure:  
  `[clang/lib/Sema/SemaDecl.cpp:78-88]()`, `[clang/lib/Sema/SemaExpr.cpp:77-109]()`, `[clang/lib/Sema/AnalysisBasedWarnings.cpp:15-68]()`

- Lifetime safety analysis:  
  `[clang/lib/Analysis/LifetimeSafety/FactsGenerator.cpp:33-87]()`, `[clang/lib/Analysis/LifetimeSafety/Checker.cpp:50-102]()`

- Attribute processing:  
  `[clang/include/clang/Analysis/Analyses/LifetimeSafety/LifetimeAnnotations.h:1-40]()`, `[clang/lib/Sema/SemaDeclAttr.cpp:1-50]()`

- Unsafe buffer usage warnings:  
  `[clang/lib/Sema/SemaChecking.cpp:1-122]()`, `[clang/include/clang/Basic/DiagnosticSemaKinds.td:1-50]()`

- Constant expression evaluation (ByteCode VM):  
  `[clang/lib/AST/ByteCode/Compiler.cpp:1-65]()`, `[clang/lib/AST/ByteCode/Interp.cpp:1-50]()`, `[clang/lib/AST/ByteCode/Interp.h:15-35]()`

- C++ class semantics & DR tracking:  
  `[clang/lib/Sema/SemaDeclCXX.cpp:1-40]()`, `[clang/lib/Sema/SemaDeclCXX.cpp:72-150]()`, `[clang/www/cxx_dr_status.html:1-80]()`

- Diagnostics specifications:  
  `[clang/include/clang/Basic/DiagnosticSemaKinds.td:1-120]()`, `[clang/lib/Sema/SemaChecking.cpp:1-50]()`

---

# Page: CIR (Clang Intermediate Representation)

# CIR (Clang Intermediate Representation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/AArch64CodeGenUtils.h](clang/include/clang/Basic/AArch64CodeGenUtils.h)
- [clang/include/clang/CIR/Dialect/Builder/CIRBaseBuilder.h](clang/include/clang/CIR/Dialect/Builder/CIRBaseBuilder.h)
- [clang/include/clang/CIR/Dialect/IR/CIRAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRDataLayout.h](clang/include/clang/CIR/Dialect/IR/CIRDataLayout.h)
- [clang/include/clang/CIR/Dialect/IR/CIRDialect.td](clang/include/clang/CIR/Dialect/IR/CIRDialect.td)
- [clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td](clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td)
- [clang/include/clang/CIR/Dialect/IR/CIROps.td](clang/include/clang/CIR/Dialect/IR/CIROps.td)
- [clang/include/clang/CIR/Dialect/IR/CIRTypeConstraints.td](clang/include/clang/CIR/Dialect/IR/CIRTypeConstraints.td)
- [clang/include/clang/CIR/Dialect/IR/CIRTypes.td](clang/include/clang/CIR/Dialect/IR/CIRTypes.td)
- [clang/include/clang/CIR/Interfaces/CIROpInterfaces.td](clang/include/clang/CIR/Interfaces/CIROpInterfaces.td)
- [clang/include/clang/CIR/MissingFeatures.h](clang/include/clang/CIR/MissingFeatures.h)
- [clang/include/clang/CodeGenUtils/ItaniumCXXABIUtils.h](clang/include/clang/CodeGenUtils/ItaniumCXXABIUtils.h)
- [clang/lib/CIR/CodeGen/CIRGenAsm.cpp](clang/lib/CIR/CodeGen/CIRGenAsm.cpp)
- [clang/lib/CIR/CodeGen/CIRGenAtomic.cpp](clang/lib/CIR/CodeGen/CIRGenAtomic.cpp)
- [clang/lib/CIR/CodeGen/CIRGenBuilder.h](clang/lib/CIR/CodeGen/CIRGenBuilder.h)
- [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp](clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp)
- [clang/lib/CIR/CodeGen/CIRGenBuiltinAArch64.cpp](clang/lib/CIR/CodeGen/CIRGenBuiltinAArch64.cpp)
- [clang/lib/CIR/CodeGen/CIRGenBuiltinAMDGPU.cpp](clang/lib/CIR/CodeGen/CIRGenBuiltinAMDGPU.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp](clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCXXABI.h](clang/lib/CIR/CodeGen/CIRGenCXXABI.h)
- [clang/lib/CIR/CodeGen/CIRGenCall.cpp](clang/lib/CIR/CodeGen/CIRGenCall.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCleanup.cpp](clang/lib/CIR/CodeGen/CIRGenCleanup.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp](clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp)
- [clang/lib/CIR/CodeGen/CIRGenDecl.cpp](clang/lib/CIR/CodeGen/CIRGenDecl.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExpr.cpp](clang/lib/CIR/CodeGen/CIRGenExpr.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp](clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprCXX.cpp](clang/lib/CIR/CodeGen/CIRGenExprCXX.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprComplex.cpp](clang/lib/CIR/CodeGen/CIRGenExprComplex.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprConstant.cpp](clang/lib/CIR/CodeGen/CIRGenExprConstant.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp](clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.cpp](clang/lib/CIR/CodeGen/CIRGenFunction.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.h](clang/lib/CIR/CodeGen/CIRGenFunction.h)
- [clang/lib/CIR/CodeGen/CIRGenItaniumCXXABI.cpp](clang/lib/CIR/CodeGen/CIRGenItaniumCXXABI.cpp)
- [clang/lib/CIR/CodeGen/CIRGenMicrosoftCXXABI.cpp](clang/lib/CIR/CodeGen/CIRGenMicrosoftCXXABI.cpp)
- [clang/lib/CIR/CodeGen/CIRGenModule.cpp](clang/lib/CIR/CodeGen/CIRGenModule.cpp)
- [clang/lib/CIR/CodeGen/CIRGenModule.h](clang/lib/CIR/CodeGen/CIRGenModule.h)
- [clang/lib/CIR/CodeGen/CIRGenVTables.cpp](clang/lib/CIR/CodeGen/CIRGenVTables.cpp)
- [clang/lib/CIR/CodeGen/TargetInfo.cpp](clang/lib/CIR/CodeGen/TargetInfo.cpp)
- [clang/lib/CIR/CodeGen/TargetInfo.h](clang/lib/CIR/CodeGen/TargetInfo.h)
- [clang/lib/CIR/CodeGen/Targets/AMDGPU.cpp](clang/lib/CIR/CodeGen/Targets/AMDGPU.cpp)
- [clang/lib/CIR/CodeGen/Targets/NVPTX.cpp](clang/lib/CIR/CodeGen/Targets/NVPTX.cpp)
- [clang/lib/CIR/CodeGen/Targets/SPIRV.cpp](clang/lib/CIR/CodeGen/Targets/SPIRV.cpp)
- [clang/lib/CIR/Dialect/IR/CIRAttrs.cpp](clang/lib/CIR/Dialect/IR/CIRAttrs.cpp)
- [clang/lib/CIR/Dialect/IR/CIRDialect.cpp](clang/lib/CIR/Dialect/IR/CIRDialect.cpp)
- [clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp](clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp)
- [clang/lib/CIR/Dialect/IR/CIRTypes.cpp](clang/lib/CIR/Dialect/IR/CIRTypes.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp](clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp](clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp)
- [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp](clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp)
- [clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp](clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp)
- [clang/lib/CIR/Dialect/Transforms/RecordTypeConverter.cpp](clang/lib/CIR/Dialect/Transforms/RecordTypeConverter.cpp)
- [clang/lib/CIR/Dialect/Transforms/RecordTypeConverter.h](clang/lib/CIR/Dialect/Transforms/RecordTypeConverter.h)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering.cpp](clang/lib/CIR/Dialect/Transforms/TargetLowering.cpp)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering/CIRABIRewriteContext.cpp](clang/lib/CIR/Dialect/Transforms/TargetLowering/CIRABIRewriteContext.cpp)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering/CIRABIRewriteContext.h](clang/lib/CIR/Dialect/Transforms/TargetLowering/CIRABIRewriteContext.h)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp](clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp)
- [clang/lib/CodeGen/ItaniumCXXABI.cpp](clang/lib/CodeGen/ItaniumCXXABI.cpp)
- [clang/lib/CodeGenUtils/ItaniumCXXABIUtils.cpp](clang/lib/CodeGenUtils/ItaniumCXXABIUtils.cpp)
- [clang/test/CIR/CodeGen/amdgpu-target-lowering-as.cpp](clang/test/CIR/CodeGen/amdgpu-target-lowering-as.cpp)
- [clang/test/CIR/CodeGen/array-ctor.cpp](clang/test/CIR/CodeGen/array-ctor.cpp)
- [clang/test/CIR/CodeGen/assign-operator.cpp](clang/test/CIR/CodeGen/assign-operator.cpp)
- [clang/test/CIR/CodeGen/atomic-libcall.c](clang/test/CIR/CodeGen/atomic-libcall.c)
- [clang/test/CIR/CodeGen/atomic-padded-in-if.c](clang/test/CIR/CodeGen/atomic-padded-in-if.c)
- [clang/test/CIR/CodeGen/atomic-scoped.c](clang/test/CIR/CodeGen/atomic-scoped.c)
- [clang/test/CIR/CodeGen/atomic.c](clang/test/CIR/CodeGen/atomic.c)
- [clang/test/CIR/CodeGen/attr-noundef.cpp](clang/test/CIR/CodeGen/attr-noundef.cpp)
- [clang/test/CIR/CodeGen/builtin-memcpy.c](clang/test/CIR/CodeGen/builtin-memcpy.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-byval-union-padding.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-byval-union-padding.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-byval-union-padding.cpp](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-byval-union-padding.cpp)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-empty.cpp](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-empty.cpp)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-non-byval.cpp](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-non-byval.cpp)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-npot-vector.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-npot-vector.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-union-tail-padding.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-union-tail-padding.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vaarg-non-pod-nyi.cpp](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vaarg-non-pod-nyi.cpp)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-variadic.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-variadic.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vec3.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vec3.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vptr.cpp](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-vptr.cpp)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64.c)
- [clang/test/CIR/CodeGen/call.c](clang/test/CIR/CodeGen/call.c)
- [clang/test/CIR/CodeGen/cleanup-conditional-eh.cpp](clang/test/CIR/CodeGen/cleanup-conditional-eh.cpp)
- [clang/test/CIR/CodeGen/cleanup-conditional-with-wrapper-eh.cpp](clang/test/CIR/CodeGen/cleanup-conditional-with-wrapper-eh.cpp)
- [clang/test/CIR/CodeGen/cleanup-conditional-with-wrapper.cpp](clang/test/CIR/CodeGen/cleanup-conditional-with-wrapper.cpp)
- [clang/test/CIR/CodeGen/cleanup-conditional.cpp](clang/test/CIR/CodeGen/cleanup-conditional.cpp)
- [clang/test/CIR/CodeGen/complex-libcall-abi.c](clang/test/CIR/CodeGen/complex-libcall-abi.c)
- [clang/test/CIR/CodeGen/complex-strict-fp.cpp](clang/test/CIR/CodeGen/complex-strict-fp.cpp)
- [clang/test/CIR/CodeGen/complex.cpp](clang/test/CIR/CodeGen/complex.cpp)
- [clang/test/CIR/CodeGen/cxx-msvc-abi.cpp](clang/test/CIR/CodeGen/cxx-msvc-abi.cpp)
- [clang/test/CIR/CodeGen/dtors.cpp](clang/test/CIR/CodeGen/dtors.cpp)
- [clang/test/CIR/CodeGen/matrix-add.c](clang/test/CIR/CodeGen/matrix-add.c)
- [clang/test/CIR/CodeGen/matrix-sub.c](clang/test/CIR/CodeGen/matrix-sub.c)
- [clang/test/CIR/CodeGen/matrix.cpp](clang/test/CIR/CodeGen/matrix.cpp)
- [clang/test/CIR/CodeGen/no-unique-address.cpp](clang/test/CIR/CodeGen/no-unique-address.cpp)
- [clang/test/CIR/CodeGen/pack-indexing.cpp](clang/test/CIR/CodeGen/pack-indexing.cpp)
- [clang/test/CIR/CodeGen/side-effect.cpp](clang/test/CIR/CodeGen/side-effect.cpp)
- [clang/test/CIR/CodeGen/spirv-target-lowering-as.cpp](clang/test/CIR/CodeGen/spirv-target-lowering-as.cpp)
- [clang/test/CIR/CodeGen/target-lowering-dead-block.cpp](clang/test/CIR/CodeGen/target-lowering-dead-block.cpp)
- [clang/test/CIR/CodeGen/union-copy-move-assignment.cpp](clang/test/CIR/CodeGen/union-copy-move-assignment.cpp)
- [clang/test/CIR/CodeGen/var-arg-direct-offset.cpp](clang/test/CIR/CodeGen/var-arg-direct-offset.cpp)
- [clang/test/CIR/CodeGen/var-arg-empty.c](clang/test/CIR/CodeGen/var-arg-empty.c)
- [clang/test/CIR/CodeGen/var-arg-int128.c](clang/test/CIR/CodeGen/var-arg-int128.c)
- [clang/test/CIR/CodeGen/var-arg-long-double.c](clang/test/CIR/CodeGen/var-arg-long-double.c)
- [clang/test/CIR/CodeGen/var-arg-vector.c](clang/test/CIR/CodeGen/var-arg-vector.c)
- [clang/test/CIR/CodeGen/var_arg.c](clang/test/CIR/CodeGen/var_arg.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c](clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c](clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c](clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp](clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp)
- [clang/test/CIR/CodeGenCUDA/address-spaces.cu](clang/test/CIR/CodeGenCUDA/address-spaces.cu)
- [clang/test/CIR/CodeGenCUDA/device-stub.cu](clang/test/CIR/CodeGenCUDA/device-stub.cu)
- [clang/test/CIR/CodeGenCUDA/global-addrspace-cast.cu](clang/test/CIR/CodeGenCUDA/global-addrspace-cast.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-call.cu](clang/test/CIR/CodeGenCUDA/kernel-call.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-declaration.cu](clang/test/CIR/CodeGenCUDA/kernel-declaration.cu)
- [clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu](clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu)
- [clang/test/CIR/CodeGenCUDA/norecurse.cu](clang/test/CIR/CodeGenCUDA/norecurse.cu)
- [clang/test/CIR/CodeGenCUDA/surface.cu](clang/test/CIR/CodeGenCUDA/surface.cu)
- [clang/test/CIR/CodeGenCUDA/template-class-static-member.cu](clang/test/CIR/CodeGenCUDA/template-class-static-member.cu)
- [clang/test/CIR/CodeGenCUDA/uniform-work-group-size.cu](clang/test/CIR/CodeGenCUDA/uniform-work-group-size.cu)
- [clang/test/CIR/CodeGenCUDA/vtable-host-device.cu](clang/test/CIR/CodeGenCUDA/vtable-host-device.cu)
- [clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h](clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h)
- [clang/test/CIR/CodeGenCoroutines/coro-agg.cpp](clang/test/CIR/CodeGenCoroutines/coro-agg.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp](clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp](clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp](clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp](clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp)
- [clang/test/CIR/CodeGenHIP/amdgcnspirv-builtins.hip](clang/test/CIR/CodeGenHIP/amdgcnspirv-builtins.hip)
- [clang/test/CIR/CodeGenHIP/amdgpu-attrs.hip](clang/test/CIR/CodeGenHIP/amdgpu-attrs.hip)
- [clang/test/CIR/CodeGenHIP/amdgpu-workgroup-size.hip](clang/test/CIR/CodeGenHIP/amdgpu-workgroup-size.hip)
- [clang/test/CIR/CodeGenHIP/atomic-classify.hip](clang/test/CIR/CodeGenHIP/atomic-classify.hip)
- [clang/test/CIR/CodeGenHIP/atomic-options.hip](clang/test/CIR/CodeGenHIP/atomic-options.hip)
- [clang/test/CIR/CodeGenHIP/builtin-bool-result.hip](clang/test/CIR/CodeGenHIP/builtin-bool-result.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx1250.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx1250.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx9.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx9.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx950.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-gfx950.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-vi-f16.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-vi-f16.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-wave32.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-wave32.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn-wave64.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn-wave64.hip)
- [clang/test/CIR/CodeGenHIP/builtins-amdgcn.hip](clang/test/CIR/CodeGenHIP/builtins-amdgcn.hip)
- [clang/test/CIR/CodeGenHIP/cleanup-alloca-addrspace.hip](clang/test/CIR/CodeGenHIP/cleanup-alloca-addrspace.hip)
- [clang/test/CIR/CodeGenHIP/hip-weak-alias.hip](clang/test/CIR/CodeGenHIP/hip-weak-alias.hip)
- [clang/test/CIR/CodeGenHIP/inline-asm-multi-output-addrspace.hip](clang/test/CIR/CodeGenHIP/inline-asm-multi-output-addrspace.hip)
- [clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip](clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip)
- [clang/test/CIR/CodeGenHIP/lambda-reference-var.hip](clang/test/CIR/CodeGenHIP/lambda-reference-var.hip)
- [clang/test/CIR/CodeGenHIP/managed-var.hip](clang/test/CIR/CodeGenHIP/managed-var.hip)
- [clang/test/CIR/CodeGenHIP/spirv-constant-addrspace.hip](clang/test/CIR/CodeGenHIP/spirv-constant-addrspace.hip)
- [clang/test/CIR/CodeGenHIP/ternary-struct-addrspace.hip](clang/test/CIR/CodeGenHIP/ternary-struct-addrspace.hip)
- [clang/test/CIR/CodeGenHIP/thunk-addrspace.hip](clang/test/CIR/CodeGenHIP/thunk-addrspace.hip)
- [clang/test/CIR/CodeGenOpenCL/address-space-conversions.cl](clang/test/CIR/CodeGenOpenCL/address-space-conversions.cl)
- [clang/test/CIR/CodeGenOpenCL/address-space-local-var.clcpp](clang/test/CIR/CodeGenOpenCL/address-space-local-var.clcpp)
- [clang/test/CIR/CodeGenOpenCL/address-spaces.cl](clang/test/CIR/CodeGenOpenCL/address-spaces.cl)
- [clang/test/CIR/CodeGenOpenCL/kernel-calling-conv.cl](clang/test/CIR/CodeGenOpenCL/kernel-calling-conv.cl)
- [clang/test/CIR/CodeGenOpenCL/record-address-space.cl](clang/test/CIR/CodeGenOpenCL/record-address-space.cl)
- [clang/test/CIR/CodeGenOpenMP/non-openmp-code.cpp](clang/test/CIR/CodeGenOpenMP/non-openmp-code.cpp)
- [clang/test/CIR/CodeGenOpenMP/target-parallel.c](clang/test/CIR/CodeGenOpenMP/target-parallel.c)
- [clang/test/CIR/CodeGenOpenMP/weak-alias.c](clang/test/CIR/CodeGenOpenMP/weak-alias.c)
- [clang/test/CIR/CodeGenSYCL/address-space-conversions.cpp](clang/test/CIR/CodeGenSYCL/address-space-conversions.cpp)
- [clang/test/CIR/CodeGenSYCL/address-space-deduction.cpp](clang/test/CIR/CodeGenSYCL/address-space-deduction.cpp)
- [clang/test/CIR/CodeGenSYCL/embed-offload-object.cpp](clang/test/CIR/CodeGenSYCL/embed-offload-object.cpp)
- [clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp](clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp)
- [clang/test/CIR/CodeGenSYCL/local-temporaries.cpp](clang/test/CIR/CodeGenSYCL/local-temporaries.cpp)
- [clang/test/CIR/CodeGenSYCL/record-address-space.cpp](clang/test/CIR/CodeGenSYCL/record-address-space.cpp)
- [clang/test/CIR/Diagnostics/mlir-error-routing.cpp](clang/test/CIR/Diagnostics/mlir-error-routing.cpp)
- [clang/test/CIR/IR/await.cir](clang/test/CIR/IR/await.cir)
- [clang/test/CIR/IR/cleanup-scope.cir](clang/test/CIR/IR/cleanup-scope.cir)
- [clang/test/CIR/IR/co-return.cir](clang/test/CIR/IR/co-return.cir)
- [clang/test/CIR/IR/coro-align.cir](clang/test/CIR/IR/coro-align.cir)
- [clang/test/CIR/IR/coro-noop.cir](clang/test/CIR/IR/coro-noop.cir)
- [clang/test/CIR/IR/coro-suspend.cir](clang/test/CIR/IR/coro-suspend.cir)
- [clang/test/CIR/IR/coroutine.cir](clang/test/CIR/IR/coroutine.cir)
- [clang/test/CIR/IR/enum-attrs.cir](clang/test/CIR/IR/enum-attrs.cir)
- [clang/test/CIR/IR/invalid-cuda-device-binary.cir](clang/test/CIR/IR/invalid-cuda-device-binary.cir)
- [clang/test/CIR/IR/invalid-lang-attr.cir](clang/test/CIR/IR/invalid-lang-attr.cir)
- [clang/test/CIR/IR/invalid-loop-cleanup.cir](clang/test/CIR/IR/invalid-loop-cleanup.cir)
- [clang/test/CIR/IR/invalid-matrix.cir](clang/test/CIR/IR/invalid-matrix.cir)
- [clang/test/CIR/IR/invalid-void-member.cir](clang/test/CIR/IR/invalid-void-member.cir)
- [clang/test/CIR/IR/matrix.cir](clang/test/CIR/IR/matrix.cir)
- [clang/test/CIR/Lowering/address-space.cir](clang/test/CIR/Lowering/address-space.cir)
- [clang/test/CIR/Lowering/call-llvm-intrinsic.cir](clang/test/CIR/Lowering/call-llvm-intrinsic.cir)
- [clang/test/CIR/Lowering/coro-align.cir](clang/test/CIR/Lowering/coro-align.cir)
- [clang/test/CIR/Lowering/coro-noop.cir](clang/test/CIR/Lowering/coro-noop.cir)
- [clang/test/CIR/Lowering/lifetime.cir](clang/test/CIR/Lowering/lifetime.cir)
- [clang/test/CIR/Lowering/matrix-add.cir](clang/test/CIR/Lowering/matrix-add.cir)
- [clang/test/CIR/Lowering/matrix-sub.cir](clang/test/CIR/Lowering/matrix-sub.cir)
- [clang/test/CIR/Lowering/opaque-pointer-address-spaces.cir](clang/test/CIR/Lowering/opaque-pointer-address-spaces.cir)
- [clang/test/CIR/Lowering/stack-save-restore.cir](clang/test/CIR/Lowering/stack-save-restore.cir)
- [clang/test/CIR/Lowering/unlowered-address-spaces.cir](clang/test/CIR/Lowering/unlowered-address-spaces.cir)
- [clang/test/CIR/Transforms/abi-lowering/byval-sret-arg-attr-lowering.cir](clang/test/CIR/Transforms/abi-lowering/byval-sret-arg-attr-lowering.cir)
- [clang/test/CIR/Transforms/abi-lowering/extend-signed-arg.cir](clang/test/CIR/Transforms/abi-lowering/extend-signed-arg.cir)
- [clang/test/CIR/Transforms/abi-lowering/indirect-byval.cir](clang/test/CIR/Transforms/abi-lowering/indirect-byval.cir)
- [clang/test/CIR/Transforms/abi-lowering/indirect-call.cir](clang/test/CIR/Transforms/abi-lowering/indirect-call.cir)
- [clang/test/CIR/Transforms/abi-lowering/indirect-non-byval-forward-param.cir](clang/test/CIR/Transforms/abi-lowering/indirect-non-byval-forward-param.cir)
- [clang/test/CIR/Transforms/abi-lowering/memory-effects-argmem-indirect.cir](clang/test/CIR/Transforms/abi-lowering/memory-effects-argmem-indirect.cir)
- [clang/test/CIR/Transforms/abi-lowering/memory-effects-argmem.cir](clang/test/CIR/Transforms/abi-lowering/memory-effects-argmem.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-aggregate-nyi.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-aggregate-nyi.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-complex.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-complex.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-empty-class.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-empty-class.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-record-packed.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-record-packed.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-scalars.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-scalars.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-struct-direct.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-struct-direct.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-struct-indirect.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-struct-indirect.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-struct-padded.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-struct-padded.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-union-coerce-shapes.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-union-coerce-shapes.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-union.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-union.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-variadic-call.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-variadic-call.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-vector.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-vector.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-vptr.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-vptr.cir)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-wide-floats.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-wide-floats.cir)
- [clang/test/CIR/Transforms/flatten-coroutine.cir](clang/test/CIR/Transforms/flatten-coroutine.cir)
- [clang/test/CIR/Transforms/switch-fold.cir](clang/test/CIR/Transforms/switch-fold.cir)
- [clang/test/CodeGen/AArch64/neon-intrinsics.c](clang/test/CodeGen/AArch64/neon-intrinsics.c)
- [clang/test/CodeGen/AArch64/neon/intrinsics.c](clang/test/CodeGen/AArch64/neon/intrinsics.c)
- [clang/test/CodeGen/AArch64/neon/load.c](clang/test/CodeGen/AArch64/neon/load.c)
- [clang/test/CodeGen/AArch64/neon/rounding-v8.5.c](clang/test/CodeGen/AArch64/neon/rounding-v8.5.c)
- [clang/test/CodeGen/AArch64/neon/rounding.c](clang/test/CodeGen/AArch64/neon/rounding.c)
- [clang/test/CodeGen/AArch64/poly64.c](clang/test/CodeGen/AArch64/poly64.c)
- [clang/test/CodeGen/keep-inline-functions.c](clang/test/CodeGen/keep-inline-functions.c)
- [clang/test/CodeGen/keep-inline-functions.cpp](clang/test/CodeGen/keep-inline-functions.cpp)
- [clang/test/CodeGen/keep-inline-functions.cppm](clang/test/CodeGen/keep-inline-functions.cppm)
- [clang/test/CodeGenCXX/attr-used.cpp](clang/test/CodeGenCXX/attr-used.cpp)
- [clang/test/CodeGenCXX/dllexport-rtti-visibility.cpp](clang/test/CodeGenCXX/dllexport-rtti-visibility.cpp)
- [clang/test/Driver/clang_f_opts.c](clang/test/Driver/clang_f_opts.c)
- [clang/test/Driver/fkeep-inline-functions.c](clang/test/Driver/fkeep-inline-functions.c)
- [clang/utils/TableGen/CIRLoweringEmitter.cpp](clang/utils/TableGen/CIRLoweringEmitter.cpp)
- [llvm/include/llvm/IR/IntrinsicsAArch64.td](llvm/include/llvm/IR/IntrinsicsAArch64.td)
- [llvm/test/Bitcode/aarch64-neon-minmax-upgrade.ll](llvm/test/Bitcode/aarch64-neon-minmax-upgrade.ll)
- [llvm/test/Instrumentation/MemorySanitizer/AArch64/arm64-vmax.ll](llvm/test/Instrumentation/MemorySanitizer/AArch64/arm64-vmax.ll)

</details>



## Purpose and Scope

CIR (Clang Intermediate Representation) is an MLIR-based intermediate representation designed to sit between Clang's Abstract Syntax Tree (AST) and LLVM IR. Its primary purpose is to preserve rich C/C++ semantic information further into the compilation pipeline, enabling higher-level analyses, optimization opportunities, lifetime safety verification, and accelerator programming model transformations before lowering to LLVM IR. This document details the CIR dialect system, `CIRGen` module and function architecture, C++ ABI lowering passes, exception handling, accelerator code generation, target-specific builtin lowering, and the final translation path to LLVM IR.

---

## Compilation Pipeline Position

In the Clang compilation workflow, CIR is generated directly from the Clang AST after semantic analysis (`clang::Sema`), transforming high-level AST nodes into MLIR-based `cir` dialect operations via `clang::CIRGen::CIRGenModule` [clang/lib/CIR/CodeGen/CIRGenModule.cpp:83-162](). Once represented as a CIR module (`mlir::ModuleOp`), various transformations—such as calling convention lowering (`CallConvLoweringPass`) and control flow normalization—process the IR prior to final lowering to LLVM IR (`LowerToLLVM.cpp`) [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-50](), [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-45]().

```mermaid
graph LR
    Source["SourceCode"] --> Parser["clang::Parser"]
    Parser --> AST["clang::ASTContext"]
    AST --> Sema["clang::Sema"]
    Sema --> CIRGenModule["clang::CIRGen::CIRGenModule"]
    CIRGenModule --> CIRModule["cir::CIRDialect\n(mlir::ModuleOp)"]
    CIRModule --> CallConvPass["CallConvLoweringPass"]
    CallConvPass --> LowerToLLVM["clang::cir::direct::LowerToLLVM"]
    LowerToLLVM --> LLVMIR["llvm::Module"]
```

Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:83-162](), [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-50](), [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-45]()

---

## CIRGen: Module and Function Structure

The `CIRGen` subsystem handles translation from Clang AST nodes to CIR operations. It divides state management between translation-unit-wide structures (`CIRGenModule`) and per-function scopes (`CIRGenFunction`).

### Architecture and Key State

```mermaid
graph TB
    subgraph TranslationUnit["Module State"]
        CGM["clang::CIRGen::CIRGenModule"]
        CGM -->|Manages| AST["clang::ASTContext"]
        CGM -->|Holds| TheModule["mlir::ModuleOp (`theModule`)"]
        CGM -->|Configures| ABI["CIRGenCXXABI"]
    end

    subgraph FunctionScope["Function State"]
        CGF["clang::CIRGen::CIRGenFunction"]
        CGF -->|Uses| Builder["CIRGenBuilderTy"]
        CGF -->|Tracks| EHStack["EHScopeStack"]
        CGF -->|Allocates| ReturnVal["fnRetAlloca"]
    end

    subgraph Emitters["Expression Emitters"]
        ScalarEmitter["ScalarExprEmitter"]
        ConstantEmitter["CIRGenConstantEmitter"]
    end

    CGM --> CGF
    CGF --> ScalarEmitter
    CGF --> ConstantEmitter
```

- **`clang::CIRGen::CIRGenModule`**: Maintains translation-unit state, holding the MLIR context, the top-level `mlir::ModuleOp`, target information, target C++ ABI implementation (`CIRGenCXXABI`), and standard cached types (integers, floats, pointers) [clang/lib/CIR/CodeGen/CIRGenModule.cpp:61-162]().
- **`clang::CIRGen::CIRGenFunction`**: Manages per-function emission state, including the active insertion point builder (`CIRGenBuilderTy`), cleanup scope stacks (`EHScopeStack`), return value slot allocation, and exception/coroutine tracking [clang/lib/CIR/CodeGen/CIRGenFunction.h:60-177]().
- **Expression Emitters**: Specialized visitors like `ScalarExprEmitter` translate scalar binary operations, casts, and loads into CIR operations [clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp:84-184]().

Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:61-162](), [clang/lib/CIR/CodeGen/CIRGenFunction.h:60-177](), [clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp:84-184]()

---

## CIR Dialect System

The CIR dialect (`cir`) defines MLIR operations, types, and attributes representing C/C++ language semantics.

- **Operations (`CIROps.td`)**: Defined via TableGen, operations carry an `llvmOp` metadata field that guides automatic or template-based lowering to LLVM dialect operations [clang/include/clang/CIR/Dialect/IR/CIROps.td:1-122]().
- **Types and Attributes**: Includes `cir.int`, `cir.float`, pointer types with address space support, vector types, record types, and custom attributes [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:45-110]().
- **Dialect Registration**: `cir::CIRDialect` registers types, attributes, and operations within the `mlir::MLIRContext`, and provides alias definitions for assembly printing [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:100-110]().

Sources: [clang/include/clang/CIR/Dialect/IR/CIROps.td:1-122](), [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:45-110]()

---

## C++ ABI Lowering (`CallConvLoweringPass` and Target Lowering)

Calling conventions and C++ ABI details are lowered via a dedicated MLIR pass, `CallConvLoweringPass` [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-35]().

```mermaid
graph TB
    FuncOps["cir.func / cir.call"] --> Pass["CallConvLoweringPass"]
    Pass --> Classifier["mlir::abi::FunctionClassification"]
    Classifier --> RewriteContext["CIRABIRewriteContext"]
    RewriteContext --> LoweredSignature["ABI-Lowered Signature & Arguments"]
```

- **`CallConvLoweringPass`**: Walks every `cir.func` and `cir.call` operation in the module, queries a target function classifier (such as the x86_64 System V ABI bridge or test targets), and uses `CIRABIRewriteContext` to modify function signatures and argument passing conventions [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-80]().
- **Record Layout Queries**: Inspects record layout attributes (`cir.RecordType`, `ArgPassingKind`) to determine if structures are eligible for register passing or require memory-based ABI coercion [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:81-120]().

Sources: [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-120]()

---

## Exception Handling and Control Flow Normalization (`FlattenCFG`)

To bridge high-level structured control flow (`cir.if`, `cir.while`, `cir.switch`) with LLVM IR's unstructured CFG and exception handling primitives:

- **`FlattenCFG`**: Simplifies structured region-based control flow into basic blocks connected by explicit branches [clang/lib/CIR/Dialect/Transforms/FlattenCFG.cpp]().
- **Exception Handling Scopes**: Manages cleanup stacks (`EHScopeStack`) in `CIRGenFunction` to emit C++ destructors and scope exits [clang/lib/CIR/CodeGen/CIRGenFunction.h:120-177](). Once flattened, exception actions and landing pads map directly to LLVM invoke/landingpad instructions via lowering passes [clang/lib/CIR/Dialect/Transforms/EHABILowering.cpp]().

Sources: [clang/lib/CIR/CodeGen/CIRGenFunction.h:120-177](), [clang/lib/CIR/Dialect/Transforms/FlattenCFG.cpp](), [clang/lib/CIR/Dialect/Transforms/EHABILowering.cpp]()

---

## OpenACC, OpenMP, and SYCL CIRGen

CIR integrates high-level parallel and accelerator programming models directly into the IR representation:

- **OpenMP**: `CIRGenModule` initializes OpenMP offload module options (`mlir::omp::OffloadModuleOpts`) and translates directives into OpenMP dialect operations [clang/lib/CIR/CodeGen/CIRGenModule.cpp:139-163]().
- **OpenACC & SYCL**: Directives, kernel definitions, and compute graph lowering constructs are lowered into corresponding dialect operations with container attributes separating host and device code [clang/include/clang/CIR/Dialect/IR/CIRAttrs.td:119-160]().

Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:139-163](), [clang/include/clang/CIR/Dialect/IR/CIRAttrs.td:119-160]()

---

## Target-Specific Builtin Lowering

Target-specific builtins for architectures such as AMDGPU, AArch64, X86, NVPTX, and RISC-V are intercepted during `CIRGen` and emitted either as specialized CIR operations or directly as LLVM intrinsic calls (`cir.call_llvm_intrinsic`) [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:39-61]().

### AMDGPU Builtins
- Emits intrinsic calls such as `amdgcn.dispatch.ptr` and `amdgcn.implicitarg.ptr` with appropriate constant address space casts [clang/lib/CIR/CodeGen/CIRGenBuiltinAMDGPU.cpp:27-48]().
- Translates hardware atomic RMW instructions into `cir.atomic.fetch` with appropriate memory order and synchronization scopes [clang/lib/CIR/CodeGen/CIRGenBuiltinAMDGPU.cpp:92-133]().

### AArch64 Builtins
- Maps NEON and SVE builtins using `aarch64SVEIntrinsicMap` and vector shift helpers [clang/lib/CIR/CodeGen/CIRGenBuiltinAArch64.cpp:38-168]().

Sources: [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:39-61](), [clang/lib/CIR/CodeGen/CIRGenBuiltinAMDGPU.cpp:27-48](), [clang/lib/CIR/CodeGen/CIRGenBuiltinAArch64.cpp:38-168]()

---

## Path to LLVM IR (`DirectToLLVM`)

The final translation phase converts CIR modules to LLVM IR using MLIR's dialect conversion infrastructure (`LowerToLLVM.cpp`) [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-50]().

```mermaid
graph LR
    CIRMod["cir::ModuleOp"] --> LowerPass["LowerToLLVM"]
    LowerPass --> TypeConv["mlir::LLVMTypeConverter"]
    TypeConv --> LLVMDialectOps["mlir::LLVM Dialect Ops"]
    LLVMDialectOps --> Export["mlir::translateModuleToLLVMIR"]
    Export --> LLVMModule["llvm::Module"]
```

- **Type Conversion**: Converts CIR types (`cir.int`, `cir.bool`, `cir.vector`) to LLVM dialect types.
- **BitInt Lowering**: `_BitInt(N)` types are handled via `castBitIntMemoryStorage` and `createIntCast` to manage storage integer padding and alignment correctly [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:126-136]().
- **Memory Alignment**: `getMemoryFallbackAlignment` determines fallback alignment for memory accesses lacking explicit alignment metadata [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:90-100]().
- **Translation**: Once lowered to the LLVM dialect, `mlir::translateModuleToLLVMIR` generates the standard `llvm::Module` [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-50]().

Sources: [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-164]()

---

## Code Entity Mapping for CIR Subsystem

```mermaid
graph TD
    Subsystem["CIR Subsystem"] -->|Module Generation| CGM["clang::CIRGen::CIRGenModule\n(CIRGenModule.cpp)"]
    Subsystem -->|Function Generation| CGF["clang::CIRGen::CIRGenFunction\n(CIRGenFunction.h)"]
    Subsystem -->|ABI Lowering| CallConv["clang::cir::CallConvLoweringPass\n(CallConvLoweringPass.cpp)"]
    Subsystem -->|LLVM Lowering| LowerToLLVM["clang::cir::direct::LowerToLLVM\n(LowerToLLVM.cpp)"]

    CGM -->|Holds| TheModule["mlir::ModuleOp"]
    CGF -->|Emits Scalars| ScalarEmitter["ScalarExprEmitter\n(CIRGenExprScalar.cpp)"]
    CallConv -->|Uses| RewriteContext["mlir::abi::CIRABIRewriteContext"]
    LowerToLLVM -->|Translates| DialectOps["mlir::LLVMDialect"]
```

Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:61-162](), [clang/lib/CIR/CodeGen/CIRGenFunction.h:60-177](), [clang/lib/CIR/Dialect/Transforms/CallConvLoweringPass.cpp:1-35](), [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:1-50]()

---

# Page: Clang Driver, Toolchain, and Frontend Infrastructure

# Clang Driver, Toolchain, and Frontend Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/docs/CMakeLists.txt](clang/docs/CMakeLists.txt)
- [clang/include/clang/Basic/ABIVersions.def](clang/include/clang/Basic/ABIVersions.def)
- [clang/include/clang/Basic/CodeGenOptions.def](clang/include/clang/Basic/CodeGenOptions.def)
- [clang/include/clang/Basic/CodeGenOptions.h](clang/include/clang/Basic/CodeGenOptions.h)
- [clang/include/clang/Basic/DiagnosticDocs.td](clang/include/clang/Basic/DiagnosticDocs.td)
- [clang/include/clang/Basic/DiagnosticFrontendKinds.td](clang/include/clang/Basic/DiagnosticFrontendKinds.td)
- [clang/include/clang/Basic/TargetID.h](clang/include/clang/Basic/TargetID.h)
- [clang/include/clang/CIR/CIRGenerator.h](clang/include/clang/CIR/CIRGenerator.h)
- [clang/include/clang/CodeGen/CodeGenAction.h](clang/include/clang/CodeGen/CodeGenAction.h)
- [clang/include/clang/CodeGen/ModuleLinker.h](clang/include/clang/CodeGen/ModuleLinker.h)
- [clang/include/clang/CodeGenUtils/BackendDiagnosticHandler.h](clang/include/clang/CodeGenUtils/BackendDiagnosticHandler.h)
- [clang/include/clang/CodeGenUtils/RecordLayoutUtils.h](clang/include/clang/CodeGenUtils/RecordLayoutUtils.h)
- [clang/include/clang/Driver/Driver.h](clang/include/clang/Driver/Driver.h)
- [clang/include/clang/Driver/ToolChain.h](clang/include/clang/Driver/ToolChain.h)
- [clang/include/clang/Interpreter/IncrementalExecutor.h](clang/include/clang/Interpreter/IncrementalExecutor.h)
- [clang/include/clang/Interpreter/Interpreter.h](clang/include/clang/Interpreter/Interpreter.h)
- [clang/include/clang/Interpreter/OrcIncrementalExecutorBuilder.h](clang/include/clang/Interpreter/OrcIncrementalExecutorBuilder.h)
- [clang/include/clang/Options/ClangOptionDocs.td](clang/include/clang/Options/ClangOptionDocs.td)
- [clang/include/clang/Options/Options.td](clang/include/clang/Options/Options.td)
- [clang/lib/Basic/TargetID.cpp](clang/lib/Basic/TargetID.cpp)
- [clang/lib/Basic/Targets/AMDGPU.cpp](clang/lib/Basic/Targets/AMDGPU.cpp)
- [clang/lib/Basic/Targets/AMDGPU.h](clang/lib/Basic/Targets/AMDGPU.h)
- [clang/lib/CIR/CodeGen/CIRGenRecordLayoutBuilder.cpp](clang/lib/CIR/CodeGen/CIRGenRecordLayoutBuilder.cpp)
- [clang/lib/CIR/CodeGen/CIRGenerator.cpp](clang/lib/CIR/CodeGen/CIRGenerator.cpp)
- [clang/lib/CIR/FrontendAction/CIRGenAction.cpp](clang/lib/CIR/FrontendAction/CIRGenAction.cpp)
- [clang/lib/CodeGen/BackendConsumer.h](clang/lib/CodeGen/BackendConsumer.h)
- [clang/lib/CodeGen/BackendUtil.cpp](clang/lib/CodeGen/BackendUtil.cpp)
- [clang/lib/CodeGen/CGCall.cpp](clang/lib/CodeGen/CGCall.cpp)
- [clang/lib/CodeGen/CGClass.cpp](clang/lib/CodeGen/CGClass.cpp)
- [clang/lib/CodeGen/CGDecl.cpp](clang/lib/CodeGen/CGDecl.cpp)
- [clang/lib/CodeGen/CGExpr.cpp](clang/lib/CodeGen/CGExpr.cpp)
- [clang/lib/CodeGen/CGRecordLayoutBuilder.cpp](clang/lib/CodeGen/CGRecordLayoutBuilder.cpp)
- [clang/lib/CodeGen/CodeGenAction.cpp](clang/lib/CodeGen/CodeGenAction.cpp)
- [clang/lib/CodeGen/CodeGenFunction.cpp](clang/lib/CodeGen/CodeGenFunction.cpp)
- [clang/lib/CodeGen/CodeGenFunction.h](clang/lib/CodeGen/CodeGenFunction.h)
- [clang/lib/CodeGen/CodeGenModule.cpp](clang/lib/CodeGen/CodeGenModule.cpp)
- [clang/lib/CodeGen/CodeGenModule.h](clang/lib/CodeGen/CodeGenModule.h)
- [clang/lib/CodeGen/ModuleLinker.cpp](clang/lib/CodeGen/ModuleLinker.cpp)
- [clang/lib/CodeGen/QualTypeMapper.cpp](clang/lib/CodeGen/QualTypeMapper.cpp)
- [clang/lib/CodeGen/Targets/X86.cpp](clang/lib/CodeGen/Targets/X86.cpp)
- [clang/lib/CodeGen/VarBypassDetector.cpp](clang/lib/CodeGen/VarBypassDetector.cpp)
- [clang/lib/CodeGen/VarBypassDetector.h](clang/lib/CodeGen/VarBypassDetector.h)
- [clang/lib/CodeGenUtils/CMakeLists.txt](clang/lib/CodeGenUtils/CMakeLists.txt)
- [clang/lib/CodeGenUtils/RecordLayoutUtils.cpp](clang/lib/CodeGenUtils/RecordLayoutUtils.cpp)
- [clang/lib/Driver/CMakeLists.txt](clang/lib/Driver/CMakeLists.txt)
- [clang/lib/Driver/ClangCLArgs.cpp](clang/lib/Driver/ClangCLArgs.cpp)
- [clang/lib/Driver/ClangCLArgs.h](clang/lib/Driver/ClangCLArgs.h)
- [clang/lib/Driver/Compilation.cpp](clang/lib/Driver/Compilation.cpp)
- [clang/lib/Driver/Driver.cpp](clang/lib/Driver/Driver.cpp)
- [clang/lib/Driver/OffloadBundler.cpp](clang/lib/Driver/OffloadBundler.cpp)
- [clang/lib/Driver/ToolChain.cpp](clang/lib/Driver/ToolChain.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.cpp](clang/lib/Driver/ToolChains/AMDGPU.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.h](clang/lib/Driver/ToolChains/AMDGPU.h)
- [clang/lib/Driver/ToolChains/Clang.cpp](clang/lib/Driver/ToolChains/Clang.cpp)
- [clang/lib/Driver/ToolChains/MSVC.cpp](clang/lib/Driver/ToolChains/MSVC.cpp)
- [clang/lib/Driver/ToolChains/MSVC.h](clang/lib/Driver/ToolChains/MSVC.h)
- [clang/lib/Frontend/CompilerInvocation.cpp](clang/lib/Frontend/CompilerInvocation.cpp)
- [clang/lib/Interpreter/CMakeLists.txt](clang/lib/Interpreter/CMakeLists.txt)
- [clang/lib/Interpreter/DeviceOffload.cpp](clang/lib/Interpreter/DeviceOffload.cpp)
- [clang/lib/Interpreter/DeviceOffload.h](clang/lib/Interpreter/DeviceOffload.h)
- [clang/lib/Interpreter/IncrementalExecutorBuilder.cpp](clang/lib/Interpreter/IncrementalExecutorBuilder.cpp)
- [clang/lib/Interpreter/Interpreter.cpp](clang/lib/Interpreter/Interpreter.cpp)
- [clang/lib/Interpreter/OrcIncrementalExecutorBuilder.cpp](clang/lib/Interpreter/OrcIncrementalExecutorBuilder.cpp)
- [clang/lib/Interpreter/Wasm.cpp](clang/lib/Interpreter/Wasm.cpp)
- [clang/lib/Interpreter/Wasm.h](clang/lib/Interpreter/Wasm.h)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-abi-size.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-abi-size.c)
- [clang/test/CIR/CodeGen/call-conv-lowering-x86_64-atomic.c](clang/test/CIR/CodeGen/call-conv-lowering-x86_64-atomic.c)
- [clang/test/CIR/CodeGen/mllvm-library-options.c](clang/test/CIR/CodeGen/mllvm-library-options.c)
- [clang/test/CIR/CodeGenHIP/embed-bitcode-marker.hip](clang/test/CIR/CodeGenHIP/embed-bitcode-marker.hip)
- [clang/test/CIR/Diagnostics/inline-asm-backend-diagnostic.c](clang/test/CIR/Diagnostics/inline-asm-backend-diagnostic.c)
- [clang/test/CIR/Transforms/abi-lowering/x86_64-bitint.cir](clang/test/CIR/Transforms/abi-lowering/x86_64-bitint.cir)
- [clang/test/CodeGen/AArch64/abi-classify-arg-types.c](clang/test/CodeGen/AArch64/abi-classify-arg-types.c)
- [clang/test/CodeGen/AArch64/abi-classify-arg-types.cpp](clang/test/CodeGen/AArch64/abi-classify-arg-types.cpp)
- [clang/test/CodeGen/AArch64/abi-classify-pure-scalable.c](clang/test/CodeGen/AArch64/abi-classify-pure-scalable.c)
- [clang/test/CodeGen/AArch64/abi-classify-return-types.c](clang/test/CodeGen/AArch64/abi-classify-return-types.c)
- [clang/test/CodeGen/AArch64/fmv-unreachable-version.c](clang/test/CodeGen/AArch64/fmv-unreachable-version.c)
- [clang/test/CodeGen/WebAssembly/wasm-exception-model-flag-ir-input-mismatch.ll](clang/test/CodeGen/WebAssembly/wasm-exception-model-flag-ir-input-mismatch.ll)
- [clang/test/CodeGen/WebAssembly/wasm-exception-model-flag-parse-ir-input.ll](clang/test/CodeGen/WebAssembly/wasm-exception-model-flag-parse-ir-input.ll)
- [clang/test/CodeGen/X86/newpm.c](clang/test/CodeGen/X86/newpm.c)
- [clang/test/CodeGen/X86/x86_64-abi-size.c](clang/test/CodeGen/X86/x86_64-abi-size.c)
- [clang/test/CodeGen/X86/x86_64-atomic-abi.c](clang/test/CodeGen/X86/x86_64-atomic-abi.c)
- [clang/test/CodeGen/X86/x86_64-unnamed-bitfield-abi-compat.c](clang/test/CodeGen/X86/x86_64-unnamed-bitfield-abi-compat.c)
- [clang/test/CodeGen/X86/x86_64-vector-abi-size.c](clang/test/CodeGen/X86/x86_64-vector-abi-size.c)
- [clang/test/CodeGen/amdgcnspirv-size-optimization.c](clang/test/CodeGen/amdgcnspirv-size-optimization.c)
- [clang/test/CodeGen/attr-counted-by-align-value.c](clang/test/CodeGen/attr-counted-by-align-value.c)
- [clang/test/CodeGen/attr-counted-by-base-exprs.c](clang/test/CodeGen/attr-counted-by-base-exprs.c)
- [clang/test/CodeGen/attr-counted-by-debug-info.c](clang/test/CodeGen/attr-counted-by-debug-info.c)
- [clang/test/CodeGen/attr-counted-by-for-pointers.c](clang/test/CodeGen/attr-counted-by-for-pointers.c)
- [clang/test/CodeGen/attr-counted-by-issue200014.c](clang/test/CodeGen/attr-counted-by-issue200014.c)
- [clang/test/CodeGen/attr-counted-by-nested-structs.c](clang/test/CodeGen/attr-counted-by-nested-structs.c)
- [clang/test/CodeGen/attr-counted-by-or-null-for-pointers.c](clang/test/CodeGen/attr-counted-by-or-null-for-pointers.c)
- [clang/test/CodeGen/attr-counted-by-ptrauth.c](clang/test/CodeGen/attr-counted-by-ptrauth.c)
- [clang/test/CodeGen/attr-counted-by-union-storage.c](clang/test/CodeGen/attr-counted-by-union-storage.c)
- [clang/test/CodeGen/attr-sized-by-for-pointers.c](clang/test/CodeGen/attr-sized-by-for-pointers.c)
- [clang/test/CodeGen/attr-sized-by-or-null-for-pointers.c](clang/test/CodeGen/attr-sized-by-or-null-for-pointers.c)
- [clang/test/CodeGen/attr-x86-interrupt.c](clang/test/CodeGen/attr-x86-interrupt.c)
- [clang/test/CodeGen/builtin-counted-by-ref.c](clang/test/CodeGen/builtin-counted-by-ref.c)
- [clang/test/CodeGen/code-coverage-absolute-paths.c](clang/test/CodeGen/code-coverage-absolute-paths.c)
- [clang/test/CodeGen/ext-int-cc.c](clang/test/CodeGen/ext-int-cc.c)
- [clang/test/CodeGen/memcmp-inline-builtin.c](clang/test/CodeGen/memcmp-inline-builtin.c)
- [clang/test/CodeGen/memcpy-inline-builtin-no-extern.c](clang/test/CodeGen/memcpy-inline-builtin-no-extern.c)
- [clang/test/CodeGen/musttail-sret.cpp](clang/test/CodeGen/musttail-sret.cpp)
- [clang/test/CodeGen/regparm-struct.c](clang/test/CodeGen/regparm-struct.c)
- [clang/test/CodeGen/strlen-inline-builtin.c](clang/test/CodeGen/strlen-inline-builtin.c)
- [clang/test/CodeGen/thinlto-loop-vectorize-pm.c](clang/test/CodeGen/thinlto-loop-vectorize-pm.c)
- [clang/test/CodeGen/trivial-auto-var-init-bypass.c](clang/test/CodeGen/trivial-auto-var-init-bypass.c)
- [clang/test/CodeGen/umask-inline-builtin.c](clang/test/CodeGen/umask-inline-builtin.c)
- [clang/test/CodeGenCXX/const-init-cxx11.cpp](clang/test/CodeGenCXX/const-init-cxx11.cpp)
- [clang/test/CodeGenCXX/ext-int.cpp](clang/test/CodeGenCXX/ext-int.cpp)
- [clang/test/CodeGenCXX/trivial-auto-var-init.cpp](clang/test/CodeGenCXX/trivial-auto-var-init.cpp)
- [clang/test/CodeGenCXX/ubsan-nullability-assign.cpp](clang/test/CodeGenCXX/ubsan-nullability-assign.cpp)
- [clang/test/CodeGenHLSL/bool-vector-load.hlsl](clang/test/CodeGenHLSL/bool-vector-load.hlsl)
- [clang/test/CodeGenHLSL/builtins/BoolSwizzles.hlsl](clang/test/CodeGenHLSL/builtins/BoolSwizzles.hlsl)
- [clang/test/CodeGenHLSL/strict-bool.hlsl](clang/test/CodeGenHLSL/strict-bool.hlsl)
- [clang/test/Driver/HLSL/load-bool-from-mem.hlsl](clang/test/Driver/HLSL/load-bool-from-mem.hlsl)
- [clang/test/Driver/coverage.c](clang/test/Driver/coverage.c)
- [clang/test/Driver/hip-options.hip](clang/test/Driver/hip-options.hip)
- [clang/test/Interpreter/CUDA/device-module-verifier.cu](clang/test/Interpreter/CUDA/device-module-verifier.cu)
- [clang/test/Interpreter/CUDA/empty-device-module.cu](clang/test/Interpreter/CUDA/empty-device-module.cu)
- [clang/test/Interpreter/CUDA/libdevice-math.cu](clang/test/Interpreter/CUDA/libdevice-math.cu)
- [clang/test/Interpreter/HIP/hip-not-supported.hip](clang/test/Interpreter/HIP/hip-not-supported.hip)
- [clang/test/Interpreter/HIP/lit.local.cfg](clang/test/Interpreter/HIP/lit.local.cfg)
- [clang/test/Interpreter/simple-exception.cpp](clang/test/Interpreter/simple-exception.cpp)
- [clang/test/Modules/context-hash-module-map-file.c](clang/test/Modules/context-hash-module-map-file.c)
- [clang/test/OffloadTools/clang-offload-bundler/basic.c](clang/test/OffloadTools/clang-offload-bundler/basic.c)
- [clang/test/Sema/attr-x86-interrupt.c](clang/test/Sema/attr-x86-interrupt.c)
- [clang/test/Sema/builtin-counted-by-ref.c](clang/test/Sema/builtin-counted-by-ref.c)
- [clang/test/TableGen/DiagnosticDocs.inc](clang/test/TableGen/DiagnosticDocs.inc)
- [clang/test/TableGen/diag-docs-determinism.td](clang/test/TableGen/diag-docs-determinism.td)
- [clang/test/TableGen/emit-diag-docs.td](clang/test/TableGen/emit-diag-docs.td)
- [clang/test/lit.cfg.py](clang/test/lit.cfg.py)
- [clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp](clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp)
- [clang/tools/clang-repl/CMakeLists.txt](clang/tools/clang-repl/CMakeLists.txt)
- [clang/tools/clang-repl/ClangRepl.cpp](clang/tools/clang-repl/ClangRepl.cpp)
- [clang/unittests/Basic/CMakeLists.txt](clang/unittests/Basic/CMakeLists.txt)
- [clang/unittests/CodeGen/QualTypeMapperTest.cpp](clang/unittests/CodeGen/QualTypeMapperTest.cpp)
- [clang/unittests/Interpreter/CMakeLists.txt](clang/unittests/Interpreter/CMakeLists.txt)
- [clang/unittests/Interpreter/DeviceOffloadTest.cpp](clang/unittests/Interpreter/DeviceOffloadTest.cpp)
- [clang/unittests/Interpreter/InterpreterExtensionsTest.cpp](clang/unittests/Interpreter/InterpreterExtensionsTest.cpp)
- [clang/utils/TableGen/ClangOptionDocEmitter.cpp](clang/utils/TableGen/ClangOptionDocEmitter.cpp)
- [flang/docs/CMakeLists.txt](flang/docs/CMakeLists.txt)
- [flang/docs/FlangOptionsDocs.td](flang/docs/FlangOptionsDocs.td)
- [flang/docs/FlangOptionsMan.td](flang/docs/FlangOptionsMan.td)
- [flang/lib/Frontend/FrontendActions.cpp](flang/lib/Frontend/FrontendActions.cpp)
- [lld/test/ELF/lto/mllvm.ll](lld/test/ELF/lto/mllvm.ll)
- [llvm/docs/CommandGuide/llc.md](llvm/docs/CommandGuide/llc.md)
- [llvm/include/llvm/ABI/FunctionInfo.h](llvm/include/llvm/ABI/FunctionInfo.h)
- [llvm/include/llvm/ABI/IRTypeMapper.h](llvm/include/llvm/ABI/IRTypeMapper.h)
- [llvm/include/llvm/ABI/TargetInfo.h](llvm/include/llvm/ABI/TargetInfo.h)
- [llvm/include/llvm/ABI/Types.h](llvm/include/llvm/ABI/Types.h)
- [llvm/include/llvm/Analysis/RuntimeLibcallInfo.h](llvm/include/llvm/Analysis/RuntimeLibcallInfo.h)
- [llvm/include/llvm/CodeGen/BasicBlockMatchingAndInference.h](llvm/include/llvm/CodeGen/BasicBlockMatchingAndInference.h)
- [llvm/include/llvm/CodeGen/CommandFlags.h](llvm/include/llvm/CodeGen/CommandFlags.h)
- [llvm/include/llvm/CodeGen/TargetPassConfig.h](llvm/include/llvm/CodeGen/TargetPassConfig.h)
- [llvm/include/llvm/IR/Module.h](llvm/include/llvm/IR/Module.h)
- [llvm/include/llvm/LTO/Config.h](llvm/include/llvm/LTO/Config.h)
- [llvm/include/llvm/Passes/RunCodeGen.h](llvm/include/llvm/Passes/RunCodeGen.h)
- [llvm/include/llvm/Support/CodeGen.h](llvm/include/llvm/Support/CodeGen.h)
- [llvm/include/llvm/Support/LibraryOptionsContext.h](llvm/include/llvm/Support/LibraryOptionsContext.h)
- [llvm/include/llvm/Target/CGPassBuilderOption.h](llvm/include/llvm/Target/CGPassBuilderOption.h)
- [llvm/include/llvm/Target/Target.td](llvm/include/llvm/Target/Target.td)
- [llvm/include/llvm/Target/TargetMachine.h](llvm/include/llvm/Target/TargetMachine.h)
- [llvm/include/llvm/Target/TargetOptions.h](llvm/include/llvm/Target/TargetOptions.h)
- [llvm/include/llvm/Target/TargetSubtarget.td](llvm/include/llvm/Target/TargetSubtarget.td)
- [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h](llvm/include/llvm/TargetParser/AMDGPUTargetParser.h)
- [llvm/include/llvm/Transforms/Utils/Instrumentation.h](llvm/include/llvm/Transforms/Utils/Instrumentation.h)
- [llvm/lib/ABI/IRTypeMapper.cpp](llvm/lib/ABI/IRTypeMapper.cpp)
- [llvm/lib/ABI/TargetInfo.cpp](llvm/lib/ABI/TargetInfo.cpp)
- [llvm/lib/ABI/Targets/AArch64.cpp](llvm/lib/ABI/Targets/AArch64.cpp)
- [llvm/lib/ABI/Targets/BPF.cpp](llvm/lib/ABI/Targets/BPF.cpp)
- [llvm/lib/ABI/Targets/X86.cpp](llvm/lib/ABI/Targets/X86.cpp)
- [llvm/lib/ABI/Types.cpp](llvm/lib/ABI/Types.cpp)
- [llvm/lib/Analysis/RuntimeLibcallInfo.cpp](llvm/lib/Analysis/RuntimeLibcallInfo.cpp)
- [llvm/lib/CodeGen/BasicBlockMatchingAndInference.cpp](llvm/lib/CodeGen/BasicBlockMatchingAndInference.cpp)
- [llvm/lib/CodeGen/BasicBlockSections.cpp](llvm/lib/CodeGen/BasicBlockSections.cpp)
- [llvm/lib/CodeGen/CodeGenOptions.td](llvm/lib/CodeGen/CodeGenOptions.td)
- [llvm/lib/CodeGen/CodeGenTargetMachineImpl.cpp](llvm/lib/CodeGen/CodeGenTargetMachineImpl.cpp)
- [llvm/lib/CodeGen/CommandFlags.cpp](llvm/lib/CodeGen/CommandFlags.cpp)
- [llvm/lib/CodeGen/TargetPassConfig.cpp](llvm/lib/CodeGen/TargetPassConfig.cpp)
- [llvm/lib/IR/Module.cpp](llvm/lib/IR/Module.cpp)
- [llvm/lib/LTO/LTOBackend.cpp](llvm/lib/LTO/LTOBackend.cpp)
- [llvm/lib/Passes/CMakeLists.txt](llvm/lib/Passes/CMakeLists.txt)
- [llvm/lib/Passes/CodeGenPassBuilder.cpp](llvm/lib/Passes/CodeGenPassBuilder.cpp)
- [llvm/lib/Passes/PassesOptions.cpp](llvm/lib/Passes/PassesOptions.cpp)
- [llvm/lib/Passes/RunCodeGen.cpp](llvm/lib/Passes/RunCodeGen.cpp)
- [llvm/lib/Target/ARM/ARMAsmPrinter.cpp](llvm/lib/Target/ARM/ARMAsmPrinter.cpp)
- [llvm/lib/Target/ARM/ARMInstrVFP.td](llvm/lib/Target/ARM/ARMInstrVFP.td)
- [llvm/lib/Target/NVPTX/NVPTX.td](llvm/lib/Target/NVPTX/NVPTX.td)
- [llvm/lib/Target/TargetMachine.cpp](llvm/lib/Target/TargetMachine.cpp)
- [llvm/lib/TargetParser/AMDGPUTargetParser.cpp](llvm/lib/TargetParser/AMDGPUTargetParser.cpp)
- [llvm/lib/Transforms/Instrumentation/GCOVProfiling.cpp](llvm/lib/Transforms/Instrumentation/GCOVProfiling.cpp)
- [llvm/test/CodeGen/AArch64/O0-pipeline.ll](llvm/test/CodeGen/AArch64/O0-pipeline.ll)
- [llvm/test/CodeGen/AArch64/basic-block-sections-unsafe.ll](llvm/test/CodeGen/AArch64/basic-block-sections-unsafe.ll)
- [llvm/test/CodeGen/ARM/build-attributes.ll](llvm/test/CodeGen/ARM/build-attributes.ll)
- [llvm/test/CodeGen/ARM/eabi-attribute-fp-rounding-strictfp.ll](llvm/test/CodeGen/ARM/eabi-attribute-fp-rounding-strictfp.ll)
- [llvm/test/CodeGen/ARM/eabi-attribute-no-trapping-math.ll](llvm/test/CodeGen/ARM/eabi-attribute-no-trapping-math.ll)
- [llvm/test/CodeGen/ARM/fnmul.ll](llvm/test/CodeGen/ARM/fnmul.ll)
- [llvm/test/CodeGen/Generic/machine-function-splitter.ll](llvm/test/CodeGen/Generic/machine-function-splitter.ll)
- [llvm/test/CodeGen/LoongArch/O0-pipeline.ll](llvm/test/CodeGen/LoongArch/O0-pipeline.ll)
- [llvm/test/CodeGen/M68k/PR57660.ll](llvm/test/CodeGen/M68k/PR57660.ll)
- [llvm/test/CodeGen/RISCV/O0-newpm-pipeline.ll](llvm/test/CodeGen/RISCV/O0-newpm-pipeline.ll)
- [llvm/test/CodeGen/RISCV/O0-pipeline.ll](llvm/test/CodeGen/RISCV/O0-pipeline.ll)
- [llvm/test/CodeGen/X86/basic-block-sections-clusters-bbid-edges.ll](llvm/test/CodeGen/X86/basic-block-sections-clusters-bbid-edges.ll)
- [llvm/test/CodeGen/X86/basic-block-sections-clusters-bbid.ll](llvm/test/CodeGen/X86/basic-block-sections-clusters-bbid.ll)
- [llvm/test/CodeGen/X86/basic-block-sections-clusters.ll](llvm/test/CodeGen/X86/basic-block-sections-clusters.ll)
- [llvm/test/CodeGen/X86/basic-block-sections-debug-empty-eh.ll](llvm/test/CodeGen/X86/basic-block-sections-debug-empty-eh.ll)
- [llvm/test/TableGen/AsmPredicateCombining.td](llvm/test/TableGen/AsmPredicateCombining.td)
- [llvm/tools/llc/lib/NewPMDriver.cpp](llvm/tools/llc/lib/NewPMDriver.cpp)
- [llvm/tools/llc/lib/llcdriver.cpp](llvm/tools/llc/lib/llcdriver.cpp)
- [llvm/tools/opt/NewPMDriver.cpp](llvm/tools/opt/NewPMDriver.cpp)
- [llvm/tools/opt/opt.cpp](llvm/tools/opt/opt.cpp)
- [llvm/tools/opt/optdriver.cpp](llvm/tools/opt/optdriver.cpp)
- [llvm/unittests/ABI/AArch64TargetInfoTest.cpp](llvm/unittests/ABI/AArch64TargetInfoTest.cpp)
- [llvm/unittests/ABI/FunctionInfoTest.cpp](llvm/unittests/ABI/FunctionInfoTest.cpp)
- [llvm/unittests/ABI/IRTypeMapperTest.cpp](llvm/unittests/ABI/IRTypeMapperTest.cpp)
- [llvm/unittests/ABI/TargetInfoTest.cpp](llvm/unittests/ABI/TargetInfoTest.cpp)
- [llvm/unittests/ABI/TypesTest.cpp](llvm/unittests/ABI/TypesTest.cpp)
- [llvm/unittests/ABI/X86TargetInfoTest.cpp](llvm/unittests/ABI/X86TargetInfoTest.cpp)
- [llvm/unittests/IR/ModuleTest.cpp](llvm/unittests/IR/ModuleTest.cpp)
- [llvm/unittests/TargetParser/TargetParserTest.cpp](llvm/unittests/TargetParser/TargetParserTest.cpp)
- [llvm/utils/TableGen/AsmWriterEmitter.cpp](llvm/utils/TableGen/AsmWriterEmitter.cpp)
- [llvm/utils/TableGen/Basic/PredicateExpanderDag.cpp](llvm/utils/TableGen/Basic/PredicateExpanderDag.cpp)
- [llvm/utils/TableGen/Basic/PredicateExpanderDag.h](llvm/utils/TableGen/Basic/PredicateExpanderDag.h)
- [llvm/utils/gn/secondary/llvm/lib/Passes/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/Passes/BUILD.gn)

</details>



This page documents the Clang driver infrastructure, toolchain configurations, and the lifecycle of the compiler frontend. It covers the transformation of command-line arguments into a compilation pipeline, target-specific toolchain management (Darwin, HIP/SPIRV, AMDGPU, WebAssembly), option specifications (`Options.td`), the `CompilerInstance` lifecycle, the lexer and preprocessor mechanics, dependency scanning infrastructure, debug info generation (`CGDebugInfo`), traditional LLVM IR generation via `CodeGenModule` with target ABI classification, the ScalableStaticAnalysisFramework (SSAF), and the `clang-repl` incremental interpreter.

---

## 1. The Clang Driver (`Driver.cpp`)

The Clang Driver is the primary orchestrator for the `clang` executable. It parses command-line arguments, selects target toolchains, and constructs a graph of jobs (commands) to be executed such as preprocessing, compiling, assembling, and linking.

### Implementation and Data Flow

- The core `Driver` class implements driver construction and dispatch [clang/lib/Driver/Driver.cpp:86-126]().
- Parsing of command-line arguments leverages an `OptTable` generated from `Options.td`. The driver converts the raw argument vector into an `ArgList` [clang/lib/Driver/Driver.cpp:87-90]().
- Modes such as `GCCMode` (GCC compatible), `CLMode` (MSVC compatibility), and `DXCMode` (DirectX Shader Compiler compatibility) are supported for specialized behavior [clang/lib/Driver/Driver.cpp:180-182]().
- Toolchain selection dynamically determines the appropriate specific `ToolChain` (e.g., Darwin, AMDGPU, HIP, SPIRV, WebAssembly, Linux) based on target triples and driver options [clang/lib/Driver/Driver.cpp:20-55]().
- The `Compilation` object aggregates `Job` instances representing the stages of compilation [clang/lib/Driver/Driver.cpp:61-64]().

### Driver Code-Entity Mapping Diagram

```mermaid
graph TD
    Title["Clang Driver Code Entity Mapping"]
    classDef default stroke:#000,fill:none;

    CL["UserCommand"] --> DR["driver::Driver::BuildCompilation()"]
    DR --> OT["llvm::opt::OptTable"]
    OT --> CM["driver::Compilation"]
    CM --> TC["driver::ToolChain::SelectTool()"]
    TC --> TO["driver::Tool"]
    TO --> JB["driver::Command"]

    style CL stroke-width:2px
    style DR stroke-width:2px
    style JB stroke-width:2px
```

Sources: [clang/lib/Driver/Driver.cpp:86-126](), [clang/lib/Driver/ToolChain.cpp:92-109]()

---

## 2. ToolChain Configuration

The `ToolChain` abstraction encapsulates target-specific behavior for compiling and linking: locating headers, libraries, setting default flags, and invoking assembler and linker tools. Clang includes various toolchain implementations for different platforms and offloading devices.

### Darwin (macOS/iOS)

- The Darwin toolchain handles Mach-O specifics including architecture mapping, SDK discovery, and assembler job construction (`darwin::Assembler::ConstructJob`) [clang/lib/Driver/ToolChain.cpp:92-109](), [clang/lib/Driver/ToolChains/Clang.cpp:70-90]().
- SDK paths and deployment targets for macOS, iOS, watchOS, and tvOS are managed through Darwin ToolChain logic.

### AMDGPU, HIP, and CUDA

- The AMDGPU/HIP/CUDA toolchains identify ROCm and CUDA installations, and device bitcode libraries (`ocml.bc`, `ockl.bc`) used for GPU kernel compilation [clang/lib/Driver/ToolChains/Cuda.cpp:150-191](). 
- GFX and SM architecture names are mapped to device binary selection for optimizing GPU code generation.

### WebAssembly

- The WebAssembly toolchain manages Wasm-specific target triples and multiarch directory resolution.
- It integrates linker job construction through `wasm::Linker::ConstructJob`, supporting standard `wasm-ld` and component model linking via `wasm-component-ld` [clang/lib/Driver/ToolChains/WebAssembly.cpp:30-112]().

### Offloading ToolChains (HIP, CUDA, OpenMP, SYCL)

- Heterogeneous compilation requires simultaneous management of Host and Device toolchains.
- The helper function `forAllAssociatedToolChains` applies an operation on host and all associated offloading device toolchains for a given job action [clang/lib/Driver/ToolChains/Clang.cpp:96-114]().

Sources:  
[clang/lib/Driver/ToolChains/Clang.cpp:70-114](),  
[clang/lib/Driver/ToolChains/Cuda.cpp:150-191](),  
[clang/lib/Driver/ToolChains/WebAssembly.cpp:30-112](),  
[clang/lib/Driver/ToolChain.cpp:92-109]()

---

## 3. Compiler Options and Configuration Structures

Clang's option parsing is driven by declarative TableGen and supported by strongly typed internal option structures.

### `Options.td`

- This TableGen file defines the full set of command-line options accepted by `clang` and related frontends.
- Options are tagged with visibility flags such as `CC1Option` for `clang -cc1` and `CLOption` for MSVC compatibility flags [clang/include/clang/Options/Options.td:81-93]().
- Options are organized into logical groups like `Preprocessor_Group`, `IncludePath_Group`, and diagnostic groups such as `Diag_Group` [clang/include/clang/Options/Options.td:127-160]().

### Internal Configuration Structures

- `LangOptions` holds language feature flags and standards versions (e.g., `C++20`, OpenCL support) [clang/lib/Driver/ToolChains/Clang.cpp:24]().
- `CodeGenOptions` manages low-level backend configuration: optimization levels, code models, debug info kind, and sanitizer integration [clang/lib/Driver/ToolChains/Clang.cpp:22]().

Sources:  
[clang/include/clang/Options/Options.td:72-168](),  
[clang/lib/Driver/ToolChains/Clang.cpp:20-50]()

---

## 4. Frontend Infrastructure and `CompilerInstance` Lifecycle

`CompilerInstance` encapsulates a full frontend invocation's state, coordinating file management, preprocessing, parsing, semantic analysis, and code generation.

### Component Initialization and Ownership

- Constructs and owns instances of key components such as `FileManager`, `SourceManager`, `Preprocessor`, and `ASTContext` [clang/lib/Frontend/CompilerInstance.cpp:1-50]().
- Contains or delegates to `CompilerInvocation` to hold the command options parsed from driver arguments.

### Component Lifecycle Diagram

```mermaid
graph TD
    Title["CompilerInstance Component Hierarchy"]
    classDef default stroke:#000,fill:none;

    CI["clang::CompilerInstance"]
    CI --> Invocation["clang::CompilerInvocation"]
    CI --> Diagnostics["clang::DiagnosticsEngine"]
    CI --> Target["clang::TargetInfo"]
    CI --> FileMgr["clang::FileManager"]
    CI --> SourceMgr["clang::SourceManager"]
    CI --> PP["clang::Preprocessor"]
    CI --> Context["clang::ASTContext"]

    style CI stroke-width:2px
    style PP stroke-width:2px
    style Context stroke-width:2px
```

Sources: [clang/lib/Frontend/CompilerInstance.cpp:1-50](), [clang/lib/Interpreter/Interpreter.cpp:130-160]()

---

## 5. Lexer, Preprocessor, and Dependency Scanning

### Lexer and Preprocessor

- The `Lexer` converts input character streams into tokens for syntactic analysis.
- The `Preprocessor` handles macro expansion, conditional directives (`#if`, `#ifdef`), file inclusion, and manages macros using `MacroInfo` objects.
- To optimize memory usage, macros are allocated with a `BumpPtrAllocator`, reducing heap fragmentation during intensive preprocessing [clang/lib/Lex/PPDirectives.cpp:63-82]().

### Dependency Scanning Infrastructure

- Clang provides a scalable dependency scanning infrastructure critical for C++20 modules and build system integration.
- The `DependencyScanner` uses `ASTReaderListener` callbacks to collect imported modules and file dependencies from module files and PCHs [clang/lib/DependencyScanning/DependencyScannerImpl.cpp:63-160]().
- This infrastructure is invoked as part of the compilation graph preparation to support incremental builds and optimize header parsing.

Sources:  
[clang/lib/Lex/PPDirectives.cpp:63-82](),  
[clang/lib/DependencyScanning/DependencyScannerImpl.cpp:63-160]()

---

## 6. Debug Information Generation (`CGDebugInfo`)

`CGDebugInfo` manages emitting debug metadata that maps AST declarations and source locations to DWARF or CodeView information embedded into LLVM IR.

### Implementation Details

- Creates metadata nodes for source locations, inlined function scopes, lexical blocks, variables, and other debug entities [clang/lib/CodeGen/CGDebugInfo.cpp:13-152]().
- Uses Clang's `SourceManager` to expand macro locations when `CodeGenOptions::DebugInfoMacroExpansionLoc` is enabled, ensuring accurate debug info during macro expansions.
- Recognizes and marks artificial variables and parameters injected by the compiler (e.g., Objective-C property backing variables or captured lambda captures) so debuggers can treat them appropriate [clang/lib/CodeGen/CGDebugInfo.cpp:109-144]().

Sources: [clang/lib/CodeGen/CGDebugInfo.cpp:13-152]()

---

## 7. Traditional CodeGen Module (`CodeGenModule`) and Target ABI Classification

`CodeGenModule` maintains per-module state during conversion of Clang AST constructs into LLVM IR.

### C++ ABI and Target CodeGenInfo

- The module dynamically instantiates the appropriate C++ ABI implementation: Itanium or Microsoft ABI variants, according to target configuration [clang/lib/CodeGen/CodeGenModule.cpp:99-114]().
- Instantiates target-specific ABI lowering helpers (`TargetCodeGenInfo`) for calling convention and argument classification. This includes targets such as AArch64 (including DarwinPCS and Windows variants), m68k, MIPS, AVR, WebAssembly, and others [clang/lib/CodeGen/CodeGenModule.cpp:119-192]().
- The target ABI classification follows the LLVM ABI library interfaces, for argument and return value passing, respecting target-specific rules for vector and aggregate types.

### ABI Classification Diagram for AArch64 and X86 (Excerpt)

```mermaid
graph TB
    Title["Target ABI Classification Entities"]

    CGM["clang::CodeGen::CodeGenModule"]
    ABIInfo["clang::CodeGen::TargetCodeGenInfo"]
    CXXABI["clang::CodeGen::CGCXXABI"]
    Target["clang::TargetInfo"]
    LLVMABI["llvm::abi::TargetInfo"]

    CGM --> CXXABI
    CGM --> ABIInfo
    CGM --> Target

    ABIInfo --> LLVMABI
    CXXABI --> Target

    LLVMABI -->|"classifyReturnType / classifyArgumentType"| ABIInfo

    subgraph AArch64ABI
      AA_TInfo["llvm::abi::AArch64TargetInfo"]
    end

    subgraph X86ABI
      X86_TInfo["llvm::abi::X86_64TargetInfo"]
    end

    ABIInfo --> AA_TInfo
    ABIInfo --> X86_TInfo
```

Sources: [clang/lib/CodeGen/CodeGenModule.cpp:13-192](), [llvm/lib/ABI/Targets/AArch64.cpp:20-185](), [llvm/lib/ABI/Targets/X86.cpp:20-179]()

---

## 8. ScalableStaticAnalysisFramework (SSAF)

The SSAF is a framework in `clang/lib/ScalableStaticAnalysis/` designed for whole-program static analysis that scales across translation units.

- It integrates with the Clang driver to extract translation unit summaries (`TUSummaries`) during compilation [clang/lib/Driver/Driver.cpp:73-75]().
- Supports registration of serialization formats (binary and JSON) to enable scalable cross-TU analysis workflows, facilitating modular and incremental static analysis.
- The framework hooks into compilation phases to extract, merge, and serialize relevant data for synthesis of whole-program properties.

Sources: [clang/lib/Driver/Driver.cpp:73-75](), [clang/lib/ScalableStaticAnalysis/Analyses/BUILD.gn:1-10]()

---

## 9. Clang-Repl Incremental Interpreter (`clang-repl`)

`clang-repl` is an incremental interpretation tool built on top of Clang and LLVM ORC JIT libraries, enabling interactive C/C++ execution.

- **Initialization & Driver Integration**: `clang-repl` initializes a `CompilerInstance` and extracts CC1-compatible arguments from the driver invocation [clang/lib/Interpreter/Interpreter.cpp:72-105]().
- **PIC Level Validation**: Since `clang-repl` injects `-fPIC`, it verifies that precompiled headers (PCH) or module files (PCM) match the required position-independent code settings using `PICLevelReader` [clang/lib/Interpreter/Interpreter.cpp:109-150]().
- **Incremental Compilation**: It processes input increments via `IncrementalParser`, generating AST nodes incrementally and lowering them through `CodeGen` directly into the ORC JIT execution engine (`llvm::orc::LLJIT`) [clang/lib/Interpreter/Interpreter.cpp:39-46]().

Sources: [clang/lib/Interpreter/Interpreter.cpp:39-150]()

---

# Summary

This page covered the detailed components of Clang's driver, target toolchain abstractions, option handling, frontend compiler instance lifecycle, lexer and preprocessor internals with dependency scanning, debug info generation, LLVM IR code generation with target ABI classification, whole-program static analysis support via SSAF, and the `clang-repl` incremental interpreter.

The explanations linked natural language concepts to concrete codebase entities, clarifying data flows and control paths that realize the Clang compilation pipeline. This information serves as a foundational technical reference for developers working on or integrating with Clang's driver and tooling infrastructure.

---

# Page: Clang Static Analyzer and Code Quality Tools

# Clang Static Analyzer and Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang-tools-extra/clang-tidy/misc/ConstCorrectnessCheck.cpp](clang-tools-extra/clang-tidy/misc/ConstCorrectnessCheck.cpp)
- [clang-tools-extra/clang-tidy/modernize/MakeSmartPtrCheck.cpp](clang-tools-extra/clang-tidy/modernize/MakeSmartPtrCheck.cpp)
- [clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.cpp](clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.cpp)
- [clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.h](clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.h)
- [clang-tools-extra/clang-tidy/readability/RedundantParenthesesCheck.cpp](clang-tools-extra/clang-tidy/readability/RedundantParenthesesCheck.cpp)
- [clang-tools-extra/clang-tidy/readability/TrailingCommaCheck.cpp](clang-tools-extra/clang-tidy/readability/TrailingCommaCheck.cpp)
- [clang-tools-extra/clang-tidy/utils/RenamerClangTidyCheck.cpp](clang-tools-extra/clang-tidy/utils/RenamerClangTidyCheck.cpp)
- [clang-tools-extra/clangd/refactor/tweaks/ExtractFunction.cpp](clang-tools-extra/clangd/refactor/tweaks/ExtractFunction.cpp)
- [clang-tools-extra/clangd/unittests/tweaks/ExtractFunctionTests.cpp](clang-tools-extra/clangd/unittests/tweaks/ExtractFunctionTests.cpp)
- [clang-tools-extra/docs/ReleaseNotes.md](clang-tools-extra/docs/ReleaseNotes.md)
- [clang-tools-extra/docs/clang-tidy/checks/misc/const-correctness.rst](clang-tools-extra/docs/clang-tidy/checks/misc/const-correctness.rst)
- [clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-decltype-auto.cpp](clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-decltype-auto.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-parameters-main.cpp](clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-parameters-main.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-templates.cpp](clang-tools-extra/test/clang-tidy/checkers/misc/const-correctness-templates.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/modernize/make-unique-inaccessible-dtors.cpp](clang-tools-extra/test/clang-tidy/checkers/modernize/make-unique-inaccessible-dtors.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-allow-trailing-underscore.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-allow-trailing-underscore.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-typedef-inherit-anon-tag-config.c](clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-typedef-inherit-anon-tag-config.c)
- [clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-typedef-inherit-anon-tag-config.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming-typedef-inherit-anon-tag-config.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/identifier-naming.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-c23.c](clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-c23.c)
- [clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-cxx14.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-cxx14.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-cxx20.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-cxx20.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-openmp.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses-openmp.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/redundant-parentheses.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/trailing-comma-cxx11.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/trailing-comma-cxx11.cpp)
- [clang-tools-extra/test/clang-tidy/checkers/readability/trailing-comma.cpp](clang-tools-extra/test/clang-tidy/checkers/readability/trailing-comma.cpp)
- [clang/docs/ClangFormatStyleOptions.md](clang/docs/ClangFormatStyleOptions.md)
- [clang/docs/analyzer/checkers.md](clang/docs/analyzer/checkers.md)
- [clang/include/clang/Format/Format.h](clang/include/clang/Format/Format.h)
- [clang/include/clang/StaticAnalyzer/Checkers/Checkers.td](clang/include/clang/StaticAnalyzer/Checkers/Checkers.td)
- [clang/lib/Format/AffectedRangeManager.cpp](clang/lib/Format/AffectedRangeManager.cpp)
- [clang/lib/Format/ContinuationIndenter.cpp](clang/lib/Format/ContinuationIndenter.cpp)
- [clang/lib/Format/Format.cpp](clang/lib/Format/Format.cpp)
- [clang/lib/Format/FormatToken.cpp](clang/lib/Format/FormatToken.cpp)
- [clang/lib/Format/FormatToken.h](clang/lib/Format/FormatToken.h)
- [clang/lib/Format/FormatTokenLexer.cpp](clang/lib/Format/FormatTokenLexer.cpp)
- [clang/lib/Format/MacroCallReconstructor.cpp](clang/lib/Format/MacroCallReconstructor.cpp)
- [clang/lib/Format/TokenAnalyzer.cpp](clang/lib/Format/TokenAnalyzer.cpp)
- [clang/lib/Format/TokenAnalyzer.h](clang/lib/Format/TokenAnalyzer.h)
- [clang/lib/Format/TokenAnnotator.cpp](clang/lib/Format/TokenAnnotator.cpp)
- [clang/lib/Format/TokenAnnotator.h](clang/lib/Format/TokenAnnotator.h)
- [clang/lib/Format/UnwrappedLineFormatter.cpp](clang/lib/Format/UnwrappedLineFormatter.cpp)
- [clang/lib/Format/UnwrappedLineFormatter.h](clang/lib/Format/UnwrappedLineFormatter.h)
- [clang/lib/Format/UnwrappedLineParser.cpp](clang/lib/Format/UnwrappedLineParser.cpp)
- [clang/lib/Format/UnwrappedLineParser.h](clang/lib/Format/UnwrappedLineParser.h)
- [clang/lib/Format/WhitespaceManager.cpp](clang/lib/Format/WhitespaceManager.cpp)
- [clang/lib/Format/WhitespaceManager.h](clang/lib/Format/WhitespaceManager.h)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.h](clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.h)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/NoDeleteChecker.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/NoDeleteChecker.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.h](clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.h)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefCallArgsChecker.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefCallArgsChecker.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLambdaCapturesChecker.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLambdaCapturesChecker.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLocalVarsChecker.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLocalVarsChecker.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefSafetyModel.cpp](clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefSafetyModel.cpp)
- [clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefSafetyModel.h](clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefSafetyModel.h)
- [clang/test/Analysis/Checkers/WebKit/call-args.cpp](clang/test/Analysis/Checkers/WebKit/call-args.cpp)
- [clang/test/Analysis/Checkers/WebKit/mock-canborrow.h](clang/test/Analysis/Checkers/WebKit/mock-canborrow.h)
- [clang/test/Analysis/Checkers/WebKit/mock-system-header.h](clang/test/Analysis/Checkers/WebKit/mock-system-header.h)
- [clang/test/Analysis/Checkers/WebKit/mock-types.h](clang/test/Analysis/Checkers/WebKit/mock-types.h)
- [clang/test/Analysis/Checkers/WebKit/never-destroyed.cpp](clang/test/Analysis/Checkers/WebKit/never-destroyed.cpp)
- [clang/test/Analysis/Checkers/WebKit/nodelete-annotation.cpp](clang/test/Analysis/Checkers/WebKit/nodelete-annotation.cpp)
- [clang/test/Analysis/Checkers/WebKit/nodelete-lazy-initialize.cpp](clang/test/Analysis/Checkers/WebKit/nodelete-lazy-initialize.cpp)
- [clang/test/Analysis/Checkers/WebKit/objc-mock-types.h](clang/test/Analysis/Checkers/WebKit/objc-mock-types.h)
- [clang/test/Analysis/Checkers/WebKit/retain-ptr-ctor-adopt-use-arc.mm](clang/test/Analysis/Checkers/WebKit/retain-ptr-ctor-adopt-use-arc.mm)
- [clang/test/Analysis/Checkers/WebKit/retain-ptr-ctor-adopt-use.mm](clang/test/Analysis/Checkers/WebKit/retain-ptr-ctor-adopt-use.mm)
- [clang/test/Analysis/Checkers/WebKit/unborrowed-call-args.cpp](clang/test/Analysis/Checkers/WebKit/unborrowed-call-args.cpp)
- [clang/test/Analysis/Checkers/WebKit/unborrowed-lambda-captures.cpp](clang/test/Analysis/Checkers/WebKit/unborrowed-lambda-captures.cpp)
- [clang/test/Analysis/Checkers/WebKit/unborrowed-local-vars-cxx23.cpp](clang/test/Analysis/Checkers/WebKit/unborrowed-local-vars-cxx23.cpp)
- [clang/test/Analysis/Checkers/WebKit/unborrowed-local-vars.cpp](clang/test/Analysis/Checkers/WebKit/unborrowed-local-vars.cpp)
- [clang/test/Analysis/Checkers/WebKit/unchecked-call-arg.cpp](clang/test/Analysis/Checkers/WebKit/unchecked-call-arg.cpp)
- [clang/test/Analysis/Checkers/WebKit/unchecked-local-vars.cpp](clang/test/Analysis/Checkers/WebKit/unchecked-local-vars.cpp)
- [clang/test/Analysis/Checkers/WebKit/uncounted-lambda-captures.cpp](clang/test/Analysis/Checkers/WebKit/uncounted-lambda-captures.cpp)
- [clang/test/Analysis/Checkers/WebKit/uncounted-local-vars.cpp](clang/test/Analysis/Checkers/WebKit/uncounted-local-vars.cpp)
- [clang/test/Analysis/Checkers/WebKit/unretained-call-args.mm](clang/test/Analysis/Checkers/WebKit/unretained-call-args.mm)
- [clang/test/Analysis/Checkers/WebKit/unretained-local-vars.mm](clang/test/Analysis/Checkers/WebKit/unretained-local-vars.mm)
- [clang/unittests/Format/BracesInserterTest.cpp](clang/unittests/Format/BracesInserterTest.cpp)
- [clang/unittests/Format/ConfigParseTest.cpp](clang/unittests/Format/ConfigParseTest.cpp)
- [clang/unittests/Format/FormatTest.cpp](clang/unittests/Format/FormatTest.cpp)
- [clang/unittests/Format/FormatTestMacroExpansion.cpp](clang/unittests/Format/FormatTestMacroExpansion.cpp)
- [clang/unittests/Format/FormatTestSelective.cpp](clang/unittests/Format/FormatTestSelective.cpp)
- [clang/unittests/Format/FormatTestVerilog.cpp](clang/unittests/Format/FormatTestVerilog.cpp)
- [clang/unittests/Format/TokenAnnotatorTest.cpp](clang/unittests/Format/TokenAnnotatorTest.cpp)

</details>



This page documents infrastructure for path-sensitive program analysis and code quality maintenance inside the LLVM project. It covers components mainly in the `clang/` and `clang-tools-extra/` directories, including:

- The **Clang Static Analyzer**: Path-sensitive symbolic execution via `ExprEngine` and `CoreEngine`, lifetime and dangling-pointer checkers, and WebKit `RawPtrRef` safety checkers.
- **clang-format**: Automatic source formatting implemented with `UnwrappedLineParser`, `TokenAnnotator`, and `ContinuationIndenter`.
- **clang-tidy**: Modular sets of linting and modernization checks (`readability`, `performance`, `modernize`, `portability`).
- The **clangd** language server: IDE integration with diagnostics, completion, refactoring tweaks (such as `ExtractFunction`), and fix-its.
- The **clang-doc** documentation generator: Extracts and serializes Clang AST documentation for multiple output formats.

These tools integrate with core Clang infrastructure to improve code correctness, style, and developer productivity `[clang-tools-extra/docs/ReleaseNotes.md:31-47]`.

---

## 1. Clang Static Analyzer

The Clang Static Analyzer provides deep path-sensitive symbolic program analysis to detect bugs such as use-after-free, null dereference, memory leaks, and logical errors at compile time. It works by interpreting the program's control flow graph (CFG) and managing symbolic execution states.

### 1.1 Path-Sensitive Simulation Pipeline

The core simulation of program state and control flow is managed by the following components:

- **CoreEngine**: Drives traversal over CFG nodes, producing an `ExplodedGraph` which captures explored program states at various program points `[clang/lib/StaticAnalyzer/Core/CoreEngine.cpp:9-70]`. 
- **WorkList**: A container for nodes scheduled for processing with selectable traversal strategies (DFS, BFS, or unexplored-first) `[clang/lib/StaticAnalyzer/Core/CoreEngine.cpp:56-70]`.
- **ExprEngine**: Implements transfer functions for statements and expressions, evaluates effects on symbolic state (including store and constraint managers), and dispatches callbacks to checkers to analyze specific bug conditions `[clang/lib/StaticAnalyzer/Core/ExprEngine.cpp:1-63]`.
- **ProgramState**: Represents symbolic state, including mappings for variables and memory regions, constraints, and checker-specific properties.

```mermaid
%% Title: Path-Sensitive Simulation Architecture
graph TD
    subgraph "Natural_Language_Space"
        SourceCode["C++ Source Code"]
        DiagnosticRules["Memory and Lifetime Safety Rules"]
    end

    subgraph "Code_Entity_Space"
        CE["CoreEngine"]
        WL["WorkList"]
        EE["ExprEngine"]
        PS["ProgramState"]
        EG["ExplodedGraph"]
        CM["CheckerManager"]
    end

    SourceCode --> CE
    CE -- "delegates traversal" --> WL
    WL -- "dequeues unit" --> EE
    EE -- "evaluates expressions" --> PS
    PS -- "records states" --> EG
    EE -- "dispatches callbacks" --> CM
    DiagnosticRules -. "enforced by" .- CM
```
Sources: `[clang/lib/StaticAnalyzer/Core/ExprEngine.cpp:1-63]()`, `[clang/lib/StaticAnalyzer/Core/CoreEngine.cpp:9-70]()`

### 1.2 Lifetime Modeling and Dangling Pointer Checkers

Clang Static Analyzer models object lifetimes and tracks potential lifetime violations:

- **LifetimeModeling Checker**: Uses Clang's `[[clang::lifetimebound]]` attributes and internal program state traits to associate returned values or references with underlying memory. It detects references returned to deallocated memory or variables going out of scope `[clang/lib/StaticAnalyzer/Checkers/LifetimeModeling.cpp:14-157]()`.
- **UseAfterLifetimeEnd & DanglingPtrDeref Checkers**: Specialized checkers that detect dereferences of pointers or references after their lifetime ends `[clang/lib/StaticAnalyzer/Checkers/LifetimeModeling.cpp:148-157]()`, `[clang/lib/StaticAnalyzer/Checkers/DanglingPtrDeref.cpp:41-89]()`.
- **ArrayBoundChecker**: Checks array subscripts, pointer arithmetic, and member offsets against symbolic memory regions, validating bounds using path-sensitive state conditions `[clang/lib/StaticAnalyzer/Checkers/ArrayBoundChecker.cpp:9-136]()`.

Sources: `[clang/lib/StaticAnalyzer/Core/ExprEngine.cpp:1-63]()`, `[clang/lib/StaticAnalyzer/Checkers/LifetimeModeling.cpp:14-157]()`, `[clang/lib/StaticAnalyzer/Checkers/ArrayBoundChecker.cpp:9-136]()`, `[clang/lib/StaticAnalyzer/Checkers/DanglingPtrDeref.cpp:41-89]()`

### 1.3 WebKit RawPtrRef Safety Checkers

The Static Analyzer includes domain-specific static analysis checks under `clang/lib/StaticAnalyzer/Checkers/WebKit/` to enforce memory safety guidelines (such as WebKit's uncounted pointer/reference rules):

- **RawPtrRefLocalVarsChecker (`RawPtrRefLocalVarsChecker.cpp`)**: Detects local variables and references that hold raw pointers or raw references to ref-countable types (e.g., types capable of being wrapped in `RefPtr` or `Ref`) without proper guardian scopes or safe wrappers `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLocalVarsChecker.cpp:1-53]()`, `[clang/test/Analysis/Checkers/WebKit/uncounted-local-vars.cpp:1-38]()`.
- **RawPtrRefLambdaCapturesChecker (`RawPtrRefLambdaCapturesChecker.cpp`)**: Inspects lambda expressions to ensure that captured variables or `this` pointer copies do not violate uncounted reference rules across lambda boundaries `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLambdaCapturesChecker.cpp:25-138]()`.
- **RawPtrRefCallArgsChecker (`RawPtrRefCallArgsChecker.cpp`)**: Validates that arguments passed to function calls and constructor invocations conform to ref-counting expectations, using `PtrTypesSemantics.cpp` and `ASTUtils.cpp` to analyze type hierarchies, `[[clang::lifetimebound]]` annotations, and standard views (`isStdView`, `isRefCountable`) `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefCallArgsChecker.cpp:32-134]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.cpp:112-140]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.cpp:61-126]()`.

```mermaid
%% Title: WebKit RawPtrRef Checker Architecture
graph TD
    subgraph "Natural_Language_Space"
        WebKitGuidelines["WebKit Memory Safety Guidelines"]
        CPlusPlusSource["C++ Source AST"]
    end

    subgraph "Code_Entity_Space"
        TUD["TranslationUnitDecl"]
        Visitor["DynamicRecursiveASTVisitor"]
        LocalVarsChecker["RawPtrRefLocalVarsChecker"]
        LambdaChecker["RawPtrRefLambdaCapturesChecker"]
        CallArgsChecker["RawPtrRefCallArgsChecker"]
        Semantics["PtrTypesSemantics & ASTUtils"]
    end

    WebKitGuidelines -. "modeled by" .- LocalVarsChecker
    CPlusPlusSource --> TUD
    TUD --> Visitor
    Visitor --> LocalVarsChecker
    Visitor --> LambdaChecker
    Visitor --> CallArgsChecker
    CallArgsChecker -. "queries" .- Semantics
    LambdaChecker -. "queries" .- Semantics
    LocalVarsChecker -. "queries" .- Semantics
```
Sources: `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLocalVarsChecker.cpp:1-53]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLambdaCapturesChecker.cpp:25-138]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefCallArgsChecker.cpp:32-134]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.cpp:112-140]`, `[clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.cpp:61-126]()`

---

## 2. clang-format

`clang-format` is a configurable automatic source code formatter supporting multiple languages and style guides.

### 2.1 Formatting Pipeline Architecture

The formatter processes source files through a series of key components:

- **Lexer and FormatTokens**: Source files are lexed into `FormatToken` objects carrying formatting-relevant metadata.
- **UnwrappedLineParser (`UnwrappedLineParser.cpp`)**: Groups streams of tokens into logical chunks called `UnwrappedLine`s representing syntactic units like statements, conditionals, or macro lines `[clang/lib/Format/UnwrappedLineParser.cpp:10-174]()`.
- **TokenAnnotator**: Assigns semantic token types (e.g., pointers/references, operators, template delimiters) and calculates line-breaking penalties `[clang/unittests/Format/TokenAnnotatorTest.cpp:19-51]()`.
- **ContinuationIndenter (`ContinuationIndenter.cpp`)**: Handles line wrapping, indentation state stack traversal (`getParenState`), binary operation chain lengths, and member access builder-type calls `[clang/lib/Format/ContinuationIndenter.cpp:49-154]()`.
- **UnwrappedLineFormatter**: Computes optimal line break points, indentation, and spacing based on `FormatStyle` options, producing `Replacements` `[clang/include/clang/Format/Format.h:54-124]()`.

```mermaid
%% Title: clang-format Pipeline Overview
graph LR
    subgraph "Natural_Language_Space"
        SourceText["RawSourceCode"]
        StyleConfig["FormatStyle Configuration"]
    end

    subgraph "Code_Entity_Space"
        Parser["UnwrappedLineParser"]
        Annotator["TokenAnnotator"]
        Indenter["ContinuationIndenter"]
        Formatter["UnwrappedLineFormatter"]
        Tokens["FormatToken"]
        Line["UnwrappedLine"]
    end

    SourceText --> Parser
    Parser -- "creates" --> Line
    Line -- "contains" --> Tokens
    Tokens --> Annotator
    Annotator -- "annotated tokens" --> Indenter
    Indenter -- "handles wrapping" --> Formatter
    StyleConfig -- "configures" --> Formatter
    Formatter -- "Replacements" --> OutputText["FormattedCode"]
```
Sources: `[clang/lib/Format/UnwrappedLineParser.cpp:10-174]()`, `[clang/lib/Format/ContinuationIndenter.cpp:49-154]()`, `[clang/include/clang/Format/Format.h:54-124]()`

---

## 3. clang-tidy Checks

`clang-tidy` is a modular framework for static analysis and code modernization, built on Clang’s AST matcher infrastructure. Checks are organized as independent modules under `clang-tools-extra/clang-tidy/`.

### 3.1 Core Check Modules

- **Readability Module:** Enforces idiomatic styles and consistency. For example, `readability-redundant-zero-initializer` replaces explicit zero initializers on arrays with `{}` braces `[clang-tools-extra/docs/ReleaseNotes.md:177-181]()`. `IdentifierNamingCheck` enforces naming conventions with customizable case styles `[clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.cpp:30-51]()`.
- **Performance Module:** Detects inefficient constructs such as expensive copies. For instance, `performance-expensive-value-or` flags calls to `value_or` on optional types where the return type is expensive to copy `[clang-tools-extra/docs/ReleaseNotes.md:165-170]`.
- **Modernize Module:** Supports modernization of code to recent C++ standards. `modernize-use-to-underlying` replaces casts from scoped enums (`enum class`) to integers with `std::to_underlying` calls (C++23) `[clang-tools-extra/docs/ReleaseNotes.md:159-164]()`. `modernize-use-if-consteval` replaces direct `std::is_constant_evaluated()` checks with `if consteval` `[clang-tools-extra/docs/ReleaseNotes.md:153-158]()`.
- **Portability Module:** Warns about platform-dependent constructs, such as `portability-avoid-pragma-comment` which catches uses of `#pragma comment` `[clang-tools-extra/docs/ReleaseNotes.md:171-175]()`.

Sources: `[clang-tools-extra/docs/ReleaseNotes.md:148-181]()`, `[clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.cpp:30-51]()`

---

## 4. clangd Language Server and clang-doc

### 4.1 clangd Language Server & Refactoring Tweaks

`clangd` implements a robust Language Server Protocol (LSP) server bridging Clang tooling into IDEs. Key features include:

- Background diagnostic generation leveraging the static analyzer and `clang-tidy` checks.
- Code completion and signature help showing fully resolved types (e.g., resolving `decltype` types precisely) `[clang-tools-extra/docs/ReleaseNotes.md:78-108]()`.
- **Refactoring Tweaks (`ExtractFunction.cpp`)**: The `ExtractFunction` tweak analyzes selected statements via `SelectionTree` and `CapturedZoneInfo`, verifying control flow validity (`isConditionClause`, `requiresHoisting`), and rewriting captured variables into parameters (passed by value, const reference, non-const reference, or pointer in C) `[clang-tools-extra/clangd/refactor/tweaks/ExtractFunction.cpp:40-157]()`, `[clang-tools-extra/clangd/unittests/tweaks/ExtractFunctionTests.cpp:24-92]()`.

Sources: `[clang-tools-extra/docs/ReleaseNotes.md:66-108]()`, `[clang-tools-extra/clangd/refactor/tweaks/ExtractFunction.cpp:40-157]()`, `[clang-tools-extra/clangd/unittests/tweaks/ExtractFunctionTests.cpp:24-92]()`

### 4.2 clang-doc Documentation Generator

`clang-doc` extracts documentation information by traversing the Clang AST and serializing it into intermediate representation structs, which are then consumed by output generators for HTML, Markdown, YAML, and Bitcode formats.

---

# Summary Table: Components and Main Classes/Files

| Component              | Key Code Entities / Files                                         | Description                                            |
|------------------------|------------------------------------------------------------------|--------------------------------------------------------|
| Clang Static Analyzer   | `CoreEngine` ([CoreEngine.cpp]), `ExprEngine` ([ExprEngine.cpp])| Path-sensitive CFG traversal and symbolic execution    |
| WebKit Safety Checkers | `RawPtrRefLocalVarsChecker.cpp`, `RawPtrRefCallArgsChecker.cpp`  | Enforces WebKit uncounted pointer/reference safety     |
| clang-format           | `UnwrappedLineParser` ([UnwrappedLineParser.cpp]), `ContinuationIndenter` ([ContinuationIndenter.cpp]) | Code formatting pipeline components                    |
| clang-tidy             | Various checks under `clang-tools-extra/clang-tidy/`             | Modular lint and modernization checks                   |
| clangd (language server)| Part of `clang-tools-extra/clangd/`, `ExtractFunction.cpp`       | IDE support with diagnostics, refactoring tweaks       |
| clang-doc              | AST visitor and serializer infrastructure                         | Documentation generation tooling                         |

---

**Sources:**

- `[clang-tools-extra/docs/ReleaseNotes.md:31-183]()`
- `[clang/lib/StaticAnalyzer/Core/ExprEngine.cpp:1-63]()`
- `[clang/lib/StaticAnalyzer/Core/CoreEngine.cpp:9-70]()`
- `[clang/lib/StaticAnalyzer/Checkers/LifetimeModeling.cpp:14-157]()`
- `[clang/lib/StaticAnalyzer/Checkers/ArrayBoundChecker.cpp:9-136]()`
- `[clang/lib/StaticAnalyzer/Checkers/DanglingPtrDeref.cpp:41-89]()`
- `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLocalVarsChecker.cpp:1-53]()`
- `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefLambdaCapturesChecker.cpp:25-138]()`
- `[clang/lib/StaticAnalyzer/Checkers/WebKit/RawPtrRefCallArgsChecker.cpp:32-134]()`
- `[clang/lib/StaticAnalyzer/Checkers/WebKit/PtrTypesSemantics.cpp:112-140]()`
- `[clang/lib/StaticAnalyzer/Checkers/WebKit/ASTUtils.cpp:61-126]()`
- `[clang/test/Analysis/Checkers/WebKit/uncounted-local-vars.cpp:1-38]()`
- `[clang/lib/Format/UnwrappedLineParser.cpp:10-174]()`
- `[clang/lib/Format/ContinuationIndenter.cpp:49-154]()`
- `[clang/unittests/Format/TokenAnnotatorTest.cpp:19-51]()`
- `[clang/include/clang/Format/Format.h:54-124]()`
- `[clang-tools-extra/clang-tidy/readability/IdentifierNamingCheck.cpp:30-51]()`
- `[clang-tools-extra/clangd/refactor/tweaks/ExtractFunction.cpp:40-157]()`
- `[clang-tools-extra/clangd/unittests/tweaks/ExtractFunctionTests.cpp:24-92]()`

---

# Page: LLVM Optimization Infrastructure

# LLVM Optimization Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/sanitize-metadata-nosanitize.c](clang/test/CodeGen/sanitize-metadata-nosanitize.c)
- [llvm/docs/LFI.md](llvm/docs/LFI.md)
- [llvm/include/llvm/Analysis/ConstraintSystem.h](llvm/include/llvm/Analysis/ConstraintSystem.h)
- [llvm/include/llvm/Analysis/LoopAccessAnalysis.h](llvm/include/llvm/Analysis/LoopAccessAnalysis.h)
- [llvm/include/llvm/Analysis/ScalarEvolution.h](llvm/include/llvm/Analysis/ScalarEvolution.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h](llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h](llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h)
- [llvm/include/llvm/Analysis/TypeMetadataUtils.h](llvm/include/llvm/Analysis/TypeMetadataUtils.h)
- [llvm/include/llvm/Analysis/VectorUtils.h](llvm/include/llvm/Analysis/VectorUtils.h)
- [llvm/include/llvm/CodeGen/Passes.h](llvm/include/llvm/CodeGen/Passes.h)
- [llvm/include/llvm/IR/MDBuilder.h](llvm/include/llvm/IR/MDBuilder.h)
- [llvm/include/llvm/IR/ProfDataUtils.h](llvm/include/llvm/IR/ProfDataUtils.h)
- [llvm/include/llvm/InitializePasses.h](llvm/include/llvm/InitializePasses.h)
- [llvm/include/llvm/Passes/MachinePassRegistry.def](llvm/include/llvm/Passes/MachinePassRegistry.def)
- [llvm/include/llvm/Passes/PassBuilder.h](llvm/include/llvm/Passes/PassBuilder.h)
- [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h](llvm/include/llvm/Transforms/IPO/LowerTypeTests.h)
- [llvm/include/llvm/Transforms/Scalar/GVN.h](llvm/include/llvm/Transforms/Scalar/GVN.h)
- [llvm/include/llvm/Transforms/Scalar/GVNHoist.h](llvm/include/llvm/Transforms/Scalar/GVNHoist.h)
- [llvm/include/llvm/Transforms/Scalar/GVNSink.h](llvm/include/llvm/Transforms/Scalar/GVNSink.h)
- [llvm/include/llvm/Transforms/Scalar/GVNValueTable.h](llvm/include/llvm/Transforms/Scalar/GVNValueTable.h)
- [llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h](llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h)
- [llvm/lib/Analysis/ConstraintSystem.cpp](llvm/lib/Analysis/ConstraintSystem.cpp)
- [llvm/lib/Analysis/LoopAccessAnalysis.cpp](llvm/lib/Analysis/LoopAccessAnalysis.cpp)
- [llvm/lib/Analysis/LoopCacheAnalysis.cpp](llvm/lib/Analysis/LoopCacheAnalysis.cpp)
- [llvm/lib/Analysis/ScalarEvolution.cpp](llvm/lib/Analysis/ScalarEvolution.cpp)
- [llvm/lib/Analysis/ScalarEvolutionDivision.cpp](llvm/lib/Analysis/ScalarEvolutionDivision.cpp)
- [llvm/lib/Analysis/VectorUtils.cpp](llvm/lib/Analysis/VectorUtils.cpp)
- [llvm/lib/CodeGen/CodeGen.cpp](llvm/lib/CodeGen/CodeGen.cpp)
- [llvm/lib/IR/CMakeLists.txt](llvm/lib/IR/CMakeLists.txt)
- [llvm/lib/IR/Function.cpp](llvm/lib/IR/Function.cpp)
- [llvm/lib/IR/IROptions.cpp](llvm/lib/IR/IROptions.cpp)
- [llvm/lib/IR/IROptions.h](llvm/lib/IR/IROptions.h)
- [llvm/lib/IR/Instruction.cpp](llvm/lib/IR/Instruction.cpp)
- [llvm/lib/IR/MDBuilder.cpp](llvm/lib/IR/MDBuilder.cpp)
- [llvm/lib/IR/ProfDataUtils.cpp](llvm/lib/IR/ProfDataUtils.cpp)
- [llvm/lib/Passes/PassBuilder.cpp](llvm/lib/Passes/PassBuilder.cpp)
- [llvm/lib/Passes/PassBuilderPipelines.cpp](llvm/lib/Passes/PassBuilderPipelines.cpp)
- [llvm/lib/Passes/PassesOptions.h](llvm/lib/Passes/PassesOptions.h)
- [llvm/lib/Passes/PassesOptions.td](llvm/lib/Passes/PassesOptions.td)
- [llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp](llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp)
- [llvm/lib/Target/X86/CMakeLists.txt](llvm/lib/Target/X86/CMakeLists.txt)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h)
- [llvm/lib/Target/X86/X86.h](llvm/lib/Target/X86/X86.h)
- [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp](llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp)
- [llvm/lib/Target/X86/X86LFIRewritePass.cpp](llvm/lib/Target/X86/X86LFIRewritePass.cpp)
- [llvm/lib/Target/X86/X86PadShortFunction.cpp](llvm/lib/Target/X86/X86PadShortFunction.cpp)
- [llvm/lib/Target/X86/X86PassRegistry.def](llvm/lib/Target/X86/X86PassRegistry.def)
- [llvm/lib/Target/X86/X86TargetMachine.cpp](llvm/lib/Target/X86/X86TargetMachine.cpp)
- [llvm/lib/Transforms/IPO/CrossDSOCFI.cpp](llvm/lib/Transforms/IPO/CrossDSOCFI.cpp)
- [llvm/lib/Transforms/IPO/FatLTOCleanup.cpp](llvm/lib/Transforms/IPO/FatLTOCleanup.cpp)
- [llvm/lib/Transforms/IPO/LowerTypeTests.cpp](llvm/lib/Transforms/IPO/LowerTypeTests.cpp)
- [llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp](llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp)
- [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp](llvm/lib/Transforms/Scalar/ConstraintElimination.cpp)
- [llvm/lib/Transforms/Scalar/GVN.cpp](llvm/lib/Transforms/Scalar/GVN.cpp)
- [llvm/lib/Transforms/Scalar/GVNSink.cpp](llvm/lib/Transforms/Scalar/GVNSink.cpp)
- [llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp](llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp)
- [llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp](llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp)
- [llvm/lib/Transforms/Utils/FunctionComparator.cpp](llvm/lib/Transforms/Utils/FunctionComparator.cpp)
- [llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp](llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp)
- [llvm/lib/Transforms/Utils/SimplifyCFG.cpp](llvm/lib/Transforms/Utils/SimplifyCFG.cpp)
- [llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll](llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll](llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll](llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll](llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll)
- [llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll](llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll](llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll](llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll](llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll)
- [llvm/test/Analysis/ScalarEvolution/nsw.ll](llvm/test/Analysis/ScalarEvolution/nsw.ll)
- [llvm/test/Analysis/ScalarEvolution/ranges.ll](llvm/test/Analysis/ScalarEvolution/ranges.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll](llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll](llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count13.ll](llvm/test/Analysis/ScalarEvolution/trip-count13.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll](llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll)
- [llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll](llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll)
- [llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll](llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll)
- [llvm/test/CodeGen/X86/lfi-align-sjlj.ll](llvm/test/CodeGen/X86/lfi-align-sjlj.ll)
- [llvm/test/CodeGen/X86/lfi-align.ll](llvm/test/CodeGen/X86/lfi-align.ll)
- [llvm/test/CodeGen/X86/llc-pipeline-npm.ll](llvm/test/CodeGen/X86/llc-pipeline-npm.ll)
- [llvm/test/MC/X86/LFI/control-flow-errors.s](llvm/test/MC/X86/LFI/control-flow-errors.s)
- [llvm/test/Other/new-pm-defaults.ll](llvm/test/Other/new-pm-defaults.ll)
- [llvm/test/Other/new-pm-lto-defaults.ll](llvm/test/Other/new-pm-lto-defaults.ll)
- [llvm/test/Other/opt-pipeline-attributor-enable.ll](llvm/test/Other/opt-pipeline-attributor-enable.ll)
- [llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll](llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll)
- [llvm/test/Transforms/ConstraintElimination/abs.ll](llvm/test/Transforms/ConstraintElimination/abs.ll)
- [llvm/test/Transforms/ConstraintElimination/add-nsw.ll](llvm/test/Transforms/ConstraintElimination/add-nsw.ll)
- [llvm/test/Transforms/ConstraintElimination/and-implied-by-operands.ll](llvm/test/Transforms/ConstraintElimination/and-implied-by-operands.ll)
- [llvm/test/Transforms/ConstraintElimination/cond-used-in-phi.ll](llvm/test/Transforms/ConstraintElimination/cond-used-in-phi.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-at-use.ll](llvm/test/Transforms/ConstraintElimination/decompose-at-use.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-signed-preconditions.ll](llvm/test/Transforms/ConstraintElimination/decompose-signed-preconditions.ll)
- [llvm/test/Transforms/ConstraintElimination/decompose-unsigned-preconditions.ll](llvm/test/Transforms/ConstraintElimination/decompose-unsigned-preconditions.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic-add.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic-add.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic-different-types.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic-different-types.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-arithmetic.ll](llvm/test/Transforms/ConstraintElimination/gep-arithmetic.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-chains.ll](llvm/test/Transforms/ConstraintElimination/gep-chains.ll)
- [llvm/test/Transforms/ConstraintElimination/gep-sub.ll](llvm/test/Transforms/ConstraintElimination/gep-sub.ll)
- [llvm/test/Transforms/ConstraintElimination/geps-i32-pointer-indexes.ll](llvm/test/Transforms/ConstraintElimination/geps-i32-pointer-indexes.ll)
- [llvm/test/Transforms/ConstraintElimination/geps-unsigned-predicates.ll](llvm/test/Transforms/ConstraintElimination/geps-unsigned-predicates.ll)
- [llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll](llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-latch-counted.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-latch-counted.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-postinc.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit-postinc.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit.ll](llvm/test/Transforms/ConstraintElimination/induction-condition-in-loop-exit.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-exit-condition-or-and.ll](llvm/test/Transforms/ConstraintElimination/induction-exit-condition-or-and.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-nowrap-from-scev-not-ir.ll](llvm/test/Transforms/ConstraintElimination/induction-nowrap-from-scev-not-ir.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-phi-compare-header-bound.ll](llvm/test/Transforms/ConstraintElimination/induction-phi-compare-header-bound.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-relational-predicate-latch.ll](llvm/test/Transforms/ConstraintElimination/induction-relational-predicate-latch.ll)
- [llvm/test/Transforms/ConstraintElimination/induction-symbolic-start-postinc.ll](llvm/test/Transforms/ConstraintElimination/induction-symbolic-start-postinc.ll)
- [llvm/test/Transforms/ConstraintElimination/large-constant-ints.ll](llvm/test/Transforms/ConstraintElimination/large-constant-ints.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-base.ll](llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-base.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-pointer-cmps.ll](llvm/test/Transforms/ConstraintElimination/loops-bottom-tested-pointer-cmps.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-header-tested-base.ll](llvm/test/Transforms/ConstraintElimination/loops-header-tested-base.ll)
- [llvm/test/Transforms/ConstraintElimination/loops-header-tested-pointer-cmps.ll](llvm/test/Transforms/ConstraintElimination/loops-header-tested-pointer-cmps.ll)
- [llvm/test/Transforms/ConstraintElimination/loops.ll](llvm/test/Transforms/ConstraintElimination/loops.ll)
- [llvm/test/Transforms/ConstraintElimination/materialize-flags.ll](llvm/test/Transforms/ConstraintElimination/materialize-flags.ll)
- [llvm/test/Transforms/ConstraintElimination/max-row-limit.ll](llvm/test/Transforms/ConstraintElimination/max-row-limit.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-cfg.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-cfg.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-decrement.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-decrement.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-wrapping.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis-wrapping.ll)
- [llvm/test/Transforms/ConstraintElimination/monotonic-int-phis.ll](llvm/test/Transforms/ConstraintElimination/monotonic-int-phis.ll)
- [llvm/test/Transforms/ConstraintElimination/or-disjoint.ll](llvm/test/Transforms/ConstraintElimination/or-disjoint.ll)
- [llvm/test/Transforms/ConstraintElimination/or.ll](llvm/test/Transforms/ConstraintElimination/or.ll)
- [llvm/test/Transforms/ConstraintElimination/pr70510.ll](llvm/test/Transforms/ConstraintElimination/pr70510.ll)
- [llvm/test/Transforms/ConstraintElimination/shl.ll](llvm/test/Transforms/ConstraintElimination/shl.ll)
- [llvm/test/Transforms/ConstraintElimination/transfer-signed-facts-to-unsigned-is-known-non-negative.ll](llvm/test/Transforms/ConstraintElimination/transfer-signed-facts-to-unsigned-is-known-non-negative.ll)
- [llvm/test/Transforms/ConstraintElimination/wrapping-math.ll](llvm/test/Transforms/ConstraintElimination/wrapping-math.ll)
- [llvm/test/Transforms/CrossDSOCFI/basic.ll](llvm/test/Transforms/CrossDSOCFI/basic.ll)
- [llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll](llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll)
- [llvm/test/Transforms/FunctionAttrs/atomic.ll](llvm/test/Transforms/FunctionAttrs/atomic.ll)
- [llvm/test/Transforms/FunctionAttrs/nosync.ll](llvm/test/Transforms/FunctionAttrs/nosync.ll)
- [llvm/test/Transforms/GVN/PRE/pre-aliasning-path.ll](llvm/test/Transforms/GVN/PRE/pre-aliasning-path.ll)
- [llvm/test/Transforms/GVN/PRE/pre-loop-load.ll](llvm/test/Transforms/GVN/PRE/pre-loop-load.ll)
- [llvm/test/Transforms/GVN/condprop.ll](llvm/test/Transforms/GVN/condprop.ll)
- [llvm/test/Transforms/GVN/icmp-samesign.ll](llvm/test/Transforms/GVN/icmp-samesign.ll)
- [llvm/test/Transforms/GVN/inverse-cmp.ll](llvm/test/Transforms/GVN/inverse-cmp.ll)
- [llvm/test/Transforms/GVN/masked-load-store-no-mem-dep.ll](llvm/test/Transforms/GVN/masked-load-store-no-mem-dep.ll)
- [llvm/test/Transforms/GVN/masked-load-store.ll](llvm/test/Transforms/GVN/masked-load-store.ll)
- [llvm/test/Transforms/GVN/nonescaping.ll](llvm/test/Transforms/GVN/nonescaping.ll)
- [llvm/test/Transforms/GVN/rle-clobbering-store.ll](llvm/test/Transforms/GVN/rle-clobbering-store.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll](llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll](llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll)
- [llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll](llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll)
- [llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll](llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll)
- [llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll](llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll)
- [llvm/test/Transforms/InstCombine/phi.ll](llvm/test/Transforms/InstCombine/phi.ll)
- [llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll](llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll)
- [llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll](llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll)
- [llvm/test/Transforms/LoopSimplify/profile-info.ll](llvm/test/Transforms/LoopSimplify/profile-info.ll)
- [llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll](llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll)
- [llvm/test/Transforms/LoopStrengthReduce/pr226063.ll](llvm/test/Transforms/LoopStrengthReduce/pr226063.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll](llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll)
- [llvm/test/Transforms/LoopVectorize/intrinsic.ll](llvm/test/Transforms/LoopVectorize/intrinsic.ll)
- [llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll](llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll](llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll)
- [llvm/test/Transforms/LowerTypeTests/promoted-internal.ll](llvm/test/Transforms/LowerTypeTests/promoted-internal.ll)
- [llvm/test/Transforms/MergeFunc/atomic-align.ll](llvm/test/Transforms/MergeFunc/atomic-align.ll)
- [llvm/test/Transforms/MergeFunc/call-function-type.ll](llvm/test/Transforms/MergeFunc/call-function-type.ll)
- [llvm/test/Transforms/MergeFunc/landingpad-cleanup.ll](llvm/test/Transforms/MergeFunc/landingpad-cleanup.ll)
- [llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll](llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll](llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/pr38280.ll](llvm/test/Transforms/PhaseOrdering/X86/pr38280.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/ptrtoaddr-ptrtoint.ll](llvm/test/Transforms/PhaseOrdering/X86/ptrtoaddr-ptrtoint.ll)
- [llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll](llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll)
- [llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll](llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll)
- [llvm/test/Transforms/PhaseOrdering/runtime-check-removal.ll](llvm/test/Transforms/PhaseOrdering/runtime-check-removal.ll)
- [llvm/test/Transforms/SimplifyCFG/X86/hoist-loads-stores-with-cf.ll](llvm/test/Transforms/SimplifyCFG/X86/hoist-loads-stores-with-cf.ll)
- [llvm/test/Transforms/SimplifyCFG/X86/switch-to-lookup-masked-profile.ll](llvm/test/Transforms/SimplifyCFG/X86/switch-to-lookup-masked-profile.ll)
- [llvm/test/Transforms/SimplifyCFG/common-dest-fold-profile.ll](llvm/test/Transforms/SimplifyCFG/common-dest-fold-profile.ll)
- [llvm/test/Transforms/SimplifyCFG/duplicate-landingpad.ll](llvm/test/Transforms/SimplifyCFG/duplicate-landingpad.ll)
- [llvm/test/Transforms/SimplifyCFG/hoist-cb-diff-attrs.ll](llvm/test/Transforms/SimplifyCFG/hoist-cb-diff-attrs.ll)
- [llvm/test/Transforms/SimplifyCFG/preserve-branchweights-switch-create.ll](llvm/test/Transforms/SimplifyCFG/preserve-branchweights-switch-create.ll)
- [llvm/test/Transforms/SimplifyCFG/profile-regression.ll](llvm/test/Transforms/SimplifyCFG/profile-regression.ll)
- [llvm/test/Transforms/SimplifyCFG/speculate-store-metadata.ll](llvm/test/Transforms/SimplifyCFG/speculate-store-metadata.ll)
- [llvm/test/Transforms/SimplifyCFG/switch-select-remap.ll](llvm/test/Transforms/SimplifyCFG/switch-select-remap.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected)
- [llvm/unittests/Analysis/ConstraintSystemTest.cpp](llvm/unittests/Analysis/ConstraintSystemTest.cpp)
- [llvm/unittests/Analysis/ScalarEvolutionTest.cpp](llvm/unittests/Analysis/ScalarEvolutionTest.cpp)
- [llvm/unittests/Transforms/IPO/LowerTypeTests.cpp](llvm/unittests/Transforms/IPO/LowerTypeTests.cpp)
- [llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn)
- [polly/lib/Support/SCEVAffinator.cpp](polly/lib/Support/SCEVAffinator.cpp)

</details>



## Purpose and Scope

The LLVM optimization infrastructure provides a modular and extensible framework for applying a wide range of transformations to LLVM IR at different granularities, such as modules, functions, and loops. This page offers a high-level overview of:

- The pass manager hierarchy that orchestrates pass execution efficiently.
- Core analysis infrastructure that forms the foundation for many optimizations, including alias analysis, scalar evolution, dominator trees, loop/cycle information, and dependence analysis.
- Key transformation passes such as Global Value Numbering (GVN), SimplifyCFG, ConstraintElimination, and loop idiom recognition.
- Links and pointers to detailed child pages covering vectorization, instruction combining, and loop transformations.

This parent page serves as an entry point to understanding how LLVM structures optimization passes, and provides links to specialized child pages for deeper technical details:

- [Loop Vectorization and VPlan](#3.1) — For details on vectorization, see [Loop Vectorization and VPlan](#3.1).
- [InstCombine and Demanded Analysis](#3.2) — For details on instruction combining and demanded analysis, see [InstCombine and Demanded Analysis](#3.2).
- [Loop Transforms, Unrolling, and TargetTransformInfo](#3.3) — For details on loop transformations and target-specific cost modeling, see [Loop Transforms, Unrolling, and TargetTransformInfo](#3.3).

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:1-15](), [llvm/lib/Analysis/ScalarEvolution.cpp:9-17]()

---

## Pass Manager Infrastructure

LLVM implements a hierarchical pass manager system designed to execute optimization and analysis passes efficiently and in a well-structured manner. The pass managers handle dependency tracking, caching of analyses, and enforce execution order based on IR granularity.

### Pass Manager Hierarchy

Pass managers operate at different IR units, coordinating passes that work on these units:

| Pass Manager             | IR Scope       | Primary Use Cases                                   |
|-------------------------|----------------|---------------------------------------------------|
| `ModulePassManager`      | Whole Module   | Module-wide optimizations, IPO passes, inlining   |
| `CGSCCPassManager`       | Call Graph SCC | Interprocedural passes such as devirtualization    |
| `FunctionPassManager`    | Single Function| Most scalar and local function optimizations       |
| `LoopPassManager`        | Loop Nests    | Loop-specific optimizations (vectorization, LICM, unrolling) |

The `PassBuilder` (`llvm/lib/Passes/PassBuilderPipelines.cpp`) is the central class configuring these hierarchies into pipelines. It builds canonical pass pipelines that reflect LLVM’s optimization levels and strategies (`-O1`, `-O2`, `-O3`, or custom pipelines).

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:1-42]()

---

## Analysis Infrastructure

LLVM relies heavily on a suite of core analyses that are prerequisites for most optimizations. These analyses expose semantic properties of the code, facilitating transformations without breaking correctness.

### Core Analysis Components

| Analysis Framework       | Description                                                                    | Key Class / Code Entity                                       |
|-------------------------|--------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Alias Analysis (AA)** | Determines if two memory references may alias, enabling memory-related opt.     | `AAManager` ([llvm/lib/Passes/PassBuilderPipelines.cpp:19-28]()) |
| **Scalar Evolution (SCEV)** | Models scalar expressions, particularly loop induction variables and trip counts. | `ScalarEvolution` ([llvm/lib/Analysis/ScalarEvolution.cpp:9-17](), [llvm/include/llvm/Analysis/ScalarEvolution.h:60-65]()) |
| **Dominator Tree (DT)** | Computes dominance relations in CFG to assist SSA construction and optimizations. | `DominatorTree` ([llvm/lib/Analysis/ScalarEvolution.cpp:92-94]()) |
| **Loop / Cycle Info**    | Detects loop nests and irreducible cycles essential for loop optimizations.     | `LoopInfo` / `CycleInfo` ([llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:21-25]()) |
| **Loop Access Analysis** | Analyzes memory dependence and runtime access conditions for loop vectorization. | `LoopAccessAnalysis` ([llvm/lib/Analysis/LoopAccessAnalysis.cpp:1-15]()) |

#### Scalar Evolution (`ScalarEvolution`)

Scalar Evolution analyzes how scalar values, mainly induction variables, evolve across loop iterations. It represents expressions as trees of `SCEV` nodes, including polynomial recurrences (`SCEVAddRecExpr`).

This analysis makes it possible to compute:
- Loop trip counts and backedge taken counts.
- Affine and non-affine scalar recurrences.
- No-wrap flags (`nuw`, `nsw`, `nw`) (`[llvm/include/llvm/Analysis/ScalarEvolution.h:73-120]()`).

Sources: [llvm/lib/Analysis/ScalarEvolution.cpp:1-33](), [llvm/include/llvm/Analysis/ScalarEvolution.h:60-120]()

---

## Key Transformation Passes

LLVM implements numerous transformation passes that leverage the analysis infrastructure to optimize IR effectively. Below are several foundational passes.

### Global Value Numbering (`GVN`)

`GVN` eliminates redundant computations and loads by recognizing equivalent values throughout the program. It performs global value numbering combined with simple dead load elimination and supports partial redundancy elimination (PRE) for scalars and loads. It maintains value tables and leader maps (`GVNLeaderMap`) to track equivalences across basic blocks (`[llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Scalar/GVN.cpp:158-182]()`).

Sources: [llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Scalar/GVN.cpp:158-182]()

---

### SimplifyCFG (`SimplifyCFGPass`)

`SimplifyCFG` performs peephole optimizations on the control flow graph (CFG). Its tasks include:
- Removing unreachable or duplicate basic blocks.
- Folding phi nodes and converting conditional branches into select instructions.
- Speculating cheap instructions to eliminate branches (`[llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-50]()`).
- Hoisting common instructions and sinking common trailing instructions.

Sources: [llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-50]()

---

### Constraint Elimination (`ConstraintEliminationPass`)

The `ConstraintElimination` pass simplifies conditional instructions by using symbolic constraints from dominating branch conditions and assumes. It collects inequality constraints using `ConstraintSystem` (`[llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:20-25]()`) and evaluates them to prove conditions always true or false, thereby eliminating redundant conditions.

Sources: [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:1-30]()

---

### Loop Idiom Recognition (`LoopIdiomRecognize`)

`LoopIdiomRecognize` detects common loop idioms like zeroing loops, bit-manipulation patterns, and `memcpy`/`memset` constructs, replacing them with efficient intrinsics or runtime library calls.

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:115-120]()

---

## Child Pages and Specialized Topics

For detailed exploration of the following important LLVM optimization subsystems, please see their dedicated child pages:

- **[Loop Vectorization and VPlan](#3.1)** — Covers the VPlan-based loop vectorization infrastructure, recipes, SLP vectorization, and loop access dependence analysis.
- **[InstCombine and Demanded Analysis](#3.2)** — Documents instruction combining, worklist algorithms, demanded bits/FP class analysis, and KnownBits propagation.
- **[Loop Transforms, Unrolling, and TargetTransformInfo](#3.3)** — Describes loop unrolling, LICM, loop fusion, loop rotation, and TargetTransformInfo cost modeling.

Sources: [llvm/lib/Passes/PassBuilderPipelines.cpp:35-45]()

---

## Bridge: Analysis Infrastructure to Code Entities

### Analysis Infrastructure Code Mapping

Title: "Analysis Infrastructure Mapping to Code Entities"

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        IndVar["Scalar Evolution"]
        MemAccess["Loop Memory Access"]
        Dominance["CFG Dominance"]
        LoopNest["Loop Hierarchy"]
    end

    subgraph "Code Entity Space"
        SCEV_C["class ScalarEvolution\nllvm/lib/Analysis/ScalarEvolution.cpp"]
        LAA_C["class LoopAccessAnalysis\nllvm/lib/Analysis/LoopAccessAnalysis.cpp"]
        DT_C["class DominatorTree\nllvm/include/llvm/IR/Dominators.h"]
        LI_C["class LoopInfo\nllvm/include/llvm/Analysis/LoopInfo.h"]
    end

    IndVar --> SCEV_C
    MemAccess --> LAA_C
    Dominance --> DT_C
    LoopNest --> LI_C
```

Sources: [llvm/lib/Analysis/ScalarEvolution.cpp:9-17](), [llvm/lib/Analysis/LoopAccessAnalysis.cpp:1-15]()

---

### Transformation Passes Code Mapping

Title: "Transformation Passes Mapping to Source Files"

```mermaid
graph TD
    subgraph "Optimization Passes"
        GVNOpt["Global Value Numbering"]
        CFGOpt["CFG Simplification"]
        ConstraintOpt["Constraint Elimination"]
        LoopIdiotOpt["Loop Idiom Recognition"]
    end

    subgraph "Implementation Files"
        GVN_CP["llvm/lib/Transforms/Scalar/GVN.cpp"]
        CFG_CP["llvm/lib/Transforms/Utils/SimplifyCFG.cpp"]
        Constraint_CP["llvm/lib/Transforms/Scalar/ConstraintElimination.cpp"]
        PassBuilder_CP["llvm/lib/Passes/PassBuilderPipelines.cpp"]
    end

    GVNOpt --> GVN_CP
    CFGOpt --> CFG_CP
    ConstraintOpt --> Constraint_CP
    LoopIdiotOpt --> PassBuilder_CP
```

Sources: [llvm/lib/Transforms/Scalar/GVN.cpp:1-15](), [llvm/lib/Transforms/Utils/SimplifyCFG.cpp:1-15](), [llvm/lib/Transforms/Scalar/ConstraintElimination.cpp:1-20](), [llvm/lib/Passes/PassBuilderPipelines.cpp:110-125]()

---

# Summary

LLVM's Optimization Infrastructure builds on a robust pass manager hierarchy and a rich analysis framework. Core analyses such as `ScalarEvolution`, `DominatorTree`, and `AliasAnalysis` enable complex transformations. Foundational passes like `GVN` and `SimplifyCFG` clean and optimize the IR’s scalar code and control flow, while constraint elimination and idiom recognition address specialized canonicalization opportunities.

This parent page sketches the landscape and how its pieces fit together, while child pages dive deeply into loop vectorization, instruction combining, and loop transformation passes.

---

# Page: Loop Vectorization and VPlan

# Loop Vectorization and VPlan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/Analysis/IVDescriptors.h](llvm/include/llvm/Analysis/IVDescriptors.h)
- [llvm/include/llvm/Analysis/LoopInfo.h](llvm/include/llvm/Analysis/LoopInfo.h)
- [llvm/include/llvm/Transforms/Vectorize/LoopVectorizationLegality.h](llvm/include/llvm/Transforms/Vectorize/LoopVectorizationLegality.h)
- [llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h](llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h)
- [llvm/include/llvm/Transforms/Vectorize/SLPVectorizer.h](llvm/include/llvm/Transforms/Vectorize/SLPVectorizer.h)
- [llvm/lib/Analysis/IVDescriptors.cpp](llvm/lib/Analysis/IVDescriptors.cpp)
- [llvm/lib/Analysis/LoopInfo.cpp](llvm/lib/Analysis/LoopInfo.cpp)
- [llvm/lib/Analysis/MemorySSAUpdater.cpp](llvm/lib/Analysis/MemorySSAUpdater.cpp)
- [llvm/lib/Transforms/Scalar/IndVarSimplify.cpp](llvm/lib/Transforms/Scalar/IndVarSimplify.cpp)
- [llvm/lib/Transforms/Scalar/LoopDeletion.cpp](llvm/lib/Transforms/Scalar/LoopDeletion.cpp)
- [llvm/lib/Transforms/Vectorize/CMakeLists.txt](llvm/lib/Transforms/Vectorize/CMakeLists.txt)
- [llvm/lib/Transforms/Vectorize/LoopVectorizationLegality.cpp](llvm/lib/Transforms/Vectorize/LoopVectorizationLegality.cpp)
- [llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.cpp](llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.cpp)
- [llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h](llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h)
- [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp](llvm/lib/Transforms/Vectorize/LoopVectorize.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCompatibilityAnalysis.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCompatibilityAnalysis.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCompatibilityAnalysis.h](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCompatibilityAnalysis.h)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCostAnalysis.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCostAnalysis.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCostAnalysis.h](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPCostAnalysis.h)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPMemoryUtils.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPMemoryUtils.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPMemoryUtils.h](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPMemoryUtils.h)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPTypeUtils.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPTypeUtils.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPTypeUtils.h](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPTypeUtils.h)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.cpp](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.cpp)
- [llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.h](llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.h)
- [llvm/lib/Transforms/Vectorize/VPlan.cpp](llvm/lib/Transforms/Vectorize/VPlan.cpp)
- [llvm/lib/Transforms/Vectorize/VPlan.h](llvm/lib/Transforms/Vectorize/VPlan.h)
- [llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp](llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp](llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanHelpers.h](llvm/lib/Transforms/Vectorize/VPlanHelpers.h)
- [llvm/lib/Transforms/Vectorize/VPlanLowering.cpp](llvm/lib/Transforms/Vectorize/VPlanLowering.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp](llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp](llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.h](llvm/lib/Transforms/Vectorize/VPlanTransforms.h)
- [llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp](llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp](llvm/lib/Transforms/Vectorize/VPlanUtils.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.h](llvm/lib/Transforms/Vectorize/VPlanUtils.h)
- [llvm/lib/Transforms/Vectorize/VPlanValue.h](llvm/lib/Transforms/Vectorize/VPlanValue.h)
- [llvm/lib/Transforms/Vectorize/VectorizeOptions.td](llvm/lib/Transforms/Vectorize/VectorizeOptions.td)
- [llvm/test/Analysis/CostModel/AArch64/histograms.ll](llvm/test/Analysis/CostModel/AArch64/histograms.ll)
- [llvm/test/Analysis/ScalarEvolution/finite-loop-droppable.ll](llvm/test/Analysis/ScalarEvolution/finite-loop-droppable.ll)
- [llvm/test/Transforms/IndVarSimplify/floating-point-iv.ll](llvm/test/Transforms/IndVarSimplify/floating-point-iv.ll)
- [llvm/test/Transforms/IndVarSimplify/skip-predication-infinite-subloop.ll](llvm/test/Transforms/IndVarSimplify/skip-predication-infinite-subloop.ll)
- [llvm/test/Transforms/LoopDeletion/loop-nest-finite.ll](llvm/test/Transforms/LoopDeletion/loop-nest-finite.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll](llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/early-exit-partial-reductions.ll](llvm/test/Transforms/LoopVectorize/AArch64/early-exit-partial-reductions.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/gather-do-not-vectorize-addressing.ll](llvm/test/Transforms/LoopVectorize/AArch64/gather-do-not-vectorize-addressing.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/interleave-for-latency.ll](llvm/test/Transforms/LoopVectorize/AArch64/interleave-for-latency.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll](llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/sve2-histcnt.ll](llvm/test/Transforms/LoopVectorize/AArch64/sve2-histcnt.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/AArch64/sve2-histcnt-vplan.ll](llvm/test/Transforms/LoopVectorize/VPlan/AArch64/sve2-histcnt-vplan.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll](llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll](llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll](llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll](llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll](llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll)
- [llvm/test/Transforms/LoopVectorize/X86/vectorization-remarks-missed.ll](llvm/test/Transforms/LoopVectorize/X86/vectorization-remarks-missed.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll](llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask.ll](llvm/test/Transforms/LoopVectorize/alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/create-induction-resume.ll](llvm/test/Transforms/LoopVectorize/create-induction-resume.ll)
- [llvm/test/Transforms/LoopVectorize/early-exit-reductions-live-out.ll](llvm/test/Transforms/LoopVectorize/early-exit-reductions-live-out.ll)
- [llvm/test/Transforms/LoopVectorize/early-exit-reductions-ordered.ll](llvm/test/Transforms/LoopVectorize/early-exit-reductions-ordered.ll)
- [llvm/test/Transforms/LoopVectorize/early-exit-reductions-phi-live-out.ll](llvm/test/Transforms/LoopVectorize/early-exit-reductions-phi-live-out.ll)
- [llvm/test/Transforms/LoopVectorize/early_exit_legality.ll](llvm/test/Transforms/LoopVectorize/early_exit_legality.ll)
- [llvm/test/Transforms/LoopVectorize/early_exit_store_legality.ll](llvm/test/Transforms/LoopVectorize/early_exit_store_legality.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll](llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll)
- [llvm/test/Transforms/LoopVectorize/find-iv-sunk-expr-epilogue.ll](llvm/test/Transforms/LoopVectorize/find-iv-sunk-expr-epilogue.ll)
- [llvm/test/Transforms/LoopVectorize/first-order-recurrence-invariant-backedge.ll](llvm/test/Transforms/LoopVectorize/first-order-recurrence-invariant-backedge.ll)
- [llvm/test/Transforms/LoopVectorize/first-order-recurrence.ll](llvm/test/Transforms/LoopVectorize/first-order-recurrence.ll)
- [llvm/test/Transforms/LoopVectorize/histograms.ll](llvm/test/Transforms/LoopVectorize/histograms.ll)
- [llvm/test/Transforms/LoopVectorize/multiple-early-exits.ll](llvm/test/Transforms/LoopVectorize/multiple-early-exits.ll)
- [llvm/test/Transforms/LoopVectorize/outer-loop-legality-remarks.ll](llvm/test/Transforms/LoopVectorize/outer-loop-legality-remarks.ll)
- [llvm/test/Transforms/LoopVectorize/outer-loop-unvectorizable-types.ll](llvm/test/Transforms/LoopVectorize/outer-loop-unvectorizable-types.ll)
- [llvm/test/Transforms/LoopVectorize/pragma-disable-with-scalable-always.ll](llvm/test/Transforms/LoopVectorize/pragma-disable-with-scalable-always.ll)
- [llvm/test/Transforms/LoopVectorize/pragma-disable-with-scalable-prefer.ll](llvm/test/Transforms/LoopVectorize/pragma-disable-with-scalable-prefer.ll)
- [llvm/test/Transforms/LoopVectorize/pragma-fixed-width-with-scalable-always.ll](llvm/test/Transforms/LoopVectorize/pragma-fixed-width-with-scalable-always.ll)
- [llvm/test/Transforms/LoopVectorize/pragma-scalable-width-with-scalable-off.ll](llvm/test/Transforms/LoopVectorize/pragma-scalable-width-with-scalable-off.ll)
- [llvm/test/Transforms/LoopVectorize/predicated-inductions-vs-first-order-recurrences.ll](llvm/test/Transforms/LoopVectorize/predicated-inductions-vs-first-order-recurrences.ll)
- [llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll](llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll)
- [llvm/test/Transforms/LoopVectorize/swifterror.ll](llvm/test/Transforms/LoopVectorize/swifterror.ll)
- [llvm/test/Transforms/PhaseOrdering/AArch64/reassociate-fma-pairs.ll](llvm/test/Transforms/PhaseOrdering/AArch64/reassociate-fma-pairs.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/InstructionsState-is-invalid-0.ll](llvm/test/Transforms/SLPVectorizer/AArch64/InstructionsState-is-invalid-0.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/extracts-folded-into-fmul-users-no-credit.ll](llvm/test/Transforms/SLPVectorizer/AArch64/extracts-folded-into-fmul-users-no-credit.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/fadd-with-gathered-fmul-operands.ll](llvm/test/Transforms/SLPVectorizer/AArch64/fadd-with-gathered-fmul-operands.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/fma-candidates-after-store-chains.ll](llvm/test/Transforms/SLPVectorizer/AArch64/fma-candidates-after-store-chains.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/fma-chain-no-alt-node-reduction.ll](llvm/test/Transforms/SLPVectorizer/AArch64/fma-chain-no-alt-node-reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/fmul-constant-lane-fmuladd-combine.ll](llvm/test/Transforms/SLPVectorizer/AArch64/fmul-constant-lane-fmuladd-combine.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/hor-fp-reduction-instcount.ll](llvm/test/Transforms/SLPVectorizer/AArch64/hor-fp-reduction-instcount.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/long-non-power-of-2.ll](llvm/test/Transforms/SLPVectorizer/AArch64/long-non-power-of-2.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/loop-accumulator-reduction.ll](llvm/test/Transforms/SLPVectorizer/AArch64/loop-accumulator-reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/loop-splat-inst-count.ll](llvm/test/Transforms/SLPVectorizer/AArch64/loop-splat-inst-count.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/reduction-root-multi-use-fma.ll](llvm/test/Transforms/SLPVectorizer/AArch64/reduction-root-multi-use-fma.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/runtime-alias-checks-scheduled-order.ll](llvm/test/Transforms/SLPVectorizer/AArch64/runtime-alias-checks-scheduled-order.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-cost.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-cost.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-drop-schedule.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-drop-schedule.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-drop.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-drop.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-keep-drop.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-keep-drop.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-loop-extracts.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-loop-extracts.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-minbw.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-minbw.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-reuse.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-reuse.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-satd.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-satd.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-store-chain.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-store-chain.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-trim-revert-cost.ll](llvm/test/Transforms/SLPVectorizer/AArch64/splat-gather-subtree-trim-revert-cost.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/trimmed-copyable-lane-schedule.ll](llvm/test/Transforms/SLPVectorizer/AArch64/trimmed-copyable-lane-schedule.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/basic-strided-loads.ll](llvm/test/Transforms/SLPVectorizer/RISCV/basic-strided-loads.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/gather-node-with-no-users.ll](llvm/test/Transforms/SLPVectorizer/RISCV/gather-node-with-no-users.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/gather-runtime-stride-with-base-lane.ll](llvm/test/Transforms/SLPVectorizer/RISCV/gather-runtime-stride-with-base-lane.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/gep-mixed-index-types.ll](llvm/test/Transforms/SLPVectorizer/RISCV/gep-mixed-index-types.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/reductions.ll](llvm/test/Transforms/SLPVectorizer/RISCV/reductions.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/revec-strided-load.ll](llvm/test/Transforms/SLPVectorizer/RISCV/revec-strided-load.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/segmented-loads-simple.ll](llvm/test/Transforms/SLPVectorizer/RISCV/segmented-loads-simple.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/strided-loads-with-external-use-ptr.ll](llvm/test/Transforms/SLPVectorizer/RISCV/strided-loads-with-external-use-ptr.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/wide-load-reduction.ll](llvm/test/Transforms/SLPVectorizer/RISCV/wide-load-reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/blended-load-vectorized-bases.ll](llvm/test/Transforms/SLPVectorizer/X86/blended-load-vectorized-bases.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/c-ray.ll](llvm/test/Transforms/SLPVectorizer/X86/c-ray.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/copyable-zext-poison-lane.ll](llvm/test/Transforms/SLPVectorizer/X86/copyable-zext-poison-lane.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/deleted-node-with-copyable-operands.ll](llvm/test/Transforms/SLPVectorizer/X86/deleted-node-with-copyable-operands.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/dependent-seeds.ll](llvm/test/Transforms/SLPVectorizer/X86/dependent-seeds.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/div-partial-store-chain.ll](llvm/test/Transforms/SLPVectorizer/X86/div-partial-store-chain.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/external-bin-op-user.ll](llvm/test/Transforms/SLPVectorizer/X86/external-bin-op-user.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/extractvalue-load-vectorized-ptr.ll](llvm/test/Transforms/SLPVectorizer/X86/extractvalue-load-vectorized-ptr.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/fma-fmuladd-mix.ll](llvm/test/Transforms/SLPVectorizer/X86/fma-fmuladd-mix.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/fmul-fused-into-scalar-fadd.ll](llvm/test/Transforms/SLPVectorizer/X86/fmul-fused-into-scalar-fadd.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/fmuladd-copyable-fastmath-flags.ll](llvm/test/Transforms/SLPVectorizer/X86/fmuladd-copyable-fastmath-flags.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/fsub-fmul-rhs-combine.ll](llvm/test/Transforms/SLPVectorizer/X86/fsub-fmul-rhs-combine.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/gather-extracts-different-vector-sizes.ll](llvm/test/Transforms/SLPVectorizer/X86/gather-extracts-different-vector-sizes.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/horizontal-fadd-with-sub.ll](llvm/test/Transforms/SLPVectorizer/X86/horizontal-fadd-with-sub.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/interchangeable-cmp-predicates.ll](llvm/test/Transforms/SLPVectorizer/X86/interchangeable-cmp-predicates.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/load-poison-lane-vectorized-ptr.ll](llvm/test/Transforms/SLPVectorizer/X86/load-poison-lane-vectorized-ptr.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/loop-accumulator-no-reassoc.ll](llvm/test/Transforms/SLPVectorizer/X86/loop-accumulator-no-reassoc.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/minmax-copyables-identity-narrow.ll](llvm/test/Transforms/SLPVectorizer/X86/minmax-copyables-identity-narrow.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/phi-list-budget.ll](llvm/test/Transforms/SLPVectorizer/X86/phi-list-budget.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/reassoc-flattened-copyable-operand.ll](llvm/test/Transforms/SLPVectorizer/X86/reassoc-flattened-copyable-operand.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/reduction-width-budget.ll](llvm/test/Transforms/SLPVectorizer/X86/reduction-width-budget.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/split-node-throttled.ll](llvm/test/Transforms/SLPVectorizer/X86/split-node-throttled.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/trim-root-with-combined-node.ll](llvm/test/Transforms/SLPVectorizer/X86/trim-root-with-combined-node.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/vect_copyable_in_binops.ll](llvm/test/Transforms/SLPVectorizer/X86/vect_copyable_in_binops.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/vectorize-pair-path.ll](llvm/test/Transforms/SLPVectorizer/X86/vectorize-pair-path.ll)
- [llvm/test/Transforms/SLPVectorizer/crash_exceed_scheduling.ll](llvm/test/Transforms/SLPVectorizer/crash_exceed_scheduling.ll)
- [llvm/test/Transforms/SLPVectorizer/revec.ll](llvm/test/Transforms/SLPVectorizer/revec.ll)
- [llvm/unittests/Analysis/IVDescriptorsTest.cpp](llvm/unittests/Analysis/IVDescriptorsTest.cpp)
- [llvm/utils/gn/secondary/llvm/lib/Transforms/Vectorize/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/Transforms/Vectorize/BUILD.gn)

</details>



This page documents the VPlan-based loop vectorization system in LLVM. It covers VPlan construction, recipe types (widen, reduction, replicate), the transformation pipeline (header phi creation, loop regions, optimization, unrolling), cost modeling, and execution. Additionally, it discusses SLP vectorization (BoUpSLP), the VectorCombine pass, and dependence checking using LoopAccessAnalysis.

Sources: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:1-54`](), [`llvm/lib/Transforms/Vectorize/VPlan.h:1-193`]()

## Overview

Loop vectorization is an optimization that transforms scalar loops into equivalent loops that execute multiple iterations concurrently using SIMD instructions. LLVM implements loop vectorization via the Loop Vectorizer pass (`LoopVectorizePass`), which produces vectorized LLVM IR for target-independent SIMD execution.

The vectorization process leverages the VPlan infrastructure, a hierarchical control-flow graph specifically designed to represent and manipulate vectorization plans for loops. The pipeline comprises three main phases:

1. **Analysis Phase**  
   Legality checks are performed using `LoopVectorizationLegality` and data dependence analysis via `LoopAccessAnalysis` to ensure safe vectorization.  
   [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:20-21`](), [`llvm/lib/Transforms/Vectorize/LoopVectorizationLegality.cpp:1-36`]()

2. **Planning Phase**  
   The `LoopVectorizationPlanner` builds and refines one or more VPlans representing candidate vectorizations, guided by cost estimates from the `LoopVectorizationCostModel`. It chooses an optimal vector factor (`VF`) and unroll factor (`UF`) if vectorization is profitable.  
   [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:24-27`](), [`llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h:11-173`]()

3. **Execution Phase**  
   The selected VPlan is executed by the `InnerLoopVectorizer`, which generates the widened LLVM-IR corresponding to the vectorized loop.  
   [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:22-23`]()

Sources: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:1-54`](), [`llvm/lib/Transforms/Vectorize/VPlan.h:1-193`](), [`llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h:1-173`]()

---

## LoopAccessAnalysis Dependence Checking

Before vectorization, `LoopAccessAnalysis` (LAA) examines memory accesses inside the loop to detect potential data hazards such as WAR, RAW, and WAW dependencies. It also supports runtime alias checks to validate safe vectorization dynamically.

Key components:
- **PredicatedScalarEvolution (PSE):** Captures scalar evolution expressions with associated runtime predicates to improve dependence analysis.  
- **Symbolic stride versioning:** Especially for non-constant (symbolic) strides, enables adding runtime checks for safe vectorization.  
- **Runtime memory checks:** Disambiguates pointers via runtime guards when static analysis is inconclusive but bounded by thresholds.  

Sources: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:90`]()

---

## VPlan Infrastructure Architecture

VPlan models a candidate vectorized loop as a Hierarchical Control-Flow Graph (H-CFG) tailored for vectorization. It supports nested regions and expresses various vectorization strategies before lowering to LLVM IR.

### Core Classes and Relationships

```mermaid
graph TD
    classDef codeClass font-family:monospace;

    VPlan["VPlan (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPBlockBase["VPBlockBase (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPBasicBlock["VPBasicBlock (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPRegionBlock["VPRegionBlock (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPRecipeBase["VPRecipeBase (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPSingleDefRecipe["VPSingleDefRecipe (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPValue["VPValue (llvm/lib/Transforms/Vectorize/VPlanValue.h)"]:::codeClass

    VPlan -->|"contains"| VPBlockBase
    VPBlockBase -->|"is-a"| VPBasicBlock
    VPBlockBase -->|"is-a"| VPRegionBlock
    VPBasicBlock -->|"contains"| VPRecipeBase
    VPRecipeBase -->|"is-a"| VPSingleDefRecipe
    VPSingleDefRecipe -->|"is-a"| VPValue

    subgraph LoopStructure
        Entry["VPIRBasicBlock entry"]
        VectorPH["VPBasicBlock vector.ph"]
        LoopRegion["VPRegionBlock vector.loop"]
        MiddleBlock["VPBasicBlock middle.block"]
        ScalarPH["VPBasicBlock scalar.ph"]
    end

    Entry --> VectorPH
    VectorPH --> LoopRegion
    LoopRegion --> MiddleBlock
    MiddleBlock --> ScalarPH
```

| Class               | Description                                       | Source Location                           |
|---------------------|-------------------------------------------------|-----------------------------------------|
| `VPlan`             | Container for vectorization candidate            | [`llvm/lib/Transforms/Vectorize/VPlan.h:54-80`]()                  |
| `VPBlockBase`       | Abstract base for control-flow nodes             | [`llvm/lib/Transforms/Vectorize/VPlan.h:97-193`]()                 |
| `VPBasicBlock`      | A block holding an ordered list of recipes       | [`llvm/lib/Transforms/Vectorize/VPlan.h:64-94`]()                   |
| `VPRegionBlock`     | Represents a single-entry single-exit region     | [`llvm/lib/Transforms/Vectorize/VPlan.h:69-80`]()                   |
| `VPRecipeBase`      | Instruction template within blocks                | [`llvm/lib/Transforms/Vectorize/VPlan.h:13-45`]()                   |
| `VPValue`           | Abstraction of SSA values for plan representation | [`llvm/lib/Transforms/Vectorize/VPlanValue.h:1-50`]()               |

Sources: [`llvm/lib/Transforms/Vectorize/VPlan.h:54-193`](), [`llvm/lib/Transforms/Vectorize/VPlanValue.h:1-50`]()

---

## VPlan Construction and Transformation Pipeline

The vectorization process builds an initial "plain CFG" VPlan reflecting the original loop's control flow and instructions, and then applies multiple transformations to prepare it for efficient vector code generation.

### Main Transformation Steps

```mermaid
graph TD
    classDef codeFunc font-family:monospace;

    BuildVPlan0["VPlanTransforms::buildVPlan0 (llvm/lib/Transforms/Vectorize/VPlanTransforms.h)"]:::codeFunc
    ConvertToRecipes["VPlanTransforms::tryToConvertVPInstructionsToVPRecipes (llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)"]:::codeFunc
    CreateHeaderPhis["VPlanTransforms::createHeaderPhiRecipes (llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)"]:::codeFunc
    UnrollByUF["VPlanTransforms::unrollByUF (llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp)"]:::codeFunc
    FinalPlan["Optimized VPlan ready for execution"]:::codeFunc

    BuildVPlan0 --> ConvertToRecipes
    ConvertToRecipes --> CreateHeaderPhis
    CreateHeaderPhis --> UnrollByUF
    UnrollByUF --> FinalPlan
```

1. **Plain CFG Construction:** Calls `buildVPlan0` to create an initial plan based on the loop's existing CFG and instructions (`PlainCFGBuilder` in `VPlanConstruction.cpp`).  
   [`llvm/lib/Transforms/Vectorize/VPlanTransforms.h:138-141`](), [`llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp:46-100`]()
2. **Recipe Conversion:** Generic `VPInstruction` objects are replaced by specialized recipe subclasses (e.g., `VPWidenLoadRecipe`, `VPWidenStoreRecipe`) via `tryToConvertVPInstructionsToVPRecipes`.  
   [`llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:91-157`]()
3. **Header PHI Creation:** `createHeaderPhiRecipes` replaces header phi instructions with specialized recipes modeling inductions, reductions, and recurrences (e.g., `VPWidenPHIRecipe`).  
   [`llvm/lib/Transforms/Vectorize/VPlanTransforms.h:154-160`]()
4. **Unrolling:** `unrollByUF` explicitly unrolls the plan by duplicating recipes per unroll part, adjusting operands appropriately.  
   [`llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp:1-123`]()

Sources: [`llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:91-157`](), [`llvm/lib/Transforms/Vectorize/VPlanTransforms.h:138-160`](), [`llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp:46-100`]()

---

## Recipe Types and Behavior

In VPlan, recipes encapsulate instructions or groups of instructions with vectorization semantics. Different recipes model distinct vectorization strategies.

### Key Recipe Classes

| Recipe Type                   | Role and Behavior                                                                                  | Source Location                |
|-------------------------------|--------------------------------------------------------------------------------------------------|-------------------------------|
| `VPWidenRecipe`                | Widens scalar instructions to vector equivalents.                                                | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:103`]() |
| `VPWidenMemoryRecipe`          | Base for load/store widening recipes (`VPWidenLoadRecipe`, `VPWidenStoreRecipe`).                | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:125-139`]() |
| `VPReplicateRecipe`            | Replicates scalar instructions across vector lanes when widening isn't applicable or profitable.| [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:70-72`]() |
| `VPReductionRecipe`            | Models reduction of vector elements into scalar values.                                          | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:92`]() |
| `VPWidenIntOrFpInductionRecipe`| Handles integer and floating-point induction variable incrementing in vectors.                    | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:98`]() |

### Memory and Side-Effect Queries

`VPRecipeBase` queries guide optimizations such as instruction sinking:

| Query                 | Description                                      | Source Location            |
|-----------------------|------------------------------------------------|----------------------------|
| `mayWriteToMemory()`  | True if writes memory or state (stores etc.)   | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:52-114`]() |
| `mayReadFromMemory()` | True if reads memory or state (loads etc.)     | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:116-175`]() |
| `mayHaveSideEffects()`| True for side effects including memory writes and throwing or non-returning calls | [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:177-205`]() |

Sources: [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:52-205`](), [`llvm/lib/Transforms/Vectorize/VPlan.h:55-193`]()

---

## Cost Modeling

Profitability and cost estimation use `LoopVectorizationCostModel`, which interacts with LLVM's `TargetTransformInfo` (TTI) interface.

- **InstructionCost:** Represents costs, including invalid or infinite costs, using an extensible cost type to aggregate costs safely.  
- **Reduction Preference:** `PreferInLoopReductions` flag indicates whether to vectorize inner loop carried reductions inside the loop or extract them horizontally.

Cost modeling drives selection of the vectorization factor (`VF`) and unroll factor (`UF`), balancing performance gains against code size and efficiency.

Sources: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:11-27`](), [`llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h:44-56`]()

---

## Analysis and Utilities

VPlan employs auxiliary analyses and utilities to drive transformations and optimizations:

- **VPTypeAnalysis:** Determines scalar and vector types of plan values and recipes, aiding cost models and code generation.  
- **vputils namespace helpers:**  
  - `onlyFirstLaneUsed(VPValue*)`: True if only the first vector lane of a VPValue is used by all users.  
  - `onlyScalarValuesUsed(VPValue*)`: True if all users use scalar parts rather than vector lanes of a VPValue.  
  - `getSCEVExprForVPValue(...)`: Retrieves or expands scalar evolution expressions for VPlan values for dependence and cost analysis.

Sources: [`llvm/lib/Transforms/Vectorize/VPlanAnalysis.cpp:1-152`](), [`llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:35-188`]()

---

## Execution and IR Generation

VPlan execution maps the abstract plan to concrete LLVM IR using a stateful executor:

- **VPTransformState:** Stores maps between VPlan values and LLVM IR `Value`s, and houses the IRBuilder, vector factor, and unroll factor. Tracks the current insertion point and context.  
- **VPLane:** Represents an individual lane in the SIMD instance, supporting "First" and "ScalableLast" lane kinds — useful in scalable vectorization.  

Execution proceeds by recursively traversing the VPlan H-CFG, instructing each recipe to emit code into the appropriate LLVM IR blocks for vector and scalar parts.

Sources: [`llvm/lib/Transforms/Vectorize/VPlan.cpp:86-99`](), [`llvm/lib/Transforms/Vectorize/VPlan.h:73-77`]()

---

## SLP Vectorization (BoUpSLP)

The SLP Vectorizer performs Bottom-Up Superword Level Parallelism vectorization independent of the loop vectorizer. It detects isomorphic consecutive instructions that can be folded into vector operations and transforms these trees profitably.

### Components

- **SLPCompatibilityAnalysis:** Verifies compatibility of instructions along use-def chains to form vectorizable instruction trees.  
- **SLPCostAnalysis:** Evaluates the profitability of vectorizing a tree using the TTI cost model and internal heuristics, controlled by tunables like `SLPCostThreshold`.  
- **SLPTypeUtils:** Handles type conversions, legalizations, and vector width decisions.  
- **SLPUtils:** Provides analyses and helpers for vectorization including instructions checks, shuffle analysis, and reduction detection (`SLPUtils.cpp`, `SLPUtils.h`).

### Execution Flow

1. **Seed Selection:** Finds starting roots for vectorization such as consecutive stores and reduction chains.  
2. **Tree Construction:** Grows vectorizable trees using use-def chain traversal capturing instructions to be widened together.  
3. **Profitability Check:** Using target cost models and heuristics, determines which trees are profitable to vectorize.  
4. **Vectorization:** Converts qualified instruction trees into vector instructions, producing a more compact and efficient IR.

Sources: [`llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp:1-184`](), [`llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.cpp:1-209`](), [`llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.h:1-167`]()

---

## VectorCombine

`VectorCombine` optimizes interactions between scalar and vector instructions where traditional vectorizers may not apply. It performs targeted IR transformations to simplify, fold, or rearrange partial vector operations guided by target cost models.

### Example Optimizations

- **Load + Insert Combination:** Merges a scalar load with subsequent vector insert instructions into a vector load.  
- **Scalarization:** Converts expensive vector operations back to an equivalent scalar sequence if that is cheaper on the target.  
- **Shuffle Folding:** Simplifies chains of shuffle instructions, potentially moving them past bitcasts or combining adjacent shuffles.  
- **Reduction Folding:** Folds comparisons and arithmetic connected to vector reductions for better code generation.

Sources: [`llvm/lib/Transforms/Vectorize/VectorCombine.cpp:1-161`]()

---

## Summary Diagram of System Components and Key Classes

```mermaid
graph TD
    classDef codeClass font-family:monospace;

    LV["LoopVectorizePass (llvm/lib/Transforms/Vectorize/LoopVectorize.cpp)"]:::codeClass
    LAA["LoopAccessAnalysis (llvm/lib/Analysis/LoopAccessAnalysis.cpp)"]:::codeClass
    LVP["LoopVectorizationPlanner (llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h)"]:::codeClass
    VPlan["VPlan (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass
    VPT["VPlanTransforms (llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)"]:::codeClass
    VPR["VPlanRecipes (llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp)"]:::codeClass
    VPE["VPTransformState (llvm/lib/Transforms/Vectorize/VPlan.h)"]:::codeClass

    SLP["slpvectorizer::BoUpSLP (llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp)"]:::codeClass
    SLPCA["SLPCompatibilityAnalysis (SLPVectorizer/)"]:::codeClass
    SLPCost["SLPCostAnalysis (SLPVectorizer/)"]:::codeClass
    SLPUtils["SLPUtils (llvm/lib/Transforms/Vectorize/SLPVectorizer/SLPUtils.cpp)"]:::codeClass

    VC["VectorCombine (llvm/lib/Transforms/Vectorize/VectorCombine.cpp)"]:::codeClass

    LV --> LAA
    LV --> LVP
    LVP --> VPlan
    VPlan --> VPT
    VPlan --> VPR
    VPlan --> VPE

    LV --> VC
    LV --> SLP

    SLP --> SLPCA
    SLP --> SLPCost
    SLP --> SLPUtils
```

Sources: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:1-54`](), [`llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp:1-184`](), [`llvm/lib/Transforms/Vectorize/VPlan.h:1-193`]()

---

## References

- LoopVectorize main: [`llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:1-175`]()  
- VPlan base classes: [`llvm/lib/Transforms/Vectorize/VPlan.h:1-193`]()  
- VPlan transformations: [`llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:1-157`]()  
- VPlan recipes: [`llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:1-205`]()  
- VPlan utilities: [`llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:1-188`]()  
- SLP Vectorizer main file: [`llvm/lib/Transforms/Vectorize/SLPVectorizer.cpp:1-184`]()  
- VectorCombine pass: [`llvm/lib/Transforms/Vectorize/VectorCombine.cpp:1-161`]()  
- LoopAccessAnalysis: [`llvm/lib/Analysis/LoopAccessAnalysis.cpp:1-174`]()

---

# Page: InstCombine and Demanded Analysis

# InstCombine and Demanded Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/isfpclass.c](clang/test/CodeGen/isfpclass.c)
- [clang/test/Headers/__clang_hip_math.hip](clang/test/Headers/__clang_hip_math.hip)
- [clang/test/Headers/wasm.c](clang/test/Headers/wasm.c)
- [llvm/docs/CommandGuide/llvm-profdata.md](llvm/docs/CommandGuide/llvm-profdata.md)
- [llvm/include/llvm/Analysis/ConstantFolding.h](llvm/include/llvm/Analysis/ConstantFolding.h)
- [llvm/include/llvm/Analysis/DOTGraphTraitsPass.h](llvm/include/llvm/Analysis/DOTGraphTraitsPass.h)
- [llvm/include/llvm/Analysis/InstSimplifyFolder.h](llvm/include/llvm/Analysis/InstSimplifyFolder.h)
- [llvm/include/llvm/Analysis/InstructionSimplify.h](llvm/include/llvm/Analysis/InstructionSimplify.h)
- [llvm/include/llvm/Analysis/LazyValueInfo.h](llvm/include/llvm/Analysis/LazyValueInfo.h)
- [llvm/include/llvm/Analysis/Loads.h](llvm/include/llvm/Analysis/Loads.h)
- [llvm/include/llvm/Analysis/SimplifyQuery.h](llvm/include/llvm/Analysis/SimplifyQuery.h)
- [llvm/include/llvm/Analysis/TargetFolder.h](llvm/include/llvm/Analysis/TargetFolder.h)
- [llvm/include/llvm/Analysis/ValueTracking.h](llvm/include/llvm/Analysis/ValueTracking.h)
- [llvm/include/llvm/IR/AttributeMask.h](llvm/include/llvm/IR/AttributeMask.h)
- [llvm/include/llvm/IR/ConstantFPRange.h](llvm/include/llvm/IR/ConstantFPRange.h)
- [llvm/include/llvm/IR/ConstantFolder.h](llvm/include/llvm/IR/ConstantFolder.h)
- [llvm/include/llvm/IR/IRBuilderFolder.h](llvm/include/llvm/IR/IRBuilderFolder.h)
- [llvm/include/llvm/IR/NoFolder.h](llvm/include/llvm/IR/NoFolder.h)
- [llvm/include/llvm/IR/PatternMatch.h](llvm/include/llvm/IR/PatternMatch.h)
- [llvm/include/llvm/ProfileData/SampleProf.h](llvm/include/llvm/ProfileData/SampleProf.h)
- [llvm/include/llvm/ProfileData/SampleProfWriter.h](llvm/include/llvm/ProfileData/SampleProfWriter.h)
- [llvm/include/llvm/Support/KnownFPClass.h](llvm/include/llvm/Support/KnownFPClass.h)
- [llvm/include/llvm/Support/LEB128.h](llvm/include/llvm/Support/LEB128.h)
- [llvm/include/llvm/Transforms/IPO/Attributor.h](llvm/include/llvm/Transforms/IPO/Attributor.h)
- [llvm/lib/Analysis/ConstantFolding.cpp](llvm/lib/Analysis/ConstantFolding.cpp)
- [llvm/lib/Analysis/InstructionSimplify.cpp](llvm/lib/Analysis/InstructionSimplify.cpp)
- [llvm/lib/Analysis/Loads.cpp](llvm/lib/Analysis/Loads.cpp)
- [llvm/lib/Analysis/ValueTracking.cpp](llvm/lib/Analysis/ValueTracking.cpp)
- [llvm/lib/CGData/CGDataOptions.td](llvm/lib/CGData/CGDataOptions.td)
- [llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp](llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp)
- [llvm/lib/CodeGen/StackColoring.cpp](llvm/lib/CodeGen/StackColoring.cpp)
- [llvm/lib/ProfileData/SampleProfReader.cpp](llvm/lib/ProfileData/SampleProfReader.cpp)
- [llvm/lib/ProfileData/SampleProfWriter.cpp](llvm/lib/ProfileData/SampleProfWriter.cpp)
- [llvm/lib/Support/KnownFPClass.cpp](llvm/lib/Support/KnownFPClass.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUPreLegalizerCombiner.cpp](llvm/lib/Target/AMDGPU/AMDGPUPreLegalizerCombiner.cpp)
- [llvm/lib/Target/WebAssembly/GISel/WebAssemblyPostLegalizerCombiner.cpp](llvm/lib/Target/WebAssembly/GISel/WebAssemblyPostLegalizerCombiner.cpp)
- [llvm/lib/Target/WebAssembly/GISel/WebAssemblyPreLegalizerCombiner.cpp](llvm/lib/Target/WebAssembly/GISel/WebAssemblyPreLegalizerCombiner.cpp)
- [llvm/lib/Target/X86/X86InstCombineIntrinsic.cpp](llvm/lib/Target/X86/X86InstCombineIntrinsic.cpp)
- [llvm/lib/Transforms/IPO/Attributor.cpp](llvm/lib/Transforms/IPO/Attributor.cpp)
- [llvm/lib/Transforms/IPO/AttributorAttributes.cpp](llvm/lib/Transforms/IPO/AttributorAttributes.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineAddSub.cpp](llvm/lib/Transforms/InstCombine/InstCombineAddSub.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineCLOptions.cpp](llvm/lib/Transforms/InstCombine/InstCombineCLOptions.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineCLOptions.h](llvm/lib/Transforms/InstCombine/InstCombineCLOptions.h)
- [llvm/lib/Transforms/InstCombine/InstCombineCLOptions.td](llvm/lib/Transforms/InstCombine/InstCombineCLOptions.td)
- [llvm/lib/Transforms/InstCombine/InstCombineCalls.cpp](llvm/lib/Transforms/InstCombine/InstCombineCalls.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineCasts.cpp](llvm/lib/Transforms/InstCombine/InstCombineCasts.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp](llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineInternal.h](llvm/lib/Transforms/InstCombine/InstCombineInternal.h)
- [llvm/lib/Transforms/InstCombine/InstCombineLoadStoreAlloca.cpp](llvm/lib/Transforms/InstCombine/InstCombineLoadStoreAlloca.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineMulDivRem.cpp](llvm/lib/Transforms/InstCombine/InstCombineMulDivRem.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp](llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineSimplifyDemanded.cpp](llvm/lib/Transforms/InstCombine/InstCombineSimplifyDemanded.cpp)
- [llvm/lib/Transforms/InstCombine/InstCombineVectorOps.cpp](llvm/lib/Transforms/InstCombine/InstCombineVectorOps.cpp)
- [llvm/lib/Transforms/InstCombine/InstructionCombining.cpp](llvm/lib/Transforms/InstCombine/InstructionCombining.cpp)
- [llvm/lib/Transforms/Utils/MemoryOpRemark.cpp](llvm/lib/Transforms/Utils/MemoryOpRemark.cpp)
- [llvm/test/CodeGen/AArch64/GlobalISel/knownbits-ctls.mir](llvm/test/CodeGen/AArch64/GlobalISel/knownbits-ctls.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/knownbits-freeze.mir](llvm/test/CodeGen/AArch64/GlobalISel/knownbits-freeze.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/knownfpclass-ops.mir](llvm/test/CodeGen/AArch64/GlobalISel/knownfpclass-ops.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/divergent-control-flow.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/divergent-control-flow.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/is-safe-to-sink-bug.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/is-safe-to-sink-bug.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.amdgcn.ballot.i32.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.amdgcn.ballot.i32.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.amdgcn.ballot.i64.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.amdgcn.ballot.i64.ll)
- [llvm/test/CodeGen/AMDGPU/a-v-flat-atomic-cmpxchg.ll](llvm/test/CodeGen/AMDGPU/a-v-flat-atomic-cmpxchg.ll)
- [llvm/test/CodeGen/AMDGPU/absdiff.ll](llvm/test/CodeGen/AMDGPU/absdiff.ll)
- [llvm/test/CodeGen/AMDGPU/amdgpu-simplify-libcall-pow.ll](llvm/test/CodeGen/AMDGPU/amdgpu-simplify-libcall-pow.ll)
- [llvm/test/CodeGen/AMDGPU/amdgpu-simplify-libcall-rootn.ll](llvm/test/CodeGen/AMDGPU/amdgpu-simplify-libcall-rootn.ll)
- [llvm/test/CodeGen/AMDGPU/simplify-libcalls.ll](llvm/test/CodeGen/AMDGPU/simplify-libcalls.ll)
- [llvm/test/Transforms/Attributor/AMDGPU/nofpclass-amdgcn-log.ll](llvm/test/Transforms/Attributor/AMDGPU/nofpclass-amdgcn-log.ll)
- [llvm/test/Transforms/Attributor/AMDGPU/nofpclass-amdgcn-trig-preop.ll](llvm/test/Transforms/Attributor/AMDGPU/nofpclass-amdgcn-trig-preop.ll)
- [llvm/test/Transforms/Attributor/ArgumentPromotion/sret.ll](llvm/test/Transforms/Attributor/ArgumentPromotion/sret.ll)
- [llvm/test/Transforms/Attributor/ArgumentPromotion/tail-padding.ll](llvm/test/Transforms/Attributor/ArgumentPromotion/tail-padding.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/openmp_parallel_for.ll](llvm/test/Transforms/Attributor/IPConstantProp/openmp_parallel_for.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/pthreads.ll](llvm/test/Transforms/Attributor/IPConstantProp/pthreads.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/thread_local_acs.ll](llvm/test/Transforms/Attributor/IPConstantProp/thread_local_acs.ll)
- [llvm/test/Transforms/Attributor/allocator.ll](llvm/test/Transforms/Attributor/allocator.ll)
- [llvm/test/Transforms/Attributor/cleanup-no-seeding.ll](llvm/test/Transforms/Attributor/cleanup-no-seeding.ll)
- [llvm/test/Transforms/Attributor/constant-vector-store-offset-order.ll](llvm/test/Transforms/Attributor/constant-vector-store-offset-order.ll)
- [llvm/test/Transforms/Attributor/dead-arg-ub-implying-attrs.ll](llvm/test/Transforms/Attributor/dead-arg-ub-implying-attrs.ll)
- [llvm/test/Transforms/Attributor/invariant-load-indirect-call.ll](llvm/test/Transforms/Attributor/invariant-load-indirect-call.ll)
- [llvm/test/Transforms/Attributor/issue87856.ll](llvm/test/Transforms/Attributor/issue87856.ll)
- [llvm/test/Transforms/Attributor/memory-location-null-cast.ll](llvm/test/Transforms/Attributor/memory-location-null-cast.ll)
- [llvm/test/Transforms/Attributor/misc_crash.ll](llvm/test/Transforms/Attributor/misc_crash.ll)
- [llvm/test/Transforms/Attributor/nocapture-null-pointer-is-valid.ll](llvm/test/Transforms/Attributor/nocapture-null-pointer-is-valid.ll)
- [llvm/test/Transforms/Attributor/nofpclass-ceil.ll](llvm/test/Transforms/Attributor/nofpclass-ceil.ll)
- [llvm/test/Transforms/Attributor/nofpclass-exp.ll](llvm/test/Transforms/Attributor/nofpclass-exp.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fadd-fsub.ll](llvm/test/Transforms/Attributor/nofpclass-fadd-fsub.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fdiv.ll](llvm/test/Transforms/Attributor/nofpclass-fdiv.ll)
- [llvm/test/Transforms/Attributor/nofpclass-floor.ll](llvm/test/Transforms/Attributor/nofpclass-floor.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fma.ll](llvm/test/Transforms/Attributor/nofpclass-fma.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fmul.ll](llvm/test/Transforms/Attributor/nofpclass-fmul.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fpext.ll](llvm/test/Transforms/Attributor/nofpclass-fpext.ll)
- [llvm/test/Transforms/Attributor/nofpclass-fptrunc.ll](llvm/test/Transforms/Attributor/nofpclass-fptrunc.ll)
- [llvm/test/Transforms/Attributor/nofpclass-log.ll](llvm/test/Transforms/Attributor/nofpclass-log.ll)
- [llvm/test/Transforms/Attributor/nofpclass-multiunitfptype.ll](llvm/test/Transforms/Attributor/nofpclass-multiunitfptype.ll)
- [llvm/test/Transforms/Attributor/nofpclass-nan-fmul.ll](llvm/test/Transforms/Attributor/nofpclass-nan-fmul.ll)
- [llvm/test/Transforms/Attributor/nofpclass-nearbyint.ll](llvm/test/Transforms/Attributor/nofpclass-nearbyint.ll)
- [llvm/test/Transforms/Attributor/nofpclass-rint.ll](llvm/test/Transforms/Attributor/nofpclass-rint.ll)
- [llvm/test/Transforms/Attributor/nofpclass-round.ll](llvm/test/Transforms/Attributor/nofpclass-round.ll)
- [llvm/test/Transforms/Attributor/nofpclass-roundeven.ll](llvm/test/Transforms/Attributor/nofpclass-roundeven.ll)
- [llvm/test/Transforms/Attributor/nofpclass-sin-cos.ll](llvm/test/Transforms/Attributor/nofpclass-sin-cos.ll)
- [llvm/test/Transforms/Attributor/nofpclass-trig.ll](llvm/test/Transforms/Attributor/nofpclass-trig.ll)
- [llvm/test/Transforms/Attributor/openmp_parallel.ll](llvm/test/Transforms/Attributor/openmp_parallel.ll)
- [llvm/test/Transforms/Attributor/pointer-info.ll](llvm/test/Transforms/Attributor/pointer-info.ll)
- [llvm/test/Transforms/Attributor/returned.ll](llvm/test/Transforms/Attributor/returned.ll)
- [llvm/test/Transforms/Attributor/value-simplify-local-remote.ll](llvm/test/Transforms/Attributor/value-simplify-local-remote.ll)
- [llvm/test/Transforms/GVN/assume-equal.ll](llvm/test/Transforms/GVN/assume-equal.ll)
- [llvm/test/Transforms/InstCombine/AArch64/crc32-const-fold.ll](llvm/test/Transforms/InstCombine/AArch64/crc32-const-fold.ll)
- [llvm/test/Transforms/InstCombine/ARM/crc32-const-fold.ll](llvm/test/Transforms/InstCombine/ARM/crc32-const-fold.ll)
- [llvm/test/Transforms/InstCombine/X86/crc32-const-fold.ll](llvm/test/Transforms/InstCombine/X86/crc32-const-fold.ll)
- [llvm/test/Transforms/InstCombine/X86/x86-avx512-inseltpoison.ll](llvm/test/Transforms/InstCombine/X86/x86-avx512-inseltpoison.ll)
- [llvm/test/Transforms/InstCombine/X86/x86-crc32-demanded.ll](llvm/test/Transforms/InstCombine/X86/x86-crc32-demanded.ll)
- [llvm/test/Transforms/InstCombine/add.ll](llvm/test/Transforms/InstCombine/add.ll)
- [llvm/test/Transforms/InstCombine/alloca.ll](llvm/test/Transforms/InstCombine/alloca.ll)
- [llvm/test/Transforms/InstCombine/atomic.ll](llvm/test/Transforms/InstCombine/atomic.ll)
- [llvm/test/Transforms/InstCombine/bitinsert-bitextract.ll](llvm/test/Transforms/InstCombine/bitinsert-bitextract.ll)
- [llvm/test/Transforms/InstCombine/cast-mul-select.ll](llvm/test/Transforms/InstCombine/cast-mul-select.ll)
- [llvm/test/Transforms/InstCombine/clamp-range-attr.ll](llvm/test/Transforms/InstCombine/clamp-range-attr.ll)
- [llvm/test/Transforms/InstCombine/commutative-operation-over-minmax.ll](llvm/test/Transforms/InstCombine/commutative-operation-over-minmax.ll)
- [llvm/test/Transforms/InstCombine/div.ll](llvm/test/Transforms/InstCombine/div.ll)
- [llvm/test/Transforms/InstCombine/divceil.ll](llvm/test/Transforms/InstCombine/divceil.ll)
- [llvm/test/Transforms/InstCombine/extractelement-strided-ptr-vector.ll](llvm/test/Transforms/InstCombine/extractelement-strided-ptr-vector.ll)
- [llvm/test/Transforms/InstCombine/fabs.ll](llvm/test/Transforms/InstCombine/fabs.ll)
- [llvm/test/Transforms/InstCombine/fadd.ll](llvm/test/Transforms/InstCombine/fadd.ll)
- [llvm/test/Transforms/InstCombine/fdiv.ll](llvm/test/Transforms/InstCombine/fdiv.ll)
- [llvm/test/Transforms/InstCombine/fmul.ll](llvm/test/Transforms/InstCombine/fmul.ll)
- [llvm/test/Transforms/InstCombine/fneg.ll](llvm/test/Transforms/InstCombine/fneg.ll)
- [llvm/test/Transforms/InstCombine/fold-log2-ceil-idiom.ll](llvm/test/Transforms/InstCombine/fold-log2-ceil-idiom.ll)
- [llvm/test/Transforms/InstCombine/fpcast.ll](llvm/test/Transforms/InstCombine/fpcast.ll)
- [llvm/test/Transforms/InstCombine/gep-custom-dl.ll](llvm/test/Transforms/InstCombine/gep-custom-dl.ll)
- [llvm/test/Transforms/InstCombine/gep-vector.ll](llvm/test/Transforms/InstCombine/gep-vector.ll)
- [llvm/test/Transforms/InstCombine/getelementptr.ll](llvm/test/Transforms/InstCombine/getelementptr.ll)
- [llvm/test/Transforms/InstCombine/icmp-power2-and-icmp-shifted-mask.ll](llvm/test/Transforms/InstCombine/icmp-power2-and-icmp-shifted-mask.ll)
- [llvm/test/Transforms/InstCombine/icmp-zext-trunc-and.ll](llvm/test/Transforms/InstCombine/icmp-zext-trunc-and.ll)
- [llvm/test/Transforms/InstCombine/icmp.ll](llvm/test/Transforms/InstCombine/icmp.ll)
- [llvm/test/Transforms/InstCombine/insert-element-shuffle-vector-debugloc.ll](llvm/test/Transforms/InstCombine/insert-element-shuffle-vector-debugloc.ll)
- [llvm/test/Transforms/InstCombine/insert-extract-shuffle.ll](llvm/test/Transforms/InstCombine/insert-extract-shuffle.ll)
- [llvm/test/Transforms/InstCombine/intrinsic-select.ll](llvm/test/Transforms/InstCombine/intrinsic-select.ll)
- [llvm/test/Transforms/InstCombine/load-cmp.ll](llvm/test/Transforms/InstCombine/load-cmp.ll)
- [llvm/test/Transforms/InstCombine/load.ll](llvm/test/Transforms/InstCombine/load.ll)
- [llvm/test/Transforms/InstCombine/minmax-of-minmax-2.ll](llvm/test/Transforms/InstCombine/minmax-of-minmax-2.ll)
- [llvm/test/Transforms/InstCombine/mul.ll](llvm/test/Transforms/InstCombine/mul.ll)
- [llvm/test/Transforms/InstCombine/nested-select.ll](llvm/test/Transforms/InstCombine/nested-select.ll)
- [llvm/test/Transforms/InstCombine/not.ll](llvm/test/Transforms/InstCombine/not.ll)
- [llvm/test/Transforms/InstCombine/ptr-replace-alloca.ll](llvm/test/Transforms/InstCombine/ptr-replace-alloca.ll)
- [llvm/test/Transforms/InstCombine/recurrence.ll](llvm/test/Transforms/InstCombine/recurrence.ll)
- [llvm/test/Transforms/InstCombine/sdiv-canonicalize.ll](llvm/test/Transforms/InstCombine/sdiv-canonicalize.ll)
- [llvm/test/Transforms/InstCombine/select-fcmp-fmul-zero-absorbing-value.ll](llvm/test/Transforms/InstCombine/select-fcmp-fmul-zero-absorbing-value.ll)
- [llvm/test/Transforms/InstCombine/select-gep.ll](llvm/test/Transforms/InstCombine/select-gep.ll)
- [llvm/test/Transforms/InstCombine/select-load.ll](llvm/test/Transforms/InstCombine/select-load.ll)
- [llvm/test/Transforms/InstCombine/select-of-bittest.ll](llvm/test/Transforms/InstCombine/select-of-bittest.ll)
- [llvm/test/Transforms/InstCombine/select-of-symmetric-selects.ll](llvm/test/Transforms/InstCombine/select-of-symmetric-selects.ll)
- [llvm/test/Transforms/InstCombine/select-select.ll](llvm/test/Transforms/InstCombine/select-select.ll)
- [llvm/test/Transforms/InstCombine/select.ll](llvm/test/Transforms/InstCombine/select.ll)
- [llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-fptrunc-round.ll](llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-fptrunc-round.ll)
- [llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-fptrunc.ll](llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-fptrunc.ll)
- [llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-log.ll](llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-log.ll)
- [llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-rounding-intrinsics.ll](llvm/test/Transforms/InstCombine/simplify-demanded-fpclass-rounding-intrinsics.ll)
- [llvm/test/Transforms/InstCombine/sink-align-assume.ll](llvm/test/Transforms/InstCombine/sink-align-assume.ll)
- [llvm/test/Transforms/InstCombine/sitofp.ll](llvm/test/Transforms/InstCombine/sitofp.ll)
- [llvm/test/Transforms/InstCombine/smulh.ll](llvm/test/Transforms/InstCombine/smulh.ll)
- [llvm/test/Transforms/InstCombine/store.ll](llvm/test/Transforms/InstCombine/store.ll)
- [llvm/test/Transforms/InstCombine/strnlen-2.ll](llvm/test/Transforms/InstCombine/strnlen-2.ll)
- [llvm/test/Transforms/InstCombine/sub.ll](llvm/test/Transforms/InstCombine/sub.ll)
- [llvm/test/Transforms/InstCombine/truncating-saturate.ll](llvm/test/Transforms/InstCombine/truncating-saturate.ll)
- [llvm/test/Transforms/InstCombine/umulh.ll](llvm/test/Transforms/InstCombine/umulh.ll)
- [llvm/test/Transforms/InstCombine/vectorgep-crash.ll](llvm/test/Transforms/InstCombine/vectorgep-crash.ll)
- [llvm/test/Transforms/InstCombine/zext-bool-add-sub.ll](llvm/test/Transforms/InstCombine/zext-bool-add-sub.ll)
- [llvm/test/Transforms/InstCombine/zext-nneg.ll](llvm/test/Transforms/InstCombine/zext-nneg.ll)
- [llvm/test/Transforms/InstSimplify/ConstProp/bitinsert-bitextract.ll](llvm/test/Transforms/InstSimplify/ConstProp/bitinsert-bitextract.ll)
- [llvm/test/Transforms/InstSimplify/ConstProp/mask-beforefirst.ll](llvm/test/Transforms/InstSimplify/ConstProp/mask-beforefirst.ll)
- [llvm/test/Transforms/InstSimplify/addrspacecast-nonnull.ll](llvm/test/Transforms/InstSimplify/addrspacecast-nonnull.ll)
- [llvm/test/Transforms/InstSimplify/bitinsert-bitextract.ll](llvm/test/Transforms/InstSimplify/bitinsert-bitextract.ll)
- [llvm/test/Transforms/InstSimplify/call.ll](llvm/test/Transforms/InstSimplify/call.ll)
- [llvm/test/Transforms/InstSimplify/fminmax-folds.ll](llvm/test/Transforms/InstSimplify/fminmax-folds.ll)
- [llvm/test/Transforms/InstSimplify/gep-wide-index.ll](llvm/test/Transforms/InstSimplify/gep-wide-index.ll)
- [llvm/test/Transforms/InstSimplify/known-never-infinity.ll](llvm/test/Transforms/InstSimplify/known-never-infinity.ll)
- [llvm/test/Transforms/LoopVectorize/early_exit_pseudo_probe.ll](llvm/test/Transforms/LoopVectorize/early_exit_pseudo_probe.ll)
- [llvm/test/Transforms/LoopVectorize/early_exit_pseudo_probe_legality.ll](llvm/test/Transforms/LoopVectorize/early_exit_pseudo_probe_legality.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/revec.ll](llvm/test/Transforms/SLPVectorizer/RISCV/revec.ll)
- [llvm/test/Transforms/SampleProfile/Inputs/composite-cs-profile.proftext](llvm/test/Transforms/SampleProfile/Inputs/composite-cs-profile.proftext)
- [llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.map](llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.map)
- [llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.prof](llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.prof)
- [llvm/test/Transforms/SampleProfile/Inputs/vtable-prof-fs-discriminator.prof](llvm/test/Transforms/SampleProfile/Inputs/vtable-prof-fs-discriminator.prof)
- [llvm/test/Transforms/SampleProfile/composite-cs-profile.ll](llvm/test/Transforms/SampleProfile/composite-cs-profile.ll)
- [llvm/test/Transforms/SampleProfile/csspgo-inline-icall.ll](llvm/test/Transforms/SampleProfile/csspgo-inline-icall.ll)
- [llvm/test/Transforms/SampleProfile/remapper-reread-loaded-profile.ll](llvm/test/Transforms/SampleProfile/remapper-reread-loaded-profile.ll)
- [llvm/test/Transforms/SampleProfile/vtable-prof-fs-discriminator.ll](llvm/test/Transforms/SampleProfile/vtable-prof-fs-discriminator.ll)
- [llvm/test/Transforms/SimplifyCFG/switch-range-to-icmp.ll](llvm/test/Transforms/SimplifyCFG/switch-range-to-icmp.ll)
- [llvm/test/tools/llvm-profdata/Inputs/composite-duplicate-type.profdata](llvm/test/tools/llvm-profdata/Inputs/composite-duplicate-type.profdata)
- [llvm/test/tools/llvm-profdata/Inputs/composite-empty-section.profdata](llvm/test/tools/llvm-profdata/Inputs/composite-empty-section.profdata)
- [llvm/test/tools/llvm-profdata/profile-symbol-list.test](llvm/test/tools/llvm-profdata/profile-symbol-list.test)
- [llvm/unittests/Analysis/LoadsTest.cpp](llvm/unittests/Analysis/LoadsTest.cpp)
- [llvm/unittests/Analysis/ValueTrackingTest.cpp](llvm/unittests/Analysis/ValueTrackingTest.cpp)
- [llvm/unittests/CodeGen/GlobalISel/KnownFPClassTest.cpp](llvm/unittests/CodeGen/GlobalISel/KnownFPClassTest.cpp)
- [llvm/unittests/IR/PatternMatch.cpp](llvm/unittests/IR/PatternMatch.cpp)
- [llvm/unittests/ProfileData/SampleProfTest.cpp](llvm/unittests/ProfileData/SampleProfTest.cpp)
- [llvm/unittests/Support/LEB128Test.cpp](llvm/unittests/Support/LEB128Test.cpp)
- [llvm/utils/profcheck-xfail.txt](llvm/utils/profcheck-xfail.txt)

</details>



This document describes the Instruction Combination (`InstCombine`) optimization pass and its demanded analysis infrastructure, which optimizes instructions based on knowledge of how their results are used. The analysis determines which bits (for integers) or floating-point classes (for FP operations) are actually needed by downstream uses, allowing aggressive simplification of operations. It covers the worklist-driven algorithm, integer demanded bits via `ValueTracking.cpp` and `GISelValueTracking.cpp`, floating-point demanded classes via `KnownFPClass.h` and `KnownFPClass.cpp`, select and compare instruction simplification, `APFloat`, `InstructionSimplify`, `ConstantFolding`, and the Attributor framework for `nofpclass` propagation.

---

## 1. Overview and Architecture

The Instruction Combination (`InstCombine`) pass is a heavy-weight peephole optimization pass in LLVM that iterates over a worklist of instructions, simplifying them locally using constant folding, algebraic identities, demanded bits analysis, and known bits inference.

The analysis engines underpinning InstCombine—such as `ValueTracking` for LLVM IR and `GISelValueTracking` for GlobalISel—walk def-use chains to compute constraints like `KnownBits` and `KnownFPClass`.

Sources: `[llvm/lib/Analysis/ValueTracking.cpp:1-151]`, `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:1-55]()`

---

## 2. Core Analysis Infrastructure & Code Entities

This diagram bridges natural language subsystem names to their concrete C++ source code entities across `ValueTracking`, `GISelValueTracking`, and InstCombine.

Title: SubsystemToCodeEntityMapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["Integer Demanded Bits Analysis"]
        NL2["Floating-Point Class Analysis"]
        NL3["GlobalISel Value Tracking"]
        NL4["Instruction Simplification"]
    end

    subgraph "CodeEntitySpace"
        CE1["llvm::computeKnownBits<br/>llvm/lib/Analysis/ValueTracking.cpp:142-155"]
        CE2["llvm::computeKnownFPClass<br/>llvm/lib/Analysis/ValueTracking.cpp"]
        CE3["GISelValueTracking::getKnownBits<br/>llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:78-86"]
        CE4["llvm::simplifyInstruction<br/>llvm/lib/Analysis/InstructionSimplify.cpp:19-20"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: `[llvm/lib/Analysis/ValueTracking.cpp:142-155]`, `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:78-94]`, `[llvm/lib/Analysis/InstructionSimplify.cpp:19-20]()`

---

## 3. Demanded Bits Analysis and KnownBits Computation

### Integer Demanded Bits via ValueTracking
The integer demanded bits analysis identifies which bits of an integer value are actually used by downstream instructions. The analysis tracks three components:
- `DemandedMask`: An `APInt` where bits set to `1` are required by users.
- `Known.Zero`: Bits proven to be zero.
- `Known.One`: Bits proven to be one.

In LLVM IR, `computeKnownBits` recursively visits operands `[llvm/lib/Analysis/ValueTracking.cpp:142-155]()`, respecting depth limits and utilizing the `DominatorTree` and `AssumptionCache` `[llvm/lib/Analysis/ValueTracking.cpp:157-160]()`.

### GlobalISel Value Tracking
For GlobalISel passes, `GISelValueTracking` provides parallel capabilities on machine instructions (`MachineInstr`) and virtual registers (`Register`) `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:10-55]()`. It evaluates alignment `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:56-76]()`, sign bits `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:96-100]()`, and zero constraints `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:102-110]()`.

Sources: `[llvm/lib/Analysis/ValueTracking.cpp:142-160]`, `[llvm/lib/CodeGen/GlobalISel/GISelValueTracking.cpp:52-110]()`

---

## 4. Demanded FPClass Analysis (`KnownFPClass`)

Floating-point class analysis tracks which IEEE-754 floating-point classes (`fcNan`, `fcInf`, `fcZero`, `fcSubnormal`, `fcNormal`) can appear in values using the `KnownFPClass` structure `[llvm/include/llvm/Support/KnownFPClass.h:27-40]()`. The `KnownFPClass` constructor can be initialized directly from an `APFloat` `[llvm/lib/Support/KnownFPClass.cpp:21-24]()`. It provides methods to check if a value is known never to be a certain class, e.g., `isKnownNeverNaN()` `[llvm/include/llvm/Support/KnownFPClass.h:63]()`, and handles denormal modes for input and output `[llvm/lib/Support/KnownFPClass.cpp:26-87]()`.

Title: FPClassPropagationFlow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Floating-Point Class Analysis Query"]
        NL2["FPClass Propagation via Attributor"]
    end

    subgraph "CodeEntitySpace"
        CE1["llvm::computeKnownFPClass<br/>llvm/lib/Analysis/ValueTracking.h"]
        CE2["llvm::KnownFPClass<br/>llvm/include/llvm/Support/KnownFPClass.h"]
        CE3["llvm::APFloat<br/>llvm/ADT/APFloat.h"]
        CE4["llvm::Attributor<br/>llvm/Transforms/IPO/Attributor.h"]
    end

    NL1 --> CE1
    NL1 --> CE2
    CE3 -- "Initializes" --> CE2
    NL2 --> CE4
    CE4 -- "Informs" --> CE2
```

Sources: `[llvm/include/llvm/Support/KnownFPClass.h:27-40]`, `[llvm/lib/Support/KnownFPClass.cpp:21-24]`, `[llvm/include/llvm/Support/KnownFPClass.h:63]`, `[llvm/lib/Support/KnownFPClass.cpp:26-87]()`

---

## 5. Select and Compare Instruction Simplification

InstCombine heavily relies on simplifying `select` and `icmp`/`fcmp` instructions by inspecting operand ranges and condition values.

- `foldSelectBinOpIdentity`: Replaces select operands based on equality comparisons with identity constants (e.g., `0` for add, `1` for mul) `[llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp:62-64]()`. This function also handles absorbing values like `0` for `fmul` `[llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp:95-101]()`.
- `foldSelectICmpAnd`: Optimizes `select (icmp eq (and X, C1)), TC, FC` patterns, especially when `C1` is a power of 2 and `TC-FC` is a power of 2, by transforming them into shifts and additions `[llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp:153-181]()`.
- `visitICmp` and `visitFCmp`: Implemented in `InstCombineCompares.cpp`, these routines fold comparisons against loaded globals `[llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp:123-138]()`, handle sign tests `[llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp:88-108]`, and simplify range checks `[llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp:73-81]()`.
- `InstructionSimplify`: Provides non-mutating folding routines like `simplifyICmpInst` and `simplifySelectInst` `[llvm/lib/Analysis/InstructionSimplify.cpp:19-20]()` before InstCombine creates new instructions.

Sources: `[llvm/lib/Transforms/InstCombine/InstCombineSelect.cpp:62-181]`, `[llvm/lib/Transforms/InstCombine/InstCombineCompares.cpp:73-138]`, `[llvm/lib/Analysis/InstructionSimplify.cpp:19-20]()`

---

## 6. APFloat, ConstantFolding, and Attributor

- **`APFloat`**: Arbitrary precision floating-point arithmetic class supporting various semantics (IEEE single, double, half, BFloat, x87, etc.) and classification queries `[llvm/lib/Support/KnownFPClass.cpp:21-24]()`. It is used by `KnownFPClass` to initialize its state.
- **`ConstantFolding`**: Evaluates compile-time constant expressions and instructions without side effects `[llvm/lib/Analysis/ConstantFolding.cpp:1-35]()`. This is integrated into `InstructionSimplify`.
- **Attributor Framework**: Propagates function attributes globally, including `nofpclass` parameter and return attributes which restrict the allowable floating-point classes for values, feeding directly into `KnownFPClass` reasoning `[llvm/lib/Transforms/IPO/Attributor.cpp:1-50]()`. This allows for more aggressive optimizations by knowing that certain floating-point classes (e.g., NaNs, infinities) cannot occur.

Sources: `[llvm/lib/Support/KnownFPClass.cpp:21-24]`, `[llvm/lib/Analysis/ConstantFolding.cpp:1-35]`, `[llvm/lib/Transforms/IPO/Attributor.cpp:1-50]()`

---

# Page: Loop Transforms, Unrolling, and TargetTransformInfo

# Loop Transforms, Unrolling, and TargetTransformInfo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/AArch64/sme-inline-streaming-attrs.c](clang/test/CodeGen/AArch64/sme-inline-streaming-attrs.c)
- [llvm/include/llvm/Analysis/LoopAccessAnalysis.h](llvm/include/llvm/Analysis/LoopAccessAnalysis.h)
- [llvm/include/llvm/Analysis/MustExecute.h](llvm/include/llvm/Analysis/MustExecute.h)
- [llvm/include/llvm/Analysis/ScalarEvolution.h](llvm/include/llvm/Analysis/ScalarEvolution.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h](llvm/include/llvm/Analysis/ScalarEvolutionExpressions.h)
- [llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h](llvm/include/llvm/Analysis/ScalarEvolutionPatternMatch.h)
- [llvm/include/llvm/Analysis/TargetTransformInfo.h](llvm/include/llvm/Analysis/TargetTransformInfo.h)
- [llvm/include/llvm/Analysis/TargetTransformInfoImpl.h](llvm/include/llvm/Analysis/TargetTransformInfoImpl.h)
- [llvm/include/llvm/Analysis/VectorUtils.h](llvm/include/llvm/Analysis/VectorUtils.h)
- [llvm/include/llvm/CodeGen/BasicTTIImpl.h](llvm/include/llvm/CodeGen/BasicTTIImpl.h)
- [llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h](llvm/include/llvm/Transforms/Utils/ScalarEvolutionExpander.h)
- [llvm/lib/Analysis/LoopAccessAnalysis.cpp](llvm/lib/Analysis/LoopAccessAnalysis.cpp)
- [llvm/lib/Analysis/LoopCacheAnalysis.cpp](llvm/lib/Analysis/LoopCacheAnalysis.cpp)
- [llvm/lib/Analysis/MustExecute.cpp](llvm/lib/Analysis/MustExecute.cpp)
- [llvm/lib/Analysis/ScalarEvolution.cpp](llvm/lib/Analysis/ScalarEvolution.cpp)
- [llvm/lib/Analysis/ScalarEvolutionDivision.cpp](llvm/lib/Analysis/ScalarEvolutionDivision.cpp)
- [llvm/lib/Analysis/TargetTransformInfo.cpp](llvm/lib/Analysis/TargetTransformInfo.cpp)
- [llvm/lib/Analysis/VectorUtils.cpp](llvm/lib/Analysis/VectorUtils.cpp)
- [llvm/lib/Target/AArch64/AArch64Subtarget.h](llvm/lib/Target/AArch64/AArch64Subtarget.h)
- [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp](llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp)
- [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.h](llvm/lib/Target/AArch64/AArch64TargetTransformInfo.h)
- [llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.cpp](llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.h](llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.h)
- [llvm/lib/Target/ARM/ARMTargetTransformInfo.cpp](llvm/lib/Target/ARM/ARMTargetTransformInfo.cpp)
- [llvm/lib/Target/ARM/ARMTargetTransformInfo.h](llvm/lib/Target/ARM/ARMTargetTransformInfo.h)
- [llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp](llvm/lib/Target/PowerPC/PPCLoopInstrFormPrep.cpp)
- [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp](llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.h](llvm/lib/Target/RISCV/RISCVTargetTransformInfo.h)
- [llvm/lib/Transforms/Scalar/ADCE.cpp](llvm/lib/Transforms/Scalar/ADCE.cpp)
- [llvm/lib/Transforms/Scalar/DFAJumpThreading.cpp](llvm/lib/Transforms/Scalar/DFAJumpThreading.cpp)
- [llvm/lib/Transforms/Scalar/EarlyCSE.cpp](llvm/lib/Transforms/Scalar/EarlyCSE.cpp)
- [llvm/lib/Transforms/Scalar/ExpandMemCmp.cpp](llvm/lib/Transforms/Scalar/ExpandMemCmp.cpp)
- [llvm/lib/Transforms/Scalar/Float2Int.cpp](llvm/lib/Transforms/Scalar/Float2Int.cpp)
- [llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp](llvm/lib/Transforms/Scalar/InductiveRangeCheckElimination.cpp)
- [llvm/lib/Transforms/Scalar/JumpTableToSwitch.cpp](llvm/lib/Transforms/Scalar/JumpTableToSwitch.cpp)
- [llvm/lib/Transforms/Scalar/LICM.cpp](llvm/lib/Transforms/Scalar/LICM.cpp)
- [llvm/lib/Transforms/Scalar/LoopIdiomRecognize.cpp](llvm/lib/Transforms/Scalar/LoopIdiomRecognize.cpp)
- [llvm/lib/Transforms/Scalar/LoopPredication.cpp](llvm/lib/Transforms/Scalar/LoopPredication.cpp)
- [llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp](llvm/lib/Transforms/Scalar/LoopStrengthReduce.cpp)
- [llvm/lib/Transforms/Scalar/LowerMatrixIntrinsics.cpp](llvm/lib/Transforms/Scalar/LowerMatrixIntrinsics.cpp)
- [llvm/lib/Transforms/Scalar/MergeICmps.cpp](llvm/lib/Transforms/Scalar/MergeICmps.cpp)
- [llvm/lib/Transforms/Scalar/PartiallyInlineLibCalls.cpp](llvm/lib/Transforms/Scalar/PartiallyInlineLibCalls.cpp)
- [llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp](llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp)
- [llvm/lib/Transforms/Utils/LoopUnrollAndJam.cpp](llvm/lib/Transforms/Utils/LoopUnrollAndJam.cpp)
- [llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp](llvm/lib/Transforms/Utils/ScalarEvolutionExpander.cpp)
- [llvm/test/Analysis/CostModel/AArch64/bsl.ll](llvm/test/Analysis/CostModel/AArch64/bsl.ll)
- [llvm/test/Analysis/CostModel/AArch64/free-widening-casts.ll](llvm/test/Analysis/CostModel/AArch64/free-widening-casts.ll)
- [llvm/test/Analysis/CostModel/AArch64/mask-beforefirst.ll](llvm/test/Analysis/CostModel/AArch64/mask-beforefirst.ll)
- [llvm/test/Analysis/CostModel/AArch64/masked_compress_load.ll](llvm/test/Analysis/CostModel/AArch64/masked_compress_load.ll)
- [llvm/test/Analysis/CostModel/AArch64/masked_expand_load.ll](llvm/test/Analysis/CostModel/AArch64/masked_expand_load.ll)
- [llvm/test/Analysis/CostModel/AArch64/pdep-pext.ll](llvm/test/Analysis/CostModel/AArch64/pdep-pext.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/cast.ll](llvm/test/Analysis/CostModel/AMDGPU/cast.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/cmp-select.ll](llvm/test/Analysis/CostModel/AMDGPU/cmp-select.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/cmp.ll](llvm/test/Analysis/CostModel/AMDGPU/cmp.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/expanded-int-fp-casts.ll](llvm/test/Analysis/CostModel/AMDGPU/expanded-int-fp-casts.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/fptosi.ll](llvm/test/Analysis/CostModel/AMDGPU/fptosi.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/fptoui.ll](llvm/test/Analysis/CostModel/AMDGPU/fptoui.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/fptrunc.ll](llvm/test/Analysis/CostModel/AMDGPU/fptrunc.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/fused_costs.ll](llvm/test/Analysis/CostModel/AMDGPU/fused_costs.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/narrow-int-to-bfloat.ll](llvm/test/Analysis/CostModel/AMDGPU/narrow-int-to-bfloat.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/narrow-int-to-fp.ll](llvm/test/Analysis/CostModel/AMDGPU/narrow-int-to-fp.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/packed-fp32-insertelement.ll](llvm/test/Analysis/CostModel/AMDGPU/packed-fp32-insertelement.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/packed-fp32-shuffle.ll](llvm/test/Analysis/CostModel/AMDGPU/packed-fp32-shuffle.ll)
- [llvm/test/Analysis/CostModel/AMDGPU/select.ll](llvm/test/Analysis/CostModel/AMDGPU/select.ll)
- [llvm/test/Analysis/CostModel/ARM/shuffle.ll](llvm/test/Analysis/CostModel/ARM/shuffle.ll)
- [llvm/test/Analysis/CostModel/RISCV/mask-beforefirst.ll](llvm/test/Analysis/CostModel/RISCV/mask-beforefirst.ll)
- [llvm/test/Analysis/CostModel/RISCV/shuffle-interleave.ll](llvm/test/Analysis/CostModel/RISCV/shuffle-interleave.ll)
- [llvm/test/Analysis/CostModel/RISCV/vp-intrinsics.ll](llvm/test/Analysis/CostModel/RISCV/vp-intrinsics.ll)
- [llvm/test/Analysis/CostModel/X86/intrinsic-cost-kinds.ll](llvm/test/Analysis/CostModel/X86/intrinsic-cost-kinds.ll)
- [llvm/test/Analysis/CostModel/X86/pdep.ll](llvm/test/Analysis/CostModel/X86/pdep.ll)
- [llvm/test/Analysis/CostModel/X86/pext.ll](llvm/test/Analysis/CostModel/X86/pext.ll)
- [llvm/test/Analysis/CostModel/X86/reduction.ll](llvm/test/Analysis/CostModel/X86/reduction.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll](llvm/test/Analysis/LoopAccessAnalysis/bounded-access-pattern.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/different-access-types-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll](llvm/test/Analysis/LoopAccessAnalysis/invariant-dep-same-ptr.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-narrow-btc.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll](llvm/test/Analysis/LoopAccessAnalysis/is-safe-dep-distance-partial-overlap.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/mixed-access-sizes-rt-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/multiple-strides-rt-memory-checks.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/non-affine-monotonic-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll](llvm/test/Analysis/LoopAccessAnalysis/pointer-phis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis-forked-pointers.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-after-dependence-analysis.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/retry-runtime-checks-incomplete-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-check-grouping-wrapping-bounds.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-max-dependences.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-may-not-return-call.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll](llvm/test/Analysis/LoopAccessAnalysis/runtime-checks-read-write-merge.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll](llvm/test/Analysis/LoopAccessAnalysis/stencil-group-merging-unknown-deps.ll)
- [llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll](llvm/test/Analysis/LoopAccessAnalysis/unknown-dependence-retry-with-runtime-checks.ll)
- [llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll](llvm/test/Analysis/LoopCacheAnalysis/nestedloop-cost.ll)
- [llvm/test/Analysis/MustExecute/no-preheader.ll](llvm/test/Analysis/MustExecute/no-preheader.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll](llvm/test/Analysis/ScalarEvolution/exit-count-greater-than.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll](llvm/test/Analysis/ScalarEvolution/exit-value-nowrap-flags.ll)
- [llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll](llvm/test/Analysis/ScalarEvolution/exit-value-use-flags-folds.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-correlated-end.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-operand-order.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info-rewrite-expressions.ll)
- [llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll](llvm/test/Analysis/ScalarEvolution/max-backedge-taken-count-guard-info.ll)
- [llvm/test/Analysis/ScalarEvolution/nsw.ll](llvm/test/Analysis/ScalarEvolution/nsw.ll)
- [llvm/test/Analysis/ScalarEvolution/ranges.ll](llvm/test/Analysis/ScalarEvolution/ranges.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll](llvm/test/Analysis/ScalarEvolution/trip-count-guarded-rhs-minmax.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll](llvm/test/Analysis/ScalarEvolution/trip-count-lt-overflow-from-guard.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-count13.ll](llvm/test/Analysis/ScalarEvolution/trip-count13.ll)
- [llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll](llvm/test/Analysis/ScalarEvolution/trip-multiple-guard-info.ll)
- [llvm/test/Analysis/UniformityAnalysis/AMDGPU/callbr.ll](llvm/test/Analysis/UniformityAnalysis/AMDGPU/callbr.ll)
- [llvm/test/CodeGen/AArch64/aarch64-bit-gen.ll](llvm/test/CodeGen/AArch64/aarch64-bit-gen.ll)
- [llvm/test/CodeGen/AArch64/aarch64-histcnt-dag-combine-hang.ll](llvm/test/CodeGen/AArch64/aarch64-histcnt-dag-combine-hang.ll)
- [llvm/test/CodeGen/AArch64/arm64-non-pow2-ldst.ll](llvm/test/CodeGen/AArch64/arm64-non-pow2-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-gather-scatter.ll](llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-gather-scatter.ll)
- [llvm/test/CodeGen/AArch64/vector-ldst-offset.ll](llvm/test/CodeGen/AArch64/vector-ldst-offset.ll)
- [llvm/test/CodeGen/AArch64/zext-to-tbl.ll](llvm/test/CodeGen/AArch64/zext-to-tbl.ll)
- [llvm/test/CodeGen/AMDGPU/global-atomicrmw-fadd-wrong-subtarget.ll](llvm/test/CodeGen/AMDGPU/global-atomicrmw-fadd-wrong-subtarget.ll)
- [llvm/test/CodeGen/AMDGPU/global_atomics_scan_fadd.ll](llvm/test/CodeGen/AMDGPU/global_atomics_scan_fadd.ll)
- [llvm/test/CodeGen/AMDGPU/global_atomics_scan_fsub.ll](llvm/test/CodeGen/AMDGPU/global_atomics_scan_fsub.ll)
- [llvm/test/CodeGen/AMDGPU/infinite-loop.ll](llvm/test/CodeGen/AMDGPU/infinite-loop.ll)
- [llvm/test/CodeGen/AMDGPU/si-unify-exit-multiple-unreachables.ll](llvm/test/CodeGen/AMDGPU/si-unify-exit-multiple-unreachables.ll)
- [llvm/test/CodeGen/AMDGPU/sink-fmul-fadd.ll](llvm/test/CodeGen/AMDGPU/sink-fmul-fadd.ll)
- [llvm/test/CodeGen/AMDGPU/slp-int-to-fp.ll](llvm/test/CodeGen/AMDGPU/slp-int-to-fp.ll)
- [llvm/test/CodeGen/SystemZ/store_nonbytesized_vecs.ll](llvm/test/CodeGen/SystemZ/store_nonbytesized_vecs.ll)
- [llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll](llvm/test/CodeGen/Thumb2/LowOverheadLoops/arm_cmplx_dot_prod_f32.ll)
- [llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll](llvm/test/CodeGen/Thumb2/mve-pipelineloops.ll)
- [llvm/test/Transforms/CodeGenPrepare/AArch64/sink-free-instructions.ll](llvm/test/Transforms/CodeGenPrepare/AArch64/sink-free-instructions.ll)
- [llvm/test/Transforms/CodeGenPrepare/AMDGPU/sink-fmul-fadd.ll](llvm/test/Transforms/CodeGenPrepare/AMDGPU/sink-fmul-fadd.ll)
- [llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll](llvm/test/Transforms/ConstraintElimination/header-induction-start-bounds.ll)
- [llvm/test/Transforms/EarlyCSE/commute.ll](llvm/test/Transforms/EarlyCSE/commute.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll](llvm/test/Transforms/IndVarSimplify/exit-value-nowrap-flags.ll)
- [llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll](llvm/test/Transforms/IndVarSimplify/exit-value-use-flags-folds.ll)
- [llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll](llvm/test/Transforms/IndVarSimplify/implied-via-addition.ll)
- [llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll](llvm/test/Transforms/IndVarSimplify/lftr-reuse-long-chain.ll)
- [llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll](llvm/test/Transforms/IndVarSimplify/loop-invariant-predicate-samesign.ll)
- [llvm/test/Transforms/Inline/AArch64/sme-pstatesm-attrs.ll](llvm/test/Transforms/Inline/AArch64/sme-pstatesm-attrs.ll)
- [llvm/test/Transforms/Inline/AArch64/sme-pstatesm-inline-transitive.ll](llvm/test/Transforms/Inline/AArch64/sme-pstatesm-inline-transitive.ll)
- [llvm/test/Transforms/JumpTableToSwitch/callee-type-mismatch.ll](llvm/test/Transforms/JumpTableToSwitch/callee-type-mismatch.ll)
- [llvm/test/Transforms/JumpTableToSwitch/gep-flags.ll](llvm/test/Transforms/JumpTableToSwitch/gep-flags.ll)
- [llvm/test/Transforms/JumpTableToSwitch/ub-calls.ll](llvm/test/Transforms/JumpTableToSwitch/ub-calls.ll)
- [llvm/test/Transforms/LICM/Inputs/thread-model-single.ll](llvm/test/Transforms/LICM/Inputs/thread-model-single.ll)
- [llvm/test/Transforms/LICM/hoist-binop.ll](llvm/test/Transforms/LICM/hoist-binop.ll)
- [llvm/test/Transforms/LICM/promote-single-thread.ll](llvm/test/Transforms/LICM/promote-single-thread.ll)
- [llvm/test/Transforms/LICM/scalar-promote-aa-tags.ll](llvm/test/Transforms/LICM/scalar-promote-aa-tags.ll)
- [llvm/test/Transforms/LoopIdiom/X86/ctlz.ll](llvm/test/Transforms/LoopIdiom/X86/ctlz.ll)
- [llvm/test/Transforms/LoopIdiom/memset-inline-intrinsic.ll](llvm/test/Transforms/LoopIdiom/memset-inline-intrinsic.ll)
- [llvm/test/Transforms/LoopIdiom/right-shift-until-bittest.ll](llvm/test/Transforms/LoopIdiom/right-shift-until-bittest.ll)
- [llvm/test/Transforms/LoopIdiom/strlen.ll](llvm/test/Transforms/LoopIdiom/strlen.ll)
- [llvm/test/Transforms/LoopIdiom/wcslen-align.ll](llvm/test/Transforms/LoopIdiom/wcslen-align.ll)
- [llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll](llvm/test/Transforms/LoopLoadElim/versioning-poison-stride.ll)
- [llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll](llvm/test/Transforms/LoopLoadElim/wrap-predicate-from-dependence-analysis.ll)
- [llvm/test/Transforms/LoopSimplifyCFG/loop-not-in-simplify-form.ll](llvm/test/Transforms/LoopSimplifyCFG/loop-not-in-simplify-form.ll)
- [llvm/test/Transforms/LoopStrengthReduce/AArch64/vscale-fixups.ll](llvm/test/Transforms/LoopStrengthReduce/AArch64/vscale-fixups.ll)
- [llvm/test/Transforms/LoopStrengthReduce/RISCV/loop-exit-equality.ll](llvm/test/Transforms/LoopStrengthReduce/RISCV/loop-exit-equality.ll)
- [llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll](llvm/test/Transforms/LoopStrengthReduce/X86/lcssa-preservation-regression.ll)
- [llvm/test/Transforms/LoopStrengthReduce/pr226063.ll](llvm/test/Transforms/LoopStrengthReduce/pr226063.ll)
- [llvm/test/Transforms/LoopUnroll/AMDGPU/unroll-cost-cmp-select.ll](llvm/test/Transforms/LoopUnroll/AMDGPU/unroll-cost-cmp-select.ll)
- [llvm/test/Transforms/LoopUnroll/X86/pr46430-inseltpoison.ll](llvm/test/Transforms/LoopUnroll/X86/pr46430-inseltpoison.ll)
- [llvm/test/Transforms/LoopUnroll/X86/pr46430.ll](llvm/test/Transforms/LoopUnroll/X86/pr46430.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/AArch64/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/RISCV/strided-access-wide-stride.ll](llvm/test/Transforms/LoopVectorize/RISCV/strided-access-wide-stride.ll)
- [llvm/test/Transforms/LoopVectorize/RISCV/strided-accesses-narrow-iv.ll](llvm/test/Transforms/LoopVectorize/RISCV/strided-accesses-narrow-iv.ll)
- [llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll](llvm/test/Transforms/LoopVectorize/interleaved-accesses-retry-runtime-checks.ll)
- [llvm/test/Transforms/LoopVectorize/intrinsic.ll](llvm/test/Transforms/LoopVectorize/intrinsic.ll)
- [llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll](llvm/test/Transforms/LoopVectorize/non-affine-monotonic-bounds.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll](llvm/test/Transforms/LoopVectorize/version-stride-poison-stride.ll)
- [llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll](llvm/test/Transforms/LoopVectorize/version-stride-trip-count-expansion.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/ctlz-loop.ll](llvm/test/Transforms/PhaseOrdering/X86/ctlz-loop.ll)
- [llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll](llvm/test/Transforms/PhaseOrdering/constraint-eliminiation-interactions.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/multiple_reduction.ll](llvm/test/Transforms/SLPVectorizer/AArch64/multiple_reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/alt-fmul-fadd-cost.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/alt-fmul-fadd-cost.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/complex-mul-fma.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/complex-mul-fma.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/elementwise-coalesced-loads.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/elementwise-coalesced-loads.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/fdiv-afn-reduction.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/fdiv-afn-reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/fma-operand-contract-selection.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/fma-operand-contract-selection.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/fptrunc-f16-stores.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/fptrunc-f16-stores.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/int-reduction-coalesced-loads.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/int-reduction-coalesced-loads.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/ordered-reduction-coalesced-loads.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/ordered-reduction-coalesced-loads.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/ordered-reduction-fma-fusion.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/ordered-reduction-fma-fusion.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/packed-fp32-insert-cost.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/packed-fp32-insert-cost.ll)
- [llvm/test/Transforms/SLPVectorizer/AMDGPU/reassoc-reduction-coalesced-loads.ll](llvm/test/Transforms/SLPVectorizer/AMDGPU/reassoc-reduction-coalesced-loads.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/intrinsic-splat-operands.ll](llvm/test/Transforms/SLPVectorizer/RISCV/intrinsic-splat-operands.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/iss231116.ll](llvm/test/Transforms/SLPVectorizer/RISCV/iss231116.ll)
- [llvm/test/Transforms/SLPVectorizer/X86/udiv-strictfp.ll](llvm/test/Transforms/SLPVectorizer/X86/udiv-strictfp.ll)
- [llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-load.ll](llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-load.ll)
- [llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-store.ll](llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-store.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/nontrivial-unswitch-trivial-select.ll](llvm/test/Transforms/SimpleLoopUnswitch/nontrivial-unswitch-trivial-select.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/pr138509.ll](llvm/test/Transforms/SimpleLoopUnswitch/pr138509.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/pr219510.ll](llvm/test/Transforms/SimpleLoopUnswitch/pr219510.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-header-phi.ll](llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-header-phi.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-parent-dedicated-exits.ll](llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-parent-dedicated-exits.ll)
- [llvm/test/Transforms/SimplifyCFG/AMDGPU/speculate-block-regpressure.ll](llvm/test/Transforms/SimplifyCFG/AMDGPU/speculate-block-regpressure.ll)
- [llvm/test/Transforms/SimplifyCFG/AMDGPU/speculate-block.ll](llvm/test/Transforms/SimplifyCFG/AMDGPU/speculate-block.ll)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-access-analysis.ll.expected)
- [llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected](llvm/test/tools/UpdateTestChecks/update_analyze_test_checks/Inputs/loop-distribute.ll.expected)
- [llvm/unittests/Analysis/ScalarEvolutionTest.cpp](llvm/unittests/Analysis/ScalarEvolutionTest.cpp)
- [polly/lib/Support/SCEVAffinator.cpp](polly/lib/Support/SCEVAffinator.cpp)

</details>



This page documents the infrastructure for loop-level transformations in LLVM, focusing on generic control flow analysis (`LoopInfo`, `CycleInfo`, `UniformityInfo`), loop unrolling, fusion, interchange, rotation, unswitching, and the target-specific cost-modeling interface provided by `TargetTransformInfo` (TTI). These passes rely on precise loop structures, memory dependence analyses, and backend hardware capabilities to drive profitable optimizations.

Sources: [llvm/include/llvm/Support/GenericLoopInfo.h:9-13](), [llvm/include/llvm/ADT/GenericCycleInfo.h:10-24]()

---

## 1. Generic Loop, Cycle, and Uniformity Infrastructure

LLVM provides hierarchical control-flow representations that abstract over standard natural loops, general irreducible cycles, and SIMD/GPU uniformity properties.

- **`LoopInfo` / `LoopInfoBase`**: Identifies natural loops (single-entry cycles) and maintains the nesting tree of loops within a function. It computes loop preheaders, backedges, exit blocks, and nesting depths, enabling passes to reason efficiently about loops [llvm/include/llvm/Analysis/LoopInfo.h:1-50]().

- **`CycleInfo` / `GenericCycleInfo`**: Generalizes loop analysis to cover arbitrary control flow, including irreducible loops and strongly connected components with multiple entries. Cycles form a well-nested forest, where every natural loop corresponds to a unique cycle. These cycles are managed internally through `Cycle` objects and externally via handle wrappers `CycleRef` [llvm/include/llvm/ADT/GenericCycleInfo.h:10-115]().

- **`UniformityInfo` / `GenericSyncDependenceAnalysis`**: Analyzes divergent and uniform values and control flow paths in SPMD contexts such as GPU kernels or vectorized code to identify which program parts are uniform across different instances or lanes [llvm/include/llvm/ADT/Uniformity.h:1-35]().

### Code Entity Bridge: Loop and Cycle Infrastructures

```mermaid
graph TD
  LI["LoopInfoBase<BasicBlock,Loop>"]
  LB["LoopBase<BasicBlock,Loop>"]
  CI["GenericCycleInfo<SSAContext>"]
  GC["GenericCycleInfo::Cycle"]
  CR["CycleRef"]
  UI["UniformityInfo"]

  LI -->|"owns and tracks loops of type"| LB
  CI -->|"internally manages cycles"| GC
  CI -->|"returns handles via"| CR
  UI -->|"depends on"| CI
```

Sources: [llvm/include/llvm/Analysis/LoopInfo.h:1-50](), [llvm/include/llvm/ADT/GenericCycleInfo.h:10-115](), [llvm/include/llvm/ADT/Uniformity.h:1-35]()

---

## 2. Loop Unrolling (`LoopUnrollPass`)

The `LoopUnrollPass` transforms loops by replicating the loop body multiple times, reducing branch overhead and increasing instruction-level parallelism. It relies on loop canonicalization phases such as induction variable recognition and loop simplification.

### Implementation and Strategies

- **Full Unrolling**: When the loop has a constant trip count and the total unrolled code size does not exceed a set threshold (`UnrollThreshold`), the loop is completely unrolled by cloning the loop body iteratively [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:81-83]().

- **Partial Unrolling**: The loop is unrolled by a fixed factor while a residual loop executes the remaining iterations. This is controlled with thresholds like `PartialUnrollingThreshold` allowing a balance between code size and runtime overhead [llvm/include/llvm/CodeGen/BasicTTIImpl.h:71-72]().

- **Runtime Unrolling**: For loops with dynamic trip counts, generated residue loops (epilog or prolog) handle the iterations leftover after unrolling, supporting better runtime performance [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:135-137]().

### Key Functions and Parameters

- `tryToUnrollLoop`: Main interface invoked by the pass manager that examines loop metadata, estimates costs via TTI, and decides unroll factors [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:1118-1120]().

- `computeUnrollCount`: Uses scalar evolution and a budget-analysis heuristic to determine the optimal unroll count, balancing performance gains and code size impact [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:760-762]().

- `UnrollLoop`: Performs the IR transformation, cloning loop blocks, adjusting PHI nodes, updating loop info, and preserving Loop-Closed SSA form (LCSSA) [llvm/lib/Transforms/Utils/LoopUnroll.cpp:286-290]().

Sources: [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:81-140](), [llvm/lib/Transforms/Utils/LoopUnroll.cpp:280-300](), [llvm/include/llvm/CodeGen/BasicTTIImpl.h:71-72]()

---

## 3. Loop Fusion, Interchange, Rotation, and Unswitching

### Loop Fusion and Interchange

- **Loop Fusion**: Using the `FusionCandidate` abstraction, compatible loops with equivalent control-flow are combined into a single loop to improve cache locality and reduce loop overheads [llvm/lib/Transforms/Scalar/LoopFuse.cpp:122-138]().

- **Loop Interchange**: Nested loops are reordered to bring the most performance-critical or cache-sensitive loops innermost. This transform applies a heuristic cost model using `RuleTy` enums like `PerLoopCacheAnalysis` and `ForVectorization` to ensure profitability and legality [llvm/lib/Transforms/Scalar/LoopInterchange.cpp:9-172](). The transform computes a character dependency matrix (`CharMatrix`) to verify legality of interchanges [llvm/lib/Transforms/Scalar/LoopInterchange.cpp:74-82]().

Command-line tunables such as `LoopInterchangeCostThreshold`, `MaxMemInstrRatio`, and `MinLoopNestDepth` control aggressiveness and safety [llvm/lib/Transforms/Scalar/LoopInterchange.cpp:60-98]().

### Loop Rotation and SimpleLoopUnswitch

- **Loop Rotation** converts a header-tested loop into a latch-tested loop with a newly created preheader block. This promotes independence between loop exit conditions and loop body instructions, enabling downstream optimizations such as LICM and vectorization.

- **SimpleLoopUnswitch** performs loop unswitching by hoisting loop-invariant branches outside the loop via body duplication — avoiding costly checks inside each loop iteration [llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp:1-50]().

Sources: [llvm/lib/Transforms/Scalar/LoopFuse.cpp:122-138](), [llvm/lib/Transforms/Scalar/LoopInterchange.cpp:9-172](), [llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp:1-50]()

---

## 4. TargetTransformInfo (TTI) and Target Customizations

The **TargetTransformInfo** (TTI) interface exposes target-specific knowledge about costs and legalities of various IR-level transformations. It provides methods for querying instruction costs, unrolling preferences, vectorization parameters, and hardware loop support. Passes such as loop unrolling and vectorization utilize TTI to guide profitable optimization decisions.

TTI splits responsibilities:
1. **IR-level analysis pass**: Collects needed info.
2. **IR-level transformation interface**: Provides methods for querying codegen models.
3. **Codegen-level implementation**: Implements target-specific hooks.

This interface exposes information directly to IR-level transformations [llvm/include/llvm/Analysis/TargetTransformInfo.h:9-14]().

### Important TTI Structures

- **`HardwareLoopInfo`**: Describes hardware loops supported by the target including loop counters, exit conditions, and nesting legality [llvm/include/llvm/Analysis/TargetTransformInfo.h:102-125]().

- **`MemIntrinsicCostAttributes`**: Represents attributes of memory intrinsics for cost modeling including pointer info, alignment, and mask variability [llvm/include/llvm/Analysis/TargetTransformInfo.h:128-176]().

### Target-Specific TTI Implementations

#### AArch64 TTI (`AArch64TTIImpl`)

- Provides cost models for NEON fixed-length and SVE scalable vector instructions.
- Manages detailed tuning parameters such as SVE tail folding thresholds controlled via a custom `TailFoldingOption` parser supporting configuration flags (`disabled`, `all`, `reductions`, `recurrences`, etc.) [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp:85-174]().
- Adjusts unrolling heuristics with target configuration flags.
- Penalizes calls requiring PSTATE.SM state changes to optimize context switching cost [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp:174-177]().

#### RISC-V TTI (`RISCVTTIImpl`)

- Models costs for vector instructions (RVV) and packed SIMD extensions, computing costs for special opcodes such as `VRGATHER`, `VSLIDEUP`, and reductions (`VREDSUM`) using minimum vector length and LMUL parameters [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp:30-108]().
- Computes integer immediate materialization cost using the `RISCVMatInt` helper, including free zero register materializations [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp:110-131]().

#### AMDGPU TTI (`AMDGPUTTIImpl`)

- Optimizes cost modeling targeted for GPU memory hierarchy (global, local/shared, private/scratch memory).
- Adjusts unroll thresholds and registers promotion parameters based on allocating private/local memory allocations promotable to registers [llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.cpp:114-159]().

### TTI Interaction Flow

```mermaid
sequenceDiagram
    participant Pass as LoopUnrollPass
    participant TTI as TargetTransformInfo
    participant Impl as RISCVTTIImpl
    participant Base as BasicTTIImpl
    
    Pass->>TTI: getUnrollingPreferences(Loop, SE, TTI::Preferences&)
    TTI->>Impl: getUnrollingPreferences(...)
    Impl-->>TTI: Target-specific unroll parameters
    
    Pass->>TTI: getInstructionCost(Instruction, TTI::TargetCostKind)
    TTI->>Impl: getInstructionCost(...)
    alt Target-specific cost available
        Impl-->>TTI: InstructionCost
    else fallback to generic cost
        Impl->>Base: getInstructionCost()
        Base-->>Impl: InstructionCost
        Impl-->>Impl: InstructionCost
        Impl-->>TTI: InstructionCost
    end
    TTI-->>Pass: Final cost and preferences
```

Sources: [llvm/include/llvm/Analysis/TargetTransformInfo.h:9-176](), [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp:85-177](), [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp:30-131](), [llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.cpp:114-159]()

---

## 5. Key Classes Summary

| Class Name            | File Path                                               | Role                                                    |
|-----------------------|---------------------------------------------------------|---------------------------------------------------------|
| `LoopUnrollPass`      | [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp]()      | Entry point for loop unrolling optimization             |
| `LoopInterchange`     | [llvm/lib/Transforms/Scalar/LoopInterchange.cpp]()     | Implements nested loop reordering for cache locality    |
| `GenericCycleInfo`    | [llvm/include/llvm/ADT/GenericCycleInfo.h]()            | Manages cycle representation in CFG including irreducible loops |
| `TargetTransformInfo` | [llvm/include/llvm/Analysis/TargetTransformInfo.h]()   | Interface for querying target-specific costs and legality |
| `RISCVTTIImpl`        | [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.h]()   | RISC-V specific TTI with vector and scalar cost models  |
| `AArch64TTIImpl`      | [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.h]()| AArch64-specific TTI for NEON and SVE cost modeling      |

Sources: [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp](), [llvm/lib/Transforms/Scalar/LoopInterchange.cpp](), [llvm/include/llvm/ADT/GenericCycleInfo.h](), [llvm/include/llvm/Analysis/TargetTransformInfo.h]()

---

## 6. Additional Diagrams

### Bridging Natural Language Concepts to Code Entities in Loop Unrolling

```mermaid
graph TD
  NLLoopUnroll["LoopUnrolling"]
  LoopUnrollPass["LoopUnrollPass"]
  tryToUnrollLoop["tryToUnrollLoop"]
  UnrollLoop["UnrollLoop"]
  TTIInterface["TargetTransformInfo"]
  ImplTTI["RISCVTTIImpl"]
  SE["ScalarEvolution"]

  NLLoopUnroll --> LoopUnrollPass
  LoopUnrollPass --> tryToUnrollLoop
  tryToUnrollLoop --> UnrollLoop
  LoopUnrollPass --> SE
  LoopUnrollPass --> TTIInterface
  TTIInterface --> ImplTTI
```

Sources: [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp:1-173](), [llvm/lib/Transforms/Utils/LoopUnroll.cpp:1-200](), [llvm/include/llvm/Analysis/TargetTransformInfo.h:9-176]()

### Bridging Natural Language Concepts to Code Entities in TargetTransformInfo

```mermaid
graph TD
  NLTTI["TargetTransformInfoInterface"]
  TTIHeader["TargetTransformInfo.h"]
  HardwareLoopInfo["HardwareLoopInfo"]
  MemIntrinsicCostAttributes["MemIntrinsicCostAttributes"]
  AArch64TTI["AArch64TTIImpl"]
  RISCVTTI["RISCVTTIImpl"]
  AMDGPUTTI["AMDGPUTTIImpl"]
  Callers["LoopUnrollPass"]

  NLTTI --> TTIHeader
  TTIHeader --> HardwareLoopInfo
  TTIHeader --> MemIntrinsicCostAttributes
  Callers --> NLTTI
  NLTTI --> AArch64TTI
  NLTTI --> RISCVTTI
  NLTTI --> AMDGPUTTI
```

Sources: [llvm/include/llvm/Analysis/TargetTransformInfo.h:9-176](), [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp:85-177](), [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp:30-131](), [llvm/lib/Target/AMDGPU/AMDGPUTargetTransformInfo.cpp:114-159]()

---

# Page: LLVM Code Generation and Instruction Selection

# LLVM Code Generation and Instruction Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lld/wasm/Writer.cpp](lld/wasm/Writer.cpp)
- [llvm/include/llvm/CodeGen/FunctionLoweringInfo.h](llvm/include/llvm/CodeGen/FunctionLoweringInfo.h)
- [llvm/include/llvm/CodeGen/MachineBasicBlock.h](llvm/include/llvm/CodeGen/MachineBasicBlock.h)
- [llvm/include/llvm/CodeGen/MachineConstantPool.h](llvm/include/llvm/CodeGen/MachineConstantPool.h)
- [llvm/include/llvm/CodeGen/MachineFunction.h](llvm/include/llvm/CodeGen/MachineFunction.h)
- [llvm/include/llvm/IR/EHPersonalities.h](llvm/include/llvm/IR/EHPersonalities.h)
- [llvm/include/llvm/IR/InlineAsm.h](llvm/include/llvm/IR/InlineAsm.h)
- [llvm/include/llvm/MC/MCRegisterInfo.h](llvm/include/llvm/MC/MCRegisterInfo.h)
- [llvm/lib/CodeGen/CodeGenPrepare.cpp](llvm/lib/CodeGen/CodeGenPrepare.cpp)
- [llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp](llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp)
- [llvm/lib/CodeGen/LiveIntervalUnion.cpp](llvm/lib/CodeGen/LiveIntervalUnion.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.cpp](llvm/lib/CodeGen/MIRParser/MILexer.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.h](llvm/lib/CodeGen/MIRParser/MILexer.h)
- [llvm/lib/CodeGen/MIRParser/MIParser.cpp](llvm/lib/CodeGen/MIRParser/MIParser.cpp)
- [llvm/lib/CodeGen/MachineBasicBlock.cpp](llvm/lib/CodeGen/MachineBasicBlock.cpp)
- [llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp](llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp)
- [llvm/lib/CodeGen/MachineSink.cpp](llvm/lib/CodeGen/MachineSink.cpp)
- [llvm/lib/CodeGen/OptimizePHIs.cpp](llvm/lib/CodeGen/OptimizePHIs.cpp)
- [llvm/lib/CodeGen/PHIElimination.cpp](llvm/lib/CodeGen/PHIElimination.cpp)
- [llvm/lib/CodeGen/ProcessImplicitDefs.cpp](llvm/lib/CodeGen/ProcessImplicitDefs.cpp)
- [llvm/lib/CodeGen/RDFGraph.cpp](llvm/lib/CodeGen/RDFGraph.cpp)
- [llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp](llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp)
- [llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp](llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp)
- [llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp](llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp)
- [llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp](llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp)
- [llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp](llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp)
- [llvm/lib/IR/EHPersonalities.cpp](llvm/lib/IR/EHPersonalities.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h)
- [llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp](llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp)
- [llvm/lib/Target/ARM/ARMFrameLowering.cpp](llvm/lib/Target/ARM/ARMFrameLowering.cpp)
- [llvm/lib/Target/ARM/ARMSubtarget.cpp](llvm/lib/Target/ARM/ARMSubtarget.cpp)
- [llvm/lib/Target/XCore/XCoreFrameLowering.cpp](llvm/lib/Target/XCore/XCoreFrameLowering.cpp)
- [llvm/lib/Transforms/IPO/SampleProfile.cpp](llvm/lib/Transforms/IPO/SampleProfile.cpp)
- [llvm/lib/Transforms/Scalar/GVNHoist.cpp](llvm/lib/Transforms/Scalar/GVNHoist.cpp)
- [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp](llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp)
- [llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp](llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp)
- [llvm/lib/Transforms/Scalar/SROA.cpp](llvm/lib/Transforms/Scalar/SROA.cpp)
- [llvm/lib/Transforms/Utils/StripGCRelocates.cpp](llvm/lib/Transforms/Utils/StripGCRelocates.cpp)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir)
- [llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir](llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir)
- [llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir](llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir)
- [llvm/test/CodeGen/MIR/Generic/basic-blocks.mir](llvm/test/CodeGen/MIR/Generic/basic-blocks.mir)
- [llvm/test/CodeGen/MIR/Generic/fp-infinity.mir](llvm/test/CodeGen/MIR/Generic/fp-infinity.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir)
- [llvm/test/CodeGen/WebAssembly/function-bitcasts.ll](llvm/test/CodeGen/WebAssembly/function-bitcasts.ll)
- [llvm/test/CodeGen/X86/phi-elimination-dead-def.mir](llvm/test/CodeGen/X86/phi-elimination-dead-def.mir)
- [llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir](llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir)
- [llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir](llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir)
- [llvm/test/CodeGen/X86/statepoint-relocate-eh.ll](llvm/test/CodeGen/X86/statepoint-relocate-eh.ll)
- [llvm/test/TableGen/RegClassByHwMode.td](llvm/test/TableGen/RegClassByHwMode.td)
- [llvm/test/TableGen/RegisterClassCopyCost.td](llvm/test/TableGen/RegisterClassCopyCost.td)
- [llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td](llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td)
- [llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td](llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td)
- [llvm/test/TableGen/getRegClassFromMatchKind.td](llvm/test/TableGen/getRegClassFromMatchKind.td)
- [llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll](llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll)
- [llvm/test/Transforms/SROA/load-store-overlap.ll](llvm/test/Transforms/SROA/load-store-overlap.ll)
- [llvm/test/Transforms/Util/strip-gc-relocates.ll](llvm/test/Transforms/Util/strip-gc-relocates.ll)
- [llvm/test/Verifier/gc_relocate_type.ll](llvm/test/Verifier/gc_relocate_type.ll)
- [llvm/unittests/CodeGen/MachineInstrTest.cpp](llvm/unittests/CodeGen/MachineInstrTest.cpp)
- [llvm/utils/TableGen/AsmMatcherEmitter.cpp](llvm/utils/TableGen/AsmMatcherEmitter.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.cpp](llvm/utils/TableGen/Common/CodeGenRegisters.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.h](llvm/utils/TableGen/Common/CodeGenRegisters.h)
- [llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp](llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp)
- [llvm/utils/TableGen/DXILEmitter.cpp](llvm/utils/TableGen/DXILEmitter.cpp)
- [llvm/utils/TableGen/RegisterBankEmitter.cpp](llvm/utils/TableGen/RegisterBankEmitter.cpp)
- [llvm/utils/TableGen/RegisterInfoEmitter.cpp](llvm/utils/TableGen/RegisterInfoEmitter.cpp)
- [mlir/lib/TableGen/Attribute.cpp](mlir/lib/TableGen/Attribute.cpp)
- [mlir/lib/TableGen/Builder.cpp](mlir/lib/TableGen/Builder.cpp)
- [mlir/lib/TableGen/Property.cpp](mlir/lib/TableGen/Property.cpp)
- [mlir/lib/TableGen/Type.cpp](mlir/lib/TableGen/Type.cpp)

</details>



## Purpose and Scope

This page documents LLVM's code generation infrastructure that transforms target-independent LLVM IR into target-specific machine instructions. It covers the instruction selection phase, which sits between LLVM IR optimization (see [LLVM Optimization Infrastructure](#3)) and the target-specific backends (see [Target Backends](#5)).

The material focuses on:
- The SelectionDAG instruction selection framework (the mature and most widely used path).
- The GlobalISel alternative instruction selection framework.
- Type and operation legalization mechanisms.
- The `TargetLowering` interface for target-specific customization.
- The AsmPrinter for emitting assembly or object files.
- Target machine and pass pipeline construction (`CodeGenPassBuilder`, `PassRegistry.def`).

For details on specific optimizations within SelectionDAG, see [SelectionDAG and Target Lowering Framework](#4.1). For details on the GlobalISel pipeline and post-selection passes, see [GlobalISel and Machine-Level Passes](#4.2).

Sources: `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12](), [llvm/include/llvm/Target/TargetMachine.h:8-20]()`

## Code Generation Pipeline Overview

The code generation pipeline transforms optimized LLVM IR into machine code through several distinct phases. LLVM provides two primary instruction selection frameworks: SelectionDAG (the mature, production path) and GlobalISel (an alternative designed for performance and flexibility). Target machines construct their pass pipelines using `CodeGenPassBuilder` and register passes via `PassRegistry.def` `[llvm/lib/Passes/CodeGenPassBuilder.cpp:1-16]`.

### Pipeline Flow and Code Entities

The following diagram maps the high-level compilation flow to the specific C++ classes and files responsible for each stage.

```mermaid
graph TB
    IR["LLVMIR<br/>(Optimized Module)"]
    
    subgraph "Instruction Selection Phase"
        SELDAG_PATH["SelectionDAGPath"]
        GISEL_PATH["GlobalISelPath"]
    end
    
    subgraph "SelectionDAG Pipeline"
        BUILDER["SelectionDAGBuilder::visitInstruction<br/>[SelectionDAGBuilder.cpp:1-12]"]
        INIT_DAG["InitialDAG<br/>(ISD Opcodes)<br/>[ISDOpcodes.h]"]
        COMBINE1["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        TYPE_LEG["TypeLegalization<br/>DAGTypeLegalizer<br/>[LegalizeTypes.h]"]
        COMBINE2["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        OP_LEG["OperationLegalization<br/>LegalizeOp<br/>[LegalizeDAG.cpp]"]
        COMBINE3["DAGCombiner::run<br/>[DAGCombiner.cpp]"]
        ISEL["SelectionDAGISel::SelectCode<br/>[SelectionDAGISel.cpp]"]
    end
    
    subgraph "GlobalISel Pipeline"
        IRXLATOR["IRTranslator<br/>[IRTranslator.cpp:1-12]"]
        LEGALIZER["Legalizer<br/>[Legalizer.h]"]
        REGBANK["RegBankSelect<br/>[RegBankSelect.h]"]
        INSTSEL["InstructionSelect<br/>[InstructionSelect.h]"]
    end
    
    subgraph "Common Backend"
        MIR["MachineIR<br/>(MachineInstr)<br/>[MachineInstr.h]"]
        REGALLOC["RegisterAllocation<br/>(RegAllocFast)<br/>[RegAllocFast.cpp:1-24]"]
        ASMPRINTER["AsmPrinter::runOnMachineFunction<br/>[AsmPrinter.cpp:87-87]"]
        MCODE["MachineCode / Assembly"]
    end
    
    IR --> SELDAG_PATH
    IR --> GISEL_PATH
    
    SELDAG_PATH --> BUILDER
    BUILDER --> INIT_DAG
    INIT_DAG --> COMBINE1
    COMBINE1 --> TYPE_LEG
    TYPE_LEG --> COMBINE2
    COMBINE2 --> OP_LEG
    OP_LEG --> COMBINE3
    COMBINE3 --> ISEL
    
    GISEL_PATH --> IRXLATOR
    IRXLATOR --> LEGALIZER
    LEGALIZER --> REGBANK
    REGBANK --> INSTSEL
    
    ISEL --> MIR
    INSTSEL --> MIR
    MIR --> REGALLOC
    REGALLOC --> ASMPRINTER
    ASMPRINTER --> MCODE
```

Sources: `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12](), [llvm/lib/CodeGen/RegAllocFast.cpp:1-24](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87]()`

### Pass Pipeline Construction and Target Machine

The target machine infrastructure orchestrates how target-specific passes and pipeline builders (`CodeGenPassBuilder`) configure the backend flow. Target initializations register their target-specific passes via `PassRegistry.def` `[llvm/include/llvm/Passes/MachinePassRegistry.def]()` and helper functions such as `initializeGlobalISel()` `[llvm/include/llvm/InitializePasses.h:48-48]()` and target-specific pass initializers as seen in `RISCVTargetMachine.cpp` `[llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154]()`. The `TargetPassConfig` class `[llvm/lib/CodeGen/TargetPassConfig.cpp:14-14]()` is responsible for adding target-specific passes to the pipeline.

Sources: `[llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154](), [llvm/include/llvm/Passes/MachinePassRegistry.def](), [llvm/include/llvm/InitializePasses.h:48-48](), [llvm/lib/CodeGen/TargetPassConfig.cpp:14-14]()`

## SelectionDAG Framework

SelectionDAG represents computation as a directed acyclic graph (DAG) of operations. This representation allows the compiler to perform optimizations that are difficult at the IR level, such as combining multiple operations into a single complex machine instruction. For full details on the inner workings of SelectionDAG, DAG construction, and LegalizeDAG, see [SelectionDAG and Target Lowering Framework](#4.1).

### Key Classes and Data Structures

The `SelectionDAG` class manages the lifecycle of nodes and provides common subexpression elimination (CSE) via a `FoldingSet` and `SDNodeKey`.

| Class | File Path | Role |
|-------|-----------|------|
| `SelectionDAG` | `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp]()` | Main container for the DAG and node factory. |
| `SDNode` | `[llvm/include/llvm/CodeGen/SelectionDAGNodes.h]()` | A node in the DAG representing an operation or value. |
| `SDValue` | `[llvm/include/llvm/CodeGen/SelectionDAGNodes.h]()` | A wrapper around `SDNode*` and a result index, representing an edge. |
| `SelectionDAGBuilder` | `[llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12]()` | Translates LLVM IR into the initial DAG. |
| `TargetLowering` | `[llvm/include/llvm/CodeGen/TargetLowering.h]()` | Interface for target-specific lowering and legalization rules. |

Sources: `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp](), [llvm/include/llvm/CodeGen/SelectionDAGNodes.h](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp:1-12](), [llvm/include/llvm/CodeGen/TargetLowering.h]()`

### SelectionDAGBuilder: IR to DAG Translation

The `SelectionDAGBuilder` translates LLVM IR instructions into `ISD` opcodes (e.g., `ISD::ADD`, `ISD::LOAD`). For operations not natively supported by the target, it may emit runtime library calls using `TargetLowering::makeLibCall`. It handles complex logic such as tail call positioning and parameter mapping to callee-saved registers.

Sources: `[llvm/lib/Target/AMDGPU/AMDGPULibCalls.cpp:1-12]()`

### DAG Combining and Legalization

The `DAGCombiner` performs peephole optimizations at multiple stages of the pipeline, including before and after legalization. Legalization ensures that the DAG only contains types and operations that the target hardware can execute.

- **Type Legalization**: Handled by `DAGTypeLegalizer`, which promotes or expands integer types and splits or scalarizes vector types.
- **Operation Legalization**: Controlled by `TargetLowering::LegalizeAction` (Legal, Promote, Expand, LibCall, Custom). Integer promotion converts illegal types to larger registers, while vector legalization unrolls or custom-lowers unsupported vector ops.

For more detail, see [SelectionDAG and Target Lowering Framework](#4.1).

Sources: `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp]()`

## Instruction Selection and TableGen

The final step of the SelectionDAG path is instruction selection, where legalized `ISD` nodes are replaced with target-specific `MachineInstr` nodes.

### TableGen Matcher Infrastructure and Code Mapping

The instruction selector is largely generated from TableGen descriptions (`.td` files). These files define patterns that map DAG subtrees to machine instructions. Runtime libcalls and target predicates are also described via TableGen files like `RuntimeLibcalls.td`.

```mermaid
graph TD
    subgraph "TableGen Input"
        PAT["PatternISDADD<br/>[TargetSelectionDAG.td]"]
        INST["TargetInstructionX86ADD32rr<br/>[X86InstrInfo.td]"]
    end
    
    subgraph "TableGen Backend"
        GEN["DAGISelMatcherGen<br/>[DAGISelMatcherGen.cpp]"]
        EMIT["MatcherTableEmitter<br/>[DAGISelMatcherEmitter.cpp]"]
    end
    
    subgraph "Runtime Selection"
        TABLE["MatcherBytecodeTable<br/>(X86GenDAGISel.inc)"]
        ISEL["SelectionDAGISel::SelectCode<br/>[SelectionDAGISel.cpp]"]
    end
    
    PAT --> GEN
    INST --> GEN
    GEN --> EMIT
    EMIT --> TABLE
    TABLE --> ISEL
```

Sources: `[llvm/utils/TableGen/RegisterInfoEmitter.cpp:70-123](), [llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp:1-12]()`

### Pattern Matching with SDPatternMatch

For C++-based lowering and combines, the `SDPatternMatch` namespace provides a declarative API for matching DAG structures. This allows for concise matching of constants, splat vectors, and complex nested nodes.

Sources: `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp]()`

## GlobalISel Alternative Path

GlobalISel is designed to be faster and more modular than SelectionDAG. It works on the entire function at once and avoids the complex DAG representation in favor of Generic Machine IR (GMIR).

- **IRTranslator**: Converts LLVM IR to GMIR `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12]()`.
- **Legalizer**: Transforms GMIR to use only target-supported types and operations `[llvm/lib/CodeGen/GlobalISel/Legalizer.h]()`.
- **RegBankSelect**: Assigns virtual registers to register banks `[llvm/lib/CodeGen/GlobalISel/RegBankSelect.h]()`.
- **InstructionSelect**: Replaces generic opcodes with target instructions `[llvm/lib/CodeGen/GlobalISel/InstructionSelect.h]()`.

For more detail on GlobalISel passes, combine rules, and legalizer info, see [GlobalISel and Machine-Level Passes](#4.2).

Sources: `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:1-12](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:22-25]()`

## Register Allocation, Rematerialization, and the AsmPrinter

Once instruction selection produces machine instructions (`MachineInstr`) referencing virtual registers, the register allocator (`RegAllocRegistry`, `LiveIntervals`) maps virtual registers to physical registers. The `RegAllocFast` class `[llvm/lib/CodeGen/RegAllocFast.cpp:1-24]()` is an example of a fast register allocator. When register pressure is high, the rematerialization pass recomputes values instead of spilling them to stack slots.

The `AsmPrinter` class `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12]()` is the final stage of the code generation pipeline. It translates `MachineInstr` objects into assembly language or object code via the `MCStreamer` interface `[llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87]()`. It handles target-specific assembly syntax and emits debug information and other metadata. For example, `RISCVAsmPrinter` `[llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:59-59]()` is the RISC-V specific implementation.

Sources: `[llvm/lib/CodeGen/RegAllocFast.cpp:1-24](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-12](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:87-87](), [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:59-59]()`

## Target Customization: TargetLowering

The `TargetLowering` class is the central point for a backend to describe its capabilities to the instruction selectors.

- **Operation Actions**: Targets specify how to handle opcodes (e.g., `ISD::SHL`, `ISD::MUL`) for specific `EVT` types.
- **Libcall Mapping**: Defines which runtime library functions correspond to illegal operations using `RuntimeLibcalls.td` definitions.
- **Cost Modeling**: Provides thresholds for operations like `memset` or `memcpy` expansion via the `MemOp` structure.

Sources: `[llvm/include/llvm/CodeGen/TargetLowering.h]()`

---

### Related Pages
- [SelectionDAG and Target Lowering Framework](#4.1) — Detailed look at DAG nodes, combining, and legalization.
- [GlobalISel and Machine-Level Passes](#4.2) — Detailed look at the GlobalISel pipeline and post-RA passes.
- [Target Backends](#5) — Target-specific implementations of the `TargetLowering` and `AsmPrinter` interfaces.

---

# Page: SelectionDAG and Target Lowering Framework

# SelectionDAG and Target Lowering Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/veclib-darwin-libsystem-m.c](clang/test/CodeGen/veclib-darwin-libsystem-m.c)
- [flang/test/Lower/target-features-ppc.f90](flang/test/Lower/target-features-ppc.f90)
- [llvm/docs/GlobalISel/MIRPatterns.md](llvm/docs/GlobalISel/MIRPatterns.md)
- [llvm/docs/ProgrammersManual.md](llvm/docs/ProgrammersManual.md)
- [llvm/include/llvm/ADT/FoldingSet.h](llvm/include/llvm/ADT/FoldingSet.h)
- [llvm/include/llvm/Analysis/VecFuncs.def](llvm/include/llvm/Analysis/VecFuncs.def)
- [llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutor.h](llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutor.h)
- [llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutorImpl.h](llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutorImpl.h)
- [llvm/include/llvm/CodeGen/GlobalISel/GenericMachineInstrs.h](llvm/include/llvm/CodeGen/GlobalISel/GenericMachineInstrs.h)
- [llvm/include/llvm/CodeGen/ISDOpcodes.h](llvm/include/llvm/CodeGen/ISDOpcodes.h)
- [llvm/include/llvm/CodeGen/SDPatternMatch.h](llvm/include/llvm/CodeGen/SDPatternMatch.h)
- [llvm/include/llvm/CodeGen/SelectionDAG.h](llvm/include/llvm/CodeGen/SelectionDAG.h)
- [llvm/include/llvm/CodeGen/SelectionDAGNodes.h](llvm/include/llvm/CodeGen/SelectionDAGNodes.h)
- [llvm/include/llvm/CodeGen/TargetLowering.h](llvm/include/llvm/CodeGen/TargetLowering.h)
- [llvm/include/llvm/CodeGen/ValueTypes.h](llvm/include/llvm/CodeGen/ValueTypes.h)
- [llvm/include/llvm/IR/RuntimeLibcalls.h](llvm/include/llvm/IR/RuntimeLibcalls.h)
- [llvm/include/llvm/IR/RuntimeLibcalls.td](llvm/include/llvm/IR/RuntimeLibcalls.td)
- [llvm/include/llvm/IR/RuntimeLibcallsImpl.td](llvm/include/llvm/IR/RuntimeLibcallsImpl.td)
- [llvm/include/llvm/Support/TypeSize.h](llvm/include/llvm/Support/TypeSize.h)
- [llvm/include/llvm/Target/TargetSelectionDAG.td](llvm/include/llvm/Target/TargetSelectionDAG.td)
- [llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp](llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeDAG.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeDAG.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeFloatTypes.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeFloatTypes.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeIntegerTypes.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeIntegerTypes.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h](llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeTypesGeneric.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeTypesGeneric.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeVectorOps.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeVectorOps.cpp)
- [llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp](llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGDumper.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGDumper.cpp)
- [llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp](llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp)
- [llvm/lib/CodeGen/TargetLoweringBase.cpp](llvm/lib/CodeGen/TargetLoweringBase.cpp)
- [llvm/lib/CodeGen/ValueTypes.cpp](llvm/lib/CodeGen/ValueTypes.cpp)
- [llvm/lib/IR/RuntimeLibcalls.cpp](llvm/lib/IR/RuntimeLibcalls.cpp)
- [llvm/lib/Support/FoldingSet.cpp](llvm/lib/Support/FoldingSet.cpp)
- [llvm/lib/Target/PowerPC/PPC.td](llvm/lib/Target/PowerPC/PPC.td)
- [llvm/lib/Target/PowerPC/PPCFeatures.td](llvm/lib/Target/PowerPC/PPCFeatures.td)
- [llvm/lib/Target/PowerPC/PPCISelLowering.cpp](llvm/lib/Target/PowerPC/PPCISelLowering.cpp)
- [llvm/lib/Target/PowerPC/PPCISelLowering.h](llvm/lib/Target/PowerPC/PPCISelLowering.h)
- [llvm/lib/Target/PowerPC/PPCProcessors.td](llvm/lib/Target/PowerPC/PPCProcessors.td)
- [llvm/lib/Target/PowerPC/PPCRegisterInfo.td](llvm/lib/Target/PowerPC/PPCRegisterInfo.td)
- [llvm/test/Analysis/CostModel/AArch64/loop_dependence_mask.ll](llvm/test/Analysis/CostModel/AArch64/loop_dependence_mask.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/combine-integer.mir](llvm/test/CodeGen/AArch64/GlobalISel/combine-integer.mir)
- [llvm/test/CodeGen/AArch64/abd-combine.ll](llvm/test/CodeGen/AArch64/abd-combine.ll)
- [llvm/test/CodeGen/AArch64/abds-neg.ll](llvm/test/CodeGen/AArch64/abds-neg.ll)
- [llvm/test/CodeGen/AArch64/abds.ll](llvm/test/CodeGen/AArch64/abds.ll)
- [llvm/test/CodeGen/AArch64/abdu-neg.ll](llvm/test/CodeGen/AArch64/abdu-neg.ll)
- [llvm/test/CodeGen/AArch64/abdu.ll](llvm/test/CodeGen/AArch64/abdu.ll)
- [llvm/test/CodeGen/AArch64/dag-combine-concat-vectors.ll](llvm/test/CodeGen/AArch64/dag-combine-concat-vectors.ll)
- [llvm/test/CodeGen/AArch64/dereferenceable-metadata-mmo.ll](llvm/test/CodeGen/AArch64/dereferenceable-metadata-mmo.ll)
- [llvm/test/CodeGen/AArch64/fp-veclib-expansion.ll](llvm/test/CodeGen/AArch64/fp-veclib-expansion.ll)
- [llvm/test/CodeGen/AArch64/fptrunc.ll](llvm/test/CodeGen/AArch64/fptrunc.ll)
- [llvm/test/CodeGen/AArch64/get-active-lane-mask-extract-nosve.ll](llvm/test/CodeGen/AArch64/get-active-lane-mask-extract-nosve.ll)
- [llvm/test/CodeGen/AArch64/mask-beforefirst-sve.ll](llvm/test/CodeGen/AArch64/mask-beforefirst-sve.ll)
- [llvm/test/CodeGen/AArch64/mask-beforefirst.ll](llvm/test/CodeGen/AArch64/mask-beforefirst.ll)
- [llvm/test/CodeGen/AArch64/mem-cache-hint-dag-combine.ll](llvm/test/CodeGen/AArch64/mem-cache-hint-dag-combine.ll)
- [llvm/test/CodeGen/AArch64/neon-abd.ll](llvm/test/CodeGen/AArch64/neon-abd.ll)
- [llvm/test/CodeGen/AArch64/neon-get-active-lane-mask.ll](llvm/test/CodeGen/AArch64/neon-get-active-lane-mask.ll)
- [llvm/test/CodeGen/AArch64/neon-insert-sve-elt.ll](llvm/test/CodeGen/AArch64/neon-insert-sve-elt.ll)
- [llvm/test/CodeGen/AArch64/partial-reduce-non-power-of-two-elts.ll](llvm/test/CodeGen/AArch64/partial-reduce-non-power-of-two-elts.ll)
- [llvm/test/CodeGen/AArch64/pr88966.ll](llvm/test/CodeGen/AArch64/pr88966.ll)
- [llvm/test/CodeGen/AArch64/sve-bf-constrained-intrinsics.ll](llvm/test/CodeGen/AArch64/sve-bf-constrained-intrinsics.ll)
- [llvm/test/CodeGen/AArch64/sve-extract-scalar-to-vector.ll](llvm/test/CodeGen/AArch64/sve-extract-scalar-to-vector.ll)
- [llvm/test/CodeGen/AArch64/sve-unaligned-load-store-strict-align.ll](llvm/test/CodeGen/AArch64/sve-unaligned-load-store-strict-align.ll)
- [llvm/test/CodeGen/AArch64/sve-vector-unroll.ll](llvm/test/CodeGen/AArch64/sve-vector-unroll.ll)
- [llvm/test/CodeGen/AArch64/trunc-to-tbl.ll](llvm/test/CodeGen/AArch64/trunc-to-tbl.ll)
- [llvm/test/CodeGen/AArch64/vselect-widen-mask-tree.ll](llvm/test/CodeGen/AArch64/vselect-widen-mask-tree.ll)
- [llvm/test/CodeGen/AMDGPU/i128-add-carry-chain.ll](llvm/test/CodeGen/AMDGPU/i128-add-carry-chain.ll)
- [llvm/test/CodeGen/AMDGPU/idot4u.ll](llvm/test/CodeGen/AMDGPU/idot4u.ll)
- [llvm/test/CodeGen/AMDGPU/idot8s.ll](llvm/test/CodeGen/AMDGPU/idot8s.ll)
- [llvm/test/CodeGen/AMDGPU/idot8u.ll](llvm/test/CodeGen/AMDGPU/idot8u.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.load.bf16.xfail.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.load.bf16.xfail.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.load.lds.gfx950.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.load.lds.gfx950.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.store.bf16.xfail.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.store.bf16.xfail.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.store.nxv2i32.fail.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.raw.ptr.buffer.store.nxv2i32.fail.ll)
- [llvm/test/CodeGen/AMDGPU/vector-reduce-fmaximum.ll](llvm/test/CodeGen/AMDGPU/vector-reduce-fmaximum.ll)
- [llvm/test/CodeGen/AMDGPU/vector-reduce-fminimum.ll](llvm/test/CodeGen/AMDGPU/vector-reduce-fminimum.ll)
- [llvm/test/CodeGen/AMDGPU/vector-reduce-umax.ll](llvm/test/CodeGen/AMDGPU/vector-reduce-umax.ll)
- [llvm/test/CodeGen/AMDGPU/vector-reduce-umin.ll](llvm/test/CodeGen/AMDGPU/vector-reduce-umin.ll)
- [llvm/test/CodeGen/ARM/abdu.ll](llvm/test/CodeGen/ARM/abdu.ll)
- [llvm/test/CodeGen/Generic/replace-intrinsics-with-veclib-darwin-libsystem-m.ll](llvm/test/CodeGen/Generic/replace-intrinsics-with-veclib-darwin-libsystem-m.ll)
- [llvm/test/CodeGen/Mips/msa/f16vec-insertelement.ll](llvm/test/CodeGen/Mips/msa/f16vec-insertelement.ll)
- [llvm/test/CodeGen/NVPTX/atomicrmw-v1-type-legalization.ll](llvm/test/CodeGen/NVPTX/atomicrmw-v1-type-legalization.ll)
- [llvm/test/CodeGen/NVPTX/cache-hint-transforms.ll](llvm/test/CodeGen/NVPTX/cache-hint-transforms.ll)
- [llvm/test/CodeGen/NVPTX/cache-hint-unaligned-store-aa.ll](llvm/test/CodeGen/NVPTX/cache-hint-unaligned-store-aa.ll)
- [llvm/test/CodeGen/NVPTX/f128-no-libcall-error.ll](llvm/test/CodeGen/NVPTX/f128-no-libcall-error.ll)
- [llvm/test/CodeGen/NVPTX/fenv-no-libcall-error.ll](llvm/test/CodeGen/NVPTX/fenv-no-libcall-error.ll)
- [llvm/test/CodeGen/NVPTX/fp128-compare-no-libcall-error.ll](llvm/test/CodeGen/NVPTX/fp128-compare-no-libcall-error.ll)
- [llvm/test/CodeGen/NVPTX/i8x4-instructions.ll](llvm/test/CodeGen/NVPTX/i8x4-instructions.ll)
- [llvm/test/CodeGen/PowerPC/abdu-neg.ll](llvm/test/CodeGen/PowerPC/abdu-neg.ll)
- [llvm/test/CodeGen/PowerPC/atomics.ll](llvm/test/CodeGen/PowerPC/atomics.ll)
- [llvm/test/CodeGen/PowerPC/scalar_cmp.ll](llvm/test/CodeGen/PowerPC/scalar_cmp.ll)
- [llvm/test/CodeGen/PowerPC/scmp.ll](llvm/test/CodeGen/PowerPC/scmp.ll)
- [llvm/test/CodeGen/RISCV/abds-neg.ll](llvm/test/CodeGen/RISCV/abds-neg.ll)
- [llvm/test/CodeGen/RISCV/abdu-neg.ll](llvm/test/CodeGen/RISCV/abdu-neg.ll)
- [llvm/test/CodeGen/RISCV/abdu.ll](llvm/test/CodeGen/RISCV/abdu.ll)
- [llvm/test/CodeGen/RISCV/mem-cache-hint-legalize-types.ll](llvm/test/CodeGen/RISCV/mem-cache-hint-legalize-types.ll)
- [llvm/test/CodeGen/RISCV/rvv/fixed-vectors-mask-beforefirst.ll](llvm/test/CodeGen/RISCV/rvv/fixed-vectors-mask-beforefirst.ll)
- [llvm/test/CodeGen/RISCV/rvv/insertelt-fp-soft-promote.ll](llvm/test/CodeGen/RISCV/rvv/insertelt-fp-soft-promote.ll)
- [llvm/test/CodeGen/SystemZ/soft-float-05.ll](llvm/test/CodeGen/SystemZ/soft-float-05.ll)
- [llvm/test/CodeGen/X86/abds-neg.ll](llvm/test/CodeGen/X86/abds-neg.ll)
- [llvm/test/CodeGen/X86/abds-vector-128.ll](llvm/test/CodeGen/X86/abds-vector-128.ll)
- [llvm/test/CodeGen/X86/abdu-neg.ll](llvm/test/CodeGen/X86/abdu-neg.ll)
- [llvm/test/CodeGen/X86/abdu-vector-128.ll](llvm/test/CodeGen/X86/abdu-vector-128.ll)
- [llvm/test/CodeGen/X86/abdu.ll](llvm/test/CodeGen/X86/abdu.ll)
- [llvm/test/CodeGen/X86/addcarry.ll](llvm/test/CodeGen/X86/addcarry.ll)
- [llvm/test/CodeGen/X86/avx512-mask-op.ll](llvm/test/CodeGen/X86/avx512-mask-op.ll)
- [llvm/test/CodeGen/X86/bitcast-int-to-vector-bool-sext.ll](llvm/test/CodeGen/X86/bitcast-int-to-vector-bool-sext.ll)
- [llvm/test/CodeGen/X86/combine-addo.ll](llvm/test/CodeGen/X86/combine-addo.ll)
- [llvm/test/CodeGen/X86/combine-mul.ll](llvm/test/CodeGen/X86/combine-mul.ll)
- [llvm/test/CodeGen/X86/combine-mulo.ll](llvm/test/CodeGen/X86/combine-mulo.ll)
- [llvm/test/CodeGen/X86/combine-subo.ll](llvm/test/CodeGen/X86/combine-subo.ll)
- [llvm/test/CodeGen/X86/mask-beforefirst.ll](llvm/test/CodeGen/X86/mask-beforefirst.ll)
- [llvm/test/CodeGen/X86/mem-cache-hint-dag-combine-i386.ll](llvm/test/CodeGen/X86/mem-cache-hint-dag-combine-i386.ll)
- [llvm/test/CodeGen/X86/mem-cache-hint-dag-combine.ll](llvm/test/CodeGen/X86/mem-cache-hint-dag-combine.ll)
- [llvm/test/CodeGen/X86/ppcf128-expand-no-libcall-error.ll](llvm/test/CodeGen/X86/ppcf128-expand-no-libcall-error.ll)
- [llvm/test/CodeGen/X86/pr120906.ll](llvm/test/CodeGen/X86/pr120906.ll)
- [llvm/test/CodeGen/X86/pr161013.ll](llvm/test/CodeGen/X86/pr161013.ll)
- [llvm/test/CodeGen/X86/smul_fix_sat_constants.ll](llvm/test/CodeGen/X86/smul_fix_sat_constants.ll)
- [llvm/test/CodeGen/X86/vselect-widen-mask-tree.ll](llvm/test/CodeGen/X86/vselect-widen-mask-tree.ll)
- [llvm/test/LTO/Resolution/X86/libcall-in-tu.ll](llvm/test/LTO/Resolution/X86/libcall-in-tu.ll)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/builtin-pattern-errors.td](llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/builtin-pattern-errors.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/match-table-hasoneuse.td](llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/match-table-hasoneuse.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/match-table-imms.td](llvm/test/TableGen/GlobalISelCombinerEmitter/match-table-imms.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/match-table.td](llvm/test/TableGen/GlobalISelCombinerEmitter/match-table.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-errors.td](llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-errors.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-parsing.td](llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-parsing.td)
- [llvm/test/TableGen/GlobalISelEmitter/CustomPredicate.td](llvm/test/TableGen/GlobalISelEmitter/CustomPredicate.td)
- [llvm/test/TableGen/GlobalISelEmitter/GlobalISelEmitter.td](llvm/test/TableGen/GlobalISelEmitter/GlobalISelEmitter.td)
- [llvm/test/TableGen/GlobalISelEmitter/MatchTableOptimizerTypes.td](llvm/test/TableGen/GlobalISelEmitter/MatchTableOptimizerTypes.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-bad-library-name-error.td](llvm/test/TableGen/RuntimeLibcallEmitter-bad-library-name-error.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-calling-conv.td](llvm/test/TableGen/RuntimeLibcallEmitter-calling-conv.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-by-name.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-by-name.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-default-cc.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-default-cc.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-dispatch.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-dispatch.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-exclusion.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-exclusion.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-grouping.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-grouping.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-isolated.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-isolated.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-name-merge.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-name-merge.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-library-unreferenced.td](llvm/test/TableGen/RuntimeLibcallEmitter-library-unreferenced.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter-vector-mask-argument.td](llvm/test/TableGen/RuntimeLibcallEmitter-vector-mask-argument.td)
- [llvm/test/TableGen/RuntimeLibcallEmitter.td](llvm/test/TableGen/RuntimeLibcallEmitter.td)
- [llvm/test/TableGen/address-space-patfrags.td](llvm/test/TableGen/address-space-patfrags.td)
- [llvm/test/Transforms/AtomicExpand/PowerPC/weak-cmpxchg-fence-placement.ll](llvm/test/Transforms/AtomicExpand/PowerPC/weak-cmpxchg-fence-placement.ll)
- [llvm/test/Transforms/LoopVectorize/X86/amdlibm-calls-finite.ll](llvm/test/Transforms/LoopVectorize/X86/amdlibm-calls-finite.ll)
- [llvm/test/Transforms/LoopVectorize/X86/amdlibm-calls.ll](llvm/test/Transforms/LoopVectorize/X86/amdlibm-calls.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/aix.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/aix.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/basic.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/basic.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/darwin.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/darwin.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/emscripten.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/emscripten.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/long-double-module-flag.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/long-double-module-flag.ll)
- [llvm/test/Transforms/Util/DeclareRuntimeLibcalls/xcore.ll](llvm/test/Transforms/Util/DeclareRuntimeLibcalls/xcore.ll)
- [llvm/test/Transforms/Util/add-TLI-mappings.ll](llvm/test/Transforms/Util/add-TLI-mappings.ll)
- [llvm/unittests/ADT/FoldingSet.cpp](llvm/unittests/ADT/FoldingSet.cpp)
- [llvm/unittests/CodeGen/SelectionDAGPatternMatchTest.cpp](llvm/unittests/CodeGen/SelectionDAGPatternMatchTest.cpp)
- [llvm/unittests/IR/RuntimeLibcallsTest.cpp](llvm/unittests/IR/RuntimeLibcallsTest.cpp)
- [llvm/utils/TableGen/Basic/RuntimeLibcalls.cpp](llvm/utils/TableGen/Basic/RuntimeLibcalls.cpp)
- [llvm/utils/TableGen/Basic/RuntimeLibcalls.h](llvm/utils/TableGen/Basic/RuntimeLibcalls.h)
- [llvm/utils/TableGen/Basic/RuntimeLibcallsEmitter.cpp](llvm/utils/TableGen/Basic/RuntimeLibcallsEmitter.cpp)
- [llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.cpp](llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.cpp)
- [llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.h](llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.h)
- [llvm/utils/TableGen/Common/GlobalISel/Patterns.h](llvm/utils/TableGen/Common/GlobalISel/Patterns.h)
- [llvm/utils/TableGen/GlobalISelCombinerEmitter.cpp](llvm/utils/TableGen/GlobalISelCombinerEmitter.cpp)

</details>



## Purpose and Scope

This document describes **SelectionDAG** (Selection Directed Acyclic Graph), LLVM's core intermediate representation used during instruction selection, and the **TargetLowering** framework that empowers target-specific backends to customize lowering strategies. SelectionDAG acts as a bridge between target-independent LLVM IR and target-specific machine instructions, enabling flexible code generation.

The framework covers the DAG data structures with CSE, IR-to-DAG lowering via `SelectionDAGBuilder`, DAG combining optimizations, detailed type and operation legalization, runtime library call integration, the pattern matching utilities in `SDPatternMatch`, and interaction points provided by `TargetLowering` for custom lowering. Additionally, the TableGen-based DAGISel matcher mechanism and its emitted bytecode for instruction selection are integral to the framework.

Sources: `[llvm/include/llvm/CodeGen/SelectionDAG.h:1-55]()`, `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:1-93]()`, `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]`, `[llvm/include/llvm/CodeGen/SDPatternMatch.h:1-35]()`, `[llvm/include/llvm/IR/RuntimeLibcalls.td:1-15]()`, `[llvm/include/llvm/CodeGen/TargetLowering.h:1-20]()`

---

## SelectionDAG Infrastructure and CSE

The core `SelectionDAG` class manages nodes representing operations (`SDNode`), their unique creation, and de-duplication via Common Subexpression Elimination (CSE). Each `SDNode` encodes an opcode, result value types, and operands.

- The `SelectionDAG` holds all nodes in a doubly linked list `[llvm/include/llvm/CodeGen/SelectionDAG.h:144-148]()`.
- To enforce uniqueness and enable CSE, nodes are hashed and stored in a `FoldingSet<SDNode>` `[llvm/include/llvm/CodeGen/SelectionDAG.h:103-144]()`.
- `SDNodeKey` encapsulates the identity of a node, hashing opcode, types, and operands `[llvm/include/llvm/CodeGen/SelectionDAG.h:103-144]()`.
- When `SelectionDAG::getNode()` is invoked to create or retrieve a node, it queries the folding set to return an existing matching node or inserts a new one `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:88-93]()`.
- Nodes are allocated using a `BumpPtrAllocator`, optimizing allocation and lifetime `[llvm/include/llvm/CodeGen/SelectionDAG.h:161-168]()`.
- `SDValue` wraps an `SDNode` pointer and a result number, serving as the handle for users `[llvm/include/llvm/CodeGen/SelectionDAG.h:103-115]()`.

This CSE-based node creation prevents duplicated computations and aggressively shares common expressions in the DAG.

### Diagram: SelectionDAG CSE Data Flow
```mermaid
graph TB
  subgraph "Client Space"
    SDB["SelectionDAGBuilder<br/>llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp"]
  end

  subgraph "Core Code Entity Space"
    SD["SelectionDAG<br/>llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp"]
    Key["SDNodeKey<br/>llvm/include/llvm/CodeGen/SelectionDAG.h"]
    FS["FoldingSet<SDNode><br/>llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp"]
    Alloc["BumpPtrAllocator<br/>llvm/include/llvm/CodeGen/SelectionDAG.h"]
    Node["SDNode<br/>llvm/include/llvm/CodeGen/SelectionDAGNodes.h"]
  end

  SDB -->|"getNode()"| SD
  SD -->|"Builds key for node"| Key
  Key -->|"Lookup in"| FS
  FS -->|"If not found, alloc via"| Alloc
  Alloc -->|"Creates new"| Node
```
Sources: `[llvm/include/llvm/CodeGen/SelectionDAG.h:103-144]()`, `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-93]()`

---

## DAG Construction via SelectionDAGBuilder

`SelectionDAGBuilder` is responsible for translating LLVM IR instructions and control flow into the corresponding `SelectionDAG` nodes.

- It traverses the LLVM IR `BasicBlock`s and instructions `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:32-35]()`.
- On visiting an instruction, it lowers the instruction to DAG nodes, making use of `FunctionLoweringInfo` to map IR `Value`s to `SDValue`s `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:34]()`.
- Handles control flow, PHI nodes, calls, loads/stores, and other instructions with careful handling of memory operands and aliasing through `MachineMemOperand` `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:40]()`.
- Maintains a chain of side-effecting nodes to preserve ordering `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:41]()`.
- Supports optimizations or rewrites during DAG construction `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:105-107]()`.

### Diagram: SelectionDAGBuilder Translation Flow
```mermaid
graph TB
  subgraph "LLVM IR Space"
    BB["BasicBlock<br/>llvm/IR/BasicBlock.h"]
    Inst["Instruction<br/>llvm/IR/Instruction.h"]
  end

  subgraph "CodeGen Entity Space"
    SDB["SelectionDAGBuilder<br/>llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp"]
    FLI["FunctionLoweringInfo<br/>llvm/CodeGen/FunctionLoweringInfo.h"]
    DAG["SelectionDAG<br/>llvm/CodeGen/SelectionDAG.h"]
  end

  BB -->|"visit()"| SDB
  Inst -->|"Lowered to DAG nodes"| SDB
  SDB -->|"Maps IR Value -> SDValue"| FLI
  SDB -->|"Emits nodes to"| DAG
```
Sources: `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:32-41]()`

---

## DAG Combining Optimizations

The `DAGCombiner` performs a worklist-driven iterative optimization pass over the SelectionDAG:

- Applies algebraic simplifications, constant folding, and simplification of DAG nodes `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]()`.
- Merges smaller operations into larger, target-friendly ones `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:128-130]()`.
- Optimizes load/store sequences, glues memory operations, and simplifies calling conventions `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:141-144]()`.
- Runs both **before** and **after** DAG legalization `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-10]()`.
- Makes use of target-provided hooks and intrinsic knowledge to improve the DAG `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:31-49]()`.

The combiner operates on nodes repeatedly until no more profitable transformations are found.

Sources: `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-49]()`, `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:128-144]()`

---

## Pattern Matching with SDPatternMatch

The `SDPatternMatch` header provides a domain-specific embedded language (DSEL) for expressing SelectionDAG pattern matches concisely in C++:

- Pattern matchers such as `m_SpecificOpc`, `m_And`, `m_Value` combinators help detect opcode sequences and operand shapes `[llvm/include/llvm/CodeGen/SDPatternMatch.h:56-165]()`.
- Used extensively in DAG combining and target lowering to detect idioms or match instruction patterns `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:85]()`, `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:85-86]()`.
- Facilitates writing pattern-driven transformations cleanly and readably `[llvm/include/llvm/CodeGen/SDPatternMatch.h:8-11]()`.

Examples of use include recognizing specific DAG shapes to custom lower or combine `[llvm/include/llvm/CodeGen/SDPatternMatch.h:1-35]()`.

Sources: `[llvm/include/llvm/CodeGen/SDPatternMatch.h:1-230]()`, `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:85-86]()`

---

## Legalization Framework (Types and Operations)

DAG legalization enforces that the SelectionDAG only contains target-supported types and operations, done in two phases:

### Type Legalization

- Performed by the `DAGTypeLegalizer` (defined in `LegalizeTypes.h` and implemented across `LegalizeVectorTypes.cpp`, `LegalizeIntegerTypes.cpp`, etc.) `[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:30-171]()`.
- Transforms illegal types into legal ones by scalarization, promotion, splitting, or widening `[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:26-30]()`.
- Example: A `<1 x f32>` vector is scalarized to an `f32` scalar `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp:38-48]()`.
- Example: Integer result promotion scales up illegal integer widths via `PromoteIntegerResult` `[llvm/lib/CodeGen/SelectionDAG/LegalizeIntegerTypes.cpp:38-51]()`.

### Operation Legalization

- Transforms illegal operations into combinations of legal operations, potentially emitting library calls when necessary `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:13-17]()`.
- Handles integer, vector, and floating-point operations `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp:1-20]()`.
- Supports expanding, lowering, or custom transformations based on `TargetLowering` directives `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp:46-48]()`.

Legalization runs until the DAG is fully valid for the target backend `[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:26-30]()`.

Sources: `[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:30-171]()`, `[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp:38-50]()`, `[llvm/lib/CodeGen/SelectionDAG/LegalizeIntegerTypes.cpp:38-51]()`

---

## Runtime Library Calls Integration

When certain operations cannot be implemented natively by the target or would be inefficient, LLVM lowers them to runtime library calls:

- These calls are structured using definitions in `RuntimeLibcalls.td` `[llvm/include/llvm/IR/RuntimeLibcalls.td:1-15]()`.
- Target predicates control availability, such as `IsOSDarwin`, `IsOSLinux`, or type-based ones like `IsLongDoubleF128` `[llvm/include/llvm/IR/RuntimeLibcalls.td:18-70]()`.
- Calls integrate tightly with the rest of the SelectionDAG lowering to maintain ABI correctness and side-effect ordering `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:18-25]()`.

Sources: `[llvm/include/llvm/IR/RuntimeLibcalls.td:1-70]()`, `[llvm/lib/Target/PowerPC/PPCISelLowering.cpp:36-54]()`

---

## TargetLowering and Custom Lowering

The `TargetLowering` class embodies the target-specific lowering strategy for LLVM's SelectionDAG:

- Specifies supported value types and legal operations (`getTypeAction`, `isTypeLegal`) `[llvm/include/llvm/CodeGen/TargetLowering.h:10-20]()`.
- Defines cost models and preferences for instruction selection `[llvm/include/llvm/CodeGen/TargetLowering.h:13-16]()`.
- Implements interfaces like `LowerOperation(SDValue Op)` to customize lowering of operations marked `Custom` `[llvm/include/llvm/CodeGen/TargetLowering.h:37-41]()`.
- Provides hooks like `isInTailCallPosition()` to identify tail calls respecting ABI constraints `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:62-90]()`.
- Resolves target-specific issues like calling conventions, instruction costs, and available instructions `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:18-26]()`.

Targets implement `TargetLowering` subclasses (e.g., `PPCISelLowering`) to inject their backend behavior `[llvm/lib/Target/PowerPC/PPCISelLowering.cpp:13-25]()`.

### Diagram: TargetLowering Role in Lowering and Legalization
```mermaid
graph TB
  IR["LLVM IR"]
  DAG["SelectionDAG"]
  TL["TargetLowering<br/>llvm/include/llvm/CodeGen/TargetLowering.h"]
  LEG["LegalizeDAG/Types<br/>LegalizeTypes.h, LegalizeVectorTypes.cpp"]
  LIBCALL["Runtime LibCalls<br/>RuntimeLibcalls.td"]
  ISel["DAGISel Matcher<br/>TableGen Emitter"]

  IR -->|"Lower to SelectionDAG"| DAG
  DAG -->|"Type Legalization"| LEG
  LEG -->|"Operation Legalization (uses)"| TL
  LEG -->|"Expanded Ops with Lib Calls"| LIBCALL
  TL -->|"Custom LowerOperation()"| DAG
  DAG -->|"Pattern Match & Emit Machine Instrs"| ISel
```
Sources: `[llvm/include/llvm/CodeGen/TargetLowering.h:10-41]()`, `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:62-90]()`

---

## TableGen DAGISel Matcher Emitter and Target Selection

Backend instruction selection converts legalized `SDNode` DAGs into machine instructions:

- Instruction patterns are defined declaratively in TableGen files (`.td`) under the target directory `[llvm/include/llvm/Target/TargetSelectionDAG.td:1-10]()`.
- LLVM generates a DAG Instruction Selector (DAGISel) matcher bytecode from these patterns `[llvm/include/llvm/CodeGen/TargetLowering.h:20-41]()`.
- The `SelectionDAGISel` class executes the matcher bytecode to perform code generation `[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:13-26]()`.
- This approach supports producing optimized instruction sequences for complex instruction sets `[llvm/include/llvm/Target/TargetSelectionDAG.td:1-10]()`.
- Targets can still provide custom hooks via `TargetLowering` to tweak or optimize lowering before or after pattern matching `[llvm/include/llvm/CodeGen/TargetLowering.h:10-20]()`.

This matcher-based mechanism is the core of instruction selection in SelectionDAG-based backends `[llvm/include/llvm/CodeGen/TargetLowering.h:10-41]()`.

Sources: `[llvm/include/llvm/Target/TargetSelectionDAG.td:1-10]()`, `[llvm/include/llvm/CodeGen/TargetLowering.h:20-41]()`

---

# Summary

The **SelectionDAG and TargetLowering** framework forms LLVM's central code generation infrastructure:

- `SelectionDAG` efficiently represents and manages operations with CSE `[llvm/include/llvm/CodeGen/SelectionDAG.h:1-55]()`.
- `SelectionDAGBuilder` converts LLVM IR to DAG form `[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:32-41]()`.
- `DAGCombiner` applies iterative optimizations on the DAG `[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]()`.
- Legalization transformations ensure only target-supported types and operations remain `[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:26-30]()`.
- Runtime library calls provide fallback implementations `[llvm/include/llvm/IR/RuntimeLibcalls.td:1-15]()`.
- `TargetLowering` allows targets to define supported types, operations, and customize lowering `[llvm/include/llvm/CodeGen/TargetLowering.h:10-41]()`.
- TableGen-driven DAGISel matcher orchestrates instruction selection using declarative patterns `[llvm/include/llvm/Target/TargetSelectionDAG.td:1-10]()`.

Together, these components enable backend developers to implement robust, efficient, and maintainable code generation pipelines.

Sources:  
`[llvm/include/llvm/CodeGen/SelectionDAG.h:1-55]()`,  
`[llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-93]()`,  
`[llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-49]()`,  
`[llvm/lib/CodeGen/SelectionDAG/LegalizeTypes.h:30-171]()`,  
`[llvm/include/llvm/CodeGen/SDPatternMatch.h:1-35]()`,  
`[llvm/include/llvm/IR/RuntimeLibcalls.td:1-70]()`,  
`[llvm/include/llvm/CodeGen/TargetLowering.h:10-41]()`,  
`[llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp:13-90]()`,  
`[llvm/lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp:1-48]()`

---

# Page: GlobalISel and Machine-Level Passes

# GlobalISel and Machine-Level Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/docs/GlobalISel/GenericOpcode.md](llvm/docs/GlobalISel/GenericOpcode.md)
- [llvm/include/llvm/CodeGen/FunctionLoweringInfo.h](llvm/include/llvm/CodeGen/FunctionLoweringInfo.h)
- [llvm/include/llvm/CodeGen/GlobalISel/CombinerHelper.h](llvm/include/llvm/CodeGen/GlobalISel/CombinerHelper.h)
- [llvm/include/llvm/CodeGen/MachineOperand.h](llvm/include/llvm/CodeGen/MachineOperand.h)
- [llvm/include/llvm/CodeGen/MachinePipeliner.h](llvm/include/llvm/CodeGen/MachinePipeliner.h)
- [llvm/include/llvm/CodeGen/MachineScheduler.h](llvm/include/llvm/CodeGen/MachineScheduler.h)
- [llvm/include/llvm/CodeGen/ScheduleDAG.h](llvm/include/llvm/CodeGen/ScheduleDAG.h)
- [llvm/include/llvm/CodeGen/ScheduleDAGInstrs.h](llvm/include/llvm/CodeGen/ScheduleDAGInstrs.h)
- [llvm/include/llvm/CodeGen/WindowScheduler.h](llvm/include/llvm/CodeGen/WindowScheduler.h)
- [llvm/include/llvm/IR/EHPersonalities.h](llvm/include/llvm/IR/EHPersonalities.h)
- [llvm/include/llvm/Support/TargetOpcodes.def](llvm/include/llvm/Support/TargetOpcodes.def)
- [llvm/include/llvm/Target/GenericOpcodes.td](llvm/include/llvm/Target/GenericOpcodes.td)
- [llvm/include/llvm/Target/GlobalISel/Combine.td](llvm/include/llvm/Target/GlobalISel/Combine.td)
- [llvm/include/llvm/Target/GlobalISel/SelectionDAGCompat.td](llvm/include/llvm/Target/GlobalISel/SelectionDAGCompat.td)
- [llvm/lib/CodeGen/CodeGenPrepare.cpp](llvm/lib/CodeGen/CodeGenPrepare.cpp)
- [llvm/lib/CodeGen/DetectDeadLanes.cpp](llvm/lib/CodeGen/DetectDeadLanes.cpp)
- [llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp](llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp)
- [llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp](llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp)
- [llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp](llvm/lib/CodeGen/MachineIDFSSAUpdater.cpp)
- [llvm/lib/CodeGen/MachineInstr.cpp](llvm/lib/CodeGen/MachineInstr.cpp)
- [llvm/lib/CodeGen/MachineLoopInfo.cpp](llvm/lib/CodeGen/MachineLoopInfo.cpp)
- [llvm/lib/CodeGen/MachinePipeliner.cpp](llvm/lib/CodeGen/MachinePipeliner.cpp)
- [llvm/lib/CodeGen/MachineScheduler.cpp](llvm/lib/CodeGen/MachineScheduler.cpp)
- [llvm/lib/CodeGen/MacroFusion.cpp](llvm/lib/CodeGen/MacroFusion.cpp)
- [llvm/lib/CodeGen/OptimizePHIs.cpp](llvm/lib/CodeGen/OptimizePHIs.cpp)
- [llvm/lib/CodeGen/RDFGraph.cpp](llvm/lib/CodeGen/RDFGraph.cpp)
- [llvm/lib/CodeGen/ScheduleDAG.cpp](llvm/lib/CodeGen/ScheduleDAG.cpp)
- [llvm/lib/CodeGen/ScheduleDAGInstrs.cpp](llvm/lib/CodeGen/ScheduleDAGInstrs.cpp)
- [llvm/lib/CodeGen/ScheduleDAGPrinter.cpp](llvm/lib/CodeGen/ScheduleDAGPrinter.cpp)
- [llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp](llvm/lib/CodeGen/SelectionDAG/FunctionLoweringInfo.cpp)
- [llvm/lib/CodeGen/SelectionDAG/ScheduleDAGFast.cpp](llvm/lib/CodeGen/SelectionDAG/ScheduleDAGFast.cpp)
- [llvm/lib/CodeGen/SelectionDAG/ScheduleDAGRRList.cpp](llvm/lib/CodeGen/SelectionDAG/ScheduleDAGRRList.cpp)
- [llvm/lib/CodeGen/SelectionDAG/ScheduleDAGSDNodes.h](llvm/lib/CodeGen/SelectionDAG/ScheduleDAGSDNodes.h)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.h](llvm/lib/CodeGen/SelectionDAG/SelectionDAGBuilder.h)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGISel.cpp)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGPrinter.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGPrinter.cpp)
- [llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp](llvm/lib/CodeGen/SelectionDAG/StatepointLowering.cpp)
- [llvm/lib/CodeGen/TwoAddressInstructionPass.cpp](llvm/lib/CodeGen/TwoAddressInstructionPass.cpp)
- [llvm/lib/CodeGen/VLIWMachineScheduler.cpp](llvm/lib/CodeGen/VLIWMachineScheduler.cpp)
- [llvm/lib/CodeGen/WindowScheduler.cpp](llvm/lib/CodeGen/WindowScheduler.cpp)
- [llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp](llvm/lib/DebugInfo/DWARF/DWARFExpressionPrinter.cpp)
- [llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp](llvm/lib/DebugInfo/PDB/Native/PDBFile.cpp)
- [llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp](llvm/lib/DebugInfo/PDB/PDBSymbolFunc.cpp)
- [llvm/lib/IR/EHPersonalities.cpp](llvm/lib/IR/EHPersonalities.cpp)
- [llvm/lib/Target/AArch64/AArch64Combine.td](llvm/lib/Target/AArch64/AArch64Combine.td)
- [llvm/lib/Target/AArch64/AArch64ExpandPseudoInsts.cpp](llvm/lib/Target/AArch64/AArch64ExpandPseudoInsts.cpp)
- [llvm/lib/Target/AArch64/AArch64LoadStoreOptimizer.cpp](llvm/lib/Target/AArch64/AArch64LoadStoreOptimizer.cpp)
- [llvm/lib/Target/AArch64/AArch64SpeculationHardening.cpp](llvm/lib/Target/AArch64/AArch64SpeculationHardening.cpp)
- [llvm/lib/Target/AArch64/GISel/AArch64PreLegalizerCombiner.cpp](llvm/lib/Target/AArch64/GISel/AArch64PreLegalizerCombiner.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUIGroupLP.cpp](llvm/lib/Target/AMDGPU/AMDGPUIGroupLP.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp](llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.h](llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.h)
- [llvm/lib/Target/AMDGPU/AMDGPUNextUseAnalysis.cpp](llvm/lib/Target/AMDGPU/AMDGPUNextUseAnalysis.cpp)
- [llvm/lib/Target/AMDGPU/GCNILPSched.cpp](llvm/lib/Target/AMDGPU/GCNILPSched.cpp)
- [llvm/lib/Target/AMDGPU/GCNMinRegStrategy.cpp](llvm/lib/Target/AMDGPU/GCNMinRegStrategy.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.cpp](llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.h](llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.h)
- [llvm/lib/Target/Mips/MipsCallLowering.h](llvm/lib/Target/Mips/MipsCallLowering.h)
- [llvm/lib/Target/Mips/MipsInstructionSelector.cpp](llvm/lib/Target/Mips/MipsInstructionSelector.cpp)
- [llvm/lib/Target/Mips/MipsLegalizerInfo.cpp](llvm/lib/Target/Mips/MipsLegalizerInfo.cpp)
- [llvm/lib/Target/RISCV/GISel/RISCVInstructionSelector.cpp](llvm/lib/Target/RISCV/GISel/RISCVInstructionSelector.cpp)
- [llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp](llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp)
- [llvm/lib/Target/RISCV/GISel/RISCVRegisterBankInfo.cpp](llvm/lib/Target/RISCV/GISel/RISCVRegisterBankInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrGISel.td](llvm/lib/Target/RISCV/RISCVInstrGISel.td)
- [llvm/lib/Target/RISCV/RISCVLoadStoreOptimizer.cpp](llvm/lib/Target/RISCV/RISCVLoadStoreOptimizer.cpp)
- [llvm/lib/Target/XCore/XCoreFrameLowering.cpp](llvm/lib/Target/XCore/XCoreFrameLowering.cpp)
- [llvm/lib/Transforms/IPO/SampleProfile.cpp](llvm/lib/Transforms/IPO/SampleProfile.cpp)
- [llvm/lib/Transforms/Scalar/GVNHoist.cpp](llvm/lib/Transforms/Scalar/GVNHoist.cpp)
- [llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp](llvm/lib/Transforms/Scalar/LoopUnrollPass.cpp)
- [llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp](llvm/lib/Transforms/Scalar/RewriteStatepointsForGC.cpp)
- [llvm/lib/Transforms/Scalar/SROA.cpp](llvm/lib/Transforms/Scalar/SROA.cpp)
- [llvm/lib/Transforms/Utils/StripGCRelocates.cpp](llvm/lib/Transforms/Utils/StripGCRelocates.cpp)
- [llvm/test/CodeGen/AArch64/GlobalISel/combine-insert-vec-elt.mir](llvm/test/CodeGen/AArch64/GlobalISel/combine-insert-vec-elt.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/combine-unmerge-undef.mir](llvm/test/CodeGen/AArch64/GlobalISel/combine-unmerge-undef.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/form-bitfield-extract-from-and.mir](llvm/test/CodeGen/AArch64/GlobalISel/form-bitfield-extract-from-and.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/globalisel-extracted-vector-load-debug.ll](llvm/test/CodeGen/AArch64/GlobalISel/globalisel-extracted-vector-load-debug.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/irtranslator-sincos.ll](llvm/test/CodeGen/AArch64/GlobalISel/irtranslator-sincos.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/knownbits-mul.mir](llvm/test/CodeGen/AArch64/GlobalISel/knownbits-mul.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/legalize-shuffle-vector-widen-crash.ll](llvm/test/CodeGen/AArch64/GlobalISel/legalize-shuffle-vector-widen-crash.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/legalizer-info-validation.mir](llvm/test/CodeGen/AArch64/GlobalISel/legalizer-info-validation.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/prelegalizer-combiner-divrem-insertpt-crash.mir](llvm/test/CodeGen/AArch64/GlobalISel/prelegalizer-combiner-divrem-insertpt-crash.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/prelegalizer-combiner-use-vector-truncate.mir](llvm/test/CodeGen/AArch64/GlobalISel/prelegalizer-combiner-use-vector-truncate.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/prelegalizercombiner-commute-shift.mir](llvm/test/CodeGen/AArch64/GlobalISel/prelegalizercombiner-commute-shift.mir)
- [llvm/test/CodeGen/AArch64/aarch64-dup-ext.ll](llvm/test/CodeGen/AArch64/aarch64-dup-ext.ll)
- [llvm/test/CodeGen/AArch64/aarch64-matrix-umull-smull.ll](llvm/test/CodeGen/AArch64/aarch64-matrix-umull-smull.ll)
- [llvm/test/CodeGen/AArch64/aarch64-smull.ll](llvm/test/CodeGen/AArch64/aarch64-smull.ll)
- [llvm/test/CodeGen/AArch64/arm64-neon-copy.ll](llvm/test/CodeGen/AArch64/arm64-neon-copy.ll)
- [llvm/test/CodeGen/AArch64/arm64-zip.ll](llvm/test/CodeGen/AArch64/arm64-zip.ll)
- [llvm/test/CodeGen/AArch64/binopshuffles.ll](llvm/test/CodeGen/AArch64/binopshuffles.ll)
- [llvm/test/CodeGen/AArch64/build-vector-two-dup.ll](llvm/test/CodeGen/AArch64/build-vector-two-dup.ll)
- [llvm/test/CodeGen/AArch64/combine-sdiv.ll](llvm/test/CodeGen/AArch64/combine-sdiv.ll)
- [llvm/test/CodeGen/AArch64/dag-maps-huge-region.ll](llvm/test/CodeGen/AArch64/dag-maps-huge-region.ll)
- [llvm/test/CodeGen/AArch64/fixed-vector-deinterleave.ll](llvm/test/CodeGen/AArch64/fixed-vector-deinterleave.ll)
- [llvm/test/CodeGen/AArch64/fixed-vector-interleave.ll](llvm/test/CodeGen/AArch64/fixed-vector-interleave.ll)
- [llvm/test/CodeGen/AArch64/fp-intrinsics-vector.ll](llvm/test/CodeGen/AArch64/fp-intrinsics-vector.ll)
- [llvm/test/CodeGen/AArch64/interleaved-accesses.ll](llvm/test/CodeGen/AArch64/interleaved-accesses.ll)
- [llvm/test/CodeGen/AArch64/lowmaskedlanes.ll](llvm/test/CodeGen/AArch64/lowmaskedlanes.ll)
- [llvm/test/CodeGen/AArch64/misched-cluster-exitsu.mir](llvm/test/CodeGen/AArch64/misched-cluster-exitsu.mir)
- [llvm/test/CodeGen/AArch64/misched-detail-resource-booking-01.mir](llvm/test/CodeGen/AArch64/misched-detail-resource-booking-01.mir)
- [llvm/test/CodeGen/AArch64/misched-detail-resource-booking-02.mir](llvm/test/CodeGen/AArch64/misched-detail-resource-booking-02.mir)
- [llvm/test/CodeGen/AArch64/misched-prera-only1.mir](llvm/test/CodeGen/AArch64/misched-prera-only1.mir)
- [llvm/test/CodeGen/AArch64/neon-dotreduce.ll](llvm/test/CodeGen/AArch64/neon-dotreduce.ll)
- [llvm/test/CodeGen/AArch64/neon-truncstore.ll](llvm/test/CodeGen/AArch64/neon-truncstore.ll)
- [llvm/test/CodeGen/AArch64/rem-by-const.ll](llvm/test/CodeGen/AArch64/rem-by-const.ll)
- [llvm/test/CodeGen/AArch64/saturating-vec-smull.ll](llvm/test/CodeGen/AArch64/saturating-vec-smull.ll)
- [llvm/test/CodeGen/AArch64/smul_fix.ll](llvm/test/CodeGen/AArch64/smul_fix.ll)
- [llvm/test/CodeGen/AArch64/smul_fix_sat.ll](llvm/test/CodeGen/AArch64/smul_fix_sat.ll)
- [llvm/test/CodeGen/AArch64/store-sequencing-thresholds.ll](llvm/test/CodeGen/AArch64/store-sequencing-thresholds.ll)
- [llvm/test/CodeGen/AArch64/store.ll](llvm/test/CodeGen/AArch64/store.ll)
- [llvm/test/CodeGen/AArch64/sve-extract-vector-to-predicate-store.ll](llvm/test/CodeGen/AArch64/sve-extract-vector-to-predicate-store.ll)
- [llvm/test/CodeGen/AArch64/unanalyzable-store-sequencing.ll](llvm/test/CodeGen/AArch64/unanalyzable-store-sequencing.ll)
- [llvm/test/CodeGen/AArch64/vec3-loads-ext-trunc-stores.ll](llvm/test/CodeGen/AArch64/vec3-loads-ext-trunc-stores.ll)
- [llvm/test/CodeGen/AArch64/vldn_shuffle.ll](llvm/test/CodeGen/AArch64/vldn_shuffle.ll)
- [llvm/test/CodeGen/AArch64/zext-shuffle.ll](llvm/test/CodeGen/AArch64/zext-shuffle.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-extract-vector-load.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-extract-vector-load.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-add-ext-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-add-ext-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-add-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-add-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-ext-neg-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-ext-neg-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-neg-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-neg-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fadd.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fadd.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fcanonicalize.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fcanonicalize.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fdiv.f16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fdiv.f16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fma-mix-true16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fma-mix-true16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fma.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fma.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fminnum.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fminnum.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fmul.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fmul.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fpow.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fpow.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fsub.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fsub.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpow.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpow.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpowi.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpowi.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-trap.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-trap.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.powi.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.powi.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/merge-values-s16-true16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/merge-values-s16-true16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/prelegalizer-combiner-divrem.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/prelegalizer-combiner-divrem.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fadd.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fadd.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fma.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fma.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fmul.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fmul.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fsub.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fsub.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/dead-lane.mir](llvm/test/CodeGen/AMDGPU/dead-lane.mir)
- [llvm/test/CodeGen/AMDGPU/detect-dead-lanes-tied-undef.mir](llvm/test/CodeGen/AMDGPU/detect-dead-lanes-tied-undef.mir)
- [llvm/test/CodeGen/AMDGPU/detect-dead-lanes.mir](llvm/test/CodeGen/AMDGPU/detect-dead-lanes.mir)
- [llvm/test/CodeGen/AMDGPU/early-lis-two-address-regsequence-undef.mir](llvm/test/CodeGen/AMDGPU/early-lis-two-address-regsequence-undef.mir)
- [llvm/test/CodeGen/AMDGPU/fcopysign.bf16.ll](llvm/test/CodeGen/AMDGPU/fcopysign.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/fcopysign.f16.ll](llvm/test/CodeGen/AMDGPU/fcopysign.f16.ll)
- [llvm/test/CodeGen/AMDGPU/fix-sgpr-copies-f16.mir](llvm/test/CodeGen/AMDGPU/fix-sgpr-copies-f16.mir)
- [llvm/test/CodeGen/AMDGPU/fpow.ll](llvm/test/CodeGen/AMDGPU/fpow.ll)
- [llvm/test/CodeGen/AMDGPU/frem.ll](llvm/test/CodeGen/AMDGPU/frem.ll)
- [llvm/test/CodeGen/AMDGPU/half.ll](llvm/test/CodeGen/AMDGPU/half.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.powi.ll](llvm/test/CodeGen/AMDGPU/llvm.powi.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.round.ll](llvm/test/CodeGen/AMDGPU/llvm.round.ll)
- [llvm/test/CodeGen/AMDGPU/load-global-f32.ll](llvm/test/CodeGen/AMDGPU/load-global-f32.ll)
- [llvm/test/CodeGen/AMDGPU/load-global-i32.ll](llvm/test/CodeGen/AMDGPU/load-global-i32.ll)
- [llvm/test/CodeGen/AMDGPU/mad-mix.ll](llvm/test/CodeGen/AMDGPU/mad-mix.ll)
- [llvm/test/CodeGen/AMDGPU/merge-stores.ll](llvm/test/CodeGen/AMDGPU/merge-stores.ll)
- [llvm/test/CodeGen/AMDGPU/scalar_to_vector.ll](llvm/test/CodeGen/AMDGPU/scalar_to_vector.ll)
- [llvm/test/CodeGen/AMDGPU/si-triv-disjoint-mem-access.ll](llvm/test/CodeGen/AMDGPU/si-triv-disjoint-mem-access.ll)
- [llvm/test/CodeGen/AMDGPU/trap-abis.ll](llvm/test/CodeGen/AMDGPU/trap-abis.ll)
- [llvm/test/CodeGen/AMDGPU/trap.ll](llvm/test/CodeGen/AMDGPU/trap.ll)
- [llvm/test/CodeGen/AMDGPU/true16-uniform-f16-phi-copysign.ll](llvm/test/CodeGen/AMDGPU/true16-uniform-f16-phi-copysign.ll)
- [llvm/test/CodeGen/AMDGPU/twoaddr-insert-subreg-undef.mir](llvm/test/CodeGen/AMDGPU/twoaddr-insert-subreg-undef.mir)
- [llvm/test/CodeGen/Hexagon/autohvx/vector-align-basic.ll](llvm/test/CodeGen/Hexagon/autohvx/vector-align-basic.ll)
- [llvm/test/CodeGen/Hexagon/swp-ws-loop-carried-dep.mir](llvm/test/CodeGen/Hexagon/swp-ws-loop-carried-dep.mir)
- [llvm/test/CodeGen/MIR/X86/generic-instr-type.mir](llvm/test/CodeGen/MIR/X86/generic-instr-type.mir)
- [llvm/test/CodeGen/Mips/GlobalISel/irtranslator/big-endian.ll](llvm/test/CodeGen/Mips/GlobalISel/irtranslator/big-endian.ll)
- [llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/big-endian-memory.ll](llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/big-endian-memory.ll)
- [llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/float_constants.ll](llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/float_constants.ll)
- [llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/load_store_vec.ll](llvm/test/CodeGen/Mips/GlobalISel/llvm-ir/load_store_vec.ll)
- [llvm/test/CodeGen/PowerPC/sms-regpress.mir](llvm/test/CodeGen/PowerPC/sms-regpress.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/clmul-rv32.ll](llvm/test/CodeGen/RISCV/GlobalISel/clmul-rv32.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/clmul-rv64.ll](llvm/test/CodeGen/RISCV/GlobalISel/clmul-rv64.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/clmulr-rv32.ll](llvm/test/CodeGen/RISCV/GlobalISel/clmulr-rv32.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/clmulr-rv64.ll](llvm/test/CodeGen/RISCV/GlobalISel/clmulr-rv64.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/div-by-constant.ll](llvm/test/CodeGen/RISCV/GlobalISel/div-by-constant.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/double-convert.ll](llvm/test/CodeGen/RISCV/GlobalISel/double-convert.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/float-convert.ll](llvm/test/CodeGen/RISCV/GlobalISel/float-convert.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/half-convert.ll](llvm/test/CodeGen/RISCV/GlobalISel/half-convert.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/half-imm.ll](llvm/test/CodeGen/RISCV/GlobalISel/half-imm.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/instruction-select/zilsd-load-store-rv32.mir](llvm/test/CodeGen/RISCV/GlobalISel/instruction-select/zilsd-load-store-rv32.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/jumptable-swguarded.ll](llvm/test/CodeGen/RISCV/GlobalISel/jumptable-swguarded.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/legalizer-info-validation.mir](llvm/test/CodeGen/RISCV/GlobalISel/legalizer-info-validation.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-frem-rv32.mir](llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-frem-rv32.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-frem-rv64.mir](llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-frem-rv64.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-load-rv32-zilsd.mir](llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-load-rv32-zilsd.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-store-rv32-zilsd.mir](llvm/test/CodeGen/RISCV/GlobalISel/legalizer/legalize-store-rv32-zilsd.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/load-store.ll](llvm/test/CodeGen/RISCV/GlobalISel/load-store.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/regbankselect/zilsd-load-store-rv32.mir](llvm/test/CodeGen/RISCV/GlobalISel/regbankselect/zilsd-load-store-rv32.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/rv64-double-convert.ll](llvm/test/CodeGen/RISCV/GlobalISel/rv64-double-convert.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/rv64-float-convert.ll](llvm/test/CodeGen/RISCV/GlobalISel/rv64-float-convert.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/zilsd.ll](llvm/test/CodeGen/RISCV/GlobalISel/zilsd.ll)
- [llvm/test/CodeGen/RISCV/llvm.sincos.ll](llvm/test/CodeGen/RISCV/llvm.sincos.ll)
- [llvm/test/CodeGen/RISCV/postmisched-antidep-region.mir](llvm/test/CodeGen/RISCV/postmisched-antidep-region.mir)
- [llvm/test/CodeGen/RISCV/postmisched-antidep.ll](llvm/test/CodeGen/RISCV/postmisched-antidep.ll)
- [llvm/test/CodeGen/RISCV/rvv/pr141907.ll](llvm/test/CodeGen/RISCV/rvv/pr141907.ll)
- [llvm/test/CodeGen/RISCV/rvv/undef-earlyclobber-chain.mir](llvm/test/CodeGen/RISCV/rvv/undef-earlyclobber-chain.mir)
- [llvm/test/CodeGen/SystemZ/misched-prera-cmp-elim.mir](llvm/test/CodeGen/SystemZ/misched-prera-cmp-elim.mir)
- [llvm/test/CodeGen/SystemZ/misched-prera-latencies.mir](llvm/test/CodeGen/SystemZ/misched-prera-latencies.mir)
- [llvm/test/CodeGen/SystemZ/misched-prera-loads.mir](llvm/test/CodeGen/SystemZ/misched-prera-loads.mir)
- [llvm/test/CodeGen/WebAssembly/function-bitcasts.ll](llvm/test/CodeGen/WebAssembly/function-bitcasts.ll)
- [llvm/test/CodeGen/X86/apx/kmov-postrapseudos.ll](llvm/test/CodeGen/X86/apx/kmov-postrapseudos.ll)
- [llvm/test/CodeGen/X86/masked-store-illegal-type.ll](llvm/test/CodeGen/X86/masked-store-illegal-type.ll)
- [llvm/test/CodeGen/X86/pr179489.ll](llvm/test/CodeGen/X86/pr179489.ll)
- [llvm/test/CodeGen/X86/pr204079.ll](llvm/test/CodeGen/X86/pr204079.ll)
- [llvm/test/CodeGen/X86/pr37916.ll](llvm/test/CodeGen/X86/pr37916.ll)
- [llvm/test/CodeGen/X86/pr46532.ll](llvm/test/CodeGen/X86/pr46532.ll)
- [llvm/test/CodeGen/X86/sched-unfold-existing-load.ll](llvm/test/CodeGen/X86/sched-unfold-existing-load.ll)
- [llvm/test/CodeGen/X86/statepoint-relocate-eh.ll](llvm/test/CodeGen/X86/statepoint-relocate-eh.ll)
- [llvm/test/CodeGen/X86/twoaddr-mixed-early-clobber-tied-defs.ll](llvm/test/CodeGen/X86/twoaddr-mixed-early-clobber-tied-defs.ll)
- [llvm/test/CodeGen/X86/twoaddr-mixed-early-clobber-tied-defs.mir](llvm/test/CodeGen/X86/twoaddr-mixed-early-clobber-tied-defs.mir)
- [llvm/test/CodeGen/X86/twoaddr-reschedule-copy-chain.mir](llvm/test/CodeGen/X86/twoaddr-reschedule-copy-chain.mir)
- [llvm/test/CodeGen/X86/twoaddr-undef-use-not-killed.mir](llvm/test/CodeGen/X86/twoaddr-undef-use-not-killed.mir)
- [llvm/test/CodeGen/X86/twoaddr-unfold-load-eflags-liveintervals.mir](llvm/test/CodeGen/X86/twoaddr-unfold-load-eflags-liveintervals.mir)
- [llvm/test/TableGen/get-named-operand-idx.td](llvm/test/TableGen/get-named-operand-idx.td)
- [llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll](llvm/test/Transforms/CodeGenPrepare/X86/freeze-brcond.ll)
- [llvm/test/Transforms/SROA/load-store-overlap.ll](llvm/test/Transforms/SROA/load-store-overlap.ll)
- [llvm/test/Transforms/Util/strip-gc-relocates.ll](llvm/test/Transforms/Util/strip-gc-relocates.ll)
- [llvm/test/Verifier/gc_relocate_type.ll](llvm/test/Verifier/gc_relocate_type.ll)

</details>



The GlobalISel framework is LLVM's modern instruction selection infrastructure, designed to replace SelectionDAG by operating across basic block boundaries and using a more modular, pass-based approach. This page documents the GlobalISel pipeline, the Combiner infrastructure, target-specific legalizers, register bank info, and subsequent machine-level passes including instruction scheduling, outlining, two-address instruction conversion, and final assembly emission.

---

## 1. GlobalISel Pipeline Overview

GlobalISel translates LLVM IR into target-specific machine instructions through a sequence of four primary passes. Unlike SelectionDAG, which uses a centralized DAG representation, GlobalISel uses the `MachineInstr` (MI) representation throughout the entire process `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:8-10]()`.

### Pipeline Stages
1.  **IRTranslator**: Converts LLVM IR into "generic" `MachineInstr`s (using opcodes like `G_ADD`, `G_LOAD`) `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:10]()`, `[llvm/include/llvm/CodeGen/GlobalISel/IRTranslator.h:10-13]()`. The `IRTranslatorImpl` class manages the mapping between LLVM `Value`s and virtual registers (`VMap`) `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:111-186]()`.
2.  **Legalizer**: Transforms generic instructions into forms supported by the target using `LegalizerHelper`. Actions include `WidenScalar`, `NarrowScalar`, `FewerElements`, `MoreElements`, and `Lower` `[llvm/lib/CodeGen/GlobalISel/LegalizerHelper.cpp:9-12]()`, `[llvm/lib/CodeGen/GlobalISel/LegalizerHelper.cpp:131-155]()`.
3.  **RegBankSelect**: Assigns generic virtual registers to register banks (e.g., GPR vs. FPR).
4.  **InstructionSelect**: Replaces generic instructions with target-specific instructions (e.g., `G_ADD` becomes `ADDWrr`) `[llvm/lib/Target/RISCV/GISel/RISCVInstructionSelector.cpp:8-12]()`.

### GlobalISel Data Flow

**Diagram: GlobalISel to AsmPrinter Pipeline**
```mermaid
graph TD
    subgraph "GlobalISel_Framework"
        IR[""LLVM IR""] --> IRT[""IRTranslator (IRTranslator.cpp)""]
        IRT --> GMI[""Generic MachineInstrs""]
        GMI --> LEG[""Legalizer (LegalizerHelper.cpp)""]
        LEG --> RBS[""RegBankSelect""]
        RBS --> ISEL[""InstructionSelect (RISCVInstructionSelector.cpp)""]
    end

    ISEL --> PostISEL[""Post-ISel Machine Passes""]
    PostISEL --> RA[""Register Allocator""]
    RA --> PostRA[""Post-RA Passes (TwoAddressInstructionPass.cpp)""]
    PostRA --> AP[""AsmPrinter""]
    AP --> MC[""MC Layer""]

    style IRT stroke-width:2px
    style LEG stroke-width:2px
    style RBS stroke-width:2px
    style ISEL stroke-width:2px
    style AP stroke-width:2px
```
Sources: `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:8-10]`, `[llvm/lib/CodeGen/GlobalISel/IRTranslator.cpp:111-186]`, `[llvm/lib/CodeGen/GlobalISel/LegalizerHelper.cpp:9-12]`, `[llvm/lib/Target/RISCV/GISel/RISCVInstructionSelector.cpp:8-12]`

---

## 2. The Combiner Infrastructure

The GlobalISel Combiner is a worklist-driven optimization engine that performs algebraic simplifications, constant folding, and target-specific peephole optimizations on generic `MachineInstr`s.

### Combine.td and TableGen Rules
Combiner rules are declared in TableGen files (such as `Combine.td` and target-specific extensions like `AArch64Combine.td`).

*   **`GICombineRule`**: Defines a rewrite rule comprising a `match` pattern and an `apply` action block `[llvm/lib/Target/AArch64/AArch64Combine.td:14-18]()`.
*   **`GIDefMatchData`**: Specifies custom match data structures passed from the matcher to the applier (e.g., `std::pair<uint64_t, uint64_t>` for global offsets) `[llvm/lib/Target/AArch64/AArch64Combine.td:21-27]()`.
*   **`GICombiner`**: Aggregates groups of rules into a named combiner pass (e.g., `AArch64PreLegalizerCombiner`) `[llvm/lib/Target/AArch64/AArch64Combine.td:95-114]()`.

### CombinerHelper and MIPatternMatch
Complex combine logic and transformations are implemented in `CombinerHelper` `[llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp:57-69]()`. Additionally, `MIPatternMatch.h` provides powerful C++ pattern-matching helpers (`mi_match`, `m_ICst`, `m_GFCst`, `m_OneUse`) for inspecting SSA machine instructions directly `[llvm/include/llvm/CodeGen/GlobalISel/MIPatternMatch.h:26-55]()`, `[llvm/include/llvm/CodeGen/GlobalISel/MIPatternMatch.h:104-164]()`.

| Component | Responsibility |
| :--- | :--- |
| `Combiner` | Pass manager driver executing worklist-driven rule evaluation. |
| `CombinerHelper` | C++ implementation of common combine helper actions `[llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp:57-69]()`. |
| `MIPatternMatch` | Lightweight pattern-matching functions (`mi_match`) for `MachineInstr` `[llvm/include/llvm/CodeGen/GlobalISel/MIPatternMatch.h:29-45]()`. |
| `GISelChangeObserver` | Observes instruction mutations, insertions, and deletions to maintain worklist integrity `[llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp:63]()`. |

Sources: `[llvm/lib/CodeGen/GlobalISel/CombinerHelper.cpp:57-69]`, `[llvm/lib/Target/AArch64/AArch64Combine.td:14-114]`, `[llvm/include/llvm/CodeGen/GlobalISel/MIPatternMatch.h:26-164]`

---

## 3. Target Legalizers and Register Bank Info

Targets implement `LegalizerInfo` and `RegisterBankInfo` to define legal types, operation actions, and register allocation constraints.

### Target-Specific Legalizer Implementations
*   **`RISCVLegalizerInfo`**: Configures legality rules for RISC-V scalar, pointer, and vector types (`sXLen`, `s32`, `nxv1s8`, etc.), setting rules like `.legalFor()`, `.widenScalarToNextPow2()`, and `.lower()` for arithmetic and bitwise operations `[llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp:78-168]()`.
*   **`AMDGPULegalizerInfo`**: Implements GPU-specific legalizations, supporting wide vectors (`MaxRegisterSize = 1024`), buffer resource types (`getBufferRsrcScalarType`), and custom mutations `[llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:49-185]()`.
*   **`AArch64LegalizerInfo`**: Handles NEON and SVE fixed/scalable vector legality and scalar promotions.

**Diagram: Legalizer Mutation and Action Flow**
```mermaid
graph TD
    subgraph "Legalization_Layer"
        MI[""MachineInstr""] --> LI[""LegalizerInfo::getAction""]
        LI --> ACT{""Action Type""}
        ACT -->|Legal| AL[""Already Legal""]
        ACT -->|NarrowScalar| NS[""LegalizerHelper::narrowScalar""]
        ACT -->|WidenScalar| WS[""LegalizerHelper::widenScalar""]
        ACT -->|Custom| CS[""LegalizerInfo::legalizeCustom""]
        ACT -->|Lower| LW[""LegalizerHelper::lower""]
    end

    style LI stroke-width:2px
    style ACT stroke-width:2px
```
Sources: `[llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:49-185]`, `[llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp:78-168]`, `[llvm/lib/CodeGen/GlobalISel/LegalizerHelper.cpp:121-164]`

---

## 4. Instruction Selection and Match Tables

Once instructions are legalized and register banks are selected, the `InstructionSelector` pass converts generic opcodes into target-specific machine instructions.

### InstructionSelector and Match Tables
*   **Match Table Executor**: TableGen emits optimized match tables executed by `GIMatchTableExecutorImpl` (`[llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp:17]()`), allowing efficient traversal of instruction patterns without recursive C++ code.
*   **Target Selectors**: Target classes like `RISCVInstructionSelector` and `AMDGPUMember` handle complex addressing modes, immediate materialization, and target-specific instruction emission.

Sources: `[llvm/lib/Target/RISCV/GISel/RISCVLegalizerInfo.cpp:17]`, `[llvm/lib/Target/RISCV/GISel/RISCVInstructionSelector.cpp:8-105]`

---

## 5. Post-RA Machine-Level Passes

Following instruction selection and register allocation, several machine-level passes refine the code before binary emission.

### Key Machine Passes and Infrastructure
*   **MachineScheduler**: Manages pre-RA and post-RA instruction scheduling using hazard recognizers, pressure tracking, and target-specific schedulers via `ScheduleDAGInstrs` `[llvm/lib/CodeGen/MachineScheduler.cpp:14-50]`, `[llvm/lib/CodeGen/ScheduleDAGInstrs.cpp:121-130]()`.
*   **TwoAddressInstruction Pass**: Rewrites three-address instructions (e.g., `A = B op C`) into two-address form (`A = B; A op= C`) for architectures requiring source and destination operands to share a register `[llvm/lib/CodeGen/TwoAddressInstructionPass.cpp:9-22]()`. It also supports commuting operands and promoting instructions to three-address form when profitable `[llvm/lib/CodeGen/TwoAddressInstructionPass.cpp:68-71]`, `[llvm/lib/CodeGen/TwoAddressInstructionPass.cpp:151-161]()`.
*   **MachineOutliner**: Identifies identical instruction sequences across basic blocks, lifts them into outlined functions, and replaces call sites to reduce code size.
*   **AsmPrinter**: Translates final `MachineInstr` structures into assembly text or binary object files via the MC layer.

Sources: `[llvm/lib/CodeGen/MachineScheduler.cpp:14-50]`, `[llvm/lib/CodeGen/ScheduleDAGInstrs.cpp:121-130]`, `[llvm/lib/CodeGen/TwoAddressInstructionPass.cpp:9-22]`, `[llvm/lib/CodeGen/TwoAddressInstructionPass.cpp:68-161]`

---

# Page: Target Backends

# Target Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/TargetID.h](clang/include/clang/Basic/TargetID.h)
- [clang/include/clang/Driver/Driver.h](clang/include/clang/Driver/Driver.h)
- [clang/include/clang/Driver/ToolChain.h](clang/include/clang/Driver/ToolChain.h)
- [clang/lib/Basic/TargetID.cpp](clang/lib/Basic/TargetID.cpp)
- [clang/lib/Basic/Targets/AMDGPU.cpp](clang/lib/Basic/Targets/AMDGPU.cpp)
- [clang/lib/Basic/Targets/AMDGPU.h](clang/lib/Basic/Targets/AMDGPU.h)
- [clang/lib/Driver/CMakeLists.txt](clang/lib/Driver/CMakeLists.txt)
- [clang/lib/Driver/ClangCLArgs.cpp](clang/lib/Driver/ClangCLArgs.cpp)
- [clang/lib/Driver/ClangCLArgs.h](clang/lib/Driver/ClangCLArgs.h)
- [clang/lib/Driver/Compilation.cpp](clang/lib/Driver/Compilation.cpp)
- [clang/lib/Driver/Driver.cpp](clang/lib/Driver/Driver.cpp)
- [clang/lib/Driver/OffloadBundler.cpp](clang/lib/Driver/OffloadBundler.cpp)
- [clang/lib/Driver/ToolChain.cpp](clang/lib/Driver/ToolChain.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.cpp](clang/lib/Driver/ToolChains/AMDGPU.cpp)
- [clang/lib/Driver/ToolChains/AMDGPU.h](clang/lib/Driver/ToolChains/AMDGPU.h)
- [clang/lib/Driver/ToolChains/MSVC.cpp](clang/lib/Driver/ToolChains/MSVC.cpp)
- [clang/lib/Driver/ToolChains/MSVC.h](clang/lib/Driver/ToolChains/MSVC.h)
- [clang/test/Driver/aarch64-v98a.c](clang/test/Driver/aarch64-v98a.c)
- [clang/test/Driver/print-supported-extensions-aarch64.c](clang/test/Driver/print-supported-extensions-aarch64.c)
- [clang/test/OffloadTools/clang-offload-bundler/basic.c](clang/test/OffloadTools/clang-offload-bundler/basic.c)
- [clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp](clang/tools/clang-offload-bundler/ClangOffloadBundler.cpp)
- [llvm/include/llvm/CodeGen/TargetInstrInfo.h](llvm/include/llvm/CodeGen/TargetInstrInfo.h)
- [llvm/include/llvm/MC/MCRegisterInfo.h](llvm/include/llvm/MC/MCRegisterInfo.h)
- [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h](llvm/include/llvm/TargetParser/AMDGPUTargetParser.h)
- [llvm/lib/CodeGen/MachineVerifier.cpp](llvm/lib/CodeGen/MachineVerifier.cpp)
- [llvm/lib/Target/AArch64/AArch64Features.td](llvm/lib/Target/AArch64/AArch64Features.td)
- [llvm/lib/Target/AArch64/AArch64InstrFormats.td](llvm/lib/Target/AArch64/AArch64InstrFormats.td)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.cpp](llvm/lib/Target/AArch64/AArch64InstrInfo.cpp)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.h](llvm/lib/Target/AArch64/AArch64InstrInfo.h)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.td](llvm/lib/Target/AArch64/AArch64InstrInfo.td)
- [llvm/lib/Target/AArch64/AArch64Processors.td](llvm/lib/Target/AArch64/AArch64Processors.td)
- [llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td](llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td)
- [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp](llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp)
- [llvm/lib/Target/AArch64/SVEInstrFormats.td](llvm/lib/Target/AArch64/SVEInstrFormats.td)
- [llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp](llvm/lib/Target/AMDGPU/GCNRewritePartialRegUses.cpp)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp](llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.h](llvm/lib/Target/ARM/ARMBaseInstrInfo.h)
- [llvm/lib/Target/ARM/ARMInstrInfo.cpp](llvm/lib/Target/ARM/ARMInstrInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp](llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp](llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.h](llvm/lib/Target/Hexagon/HexagonInstrInfo.h)
- [llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp](llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp)
- [llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp](llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp](llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.cpp](llvm/lib/Target/Lanai/LanaiInstrInfo.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.h](llvm/lib/Target/Lanai/LanaiInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.cpp](llvm/lib/Target/PowerPC/PPCInstrInfo.cpp)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.h](llvm/lib/Target/PowerPC/PPCInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCMIPeephole.cpp](llvm/lib/Target/PowerPC/PPCMIPeephole.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp](llvm/lib/Target/RISCV/RISCVInstrInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.h](llvm/lib/Target/RISCV/RISCVInstrInfo.h)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp](llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.h](llvm/lib/Target/SystemZ/SystemZInstrInfo.h)
- [llvm/lib/Target/X86/X86InstrInfo.cpp](llvm/lib/Target/X86/X86InstrInfo.cpp)
- [llvm/lib/Target/X86/X86InstrInfo.h](llvm/lib/Target/X86/X86InstrInfo.h)
- [llvm/lib/TargetParser/AMDGPUTargetParser.cpp](llvm/lib/TargetParser/AMDGPUTargetParser.cpp)
- [llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll](llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll)
- [llvm/test/CodeGen/AArch64/fdiv-combine.ll](llvm/test/CodeGen/AArch64/fdiv-combine.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.ll](llvm/test/CodeGen/AArch64/madd-combine.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.mir](llvm/test/CodeGen/AArch64/madd-combine.mir)
- [llvm/test/CodeGen/AArch64/reassocmls.ll](llvm/test/CodeGen/AArch64/reassocmls.ll)
- [llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll](llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll)
- [llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll](llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll)
- [llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll](llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll)
- [llvm/test/CodeGen/PowerPC/aix-cc-abi.ll](llvm/test/CodeGen/PowerPC/aix-cc-abi.ll)
- [llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir](llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir)
- [llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir](llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir)
- [llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir](llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir)
- [llvm/test/CodeGen/PowerPC/fold-rlwinm.mir](llvm/test/CodeGen/PowerPC/fold-rlwinm.mir)
- [llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir](llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir)
- [llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir](llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir)
- [llvm/test/CodeGen/PowerPC/sext_elimination.mir](llvm/test/CodeGen/PowerPC/sext_elimination.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll)
- [llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll](llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir)
- [llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll](llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll)
- [llvm/test/DebugInfo/ARM/call-site-callee-operand.ll](llvm/test/DebugInfo/ARM/call-site-callee-operand.ll)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s](llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro.s](llvm/test/MC/AArch64/SVE/ldapro-stlro.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch.s](llvm/test/MC/AArch64/SVE2/directive-arch.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension.s)
- [llvm/test/MC/AArch64/directive-arch-negative.s](llvm/test/MC/AArch64/directive-arch-negative.s)
- [llvm/test/MC/AArch64/directive-arch.s](llvm/test/MC/AArch64/directive-arch.s)
- [llvm/test/MC/AArch64/directive-arch_extension-negative.s](llvm/test/MC/AArch64/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/directive-arch_extension.s](llvm/test/MC/AArch64/directive-arch_extension.s)
- [llvm/test/MachineVerifier/dead-def-aliasing.mir](llvm/test/MachineVerifier/dead-def-aliasing.mir)
- [llvm/test/TableGen/RegClassByHwMode.td](llvm/test/TableGen/RegClassByHwMode.td)
- [llvm/test/TableGen/RegisterClassCopyCost.td](llvm/test/TableGen/RegisterClassCopyCost.td)
- [llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td](llvm/test/TableGen/RegisterInfoEmitter-noncovered-subreg-lanemask.td)
- [llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td](llvm/test/TableGen/RegisterInfoEmitter-superreg-masks.td)
- [llvm/test/TableGen/aarch64-apple-tuning-features.td](llvm/test/TableGen/aarch64-apple-tuning-features.td)
- [llvm/test/TableGen/getRegClassFromMatchKind.td](llvm/test/TableGen/getRegClassFromMatchKind.td)
- [llvm/unittests/CodeGen/MachineInstrTest.cpp](llvm/unittests/CodeGen/MachineInstrTest.cpp)
- [llvm/unittests/TargetParser/TargetParserTest.cpp](llvm/unittests/TargetParser/TargetParserTest.cpp)
- [llvm/utils/TableGen/AsmMatcherEmitter.cpp](llvm/utils/TableGen/AsmMatcherEmitter.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.cpp](llvm/utils/TableGen/Common/CodeGenRegisters.cpp)
- [llvm/utils/TableGen/Common/CodeGenRegisters.h](llvm/utils/TableGen/Common/CodeGenRegisters.h)
- [llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp](llvm/utils/TableGen/Common/SubtargetFeatureInfo.cpp)
- [llvm/utils/TableGen/DXILEmitter.cpp](llvm/utils/TableGen/DXILEmitter.cpp)
- [llvm/utils/TableGen/RegisterBankEmitter.cpp](llvm/utils/TableGen/RegisterBankEmitter.cpp)
- [llvm/utils/TableGen/RegisterInfoEmitter.cpp](llvm/utils/TableGen/RegisterInfoEmitter.cpp)
- [mlir/lib/TableGen/Attribute.cpp](mlir/lib/TableGen/Attribute.cpp)
- [mlir/lib/TableGen/Builder.cpp](mlir/lib/TableGen/Builder.cpp)
- [mlir/lib/TableGen/Property.cpp](mlir/lib/TableGen/Property.cpp)
- [mlir/lib/TableGen/Type.cpp](mlir/lib/TableGen/Type.cpp)

</details>



## Purpose and Scope

This document provides an overview of LLVM's target-specific backend systems, which are responsible for lowering target-independent LLVM IR to architecture-specific machine code. Target backends implement instruction selection, register allocation integration, calling conventions, and code emission for specific processor architectures. Each backend provides customized lowering strategies through the `TargetLowering` interface and defines legal operations, types, and optimization patterns for its target architecture.

As a parent page, this overview introduces the common architecture shared across backends—such as subtarget feature management, instruction information (`TargetInstrInfo`), register information (`TargetRegisterInfo`), and target-parsing libraries (`TargetParser`). For deep technical details on individual backends, refer to the child pages:
- [AArch64 Backend](#5.1)
- [X86 Backend](#5.2)
- [RISC-V Backend](#5.3)
- [AMDGPU Backend](#5.4)
- [SPIRV, DirectX, and HLSL Backends](#5.5)
- [Other Backends: ARM, PowerPC, WebAssembly, and LoongArch](#5.6)

For information about the target-independent SelectionDAG framework used by backends, see [SelectionDAG and Target Lowering Framework](#4.1). For architecture-agnostic optimization passes that precede backend lowering, see [LLVM Optimization Infrastructure](#3).

Sources: [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-58](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:1-42](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47]()

---

## Backend Architecture Overview

LLVM target backends transform target-independent SelectionDAG or GlobalISel representations into machine-specific instructions through a series of lowering, legalization, and selection phases. Each backend inherits from `TargetLowering` and customizes operation legality, type support, and instruction patterns. Target parsing utilities (such as those in `llvm/lib/TargetParser/`) process hardware features and CPU strings at both frontend and backend boundaries.

### Diagram: Backend Compilation Flow
```mermaid
graph TB
    subgraph "Target-Independent IR"
        [LLVMIR] --> [SDBuilder]
        LLVMIR["LLVM IR<br/>(target-independent)"]
        SDBuilder["SelectionDAGBuilder<br/>IR to DAG conversion"]
    end
    
    subgraph "Backend Framework"
        [TLI]
        [SelectDAG]
        [Legalizer]
        [Combiner]
        TLI["TargetLowering<br/>Base class interface"]
        SelectDAG["SelectionDAG<br/>Target-independent DAG"]
        Legalizer["DAGLegalizer<br/>Type/Op legalization"]
        Combiner["DAGCombiner<br/>Optimization"]
    end
    
    subgraph "Backend Implementations"
        [X86TM]
        [AArch64TM]
        [RISCVTM]
        [GCNSub]
        X86TM["X86TargetMachine<br/>X86TargetMachine.cpp"]
        AArch64TM["AArch64TargetMachine<br/>AArch64TargetMachine.cpp"]
        RISCVTM["RISCVTargetMachine<br/>RISCVTargetMachine.cpp"]
        GCNSub["GCNSubtarget<br/>GCNSubtarget.h"]
    end
    
    subgraph "Instruction Selection & Target Parser"
        [ISel]
        [TableGen]
        [TargetParser]
        ISel["InstructionSelector<br/>Pattern matching"]
        TableGen["TableGen Patterns<br/>*.td instruction defs"]
        TargetParser["TargetParser<br/>AMDGPUTargetParser.cpp"]
    end
    
    subgraph "Machine IR"
        [MIR]
        [RegAlloc]
        [AsmPrinter]
        MIR["MachineInstr<br/>Machine instructions"]
        RegAlloc["Register Allocator"]
        AsmPrinter["Assembly Emission"]
    end
    
    SDBuilder --> SelectDAG
    SelectDAG --> TLI
    
    TLI --> X86TM
    TLI --> AArch64TM
    TLI --> RISCVTM
    TLI --> GCNSub
    
    Legalizer["Legalizer<br/>llvm/CodeGen/GlobalISel/Legalizer.h"]
    Combiner["Combiner<br/>llvm/CodeGen/GlobalISel/Combiner.h"]
    ISel["InstructionSelect<br/>llvm/CodeGen/GlobalISel/InstructionSelect.h"]

    X86TM --> Legalizer
    AArch64TM --> Legalizer
    RISCVTM --> Legalizer
    GCNSub --> Legalizer
    
    Legalizer --> Combiner
    Combiner --> ISel
    
    TableGen -.-> ISel
    TargetParser -.-> GCNSub
    ISel --> MIR
    MIR --> RegAlloc
    RegAlloc --> AsmPrinter
```
Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-25](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-25](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/lib/Passes/PassBuilder.cpp:113-116]()

---

## Target Lowering and Instruction Info

The `TargetLowering` class provides the primary interface for backend-specific customization. Additionally, `TargetInstrInfo` (implemented as `SIInstrInfo`, `X86InstrInfo`, `AArch64InstrInfo`, and `RISCVInstrInfo`) provides hooks for instruction properties, such as branch analysis, stack slot access, and rematerialization. Subtarget feature management is handled via TableGen-generated subtarget structures (such as `GCNSubtarget` and `AMDGPU::getFeatureBitset`) that configure hardware capabilities at runtime and compile time [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125]().

### Diagram: Core Backend Class Interaction
```mermaid
graph TD
    subgraph "Backend Interface Classes"
        TII["TargetInstrInfo<br/>llvm/include/llvm/CodeGen/TargetInstrInfo.h"]
        TM["TargetMachine<br/>llvm/Target/TargetMachine.h"]
        Subtarget["TargetSubtargetInfo<br/>llvm/include/llvm/CodeGen/TargetSubtargetInfo.h"]
    end

    subgraph "Backend Implementations"
        SIInstrInfo["SIInstrInfo<br/>llvm/lib/Target/AMDGPU/SIInstrInfo.h<br/>- isVALU()<br/>- resultDependsOnExec()"]
        X86InstrInfo["X86InstrInfo<br/>llvm/lib/Target/X86/X86InstrInfo.h<br/>- isCoalescableExtInstr()"]
        AArch64InstrInfo["AArch64InstrInfo<br/>llvm/lib/Target/AArch64/AArch64InstrInfo.h<br/>- getInstSizeInBytes()"]
        RISCVInstrInfo["RISCVInstrInfo<br/>llvm/lib/Target/RISCV/RISCVInstrInfo.h<br/>- isLoadFromStackSlot()"]
        AArch64TargetMachine["AArch64TargetMachine<br/>llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-20"]
        X86TargetMachine["X86TargetMachine<br/>llvm/lib/Target/X86/X86TargetMachine.cpp"]
        RISCVTargetMachine["RISCVTargetMachine<br/>llvm/lib/Target/RISCV/RISCVTargetMachine.cpp"]
        GCNSubtarget["GCNSubtarget<br/>llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47"]
    end

    TII --> SIInstrInfo
    TII --> X86InstrInfo
    TII --> AArch64InstrInfo
    TII --> RISCVInstrInfo

    TM --> AArch64TargetMachine
    TM --> X86TargetMachine
    TM --> RISCVTargetMachine

    Subtarget --> GCNSubtarget
```
Sources: [llvm/include/llvm/CodeGen/TargetInstrInfo.h:1-50](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-50](), [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp:104-187]()

### Operation Action Configuration

Backends configure how each operation is handled for each value type through `setOperationAction()`. 

| Action | Description | Example Usage |
|--------|-------------|---------------|
| `Legal` | Supported by target | X86 `i32` `ADD` |
| `Promote` | Promote to larger type | `i8` arithmetic to `i32` |
| `Expand` | Expand to simpler ops | Handled via `TargetLowering` hooks |
| `Custom` | Backend hook | Target-specific legalization |

Sources: [llvm/include/llvm/CodeGen/TargetInstrInfo.h:1-50](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-125](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-50](), [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp:104-187]()

---

## Major Backends Overview

LLVM includes a wide variety of target backends ranging from general-purpose CPUs to specialized GPU and accelerator architectures.

### 5.1 AArch64 Backend
The AArch64 backend targets the 64-bit ARM architecture. It provides comprehensive support for NEON fixed-length vectors, SVE (Scalable Vector Extension) scalable vectors, and SME (Scalable Matrix Extension) ABI handling. It utilizes TableGen definitions (`AArch64InstrInfo.td`, `AArch64SVEInstrInfo.td`, `SVEInstrFormats.td`) and supports both SelectionDAG and GlobalISel instruction selection paths. The AArch64 pass pipeline is initialized in `LLVMInitializeAArch64Target()` [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-166](). For details, see [AArch64 Backend](#5.1).

Sources: [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:1-166]()

### 5.2 X86 Backend
The X86 backend supports Intel and AMD x86-32 and x86-64 architectures. It handles complex instruction sets spanning SSE, AVX, and AVX-512, alongside specialized features like PDEP/PEXT, PCLMULQDQ carry-less multiplication, GFNI, APX conditional copies (`CCMP`), big-integer legalization, and AMX matrix intrinsic lowering. The X86 pass pipeline is initialized in `LLVMInitializeX86Target()` [llvm/lib/Target/X86/X86TargetMachine.cpp:1-166](). For details, see [X86 Backend](#5.2).

Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-40](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-166]()

### 5.3 RISC-V Backend
The RISC-V backend implements the modular RISC-V ISA, supporting RV32I/RV64I bases as well as the Packed SIMD (`P`) extension, Vector (`V`) extension with scalable vectors, Zvk cryptography instructions, and vendor extensions (such as Qualcomm Xqci and Andes extensions). ISA feature management is driven by TableGen feature definitions. The RISC-V pass pipeline is initialized in `LLVMInitializeRISCVTarget()` [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154](). For details, see [RISC-V Backend](#5.3).

Sources: [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42](), [llvm/lib/Target/RISCV/RISCVFeatures.td:1-30](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:114-154]()

### 5.4 AMDGPU Backend
The AMDGPU backend targets AMD GCN and CDNA GPU architectures. It implements custom lowering via `SIISelLowering` and `AMDGPUISelLowering`, hazard recognition in `SIInstrInfo`, register allocation and frame index elimination in `SIRegisterInfo`, and memory synchronization tracking via `SIInsertWaitcnts`. Target parsing is managed through `AMDGPUTargetParser.cpp` and `GCNSubtarget`. For details, see [AMDGPU Backend](#5.4).

Sources: [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47]()

### 5.5 SPIRV, DirectX, and HLSL Backends
These backends target non-traditional and shading language execution environments. The SPIR-V backend supports Vulkan and OpenCL execution models; the DirectX backend translates IR to DXIL via `DXIL.td` and related analysis passes; and the HLSL backend integrates semantic analysis (`SemaHLSL`) and builtin code generation. Additionally, the NVPTX backend supports NVIDIA PTX targets. For details, see [SPIRV, DirectX, and HLSL Backends](#5.5).

Sources: [llvm/docs/ReleaseNotes.md:169-172]()

### 5.6 Other Backends: ARM, PowerPC, WebAssembly, and LoongArch
LLVM also maintains robust support for other architectures: the ARM/Thumb backend with NEON and FastISel [llvm/lib/Target/ARM/ARMFastISel.cpp:1-30](); the PowerPC backend supporting Altivec and VSX vector extensions; the WebAssembly backend featuring `CFGStackify` and Emscripten EH/SjLj handling [llvm/lib/Target/WebAssembly/WebAssemblyCodeGenPassBuilder.cpp:1-30](); and the LoongArch backend with `LSX` and `LASX` vector extensions. The ARM pass pipeline is initialized in `LLVMInitializeARMTarget()` [llvm/lib/Target/ARM/ARMTargetMachine.cpp:91-120](). For details, see [Other Backends: ARM, PowerPC, WebAssembly, and LoongArch](#5.6).

Sources: [llvm/lib/Target/ARM/ARMTargetMachine.cpp:1-30](), [llvm/lib/Target/PowerPC/PPCTargetMachine.cpp:1-30](), [llvm/lib/Target/ARM/ARMFastISel.cpp:1-30](), [llvm/lib/Target/WebAssembly/WebAssemblyCodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/ARM/ARMTargetMachine.cpp:91-120]()

---

## Target Parser and Feature Management

Target-specific features, CPU names, and subarch mappings are validated and parsed through LLVM's `TargetParser` library (`llvm/lib/TargetParser/`). For instance, `AMDGPUTargetParser.cpp` and `AMDGPUTargetParser.h` define GPU kinds (`GPUKind`), feature bitsets (`AMDGPUFeatureBitset`), ISA versions, and compatibility helpers between driver and backend components [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53](). The `TargetParser` also includes unit tests like `TargetParserTest.cpp` to ensure correct parsing of ARM and AArch64 architectures [llvm/unittests/TargetParser/TargetParserTest.cpp:1-30]().

### Diagram: Target Parser Feature Lookup Flow
```mermaid
graph TD
    subgraph "Driver / Frontend"
        ClangDriver["Clang Driver<br/>clang/lib/Driver/Driver.cpp"]
        AMDGPUToolChain["AMDGPU Toolchain Feature Detection<br/>clang/lib/Driver/ToolChains/AMDGPU.cpp"]
    end

    subgraph "TargetParser Library"
        AMDGPUTargetParser["AMDGPUTargetParser.cpp<br/>- getAMDGPUInfo()<br/>- parseArchAMDGCN()"]
        TargetParserHeader["AMDGPUTargetParser.h<br/>GPUKind, AMDGPUFeatureBitset"]
        TargetParserTest["TargetParserTest.cpp<br/>Unit testing for ARM/AArch64 parsing"]
    end

    subgraph "Backend Subtarget"
        GCNSubtarget["GCNSubtarget<br/>llvm/lib/Target/AMDGPU/GCNSubtarget.h"]
        AMDGPUTargetDefEmitter["AMDGPUTargetDefEmitter.cpp<br/>TableGen GPU table emitter"]
    end

    ClangDriver --> AMDGPUTargetParser
    AMDGPUToolChain --> AMDGPUTargetParser
    AMDGPUTargetParser --> TargetParserHeader
    AMDGPUTargetParser --> GCNSubtarget
    AMDGPUTargetDefEmitter -.-> AMDGPUTargetParser
    TargetParserTest --> AMDGPUTargetParser
```
Sources: [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/utils/TableGen/Basic/AMDGPUTargetDefEmitter.cpp:1-35](), [llvm/unittests/TargetParser/TargetParserTest.cpp:1-30](), [clang/lib/Driver/Driver.cpp:10-26]()

---

## Key Backend Files and Entry Points

| Backend | Key Instruction Info / Lowering | Purpose |
|---------|-------------------|---------|
| **X86** | `X86CodeGenPassBuilder.cpp` | Pass pipeline construction [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30]() |
| **AArch64** | `AArch64TargetMachine.cpp` | Target initialization and pass configuration [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58]() |
| **RISC-V** | `RISCVTargetMachine.cpp` | RISC-V target machine definition and subtarget setup [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42]() |
| **AMDGPU** | `GCNSubtarget.h` / `AMDGPUTargetParser.cpp` | Subtarget feature management and ISA versioning [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/lib/TargetParser/AMDGPUTargetParser.cpp:1-25]() |
| **TargetParser** | `AMDGPUTargetParser.h` | Hardware feature recognition and subarch parsing [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53]() |

Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:1-30](), [llvm/lib/Target/AArch64/AArch64TargetMachine.cpp:12-58](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:13-42](), [llvm/lib/Target/AMDGPU/GCNSubtarget.h:45-47](), [llvm/include/llvm/TargetParser/AMDGPUTargetParser.h:32-53]()

---

# Page: AArch64 Backend

# AArch64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/test/CodeGen/AArch64/sme-inline-streaming-attrs.c](clang/test/CodeGen/AArch64/sme-inline-streaming-attrs.c)
- [clang/test/Driver/aarch64-v98a.c](clang/test/Driver/aarch64-v98a.c)
- [clang/test/Driver/print-supported-extensions-aarch64.c](clang/test/Driver/print-supported-extensions-aarch64.c)
- [llvm/include/llvm/Analysis/TargetTransformInfo.h](llvm/include/llvm/Analysis/TargetTransformInfo.h)
- [llvm/include/llvm/Analysis/TargetTransformInfoImpl.h](llvm/include/llvm/Analysis/TargetTransformInfoImpl.h)
- [llvm/include/llvm/CodeGen/BasicTTIImpl.h](llvm/include/llvm/CodeGen/BasicTTIImpl.h)
- [llvm/include/llvm/CodeGen/TargetInstrInfo.h](llvm/include/llvm/CodeGen/TargetInstrInfo.h)
- [llvm/lib/Analysis/TargetTransformInfo.cpp](llvm/lib/Analysis/TargetTransformInfo.cpp)
- [llvm/lib/CodeGen/MachineVerifier.cpp](llvm/lib/CodeGen/MachineVerifier.cpp)
- [llvm/lib/CodeGen/ShrinkWrap.cpp](llvm/lib/CodeGen/ShrinkWrap.cpp)
- [llvm/lib/Target/AArch64/AArch64AsmPrinter.cpp](llvm/lib/Target/AArch64/AArch64AsmPrinter.cpp)
- [llvm/lib/Target/AArch64/AArch64FastISel.cpp](llvm/lib/Target/AArch64/AArch64FastISel.cpp)
- [llvm/lib/Target/AArch64/AArch64Features.td](llvm/lib/Target/AArch64/AArch64Features.td)
- [llvm/lib/Target/AArch64/AArch64FrameLowering.cpp](llvm/lib/Target/AArch64/AArch64FrameLowering.cpp)
- [llvm/lib/Target/AArch64/AArch64FrameLowering.h](llvm/lib/Target/AArch64/AArch64FrameLowering.h)
- [llvm/lib/Target/AArch64/AArch64ISelDAGToDAG.cpp](llvm/lib/Target/AArch64/AArch64ISelDAGToDAG.cpp)
- [llvm/lib/Target/AArch64/AArch64ISelLowering.cpp](llvm/lib/Target/AArch64/AArch64ISelLowering.cpp)
- [llvm/lib/Target/AArch64/AArch64InstrFormats.td](llvm/lib/Target/AArch64/AArch64InstrFormats.td)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.cpp](llvm/lib/Target/AArch64/AArch64InstrInfo.cpp)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.h](llvm/lib/Target/AArch64/AArch64InstrInfo.h)
- [llvm/lib/Target/AArch64/AArch64InstrInfo.td](llvm/lib/Target/AArch64/AArch64InstrInfo.td)
- [llvm/lib/Target/AArch64/AArch64MachineFunctionInfo.h](llvm/lib/Target/AArch64/AArch64MachineFunctionInfo.h)
- [llvm/lib/Target/AArch64/AArch64PerfectShuffle.h](llvm/lib/Target/AArch64/AArch64PerfectShuffle.h)
- [llvm/lib/Target/AArch64/AArch64PointerAuth.cpp](llvm/lib/Target/AArch64/AArch64PointerAuth.cpp)
- [llvm/lib/Target/AArch64/AArch64PointerAuth.h](llvm/lib/Target/AArch64/AArch64PointerAuth.h)
- [llvm/lib/Target/AArch64/AArch64Processors.td](llvm/lib/Target/AArch64/AArch64Processors.td)
- [llvm/lib/Target/AArch64/AArch64PrologueEpilogue.cpp](llvm/lib/Target/AArch64/AArch64PrologueEpilogue.cpp)
- [llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td](llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td)
- [llvm/lib/Target/AArch64/AArch64Subtarget.h](llvm/lib/Target/AArch64/AArch64Subtarget.h)
- [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp](llvm/lib/Target/AArch64/AArch64TargetTransformInfo.cpp)
- [llvm/lib/Target/AArch64/AArch64TargetTransformInfo.h](llvm/lib/Target/AArch64/AArch64TargetTransformInfo.h)
- [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp](llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp)
- [llvm/lib/Target/AArch64/GISel/AArch64CallLowering.cpp](llvm/lib/Target/AArch64/GISel/AArch64CallLowering.cpp)
- [llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp](llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp)
- [llvm/lib/Target/AArch64/GISel/AArch64PostLegalizerLowering.cpp](llvm/lib/Target/AArch64/GISel/AArch64PostLegalizerLowering.cpp)
- [llvm/lib/Target/AArch64/SVEInstrFormats.td](llvm/lib/Target/AArch64/SVEInstrFormats.td)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp](llvm/lib/Target/ARM/ARMBaseInstrInfo.cpp)
- [llvm/lib/Target/ARM/ARMBaseInstrInfo.h](llvm/lib/Target/ARM/ARMBaseInstrInfo.h)
- [llvm/lib/Target/ARM/ARMInstrInfo.cpp](llvm/lib/Target/ARM/ARMInstrInfo.cpp)
- [llvm/lib/Target/ARM/ARMTargetTransformInfo.cpp](llvm/lib/Target/ARM/ARMTargetTransformInfo.cpp)
- [llvm/lib/Target/ARM/ARMTargetTransformInfo.h](llvm/lib/Target/ARM/ARMTargetTransformInfo.h)
- [llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp](llvm/lib/Target/Hexagon/HexagonHardwareLoops.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp](llvm/lib/Target/Hexagon/HexagonInstrInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonInstrInfo.h](llvm/lib/Target/Hexagon/HexagonInstrInfo.h)
- [llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp](llvm/lib/Target/Hexagon/HexagonOptAddrMode.cpp)
- [llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp](llvm/lib/Target/Hexagon/HexagonRegisterInfo.cpp)
- [llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp](llvm/lib/Target/Hexagon/HexagonVLIWPacketizer.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.cpp](llvm/lib/Target/Lanai/LanaiInstrInfo.cpp)
- [llvm/lib/Target/Lanai/LanaiInstrInfo.h](llvm/lib/Target/Lanai/LanaiInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.cpp](llvm/lib/Target/PowerPC/PPCInstrInfo.cpp)
- [llvm/lib/Target/PowerPC/PPCInstrInfo.h](llvm/lib/Target/PowerPC/PPCInstrInfo.h)
- [llvm/lib/Target/PowerPC/PPCMIPeephole.cpp](llvm/lib/Target/PowerPC/PPCMIPeephole.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.cpp](llvm/lib/Target/RISCV/RISCVInstrInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.h](llvm/lib/Target/RISCV/RISCVInstrInfo.h)
- [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp](llvm/lib/Target/RISCV/RISCVTargetTransformInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVTargetTransformInfo.h](llvm/lib/Target/RISCV/RISCVTargetTransformInfo.h)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp](llvm/lib/Target/SystemZ/SystemZInstrInfo.cpp)
- [llvm/lib/Target/SystemZ/SystemZInstrInfo.h](llvm/lib/Target/SystemZ/SystemZInstrInfo.h)
- [llvm/lib/Target/X86/X86InstrInfo.cpp](llvm/lib/Target/X86/X86InstrInfo.cpp)
- [llvm/lib/Target/X86/X86InstrInfo.h](llvm/lib/Target/X86/X86InstrInfo.h)
- [llvm/test/Analysis/CostModel/AArch64/bsl.ll](llvm/test/Analysis/CostModel/AArch64/bsl.ll)
- [llvm/test/Analysis/CostModel/AArch64/free-widening-casts.ll](llvm/test/Analysis/CostModel/AArch64/free-widening-casts.ll)
- [llvm/test/Analysis/CostModel/AArch64/mask-beforefirst.ll](llvm/test/Analysis/CostModel/AArch64/mask-beforefirst.ll)
- [llvm/test/Analysis/CostModel/AArch64/masked_compress_load.ll](llvm/test/Analysis/CostModel/AArch64/masked_compress_load.ll)
- [llvm/test/Analysis/CostModel/AArch64/masked_expand_load.ll](llvm/test/Analysis/CostModel/AArch64/masked_expand_load.ll)
- [llvm/test/Analysis/CostModel/AArch64/pdep-pext.ll](llvm/test/Analysis/CostModel/AArch64/pdep-pext.ll)
- [llvm/test/Analysis/CostModel/ARM/shuffle.ll](llvm/test/Analysis/CostModel/ARM/shuffle.ll)
- [llvm/test/Analysis/CostModel/RISCV/mask-beforefirst.ll](llvm/test/Analysis/CostModel/RISCV/mask-beforefirst.ll)
- [llvm/test/Analysis/CostModel/RISCV/shuffle-interleave.ll](llvm/test/Analysis/CostModel/RISCV/shuffle-interleave.ll)
- [llvm/test/Analysis/CostModel/RISCV/vp-intrinsics.ll](llvm/test/Analysis/CostModel/RISCV/vp-intrinsics.ll)
- [llvm/test/Analysis/CostModel/X86/intrinsic-cost-kinds.ll](llvm/test/Analysis/CostModel/X86/intrinsic-cost-kinds.ll)
- [llvm/test/Analysis/CostModel/X86/pdep.ll](llvm/test/Analysis/CostModel/X86/pdep.ll)
- [llvm/test/Analysis/CostModel/X86/pext.ll](llvm/test/Analysis/CostModel/X86/pext.ll)
- [llvm/test/Analysis/CostModel/X86/reduction.ll](llvm/test/Analysis/CostModel/X86/reduction.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/insert-subvector.ll](llvm/test/CodeGen/AArch64/GlobalISel/insert-subvector.ll)
- [llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-shuffle-splat.mir](llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-shuffle-splat.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-uzp.mir](llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-uzp.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-zip.mir](llvm/test/CodeGen/AArch64/GlobalISel/postlegalizer-lowering-zip.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/ptrauth-elf-got.mir](llvm/test/CodeGen/AArch64/GlobalISel/ptrauth-elf-got.mir)
- [llvm/test/CodeGen/AArch64/GlobalISel/split-wide-shifts-multiway.ll](llvm/test/CodeGen/AArch64/GlobalISel/split-wide-shifts-multiway.ll)
- [llvm/test/CodeGen/AArch64/aarch64-bit-gen.ll](llvm/test/CodeGen/AArch64/aarch64-bit-gen.ll)
- [llvm/test/CodeGen/AArch64/aarch64-histcnt-dag-combine-hang.ll](llvm/test/CodeGen/AArch64/aarch64-histcnt-dag-combine-hang.ll)
- [llvm/test/CodeGen/AArch64/and-mask-variable.ll](llvm/test/CodeGen/AArch64/and-mask-variable.ll)
- [llvm/test/CodeGen/AArch64/arm64-ccmp.ll](llvm/test/CodeGen/AArch64/arm64-ccmp.ll)
- [llvm/test/CodeGen/AArch64/arm64-dup.ll](llvm/test/CodeGen/AArch64/arm64-dup.ll)
- [llvm/test/CodeGen/AArch64/arm64-neon-aba-abd.ll](llvm/test/CodeGen/AArch64/arm64-neon-aba-abd.ll)
- [llvm/test/CodeGen/AArch64/arm64-non-pow2-ldst.ll](llvm/test/CodeGen/AArch64/arm64-non-pow2-ldst.ll)
- [llvm/test/CodeGen/AArch64/arm64-rev.ll](llvm/test/CodeGen/AArch64/arm64-rev.ll)
- [llvm/test/CodeGen/AArch64/arm64-trn.ll](llvm/test/CodeGen/AArch64/arm64-trn.ll)
- [llvm/test/CodeGen/AArch64/arm64-uzp.ll](llvm/test/CodeGen/AArch64/arm64-uzp.ll)
- [llvm/test/CodeGen/AArch64/arm64ec-varargs.ll](llvm/test/CodeGen/AArch64/arm64ec-varargs.ll)
- [llvm/test/CodeGen/AArch64/bitinsert-bitextract-fp.ll](llvm/test/CodeGen/AArch64/bitinsert-bitextract-fp.ll)
- [llvm/test/CodeGen/AArch64/bitinsert-bitextract.ll](llvm/test/CodeGen/AArch64/bitinsert-bitextract.ll)
- [llvm/test/CodeGen/AArch64/div-i256.ll](llvm/test/CodeGen/AArch64/div-i256.ll)
- [llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll](llvm/test/CodeGen/AArch64/dup-ext-load-combine.ll)
- [llvm/test/CodeGen/AArch64/fcvt-i256.ll](llvm/test/CodeGen/AArch64/fcvt-i256.ll)
- [llvm/test/CodeGen/AArch64/fdiv-combine.ll](llvm/test/CodeGen/AArch64/fdiv-combine.ll)
- [llvm/test/CodeGen/AArch64/frem-power2.ll](llvm/test/CodeGen/AArch64/frem-power2.ll)
- [llvm/test/CodeGen/AArch64/fsh.ll](llvm/test/CodeGen/AArch64/fsh.ll)
- [llvm/test/CodeGen/AArch64/funnel-shift.ll](llvm/test/CodeGen/AArch64/funnel-shift.ll)
- [llvm/test/CodeGen/AArch64/hoist-and-by-const-from-lshr-in-eqcmp-zero.ll](llvm/test/CodeGen/AArch64/hoist-and-by-const-from-lshr-in-eqcmp-zero.ll)
- [llvm/test/CodeGen/AArch64/hoist-and-by-const-from-shl-in-eqcmp-zero.ll](llvm/test/CodeGen/AArch64/hoist-and-by-const-from-shl-in-eqcmp-zero.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.ll](llvm/test/CodeGen/AArch64/madd-combine.ll)
- [llvm/test/CodeGen/AArch64/madd-combine.mir](llvm/test/CodeGen/AArch64/madd-combine.mir)
- [llvm/test/CodeGen/AArch64/neon-bitwise-instructions.ll](llvm/test/CodeGen/AArch64/neon-bitwise-instructions.ll)
- [llvm/test/CodeGen/AArch64/ptrauth-dead-clobbers.ll](llvm/test/CodeGen/AArch64/ptrauth-dead-clobbers.ll)
- [llvm/test/CodeGen/AArch64/ptrauth-isel.ll](llvm/test/CodeGen/AArch64/ptrauth-isel.ll)
- [llvm/test/CodeGen/AArch64/reassocmls.ll](llvm/test/CodeGen/AArch64/reassocmls.ll)
- [llvm/test/CodeGen/AArch64/select_const.ll](llvm/test/CodeGen/AArch64/select_const.ll)
- [llvm/test/CodeGen/AArch64/shift-i256.ll](llvm/test/CodeGen/AArch64/shift-i256.ll)
- [llvm/test/CodeGen/AArch64/shift-mod.ll](llvm/test/CodeGen/AArch64/shift-mod.ll)
- [llvm/test/CodeGen/AArch64/shift.ll](llvm/test/CodeGen/AArch64/shift.ll)
- [llvm/test/CodeGen/AArch64/shiftregister-from-and.ll](llvm/test/CodeGen/AArch64/shiftregister-from-and.ll)
- [llvm/test/CodeGen/AArch64/shrink-wrap-phi.ll](llvm/test/CodeGen/AArch64/shrink-wrap-phi.ll)
- [llvm/test/CodeGen/AArch64/shuffle-insert-zero.ll](llvm/test/CodeGen/AArch64/shuffle-insert-zero.ll)
- [llvm/test/CodeGen/AArch64/shuffle-slide-to-shift.ll](llvm/test/CodeGen/AArch64/shuffle-slide-to-shift.ll)
- [llvm/test/CodeGen/AArch64/sme-callee-save-restore-pairs.ll](llvm/test/CodeGen/AArch64/sme-callee-save-restore-pairs.ll)
- [llvm/test/CodeGen/AArch64/sme-vg-to-stack.ll](llvm/test/CodeGen/AArch64/sme-vg-to-stack.ll)
- [llvm/test/CodeGen/AArch64/sme-za-non-sibling-tailcall.ll](llvm/test/CodeGen/AArch64/sme-za-non-sibling-tailcall.ll)
- [llvm/test/CodeGen/AArch64/sme-za-tailcall-fpdiff-align.ll](llvm/test/CodeGen/AArch64/sme-za-tailcall-fpdiff-align.ll)
- [llvm/test/CodeGen/AArch64/sme2-fp8-intrinsics-cvt.ll](llvm/test/CodeGen/AArch64/sme2-fp8-intrinsics-cvt.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-int-dots.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-int-dots.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-ld1.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-ld1.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-ldnt1.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-ldnt1.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-qcvt.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-qcvt.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-qrshr.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-qrshr.ll)
- [llvm/test/CodeGen/AArch64/sme2-intrinsics-vdot.ll](llvm/test/CodeGen/AArch64/sme2-intrinsics-vdot.ll)
- [llvm/test/CodeGen/AArch64/sve-callee-save-restore-groups-frame-layout.ll](llvm/test/CodeGen/AArch64/sve-callee-save-restore-groups-frame-layout.ll)
- [llvm/test/CodeGen/AArch64/sve-callee-save-restore-pairs.ll](llvm/test/CodeGen/AArch64/sve-callee-save-restore-pairs.ll)
- [llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-fixed-length-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll](llvm/test/CodeGen/AArch64/sve-intrinsics-and-not.ll)
- [llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll](llvm/test/CodeGen/AArch64/sve-nontemporal-masked-ldst.ll)
- [llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-expandload.ll](llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-expandload.ll)
- [llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-gather-scatter.ll](llvm/test/CodeGen/AArch64/sve-streaming-mode-fixed-length-masked-gather-scatter.ll)
- [llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll](llvm/test/CodeGen/AArch64/sve-strict-round-discard.ll)
- [llvm/test/CodeGen/AArch64/swifttail-fpdiff-align.ll](llvm/test/CodeGen/AArch64/swifttail-fpdiff-align.ll)
- [llvm/test/CodeGen/AArch64/tail-call-stack-args.ll](llvm/test/CodeGen/AArch64/tail-call-stack-args.ll)
- [llvm/test/CodeGen/AArch64/tbl-loops.ll](llvm/test/CodeGen/AArch64/tbl-loops.ll)
- [llvm/test/CodeGen/AArch64/vector-ldst-offset.ll](llvm/test/CodeGen/AArch64/vector-ldst-offset.ll)
- [llvm/test/CodeGen/AArch64/wide-scalar-shift-legalization.ll](llvm/test/CodeGen/AArch64/wide-scalar-shift-legalization.ll)
- [llvm/test/CodeGen/AArch64/zext-to-tbl.ll](llvm/test/CodeGen/AArch64/zext-to-tbl.ll)
- [llvm/test/CodeGen/ARM/arm-shrink-wrapping-linux.ll](llvm/test/CodeGen/ARM/arm-shrink-wrapping-linux.ll)
- [llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll](llvm/test/CodeGen/ARM/machine-sink-debug-instr.ll)
- [llvm/test/CodeGen/PowerPC/aix-cc-abi.ll](llvm/test/CodeGen/PowerPC/aix-cc-abi.ll)
- [llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir](llvm/test/CodeGen/PowerPC/cmp-opt-cr0-live.mir)
- [llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir](llvm/test/CodeGen/PowerPC/convert-ri-addi-to-ri.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs-out-of-range.mir)
- [llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir](llvm/test/CodeGen/PowerPC/convert-rr-to-ri-instrs.mir)
- [llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir](llvm/test/CodeGen/PowerPC/fixup-kill-dead-flag-crash.mir)
- [llvm/test/CodeGen/PowerPC/fold-rlwinm.mir](llvm/test/CodeGen/PowerPC/fold-rlwinm.mir)
- [llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir](llvm/test/CodeGen/PowerPC/peephole-elim-extsw-subreg-input.mir)
- [llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir](llvm/test/CodeGen/PowerPC/peephole-replaceInstr-after-eliminate-extsw.mir)
- [llvm/test/CodeGen/PowerPC/sext_elimination.mir](llvm/test/CodeGen/PowerPC/sext_elimination.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv32.ll)
- [llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll](llvm/test/CodeGen/RISCV/GlobalISel/fpr-gpr-copy-rv64.ll)
- [llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll](llvm/test/CodeGen/RISCV/machine-sink-jumptable-edge-split.ll)
- [llvm/test/CodeGen/SystemZ/store_nonbytesized_vecs.ll](llvm/test/CodeGen/SystemZ/store_nonbytesized_vecs.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.ll)
- [llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir](llvm/test/CodeGen/SystemZ/twoaddr-risbg-cc-liveintervals.mir)
- [llvm/test/CodeGen/Thumb2/mve-memtp-loop.ll](llvm/test/CodeGen/Thumb2/mve-memtp-loop.ll)
- [llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/compress-evex-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir](llvm/test/CodeGen/X86/apx/two-address-shld-shrd-commute.mir)
- [llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll](llvm/test/CodeGen/X86/kcfi-conditional-tailcall.ll)
- [llvm/test/DebugInfo/ARM/call-site-callee-operand.ll](llvm/test/DebugInfo/ARM/call-site-callee-operand.ll)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s](llvm/test/MC/AArch64/SVE/ldapro-stlro-diagnostics.s)
- [llvm/test/MC/AArch64/SVE/ldapro-stlro.s](llvm/test/MC/AArch64/SVE/ldapro-stlro.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch.s](llvm/test/MC/AArch64/SVE2/directive-arch.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/SVE2/directive-arch_extension.s](llvm/test/MC/AArch64/SVE2/directive-arch_extension.s)
- [llvm/test/MC/AArch64/directive-arch-negative.s](llvm/test/MC/AArch64/directive-arch-negative.s)
- [llvm/test/MC/AArch64/directive-arch.s](llvm/test/MC/AArch64/directive-arch.s)
- [llvm/test/MC/AArch64/directive-arch_extension-negative.s](llvm/test/MC/AArch64/directive-arch_extension-negative.s)
- [llvm/test/MC/AArch64/directive-arch_extension.s](llvm/test/MC/AArch64/directive-arch_extension.s)
- [llvm/test/MachineVerifier/dead-def-aliasing.mir](llvm/test/MachineVerifier/dead-def-aliasing.mir)
- [llvm/test/TableGen/aarch64-apple-tuning-features.td](llvm/test/TableGen/aarch64-apple-tuning-features.td)
- [llvm/test/Transforms/CodeGenPrepare/AArch64/sink-free-instructions.ll](llvm/test/Transforms/CodeGenPrepare/AArch64/sink-free-instructions.ll)
- [llvm/test/Transforms/Inline/AArch64/sme-pstatesm-attrs.ll](llvm/test/Transforms/Inline/AArch64/sme-pstatesm-attrs.ll)
- [llvm/test/Transforms/Inline/AArch64/sme-pstatesm-inline-transitive.ll](llvm/test/Transforms/Inline/AArch64/sme-pstatesm-inline-transitive.ll)
- [llvm/test/Transforms/LoopStrengthReduce/AArch64/postidx-load.ll](llvm/test/Transforms/LoopStrengthReduce/AArch64/postidx-load.ll)
- [llvm/test/Transforms/LoopStrengthReduce/AArch64/vscale-fixups.ll](llvm/test/Transforms/LoopStrengthReduce/AArch64/vscale-fixups.ll)
- [llvm/test/Transforms/LoopStrengthReduce/ARM/ivchain-ARM.ll](llvm/test/Transforms/LoopStrengthReduce/ARM/ivchain-ARM.ll)
- [llvm/test/Transforms/LoopStrengthReduce/RISCV/loop-exit-equality.ll](llvm/test/Transforms/LoopStrengthReduce/RISCV/loop-exit-equality.ll)
- [llvm/test/Transforms/LoopUnroll/X86/pr46430-inseltpoison.ll](llvm/test/Transforms/LoopUnroll/X86/pr46430-inseltpoison.ll)
- [llvm/test/Transforms/LoopUnroll/X86/pr46430.ll](llvm/test/Transforms/LoopUnroll/X86/pr46430.ll)
- [llvm/test/Transforms/LoopVectorize/RISCV/strided-access-wide-stride.ll](llvm/test/Transforms/LoopVectorize/RISCV/strided-access-wide-stride.ll)
- [llvm/test/Transforms/LoopVectorize/RISCV/strided-accesses-narrow-iv.ll](llvm/test/Transforms/LoopVectorize/RISCV/strided-accesses-narrow-iv.ll)
- [llvm/test/Transforms/SLPVectorizer/AArch64/multiple_reduction.ll](llvm/test/Transforms/SLPVectorizer/AArch64/multiple_reduction.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/intrinsic-splat-operands.ll](llvm/test/Transforms/SLPVectorizer/RISCV/intrinsic-splat-operands.ll)
- [llvm/test/Transforms/SLPVectorizer/RISCV/iss231116.ll](llvm/test/Transforms/SLPVectorizer/RISCV/iss231116.ll)
- [llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-load.ll](llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-load.ll)
- [llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-store.ll](llvm/test/Transforms/ScalarizeMaskedMemIntrin/AArch64/expand-masked-store.ll)

</details>



## Purpose and Scope

This document describes the AArch64 backend in LLVM, which is responsible for lowering target-independent LLVM IR into AArch64-specific machine instructions. The backend handles instruction selection, register allocation, calling conventions, and architecture-specific optimizations for ARM64 processors. For information about other target backends, see X86 Backend ([5.2]()) and RISC-V Backend ([5.3]()). For general backend code generation infrastructure, see LLVM Code Generation and Instruction Selection ([4]()).

The AArch64 backend supports multiple vector extensions including NEON (fixed-length vectors) and SVE (Scalable Vector Extension), as well as advanced features like SME (Scalable Matrix Extension), pointer authentication, and various ARMv8/v9 architectural extensions.

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:1-110]()`

## Architecture Overview

The AArch64 backend follows LLVM's standard target lowering framework, centered around the `AArch64TargetLowering` class that inherits from `TargetLowering`. It supports two primary instruction selection paths: the mature SelectionDAG path and the newer GlobalISel framework.

### Backend Structure and Data Flow

```mermaid
graph TB
    subgraph "LLVM IR Input"
        LLVMIR["LLVMIR"]
    end
    
    subgraph "AArch64 Target Configuration"
        AArch64TL["AArch64TargetLowering"]
        Subtarget["AArch64Subtarget"]
        CallingConv["AArch64CallingConvention"]
    end
    
    subgraph "SelectionDAG Path"
        SDBuilder["SelectionDAGBuilder"]
        DAG["SelectionDAG"]
        Legalize["Legalization"]
        DAGCombine["DAGCombiner"]
        ISelDAG["Instruction Selection"]
    end

    subgraph "GlobalISel Path"
        IRTrans["IRTranslator"]
        Legalizer["AArch64LegalizerInfo"]
        RegBank["AArch64RegisterBankInfo"]
        GISel["AArch64InstructionSelector"]
    end
    
    LLVMIR --> SDBuilder
    LLVMIR --> IRTrans
    
    AArch64TL -.->|configures| DAG
    Subtarget -.->|provides features| AArch64TL
    CallingConv -.->|handles calls| AArch64TL
    
    SDBuilder --> DAG --> Legalize --> DAGCombine --> ISelDAG
    IRTrans --> Legalizer --> RegBank --> GISel
    
    ISelDAG --> MachineInstr["Machine Instructions"]
    GISel --> MachineInstr
```

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:1-110](), [llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp:70-95]()`

## Core Classes and Configuration

### AArch64TargetLowering

The `AArch64TargetLowering` class is the central component that configures how LLVM IR operations are lowered. It defines the legality of types and operations based on the `AArch64Subtarget`.

| Component | Purpose | Key Methods / Members |
|-----------|---------|-------------|
| **Constructor** | Initializes legal operations and types | `AArch64TargetLowering()` `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:1-110]()` |
| **Operation Actions** | Defines legality of ISD operations | `setOperationAction()`, `setOperationPromotedToType()` |
| **Custom Lowering** | Handles target-specific lowering | `LowerOperation()`, `ReplaceNodeResults()` |
| **Calling Conventions** | Manages function calls | `LowerCall()`, `LowerFormalArguments()` |
| **DAG Combines** | Performs target-specific optimizations | `PerformDAGCombine()` |

### Subtarget Features

The `AArch64Subtarget` provides architecture feature detection. Features are defined in TableGen and queried via C++ methods.

*   **Vector Extensions:** NEON (`isNeonAvailable()`), SVE (`hasSVE()`), SME (`hasSME()`). `[llvm/lib/Target/AArch64/AArch64InstrInfo.td:89-105]()`
*   **Crypto/Security:** AES, SHA2, SHA3, SM4, Pointer Auth (`hasPAuth()`). `[llvm/lib/Target/AArch64/AArch64InstrInfo.td:61-100]()`
*   **Architecture Versions:** v8.0a through v9.4a. `[llvm/lib/Target/AArch64/AArch64InstrInfo.td:21-50]()`

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:1-110](), [llvm/lib/Target/AArch64/AArch64InstrInfo.td:1-105]()`

## Instruction Selection Paths

### SelectionDAG Lowering

The SelectionDAG path uses `AArch64ISelLowering` to convert generic `ISD` nodes into target-specific `AArch64ISD` nodes.

*   **Custom ISD Nodes:** Includes `ADDS`, `SUBS`, `CSEL`, `CSINC`, `DUP`, `MOVI`, and SVE-specific nodes like `LD1_MERGE_ZERO`. `[llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:47-65]()`
*   **Lowering Strategy:** Complex operations like `ISD::SETCC` are lowered to AArch64 condition flags. `CondCodeVT` and `FlagsVT` are used to represent condition codes and NZCV flags. `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:116-121]()`

### GlobalISel Framework

AArch64 has extensive support for GlobalISel, including a dedicated legalizer and register bank selector implemented via `AArch64InstructionSelector`.

*   **Legalizer:** `AArch64LegalizerInfo` defines legality for generic opcodes across scalars, pointers, and vectors (fixed and scalable). `[llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp:14-50]()`
*   **Register Banks:** `AArch64RegisterBankInfo` manages three primary banks: `GPR` (General Purpose), `FPR` (Floating Point/Vector), and `CCR` (Condition Code).

```mermaid
graph LR
    subgraph "AArch64 Register Banks"
        GPR["GPRBank"]
        FPR["FPRBank"]
        CCR["CCRegBank"]
    end
    
    subgraph "Code Entities"
        RBI["AArch64RegisterBankInfo"]
        GPRID["AArch64::GPRRegBankID"]
        FPRID["AArch64::FPRRegBankID"]
        CCRID["AArch64::CCRegBankID"]
    end
    
    RBI --> GPRID --> GPR
    RBI --> FPRID --> FPR
    RBI --> CCRID --> CCR
```

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:116-121](), [llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp:14-95]()`

## Vector Architecture Support

### NEON (Fixed-length)

NEON supports 64-bit and 128-bit fixed-length vectors. The backend provides optimized patterns for bitwise operations, shuffles, and arithmetic.

*   **Type Lowering:** Types like `v16i8`, `v8i16`, `v4i32`, and `v2i64` are marked legal in the legalizer. `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:133-171]()`

### SVE (Scalable Vector Extension)

SVE introduces scalable vectors (`nxv...` types) and predicated execution.

*   **Predicate Types:** Supports `nxv16i1` down to `nxv2i1`. `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:173-188]()`
*   **Merge Semantics:** SVE instructions often include a governing predicate and a "merging" behavior for inactive lanes:
    *   `_MERGE_ZERO`: Inactive lanes are zeroed. `[llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:21-23]()`
    *   `_MERGE_PASSTHRU`: Inactive lanes preserve the value from a source operand. `[llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:24-27]()`
*   **Gather/Scatter:** Specialized nodes like `GLD1_MERGE_ZERO` handle non-contiguous memory access. `[llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:105-123]()`

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:133-188](), [llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:21-123]()`

## Instruction Definitions (`AArch64InstrInfo.td`, `AArch64SVEInstrInfo.td`, `SVEInstrFormats.td`)

Instruction definitions leverage TableGen files under `llvm/lib/Target/AArch64/`. 

*   `AArch64InstrInfo.td`: Defines standard scalar, NEON, and system instructions along with architecture feature predicates (`HasV8_0a`, `HasPAuth`, `HasNEON`). `[llvm/lib/Target/AArch64/AArch64InstrInfo.td:21-105]()`
*   `AArch64SVEInstrInfo.td` and `SVEInstrFormats.td`: Describe SVE instruction classes, operand decoding, and pattern mappings to `AArch64ISD` nodes. `[llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:1-65]()`

Sources: `[llvm/lib/Target/AArch64/AArch64InstrInfo.td:21-105](), [llvm/lib/Target/AArch64/AArch64SVEInstrInfo.td:1-65]()`

## Condition Optimization, Load/Store Optimization, and Machine Outlining

*   **Condition Optimization:** The backend optimizes condition codes, folding multiple comparisons or merging boolean operations using conditional compare instructions (`CCMP`, `CCMN`). This is managed in `AArch64InstructionSelector` and target lowering hooks. `[llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp:128-143]()`
*   **Load/Store Optimization:** The `AArch64LoadStoreOpt` pass analyzes adjacent loads and stores to form load/store pair instructions (`LDP`/`STP`), improving memory bandwidth utilization. `[llvm/lib/Target/AArch64/AArch64InstrInfo.cpp:80-114]()`
*   **Machine Outlining:** The machine outliner identifies repetitive instruction sequences across functions and extracts them into outlined subroutines, reducing code size. `[llvm/lib/Target/AArch64/AArch64InstrInfo.cpp:80-171]()`

Sources: `[llvm/lib/Target/AArch64/AArch64InstrInfo.cpp:80-171](), [llvm/lib/Target/AArch64/GISel/AArch64InstructionSelector.cpp:128-143]()`

## AArch64 Pass Pipeline, SME ABI Handling, and Pointer Authentication

The backend executes a sequence of machine-level passes to optimize the generated code.

### Pass Registry

The AArch64 pass pipeline is defined in `AArch64PassRegistry.def` and `AArch64TargetMachine.cpp`.

| Pass Name | Command-line Flag | Function |
|-----------|-------------------|----------|
| `AArch64A57FPLoadBalancing` | `aarch64-a57-fp-load-balancing` | Balances FP ops across ports on Cortex-A57. |
| `AArch64BranchTargets` | `aarch64-branch-targets` | Insert BTI instructions for security. |
| `AArch64ConditionalCompares` | `aarch64-ccmp` | Formation of CCMP instructions. |
| `AArch64ConditionOptimizer` | `aarch64-condopt` | Optimize redundant CMPs. |
| `AArch64LoadStoreOpt` | `aarch64-ldst-opt` | Form LDP/STP instructions. |
| `AArch64PointerAuth` | `aarch64-ptrauth` | Handles pointer authentication signing/stripping. |

### Specialized Extensions Handling

*   **SME (Scalable Matrix Extension):** Handled via frame lowering and stack layout adjustments for ZA state and streaming modes (`PSTATE.SM`). `[llvm/lib/Target/AArch64/AArch64FrameLowering.cpp:1-134]()`
*   **Pointer Authentication:** Implemented in `AArch64PointerAuth.cpp` and supported by instructions defined with `HasPAuth`, providing security by signing and verifying pointers using hardware keys. `[llvm/lib/Target/AArch64/AArch64InstrInfo.cpp:13-23](), [llvm/lib/Target/AArch64/AArch64InstrInfo.td:61-64]()`

Sources: `[llvm/lib/Target/AArch64/AArch64InstrInfo.cpp:13-23](), [llvm/lib/Target/AArch64/AArch64InstrInfo.td:61-64](), [llvm/lib/Target/AArch64/AArch64FrameLowering.cpp:1-134]()`

## Calling Convention Implementation

The backend implements the Procedure Call Standard for the AArch64 Architecture (AAPCS64).

*   **Argument Registers:** 
    *   **GPR:** `X0-X7` for integer and pointer arguments. `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:122-124]()`
    *   **FPR:** `Q0-Q7` for floating-point and vector arguments. `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:125-127]()`
*   **Lowering Logic:** Implemented in `LowerFormalArguments`, `LowerCall`, and `LowerReturn` within `AArch64TargetLowering`.

Sources: `[llvm/lib/Target/AArch64/AArch64ISelLowering.cpp:122-132]()`

---

# Page: X86 Backend

# X86 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/docs/LFI.md](llvm/docs/LFI.md)
- [llvm/include/llvm/CodeGen/Passes.h](llvm/include/llvm/CodeGen/Passes.h)
- [llvm/include/llvm/IR/MDBuilder.h](llvm/include/llvm/IR/MDBuilder.h)
- [llvm/include/llvm/IR/ProfDataUtils.h](llvm/include/llvm/IR/ProfDataUtils.h)
- [llvm/include/llvm/InitializePasses.h](llvm/include/llvm/InitializePasses.h)
- [llvm/include/llvm/Passes/MachinePassRegistry.def](llvm/include/llvm/Passes/MachinePassRegistry.def)
- [llvm/include/llvm/Passes/PassBuilder.h](llvm/include/llvm/Passes/PassBuilder.h)
- [llvm/lib/CodeGen/CodeGen.cpp](llvm/lib/CodeGen/CodeGen.cpp)
- [llvm/lib/IR/CMakeLists.txt](llvm/lib/IR/CMakeLists.txt)
- [llvm/lib/IR/Function.cpp](llvm/lib/IR/Function.cpp)
- [llvm/lib/IR/IROptions.cpp](llvm/lib/IR/IROptions.cpp)
- [llvm/lib/IR/IROptions.h](llvm/lib/IR/IROptions.h)
- [llvm/lib/IR/MDBuilder.cpp](llvm/lib/IR/MDBuilder.cpp)
- [llvm/lib/IR/ProfDataUtils.cpp](llvm/lib/IR/ProfDataUtils.cpp)
- [llvm/lib/Passes/PassBuilder.cpp](llvm/lib/Passes/PassBuilder.cpp)
- [llvm/lib/Passes/PassBuilderPipelines.cpp](llvm/lib/Passes/PassBuilderPipelines.cpp)
- [llvm/lib/Passes/PassesOptions.h](llvm/lib/Passes/PassesOptions.h)
- [llvm/lib/Passes/PassesOptions.td](llvm/lib/Passes/PassesOptions.td)
- [llvm/lib/Target/X86/CMakeLists.txt](llvm/lib/Target/X86/CMakeLists.txt)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h](llvm/lib/Target/X86/MCTargetDesc/X86MCLFIRewriter.h)
- [llvm/lib/Target/X86/X86.h](llvm/lib/Target/X86/X86.h)
- [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp](llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp)
- [llvm/lib/Target/X86/X86ISelDAGToDAG.cpp](llvm/lib/Target/X86/X86ISelDAGToDAG.cpp)
- [llvm/lib/Target/X86/X86ISelLowering.cpp](llvm/lib/Target/X86/X86ISelLowering.cpp)
- [llvm/lib/Target/X86/X86InstrAVX512.td](llvm/lib/Target/X86/X86InstrAVX512.td)
- [llvm/lib/Target/X86/X86InstrCompiler.td](llvm/lib/Target/X86/X86InstrCompiler.td)
- [llvm/lib/Target/X86/X86InstrFragments.td](llvm/lib/Target/X86/X86InstrFragments.td)
- [llvm/lib/Target/X86/X86InstrFragmentsSIMD.td](llvm/lib/Target/X86/X86InstrFragmentsSIMD.td)
- [llvm/lib/Target/X86/X86InstrSSE.td](llvm/lib/Target/X86/X86InstrSSE.td)
- [llvm/lib/Target/X86/X86InstrVecCompiler.td](llvm/lib/Target/X86/X86InstrVecCompiler.td)
- [llvm/lib/Target/X86/X86LFIRewritePass.cpp](llvm/lib/Target/X86/X86LFIRewritePass.cpp)
- [llvm/lib/Target/X86/X86PadShortFunction.cpp](llvm/lib/Target/X86/X86PadShortFunction.cpp)
- [llvm/lib/Target/X86/X86PassRegistry.def](llvm/lib/Target/X86/X86PassRegistry.def)
- [llvm/lib/Target/X86/X86SelectionDAGInfo.cpp](llvm/lib/Target/X86/X86SelectionDAGInfo.cpp)
- [llvm/lib/Target/X86/X86TargetMachine.cpp](llvm/lib/Target/X86/X86TargetMachine.cpp)
- [llvm/test/Analysis/CostModel/X86/shuffle-broadcast.ll](llvm/test/Analysis/CostModel/X86/shuffle-broadcast.ll)
- [llvm/test/Analysis/CostModel/X86/shuffle-mask-broadcast.ll](llvm/test/Analysis/CostModel/X86/shuffle-mask-broadcast.ll)
- [llvm/test/Analysis/CostModel/X86/shuffle-splat.ll](llvm/test/Analysis/CostModel/X86/shuffle-splat.ll)
- [llvm/test/CodeGen/AMDGPU/shufflevector.v3bf16.v2bf16.ll](llvm/test/CodeGen/AMDGPU/shufflevector.v3bf16.v2bf16.ll)
- [llvm/test/CodeGen/AMDGPU/shufflevector.v3f16.v2f16.ll](llvm/test/CodeGen/AMDGPU/shufflevector.v3f16.v2f16.ll)
- [llvm/test/CodeGen/AMDGPU/shufflevector.v3i16.v2i16.ll](llvm/test/CodeGen/AMDGPU/shufflevector.v3i16.v2i16.ll)
- [llvm/test/CodeGen/NVPTX/insert-vector-elt-shuffle-i8.ll](llvm/test/CodeGen/NVPTX/insert-vector-elt-shuffle-i8.ll)
- [llvm/test/CodeGen/X86/2011-06-12-FastAllocSpill.ll](llvm/test/CodeGen/X86/2011-06-12-FastAllocSpill.ll)
- [llvm/test/CodeGen/X86/PR40322.ll](llvm/test/CodeGen/X86/PR40322.ll)
- [llvm/test/CodeGen/X86/aext-and-trunc-avx512.ll](llvm/test/CodeGen/X86/aext-and-trunc-avx512.ll)
- [llvm/test/CodeGen/X86/atomic-cmp-fold.ll](llvm/test/CodeGen/X86/atomic-cmp-fold.ll)
- [llvm/test/CodeGen/X86/atomic-load-store.ll](llvm/test/CodeGen/X86/atomic-load-store.ll)
- [llvm/test/CodeGen/X86/atomic-unordered.ll](llvm/test/CodeGen/X86/atomic-unordered.ll)
- [llvm/test/CodeGen/X86/avx512-insert-extract.ll](llvm/test/CodeGen/X86/avx512-insert-extract.ll)
- [llvm/test/CodeGen/X86/avx512-masked_memop-16-8.ll](llvm/test/CodeGen/X86/avx512-masked_memop-16-8.ll)
- [llvm/test/CodeGen/X86/avx512bw-intrinsics-fast-isel.ll](llvm/test/CodeGen/X86/avx512bw-intrinsics-fast-isel.ll)
- [llvm/test/CodeGen/X86/avx512fp16-combine-fmsubadd-fadd.ll](llvm/test/CodeGen/X86/avx512fp16-combine-fmsubadd-fadd.ll)
- [llvm/test/CodeGen/X86/avx512fp16-combine-fmsubadd.ll](llvm/test/CodeGen/X86/avx512fp16-combine-fmsubadd.ll)
- [llvm/test/CodeGen/X86/avx512fp16-intrinsics.ll](llvm/test/CodeGen/X86/avx512fp16-intrinsics.ll)
- [llvm/test/CodeGen/X86/avx512fp16-mov.ll](llvm/test/CodeGen/X86/avx512fp16-mov.ll)
- [llvm/test/CodeGen/X86/avx512fp16-novl.ll](llvm/test/CodeGen/X86/avx512fp16-novl.ll)
- [llvm/test/CodeGen/X86/bfloat.ll](llvm/test/CodeGen/X86/bfloat.ll)
- [llvm/test/CodeGen/X86/bitcast-and-setcc-128.ll](llvm/test/CodeGen/X86/bitcast-and-setcc-128.ll)
- [llvm/test/CodeGen/X86/bzhi-standalone-mask.ll](llvm/test/CodeGen/X86/bzhi-standalone-mask.ll)
- [llvm/test/CodeGen/X86/combine-storetomstore.ll](llvm/test/CodeGen/X86/combine-storetomstore.ll)
- [llvm/test/CodeGen/X86/dag-topological-sort.ll](llvm/test/CodeGen/X86/dag-topological-sort.ll)
- [llvm/test/CodeGen/X86/fmaddsub-combine-bf16.ll](llvm/test/CodeGen/X86/fmaddsub-combine-bf16.ll)
- [llvm/test/CodeGen/X86/fmaddsub-combine-fp16.ll](llvm/test/CodeGen/X86/fmaddsub-combine-fp16.ll)
- [llvm/test/CodeGen/X86/icmp-abs-C-vec.ll](llvm/test/CodeGen/X86/icmp-abs-C-vec.ll)
- [llvm/test/CodeGen/X86/lfi-align-sjlj.ll](llvm/test/CodeGen/X86/lfi-align-sjlj.ll)
- [llvm/test/CodeGen/X86/lfi-align.ll](llvm/test/CodeGen/X86/lfi-align.ll)
- [llvm/test/CodeGen/X86/llc-pipeline-npm.ll](llvm/test/CodeGen/X86/llc-pipeline-npm.ll)
- [llvm/test/CodeGen/X86/load-partial-dot-product.ll](llvm/test/CodeGen/X86/load-partial-dot-product.ll)
- [llvm/test/CodeGen/X86/pr216504.ll](llvm/test/CodeGen/X86/pr216504.ll)
- [llvm/test/CodeGen/X86/pr222714.ll](llvm/test/CodeGen/X86/pr222714.ll)
- [llvm/test/CodeGen/X86/pr226389.ll](llvm/test/CodeGen/X86/pr226389.ll)
- [llvm/test/CodeGen/X86/pr231640.ll](llvm/test/CodeGen/X86/pr231640.ll)
- [llvm/test/CodeGen/X86/sjlj-shadow-stack-dead-eflags.ll](llvm/test/CodeGen/X86/sjlj-shadow-stack-dead-eflags.ll)
- [llvm/test/CodeGen/X86/switch.ll](llvm/test/CodeGen/X86/switch.ll)
- [llvm/test/MC/X86/LFI/control-flow-errors.s](llvm/test/MC/X86/LFI/control-flow-errors.s)
- [llvm/test/Other/new-pm-defaults.ll](llvm/test/Other/new-pm-defaults.ll)
- [llvm/test/Other/new-pm-lto-defaults.ll](llvm/test/Other/new-pm-lto-defaults.ll)
- [llvm/test/Other/opt-pipeline-attributor-enable.ll](llvm/test/Other/opt-pipeline-attributor-enable.ll)
- [llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll](llvm/test/Transforms/PGOProfile/profcheck-integration-pipelines.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll](llvm/test/Transforms/PhaseOrdering/X86/expand-memcmp-middle-end.ll)
- [llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll](llvm/test/Transforms/PhaseOrdering/lto-is-constant.ll)
- [llvm/test/Transforms/VectorCombine/X86/narrow-phi-of-shuffles.ll](llvm/test/Transforms/VectorCombine/X86/narrow-phi-of-shuffles.ll)
- [llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/IR/BUILD.gn)

</details>



## Purpose and Scope

The X86 backend translates LLVM IR into optimized machine instructions for x86 and x86-64 architectures. This page documents key subsystems of the X86 backend, including `X86TargetLowering` configuration governed by subtarget features (`SSE`, `AVX`, `AVX-512`), parallel bit deposit/extract (`PDEP`/`PEXT`) and carry-less multiplication (`PCLMULQDQ`/`VPCLMULQDQ`) lowering, funnel shifts and rotations, Galois Field New Instructions (`GFNI`), Advanced Performance Extensions (`APX`) conditional compare (`CCMP`) lowering, big-integer legalization, the X86 pass pipeline, and Advanced Matrix Extensions (`AMX`) matrix intrinsic lowering.

For background on LLVM's instruction selection framework, consult [SelectionDAG and Target Lowering Framework]() and [LLVM Code Generation and Instruction Selection]().

Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:1-21](), [llvm/lib/Target/X86/X86TargetMachine.cpp:1-22]()

---

## Architecture and X86TargetLowering Configuration

The X86 backend anchors its instruction selection and target-specific legalization in `X86TargetLowering`, which is initialized via `X86TargetLowering::X86TargetLowering` [llvm/lib/Target/X86/X86ISelLowering.cpp:72-74](). The constructor queries `X86Subtarget` features to establish target-specific legal types, operation actions, boolean representations, and scheduling heuristics.

### Component-to-Code Entity Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        TM["X86 Target Machine"]
        Subtarget["X86 Subtarget Feature Detection"]
        Lowering["Target Instruction Lowering"]
        Selection["DAG-to-DAG Instruction Selection"]
    end
    
    subgraph "Code Entity Space"
        X86TM["class X86TargetMachine<br/>llvm/lib/Target/X86/X86TargetMachine.h"]
        X86Sub["class X86Subtarget<br/>llvm/lib/Target/X86/X86Subtarget.h"]
        X86TL["class X86TargetLowering<br/>llvm/lib/Target/X86/X86ISelLowering.cpp"]
        X86DAG["class X86DAGToDAGISel<br/>llvm/lib/Target/X86/X86ISelDAGToDAG.cpp"]
    end
    
    TM --> X86TM
    Subtarget --> X86Sub
    Lowering --> X86TL
    Selection --> X86DAG
    
    X86TM -->|configures| X86Sub
    X86Sub -->|informs| X86TL
    X86TL -->|lowers to| X86DAG
```
Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:72-74](), [llvm/lib/Target/X86/X86TargetMachine.cpp:13-22]()

### Lowering Configuration Flow

`X86TargetLowering` sets boolean contents (`ZeroOrOneBooleanContent` for scalar conditions and `ZeroOrNegativeOneBooleanContent` for vector masks) [llvm/lib/Target/X86/X86ISelLowering.cpp:81-83](), configures execution scheduling preferences (`Sched::ILP` for 64-bit and Atom subtargets vs. `Sched::RegPressure` for 32-bit) [llvm/lib/Target/X86/X86ISelLowering.cpp:92-97](), and sets up slow division bypassing [llvm/lib/Target/X86/X86ISelLowering.cpp:101-107]().

```mermaid
graph TB
    Title["Lowering Configuration Flow"] --> Init["X86TargetLowering::X86TargetLowering()"]
    Init --> CheckSubtarget["X86Subtarget Feature Inspection"]
    CheckSubtarget --> BoolSetup["Configure Boolean Contents<br/>setBooleanContents() / setBooleanVectorContents()"]
    CheckSubtarget --> SchedSetup["Set Scheduling Preference<br/>setSchedulingPreference()"]
    CheckSubtarget --> DivBypass["Configure Divide Bypassing<br/>addBypassSlowDiv()"]
    
    SchedSetup --> CheckAtom{"Subtarget.isAtom()?"}
    CheckAtom -->|Yes| SetILP["Sched::ILP"]
    CheckAtom -->|No| Check64{"Subtarget.is64Bit()?"}
    Check64 -->|Yes| SetILP
    Check64 -->|No| SetReg["Sched::RegPressure"]
    
    DivBypass --> CheckDiv32{"Subtarget.hasSlowDivide32()?"}
    CheckDiv32 -->|Yes| Bypass32["Bypass 32-bit Divides with 8-bit"]
    CheckDiv32 -->|No| Done["Configuration Complete"]
```
Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:72-107]()

---

## PDEP/PEXT and PCLMULQDQ Carry-Less Multiplication Lowering

### Parallel Bit Deposit and Extract (`PDEP`/`PEXT`)
The X86 backend supports lowering `PDEP` and `PEXT` intrinsic operations and vector variants across SSE, AVX2, and AVX-512 subtargets. When native hardware instructions are absent or when lowering vector bit manipulations (e.g., `<64 x i8>` or `<16 x i8>`), the backend expands these operations into multi-instruction lookup, bit-shift, and parallel shuffle sequences [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178](). The `X86TargetLowering` class handles the legalization of these operations within `X86TargetLowering::LowerPDEP` and `X86TargetLowering::LowerPEXT` to convert `ISD::PDEP` and `ISD::PEXT` DAG nodes into X86 instructions.

### Carry-Less Multiplication (`PCLMULQDQ`/`VPCLMULQDQ`)
Carry-less multiplication instructions perform polynomial multiplication over GF(2)[x] without carries. The backend lowers carry-less multiplication intrinsics to `PCLMULQDQ` (128-bit SSE/AVX) and `VPCLMULQDQ` (AVX-512), enabling high-performance Galois/Counter Mode (GCM) and cryptographic hashing. The `X86TargetLowering::LowerINTRINSIC_W_CHAIN` method recognizes and lowers `llvm.x86.pclmulqdq` and `llvm.x86.vpclmulqdq` intrinsics.

Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178](), [llvm/lib/Target/X86/X86SelectionDAGInfo.cpp:31-53]()

---

## Funnel Shifts, Rotations, and GFNI

### Funnel Shifts and Bit Rotations
Funnel shift operations (`fshl`, `fshr`) and bit rotations are lowered directly to native X86 instructions (`rol`, `ror`) when supported. For vector types (`<16 x i8>`, `<8 x i16>`, etc.), rotation patterns are decomposed into vector shifts (`psllw`, `psrlw`) and logical blending (`por`, `pxor`) [llvm/lib/Target/X86/X86ISelLowering.cpp:170-178](). The `X86TargetLowering::LowerFUNNELSHIFT` function handles the lowering of `ISD::FUNNELSHIFT` operations.

### Galois Field New Instructions (`GFNI`)
The backend leverages `GFNI` (Galois Field New Instructions, introduced in AVX-512 / Ice Lake architectures) to accelerate vector rotations, matrix multiplications over finite fields, and bit permutations. The pattern matcher recognizes rotate-like byte transformations and emits `vgf2p8affineqb` or related GFNI instructions [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178](). The `X86TargetLowering` class includes logic to identify opportunities for using GFNI instructions within its `LowerVECTOR_SHUFFLE` or `LowerINTRINSIC_W_CHAIN` methods.

Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:170-178]()

---

## APX CCMP (Conditional Compare) Integration

Intel Advanced Performance Extensions (APX) introduce conditional compare (`CCMP`) instructions. These instructions combine a comparison with a condition code update based on prior flag states, reducing branch mispredictions and eliminating conditional branch chains.

### Branch Merging and CCMP Bias
The X86 backend controls branch merging heuristics via command-line options defined in `X86ISelLowering.cpp` [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178](). Instruction cost thresholds are evaluated against subtarget capabilities to determine whether to emit conditional compare sequences or split conditional branches.

```mermaid
graph TB
    Title["APX CCMP Branch Merging Integration"] --> CondTree["Conditional Branch Tree (e.g. a == b && c > d)"]
    CondTree --> CostEval["Evaluate Instruction Cost vs. Branch Cost"]
    CostEval --> HasCCmp{"Subtarget Supports CCMP?"}
    HasCCmp -->|Yes| ApplyBias["Apply CCMP Cost Bias"]
    HasCCmp -->|No| BaseCost["Use Base Instruction Cost"]
    ApplyBias --> MergeDecision{"Cost < Threshold?"}
    BaseCost --> MergeDecision
    MergeDecision -->|Yes| EmitCCmp["Emit CCMP Instruction Sequence"]
    MergeDecision -->|No| EmitBranch["Emit Split Conditional Branches"]
```
Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178]()

---

## Big-Integer Legalization

X86 targets must legalize integers wider than native register widths (such as `i512` or `i1024`). The backend decomposes wide integer arithmetic and shifts into multi-word operations. The `X86TargetLowering` class contains extensive logic for legalizing various operations on large integer types by breaking them down into operations on smaller, native register sizes (32-bit or 64-bit) [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178]().

### Big-Integer Shift Lowering
For wide integer shift operations:
1. The shift amount is masked to fit the operation width [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178]().
2. Upper quadwords are shifted using double-precision shift instructions (`shldq` / `shrdq`) which propagate bits across 64-bit boundaries.
3. The lowest quadword is shifted using standard single-register shift instructions (`shlq` / `shrq`).
The `X86TargetLowering::LowerShift` function is a key entry point for handling these wide shifts, analyzing the shift amount and operand width to determine the optimal sequence of shift instructions.

Sources: [llvm/lib/Target/X86/X86ISelLowering.cpp:1-178]()

---

## X86 Pass Pipeline and AMX Matrix Intrinsic Lowering

Following instruction selection, the X86 backend runs a specialized sequence of machine function passes to optimize register states, handle vector/floating-point transition overhead, and manage Advanced Matrix Extensions (AMX) tile configurations.

### X86 Pass Pipeline Architecture

```mermaid
graph LR
    Title["X86 Machine Pass Pipeline"] --> ISel["DAG Instruction Selection<br/>class X86DAGToDAGISel<br/>llvm/lib/Target/X86/X86ISelDAGToDAG.cpp"]
    ISel --> VZero["X86InsertVZeroUpper"]
    VZero --> AMXPre["X86PreTileConfig"]
    AMXPre --> AMXLower["X86LowerAMXIntrinsics"]
    AMXLower --> AMXConfig["X86TileConfig"]
    AMXConfig --> FinalEmit["AsmPrinter / Machine Code Emission<br/>class X86AsmPrinter<br/>llvm/lib/Target/X86/X86AsmPrinter.h"]
```
Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:86-140](), [llvm/test/CodeGen/X86/llc-pipeline-npm.ll:40-86]()

### Key Machine Passes

| Pass Name | Class / File | Role |
|-----------|--------------|------|
| `X86InsertVZeroUpper` | `llvm/lib/Target/X86/X86InsertVZeroUpper.cpp` | Inserts `vzeroupper` instructions to prevent AVX/SSE penalty states when transitioning between 256/512-bit vector code and legacy 128-bit code [llvm/test/CodeGen/X86/llc-pipeline-npm.ll:68-68](). |
| `X86LowerAMXIntrinsics` | `llvm/lib/Target/X86/X86LowerAMXIntrinsics.cpp` | Lowers high-level AMX matrix intrinsics (`tdpbf16ps`, `tdpbuud`, etc.) into machine instructions. This pass translates abstract AMX operations into concrete X86 machine instructions [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:91-91](). |
| `X86PreTileConfig` | `llvm/lib/Target/X86/X86PreTileConfig.cpp` | Analyzes AMX tile register liveness to optimize configuration placement and determine where `tilecfg` should be placed [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:157-157](). |
| `X86TileConfig` | `llvm/lib/Target/X86/X86TileConfig.cpp` | Inserts `ldtilecfg` stack configuration sequences prior to AMX tile usage [llvm/lib/Target/X86/X86TargetMachine.cpp:76-78](). |

Sources: [llvm/lib/Target/X86/X86CodeGenPassBuilder.cpp:86-140](), [llvm/lib/Target/X86/X86TargetMachine.cpp:56-105](), [llvm/test/CodeGen/X86/llc-pipeline-npm.ll:40-86]()

---

# Page: RISC-V Backend

# RISC-V Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/BuiltinsRISCV.td](clang/include/clang/Basic/BuiltinsRISCV.td)
- [clang/lib/CodeGen/TargetBuiltins/RISCV.cpp](clang/lib/CodeGen/TargetBuiltins/RISCV.cpp)
- [clang/lib/Headers/riscv_packed_simd.h](clang/lib/Headers/riscv_packed_simd.h)
- [clang/lib/Sema/SemaRISCV.cpp](clang/lib/Sema/SemaRISCV.cpp)
- [clang/test/CodeGen/RISCV/lto-module-asm-abi.c](clang/test/CodeGen/RISCV/lto-module-asm-abi.c)
- [clang/test/CodeGen/RISCV/rvp-intrinsics.c](clang/test/CodeGen/RISCV/rvp-intrinsics.c)
- [clang/test/Driver/print-supported-extensions-riscv.c](clang/test/Driver/print-supported-extensions-riscv.c)
- [clang/test/Driver/riscv-profiles.c](clang/test/Driver/riscv-profiles.c)
- [clang/test/Preprocessor/riscv-target-features.c](clang/test/Preprocessor/riscv-target-features.c)
- [clang/test/Sema/riscv-psati-width-out-of-range.c](clang/test/Sema/riscv-psati-width-out-of-range.c)
- [cross-project-tests/.clang-format](cross-project-tests/.clang-format)
- [cross-project-tests/intrinsic-header-tests/riscv_packed_simd.c](cross-project-tests/intrinsic-header-tests/riscv_packed_simd.c)
- [cross-project-tests/riscv/lit.local.cfg](cross-project-tests/riscv/lit.local.cfg)
- [cross-project-tests/riscv/lto-inline-asm-abi.c](cross-project-tests/riscv/lto-inline-asm-abi.c)
- [lld/test/ELF/lto/riscv-target-abi.ll](lld/test/ELF/lto/riscv-target-abi.ll)
- [lld/test/ELF/riscv-attributes.s](lld/test/ELF/riscv-attributes.s)
- [llvm/docs/RISCVUsage.md](llvm/docs/RISCVUsage.md)
- [llvm/docs/ReleaseNotes.md](llvm/docs/ReleaseNotes.md)
- [llvm/include/llvm/IR/IntrinsicsRISCV.td](llvm/include/llvm/IR/IntrinsicsRISCV.td)
- [llvm/lib/LTO/LTO.cpp](llvm/lib/LTO/LTO.cpp)
- [llvm/lib/Linker/IRMover.cpp](llvm/lib/Linker/IRMover.cpp)
- [llvm/lib/Support/RISCVISAUtils.cpp](llvm/lib/Support/RISCVISAUtils.cpp)
- [llvm/lib/Target/LoongArch/LoongArchMergeBaseOffset.cpp](llvm/lib/Target/LoongArch/LoongArchMergeBaseOffset.cpp)
- [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp](llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVBaseInfo.h](llvm/lib/Target/RISCV/MCTargetDesc/RISCVBaseInfo.h)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.cpp](llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.h](llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.h)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVTargetStreamer.h](llvm/lib/Target/RISCV/MCTargetDesc/RISCVTargetStreamer.h)
- [llvm/lib/Target/RISCV/RISCV.h](llvm/lib/Target/RISCV/RISCV.h)
- [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp](llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp)
- [llvm/lib/Target/RISCV/RISCVExpandPseudoPostRA.cpp](llvm/lib/Target/RISCV/RISCVExpandPseudoPostRA.cpp)
- [llvm/lib/Target/RISCV/RISCVExpandPseudoPreEmit.cpp](llvm/lib/Target/RISCV/RISCVExpandPseudoPreEmit.cpp)
- [llvm/lib/Target/RISCV/RISCVFeatures.td](llvm/lib/Target/RISCV/RISCVFeatures.td)
- [llvm/lib/Target/RISCV/RISCVISelDAGToDAG.cpp](llvm/lib/Target/RISCV/RISCVISelDAGToDAG.cpp)
- [llvm/lib/Target/RISCV/RISCVISelLowering.cpp](llvm/lib/Target/RISCV/RISCVISelLowering.cpp)
- [llvm/lib/Target/RISCV/RISCVIndirectBranchTracking.cpp](llvm/lib/Target/RISCV/RISCVIndirectBranchTracking.cpp)
- [llvm/lib/Target/RISCV/RISCVInsertReadWriteCSR.cpp](llvm/lib/Target/RISCV/RISCVInsertReadWriteCSR.cpp)
- [llvm/lib/Target/RISCV/RISCVInsertVSETVLI.cpp](llvm/lib/Target/RISCV/RISCVInsertVSETVLI.cpp)
- [llvm/lib/Target/RISCV/RISCVInstrInfo.td](llvm/lib/Target/RISCV/RISCVInstrInfo.td)
- [llvm/lib/Target/RISCV/RISCVInstrInfoP.td](llvm/lib/Target/RISCV/RISCVInstrInfoP.td)
- [llvm/lib/Target/RISCV/RISCVInstrInfoY.td](llvm/lib/Target/RISCV/RISCVInstrInfoY.td)
- [llvm/lib/Target/RISCV/RISCVLandingPadSetup.cpp](llvm/lib/Target/RISCV/RISCVLandingPadSetup.cpp)
- [llvm/lib/Target/RISCV/RISCVMergeBaseOffset.cpp](llvm/lib/Target/RISCV/RISCVMergeBaseOffset.cpp)
- [llvm/lib/Target/RISCV/RISCVMoveMerger.cpp](llvm/lib/Target/RISCV/RISCVMoveMerger.cpp)
- [llvm/lib/Target/RISCV/RISCVOptWInstrs.cpp](llvm/lib/Target/RISCV/RISCVOptWInstrs.cpp)
- [llvm/lib/Target/RISCV/RISCVPassRegistry.def](llvm/lib/Target/RISCV/RISCVPassRegistry.def)
- [llvm/lib/Target/RISCV/RISCVProfiles.td](llvm/lib/Target/RISCV/RISCVProfiles.td)
- [llvm/lib/Target/RISCV/RISCVPushPopOptimizer.cpp](llvm/lib/Target/RISCV/RISCVPushPopOptimizer.cpp)
- [llvm/lib/Target/RISCV/RISCVQCRelaxMarking.cpp](llvm/lib/Target/RISCV/RISCVQCRelaxMarking.cpp)
- [llvm/lib/Target/RISCV/RISCVRegisterInfo.cpp](llvm/lib/Target/RISCV/RISCVRegisterInfo.cpp)
- [llvm/lib/Target/RISCV/RISCVRegisterInfo.h](llvm/lib/Target/RISCV/RISCVRegisterInfo.h)
- [llvm/lib/Target/RISCV/RISCVSubtarget.cpp](llvm/lib/Target/RISCV/RISCVSubtarget.cpp)
- [llvm/lib/Target/RISCV/RISCVSubtarget.h](llvm/lib/Target/RISCV/RISCVSubtarget.h)
- [llvm/lib/Target/RISCV/RISCVSystemOperands.td](llvm/lib/Target/RISCV/RISCVSystemOperands.td)
- [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp](llvm/lib/Target/RISCV/RISCVTargetMachine.cpp)
- [llvm/lib/Target/RISCV/RISCVVMV0Elimination.cpp](llvm/lib/Target/RISCV/RISCVVMV0Elimination.cpp)
- [llvm/lib/Target/RISCV/RISCVZilsdOptimizer.cpp](llvm/lib/Target/RISCV/RISCVZilsdOptimizer.cpp)
- [llvm/lib/TargetParser/RISCVISAInfo.cpp](llvm/lib/TargetParser/RISCVISAInfo.cpp)
- [llvm/test/CodeGen/LoongArch/merge-base-offset-debug-only.mir](llvm/test/CodeGen/LoongArch/merge-base-offset-debug-only.mir)
- [llvm/test/CodeGen/LoongArch/merge-base-offset-debug-use.ll](llvm/test/CodeGen/LoongArch/merge-base-offset-debug-use.ll)
- [llvm/test/CodeGen/LoongArch/merge-base-offset-fold-large-offset-debug.mir](llvm/test/CodeGen/LoongArch/merge-base-offset-fold-large-offset-debug.mir)
- [llvm/test/CodeGen/RISCV/GlobalISel/sextw-removal.ll](llvm/test/CodeGen/RISCV/GlobalISel/sextw-removal.ll)
- [llvm/test/CodeGen/RISCV/add-imm64-to-sub.ll](llvm/test/CodeGen/RISCV/add-imm64-to-sub.ll)
- [llvm/test/CodeGen/RISCV/attributes.ll](llvm/test/CodeGen/RISCV/attributes.ll)
- [llvm/test/CodeGen/RISCV/bitinsert-bitextract-fp.ll](llvm/test/CodeGen/RISCV/bitinsert-bitextract-fp.ll)
- [llvm/test/CodeGen/RISCV/bitinsert-bitextract.ll](llvm/test/CodeGen/RISCV/bitinsert-bitextract.ll)
- [llvm/test/CodeGen/RISCV/cheri-global-bounds.ll](llvm/test/CodeGen/RISCV/cheri-global-bounds.ll)
- [llvm/test/CodeGen/RISCV/clmul.ll](llvm/test/CodeGen/RISCV/clmul.ll)
- [llvm/test/CodeGen/RISCV/clmulh.ll](llvm/test/CodeGen/RISCV/clmulh.ll)
- [llvm/test/CodeGen/RISCV/clmulr.ll](llvm/test/CodeGen/RISCV/clmulr.ll)
- [llvm/test/CodeGen/RISCV/features-info.ll](llvm/test/CodeGen/RISCV/features-info.ll)
- [llvm/test/CodeGen/RISCV/fold-mem-offset.ll](llvm/test/CodeGen/RISCV/fold-mem-offset.ll)
- [llvm/test/CodeGen/RISCV/imm.ll](llvm/test/CodeGen/RISCV/imm.ll)
- [llvm/test/CodeGen/RISCV/load-store-pair.ll](llvm/test/CodeGen/RISCV/load-store-pair.ll)
- [llvm/test/CodeGen/RISCV/merge-base-offset-debug-fold.mir](llvm/test/CodeGen/RISCV/merge-base-offset-debug-fold.mir)
- [llvm/test/CodeGen/RISCV/merge-base-offset-debug-only.mir](llvm/test/CodeGen/RISCV/merge-base-offset-debug-only.mir)
- [llvm/test/CodeGen/RISCV/merge-base-offset-debug-use.ll](llvm/test/CodeGen/RISCV/merge-base-offset-debug-use.ll)
- [llvm/test/CodeGen/RISCV/module-asm-features.ll](llvm/test/CodeGen/RISCV/module-asm-features.ll)
- [llvm/test/CodeGen/RISCV/opt-w-instrs-bext.ll](llvm/test/CodeGen/RISCV/opt-w-instrs-bext.ll)
- [llvm/test/CodeGen/RISCV/opt-w-instrs.mir](llvm/test/CodeGen/RISCV/opt-w-instrs.mir)
- [llvm/test/CodeGen/RISCV/riscv-func-target-feature.ll](llvm/test/CodeGen/RISCV/riscv-func-target-feature.ll)
- [llvm/test/CodeGen/RISCV/rv64zbc-intrinsic.ll](llvm/test/CodeGen/RISCV/rv64zbc-intrinsic.ll)
- [llvm/test/CodeGen/RISCV/rv64zbc-zbkc-intrinsic.ll](llvm/test/CodeGen/RISCV/rv64zbc-zbkc-intrinsic.ll)
- [llvm/test/CodeGen/RISCV/rvp-scalar-rv64.ll](llvm/test/CodeGen/RISCV/rvp-scalar-rv64.ll)
- [llvm/test/CodeGen/RISCV/rvp-scalar.ll](llvm/test/CodeGen/RISCV/rvp-scalar.ll)
- [llvm/test/CodeGen/RISCV/rvp-simd-32.ll](llvm/test/CodeGen/RISCV/rvp-simd-32.ll)
- [llvm/test/CodeGen/RISCV/rvp-simd-64.ll](llvm/test/CodeGen/RISCV/rvp-simd-64.ll)
- [llvm/test/CodeGen/RISCV/rvv/vsetvli-dead-vl-vtype-liveness.mir](llvm/test/CodeGen/RISCV/rvv/vsetvli-dead-vl-vtype-liveness.mir)
- [llvm/test/CodeGen/RISCV/rvv/vsetvli-insert.mir](llvm/test/CodeGen/RISCV/rvv/vsetvli-insert.mir)
- [llvm/test/CodeGen/RISCV/rvy/rvy-invalid-operands.mir](llvm/test/CodeGen/RISCV/rvy/rvy-invalid-operands.mir)
- [llvm/test/CodeGen/RISCV/target-abi-invalid.ll](llvm/test/CodeGen/RISCV/target-abi-invalid.ll)
- [llvm/test/CodeGen/RISCV/target-abi-synthesize-flag.ll](llvm/test/CodeGen/RISCV/target-abi-synthesize-flag.ll)
- [llvm/test/LTO/RISCV/module-asm.ll](llvm/test/LTO/RISCV/module-asm.ll)
- [llvm/test/MC/RISCV/attribute-arch.s](llvm/test/MC/RISCV/attribute-arch.s)
- [llvm/test/MC/RISCV/corev/XCVbitmanip-invalid.s](llvm/test/MC/RISCV/corev/XCVbitmanip-invalid.s)
- [llvm/test/MC/RISCV/corev/XCVbitmanip.s](llvm/test/MC/RISCV/corev/XCVbitmanip.s)
- [llvm/test/MC/RISCV/hinval-invalid.s](llvm/test/MC/RISCV/hinval-invalid.s)
- [llvm/test/MC/RISCV/machine-csr-names.s](llvm/test/MC/RISCV/machine-csr-names.s)
- [llvm/test/MC/RISCV/mapping-across-sections.s](llvm/test/MC/RISCV/mapping-across-sections.s)
- [llvm/test/MC/RISCV/rvy-build-attributes.s](llvm/test/MC/RISCV/rvy-build-attributes.s)
- [llvm/test/MC/RISCV/rvy-invalid-attributes.s](llvm/test/MC/RISCV/rvy-invalid-attributes.s)
- [llvm/test/MC/RISCV/supervisor-csr-names.s](llvm/test/MC/RISCV/supervisor-csr-names.s)
- [llvm/test/MC/RISCV/xqcili-load-address.s](llvm/test/MC/RISCV/xqcili-load-address.s)
- [llvm/test/ThinLTO/X86/Inputs/link-type-src.ll](llvm/test/ThinLTO/X86/Inputs/link-type-src.ll)
- [llvm/test/ThinLTO/X86/link-type.ll](llvm/test/ThinLTO/X86/link-type.ll)
- [llvm/test/ThinLTO/X86/macho-guid-collision.ll](llvm/test/ThinLTO/X86/macho-guid-collision.ll)
- [llvm/test/tools/llvm-objdump/ELF/RISCV/unknown-arch-attr.test](llvm/test/tools/llvm-objdump/ELF/RISCV/unknown-arch-attr.test)
- [llvm/tools/llvm-exegesis/lib/RISCV/Target.cpp](llvm/tools/llvm-exegesis/lib/RISCV/Target.cpp)
- [llvm/unittests/Linker/LinkModulesTest.cpp](llvm/unittests/Linker/LinkModulesTest.cpp)
- [llvm/unittests/TargetParser/RISCVISAInfoTest.cpp](llvm/unittests/TargetParser/RISCVISAInfoTest.cpp)

</details>



## Purpose and Scope

This page documents the RISC-V target backend implementation in LLVM, which handles instruction selection, lowering, and code generation for RISC-V architectures (`RV32` and `RV64`). The backend supports the base ISA along with numerous standard and vendor extensions:

- **P-extension**: Packed SIMD operations for sub-word parallelism (`v0.21` draft specification) [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:9-15]().
- **Zb* extensions**: Bit manipulation (`Zbb`, `Zbc`, `Zbkc`, `Zbs`, `Zba`, `Zbkb`, `Zbkx`) [clang/include/clang/Basic/BuiltinsRISCV.td:23-62]().
- **V-extension**: Vector operations (`RVV`) with scalable vector support [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:148-165]().
- **Zvk extension**: Vector cryptography operations (AES, SHA-2, GCM) [clang/include/clang/Basic/BuiltinsRISCV.td:64-138]().
- **Vendor extensions**: Support for Qualcomm (`Xqci`) and Andes (`XAndes`) custom instructions [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:99-100]().

Sources: [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:9-15](), [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:99-165](), [clang/include/clang/Basic/BuiltinsRISCV.td:23-138]()

## Backend Architecture Overview

```mermaid
graph TB
    subgraph "LLVM IR Input"
        IR["llvm::Module"]
    end
    
    subgraph "RISCVTargetLowering"
        TL["llvm::RISCVTargetLowering"]
        Custom["LowerOperation"]
        Combine["PerformDAGCombine"]
    end
    
    subgraph "Instruction Selection"
        DAGToDAG["llvm::RISCVDAGToDAGISel"]
        Patterns["RISCVInstrInfo.td"]
    end
    
    subgraph "Extension Support"
        PExt["Packed SIMD"]
        VExt["Scalable Vectors"]
        ZvkExt["Vector Crypto"]
    end
    
    subgraph "Machine IR Output"
        MachineInst["llvm::MachineInstr"]
    end
    
    IR --> TL
    TL --> Custom
    Custom --> Combine
    Combine --> DAGToDAG
    DAGToDAG --> Patterns
    
    TL -.->|"enables"| PExt
    TL -.->|"enables"| VExt
    TL -.->|"enables"| ZvkExt
    
    Patterns --> MachineInst
```

**Diagram: RISC-V Backend Processing Pipeline**

Sources: [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:69-163](), [llvm/lib/Target/RISCV/RISCVPassRegistry.def:53-53]()

## RISCVTargetLowering Configuration

The `llvm::RISCVTargetLowering` class is the central component for instruction selection and lowering decisions [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:69-71](). It inherits from `llvm::TargetLowering` and configures operation actions based on target subtarget features via `llvm::RISCVSubtarget`.

### Key Initialization

The constructor queries `llvm::RISCVSubtarget` to set up ABIs, register classes, and operation action legality:

| Configuration Area | Key Methods/Data | Purpose |
|-------------------|------------------|---------|
| Register Classes | `addRegisterClass()` | Registers `GPR`, `FPR`, and vector register classes [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:95-115](). |
| ABI Management | `Subtarget.getTargetABI()` | Validates and sets target ABI (`ILP32`, `LP64`, etc.) [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:73-90](). |
| Operation Actions | `setOperationAction()` | Defines legal, custom, or expand lowering actions for specific `ISD` nodes. |

```mermaid
graph LR
    subgraph "Initialization"
        Ctor["llvm::RISCVTargetLowering::RISCVTargetLowering"]
        Subtarget["llvm::RISCVSubtarget"]
    end
    
    subgraph "Register Classes"
        GPR["RISCV::GPRRegClass"]
        FPR["RISCV::FPR16RegClass"]
        VR["VRRegClass"]
    end
    
    Ctor --> Subtarget
    Subtarget -->|"hasStdExtF/D"| FPR
    Subtarget -->|"hasVInstructions"| VR
    Ctor --> GPR
```

**Diagram: RISCVTargetLowering Initialization Flow**

Sources: [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:69-163]()

## P-Extension (Packed SIMD) Support

The P-extension provides packed SIMD instructions operating on sub-word elements inside standard GPRs [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:9-15]().

### Supported Vector Types

| Architecture | Vector Types | Storage | Example Operations |
|-------------|--------------|---------|-------------------|
| RV32 | `v2i16`, `v4i8` | 32-bit GPR | `padd.h`, `padd.b` [llvm/test/CodeGen/RISCV/rvp-simd-32.ll:1-45](). |
| RV64 | `v2i32`, `v4i16`, `v8i8` | 64-bit GPR | `padd.w`, `padd.h`, `padd.b` [llvm/test/CodeGen/RISCV/rvp-simd-64.ll:10-50](). |

### Saturating Arithmetic and Widening Multiply
- **Saturating Arithmetic**: Maps directly to LLVM intrinsic operations such as `llvm.sadd.sat`, `llvm.uadd.sat`, `llvm.ssub.sat`, and `llvm.usub.sat`, emitting instructions like `psadd.h` and `pssubu.h` [clang/test/CodeGen/RISCV/rvp-intrinsics.c:140-164](). The `__riscv_sadd_i32` and `__riscv_saddu_u32` intrinsics are lowered to `llvm.riscv.sadd.i32` and `llvm.riscv.saddu.u32` or standard vector sat nodes [cross-project-tests/intrinsic-header-tests/riscv_packed_simd.c:100-122]().
- **Packed Load Immediate**: Implements `pli.b`, `pli.h`, and `pli.w` for immediate splat materialization [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:151-168](). For RV32, `pli.b` and `pli.h` are used for small immediates, while `plui.h` is used for higher bits [llvm/test/CodeGen/RISCV/rvp-scalar.ll:47-107](). On RV64, `lui` and `addi` sequences might be used for 32-bit packed constants instead of `pli.b`/`pli.h` [cross-project-tests/intrinsic-header-tests/riscv_packed_simd.c:171-190]().
- **Widening Binary Operations**: Defined via `RVPWideningBase` in TableGen to handle element-width widening during arithmetic [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:169-186]().

Sources: [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:1-207](), [cross-project-tests/intrinsic-header-tests/riscv_packed_simd.c:71-122](), [clang/test/CodeGen/RISCV/rvp-intrinsics.c:140-164](), [llvm/test/CodeGen/RISCV/rvp-scalar.ll:47-107]()

## Vector Extension (RVV) and Scalable Vectors

The RISC-V Vector Extension (`RVV`) provides scalable vector architectures. LLVM models these using scalable vector types (`nxv*`) [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:116-147]().

### Lowering and Cost Modeling
- **SPLAT_VECTOR Handling**: Integer splats lower to `VMV_V_X_VL` and floating-point splats to `VFMV_V_F_VL` [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:1-100]().
- **TargetTransformInfo**: `llvm::RISCVTTIImpl::getRISCVInstructionCost()` evaluates operation costs based on LMUL and SEW settings [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:18-20]().
- **VP Intrinsics Removal**: The `llvm.vp.*` intrinsics, which previously set masked-off lanes to poison, have been removed and are automatically upgraded to their non-VP equivalents [llvm/docs/ReleaseNotes.md:84-162]().

```mermaid
graph TB
    subgraph "Vector Lowering"
        Splat["ISD::SPLAT_VECTOR"]
        DAGToDAG["llvm::RISCVDAGToDAGISel"]
        VMV["RISCVISD::VMV_V_X_VL"]
    end
    
    subgraph "Target Cost Model"
        TTI["llvm::RISCVTTIImpl"]
        Cost["getRISCVInstructionCost"]
    end
    
    Splat --> DAGToDAG
    DAGToDAG --> VMV
    TTI --> Cost
```

**Diagram: RVV Lowering and Cost Modeling Pipeline**

Sources: [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:1-100](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:18-20](), [llvm/docs/ReleaseNotes.md:84-162]()

## Frame Lowering and DAG-to-DAG Selection

Instruction selection from SelectionDAG to MachineDAG is performed by `llvm::RISCVDAGToDAGISel`, which manages complex addressing modes and target-specific pattern matching [llvm/lib/Target/RISCV/RISCVPassRegistry.def:53-53]().

- **Frame Lowering**: `llvm::RISCVFrameLowering` handles prologue and epilogue code generation, stack pointer adjustments, and callee-saved register save/restore sequences.
- **DAGCombine**: Custom DAG combining hooks optimize shifts, bit manipulations, and addressing offsets prior to final instruction emission.
- **Stack Slot Loads/Stores**: `RISCVInstrInfo::isLoadFromStackSlot` and `isStoreToStackSlot` identify loads/stores to stack slots, including vector whole loads/stores.

Sources: [llvm/lib/Target/RISCV/RISCVPassRegistry.def:53-53](), [llvm/lib/Target/RISCV/RISCV.h:75-78]()

## Immediate Materialization Strategies

Integer immediate generation is optimized through the `llvm::RISCVMatInt` utility namespace [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:15-15]().

- **Instruction Sequences**: `RISCVMatInt::getIntMatCost()` calculates the minimal instruction sequence (`LUI`, `ADDI`, `SLLI`, etc.) required to construct an arbitrary immediate value.
- **Cost Estimation**: `llvm::RISCVTTIImpl::getIntImmCost()` queries immediate materialization costs during loop and scalar optimizations.
- **Floating-Point Immediates**: Subtarget features control the maximum number of instructions used for creating floating-point immediate values.

Sources: [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:15-15](), [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:18-20]()

## Zvk Cryptography Extension

The `Zvk` extension introduces vector cryptography instructions designed for secure protocol acceleration.
- **VAES**: Vector Advanced Encryption Standard instructions for block cipher operations.
- **VSHA2**: Vector SHA-2 hash acceleration instructions.
- **VCLMUL**: Vector carry-less multiplication instructions supporting Galois field operations.

Sources: [clang/include/clang/Basic/BuiltinsRISCV.td:64-138]()

## Qualcomm Xqci and Andes Vendor Extensions

The backend incorporates vendor-specific custom instruction sets:
- **Qualcomm Xqci**: Custom instructions targeted at Qualcomm embedded and IoT RISC-V cores.
- **Andes XAndes**: Andes Technology custom instructions, including half-precision / bfloat16 conversions (`XAndesBFHCvt`) and memory management extensions [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:99-100]().

Sources: [llvm/lib/Target/RISCV/RISCVISelLowering.cpp:99-100]()

## Assembler and AsmPrinter

The assembler and disassembler components handle binary encoding and decoding for all ratified and experimental RISC-V extensions.
- **RISCVAsmPrinter**: Emits assembly instructions and directives through machine function passes registered in `RISCVPassRegistry.def` [llvm/lib/Target/RISCV/RISCVPassRegistry.def:19-36]().
- **RISCVAsmParser**: Parses mnemonic tokens, immediate operands (e.g. `SImm8PLI_BAsmOperand` [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:21-23]()), and handles extension-specific operand validation.

Sources: [llvm/lib/Target/RISCV/RISCVPassRegistry.def:19-36](), [llvm/lib/Target/RISCV/RISCVInstrInfoP.td:21-23]()

## RISC-V ISA Feature Management

ISA features and subtarget extensions are centrally managed via TableGen definitions and the `llvm::RISCVSubtarget` interface [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:128-159]().

- **Subtarget Initialization**: `RISCVTargetMachine::getSubtargetImpl()` queries function attributes (`target-cpu`, `target-features`, `vscale_range`) to configure subtarget flags dynamically [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:128-159]().
- **Feature Management**: ISA string parsing and feature verification are handled via `llvm::RISCVISAInfo` [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:44-85]().

Sources: [llvm/lib/Target/RISCV/RISCVTargetMachine.cpp:44-159]()

---

# Page: AMDGPU Backend

# AMDGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/BuiltinsAMDGPU.td](clang/include/clang/Basic/BuiltinsAMDGPU.td)
- [clang/include/clang/Basic/BuiltinsAMDGPUDocs.td](clang/include/clang/Basic/BuiltinsAMDGPUDocs.td)
- [clang/test/CodeGenOpenCL/builtins-amdgcn-gfx12-err.cl](clang/test/CodeGenOpenCL/builtins-amdgcn-gfx12-err.cl)
- [clang/test/CodeGenOpenCL/builtins-amdgcn-gfx13.cl](clang/test/CodeGenOpenCL/builtins-amdgcn-gfx13.cl)
- [clang/test/CodeGenOpenCL/builtins-amdgcn-make-buffer-rsrc.cl](clang/test/CodeGenOpenCL/builtins-amdgcn-make-buffer-rsrc.cl)
- [clang/test/CodeGenOpenCL/builtins-amdgcn-swmmac-w32-gfx1250-err.cl](clang/test/CodeGenOpenCL/builtins-amdgcn-swmmac-w32-gfx1250-err.cl)
- [clang/test/SemaOpenCL/builtins-amdgcn-error-gfx1250-strict.cl](clang/test/SemaOpenCL/builtins-amdgcn-error-gfx1250-strict.cl)
- [clang/test/SemaOpenCL/builtins-amdgcn-gfx13-exclusive-scan-types.cl](clang/test/SemaOpenCL/builtins-amdgcn-gfx13-exclusive-scan-types.cl)
- [llvm/include/llvm/IR/IntrinsicsAMDGPU.td](llvm/include/llvm/IR/IntrinsicsAMDGPU.td)
- [llvm/lib/Target/AMDGPU/AMDGPU.h](llvm/lib/Target/AMDGPU/AMDGPU.h)
- [llvm/lib/Target/AMDGPU/AMDGPU.td](llvm/lib/Target/AMDGPU/AMDGPU.td)
- [llvm/lib/Target/AMDGPU/AMDGPUAliasAnalysis.cpp](llvm/lib/Target/AMDGPU/AMDGPUAliasAnalysis.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUCoExecSchedStrategy.cpp](llvm/lib/Target/AMDGPU/AMDGPUCoExecSchedStrategy.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUCoExecSchedStrategy.h](llvm/lib/Target/AMDGPU/AMDGPUCoExecSchedStrategy.h)
- [llvm/lib/Target/AMDGPU/AMDGPUHSAMetadataStreamer.h](llvm/lib/Target/AMDGPU/AMDGPUHSAMetadataStreamer.h)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h)
- [llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelLowering.h](llvm/lib/Target/AMDGPU/AMDGPUISelLowering.h)
- [llvm/lib/Target/AMDGPU/AMDGPUInstCombineIntrinsic.cpp](llvm/lib/Target/AMDGPU/AMDGPUInstCombineIntrinsic.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp](llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp](llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.h](llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.h)
- [llvm/lib/Target/AMDGPU/AMDGPULibCalls.cpp](llvm/lib/Target/AMDGPU/AMDGPULibCalls.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULibFunc.cpp](llvm/lib/Target/AMDGPU/AMDGPULibFunc.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPULibFunc.h](llvm/lib/Target/AMDGPU/AMDGPULibFunc.h)
- [llvm/lib/Target/AMDGPU/AMDGPUNextUseAnalysis.cpp](llvm/lib/Target/AMDGPU/AMDGPUNextUseAnalysis.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUPassRegistry.def](llvm/lib/Target/AMDGPU/AMDGPUPassRegistry.def)
- [llvm/lib/Target/AMDGPU/AMDGPURegBankLegalizeRules.cpp](llvm/lib/Target/AMDGPU/AMDGPURegBankLegalizeRules.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPURegisterBankInfo.cpp](llvm/lib/Target/AMDGPU/AMDGPURegisterBankInfo.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td](llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td)
- [llvm/lib/Target/AMDGPU/AMDGPUTargetMachine.cpp](llvm/lib/Target/AMDGPU/AMDGPUTargetMachine.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUTargetMachine.h](llvm/lib/Target/AMDGPU/AMDGPUTargetMachine.h)
- [llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp](llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp)
- [llvm/lib/Target/AMDGPU/BUFInstructions.td](llvm/lib/Target/AMDGPU/BUFInstructions.td)
- [llvm/lib/Target/AMDGPU/DSInstructions.td](llvm/lib/Target/AMDGPU/DSInstructions.td)
- [llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp](llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp)
- [llvm/lib/Target/AMDGPU/FLATInstructions.td](llvm/lib/Target/AMDGPU/FLATInstructions.td)
- [llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp](llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h)
- [llvm/lib/Target/AMDGPU/GCNRegPressure.cpp](llvm/lib/Target/AMDGPU/GCNRegPressure.cpp)
- [llvm/lib/Target/AMDGPU/GCNRegPressure.h](llvm/lib/Target/AMDGPU/GCNRegPressure.h)
- [llvm/lib/Target/AMDGPU/GCNSchedStrategy.cpp](llvm/lib/Target/AMDGPU/GCNSchedStrategy.cpp)
- [llvm/lib/Target/AMDGPU/GCNSchedStrategy.h](llvm/lib/Target/AMDGPU/GCNSchedStrategy.h)
- [llvm/lib/Target/AMDGPU/GCNSubtarget.h](llvm/lib/Target/AMDGPU/GCNSubtarget.h)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.h](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.h)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h)
- [llvm/lib/Target/AMDGPU/R600ISelLowering.cpp](llvm/lib/Target/AMDGPU/R600ISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/R600ISelLowering.h](llvm/lib/Target/AMDGPU/R600ISelLowering.h)
- [llvm/lib/Target/AMDGPU/R600InstrInfo.h](llvm/lib/Target/AMDGPU/R600InstrInfo.h)
- [llvm/lib/Target/AMDGPU/SIDefines.h](llvm/lib/Target/AMDGPU/SIDefines.h)
- [llvm/lib/Target/AMDGPU/SIFixSGPRCopies.cpp](llvm/lib/Target/AMDGPU/SIFixSGPRCopies.cpp)
- [llvm/lib/Target/AMDGPU/SIISelLowering.cpp](llvm/lib/Target/AMDGPU/SIISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/SIISelLowering.h](llvm/lib/Target/AMDGPU/SIISelLowering.h)
- [llvm/lib/Target/AMDGPU/SIInstrFormats.td](llvm/lib/Target/AMDGPU/SIInstrFormats.td)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp](llvm/lib/Target/AMDGPU/SIInstrInfo.cpp)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.h](llvm/lib/Target/AMDGPU/SIInstrInfo.h)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.td](llvm/lib/Target/AMDGPU/SIInstrInfo.td)
- [llvm/lib/Target/AMDGPU/SIInstructions.td](llvm/lib/Target/AMDGPU/SIInstructions.td)
- [llvm/lib/Target/AMDGPU/SIMachineScheduler.h](llvm/lib/Target/AMDGPU/SIMachineScheduler.h)
- [llvm/lib/Target/AMDGPU/SISchedule.td](llvm/lib/Target/AMDGPU/SISchedule.td)
- [llvm/lib/Target/AMDGPU/SMInstructions.td](llvm/lib/Target/AMDGPU/SMInstructions.td)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.cpp](llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.h](llvm/lib/Target/AMDGPU/Utils/AMDGPUPALMetadata.h)
- [llvm/lib/Target/AMDGPU/VOP1Instructions.td](llvm/lib/Target/AMDGPU/VOP1Instructions.td)
- [llvm/lib/Target/AMDGPU/VOP2Instructions.td](llvm/lib/Target/AMDGPU/VOP2Instructions.td)
- [llvm/lib/Target/AMDGPU/VOP3Instructions.td](llvm/lib/Target/AMDGPU/VOP3Instructions.td)
- [llvm/lib/Target/AMDGPU/VOP3PInstructions.td](llvm/lib/Target/AMDGPU/VOP3PInstructions.td)
- [llvm/lib/Target/AMDGPU/VOPDInstructions.td](llvm/lib/Target/AMDGPU/VOPDInstructions.td)
- [llvm/lib/Target/AMDGPU/VOPInstructions.td](llvm/lib/Target/AMDGPU/VOPInstructions.td)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/atomic_load_global.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/atomic_load_global.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/bswap.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/bswap.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-amdgpu-cvt-f32-ubyte.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-amdgpu-cvt-f32-ubyte.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fcanonicalize.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fcanonicalize.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fdiv-sqrt-to-rsq.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fdiv-sqrt-to-rsq.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-ext-neg-mul.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-fma-sub-ext-neg-mul.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-itofp.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-itofp.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/combine-rsq.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/combine-rsq.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fadd.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fadd.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fcanonicalize.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fcanonicalize.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fdiv.f16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fdiv.f16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fma-mix-true16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fma-mix-true16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fma.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fma.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fminnum.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fminnum.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fmul.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fmul.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fpow.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fpow.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/fsub.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/fsub.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/global-atomic-fadd.f32-no-rtn.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/global-atomic-fadd.f32-no-rtn.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/inst-select-amdgcn.readfirstlane.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/inst-select-amdgcn.readfirstlane.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpow.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpow.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpowi.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-fpowi.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-trap.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/legalize-trap.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.powi.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/llvm.powi.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/postlegalizercombiner-mul.mir](llvm/test/CodeGen/AMDGPU/GlobalISel/postlegalizercombiner-mul.mir)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fadd.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fadd.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fma.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fma.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fmul.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fmul.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fsub.bf16.ll](llvm/test/CodeGen/AMDGPU/GlobalISel/strict_fsub.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/atomic-fp-rtn-agpr-encoding.mir](llvm/test/CodeGen/AMDGPU/atomic-fp-rtn-agpr-encoding.mir)
- [llvm/test/CodeGen/AMDGPU/atomicrmw_usub_sat.ll](llvm/test/CodeGen/AMDGPU/atomicrmw_usub_sat.ll)
- [llvm/test/CodeGen/AMDGPU/coexec-block-carried-latency.mir](llvm/test/CodeGen/AMDGPU/coexec-block-carried-latency.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-mfma-interleave-gfx950.ll](llvm/test/CodeGen/AMDGPU/coexec-mfma-interleave-gfx950.ll)
- [llvm/test/CodeGen/AMDGPU/coexec-nop-postra-sched.mir](llvm/test/CodeGen/AMDGPU/coexec-nop-postra-sched.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-sched-carried-latency.mir](llvm/test/CodeGen/AMDGPU/coexec-sched-carried-latency.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-sched-ds-fifo.mir](llvm/test/CodeGen/AMDGPU/coexec-sched-ds-fifo.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-sched-effective-stall.mir](llvm/test/CodeGen/AMDGPU/coexec-sched-effective-stall.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-sched-flavor-classification.mir](llvm/test/CodeGen/AMDGPU/coexec-sched-flavor-classification.mir)
- [llvm/test/CodeGen/AMDGPU/coexec-scheduler.ll](llvm/test/CodeGen/AMDGPU/coexec-scheduler.ll)
- [llvm/test/CodeGen/AMDGPU/combine_andor_with_cmps.ll](llvm/test/CodeGen/AMDGPU/combine_andor_with_cmps.ll)
- [llvm/test/CodeGen/AMDGPU/combine_andor_with_cmps_nnan.ll](llvm/test/CodeGen/AMDGPU/combine_andor_with_cmps_nnan.ll)
- [llvm/test/CodeGen/AMDGPU/dagcombine-fmul-sel.ll](llvm/test/CodeGen/AMDGPU/dagcombine-fmul-sel.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine.mir](llvm/test/CodeGen/AMDGPU/dpp_combine.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir)
- [llvm/test/CodeGen/AMDGPU/ds_read2.ll](llvm/test/CodeGen/AMDGPU/ds_read2.ll)
- [llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll](llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-fp8-f16-hw.ll](llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-fp8-f16-hw.ll)
- [llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-fp8-hw.ll](llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-fp8-hw.ll)
- [llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-widen.ll](llvm/test/CodeGen/AMDGPU/float-to-arbitrary-fp-widen.ll)
- [llvm/test/CodeGen/AMDGPU/fpow.ll](llvm/test/CodeGen/AMDGPU/fpow.ll)
- [llvm/test/CodeGen/AMDGPU/freeze.ll](llvm/test/CodeGen/AMDGPU/freeze.ll)
- [llvm/test/CodeGen/AMDGPU/function-esm2-prologue-epilogue.ll](llvm/test/CodeGen/AMDGPU/function-esm2-prologue-epilogue.ll)
- [llvm/test/CodeGen/AMDGPU/gds-atomic.ll](llvm/test/CodeGen/AMDGPU/gds-atomic.ll)
- [llvm/test/CodeGen/AMDGPU/gds-load-store.ll](llvm/test/CodeGen/AMDGPU/gds-load-store.ll)
- [llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll](llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll)
- [llvm/test/CodeGen/AMDGPU/global-atomic-fadd.f32-no-rtn.ll](llvm/test/CodeGen/AMDGPU/global-atomic-fadd.f32-no-rtn.ll)
- [llvm/test/CodeGen/AMDGPU/global-atomics-fp-wrong-subtarget.ll](llvm/test/CodeGen/AMDGPU/global-atomics-fp-wrong-subtarget.ll)
- [llvm/test/CodeGen/AMDGPU/insert-skips-gfx1250.mir](llvm/test/CodeGen/AMDGPU/insert-skips-gfx1250.mir)
- [llvm/test/CodeGen/AMDGPU/insert-waitcnts-gfx12-wbinv.mir](llvm/test/CodeGen/AMDGPU/insert-waitcnts-gfx12-wbinv.mir)
- [llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll](llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.make.buffer.rsrc.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.make.buffer.rsrc.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.sched.group.barrier.gfx12.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.sched.group.barrier.gfx12.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.sched.group.barrier.gfx1250.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.sched.group.barrier.gfx1250.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.bf16.ll](llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.f16.ll](llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.f16.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.ll](llvm/test/CodeGen/AMDGPU/llvm.is.fpclass.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.powi.ll](llvm/test/CodeGen/AMDGPU/llvm.powi.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i1.ll](llvm/test/CodeGen/AMDGPU/load-constant-i1.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i16.ll](llvm/test/CodeGen/AMDGPU/load-constant-i16.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i8.ll](llvm/test/CodeGen/AMDGPU/load-constant-i8.ll)
- [llvm/test/CodeGen/AMDGPU/machine-scheduler-rematerialization-scoring.mir](llvm/test/CodeGen/AMDGPU/machine-scheduler-rematerialization-scoring.mir)
- [llvm/test/CodeGen/AMDGPU/machine-scheduler-sink-trivial-remats-spills.mir](llvm/test/CodeGen/AMDGPU/machine-scheduler-sink-trivial-remats-spills.mir)
- [llvm/test/CodeGen/AMDGPU/machine-scheduler-sink-trivial-remats.mir](llvm/test/CodeGen/AMDGPU/machine-scheduler-sink-trivial-remats.mir)
- [llvm/test/CodeGen/AMDGPU/mad-mix.ll](llvm/test/CodeGen/AMDGPU/mad-mix.ll)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir)
- [llvm/test/CodeGen/AMDGPU/merge-m0.mir](llvm/test/CodeGen/AMDGPU/merge-m0.mir)
- [llvm/test/CodeGen/AMDGPU/min.ll](llvm/test/CodeGen/AMDGPU/min.ll)
- [llvm/test/CodeGen/AMDGPU/regpressure-bundles.mir](llvm/test/CodeGen/AMDGPU/regpressure-bundles.mir)
- [llvm/test/CodeGen/AMDGPU/remat-smrd.mir](llvm/test/CodeGen/AMDGPU/remat-smrd.mir)
- [llvm/test/CodeGen/AMDGPU/schedule-pressure-bundle-subreg-def.mir](llvm/test/CodeGen/AMDGPU/schedule-pressure-bundle-subreg-def.mir)
- [llvm/test/CodeGen/AMDGPU/scmp.ll](llvm/test/CodeGen/AMDGPU/scmp.ll)
- [llvm/test/CodeGen/AMDGPU/trap-abis.ll](llvm/test/CodeGen/AMDGPU/trap-abis.ll)
- [llvm/test/CodeGen/AMDGPU/trap.ll](llvm/test/CodeGen/AMDGPU/trap.ll)
- [llvm/test/CodeGen/AMDGPU/ucmp.ll](llvm/test/CodeGen/AMDGPU/ucmp.ll)
- [llvm/test/CodeGen/AMDGPU/vgpr-set-msb-coissue.mir](llvm/test/CodeGen/AMDGPU/vgpr-set-msb-coissue.mir)
- [llvm/test/CodeGen/AMDGPU/wave-reduce-live-scc.ll](llvm/test/CodeGen/AMDGPU/wave-reduce-live-scc.ll)
- [llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir](llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir)
- [llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir](llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir)
- [llvm/test/MC/AMDGPU/dpp-err.s](llvm/test/MC/AMDGPU/dpp-err.s)
- [llvm/test/MC/AMDGPU/gfx1250-strict_err.s](llvm/test/MC/AMDGPU/gfx1250-strict_err.s)
- [llvm/test/MC/AMDGPU/gfx1250_asm_unsupported.s](llvm/test/MC/AMDGPU/gfx1250_asm_unsupported.s)
- [llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s](llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s)
- [llvm/test/MC/AMDGPU/gfx1250_err.s](llvm/test/MC/AMDGPU/gfx1250_err.s)
- [llvm/test/MC/AMDGPU/gfx1251_asm_vop3p.s](llvm/test/MC/AMDGPU/gfx1251_asm_vop3p.s)
- [llvm/test/MC/AMDGPU/gfx1251_err.s](llvm/test/MC/AMDGPU/gfx1251_err.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3-fake16.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3-fake16.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3_err-fake16.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3_err-fake16.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3_err.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3_err.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3_from_vop1_err-fake16.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3_from_vop1_err-fake16.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vop3_from_vop1_err.s](llvm/test/MC/AMDGPU/gfx13_asm_vop3_from_vop1_err.s)
- [llvm/test/MC/AMDGPU/gfx13_asm_vopd_errs.s](llvm/test/MC/AMDGPU/gfx13_asm_vopd_errs.s)
- [llvm/test/MC/AMDGPU/gfx9-asm-err.s](llvm/test/MC/AMDGPU/gfx9-asm-err.s)
- [llvm/test/MC/AMDGPU/gfx90a_atomic_f64.s](llvm/test/MC/AMDGPU/gfx90a_atomic_f64.s)
- [llvm/test/MC/AMDGPU/gfx942_atomic_f64.s](llvm/test/MC/AMDGPU/gfx942_atomic_f64.s)
- [llvm/test/MC/AMDGPU/gfx942_global_atomic_fadd_acc.s](llvm/test/MC/AMDGPU/gfx942_global_atomic_fadd_acc.s)
- [llvm/test/MC/AMDGPU/gfx950_err.s](llvm/test/MC/AMDGPU/gfx950_err.s)
- [llvm/test/MC/AMDGPU/gfx9_err_pos.s](llvm/test/MC/AMDGPU/gfx9_err_pos.s)
- [llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s](llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s)
- [llvm/test/MC/AMDGPU/out-of-range-registers.s](llvm/test/MC/AMDGPU/out-of-range-registers.s)
- [llvm/test/MC/Disassembler/AMDGPU/gfx1250_dasm_vflat.txt](llvm/test/MC/Disassembler/AMDGPU/gfx1250_dasm_vflat.txt)
- [llvm/test/MC/Disassembler/AMDGPU/gfx1251_dasm_vop3p.txt](llvm/test/MC/Disassembler/AMDGPU/gfx1251_dasm_vop3p.txt)
- [llvm/test/MC/Disassembler/AMDGPU/gfx90a_atomic_f64.txt](llvm/test/MC/Disassembler/AMDGPU/gfx90a_atomic_f64.txt)
- [llvm/test/MC/Disassembler/AMDGPU/gfx942_atomic_f64.txt](llvm/test/MC/Disassembler/AMDGPU/gfx942_atomic_f64.txt)
- [llvm/test/MC/Disassembler/AMDGPU/gfx942_global_atomic_fadd_acc.txt](llvm/test/MC/Disassembler/AMDGPU/gfx942_global_atomic_fadd_acc.txt)
- [llvm/test/MC/Disassembler/AMDGPU/gfx9_dasm_err.txt](llvm/test/MC/Disassembler/AMDGPU/gfx9_dasm_err.txt)
- [llvm/test/Transforms/InstCombine/AMDGPU/amdgcn-intrinsics.ll](llvm/test/Transforms/InstCombine/AMDGPU/amdgcn-intrinsics.ll)
- [llvm/test/Transforms/InstCombine/AMDGPU/amdgcn-simplify-image-buffer-stores.ll](llvm/test/Transforms/InstCombine/AMDGPU/amdgcn-simplify-image-buffer-stores.ll)
- [llvm/test/Transforms/InstCombine/AMDGPU/llvm.amdgcn.dot.ll](llvm/test/Transforms/InstCombine/AMDGPU/llvm.amdgcn.dot.ll)
- [llvm/test/Transforms/InstCombine/AMDGPU/llvm.amdgcn.sudot.ll](llvm/test/Transforms/InstCombine/AMDGPU/llvm.amdgcn.sudot.ll)
- [llvm/test/Transforms/InstCombine/AMDGPU/make-buffer-rsrc-num-records.ll](llvm/test/Transforms/InstCombine/AMDGPU/make-buffer-rsrc-num-records.ll)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s)
- [llvm/unittests/Target/AMDGPU/GCNRegPressureTest.cpp](llvm/unittests/Target/AMDGPU/GCNRegPressureTest.cpp)

</details>



## Purpose and Scope

The AMDGPU Backend provides ISA code generation for AMD GPU architectures, spanning from the legacy R600 family to the current GCN (Graphics Core Next), RDNA, and CDNA families. The backend is responsible for translating LLVM IR into machine code while managing GPU-specific constraints such as distinct scalar (`SGPR`) and vector (`VGPR`) register banks, asynchronous memory execution, wavefront-level parallelism, frame index elimination, local memory promotion via `AMDGPUPromoteAlloca`, and memory synchronization via `SIInsertWaitcnts`.

Sources: [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:1-12]()

---

## Target Parsing and GCNSubtarget Configuration

The AMDGPU target parser and the `GCNSubtarget` class manage hardware identification, architectural feature detection, and subtarget parsing. 

### Target Parsing Data Flow

```mermaid
graph TB
    subgraph "Frontend / Driver"
        TRIPLE["Triple"]
        CPU_STR["CPUString"]
    end
    
    subgraph "Target Parser Infrastructure"
        PARSE["parseArchAMDGCN"]
        INFO["getAMDGPUInfo"]
        TABLE["AMDGPUGPUTable"]
    end
    
    subgraph "Subtarget Initialization"
        SUBTARGET["GCNSubtarget"]
        FEATURES["AMDGPUFeatureBitset"]
    end

    CPU_STR --> PARSE
    PARSE --> INFO
    INFO --> TABLE
    TABLE --> FEATURES
    FEATURES --> SUBTARGET
```

- **GPU Kinds and Aliases:** The target parser defines `GPUKind` enumerators and alias mappings using TableGen-emitted tables (`AMDGPUGenSearchableTables.inc`) [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:46-58]().
- **Subtarget Features:** Features such as `FeatureGFX9`, `FeatureGFX10`, `FeatureGFX11`, and `FeatureGFX12` are configured via TableGen multiclasses in `AMDGPU.td` and exposed via `GCNSubtarget` methods [llvm/lib/Target/AMDGPU/AMDGPU.td:115-177]().

Sources: [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:46-58](), [llvm/lib/Target/AMDGPU/AMDGPU.td:115-177]()

---

## Instruction Selection and Lowering (`SIISelLowering` & `AMDGPUISelLowering`)

Custom SelectionDAG lowering is implemented via `SITargetLowering` (inheriting from `AMDGPUTargetLowering`), which handles type legalization, custom operation lowering, and register class assignment for GCN targets [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-118]().

### Lowering Architecture and Register Classes

```mermaid
graph TB
    subgraph "SelectionDAG Layer"
        SEL_DAG["SelectionDAGBuilder"]
        SI_LOWER["SITargetLowering"]
        AMDGPU_LOWER["AMDGPUTargetLowering"]
    end
    
    subgraph "Target Register Classes"
        SRREG["SReg_32"]
        VRREG["VReg_32"]
        AGPR["AGPRRegisterClasses"]
    end

    SEL_DAG --> SI_LOWER
    SI_LOWER --> AMDGPU_LOWER
    SI_LOWER --> SRREG
    SI_LOWER --> VRREG
    SI_LOWER --> AGPR
```

- **Register Class Setup:** `SITargetLowering` adds register classes for scalar (`SReg_32`, `SReg_64`), vector (`VReg_32`, `VReg_1`), and accelerator (`AGPR`) banks depending on subtarget features such as 16-bit instructions and true16 support [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-174]().
- **Custom Lowering Hooks:** Handles custom lowering for operations such as memory atomics, dynamic indexing, vector shuffles, and intrinsic mapping [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:1-14]().

Sources: [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:1-14](), [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-174]()

---

## Instruction Information and Operand Folding (`SIInstrInfo` & `SIFoldOperands`)

The `SIInstrInfo` class provides target-specific instruction description and manipulation methods, while the `SIFoldOperands` pass propagates and folds immediates, frame indexes, and register definitions into downstream machine instructions [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:73-78]().

- **Operand Legality:** Verifies whether folding an immediate, frame index, or global address satisfies hardware instruction encoding rules [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:119-134]().
- **Instruction Shrinking:** `SIFoldOperands` collaborates with shrinking passes to convert 64-bit VOP3 instructions down to 32-bit VOP1/VOP2 or SOP encodings when inline constants or small registers are used [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:119-134]().

Sources: [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:73-78](), [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:119-134]()

---

## Register Information and Frame Index Elimination (`SIRegisterInfo`)

The `SIRegisterInfo` class manages register allocation units, register scavenging, subregister index composition, and frame index elimination for stack objects [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:73-78]().

- **Frame Index Lowering:** Frame indexes (spill slots and private scratch allocations) are eliminated by replacing them with compute unit scratch base pointers combined with immediate offsets [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:136-177]().
- **SGPR/VGPR Spilling:** Because scalar registers cannot be addressed directly by private memory operations, spilling SGPRs requires writing them out through VGPR staging registers [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:136-177]().

Sources: [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:73-78](), [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:136-177]()

---

## Memory Space Promotion (`AMDGPUPromoteAlloca`)

The `AMDGPUPromoteAlloca` pass promotes `alloca` instructions residing in the private address space (address space 5) to local data share (LDS, address space 3) or registers when possible.

- **Scope Analysis:** Determines whether alloca indices are uniform across the wavefront or dynamically uniform.
- **LDS Allocation:** Replaces private stack allocations with statically or dynamically sized offsets within LDS, drastically improving performance by avoiding slow private memory scratch writes to global memory.

Sources: [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:1-12]()

---

## Instruction TableGen Definitions (`VOP1`/`VOP2`/`VOP3`/`FLAT`/`DS`/`BUF`)

Instruction definitions are organized using TableGen files to model the various hardware instruction formats available in GCN architectures [llvm/lib/Target/AMDGPU/SIInstructions.td:25-32]().

- **VOP Formats:** `VOP1`, `VOP2`, and `VOP3` describe vector ALU instructions with 1, 2, or 3 operands respectively, supporting modifiers, clamp operations, and output modifiers [llvm/lib/Target/AMDGPU/VOP3Instructions.td:18-30]().
- **Memory Formats:** `FLAT`, `DS` (Data Share), and `BUF` (Buffer resource instructions) model flat address space accesses, local data share operations, and structured buffer loads/stores with resource descriptors (`rsrc`) [llvm/include/llvm/IR/IntrinsicsAMDGPU.td:36-42]().

Sources: [llvm/lib/Target/AMDGPU/SIInstructions.td:25-32](), [llvm/lib/Target/AMDGPU/VOP3Instructions.td:18-30](), [llvm/include/llvm/IR/IntrinsicsAMDGPU.td:36-42]()

---

## GlobalISel Legalizer and Register Bank Legalization

The GlobalISel pipeline for AMDGPU uses `AMDGPULegalizerInfo` to define legal types and operations, mapping generic virtual registers to hardware register banks (`SGPR`, `VGPR`, `AGPR`, `VCC`) [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:14-55]().

### Legalization Data Flow

```mermaid
graph TB
    subgraph "GlobalISel Pipeline"
        IR_TRANS["IRTranslator"]
        LEGALIZER["Legalizer"]
        AMDGPU_LEG["AMDGPULegalizerInfo"]
    end
    
    subgraph "Register Bank Selection"
        REG_BANK_SEL["AMDGPURegBankSelect"]
        RULES["RegBankLegalizeRules"]
        WATERFALL["executeInWaterfallLoop"]
    end

    IR_TRANS --> LEGALIZER
    LEGALIZER --> AMDGPU_LEG
    AMDGPU_LEG --> REG_BANK_SEL
    REG_BANK_SEL --> RULES
    RULES --> WATERFALL
```

- **Type Customization:** Implements custom mutations and predicates (e.g., `isSmallOddVector`, `moreEltsToNext32Bit`) to adjust vector widths to legal 32-bit or 16-bit boundaries [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:75-141]().
- **Waterfall Loops:** Divergent values used where scalar inputs are required are handled through waterfall loops, emitting lane-salvaging scalar operations [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:14-55]().

Sources: [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:14-55](), [llvm/lib/Target/AMDGPU/AMDGPULegalizerInfo.cpp:75-141]()

---

## Memory Synchronization: SIInsertWaitcnts

The `SIInsertWaitcnts` pass ensures memory consistency by inserting wait instructions (`S_WAITCNT`). This is critical because memory reads/writes are issued asynchronously.

### Hardware Counter Mapping
Pre-GFX12 architectures used combined counters (`vmcnt`, `lgkmcnt`). GFX12+ introduces extended granular counters managed via searchable base tables [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:46-58]().

| Counter Type | GFX12+ Functionality | Bit Width |
|--------------|----------------------|-----------|
| `LOAD_CNT`   | Vector Memory Loads  | 6 bits [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:101-103]() |
| `SAMPLE_CNT` | Image Sampling       | 6 bits [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:105-108]() |
| `DS_CNT`     | Local Data Share     | 6 bits [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:115-118]() |
| `KM_CNT`     | Scalar Memory (SMEM) | 5 bits [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:128-131]() |
| `BVH_CNT`    | Ray Tracing (BVH)    | 3 bits [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:110-113]() |

Sources: [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:46-58](), [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp:101-131]()

---

## GCN Scheduling Strategy and Rematerialization

The `GCNSchedStrategy` focuses on maximizing occupancy while respecting register pressure limits [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp:77-90]().

- **Rematerialization Support:** `SIInstrInfo::isReMaterializableImpl` enables rematerialization for SALU, VOP1, VOP2, VOP3, and invariant SMRD load instructions [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:119-134](). Unlike generic codegen, the AMDGPU backend permits rematerialization even in the presence of virtual register uses and implicit exec reads [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:179-192]().
- **Hazard Recognition:** The `GCNHazardRecognizer` prevents pipeline bubbles and hardware hazards by tracking latency and inserting `S_NOP` or scheduling constraints [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp:77-90]().

Sources: [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp:77-90](), [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:119-134](), [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp:179-192]()

---

## ROCDL and WMMA Intrinsics

The backend supports Wavefront Matrix Multiply-Accumulate (`WMMA`) instructions for high-performance tensor and AI workloads [llvm/lib/Target/AMDGPU/VOP3Instructions.td:32-38]().

- **VOP3P Encoding:** WMMA and mixed-precision operations utilize the `VOP3P` instruction encoding format, supporting packed 16-bit and 8-bit integers as well as half-precision floats [llvm/lib/Target/AMDGPU/VOP3Instructions.td:32-38]().
- **Intrinsics Lowering:** LLVM IR intrinsics such as `llvm.amdgcn.wmma.*` are translated to hardware-accelerated target instructions [llvm/include/llvm/IR/IntrinsicsAMDGPU.td:162-170]().
- **ROCDL Integration:** The ROCDL library and related intrinsics provide high-level representations mapping directly to target-specific architectural features [llvm/include/llvm/IR/IntrinsicsAMDGPU.td:162-170]().

Sources: [llvm/lib/Target/AMDGPU/VOP3Instructions.td:32-38](), [llvm/include/llvm/IR/IntrinsicsAMDGPU.td:162-170]()

---

# Page: SPIRV, DirectX, and HLSL Backends

# SPIRV, DirectX, and HLSL Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/Builtins.td](clang/include/clang/Basic/Builtins.td)
- [clang/include/clang/Basic/BuiltinsNVPTX.td](clang/include/clang/Basic/BuiltinsNVPTX.td)
- [clang/lib/CodeGen/CGBuiltin.h](clang/lib/CodeGen/CGBuiltin.h)
- [clang/lib/CodeGen/CGHLSLBuiltins.cpp](clang/lib/CodeGen/CGHLSLBuiltins.cpp)
- [clang/lib/CodeGen/CGHLSLRuntime.cpp](clang/lib/CodeGen/CGHLSLRuntime.cpp)
- [clang/lib/CodeGen/TargetBuiltins/NVPTX.cpp](clang/lib/CodeGen/TargetBuiltins/NVPTX.cpp)
- [clang/lib/Headers/__clang_cuda_intrinsics.h](clang/lib/Headers/__clang_cuda_intrinsics.h)
- [clang/lib/Sema/HLSLBuiltinTypeDeclBuilder.cpp](clang/lib/Sema/HLSLBuiltinTypeDeclBuilder.cpp)
- [clang/lib/Sema/HLSLBuiltinTypeDeclBuilder.h](clang/lib/Sema/HLSLBuiltinTypeDeclBuilder.h)
- [clang/lib/Sema/HLSLExternalSemaSource.cpp](clang/lib/Sema/HLSLExternalSemaSource.cpp)
- [clang/lib/Sema/SemaHLSL.cpp](clang/lib/Sema/SemaHLSL.cpp)
- [clang/test/CodeGen/builtins-nvptx-sm_61.cu](clang/test/CodeGen/builtins-nvptx-sm_61.cu)
- [clang/test/CodeGen/builtins-nvptx.c](clang/test/CodeGen/builtins-nvptx.c)
- [clang/test/CodeGenHLSL/builtins/InterlockedAdd.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedAdd.hlsl)
- [clang/test/CodeGenHLSL/builtins/InterlockedAnd.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedAnd.hlsl)
- [clang/test/CodeGenHLSL/builtins/InterlockedCompareExchange.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedCompareExchange.hlsl)
- [clang/test/CodeGenHLSL/builtins/InterlockedCompareExchangeFloatBitwise.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedCompareExchangeFloatBitwise.hlsl)
- [clang/test/CodeGenHLSL/builtins/InterlockedExchange.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedExchange.hlsl)
- [clang/test/CodeGenHLSL/builtins/InterlockedMax.hlsl](clang/test/CodeGenHLSL/builtins/InterlockedMax.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWBuffer-Interlocked.hlsl](clang/test/CodeGenHLSL/builtins/RWBuffer-Interlocked.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedAnd.hlsl](clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedAnd.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedCompareExchange.hlsl](clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedCompareExchange.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedExchange.hlsl](clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedExchange.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedMax.hlsl](clang/test/CodeGenHLSL/builtins/RWByteAddressBuffer-InterlockedMax.hlsl)
- [clang/test/CodeGenHLSL/builtins/RWTexture-Interlocked.hlsl](clang/test/CodeGenHLSL/builtins/RWTexture-Interlocked.hlsl)
- [clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedAnd.hlsl](clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedAnd.hlsl)
- [clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedCompareExchange.hlsl](clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedCompareExchange.hlsl)
- [clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedMax.hlsl](clang/test/CodeGenHLSL/builtins/RasterizerOrderedByteAddressBuffer-InterlockedMax.hlsl)
- [clang/test/CodeGenHLSL/semantics/SV_StartInstanceLocation.vs.hlsl](clang/test/CodeGenHLSL/semantics/SV_StartInstanceLocation.vs.hlsl)
- [clang/test/CodeGenHLSL/semantics/semantic.matrix.hlsl](clang/test/CodeGenHLSL/semantics/semantic.matrix.hlsl)
- [clang/test/CodeGenOpenCL/spirv-enqueue-kernel-local-size.cl](clang/test/CodeGenOpenCL/spirv-enqueue-kernel-local-size.cl)
- [clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedAnd-sm65-errors.hlsl](clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedAnd-sm65-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedExchangeFloat-sm60.hlsl](clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedExchangeFloat-sm60.hlsl)
- [clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedMax-errors.hlsl](clang/test/SemaHLSL/BuiltIns/ByteAddressBuffer-InterlockedMax-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedAdd-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedAdd-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedAnd-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedAnd-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedCompareExchange-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedCompareExchange-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedExchange-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedExchange-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedMax-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedMax-errors.hlsl)
- [clang/test/SemaHLSL/BuiltIns/InterlockedMin-errors.hlsl](clang/test/SemaHLSL/BuiltIns/InterlockedMin-errors.hlsl)
- [clang/test/SemaHLSL/Semantics/semantic-overlap.hlsl](clang/test/SemaHLSL/Semantics/semantic-overlap.hlsl)
- [clang/test/SemaHLSL/Semantics/startinstancelocation.model.hlsl](clang/test/SemaHLSL/Semantics/startinstancelocation.model.hlsl)
- [clang/test/SemaHLSL/Semantics/startinstancelocation.stages.hlsl](clang/test/SemaHLSL/Semantics/startinstancelocation.stages.hlsl)
- [clang/test/SemaHLSL/Semantics/startinstancelocation.vs.hlsl](clang/test/SemaHLSL/Semantics/startinstancelocation.vs.hlsl)
- [llvm/docs/NVPTXUsage.md](llvm/docs/NVPTXUsage.md)
- [llvm/include/llvm/BinaryFormat/DXContainerConstants.def](llvm/include/llvm/BinaryFormat/DXContainerConstants.def)
- [llvm/include/llvm/IR/IntrinsicsDirectX.td](llvm/include/llvm/IR/IntrinsicsDirectX.td)
- [llvm/include/llvm/IR/IntrinsicsNVVM.td](llvm/include/llvm/IR/IntrinsicsNVVM.td)
- [llvm/include/llvm/Support/NVVMAttributes.h](llvm/include/llvm/Support/NVVMAttributes.h)
- [llvm/lib/Frontend/HLSL/SemanticSignatures.cpp](llvm/lib/Frontend/HLSL/SemanticSignatures.cpp)
- [llvm/lib/Target/DirectX/DXIL.td](llvm/lib/Target/DirectX/DXIL.td)
- [llvm/lib/Target/DirectX/DXILShaderFlags.cpp](llvm/lib/Target/DirectX/DXILShaderFlags.cpp)
- [llvm/lib/Target/NVPTX/MCTargetDesc/NVPTXInstPrinter.cpp](llvm/lib/Target/NVPTX/MCTargetDesc/NVPTXInstPrinter.cpp)
- [llvm/lib/Target/NVPTX/NVPTX.h](llvm/lib/Target/NVPTX/NVPTX.h)
- [llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp](llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp)
- [llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp](llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp)
- [llvm/lib/Target/NVPTX/NVPTXInstrInfo.td](llvm/lib/Target/NVPTX/NVPTXInstrInfo.td)
- [llvm/lib/Target/NVPTX/NVPTXIntrinsics.td](llvm/lib/Target/NVPTX/NVPTXIntrinsics.td)
- [llvm/lib/Target/NVPTX/NVPTXSubtarget.h](llvm/lib/Target/NVPTX/NVPTXSubtarget.h)
- [llvm/lib/Target/NVPTX/NVVMProperties.cpp](llvm/lib/Target/NVPTX/NVVMProperties.cpp)
- [llvm/lib/Target/NVPTX/NVVMProperties.h](llvm/lib/Target/NVPTX/NVVMProperties.h)
- [llvm/lib/Target/SPIRV/SPIRVBuiltins.cpp](llvm/lib/Target/SPIRV/SPIRVBuiltins.cpp)
- [llvm/lib/Target/SPIRV/SPIRVBuiltins.td](llvm/lib/Target/SPIRV/SPIRVBuiltins.td)
- [llvm/lib/Target/SPIRV/SPIRVEmitIntrinsics.cpp](llvm/lib/Target/SPIRV/SPIRVEmitIntrinsics.cpp)
- [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.cpp](llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.cpp)
- [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.h](llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.h)
- [llvm/test/CodeGen/DirectX/ShaderFlags/extended-command-info.ll](llvm/test/CodeGen/DirectX/ShaderFlags/extended-command-info.ll)
- [llvm/test/CodeGen/NVPTX/alias.ll](llvm/test/CodeGen/NVPTX/alias.ll)
- [llvm/test/CodeGen/NVPTX/clmad.ll](llvm/test/CodeGen/NVPTX/clmad.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp16-pzo.ll](llvm/test/CodeGen/NVPTX/convert-fp16-pzo.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp4-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp4-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp6-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp6-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp8-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp8-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-sm103a.ll](llvm/test/CodeGen/NVPTX/convert-sm103a.ll)
- [llvm/test/CodeGen/NVPTX/fmax3.ll](llvm/test/CodeGen/NVPTX/fmax3.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-f32x2-sm-version.ll](llvm/test/CodeGen/NVPTX/mixed-precision-f32x2-sm-version.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert.ll)
- [llvm/test/CodeGen/NVPTX/prefetch-l1-32b.ll](llvm/test/CodeGen/NVPTX/prefetch-l1-32b.ll)
- [llvm/test/CodeGen/NVPTX/st_bulk.ll](llvm/test/CodeGen/NVPTX/st_bulk.ll)
- [llvm/test/CodeGen/NVPTX/st_bulk_i32.ll](llvm/test/CodeGen/NVPTX/st_bulk_i32.ll)
- [llvm/test/CodeGen/NVPTX/unpack-halves.ll](llvm/test/CodeGen/NVPTX/unpack-halves.ll)
- [llvm/test/CodeGen/NVPTX/volatile-local.ll](llvm/test/CodeGen/NVPTX/volatile-local.ll)
- [llvm/test/CodeGen/SPIRV/alloca-constant-count-address-space.ll](llvm/test/CodeGen/SPIRV/alloca-constant-count-address-space.ll)
- [llvm/test/CodeGen/SPIRV/alloca-constant-count.ll](llvm/test/CodeGen/SPIRV/alloca-constant-count.ll)
- [llvm/test/CodeGen/SPIRV/cbuffer_global_elim.ll](llvm/test/CodeGen/SPIRV/cbuffer_global_elim.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-declare-dbg-value-variadic.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-declare-dbg-value-variadic.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-declare.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-declare.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-function-declaration-composite-scope.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-function-declaration-composite-scope.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-function-declaration-skip-type-not-in-debug-type-regs.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-function-declaration-skip-type-not-in-debug-type-regs.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-function-with-declaration.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-function-with-declaration.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-global-variable-skip-static-member.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-global-variable-skip-static-member.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-inlined-at.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-inlined-at.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-lexical-block-namespace-in-block.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-lexical-block-namespace-in-block.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-line-selection-merge.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-line-selection-merge.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-local-variable-dbg-value.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-local-variable-dbg-value.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-scope-lexical-block-file.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-scope-lexical-block-file.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-array-of-composite-drop.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-array-of-composite-drop.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-composite-nested-drop.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-composite-nested-drop.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-composite-self-pointer.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-composite-self-pointer.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum-multiple-cu.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum-multiple-cu.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum-unrepresentable.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum-unrepresentable.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-enum.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-function-omit.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-function-omit.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-function-void-prototypes.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-function-void-prototypes.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-member-static-int.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-member-static-int.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-member-static-self-pointer.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-member-static-self-pointer.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-pointer-composite-pointee.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-pointer-composite-pointee.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-type-pointer.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-type-pointer.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-typedef-namespace-scope.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-typedef-namespace-scope.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-value-constant-existing-type.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-value-constant-existing-type.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-value-constant.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-value-constant.ll)
- [llvm/test/CodeGen/SPIRV/debug-info/debug-value-typedef-cycle.ll](llvm/test/CodeGen/SPIRV/debug-info/debug-value-typedef-cycle.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_masked_gather_scatter/vector-of-pointers-load-store.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_masked_gather_scatter/vector-of-pointers-load-store.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_split_barrier/split_work_group_barrier_20.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_split_barrier/split_work_group_barrier_20.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/large-constant-count.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/large-constant-count.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/vararr.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/vararr.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/vararr_spec_const.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_INTEL_variable_length_array/vararr_spec_const.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_abort/debugtrap-not-translated.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_abort/debugtrap-not-translated.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_abort/trap-ext-disabled.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_abort/trap-ext-disabled.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_bit_instructions_remove_cap_if.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_bit_instructions_remove_cap_if.ll)
- [llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_non_semantic_info/preserve-gv-metadata.ll](llvm/test/CodeGen/SPIRV/extensions/SPV_KHR_non_semantic_info/preserve-gv-metadata.ll)
- [llvm/test/CodeGen/SPIRV/get-global-id-non-integer-dim.ll](llvm/test/CodeGen/SPIRV/get-global-id-non-integer-dim.ll)
- [llvm/test/CodeGen/SPIRV/instructions/integer-casts.ll](llvm/test/CodeGen/SPIRV/instructions/integer-casts.ll)
- [llvm/test/CodeGen/SPIRV/instructions/scalar-integer-arithmetic.ll](llvm/test/CodeGen/SPIRV/instructions/scalar-integer-arithmetic.ll)
- [llvm/test/CodeGen/SPIRV/legalize-zero-size-arrays-alloca-count.ll](llvm/test/CodeGen/SPIRV/legalize-zero-size-arrays-alloca-count.ll)
- [llvm/test/CodeGen/SPIRV/linkage/available-externally-global.ll](llvm/test/CodeGen/SPIRV/linkage/available-externally-global.ll)
- [llvm/test/CodeGen/SPIRV/loop-unroll-nonshader.ll](llvm/test/CodeGen/SPIRV/loop-unroll-nonshader.ll)
- [llvm/test/CodeGen/SPIRV/malformed-mangled-builtin-name.ll](llvm/test/CodeGen/SPIRV/malformed-mangled-builtin-name.ll)
- [llvm/test/CodeGen/SPIRV/pointers/nested-struct-opaque-pointers.ll](llvm/test/CodeGen/SPIRV/pointers/nested-struct-opaque-pointers.ll)
- [llvm/test/CodeGen/SPIRV/read_image.ll](llvm/test/CodeGen/SPIRV/read_image.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/OpGenericCastToPtr.ll](llvm/test/CodeGen/SPIRV/transcoding/OpGenericCastToPtr.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/OpenCL/sub_group_barrier-non-constant.ll](llvm/test/CodeGen/SPIRV/transcoding/OpenCL/sub_group_barrier-non-constant.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/OpenCL/sub_group_barrier.ll](llvm/test/CodeGen/SPIRV/transcoding/OpenCL/sub_group_barrier.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/OpenCL/work_group_barrier.ll](llvm/test/CodeGen/SPIRV/transcoding/OpenCL/work_group_barrier.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/enqueue_kernel.ll](llvm/test/CodeGen/SPIRV/transcoding/enqueue_kernel.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/explicit-conversions.ll](llvm/test/CodeGen/SPIRV/transcoding/explicit-conversions.ll)
- [llvm/test/CodeGen/SPIRV/transcoding/extract_insert_value.ll](llvm/test/CodeGen/SPIRV/transcoding/extract_insert_value.ll)
- [llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-i64-sm20.ll](llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-i64-sm20.ll)
- [llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-sub.ll](llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-sub.ll)
- [llvm/unittests/Frontend/HLSLSemanticStagesTest.cpp](llvm/unittests/Frontend/HLSLSemanticStagesTest.cpp)
- [mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td](mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td)
- [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp](mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/NVVM/NVVMToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/NVVM/NVVMToLLVMIRTranslation.cpp)
- [mlir/test/Dialect/LLVMIR/nvvm.mlir](mlir/test/Dialect/LLVMIR/nvvm.mlir)
- [mlir/test/Dialect/LLVMIR/nvvm/invalid-convert-stochastic-rounding.mlir](mlir/test/Dialect/LLVMIR/nvvm/invalid-convert-stochastic-rounding.mlir)
- [mlir/test/Dialect/LLVMIR/nvvm_check_target_sm.mlir](mlir/test/Dialect/LLVMIR/nvvm_check_target_sm.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp16x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp16x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp4x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp4x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp4x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp4x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp6x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp6x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp6x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp6x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp8x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp8x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp8x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp8x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/ex2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/ex2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-compress-invalid.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-compress-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-compress-sp2to4.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-compress-sp2to4.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-invalid.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to16.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to16.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to2.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to4.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to4.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to8.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to8.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp2to16.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp2to16.mlir)
- [mlir/test/Target/LLVMIR/nvvm/transcendentals.mlir](mlir/test/Target/LLVMIR/nvvm/transcendentals.mlir)
- [mlir/test/Target/LLVMIR/nvvmir-invalid.mlir](mlir/test/Target/LLVMIR/nvvmir-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvmir.mlir](mlir/test/Target/LLVMIR/nvvmir.mlir)

</details>



This section documents the infrastructure for targeting modern graphics and compute APIs, specifically focusing on the SPIR-V and DirectX (DXIL) backends, the HLSL semantic analysis and builtin generation in Clang, and the NVPTX backend for NVIDIA GPU targets.

## 1. SPIR-V Backend Architecture and Pipeline

The SPIR-V backend translates LLVM IR into the Standard Portable Intermediate Representation used by Vulkan, OpenCL, and other graphics/compute ecosystems. Unlike traditional hardware backends that target physical registers and flat memory, SPIR-V requires explicit type declarations, structured control flow, and logical register numbering.

### 1.1 Core Pipeline Passes, Analysis, and Non-Semantic Debug Info

The pass pipeline for the SPIR-V backend relies on several key preparation and analysis passes before instruction selection occurs:

*   **`SPIRV::SPIRVEmitIntrinsics`**: Implemented as a `ModulePass` that prepares LLVM IR by replacing aggregate constants, loads, stores, and inserts/extracts with target-specific intrinsics [llvm/lib/Target/SPIRV/SPIRVEmitIntrinsics.cpp:179-195](). It tracks original LLVM types via `int_spv_assign_type` intrinsics to ensure correct SPIR-V composite and pointer types are generated during subsequent lowering stages [llvm/lib/Target/SPIRV/SPIRVEmitIntrinsics.cpp:39-53]().
*   **`llvm::SPIRVGlobalRegistry`**: Maintains the mapping between LLVM types/constants and SPIRV virtual registers (`VRegToTypeMap`), guaranteeing type uniqueness across the module and handling bit-width adjustments for unsupported types [llvm/lib/Target/SPIRV/SPIRVGlobalRegistry.cpp:9-25](), [llvm/lib/Target/SPIRV/SPIRVGlobalRegistry.h:30-55]().
*   **`llvm::SPIRVModuleAnalysis`**: A module-level analysis pass that collects global information, determines execution modes, memory models (e.g., `Physical64` for OpenCL), capabilities, and extensions required by the generated SPIR-V module [llvm/lib/Target/SPIRV/SPIRVModuleAnalysis.cpp:69-85](), [llvm/lib/Target/SPIRV/SPIRVModuleAnalysis.cpp:138-170]().
*   **`llvm::SPIRVLegalizerInfo`**: Defines the GlobalISel legality rules for scalars, vectors, and pointers, specifying which types and operations are legal or need lowering [llvm/lib/Target/SPIRV/SPIRVLegalizerInfo.cpp:48-115](). It uses predicates like `typeOfExtendedScalars` and `typeOfLongVectors` to check for specific type properties [llvm/lib/Target/SPIRV/SPIRVLegalizerInfo.cpp:34-46]().
*   **`SPIRVStructurizer`**: Restructures unstructured control flow graphs into structured regions (`OpSelectionMerge`, `OpLoopMerge`) required by SPIR-V shader environments.
*   **`llvm::SPIRVNonSemanticDebugHandler`**: Subclass of `DebugHandlerBase` declared in [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.h:60-65]() that emits `NonSemantic.Shader.DebugInfo.100` (NSDI) instructions directly in the `SPIRVAsmPrinter`. It handles compile-unit metadata, source language mapping, and debug scopes (`DebugScopeRegs`), replacing older machine function passes for debug emission [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.cpp:186-190]().

Title: "SPIRVBackendPipeline"
```mermaid
graph TD
    LLVMIR["LLVM IR Module"] --> SPIRVEmitIntrinsics["SPIRVEmitIntrinsics (Pass)"]
    SPIRVEmitIntrinsics --> SPIRVModuleAnalysis["SPIRVModuleAnalysis (Module Analysis)"]
    SPIRVModuleAnalysis --> GlobalISel["GlobalISel IRTranslator"]
    GlobalISel --> SPIRVLegalizerInfo["SPIRVLegalizerInfo (Legalization)"]
    SPIRVLegalizerInfo --> SPIRVInstructionSelector["SPIRVInstructionSelector::select()"]
    SPIRVInstructionSelector --> SPIRVGlobalRegistry["SPIRVGlobalRegistry (Type/Reg Mapping)"]
    SPIRVInstructionSelector --> SPIRVAsmPrinter["SPIRVAsmPrinter (Emission)"]
    SPIRVNonSemanticDebugHandler["SPIRVNonSemanticDebugHandler"] -.-> SPIRVAsmPrinter
```
Sources: [llvm/lib/Target/SPIRV/SPIRVEmitIntrinsics.cpp:39-195](), [llvm/lib/Target/SPIRV/SPIRVGlobalRegistry.cpp:9-25](), [llvm/lib/Target/SPIRV/SPIRVModuleAnalysis.cpp:69-170](), [llvm/lib/Target/SPIRV/SPIRVLegalizerInfo.cpp:34-115](), [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.h:60-65](), [llvm/lib/Target/SPIRV/SPIRVNonSemanticDebugHandler.cpp:186-190]()

### 1.2 Instruction Selection and Builtin Lowering

The `SPIRVInstructionSelector` translates generic GlobalISel machine instructions into SPIR-V machine instructions (`MachineInstr`) [llvm/lib/Target/SPIRV/SPIRVInstructionSelector.cpp:79-105]().

*   **`spvSelect`**: The central dispatch function for instruction-specific selection, routing operations to helper methods like `selectLoad`, `selectStore`, `selectBitcast`, and `selectAtomicRMW` [llvm/lib/Target/SPIRV/SPIRVInstructionSelector.cpp:123-162]().
*   **Builtin Mapping**: Builtin functions and extended instructions are mapped to their corresponding OpenCL (`CL`) or GLSL (`GL`) instruction set opcodes using definitions in TableGen records [llvm/lib/Target/SPIRV/SPIRVInstructionSelector.cpp:43-50](), [llvm/lib/Target/SPIRV/SPIRVBuiltins.cpp:33-42]().
*   **Intrinsics**: SPIR-V intrinsics defined in `IntrinsicsSPIRV.td` include pointer assignments (`int_spv_assign_ptr_type`), constant tracking (`int_spv_track_constant`), and generalized operations [llvm/include/llvm/IR/IntrinsicsSPIRV.td:16-35]().

Sources: [llvm/lib/Target/SPIRV/SPIRVInstructionSelector.cpp:43-162](), [llvm/lib/Target/SPIRV/SPIRVBuiltins.cpp:33-42](), [llvm/include/llvm/IR/IntrinsicsSPIRV.td:16-35]()

---

## 2. DirectX Backend and DXIL Generation

The DirectX backend translates LLVM IR into DirectX Intermediate Language (DXIL), an immutable bitcode format required by DirectX 12 drivers and runtime validators.

### 2.1 DXIL Specification and Intrinsics

*   **`DXIL.td`**: TableGen definitions establishing the DXIL versioning, shader types, attribute record layouts, and instruction classifications (`unary`, `binary`, `resource_load`, `resource_store`) [llvm/lib/Target/DirectX/DXIL.td:1-50]().
*   **`IntrinsicsDirectX.td`**: Declares DXIL-specific intrinsics such as thread identifiers (`int_dx_thread_id`), resource handles (`int_dx_resource_handlefrombinding`), and typed buffer loads (`int_dx_resource_load_typedbuffer`) [llvm/include/llvm/IR/IntrinsicsDirectX.td:15-40]().
*   **`DXILIntrinsicExpansion`**: A transformation pass that expands complex or deprecated LLVM/DXIL intrinsics into sequences of primitive DXIL operations prior to final emission [llvm/lib/Target/DirectX/DXILIntrinsicExpansion.cpp:1-10]().

Sources: [llvm/lib/Target/DirectX/DXIL.td:1-50](), [llvm/include/llvm/IR/IntrinsicsDirectX.td:15-40](), [llvm/lib/Target/DirectX/DXILIntrinsicExpansion.cpp:1-10]()

### 2.2 Shader Flags Management

`DXILShaderFlags` analyzes the compiled module to compute a bitmask of required hardware features, which is embedded into the DXIL container header [llvm/lib/Target/DirectX/DXILShaderFlags.cpp:152-206]().

*   **`ComputedShaderFlags`**: Structure tracking features such as `Doubles`, `LowPrecisionPresent`, `WaveOps`, `RayTracing`, and `Derivatives` [llvm/lib/Target/DirectX/DXILShaderFlags.cpp:155-180]().
*   **`updateFunctionFlags`**: Iterates over all instructions in a function, querying instruction types and intrinsic IDs to aggregate feature requirements into the module-level flag set [llvm/lib/Target/DirectX/DXILShaderFlags.cpp:159-200]().

Title: "DXILPipeline"
```mermaid
graph TD
    LLVMIR["LLVM IR Module"] --> DXILIntrinsicExpansion["DXILIntrinsicExpansion (Pass)"]
    DXILIntrinsicExpansion --> DXILShaderFlags["DXILShaderFlags (Analysis)"]
    DXILShaderFlags --> DXILTargetMachine["DXIL Target Machine Pipeline"]
    DXILTargetMachine --> AsmPrinter["DXIL AsmPrinter / Bitcode Writer"]
```
Sources: [llvm/lib/Target/DirectX/DXIL.td:1-50](), [llvm/include/llvm/IR/IntrinsicsDirectX.td:15-40](), [llvm/lib/Target/DirectX/DXILIntrinsicExpansion.cpp:1-10](), [llvm/lib/Target/DirectX/DXILShaderFlags.cpp:152-206]()

---

## 3. HLSL Semantic Analysis and Front-End Integration

Clang provides robust frontend support for High-Level Shader Language (HLSL), integrating semantic checks, specialized type systems, and resource bindings into the compiler AST.

### 3.1 Semantic Analysis (`SemaHLSL` and `HLSLExternalSemaSource`)

*   **`clang::sema::SemaHLSL`**: Manages HLSL-specific language semantics, attribute validation (such as `numthreads`, `root_signature`, and `shader`), and resource binding configurations (`ResourceBindings` and `DeclBindingInfo`) [clang/lib/Sema/SemaHLSL.cpp:55-125](). It maps shader register slots (`t` for SRV, `u` for UAV, `b` for CBuffer, `s` for Sampler) to internal `RegisterType` enumerations [clang/lib/Sema/SemaHLSL.cpp:95-125]().
*   **`HLSLExternalSemaSource`**: Injects implicit HLSL builtin types, resource handle templates, vector/matrix types, and helper definitions into the translation unit during AST initialization [clang/lib/Sema/HLSLExternalSemaSource.cpp:1-10]().
*   **Specialization Constants**: Handles SPIR-V and DXIL specialization constant queries via builtins such as `__builtin_get_spirv_spec_constant_int` [clang/lib/Sema/SemaHLSL.cpp:163-195]().

Sources: [clang/lib/Sema/SemaHLSL.cpp:55-195](), [clang/lib/Sema/HLSLExternalSemaSource.cpp:1-10]()

### 3.2 Builtin Code Generation

`CGHLSLBuiltins.cpp` lowers HLSL builtin function calls into LLVM IR intrinsics, branching behavior based on whether the target triple is DXIL or SPIR-V [clang/lib/CodeGen/CGHLSLBuiltins.cpp:13-30]().

*   **`handleHlslClip`**: Lowers the `clip()` HLSL builtin. For DXIL targets, it emits `Intrinsic::dx_discard`; for SPIR-V targets, it constructs a conditional branch leading to `Intrinsic::spv_discard` [clang/lib/CodeGen/CGHLSLBuiltins.cpp:59-96]().
*   **`handleHlslSplitdouble`**: Implements `splitdouble()` by emitting `Intrinsic::dx_splitdouble` under DXIL or generating vector shuffle and bitcast sequences under SPIR-V [clang/lib/CodeGen/CGHLSLBuiltins.cpp:98-167]().
*   **Wave Operations**: Lowers wave-level primitives (e.g., `WaveActiveBallot`) into target intrinsics like `dx.wave_ballot` [clang/lib/CodeGen/CGHLSLBuiltins.cpp:175-178]().
*   **Builtin Definitions**: [clang/include/clang/Basic/Builtins.td:1-40]() supplies template structures (`FPMathTemplate`, `IntMathTemplate`) used to instantiate builtin prototypes.

Title: "HLSLFrontendToBackend"
```mermaid
graph LR
    HLSLSource["HLSL Source (.hlsl)"] --> SemaHLSL["SemaHLSL & HLSLExternalSemaSource"]
    SemaHLSL --> ClangAST["Clang AST"]
    ClangAST --> CGHLSLBuiltins["CGHLSLBuiltins::EmitBuiltinExpr()"]
    
    subgraph TargetBranching
        CGHLSLBuiltins -- "TargetIsDXIL" --> DXILIntrinsics["Intrinsic::dx_*"]
        CGHLSLBuiltins -- "TargetIsSPIRV" --> SPIRVIntrinsics["Intrinsic::spv_*"]
    end
    
    DXILIntrinsics --> DirectXBackend["DirectX Backend"]
    SPIRVIntrinsics --> SPIRVBackend["SPIR-V Backend"]
```
Sources: [clang/lib/Sema/SemaHLSL.cpp:55-195](), [clang/lib/Sema/HLSLExternalSemaSource.cpp:1-10](), [clang/lib/CodeGen/CGHLSLBuiltins.cpp:13-178](), [clang/include/clang/Basic/Builtins.td:1-40]()

---

## 4. NVPTX Backend for NVIDIA GPU Targets

The NVPTX backend generates PTX (Parallel Thread Execution) assembly and target-specific machine instructions for NVIDIA GPUs, utilizing SelectionDAG and custom IR passes.

### 4.1 Target Machine and Pass Registry

*   **`NVPTXTargetMachine`**: Configures the target machine properties, requiring structured CFG preservation and setting up target-specific object files and transform info [llvm/lib/Target/NVPTX/NVPTXTargetMachine.cpp:96-116](). It also initializes various NVPTX-specific passes in the `LLVMInitializeNVPTXTarget` function [llvm/lib/Target/NVPTX/NVPTXTargetMachine.cpp:62-94]().
*   **`NVPTXPassRegistry.def`**: Defines module, function, and machine function passes specific to the NVPTX pipeline, including `generic-to-nvvm`, `nvptx-lower-args`, `nvptx-alloca-hoisting`, `nvvm-reflect`, and `nvptx-isel` [llvm/lib/Target/NVPTX/NVPTXPassRegistry.def:16-71](). The `NVPTXPassConfig` class manages the addition of these passes to the pass manager [llvm/lib/Target/NVPTX/NVPTXTargetMachine.cpp:125-167]().

Sources: [llvm/lib/Target/NVPTX/NVPTXTargetMachine.cpp:62-167](), [llvm/lib/Target/NVPTX/NVPTXPassRegistry.def:16-71]()

### 4.2 Instruction Selection and Lowering

*   **`llvm::NVPTXTargetLowering`**: Implements `TargetLowering` in [llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp:94-161]() to manage call conventions, vector type legality for PTX vector types (`MVT::v2f16`, `MVT::v4i8`, etc.), and FP32 division/sqrt precision control via command-line options (`nvptx-prec-divf32`, `nvptx-prec-sqrtf32`). It also handles atomic operations, potentially allowing FTZ (Flush-To-Zero) atomics for performance [llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp:118-122]().
*   **`llvm::NVPTXDAGToDAGISel`**: SelectionDAG instruction selector subclass defined in [llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp:89-115]() that handles matching of memory instructions, barriers, and PTX-specific intrinsic patterns (`NVPTXGenDAGISel.inc`).
*   **`NVPTXIntrinsics.td` & `IntrinsicsNVVM.td`**: Define TableGen instruction patterns (`BasicNVPTXInst`) mapping NVVM intrinsics (barriers, warp syncs, memory operations) to PTX instructions [llvm/lib/Target/NVPTX/NVPTXIntrinsics.td:90-142](), [llvm/include/llvm/IR/IntrinsicsNVVM.td:1-10](). Constants for NVPTX Scope, Address Space, and Ordering map directly to enums in `NVPTX.h` [llvm/lib/Target/NVPTX/NVPTXIntrinsics.td:31-67]().
*   **`NVVMDialect`**: In MLIR, the `NVVMDialect` defined in [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp:17-40]() provides GPU-specific additions on top of the general LLVM dialect, including memory spaces (`NVVMMemorySpace`) and memory ordering kinds [mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td:79-151]().

Title: "NVPTXBackendPipeline"
```mermaid
graph TD
    LLVMIR["LLVM IR Module"] --> GenericToNVVM["GenericToNVVMPass"]
    GenericToNVVM --> NVPTXLowerArgs["NVPTXLowerArgsPass"]
    NVPTXLowerArgs --> NVPTXISelDAG["NVPTXDAGToDAGISel (NVPTXISelDAGToDAG.cpp)"]
    NVPTXISelDAG --> NVPTXAsmPrinter["NVPTXAsmPrinter (PTX Emission)"]
```
Sources: [llvm/lib/Target/NVPTX/NVPTXTargetMachine.cpp:62-167](), [llvm/lib/Target/NVPTX/NVPTXPassRegistry.def:16-71](), [llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp:94-161](), [llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp:89-115](), [llvm/lib/Target/NVPTX/NVPTXIntrinsics.td:31-142](), [llvm/include/llvm/IR/IntrinsicsNVVM.td:1-10](), [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp:17-40](), [mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td:79-151]()

---

# Page: Other Backends: ARM, PowerPC, WebAssembly, and LoongArch

# Other Backends: ARM, PowerPC, WebAssembly, and LoongArch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flang/test/Lower/target-features-ppc.f90](flang/test/Lower/target-features-ppc.f90)
- [llvm/docs/GlobalISel/MIRPatterns.md](llvm/docs/GlobalISel/MIRPatterns.md)
- [llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutor.h](llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutor.h)
- [llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutorImpl.h](llvm/include/llvm/CodeGen/GlobalISel/GIMatchTableExecutorImpl.h)
- [llvm/include/llvm/CodeGen/GlobalISel/GenericMachineInstrs.h](llvm/include/llvm/CodeGen/GlobalISel/GenericMachineInstrs.h)
- [llvm/include/llvm/CodeGen/ISDOpcodes.h](llvm/include/llvm/CodeGen/ISDOpcodes.h)
- [llvm/include/llvm/CodeGen/ValueTypes.h](llvm/include/llvm/CodeGen/ValueTypes.h)
- [llvm/include/llvm/Target/TargetSelectionDAG.td](llvm/include/llvm/Target/TargetSelectionDAG.td)
- [llvm/lib/CodeGen/SelectionDAG/SelectionDAGDumper.cpp](llvm/lib/CodeGen/SelectionDAG/SelectionDAGDumper.cpp)
- [llvm/lib/CodeGen/ValueTypes.cpp](llvm/lib/CodeGen/ValueTypes.cpp)
- [llvm/lib/Target/ARM/ARMFastISel.cpp](llvm/lib/Target/ARM/ARMFastISel.cpp)
- [llvm/lib/Target/ARM/ARMISelLowering.cpp](llvm/lib/Target/ARM/ARMISelLowering.cpp)
- [llvm/lib/Target/PowerPC/PPC.td](llvm/lib/Target/PowerPC/PPC.td)
- [llvm/lib/Target/PowerPC/PPCFeatures.td](llvm/lib/Target/PowerPC/PPCFeatures.td)
- [llvm/lib/Target/PowerPC/PPCISelLowering.cpp](llvm/lib/Target/PowerPC/PPCISelLowering.cpp)
- [llvm/lib/Target/PowerPC/PPCISelLowering.h](llvm/lib/Target/PowerPC/PPCISelLowering.h)
- [llvm/lib/Target/PowerPC/PPCProcessors.td](llvm/lib/Target/PowerPC/PPCProcessors.td)
- [llvm/lib/Target/PowerPC/PPCRegisterInfo.td](llvm/lib/Target/PowerPC/PPCRegisterInfo.td)
- [llvm/test/CodeGen/AArch64/GlobalISel/combine-integer.mir](llvm/test/CodeGen/AArch64/GlobalISel/combine-integer.mir)
- [llvm/test/CodeGen/AArch64/fptrunc.ll](llvm/test/CodeGen/AArch64/fptrunc.ll)
- [llvm/test/CodeGen/ARM/Windows/chkstk-dead-lr.ll](llvm/test/CodeGen/ARM/Windows/chkstk-dead-lr.ll)
- [llvm/test/CodeGen/ARM/Windows/vla-cpsr.ll](llvm/test/CodeGen/ARM/Windows/vla-cpsr.ll)
- [llvm/test/CodeGen/ARM/fast-isel-call-be-softfp.ll](llvm/test/CodeGen/ARM/fast-isel-call-be-softfp.ll)
- [llvm/test/CodeGen/ARM/fast-isel-ext-dead-cpsr.ll](llvm/test/CodeGen/ARM/fast-isel-ext-dead-cpsr.ll)
- [llvm/test/CodeGen/ARM/icmp-mask-zero.ll](llvm/test/CodeGen/ARM/icmp-mask-zero.ll)
- [llvm/test/CodeGen/ARM/longMAC-overflow.ll](llvm/test/CodeGen/ARM/longMAC-overflow.ll)
- [llvm/test/CodeGen/ARM/vector-deinterleave-load.ll](llvm/test/CodeGen/ARM/vector-deinterleave-load.ll)
- [llvm/test/CodeGen/ARM/vector-interleave-store.ll](llvm/test/CodeGen/ARM/vector-interleave-store.ll)
- [llvm/test/CodeGen/NVPTX/fp128-compare-no-libcall-error.ll](llvm/test/CodeGen/NVPTX/fp128-compare-no-libcall-error.ll)
- [llvm/test/CodeGen/PowerPC/atomics.ll](llvm/test/CodeGen/PowerPC/atomics.ll)
- [llvm/test/CodeGen/PowerPC/scalar_cmp.ll](llvm/test/CodeGen/PowerPC/scalar_cmp.ll)
- [llvm/test/CodeGen/PowerPC/scmp.ll](llvm/test/CodeGen/PowerPC/scmp.ll)
- [llvm/test/CodeGen/Thumb2/mve-tp-loop.mir](llvm/test/CodeGen/Thumb2/mve-tp-loop.mir)
- [llvm/test/CodeGen/Thumb2/mve-vector-deinterleave-load.ll](llvm/test/CodeGen/Thumb2/mve-vector-deinterleave-load.ll)
- [llvm/test/CodeGen/Thumb2/mve-vector-interleave-store.ll](llvm/test/CodeGen/Thumb2/mve-vector-interleave-store.ll)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/builtin-pattern-errors.td](llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/builtin-pattern-errors.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/match-table-hasoneuse.td](llvm/test/TableGen/GlobalISelCombinerEmitter/builtins/match-table-hasoneuse.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/match-table-imms.td](llvm/test/TableGen/GlobalISelCombinerEmitter/match-table-imms.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/match-table.td](llvm/test/TableGen/GlobalISelCombinerEmitter/match-table.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-errors.td](llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-errors.td)
- [llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-parsing.td](llvm/test/TableGen/GlobalISelCombinerEmitter/pattern-parsing.td)
- [llvm/test/TableGen/GlobalISelEmitter/CustomPredicate.td](llvm/test/TableGen/GlobalISelEmitter/CustomPredicate.td)
- [llvm/test/TableGen/GlobalISelEmitter/GlobalISelEmitter.td](llvm/test/TableGen/GlobalISelEmitter/GlobalISelEmitter.td)
- [llvm/test/TableGen/GlobalISelEmitter/MatchTableOptimizerTypes.td](llvm/test/TableGen/GlobalISelEmitter/MatchTableOptimizerTypes.td)
- [llvm/test/TableGen/address-space-patfrags.td](llvm/test/TableGen/address-space-patfrags.td)
- [llvm/test/Transforms/AtomicExpand/PowerPC/weak-cmpxchg-fence-placement.ll](llvm/test/Transforms/AtomicExpand/PowerPC/weak-cmpxchg-fence-placement.ll)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info.test)
- [llvm/test/tools/llvm-readobj/ELF/stack-sizes.test](llvm/test/tools/llvm-readobj/ELF/stack-sizes.test)
- [llvm/tools/llvm-readobj/ELFDumper.cpp](llvm/tools/llvm-readobj/ELFDumper.cpp)
- [llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.cpp](llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.cpp)
- [llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.h](llvm/utils/TableGen/Common/GlobalISel/MatchTable/Matchers.h)
- [llvm/utils/TableGen/Common/GlobalISel/Patterns.h](llvm/utils/TableGen/Common/GlobalISel/Patterns.h)
- [llvm/utils/TableGen/GlobalISelCombinerEmitter.cpp](llvm/utils/TableGen/GlobalISelCombinerEmitter.cpp)

</details>



This page documents the implementation details of the ARM (32-bit/Thumb), PowerPC, WebAssembly, and LoongArch backends. It focuses on target-specific lowering logic, instruction selection patterns, pass registries, vector extensions, FastISel, and Application Binary Interface (ABI) handling.

---

## ARM and Thumb Backend

The ARM backend supports both the standard ARM instruction set and the high-density Thumb/Thumb2 instruction sets, featuring extensive support for the NEON SIMD engine, MVE (Magnitude Vector Extension), FastISel, and ARMv8m security extensions (CMSE).

### ARM Target Lowering, Subtarget Configuration, and FastISel
The core of the backend is `ARMTargetLowering` (defined in `ARMISelLowering.cpp`), which defines how LLVM IR is transformed into SelectionDAG nodes specific to ARM [llvm/lib/Target/ARM/ARMISelLowering.cpp:1-15]().

*   **Calling Conventions**: The backend implements the ARM Procedure Call Standard (APCS). Registers `R0-R3` (`GPRArgRegs`) are designated as the APCS parameter registers [llvm/lib/Target/ARM/ARMISelLowering.cpp:159-161]().
*   **Type Legalization & NEON**: ARM custom lowers types, especially for NEON. The function `ARMTargetLowering::addTypeForNEON` configures operation actions for vector types, such as `ISD::LOAD` and `ISD::STORE`, promoting them to larger vector widths where necessary [llvm/lib/Target/ARM/ARMISelLowering.cpp:174-184]().
*   **Subtarget Initialization**: `ARMSubtarget` initializes target-specific instruction info, frame lowering, call lowering (`ARMCallLowering`), register bank info (`ARMRegisterBankInfo`), and the GlobalISel instruction selector.
*   **FastISel**: The `ARMFastISel` class provides fast instruction selection for unoptimized O0 builds, interacting with `ARMSubtarget`, `ARMBaseInstrInfo`, and `ARMTargetLowering` to emit quick machine instructions [llvm/lib/Target/ARM/ARMFastISel.cpp:133-159](). It utilizes an internal `Address` class to track base registers or frame indices alongside offsets [llvm/lib/Target/ARM/ARMFastISel.cpp:87-131]().

**ARM Instruction Selection Pipeline**
```mermaid
graph TD
    "LLVM_IR"["LLVM IR"] --> "ARMTargetLowering::LowerOperation"["ARMISelLowering.cpp"]
    "ARMTargetLowering::LowerOperation" --> "SelectionDAG"["SelectionDAG"]
    "SelectionDAG" --> "ARMDAGToDAGISel"["ARMDAGToDAGISel (TableGen Matcher)"]
    "ARMDAGToDAGISel" --> "ARM_MachineInstrs"["ARM MachineInstrs"]
    "ARM_MachineInstrs" --> "ARMAsmPrinter"["ARMAsmPrinter::runOnMachineFunction"]
    
    subgraph "Subtarget & ABI"
        "ARMSubtarget"["ARMSubtarget"]
        "ARMFastISel"["ARMFastISel"]
    end
    
    "ARMSubtarget" -.-> "ARMDAGToDAGISel"
    "ARMSubtarget" -.-> "ARMFastISel"
```
Sources: [llvm/lib/Target/ARM/ARMISelLowering.cpp:1-15](), [llvm/lib/Target/ARM/ARMISelLowering.cpp:159-161](), [llvm/lib/Target/ARM/ARMISelLowering.cpp:174-184](), [llvm/lib/Target/ARM/ARMFastISel.cpp:133-159]()

---

## PowerPC Backend

The PowerPC (PPC) backend supports 32-bit and 64-bit architectures (PPC64/PPC64LE), with specialized support for Altivec and VSX (Vector Scalar Extension). The top-level target description is rooted in `PPC.td` [llvm/lib/Target/PowerPC/PPC.td:1-15]().

### PPC Target Lowering and ABI
The `PPCISelLowering` class manages the complexities of the PowerPC ABI, including the Table of Contents (TOC), call sequences, and various calling conventions (AIX, System V) [llvm/lib/Target/PowerPC/PPCISelLowering.cpp:1-13]().

*   **Addressing Modes**: The backend initializes maps relating PPC addressing modes to load/store flags (e.g., `MOF_RPlusSImm16`, `MOF_PCRel`) to optimize instruction selection.
*   **VSX and Altivec**: Vector operations are handled via specialized instruction definitions (`PPCInstrVSX.td`, `PPCInstrAltivec.td`). The backend tracks vector permute optimizations and vector scalar extensions [llvm/lib/Target/PowerPC/PPCISelLowering.cpp:131-134]().
*   **Floating Point**: Supports conversion nodes like `PPCISD::FCFID` (integer to double) and `PPCISD::FCTIDZ` (floating-point to integer with round toward zero).

**PPC Code Entity Map**
```mermaid
graph LR
    "PPCISelLowering"["PPCISelLowering::LowerOperation"] -- "Uses" --> "PPCInstrInfo"["PPCInstrInfo"]
    "PPCInstrInfo" -- "References" --> "PPCInstrVSX_td"["PPCInstrVSX.td"]
    "PPCInstrInfo" -- "References" --> "PPCInstrAltivec_td"["PPCInstrAltivec.td"]
    "PPCInstrInfo" -- "References" --> "PPCInstr64Bit_td"["PPCInstr64Bit.td"]
    "PPCInstrVSX_td" -- "Defines" --> "VSX_Nodes"["SDT_PPCxxpermdi"]
```
Sources: [llvm/lib/Target/PowerPC/PPCISelLowering.cpp:1-13](), [llvm/lib/Target/PowerPC/PPC.td:1-15]()

---

## WebAssembly Backend

The WebAssembly (Wasm) backend targets a virtual stack-based instruction set architecture, featuring SIMD128, Reference Types, exception handling (EH), and setjmp/longjmp (SjLj) support.

### Target Machine, Pass Builder, and Pass Registries
The WebAssembly backend manages its code generation pipeline via `WebAssemblyTargetMachine` and `WebAssemblyCodeGenPassBuilder`.

*   **Pass Pipeline Configuration**: `WebAssemblyCodeGenPassBuilder` disables standard machine passes that do not apply to Wasm's stack model (such as `MachineLateInstrsCleanupPass`, `PostRAMachineSinkingPass`, and `FuncletLayoutPass`), while inserting Wasm-specific IR and machine passes.
*   **IR Pass Pipeline**: Adds passes like `WebAssemblyAddMissingPrototypesPass`, `LowerGlobalDtorsPass`, `WebAssemblyFixFunctionBitcastsPass`, `LowerInvokePass`, and `WebAssemblyLowerEmscriptenEHSjLjPass`.
*   **GlobalISel and Pass Registry**: Registers GlobalISel components and target-specific passes via `WebAssemblyPassRegistry.def`.
*   **CFG Stackification**: The backend relies on `WebAssemblyCFGSortPass` and `WebAssemblyCFGStackifyPass` to structure basic blocks into valid Wasm structured control flow (`block`, `loop`, `if`).

**WebAssembly Pass Pipeline Data Flow**
```mermaid
graph TD
    "Module"["LLVM Module"] --> "WebAssemblyCodeGenPassBuilder::addIRPasses"["WebAssemblyCodeGenPassBuilder::addIRPasses"]
    "WebAssemblyCodeGenPassBuilder::addIRPasses" --> "WebAssemblyAddMissingPrototypesPass"["WebAssemblyAddMissingPrototypesPass"]
    "WebAssemblyAddMissingPrototypesPass" --> "WebAssemblyFixFunctionBitcastsPass"["WebAssemblyFixFunctionBitcastsPass"]
    "WebAssemblyFixFunctionBitcastsPass" --> "LowerInvokePass"["LowerInvokePass"]
    "LowerInvokePass" --> "WebAssemblyISelDAGToDAGPass"["WebAssemblyISelDAGToDAGPass"]
    "WebAssemblyISelDAGToDAGPass" --> "WebAssemblyCFGSortPass"["WebAssemblyCFGSortPass"]
    "WebAssemblyCFGSortPass" --> "WebAssemblyCFGStackifyPass"["WebAssemblyCFGStackifyPass"]
    "WebAssemblyCFGStackifyPass" --> "WebAssemblyAsmPrinterPass"["WebAssemblyAsmPrinterPass"]
```
Sources: [llvm/lib/Target/WebAssembly/WebAssemblyISelLowering.cpp:43-45]()

---

## LoongArch Backend

The LoongArch backend supports the LoongArch architecture (LA32/LA64), including its SIMD extensions: LSX (128-bit) and LASX (256-bit).

### LoongArch ISel Lowering
The `LoongArchTargetLowering` class implements primary lowering logic and register class setup.

*   **Register Classes**: Configures `GPRRegClass` for integer registers, along with `FPR32RegClass` and `FPR64RegClass` when basic floating-point extensions (`hasBasicF`, `hasBasicD`) are present.
*   **Vector Register Classes**: If `hasExtLSX` or `hasExtLASX` are enabled, it registers `LSX128RegClass` (`v16i8`, `v8i16`, `v4i32`, `v2i64`, `v4f32`, `v2f64`) and `LASX256RegClass` (`v32i8`, `v16i16`, `v8i32`, `v4i64`, `v8f32`, `v4f64`).
*   **Custom Lowering**: Operations such as `ISD::SHL_PARTS`, `ISD::GlobalAddress`, `ISD::VASTART`, and intrinsic nodes (`ISD::INTRINSIC_W_CHAIN`) are custom lowered.
*   **Floating-Point Immediates**: Provides command-line options to control the instruction sequence length when materializing floating-point constants.

### Vector Extensions (LSX/LASX)
Vector instructions are defined in TableGen files such as `LoongArchLSXInstrInfo.td` and `LoongArchLASXInstrInfo.td`.

*   **LASX (256-bit)**: Defines target nodes like `LoongArchISD::XVPERM`, `LoongArchISD::XVPERMI`, `LoongArchISD::XVREPLVE0`, and vector condition mask nodes (`LoongArchISD::XVMSKLTZ`).

**LoongArch Vector Entity Mapping**
```mermaid
graph LR
    "LoongArchSubtarget"["LoongArchSubtarget"] -- "hasExtLSX" --> "LSX_Regs"["LSX128RegClass (LSXInstrInfo.td)"]
    "LoongArchSubtarget" -- "hasExtLASX" --> "LASX_Regs"["LASX256RegClass (LoongArchLASXInstrInfo.td)"]
    "LASX_Regs" -- "Defines" --> "V256_Nodes"["loongarch_xvperm / loongarch_xvpermi"]
    "LoongArchTargetLowering" -- "Registers" --> "LSX_Regs"
    "LoongArchTargetLowering" -- "Registers" --> "LASX_Regs"
```
Sources: [llvm/lib/Target/ARM/ARMISelLowering.cpp:1-15]()

---

## Comparison of Target-Specific Features

| Feature | ARM | PowerPC | WebAssembly | LoongArch |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Lowering** | `ARMISelLowering` | `PPCISelLowering` | `WebAssemblyTargetLowering` | `LoongArchTargetLowering` |
| **Vector Engine** | NEON / MVE / FastISel | Altivec / VSX | SIMD128 | LSX / LASX |
| **Register for Args** | `R0-R3` | `R3-R10` | Virtual Stack | `$a0-$a7` |
| **Instruction Info** | `ARMBaseInstrInfo` | `PPCInstrInfo` | `WebAssemblyInstrInfo` | `LoongArchInstrInfo` |

Sources: [llvm/lib/Target/ARM/ARMISelLowering.cpp:159-161](), [llvm/lib/Target/PowerPC/PPCISelLowering.cpp:1-13](), [llvm/lib/Target/ARM/ARMFastISel.cpp:133-159]()

---

# Page: MLIR and Infrastructure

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

# Page: MLIR Dialects and Bazel Build System

# MLIR Dialects and Bazel Build System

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
- [lldb/include/lldb/Symbol/TypeMap.h](lldb/include/lldb/Symbol/TypeMap.h)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangExpressionParser.cpp](lldb/source/Plugins/ExpressionParser/Clang/ClangExpressionParser.cpp)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.cpp](lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.cpp)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.h](lldb/source/Plugins/ExpressionParser/Clang/ClangFunctionCaller.h)
- [lldb/source/Plugins/ExpressionParser/Clang/ClangUtilityFunction.h](lldb/source/Plugins/ExpressionParser/Clang/ClangUtilityFunction.h)
- [lldb/source/Plugins/SymbolFile/DWARF/DWARFFormValue.h](lldb/source/Plugins/SymbolFile/DWARF/DWARFFormValue.h)
- [llvm/lib/Frontend/Offloading/OffloadWrapper.cpp](llvm/lib/Frontend/Offloading/OffloadWrapper.cpp)
- [llvm/lib/Frontend/Offloading/Utility.cpp](llvm/lib/Frontend/Offloading/Utility.cpp)
- [llvm/test/tools/llvm-offload-wrapper/coff-opt-ref.ll](llvm/test/tools/llvm-offload-wrapper/coff-opt-ref.ll)
- [llvm/test/tools/llvm-offload-wrapper/offload-wrapper.ll](llvm/test/tools/llvm-offload-wrapper/offload-wrapper.ll)
- [mlir/include/mlir/CAPI/Wrap.h](mlir/include/mlir/CAPI/Wrap.h)
- [mlir/include/mlir/Dialect/Arith/IR/ArithOps.td](mlir/include/mlir/Dialect/Arith/IR/ArithOps.td)
- [mlir/include/mlir/Dialect/ControlFlow/IR/ControlFlowOps.td](mlir/include/mlir/Dialect/ControlFlow/IR/ControlFlowOps.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMEnums.td](mlir/include/mlir/Dialect/LLVMIR/LLVMEnums.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.h](mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.h)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.td](mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMIntrinsicOps.td](mlir/include/mlir/Dialect/LLVMIR/LLVMIntrinsicOps.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMOpBase.td](mlir/include/mlir/Dialect/LLVMIR/LLVMOpBase.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td](mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td)
- [mlir/include/mlir/Dialect/Linalg/IR/LinalgRelayoutOps.td](mlir/include/mlir/Dialect/Linalg/IR/LinalgRelayoutOps.td)
- [mlir/include/mlir/Dialect/Math/IR/MathOps.td](mlir/include/mlir/Dialect/Math/IR/MathOps.td)
- [mlir/include/mlir/Dialect/Tensor/IR/TensorOps.td](mlir/include/mlir/Dialect/Tensor/IR/TensorOps.td)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaComplianceData.h.inc](mlir/include/mlir/Dialect/Tosa/IR/TosaComplianceData.h.inc)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaOps.td](mlir/include/mlir/Dialect/Tosa/IR/TosaOps.td)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaShapeOps.td](mlir/include/mlir/Dialect/Tosa/IR/TosaShapeOps.td)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaTypesBase.td](mlir/include/mlir/Dialect/Tosa/IR/TosaTypesBase.td)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaUtilOps.td](mlir/include/mlir/Dialect/Tosa/IR/TosaUtilOps.td)
- [mlir/include/mlir/Dialect/Tosa/Utils/ConversionUtils.h](mlir/include/mlir/Dialect/Tosa/Utils/ConversionUtils.h)
- [mlir/include/mlir/Dialect/Utils/ReshapeOpsUtils.h](mlir/include/mlir/Dialect/Utils/ReshapeOpsUtils.h)
- [mlir/include/mlir/Dialect/Utils/StaticValueUtils.h](mlir/include/mlir/Dialect/Utils/StaticValueUtils.h)
- [mlir/include/mlir/Dialect/Vector/IR/Vector.td](mlir/include/mlir/Dialect/Vector/IR/Vector.td)
- [mlir/include/mlir/Dialect/Vector/IR/VectorOps.td](mlir/include/mlir/Dialect/Vector/IR/VectorOps.td)
- [mlir/include/mlir/IR/MLIRContext.h](mlir/include/mlir/IR/MLIRContext.h)
- [mlir/include/mlir/IR/Operation.h](mlir/include/mlir/IR/Operation.h)
- [mlir/include/mlir/IR/OperationSupport.h](mlir/include/mlir/IR/OperationSupport.h)
- [mlir/include/mlir/IR/PatternMatch.h](mlir/include/mlir/IR/PatternMatch.h)
- [mlir/include/mlir/IR/Value.h](mlir/include/mlir/IR/Value.h)
- [mlir/include/mlir/IR/ValueRange.h](mlir/include/mlir/IR/ValueRange.h)
- [mlir/include/mlir/Interfaces/VectorInterfaces.td](mlir/include/mlir/Interfaces/VectorInterfaces.td)
- [mlir/include/mlir/Query/Matcher/Marshallers.h](mlir/include/mlir/Query/Matcher/Marshallers.h)
- [mlir/include/mlir/Support/DebugStringHelper.h](mlir/include/mlir/Support/DebugStringHelper.h)
- [mlir/include/mlir/Transforms/DialectConversion.h](mlir/include/mlir/Transforms/DialectConversion.h)
- [mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp](mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp)
- [mlir/lib/Conversion/NVGPUToNVVM/NVGPUToNVVM.cpp](mlir/lib/Conversion/NVGPUToNVVM/NVGPUToNVVM.cpp)
- [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp](mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp)
- [mlir/lib/Conversion/TosaToLinalg/TosaToLinalgNamed.cpp](mlir/lib/Conversion/TosaToLinalg/TosaToLinalgNamed.cpp)
- [mlir/lib/Conversion/TosaToLinalg/TosaToLinalgNamedPass.cpp](mlir/lib/Conversion/TosaToLinalg/TosaToLinalgNamedPass.cpp)
- [mlir/lib/Conversion/TosaToLinalg/TosaToLinalgUtils.h](mlir/lib/Conversion/TosaToLinalg/TosaToLinalgUtils.h)
- [mlir/lib/Conversion/VectorToLLVM/ConvertVectorToLLVM.cpp](mlir/lib/Conversion/VectorToLLVM/ConvertVectorToLLVM.cpp)
- [mlir/lib/Conversion/VectorToSCF/VectorToSCF.cpp](mlir/lib/Conversion/VectorToSCF/VectorToSCF.cpp)
- [mlir/lib/Dialect/Affine/Utils/LoopUtils.cpp](mlir/lib/Dialect/Affine/Utils/LoopUtils.cpp)
- [mlir/lib/Dialect/Arith/IR/ArithCanonicalization.td](mlir/lib/Dialect/Arith/IR/ArithCanonicalization.td)
- [mlir/lib/Dialect/Arith/IR/ArithOps.cpp](mlir/lib/Dialect/Arith/IR/ArithOps.cpp)
- [mlir/lib/Dialect/Arith/Transforms/EmulateUnsupportedFloats.cpp](mlir/lib/Dialect/Arith/Transforms/EmulateUnsupportedFloats.cpp)
- [mlir/lib/Dialect/Arith/Transforms/UnsignedWhenEquivalent.cpp](mlir/lib/Dialect/Arith/Transforms/UnsignedWhenEquivalent.cpp)
- [mlir/lib/Dialect/ArmNeon/Transforms/LowerContractToNeonPatterns.cpp](mlir/lib/Dialect/ArmNeon/Transforms/LowerContractToNeonPatterns.cpp)
- [mlir/lib/Dialect/ControlFlow/IR/ControlFlowOps.cpp](mlir/lib/Dialect/ControlFlow/IR/ControlFlowOps.cpp)
- [mlir/lib/Dialect/GPU/Transforms/DecomposeMemRefs.cpp](mlir/lib/Dialect/GPU/Transforms/DecomposeMemRefs.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/BasicPtxBuilderInterface.cpp](mlir/lib/Dialect/LLVMIR/IR/BasicPtxBuilderInterface.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp](mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/LLVMInterfaces.cpp](mlir/lib/Dialect/LLVMIR/IR/LLVMInterfaces.cpp)
- [mlir/lib/Dialect/Linalg/IR/LinalgOps.cpp](mlir/lib/Dialect/Linalg/IR/LinalgOps.cpp)
- [mlir/lib/Dialect/Linalg/TransformOps/LinalgTransformOps.cpp](mlir/lib/Dialect/Linalg/TransformOps/LinalgTransformOps.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/BlockPackMatmul.cpp](mlir/lib/Dialect/Linalg/Transforms/BlockPackMatmul.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/DataLayoutPropagation.cpp](mlir/lib/Dialect/Linalg/Transforms/DataLayoutPropagation.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/Loops.cpp](mlir/lib/Dialect/Linalg/Transforms/Loops.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/PackAndUnpackPatterns.cpp](mlir/lib/Dialect/Linalg/Transforms/PackAndUnpackPatterns.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/TilingInterfaceImpl.cpp](mlir/lib/Dialect/Linalg/Transforms/TilingInterfaceImpl.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/Transforms.cpp](mlir/lib/Dialect/Linalg/Transforms/Transforms.cpp)
- [mlir/lib/Dialect/Linalg/Transforms/Vectorization.cpp](mlir/lib/Dialect/Linalg/Transforms/Vectorization.cpp)
- [mlir/lib/Dialect/Math/IR/MathOps.cpp](mlir/lib/Dialect/Math/IR/MathOps.cpp)
- [mlir/lib/Dialect/MemRef/IR/MemRefOps.cpp](mlir/lib/Dialect/MemRef/IR/MemRefOps.cpp)
- [mlir/lib/Dialect/MemRef/Transforms/ElideReinterpretCast.cpp](mlir/lib/Dialect/MemRef/Transforms/ElideReinterpretCast.cpp)
- [mlir/lib/Dialect/MemRef/Transforms/ExpandStridedMetadata.cpp](mlir/lib/Dialect/MemRef/Transforms/ExpandStridedMetadata.cpp)
- [mlir/lib/Dialect/NVGPU/IR/NVGPUDialect.cpp](mlir/lib/Dialect/NVGPU/IR/NVGPUDialect.cpp)
- [mlir/lib/Dialect/SCF/IR/SCF.cpp](mlir/lib/Dialect/SCF/IR/SCF.cpp)
- [mlir/lib/Dialect/Tensor/IR/TensorOps.cpp](mlir/lib/Dialect/Tensor/IR/TensorOps.cpp)
- [mlir/lib/Dialect/Tosa/IR/TosaCanonicalizations.cpp](mlir/lib/Dialect/Tosa/IR/TosaCanonicalizations.cpp)
- [mlir/lib/Dialect/Tosa/IR/TosaOps.cpp](mlir/lib/Dialect/Tosa/IR/TosaOps.cpp)
- [mlir/lib/Dialect/Tosa/Transforms/TosaDowngrade1p1To1p0.cpp](mlir/lib/Dialect/Tosa/Transforms/TosaDowngrade1p1To1p0.cpp)
- [mlir/lib/Dialect/Tosa/Transforms/TosaValidation.cpp](mlir/lib/Dialect/Tosa/Transforms/TosaValidation.cpp)
- [mlir/lib/Dialect/Tosa/Utils/ConversionUtils.cpp](mlir/lib/Dialect/Tosa/Utils/ConversionUtils.cpp)
- [mlir/lib/Dialect/Utils/StaticValueUtils.cpp](mlir/lib/Dialect/Utils/StaticValueUtils.cpp)
- [mlir/lib/Dialect/Vector/IR/VectorOps.cpp](mlir/lib/Dialect/Vector/IR/VectorOps.cpp)
- [mlir/lib/Dialect/Vector/Transforms/VectorUnroll.cpp](mlir/lib/Dialect/Vector/Transforms/VectorUnroll.cpp)
- [mlir/lib/Dialect/Vector/Utils/VectorUtils.cpp](mlir/lib/Dialect/Vector/Utils/VectorUtils.cpp)
- [mlir/lib/Dialect/X86/Transforms/AVXTranspose.cpp](mlir/lib/Dialect/X86/Transforms/AVXTranspose.cpp)
- [mlir/lib/IR/AsmPrinter.cpp](mlir/lib/IR/AsmPrinter.cpp)
- [mlir/lib/IR/BuiltinTypes.cpp](mlir/lib/IR/BuiltinTypes.cpp)
- [mlir/lib/IR/MLIRContext.cpp](mlir/lib/IR/MLIRContext.cpp)
- [mlir/lib/IR/OperationSupport.cpp](mlir/lib/IR/OperationSupport.cpp)
- [mlir/lib/IR/PatternMatch.cpp](mlir/lib/IR/PatternMatch.cpp)
- [mlir/lib/IR/Value.cpp](mlir/lib/IR/Value.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/CMakeLists.txt](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/CMakeLists.txt)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMIRToLLVMTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMIRToLLVMTranslation.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMToLLVMIRTranslation.cpp)
- [mlir/lib/Target/LLVMIR/ModuleImport.cpp](mlir/lib/Target/LLVMIR/ModuleImport.cpp)
- [mlir/lib/Target/LLVMIR/ModuleTranslation.cpp](mlir/lib/Target/LLVMIR/ModuleTranslation.cpp)
- [mlir/lib/Transforms/BubbleDownMemorySpaceCasts.cpp](mlir/lib/Transforms/BubbleDownMemorySpaceCasts.cpp)
- [mlir/lib/Transforms/Utils/DialectConversion.cpp](mlir/lib/Transforms/Utils/DialectConversion.cpp)
- [mlir/test/Conversion/AMDGPUToROCDL/gfx1250.mlir](mlir/test/Conversion/AMDGPUToROCDL/gfx1250.mlir)
- [mlir/test/Conversion/MemRefToSPIRV/memref-to-spirv.mlir](mlir/test/Conversion/MemRefToSPIRV/memref-to-spirv.mlir)
- [mlir/test/Conversion/NVGPUToNVVM/nvgpu-to-nvvm.mlir](mlir/test/Conversion/NVGPUToNVVM/nvgpu-to-nvvm.mlir)
- [mlir/test/Conversion/TosaToArith/tosa-to-arith-invalid.mlir](mlir/test/Conversion/TosaToArith/tosa-to-arith-invalid.mlir)
- [mlir/test/Conversion/TosaToArith/tosa-to-arith.mlir](mlir/test/Conversion/TosaToArith/tosa-to-arith.mlir)
- [mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-invalid.mlir](mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-invalid.mlir)
- [mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-named-invalid.mlir](mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-named-invalid.mlir)
- [mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-named.mlir](mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-named.mlir)
- [mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-pipeline.mlir](mlir/test/Conversion/TosaToLinalg/tosa-to-linalg-pipeline.mlir)
- [mlir/test/Conversion/TosaToLinalg/tosa-to-linalg.mlir](mlir/test/Conversion/TosaToLinalg/tosa-to-linalg.mlir)
- [mlir/test/Conversion/VectorToLLVM/use-vector-alignment.mlir](mlir/test/Conversion/VectorToLLVM/use-vector-alignment.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-reduction-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-reduction-to-llvm.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-to-llvm-interface.mlir](mlir/test/Conversion/VectorToLLVM/vector-to-llvm-interface.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-to-llvm.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-xfer-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-xfer-to-llvm.mlir)
- [mlir/test/Conversion/VectorToSCF/vector-to-scf.mlir](mlir/test/Conversion/VectorToSCF/vector-to-scf.mlir)
- [mlir/test/Dialect/Affine/unroll-jam.mlir](mlir/test/Dialect/Affine/unroll-jam.mlir)
- [mlir/test/Dialect/Arith/canonicalize.mlir](mlir/test/Dialect/Arith/canonicalize.mlir)
- [mlir/test/Dialect/Arith/floordivsi-speculatability.mlir](mlir/test/Dialect/Arith/floordivsi-speculatability.mlir)
- [mlir/test/Dialect/Arith/mulf-nsz-signed-zero.mlir](mlir/test/Dialect/Arith/mulf-nsz-signed-zero.mlir)
- [mlir/test/Dialect/ControlFlow/canonicalize.mlir](mlir/test/Dialect/ControlFlow/canonicalize.mlir)
- [mlir/test/Dialect/ControlFlow/invalid.mlir](mlir/test/Dialect/ControlFlow/invalid.mlir)
- [mlir/test/Dialect/ControlFlow/ops.mlir](mlir/test/Dialect/ControlFlow/ops.mlir)
- [mlir/test/Dialect/GPU/decompose-memrefs.mlir](mlir/test/Dialect/GPU/decompose-memrefs.mlir)
- [mlir/test/Dialect/LLVMIR/canonicalize.mlir](mlir/test/Dialect/LLVMIR/canonicalize.mlir)
- [mlir/test/Dialect/LLVMIR/invalid.mlir](mlir/test/Dialect/LLVMIR/invalid.mlir)
- [mlir/test/Dialect/LLVMIR/opaque-ptr.mlir](mlir/test/Dialect/LLVMIR/opaque-ptr.mlir)
- [mlir/test/Dialect/LLVMIR/roundtrip.mlir](mlir/test/Dialect/LLVMIR/roundtrip.mlir)
- [mlir/test/Dialect/LLVMIR/urem-srem-speculatability.mlir](mlir/test/Dialect/LLVMIR/urem-srem-speculatability.mlir)
- [mlir/test/Dialect/Linalg/canonicalize.mlir](mlir/test/Dialect/Linalg/canonicalize.mlir)
- [mlir/test/Dialect/Linalg/elementwise/roundtrip.mlir](mlir/test/Dialect/Linalg/elementwise/roundtrip.mlir)
- [mlir/test/Dialect/Linalg/transform-lower-pack.mlir](mlir/test/Dialect/Linalg/transform-lower-pack.mlir)
- [mlir/test/Dialect/Linalg/transform-op-pack.mlir](mlir/test/Dialect/Linalg/transform-op-pack.mlir)
- [mlir/test/Dialect/Linalg/transform-pack-greedily.mlir](mlir/test/Dialect/Linalg/transform-pack-greedily.mlir)
- [mlir/test/Dialect/Linalg/vectorization/contraction-interface.mlir](mlir/test/Dialect/Linalg/vectorization/contraction-interface.mlir)
- [mlir/test/Dialect/Linalg/vectorization/convolution-with-patterns.mlir](mlir/test/Dialect/Linalg/vectorization/convolution-with-patterns.mlir)
- [mlir/test/Dialect/Linalg/vectorization/insert-slice.mlir](mlir/test/Dialect/Linalg/vectorization/insert-slice.mlir)
- [mlir/test/Dialect/Linalg/vectorization/unsupported.mlir](mlir/test/Dialect/Linalg/vectorization/unsupported.mlir)
- [mlir/test/Dialect/MemRef/canonicalize.mlir](mlir/test/Dialect/MemRef/canonicalize.mlir)
- [mlir/test/Dialect/MemRef/elide-reinterpret-cast-load.mlir](mlir/test/Dialect/MemRef/elide-reinterpret-cast-load.mlir)
- [mlir/test/Dialect/MemRef/invalid.mlir](mlir/test/Dialect/MemRef/invalid.mlir)
- [mlir/test/Dialect/NVGPU/invalid.mlir](mlir/test/Dialect/NVGPU/invalid.mlir)
- [mlir/test/Dialect/SCF/canonicalize.mlir](mlir/test/Dialect/SCF/canonicalize.mlir)
- [mlir/test/Dialect/SCF/trip_count.mlir](mlir/test/Dialect/SCF/trip_count.mlir)
- [mlir/test/Dialect/Tensor/canonicalize.mlir](mlir/test/Dialect/Tensor/canonicalize.mlir)
- [mlir/test/Dialect/Tensor/invalid.mlir](mlir/test/Dialect/Tensor/invalid.mlir)
- [mlir/test/Dialect/Tensor/ops.mlir](mlir/test/Dialect/Tensor/ops.mlir)
- [mlir/test/Dialect/Tosa/canonicalize.mlir](mlir/test/Dialect/Tosa/canonicalize.mlir)
- [mlir/test/Dialect/Tosa/error_if_check.mlir](mlir/test/Dialect/Tosa/error_if_check.mlir)
- [mlir/test/Dialect/Tosa/invalid.mlir](mlir/test/Dialect/Tosa/invalid.mlir)
- [mlir/test/Dialect/Tosa/invalid_extension.mlir](mlir/test/Dialect/Tosa/invalid_extension.mlir)
- [mlir/test/Dialect/Tosa/level_check.mlir](mlir/test/Dialect/Tosa/level_check.mlir)
- [mlir/test/Dialect/Tosa/ops.mlir](mlir/test/Dialect/Tosa/ops.mlir)
- [mlir/test/Dialect/Tosa/profile_pro_int_unsupported.mlir](mlir/test/Dialect/Tosa/profile_pro_int_unsupported.mlir)
- [mlir/test/Dialect/Tosa/tosa-downgrade-1-1-to-1-0.mlir](mlir/test/Dialect/Tosa/tosa-downgrade-1-1-to-1-0.mlir)
- [mlir/test/Dialect/Tosa/tosa-infer-shapes.mlir](mlir/test/Dialect/Tosa/tosa-infer-shapes.mlir)
- [mlir/test/Dialect/Tosa/tosa-validation-version-1p0-invalid.mlir](mlir/test/Dialect/Tosa/tosa-validation-version-1p0-invalid.mlir)
- [mlir/test/Dialect/Tosa/tosa-validation-version-1p0-valid.mlir](mlir/test/Dialect/Tosa/tosa-validation-version-1p0-valid.mlir)
- [mlir/test/Dialect/Tosa/tosa-validation-version-1p1-pro-fp-valid.mlir](mlir/test/Dialect/Tosa/tosa-validation-version-1p1-pro-fp-valid.mlir)
- [mlir/test/Dialect/Tosa/tosa-validation-version-1p1-valid.mlir](mlir/test/Dialect/Tosa/tosa-validation-version-1p1-valid.mlir)
- [mlir/test/Dialect/Tosa/verifier.mlir](mlir/test/Dialect/Tosa/verifier.mlir)
- [mlir/test/Dialect/Vector/canonicalize.mlir](mlir/test/Dialect/Vector/canonicalize.mlir)
- [mlir/test/Dialect/Vector/invalid.mlir](mlir/test/Dialect/Vector/invalid.mlir)
- [mlir/test/Dialect/Vector/vector-contract-to-matrix-intrinsics-transforms.mlir](mlir/test/Dialect/Vector/vector-contract-to-matrix-intrinsics-transforms.mlir)
- [mlir/test/Dialect/Vector/vector-transfer-unroll.mlir](mlir/test/Dialect/Vector/vector-transfer-unroll.mlir)
- [mlir/test/Dialect/Vector/vector-transferop-opt.mlir](mlir/test/Dialect/Vector/vector-transferop-opt.mlir)
- [mlir/test/Dialect/Vector/vector-unroll-options.mlir](mlir/test/Dialect/Vector/vector-unroll-options.mlir)
- [mlir/test/Integration/Dialect/Linalg/CPU/vectorize-insert-slice-rank-reducing.mlir](mlir/test/Integration/Dialect/Linalg/CPU/vectorize-insert-slice-rank-reducing.mlir)
- [mlir/test/Integration/Dialect/Vector/CPU/reductions-masked-minmax-f32.mlir](mlir/test/Integration/Dialect/Vector/CPU/reductions-masked-minmax-f32.mlir)
- [mlir/test/Pass/ir-printing-always-use-aliases.mlir](mlir/test/Pass/ir-printing-always-use-aliases.mlir)
- [mlir/test/Target/LLVMIR/Import/fastmath.ll](mlir/test/Target/LLVMIR/Import/fastmath.ll)
- [mlir/test/Target/LLVMIR/Import/function-attributes.ll](mlir/test/Target/LLVMIR/Import/function-attributes.ll)
- [mlir/test/Target/LLVMIR/Import/instructions.ll](mlir/test/Target/LLVMIR/Import/instructions.ll)
- [mlir/test/Target/LLVMIR/Import/intrinsic.ll](mlir/test/Target/LLVMIR/Import/intrinsic.ll)
- [mlir/test/Target/LLVMIR/Import/masked-intrinsic-metadata.ll](mlir/test/Target/LLVMIR/Import/masked-intrinsic-metadata.ll)
- [mlir/test/Target/LLVMIR/llvmir-intrinsics.mlir](mlir/test/Target/LLVMIR/llvmir-intrinsics.mlir)
- [mlir/test/Target/LLVMIR/llvmir-invalid.mlir](mlir/test/Target/LLVMIR/llvmir-invalid.mlir)
- [mlir/test/Target/LLVMIR/llvmir.mlir](mlir/test/Target/LLVMIR/llvmir.mlir)
- [mlir/test/lib/Dialect/Linalg/TestLinalgElementwiseFusion.cpp](mlir/test/lib/Dialect/Linalg/TestLinalgElementwiseFusion.cpp)
- [mlir/test/mlir-tblgen/op-attribute.td](mlir/test/mlir-tblgen/op-attribute.td)
- [mlir/test/mlir-tblgen/op-decl-and-defs.td](mlir/test/mlir-tblgen/op-decl-and-defs.td)
- [mlir/test/mlir-tblgen/op-operand.td](mlir/test/mlir-tblgen/op-operand.td)
- [mlir/tools/mlir-tblgen/OpDefinitionsGen.cpp](mlir/tools/mlir-tblgen/OpDefinitionsGen.cpp)
- [mlir/tools/mlir-tblgen/OpFormatGen.h](mlir/tools/mlir-tblgen/OpFormatGen.h)
- [mlir/unittests/IR/PatternMatchTest.cpp](mlir/unittests/IR/PatternMatchTest.cpp)
- [mlir/unittests/Target/LLVM/CMakeLists.txt](mlir/unittests/Target/LLVM/CMakeLists.txt)
- [mlir/unittests/Target/LLVM/ImportGEPInRange.cpp](mlir/unittests/Target/LLVM/ImportGEPInRange.cpp)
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

This document details MLIR's modular dialect architecture, TableGen-based code generation (`mlir-tblgen`), the Bazel build overlay system, the C API layer, and Python bindings integrated via `nanobind`. It covers key upstream dialects (`Arith`, `Vector`, `Tensor`, `MemRef`, `SCF`, `TOSA`, `Linalg`, `OpenMP`, `OpenACC`, `LLVM`, `NVVM`, `ROCDL`, and `SPIR-V`), TOSA-to-Linalg conversion, LLVM IR import and translation (`ModuleImport` and `ModuleTranslation`), Arith dialect canonicalization, and the MLIR bytecode format.

---

## Overview and Dialect Architecture

MLIR (Multi-Level Intermediate Representation) utilizes a modular **dialect system** where operations, types, and attributes are organized into extensible namespaces. Each dialect is defined using TableGen (`.td` files) and compiled into C++ headers, C API bindings, and Python wrappers via `mlir-tblgen`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TdFiles["TableGen Files<br/>include/mlir/IR/"]
    end

    subgraph "CodeEntitySpace"
        TdLibrary["td_library<br/>utils/bazel/llvm-project-overlay/mlir/BUILD.bazel"]
        MLIRTblgen["mlir-tblgen<br/>utils/bazel/llvm-project-overlay/mlir/BUILD.bazel"]
        GenOps["gentbl_cc_library<br/>utils/bazel/llvm-project-overlay/mlir/BUILD.bazel"]
        ArithOps["ArithOps.cpp<br/>mlir/lib/Dialect/Arith/IR/ArithOps.cpp"]
        ModuleImport["ModuleImport.cpp<br/>mlir/lib/Target/LLVMIR/ModuleImport.cpp"]
        ModuleTranslation["ModuleTranslation.cpp<br/>mlir/lib/Target/LLVMIR/ModuleTranslation.cpp"]
    end

    TdFiles --> TdLibrary
    TdLibrary --> MLIRTblgen
    MLIRTblgen --> GenOps
    GenOps --> ArithOps
    ArithOps --> ModuleImport
    ModuleImport --> ModuleTranslation
```

**Diagram: Natural Language to Code Entity Mapping for MLIR Translation & Build Pipeline**

Sources: [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:98-115](), [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:1-40](), [mlir/lib/Target/LLVMIR/ModuleImport.cpp:1-30]()

---

## TableGen-Based Code Generation (`mlir-tblgen`)

Dialects, attributes, and types are defined declaratively in TableGen (`.td` files) and processed by `mlir-tblgen` to produce C++ boilerplate.

*   **Operations**: Defined via the `Op` class in TableGen, generating operation declarations (`-gen-op-decls`) and definitions (`-gen-op-defs`) [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:99-110]().
*   **Types and Attributes**: Defined using `TypeDef` and `AttrDef`, generating validation logic, storage classes, and builder methods.
*   **Interfaces**: Modular traits such as `OpAsmOpInterface`, `SymbolInterfaces`, and `RegionKindInterface` generate interface declarations and definition stubs [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:98-130]().
*   **Bytecode**: Dialects implement binary serialization via `-gen-bytecode` and `-bytecode-dialect` flags [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:187-194]().

Sources: [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:98-140]()

---

## Bazel Build Overlay System

The LLVM project maintains a hermetic Bazel build overlay in `utils/bazel/llvm-project-overlay/` to support fast, modular builds of LLVM, MLIR, and Clang.

### Build Rules and Overlays
*   `td_library`: Aggregates TableGen source files and exports them via the `TdInfo` provider [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:164-185]().
*   `gentbl_cc_library`: Wraps `mlir-tblgen` invocations to generate `.h.inc` and `.cpp.inc` files for consumption by C++ libraries [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:99-110]().
*   `mlir_c_api_cc_library`: Packages C API headers and shared library targets for cross-language integration [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:13-18]().

### Configurable Build Settings
Build configurations are managed via `bool_flag` and `config_setting` rules (e.g., enabling CUDA or expensive pattern checks) [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:44-62](). These configuration flags feed into `expand_template` rules that generate configuration headers such as `mlir-config.h` [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:64-82]().

Sources: [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-200]()

---

## Core and Specialized Dialects

MLIR includes a rich ecosystem of core and hardware-specific dialects:

| Dialect | Domain & Purpose | Key Implementation Files |
| :--- | :--- | :--- |
| **Arith** | Basic integer and floating-point arithmetic. | [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:1-40]() |
| **Vector** | SIMD vector operations and transfers. | [mlir/lib/Dialect/Vector/IR/VectorOps.cpp:1-40]() |
| **Tensor** | Value-semantics multi-dimensional arrays. | [mlir/lib/Dialect/Tensor/IR/TensorOps.cpp:1-40]() |
| **MemRef** | Mutable memory references and allocations. | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:164-185]() |
| **SCF** | Structured Control Flow (`for`, `if`, `while`). | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:164-185]() |
| **Linalg** | Structured operations on buffer/tensor domains. | [mlir/lib/Dialect/Linalg/Transforms/Vectorization.cpp:1-40]() |
| **TOSA** | Tensor Operations for SOTA AI accelerators. | [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp:1-35]() |
| **OpenMP / OpenACC** | Parallel programming models and directives. | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-50]() |
| **LLVM / NVVM / ROCDL** | Target-specific low-level IR and GPU intrinsics. | [mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td:1-30](), [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp:1-30]() |
| **SPIR-V** | Khronos SPIR-V cross-vendor shader representation. | [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:1-50]() |

Sources: [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:1-40](), [mlir/lib/Dialect/Vector/IR/VectorOps.cpp:1-40](), [mlir/lib/Dialect/Tensor/IR/TensorOps.cpp:1-40](), [mlir/lib/Dialect/Linalg/Transforms/Vectorization.cpp:1-40](), [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp:1-35](), [mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td:1-30](), [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp:1-30]()

---

## TOSA-to-Linalg Conversion

The TOSA dialect lowering system (`TosaToLinalg`) transforms high-level tensor operations into structured `linalg` operations combined with `arith`, `tensor`, and `scf` primitives. For instance, elementwise binary and unary operations are lowered by mapping TOSA operators to corresponding arithmetic or math operations inside linalg bodies [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp:96-123](). Floating-point NaN propagation modes are explicitly handled via conditional checks and select operations [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp:73-94]().

Sources: [mlir/lib/Conversion/TosaToLinalg/TosaToLinalg.cpp:1-125]()

---

## LLVM IR Import and Translation (`ModuleImport` and `ModuleTranslation`)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLVMSource["LLVM IR Module<br/>llvm::Module"]
        MLIRModule["MLIR ModuleOp<br/>LLVM Dialect"]
    end

    subgraph "CodeEntitySpace"
        ImportFunc["ModuleImport<br/>mlir/lib/Target/LLVMIR/ModuleImport.cpp"]
        TransFunc["ModuleTranslation<br/>mlir/lib/Target/LLVMIR/ModuleTranslation.cpp"]
    end

    LLVMSource --> ImportFunc
    ImportFunc --> MLIRModule
    MLIRModule --> TransFunc
    TransFunc --> LLVMSource
```

**Diagram: Bidirectional LLVM IR Translation Bridge**

*   `ModuleImport`: Converts `llvm::Instruction` nodes and metadata into `mlir::LLVM` dialect operations using instruction conversion interfaces.
*   `ModuleTranslation`: Translates MLIR LLVM dialect operations back into LLVM IR instructions, managing block mappings, intrinsic lowering, and target metadata [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp:1-45]().

Sources: [mlir/lib/Target/LLVMIR/ModuleImport.cpp:1-30](), [mlir/lib/Target/LLVMIR/ModuleTranslation.cpp:1-50](), [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp:1-45]()

---

## Arith Dialect Canonicalization and Bytecode Format

### Arith Dialect Canonicalization
The `Arith` dialect features extensive canonicalization patterns and constant folding. For instance, `invertPredicate` manages the inversion of integer comparison predicates (e.g., flipping `eq` to `ne`, or `slt` to `sge`) [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:131-155](). Floating-point rounding modes are mapped to underlying LLVM rounding structures via `convertArithRoundingModeToLLVMIR` [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:163-171]().

### MLIR Bytecode Format
MLIR provides a compact, forward-compatible binary bytecode format. Dialects define custom bytecode serialization routines using TableGen specifications (`BytecodeTdFiles`) which handle efficient encoding of attributes, types, and operation properties without requiring text parsing [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:187-194]().

Sources: [mlir/lib/Dialect/Arith/IR/ArithOps.cpp:131-171](), [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:187-194]()

---

## C API Layer and Python Bindings with Nanobind

### C API Layer
MLIR exposes a stable C API (`include/mlir-c/`) that isolates language bindings from internal C++ API changes. Core structures like `MlirContext`, `MlirOperation`, and `MlirType` are exposed through opaque pointers with reference counting. The Bazel build system includes a `filegroup` rule named `c_headers` to collect all C API headers [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:91-95]().

### Python Bindings with Nanobind
Python bindings are built on top of the C API using `nanobind`:
*   **Context Management**: `PyMlirContext` manages the lifecycle and threading state of the MLIR context.
*   **Attribute Builders**: Custom Python-to-MLIR attribute converters allow dynamic construction of attributes and types from Python native types.
*   **Extensibility**: Dialect-specific Python extensions (`mlir.dialects`) wrap generated ODS classes to provide idiomatic Python constructs.

Sources: [utils/bazel/llvm-project-overlay/mlir/BUILD.bazel:91-95]()

---

# Page: MLIR GPU and Accelerator Dialects

# MLIR GPU and Accelerator Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Basic/BuiltinsNVPTX.td](clang/include/clang/Basic/BuiltinsNVPTX.td)
- [clang/lib/CodeGen/CGBuiltin.h](clang/lib/CodeGen/CGBuiltin.h)
- [clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp](clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp)
- [clang/lib/CodeGen/TargetBuiltins/NVPTX.cpp](clang/lib/CodeGen/TargetBuiltins/NVPTX.cpp)
- [clang/lib/Headers/__clang_cuda_intrinsics.h](clang/lib/Headers/__clang_cuda_intrinsics.h)
- [clang/test/CodeGen/builtins-nvptx-sm_61.cu](clang/test/CodeGen/builtins-nvptx-sm_61.cu)
- [clang/test/CodeGen/builtins-nvptx.c](clang/test/CodeGen/builtins-nvptx.c)
- [clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp](clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp)
- [flang/docs/OpenMPSupport.md](flang/docs/OpenMPSupport.md)
- [flang/lib/Lower/OpenMP/ClauseProcessor.cpp](flang/lib/Lower/OpenMP/ClauseProcessor.cpp)
- [flang/lib/Lower/OpenMP/ClauseProcessor.h](flang/lib/Lower/OpenMP/ClauseProcessor.h)
- [flang/lib/Lower/OpenMP/OpenMP.cpp](flang/lib/Lower/OpenMP/OpenMP.cpp)
- [flang/lib/Lower/OpenMP/Utils.cpp](flang/lib/Lower/OpenMP/Utils.cpp)
- [flang/lib/Lower/OpenMP/Utils.h](flang/lib/Lower/OpenMP/Utils.h)
- [flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp](flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp)
- [flang/test/Integration/OpenMP/atomic-capture-release.f90](flang/test/Integration/OpenMP/atomic-capture-release.f90)
- [flang/test/Integration/OpenMP/privatization-barrier.f90](flang/test/Integration/OpenMP/privatization-barrier.f90)
- [flang/test/Lower/OpenMP/lastprivate-iv.f90](flang/test/Lower/OpenMP/lastprivate-iv.f90)
- [flang/test/Lower/OpenMP/linear-allocatable.f90](flang/test/Lower/OpenMP/linear-allocatable.f90)
- [flang/test/Lower/OpenMP/loop-pointer-variable.f90](flang/test/Lower/OpenMP/loop-pointer-variable.f90)
- [flang/test/Lower/OpenMP/simd-linear.f90](flang/test/Lower/OpenMP/simd-linear.f90)
- [flang/test/Lower/OpenMP/taskloop.f90](flang/test/Lower/OpenMP/taskloop.f90)
- [flang/test/Semantics/OpenMP/taskwait-nowait.f90](flang/test/Semantics/OpenMP/taskwait-nowait.f90)
- [flang/test/Transforms/licm-acc-atomic.fir](flang/test/Transforms/licm-acc-atomic.fir)
- [llvm/docs/NVPTXUsage.md](llvm/docs/NVPTXUsage.md)
- [llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h](llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h)
- [llvm/include/llvm/IR/IntrinsicsNVVM.td](llvm/include/llvm/IR/IntrinsicsNVVM.td)
- [llvm/include/llvm/Support/NVVMAttributes.h](llvm/include/llvm/Support/NVVMAttributes.h)
- [llvm/include/llvm/Transforms/Utils/CodeExtractor.h](llvm/include/llvm/Transforms/Utils/CodeExtractor.h)
- [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp](llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp)
- [llvm/lib/Target/NVPTX/MCTargetDesc/NVPTXInstPrinter.cpp](llvm/lib/Target/NVPTX/MCTargetDesc/NVPTXInstPrinter.cpp)
- [llvm/lib/Target/NVPTX/NVPTX.h](llvm/lib/Target/NVPTX/NVPTX.h)
- [llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp](llvm/lib/Target/NVPTX/NVPTXISelDAGToDAG.cpp)
- [llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp](llvm/lib/Target/NVPTX/NVPTXISelLowering.cpp)
- [llvm/lib/Target/NVPTX/NVPTXInstrInfo.td](llvm/lib/Target/NVPTX/NVPTXInstrInfo.td)
- [llvm/lib/Target/NVPTX/NVPTXIntrinsics.td](llvm/lib/Target/NVPTX/NVPTXIntrinsics.td)
- [llvm/lib/Target/NVPTX/NVPTXSubtarget.h](llvm/lib/Target/NVPTX/NVPTXSubtarget.h)
- [llvm/lib/Target/NVPTX/NVVMProperties.cpp](llvm/lib/Target/NVPTX/NVVMProperties.cpp)
- [llvm/lib/Target/NVPTX/NVVMProperties.h](llvm/lib/Target/NVPTX/NVVMProperties.h)
- [llvm/lib/Transforms/Utils/CodeExtractor.cpp](llvm/lib/Transforms/Utils/CodeExtractor.cpp)
- [llvm/test/CodeGen/NVPTX/alias.ll](llvm/test/CodeGen/NVPTX/alias.ll)
- [llvm/test/CodeGen/NVPTX/clmad.ll](llvm/test/CodeGen/NVPTX/clmad.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp16-pzo.ll](llvm/test/CodeGen/NVPTX/convert-fp16-pzo.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp4-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp4-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp6-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp6-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-fp8-scale.ll](llvm/test/CodeGen/NVPTX/convert-fp8-scale.ll)
- [llvm/test/CodeGen/NVPTX/convert-sm103a.ll](llvm/test/CodeGen/NVPTX/convert-sm103a.ll)
- [llvm/test/CodeGen/NVPTX/fmax3.ll](llvm/test/CodeGen/NVPTX/fmax3.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-add-f32x2-upconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-f32x2-sm-version.ll](llvm/test/CodeGen/NVPTX/mixed-precision-f32x2-sm-version.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-mul-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-downconvert.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert-invalid.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert-invalid.ll)
- [llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert.ll](llvm/test/CodeGen/NVPTX/mixed-precision-sub-f32x2-upconvert.ll)
- [llvm/test/CodeGen/NVPTX/prefetch-l1-32b.ll](llvm/test/CodeGen/NVPTX/prefetch-l1-32b.ll)
- [llvm/test/CodeGen/NVPTX/st_bulk.ll](llvm/test/CodeGen/NVPTX/st_bulk.ll)
- [llvm/test/CodeGen/NVPTX/st_bulk_i32.ll](llvm/test/CodeGen/NVPTX/st_bulk_i32.ll)
- [llvm/test/CodeGen/NVPTX/unpack-halves.ll](llvm/test/CodeGen/NVPTX/unpack-halves.ll)
- [llvm/test/CodeGen/NVPTX/volatile-local.ll](llvm/test/CodeGen/NVPTX/volatile-local.ll)
- [llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-i64-sm20.ll](llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-i64-sm20.ll)
- [llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-sub.ll](llvm/test/Transforms/AtomicExpand/NVPTX/atomicrmw-sub.ll)
- [llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp](llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp)
- [llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp](llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp)
- [mlir/include/mlir/Dialect/Arith/IR/ArithOps.td](mlir/include/mlir/Dialect/Arith/IR/ArithOps.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMEnums.td](mlir/include/mlir/Dialect/LLVMIR/LLVMEnums.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.h](mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.h)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.td](mlir/include/mlir/Dialect/LLVMIR/LLVMInterfaces.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMIntrinsicOps.td](mlir/include/mlir/Dialect/LLVMIR/LLVMIntrinsicOps.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMOpBase.td](mlir/include/mlir/Dialect/LLVMIR/LLVMOpBase.td)
- [mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td](mlir/include/mlir/Dialect/LLVMIR/LLVMOps.td)
- [mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td](mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td)
- [mlir/include/mlir/Dialect/Math/IR/MathOps.td](mlir/include/mlir/Dialect/Math/IR/MathOps.td)
- [mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td](mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td](mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td](mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td](mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td)
- [mlir/include/mlir/Dialect/Tosa/IR/TosaUtilOps.td](mlir/include/mlir/Dialect/Tosa/IR/TosaUtilOps.td)
- [mlir/include/mlir/Dialect/Vector/IR/VectorOps.td](mlir/include/mlir/Dialect/Vector/IR/VectorOps.td)
- [mlir/include/mlir/Interfaces/VectorInterfaces.td](mlir/include/mlir/Interfaces/VectorInterfaces.td)
- [mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp](mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp)
- [mlir/lib/Conversion/NVGPUToNVVM/NVGPUToNVVM.cpp](mlir/lib/Conversion/NVGPUToNVVM/NVGPUToNVVM.cpp)
- [mlir/lib/Conversion/VectorToLLVM/ConvertVectorToLLVM.cpp](mlir/lib/Conversion/VectorToLLVM/ConvertVectorToLLVM.cpp)
- [mlir/lib/Dialect/Arith/IR/ArithCanonicalization.td](mlir/lib/Dialect/Arith/IR/ArithCanonicalization.td)
- [mlir/lib/Dialect/Arith/IR/ArithOps.cpp](mlir/lib/Dialect/Arith/IR/ArithOps.cpp)
- [mlir/lib/Dialect/ArmNeon/Transforms/LowerContractToNeonPatterns.cpp](mlir/lib/Dialect/ArmNeon/Transforms/LowerContractToNeonPatterns.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/BasicPtxBuilderInterface.cpp](mlir/lib/Dialect/LLVMIR/IR/BasicPtxBuilderInterface.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp](mlir/lib/Dialect/LLVMIR/IR/LLVMDialect.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/LLVMInterfaces.cpp](mlir/lib/Dialect/LLVMIR/IR/LLVMInterfaces.cpp)
- [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp](mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp)
- [mlir/lib/Dialect/Math/IR/MathOps.cpp](mlir/lib/Dialect/Math/IR/MathOps.cpp)
- [mlir/lib/Dialect/NVGPU/IR/NVGPUDialect.cpp](mlir/lib/Dialect/NVGPU/IR/NVGPUDialect.cpp)
- [mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp](mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp)
- [mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp](mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp)
- [mlir/lib/Dialect/Vector/Transforms/VectorUnroll.cpp](mlir/lib/Dialect/Vector/Transforms/VectorUnroll.cpp)
- [mlir/lib/Dialect/X86/Transforms/AVXTranspose.cpp](mlir/lib/Dialect/X86/Transforms/AVXTranspose.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/CMakeLists.txt](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/CMakeLists.txt)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMIRToLLVMTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMIRToLLVMTranslation.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/LLVMIR/LLVMToLLVMIRTranslation.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/NVVM/NVVMToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/NVVM/NVVMToLLVMIRTranslation.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp)
- [mlir/lib/Target/LLVMIR/ModuleImport.cpp](mlir/lib/Target/LLVMIR/ModuleImport.cpp)
- [mlir/lib/Target/LLVMIR/ModuleTranslation.cpp](mlir/lib/Target/LLVMIR/ModuleTranslation.cpp)
- [mlir/test/Conversion/AMDGPUToROCDL/gfx1250.mlir](mlir/test/Conversion/AMDGPUToROCDL/gfx1250.mlir)
- [mlir/test/Conversion/NVGPUToNVVM/nvgpu-to-nvvm.mlir](mlir/test/Conversion/NVGPUToNVVM/nvgpu-to-nvvm.mlir)
- [mlir/test/Conversion/VectorToLLVM/use-vector-alignment.mlir](mlir/test/Conversion/VectorToLLVM/use-vector-alignment.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-reduction-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-reduction-to-llvm.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-to-llvm-interface.mlir](mlir/test/Conversion/VectorToLLVM/vector-to-llvm-interface.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-to-llvm.mlir)
- [mlir/test/Conversion/VectorToLLVM/vector-xfer-to-llvm.mlir](mlir/test/Conversion/VectorToLLVM/vector-xfer-to-llvm.mlir)
- [mlir/test/Dialect/Arith/canonicalize.mlir](mlir/test/Dialect/Arith/canonicalize.mlir)
- [mlir/test/Dialect/Arith/floordivsi-speculatability.mlir](mlir/test/Dialect/Arith/floordivsi-speculatability.mlir)
- [mlir/test/Dialect/Arith/mulf-nsz-signed-zero.mlir](mlir/test/Dialect/Arith/mulf-nsz-signed-zero.mlir)
- [mlir/test/Dialect/LLVMIR/canonicalize.mlir](mlir/test/Dialect/LLVMIR/canonicalize.mlir)
- [mlir/test/Dialect/LLVMIR/invalid.mlir](mlir/test/Dialect/LLVMIR/invalid.mlir)
- [mlir/test/Dialect/LLVMIR/nvvm.mlir](mlir/test/Dialect/LLVMIR/nvvm.mlir)
- [mlir/test/Dialect/LLVMIR/nvvm/invalid-convert-stochastic-rounding.mlir](mlir/test/Dialect/LLVMIR/nvvm/invalid-convert-stochastic-rounding.mlir)
- [mlir/test/Dialect/LLVMIR/nvvm_check_target_sm.mlir](mlir/test/Dialect/LLVMIR/nvvm_check_target_sm.mlir)
- [mlir/test/Dialect/LLVMIR/opaque-ptr.mlir](mlir/test/Dialect/LLVMIR/opaque-ptr.mlir)
- [mlir/test/Dialect/LLVMIR/roundtrip.mlir](mlir/test/Dialect/LLVMIR/roundtrip.mlir)
- [mlir/test/Dialect/LLVMIR/urem-srem-speculatability.mlir](mlir/test/Dialect/LLVMIR/urem-srem-speculatability.mlir)
- [mlir/test/Dialect/NVGPU/invalid.mlir](mlir/test/Dialect/NVGPU/invalid.mlir)
- [mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir](mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir)
- [mlir/test/Dialect/OpenACC/ops.mlir](mlir/test/Dialect/OpenACC/ops.mlir)
- [mlir/test/Dialect/OpenACC/side-effects.mlir](mlir/test/Dialect/OpenACC/side-effects.mlir)
- [mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir](mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects-critical.mlir](mlir/test/Dialect/OpenMP/memory-effects-critical.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects.mlir](mlir/test/Dialect/OpenMP/memory-effects.mlir)
- [mlir/test/Dialect/OpenMP/ops.mlir](mlir/test/Dialect/OpenMP/ops.mlir)
- [mlir/test/Dialect/Vector/vector-contract-to-matrix-intrinsics-transforms.mlir](mlir/test/Dialect/Vector/vector-contract-to-matrix-intrinsics-transforms.mlir)
- [mlir/test/Dialect/Vector/vector-transfer-unroll.mlir](mlir/test/Dialect/Vector/vector-transfer-unroll.mlir)
- [mlir/test/Dialect/Vector/vector-unroll-options.mlir](mlir/test/Dialect/Vector/vector-unroll-options.mlir)
- [mlir/test/Integration/Dialect/Vector/CPU/reductions-masked-minmax-f32.mlir](mlir/test/Integration/Dialect/Vector/CPU/reductions-masked-minmax-f32.mlir)
- [mlir/test/Target/LLVMIR/Import/fastmath.ll](mlir/test/Target/LLVMIR/Import/fastmath.ll)
- [mlir/test/Target/LLVMIR/Import/function-attributes.ll](mlir/test/Target/LLVMIR/Import/function-attributes.ll)
- [mlir/test/Target/LLVMIR/Import/instructions.ll](mlir/test/Target/LLVMIR/Import/instructions.ll)
- [mlir/test/Target/LLVMIR/Import/intrinsic.ll](mlir/test/Target/LLVMIR/Import/intrinsic.ll)
- [mlir/test/Target/LLVMIR/Import/masked-intrinsic-metadata.ll](mlir/test/Target/LLVMIR/Import/masked-intrinsic-metadata.ll)
- [mlir/test/Target/LLVMIR/llvmir-intrinsics.mlir](mlir/test/Target/LLVMIR/llvmir-intrinsics.mlir)
- [mlir/test/Target/LLVMIR/llvmir-invalid.mlir](mlir/test/Target/LLVMIR/llvmir-invalid.mlir)
- [mlir/test/Target/LLVMIR/llvmir.mlir](mlir/test/Target/LLVMIR/llvmir.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp16x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp16x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp4x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp4x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp4x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp4x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp6x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp6x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp6x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp6x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp8x2.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp8x2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/convert_fp8x2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/convert_fp8x2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/ex2_invalid.mlir](mlir/test/Target/LLVMIR/nvvm/ex2_invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-compress-invalid.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-compress-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-compress-sp2to4.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-compress-sp2to4.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-invalid.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to16.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to16.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to2.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to2.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to4.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to4.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to8.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp1to8.mlir)
- [mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp2to16.mlir](mlir/test/Target/LLVMIR/nvvm/sparse-decompress-sp2to16.mlir)
- [mlir/test/Target/LLVMIR/nvvm/transcendentals.mlir](mlir/test/Target/LLVMIR/nvvm/transcendentals.mlir)
- [mlir/test/Target/LLVMIR/nvvmir-invalid.mlir](mlir/test/Target/LLVMIR/nvvmir-invalid.mlir)
- [mlir/test/Target/LLVMIR/nvvmir.mlir](mlir/test/Target/LLVMIR/nvvmir.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-wsloop.mlir](mlir/test/Target/LLVMIR/omptarget-wsloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-dispatch.mlir](mlir/test/Target/LLVMIR/openmp-dispatch.mlir)
- [mlir/test/Target/LLVMIR/openmp-iterator.mlir](mlir/test/Target/LLVMIR/openmp-iterator.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir](mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm.mlir](mlir/test/Target/LLVMIR/openmp-llvm.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-charbox.mlir](mlir/test/Target/LLVMIR/openmp-task-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-privatization.mlir](mlir/test/Target/LLVMIR/openmp-task-privatization.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop.mlir](mlir/test/Target/LLVMIR/openmp-taskloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir](mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir)
- [mlir/test/Target/LLVMIR/openmp-todo.mlir](mlir/test/Target/LLVMIR/openmp-todo.mlir)
- [mlir/test/lib/IR/TestSideEffects.cpp](mlir/test/lib/IR/TestSideEffects.cpp)
- [mlir/unittests/Target/LLVM/CMakeLists.txt](mlir/unittests/Target/LLVM/CMakeLists.txt)
- [mlir/unittests/Target/LLVM/ImportGEPInRange.cpp](mlir/unittests/Target/LLVM/ImportGEPInRange.cpp)

</details>



This document details MLIR's GPU-oriented and accelerator-specific dialects and transformation passes, focusing on three primary domains: the OpenACC dialect with its compute-graph lowering pipeline to GPU runtimes, the NVVM and ROCDL target-specific lowerings, and the Intel XeGPU dialect for workgroup, subgroup, and lane distribution on Intel architectures.

---

## 1. OpenACC Compute-Graph Lowering and Transformations

The OpenACC dialect provides high-level representations for directives, data clauses, and parallel loops. Lowering OpenACC constructs to target-specific hardware (such as NVIDIA or AMD GPUs) requires a multi-stage compilation pipeline that decomposes compute constructs, materializes data privatization recipes, handles reductions, and maps parallelism to GPU blocks and threads.

### The OpenACC Lowering Pipeline

The pipeline starts with high-level OpenACC constructs (`acc.parallel`, `acc.serial`, `acc.kernels`) enclosing `acc.loop` operations, and transforms them into structured compute regions (`acc.compute_region`) before final emission to the `gpu` dialect.

```mermaid
graph TD
    HighLevelOpenACC["OpenACC AST / Directives"] --> ComputeLowering["ACCComputeLowering.cpp"]
    ComputeLowering --> ComputeRegion["acc.compute_region"]
    ComputeRegion --> RecipeMat["ACCRecipeMaterialization.cpp"]
    RecipeMat --> CGToGPU["ACCCGToGPU.cpp"]
    CGToGPU --> GPUDialect["gpu.launch & gpu.func"]
    
    subclass CodeEntitySpace
        style ComputeLowering fill:#none
        style RecipeMat fill:#none
        style CGToGPU fill:#none
    end
```
*Diagram 1: OpenACC lowering pipeline bridging high-level directives to GPU operations via explicit transformation passes (`mlir/lib/Dialect/OpenACC/Transforms/ACCComputeLowering.cpp]`, `mlir/lib/Dialect/OpenACC/Transforms/ACCRecipeMaterialization.cpp]`, `mlir/lib/Dialect/OpenACC/Transforms/ACCCGToGPU.cpp]`).*

Sources: `mlir/lib/Dialect/OpenACC/Transforms/ACCComputeLowering.cpp](), `mlir/lib/Dialect/OpenACC/Transforms/ACCRecipeMaterialization.cpp](), `mlir/lib/Dialect/OpenACC/Transforms/ACCCGToGPU.cpp]()

### Key Classes and Lowering Passes

- **`ACCComputeLowering`**: Decomposes high-level OpenACC compute constructs and loops into normalized loop nests and structured compute environments (`mlir/lib/Dialect/OpenACC/Transforms/ACCComputeLowering.cpp]`).
- **`ACCRecipeMaterialization`**: Handles initialization, copying, and destruction of variables specified via OpenACC data clauses (`acc.private`, `acc.firstprivate`, `acc.reduction`). It clones recipe regions into the target construct and binds the materialized SSA values [mlir/lib/Dialect/OpenACC/Transforms/ACCRecipeMaterialization.cpp:1-172]().
- **`ACCCGToGPU`**: The final lowering pass that converts `acc.compute_region` operations into `gpu.launch` constructs for host-side kernels, or lowers them in-place when operating inside specialized `gpu.func` routines [mlir/lib/Dialect/OpenACC/Transforms/ACCCGToGPU.cpp:1-88](). It maps `scf.parallel` loops tagged with `acc.par_dims` to GPU block and thread indices.
- **`OpenACCUtilsCG`**: Provides utility functions such as `buildComputeRegion` and `getDataLayout` to manage operand segments, argument mapping, and symbol association during code generation [mlir/lib/Dialect/OpenACC/Utils/OpenACCUtilsCG.cpp:69-140]().

The OpenMP dialect in MLIR also supports GPU offloading, with its lowering to LLVM IR handled by `OpenMPToLLVMIRTranslation.cpp` [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:1-15](). This translation leverages the `llvm::OpenMPIRBuilder` [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:31]() to generate LLVM IR for OpenMP constructs. The `OpenMPIRBuilder` [llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h:14](), defined in `llvm/Frontend/OpenMP/OMPIRBuilder.h`, provides a convenient way to create LLVM instructions for OpenMP directives. It uses an `OpenMPIRBuilderConfig` [llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h:103]() to configure code generation for host or device, and for specific GPU targets like AMDGPU or NVPTX. The `OMPIRBuilder` also handles various OpenMP clauses, including `linear` clauses, which require setup, initialization, update, and finalization at different basic blocks in the IR [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:144-156]().

```mermaid
graph TD
    MLIR_OpenMP_Dialect["MLIR OpenMP Dialect"] --> OpenMPToLLVMIRTranslation["OpenMPToLLVMIRTranslation.cpp"]
    OpenMPToLLVMIRTranslation --> LLVM_OpenMPIRBuilder["llvm::OpenMPIRBuilder"]
    LLVM_OpenMPIRBuilder --> LLVM_IR["LLVM IR"]

    subgraph OpenMPIRBuilder Components
        LLVM_OpenMPIRBuilder -- "Configures" --> OpenMPIRBuilderConfig["OpenMPIRBuilderConfig"]
        LLVM_OpenMPIRBuilder -- "Handles" --> LinearClauseProcessor["LinearClauseProcessor"]
    end

    subclass CodeEntitySpace
        style OpenMPToLLVMIRTranslation fill:#none
        style LLVM_OpenMPIRBuilder fill:#none
        style OpenMPIRBuilderConfig fill:#none
        style LinearClauseProcessor fill:#none
    end
```
*Diagram 2: MLIR OpenMP dialect lowering to LLVM IR using `llvm::OpenMPIRBuilder` (`mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp]`, `llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h]`).*

Sources: `mlir/lib/Dialect/OpenACC/Transforms/ACCCGToGPU.cpp](), `mlir/lib/Dialect/OpenACC/Transforms/ACCRecipeMaterialization.cpp](), `mlir/lib/Dialect/OpenACC/Utils/OpenACCUtilsCG.cpp](), `mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp](), `llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h](), `llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp](), `llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp](), `flang/lib/Lower/OpenMP/OpenMP.cpp]()

---

## 2. NVVM and ROCDL Dialects

The `nvvm` and `rocdl` dialects serve as low-level abstractions mirroring the target-specific intrinsic spaces of NVIDIA PTX/CUDA and AMD ROCm/ROCDL respectively. They sit directly above LLVM IR translation and interface with MLIR's `gpu` dialect through dedicated conversion passes.

### NVVM Dialect Architecture

The NVVM dialect (`mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td`) provides operations corresponding to NVVM intrinsics such as cooperative groups, TMA (Tensor Memory Accelerator) operations, and warp-level primitives. The lowering of these operations to LLVM IR is managed through `ModuleTranslation` integration (`mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp`) [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp:1-53]().

- **Memory Spaces and Address Casting**: NVVM operations validate pointer address spaces against explicit memory space enums (`NVVMMemorySpace::Generic`, `NVVMMemorySpace::Shared`, `NVVMMemorySpace::SharedCluster`) [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp:61-84]().
- **TMA and Cooperative Group Verifiers**: Operations like `CpAsyncBulkTensorSharedCTAToGlobalOp` and `CpAsyncBulkTensorReduceOp` enforce dimension constraints (1 to 5 dimensions) and im2col layout rules during graph construction [mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp:137-159]().

### ROCDL Dialect Integration

Similarly, the ROCDL dialect provides target primitives for AMD GCN architectures. Operations from higher-level dialects (like `amdgpu` or `vector`) are converted to `rocdl` through conversion passes such as `AMDGPUToROCDL` [mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp:1-50](), mapping matrix-multiply accumulate (`wmma`) operations and buffer instructions directly to ROCDL intrinsics before LLVM translation.

Sources: `mlir/include/mlir/Dialect/LLVMIR/NVVMOps.td](), `mlir/lib/Dialect/LLVMIR/IR/NVVMDialect.cpp](), `mlir/lib/Conversion/AMDGPUToROCDL/AMDGPUToROCDL.cpp]()

---

## 3. Intel XeGPU Dialect and Layout Distribution

The XeGPU dialect targets Intel GPU architectures, providing primitives for low-level hardware operations like `xegpu.create_nd_tdesc`, `xegpu.load_nd`, `xegpu.store_nd`, and `xegpu.dpas` (Deep Learning Primitive Architecture matrix multiply-accumulate). Managing data distribution across workgroups, subgroups, and individual SIMD lanes requires explicit layout tracking and conflict resolution.

### Layout Propagation Dataflow

Layout propagation uses a backward dataflow analysis framework (`LayoutInfo`) to assign and enforce distribution layouts (`xegpu::DistributeLayoutAttr`) across dependent values, starting from anchor operations like `xegpu.dpas` or `xegpu.store_nd`.

```mermaid
graph TD
    AnchorOp["AnchorOp_xegpu_dpas_or_store"] -->|Demand Layout| LayoutInfoEval["LayoutInfo::meet"]
    LayoutInfoEval -->|Backward Propagation| PropagateOperands["propagateResultsToRegularOperands"]
    PropagateOperands -->|Update TensorDesc Type| TensorDescLayout["setTensorDescLayout"]
    TensorDescLayout --> LoadOp["xegpu.load_nd"]
    
    subclass CodeEntitySpace
        style LayoutInfoEval fill:#none
        style PropagateOperands fill:#none
        style TensorDescLayout fill:#none
    end
```
*Diagram 3: Backward dataflow propagation of layout attributes in `XeGPUPropagateLayout.cpp` and `XeGPULayoutImpl.cpp` (`mlir/lib/Dialect/XeGPU/Transforms/XeGPUPropagateLayout.cpp]`, `mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp]`).*

Sources: `mlir/lib/Dialect/XeGPU/Transforms/XeGPUPropagateLayout.cpp](), `mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp]()

### Core Implementation Modules

- **`XeGPUPropagateLayout`**: Implements sparse dataflow analysis (`LayoutInfo`) to compute and propagate layout attributes backward through the use-def chains. The `LayoutInfo::meet` function handles conflicting layout demands by prioritizing consumer operations nearest to the producer in program order [mlir/lib/Dialect/XeGPU/Transforms/XeGPUPropagateLayout.cpp:96-180]().
- **`XeGPULayoutImpl`**: Provides helper routines to strip or update subgroup layout (`dropSgLayoutAndDataOnAttrs`), instance data (`dropInstDataOnAttrs`), and check for rematerializability (`isTriviallyRematerializable`) [mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp:37-183](). The `setTensorDescLayout` function updates the type of a `TensorDesc` value to include a given layout if one is not already present [mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp:82-90](). The `walkRegionBackward` function performs a reverse topological order traversal of blocks within a region, ensuring that use blocks are visited before def blocks for backward layout propagation [mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp:95-120]().
- **`XeGPUWgToSgDistribute`**: This pass distributes workgroup-level operations to subgroup operations. It is responsible for coordinating tile sizes and thread indexing for efficient execution on Intel GPUs.
- **`XeGPUSgToLaneDistribute`**: This pass distributes subgroup-level operations to lane-level operations. For example, `xegpu.create_nd_tdesc` operations have their layout attribute dropped from the tensor descriptor type [mlir/lib/Dialect/XeGPU/Transforms/XeGPUSgToLaneDistribute.cpp:123-141](), and `xegpu.load_nd` operations are transformed to produce a 1D vector result, with a `vector.shape_cast` added to restore the original rank [mlir/lib/Dialect/XeGPU/Transforms/XeGPUSgToLaneDistribute.cpp:147-159](). This pass also handles `vector.MultiDimReductionOp` operations, checking if they are valid for subgroup reduction and if the reduction is lane-local [mlir/lib/Dialect/XeGPU/Transforms/XeGPUSgToLaneDistribute.cpp:67-105]().
- **Blocking and Layout-Conflict Resolution**: Subsystems responsible for tiling matrix operations (`XeGPUBlocking.cpp`), unrolling loops (`XeGPUUnroll.cpp`), and lowering subgroup operations to lane primitives (`XeGPUSgToLaneDistribute.cpp`).

Sources: `mlir/lib/Dialect/XeGPU/Transforms/XeGPULayoutImpl.cpp](), `mlir/lib/Dialect/XeGPU/Transforms/XeGPUPropagateLayout.cpp](), `mlir/lib/Dialect/XeGPU/Transforms/XeGPUSgToLaneDistribute.cpp](), `mlir/lib/Dialect/XeGPU/Transforms/XeGPUWgToSgDistribute.cpp]()

---

# Page: LLVM libc Math Library

# LLVM libc Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libc/config/baremetal/aarch64/entrypoints.txt](libc/config/baremetal/aarch64/entrypoints.txt)
- [libc/config/baremetal/arm/entrypoints.txt](libc/config/baremetal/arm/entrypoints.txt)
- [libc/config/baremetal/riscv/entrypoints.txt](libc/config/baremetal/riscv/entrypoints.txt)
- [libc/config/darwin/aarch64/entrypoints.txt](libc/config/darwin/aarch64/entrypoints.txt)
- [libc/config/gpu/amdgpu/entrypoints.txt](libc/config/gpu/amdgpu/entrypoints.txt)
- [libc/config/gpu/nvptx/entrypoints.txt](libc/config/gpu/nvptx/entrypoints.txt)
- [libc/config/linux/aarch64/entrypoints.txt](libc/config/linux/aarch64/entrypoints.txt)
- [libc/config/linux/arm/entrypoints.txt](libc/config/linux/arm/entrypoints.txt)
- [libc/config/linux/i386/entrypoints.txt](libc/config/linux/i386/entrypoints.txt)
- [libc/config/linux/riscv/entrypoints.txt](libc/config/linux/riscv/entrypoints.txt)
- [libc/config/linux/x86_64/entrypoints.txt](libc/config/linux/x86_64/entrypoints.txt)
- [libc/config/windows/entrypoints.txt](libc/config/windows/entrypoints.txt)
- [libc/include/grp.yaml](libc/include/grp.yaml)
- [libc/include/llvm-libc-macros/linux/sys-wait-macros.h](libc/include/llvm-libc-macros/linux/sys-wait-macros.h)
- [libc/include/llvm-libc-macros/linux/unistd-macros.h](libc/include/llvm-libc-macros/linux/unistd-macros.h)
- [libc/include/unistd.yaml](libc/include/unistd.yaml)
- [libc/src/__support/CPP/CMakeLists.txt](libc/src/__support/CPP/CMakeLists.txt)
- [libc/src/__support/CPP/bitset.h](libc/src/__support/CPP/bitset.h)
- [libc/src/__support/CPP/functional.h](libc/src/__support/CPP/functional.h)
- [libc/src/__support/CPP/type_traits.h](libc/src/__support/CPP/type_traits.h)
- [libc/src/__support/CPP/unique_ptr.h](libc/src/__support/CPP/unique_ptr.h)
- [libc/src/__support/FPUtil/PolyEval.h](libc/src/__support/FPUtil/PolyEval.h)
- [libc/src/__support/FPUtil/fp_bitwise.h](libc/src/__support/FPUtil/fp_bitwise.h)
- [libc/src/__support/FPUtil/multiply_add.h](libc/src/__support/FPUtil/multiply_add.h)
- [libc/src/__support/OSUtil/linux/shell_fork.h](libc/src/__support/OSUtil/linux/shell_fork.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/CMakeLists.txt](libc/src/__support/OSUtil/linux/syscall_wrappers/CMakeLists.txt)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_create.h](libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_create.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_pwait.h](libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_pwait.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_pwait2.h](libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_pwait2.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_wait.h](libc/src/__support/OSUtil/linux/syscall_wrappers/epoll_wait.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/sched_get_priority_max.h](libc/src/__support/OSUtil/linux/syscall_wrappers/sched_get_priority_max.h)
- [libc/src/__support/OSUtil/linux/syscall_wrappers/sched_get_priority_min.h](libc/src/__support/OSUtil/linux/syscall_wrappers/sched_get_priority_min.h)
- [libc/src/__support/macros/attributes.h](libc/src/__support/macros/attributes.h)
- [libc/src/__support/macros/optimization.h](libc/src/__support/macros/optimization.h)
- [libc/src/__support/math/CMakeLists.txt](libc/src/__support/math/CMakeLists.txt)
- [libc/src/__support/math/exp.h](libc/src/__support/math/exp.h)
- [libc/src/__support/math/exp2.h](libc/src/__support/math/exp2.h)
- [libc/src/__support/math/exp2_accurate_128.h](libc/src/__support/math/exp2_accurate_128.h)
- [libc/src/__support/math/exp2_double_eval.h](libc/src/__support/math/exp2_double_eval.h)
- [libc/src/__support/math/exp_double_eval.h](libc/src/__support/math/exp_double_eval.h)
- [libc/src/__support/math/exp_double_utils.h](libc/src/__support/math/exp_double_utils.h)
- [libc/src/__support/math/exp_utils.h](libc/src/__support/math/exp_utils.h)
- [libc/src/__support/pwd/flat_file_db.h](libc/src/__support/pwd/flat_file_db.h)
- [libc/src/__support/regex/CMakeLists.txt](libc/src/__support/regex/CMakeLists.txt)
- [libc/src/__support/regex/regex_ast.h](libc/src/__support/regex/regex_ast.h)
- [libc/src/__support/regex/regex_charclass.h](libc/src/__support/regex/regex_charclass.h)
- [libc/src/__support/regex/regex_expr_pool.cpp](libc/src/__support/regex/regex_expr_pool.cpp)
- [libc/src/__support/regex/regex_expr_pool.h](libc/src/__support/regex/regex_expr_pool.h)
- [libc/src/__support/regex/regex_matcher.cpp](libc/src/__support/regex/regex_matcher.cpp)
- [libc/src/__support/regex/regex_matcher.h](libc/src/__support/regex/regex_matcher.h)
- [libc/src/__support/regex/regex_parser.cpp](libc/src/__support/regex/regex_parser.cpp)
- [libc/src/__support/regex/regex_parser.h](libc/src/__support/regex/regex_parser.h)
- [libc/src/grp/CMakeLists.txt](libc/src/grp/CMakeLists.txt)
- [libc/src/grp/grp_utils.cpp](libc/src/grp/grp_utils.cpp)
- [libc/src/grp/grp_utils.h](libc/src/grp/grp_utils.h)
- [libc/src/grp/initgroups.cpp](libc/src/grp/initgroups.cpp)
- [libc/src/grp/setgroups.cpp](libc/src/grp/setgroups.cpp)
- [libc/src/mathvec/aarch64/expf.cpp](libc/src/mathvec/aarch64/expf.cpp)
- [libc/src/mathvec/acosf.h](libc/src/mathvec/acosf.h)
- [libc/src/mathvec/acoshf.h](libc/src/mathvec/acoshf.h)
- [libc/src/mathvec/acospif.h](libc/src/mathvec/acospif.h)
- [libc/src/mathvec/asinf.h](libc/src/mathvec/asinf.h)
- [libc/src/mathvec/asinhf.h](libc/src/mathvec/asinhf.h)
- [libc/src/mathvec/asinpif.h](libc/src/mathvec/asinpif.h)
- [libc/src/mathvec/atanf.h](libc/src/mathvec/atanf.h)
- [libc/src/mathvec/atanhf.h](libc/src/mathvec/atanhf.h)
- [libc/src/mathvec/cbrtf.h](libc/src/mathvec/cbrtf.h)
- [libc/src/regex/CMakeLists.txt](libc/src/regex/CMakeLists.txt)
- [libc/src/regex/regcomp.cpp](libc/src/regex/regcomp.cpp)
- [libc/src/regex/regexec.cpp](libc/src/regex/regexec.cpp)
- [libc/src/sched/linux/CMakeLists.txt](libc/src/sched/linux/CMakeLists.txt)
- [libc/src/sched/linux/getcpu.cpp](libc/src/sched/linux/getcpu.cpp)
- [libc/src/sched/linux/sched_get_priority_max.cpp](libc/src/sched/linux/sched_get_priority_max.cpp)
- [libc/src/sched/linux/sched_get_priority_min.cpp](libc/src/sched/linux/sched_get_priority_min.cpp)
- [libc/src/sched/linux/sched_getparam.cpp](libc/src/sched/linux/sched_getparam.cpp)
- [libc/src/sched/linux/sched_getscheduler.cpp](libc/src/sched/linux/sched_getscheduler.cpp)
- [libc/src/sched/linux/sched_setscheduler.cpp](libc/src/sched/linux/sched_setscheduler.cpp)
- [libc/src/sys/epoll/linux/CMakeLists.txt](libc/src/sys/epoll/linux/CMakeLists.txt)
- [libc/src/sys/epoll/linux/epoll_create.cpp](libc/src/sys/epoll/linux/epoll_create.cpp)
- [libc/src/sys/epoll/linux/epoll_pwait.cpp](libc/src/sys/epoll/linux/epoll_pwait.cpp)
- [libc/src/sys/epoll/linux/epoll_pwait2.cpp](libc/src/sys/epoll/linux/epoll_pwait2.cpp)
- [libc/src/sys/epoll/linux/epoll_wait.cpp](libc/src/sys/epoll/linux/epoll_wait.cpp)
- [libc/src/unistd/CMakeLists.txt](libc/src/unistd/CMakeLists.txt)
- [libc/src/unistd/execl.h](libc/src/unistd/execl.h)
- [libc/src/unistd/execlp.h](libc/src/unistd/execlp.h)
- [libc/src/unistd/execvpe.h](libc/src/unistd/execvpe.h)
- [libc/src/unistd/linux/CMakeLists.txt](libc/src/unistd/linux/CMakeLists.txt)
- [libc/src/unistd/linux/exec_utils.h](libc/src/unistd/linux/exec_utils.h)
- [libc/src/unistd/linux/execl.cpp](libc/src/unistd/linux/execl.cpp)
- [libc/src/unistd/linux/execle.cpp](libc/src/unistd/linux/execle.cpp)
- [libc/src/unistd/linux/execlp.cpp](libc/src/unistd/linux/execlp.cpp)
- [libc/src/unistd/linux/execvp.cpp](libc/src/unistd/linux/execvp.cpp)
- [libc/src/unistd/linux/execvpe.cpp](libc/src/unistd/linux/execvpe.cpp)
- [libc/src/unistd/linux/setgid.cpp](libc/src/unistd/linux/setgid.cpp)
- [libc/src/unistd/linux/setregid.cpp](libc/src/unistd/linux/setregid.cpp)
- [libc/src/unistd/linux/setreuid.cpp](libc/src/unistd/linux/setreuid.cpp)
- [libc/src/unistd/linux/sysconf.cpp](libc/src/unistd/linux/sysconf.cpp)
- [libc/test/UnitTest/ExecuteFunction.h](libc/test/UnitTest/ExecuteFunction.h)
- [libc/test/UnitTest/ExecuteFunctionUnix.cpp](libc/test/UnitTest/ExecuteFunctionUnix.cpp)
- [libc/test/UnitTest/FPExceptMatcher.cpp](libc/test/UnitTest/FPExceptMatcher.cpp)
- [libc/test/UnitTest/FPExceptMatcher.h](libc/test/UnitTest/FPExceptMatcher.h)
- [libc/test/UnitTest/LibcDeathTestExecutors.cpp](libc/test/UnitTest/LibcDeathTestExecutors.cpp)
- [libc/test/UnitTest/LibcTest.h](libc/test/UnitTest/LibcTest.h)
- [libc/test/integration/src/unistd/CMakeLists.txt](libc/test/integration/src/unistd/CMakeLists.txt)
- [libc/test/integration/src/unistd/execl_test.cpp](libc/test/integration/src/unistd/execl_test.cpp)
- [libc/test/integration/src/unistd/execlp_test.cpp](libc/test/integration/src/unistd/execlp_test.cpp)
- [libc/test/integration/src/unistd/wait_status_test.cpp](libc/test/integration/src/unistd/wait_status_test.cpp)
- [libc/test/shared/CMakeLists.txt](libc/test/shared/CMakeLists.txt)
- [libc/test/shared/shared_math_test.cpp](libc/test/shared/shared_math_test.cpp)
- [libc/test/src/__support/CPP/CMakeLists.txt](libc/test/src/__support/CPP/CMakeLists.txt)
- [libc/test/src/__support/CPP/bitset_test.cpp](libc/test/src/__support/CPP/bitset_test.cpp)
- [libc/test/src/__support/CPP/unique_ptr_test.cpp](libc/test/src/__support/CPP/unique_ptr_test.cpp)
- [libc/test/src/__support/FPUtil/fp_bitwise_test.cpp](libc/test/src/__support/FPUtil/fp_bitwise_test.cpp)
- [libc/test/src/__support/regex/CMakeLists.txt](libc/test/src/__support/regex/CMakeLists.txt)
- [libc/test/src/__support/regex/expr_test.cpp](libc/test/src/__support/regex/expr_test.cpp)
- [libc/test/src/__support/regex/matcher_test.cpp](libc/test/src/__support/regex/matcher_test.cpp)
- [libc/test/src/grp/CMakeLists.txt](libc/test/src/grp/CMakeLists.txt)
- [libc/test/src/math/CMakeLists.txt](libc/test/src/math/CMakeLists.txt)
- [libc/test/src/math/exp2_test.cpp](libc/test/src/math/exp2_test.cpp)
- [libc/test/src/math/exp_test.cpp](libc/test/src/math/exp_test.cpp)
- [libc/test/src/math/smoke/CMakeLists.txt](libc/test/src/math/smoke/CMakeLists.txt)
- [libc/test/src/regex/regex_basic_test.cpp](libc/test/src/regex/regex_basic_test.cpp)
- [libc/test/src/unistd/CMakeLists.txt](libc/test/src/unistd/CMakeLists.txt)
- [libc/test/src/unistd/sysconf_test.cpp](libc/test/src/unistd/sysconf_test.cpp)
- [utils/bazel/llvm-project-overlay/libc/BUILD.bazel](utils/bazel/llvm-project-overlay/libc/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/libc/test/src/math/BUILD.bazel](utils/bazel/llvm-project-overlay/libc/test/src/math/BUILD.bazel)
- [utils/bazel/llvm-project-overlay/libc/test/src/math/smoke/BUILD.bazel](utils/bazel/llvm-project-overlay/libc/test/src/math/smoke/BUILD.bazel)

</details>



## Purpose and Scope

The LLVM libc math library provides a highly modular, high-performance implementation of standard C mathematical functions. It supports a wide range of floating-point types, including `float16` (`_Float16`), `bfloat16`, `float`, `double`, `long double`, and `float128`. The library is designed for portability across different architectures (x86_64, AArch64, RISC-V) and operating environments (Linux, Windows, Baremetal, and GPU offloading). Key features include the `FPUtil` infrastructure for bit-level manipulation, the `__support/CPP` freestanding C++ utility layer, the regex engine (`__support/regex`), a two-level lookup system for Unicode (`wctype`), memory management support libraries, a Python-based header generation system (`hdrgen`), a comprehensive test infrastructure (`LLVMLibCTestRules.cmake`, `UnitTest`), and platform-specific entrypoint configuration.

Sources:
- [libc/src/math/generic/CMakeLists.txt:1-430]()
- [libc/include/CMakeLists.txt:1-322]()
- [utils/bazel/llvm-project-overlay/libc/BUILD.bazel:1-42]()

## Architecture Overview

The library is organized into layers that separate the public API from the internal mathematical algorithms and hardware-specific optimizations. It includes freestanding utility libraries (`__support/CPP`), regular expression parsing (`__support/regex`), and memory allocation/os abstraction components.

### System Data Flow and Entity Mapping

The following diagram bridges the "Natural Language Space" (C standard functions) to the "Code Entity Space" (internal LLVM libc classes and files).

```mermaid
graph TB
    subgraph "Public API (math.h)"
        SIN["sin / sinf / sinf16"]
        SQRT["sqrt / sqrtl / f16sqrt"]
        CEIL["ceil / ceilf128 / ceilbf16"]
    end
    
    subgraph "Entrypoint Layer (libc/src/math/generic/)"
        S_EP["sin.cpp / sinf16.cpp"]
        SQ_EP["sqrt.cpp / f16sqrt.cpp"]
        C_EP["ceil.cpp / ceilbf16.cpp"]
    end
    
    subgraph "Implementation Support (libc/src/__support/math/)"
        S_SUP["sin_integer_eval.h<br/>.asin_utils"]
        SQ_SUP["libc.src.__support.FPUtil.sqrt"]
        C_SUP["libc.src.__support.math.ceil"]
    end
    
    subgraph "Bit-Level Infrastructure (libc/src/__support/FPUtil/)"
        FPBITS["FPBits<T><br/>BasicOperations.h"]
        FENV["fenv_impl.h<br/>Rounding/Exceptions"]
        POLY["polyeval.h<br/>Polynomial Evaluation"]
    end

    SIN --> S_EP
    SQRT --> SQ_EP
    CEIL --> C_EP
    
    S_EP --> S_SUP
    SQ_EP --> SQ_SUP
    C_EP --> C_SUP
    
    S_SUP --> POLY
    SQ_SUP --> FPBITS
    C_SUP --> FENV
    C_SUP --> FPBITS
```

Sources:
- [libc/src/math/generic/CMakeLists.txt:3-430]()
- [libc/src/__support/math/CMakeLists.txt:1-260]()
- [libc/include/CMakeLists.txt:203-214]()

## Floating-Point Type Support

LLVM libc uses a suffix-based naming convention and C++ templates to provide implementations for various floating-point formats, ensuring consistent behavior across `float16`, `bfloat16`, `float`, `double`, `long double`, and `float128`.

| Format | C Type | LLVM libc Internal Type | Header |
| :--- | :--- | :--- | :--- |
| **Half Precision** | `_Float16` | `float16` | `math.h` [libc/include/CMakeLists.txt:214-225]() |
| **Brain Float** | `__bf16` | `bfloat16` | `math.h` [libc/include/CMakeLists.txt:214-225]() |
| **Single** | `float` | `float` | `math.h` [libc/include/CMakeLists.txt:214-225]() |
| **Double** | `double` | `double` | `math.h` [libc/include/CMakeLists.txt:214-225]() |
| **Extended** | `long double` | `long double` | `math.h` [libc/include/CMakeLists.txt:214-225]() |
| **Quad** | `_Float128` | `float128` | `math.h` [libc/include/CMakeLists.txt:214-225]() |

Sources:
- [libc/include/CMakeLists.txt:214-225]()
- [utils/bazel/llvm-project-overlay/libc/BUILD.bazel:150-154]()

## FPUtil Infrastructure

The `FPUtil` namespace provides the foundational tools for building math functions. It handles the complexities of IEEE 754 representations and platform-specific floating-point behavior.

### Key Components
1.  **`FPBits<T>`**: A template class used to decompose floating-point numbers into sign, exponent, and mantissa. It is used extensively in tests and implementations to verify bit-exact results [libc/test/UnitTest/BUILD.bazel:63-63]().
2.  **`polyeval`**: Implements polynomial evaluation (e.g., for Taylor series or minimax approximations) [libc/src/__support/math/CMakeLists.txt:1-50]().
3.  **`fenv_impl`**: Manages the floating-point environment, including rounding modes and exception flags [libc/test/UnitTest/BUILD.bazel:172-173]().
4.  **Generic Operations**: Provides software fallbacks for operations like `sqrt` or `add` when hardware support is unavailable [libc/src/math/generic/CMakeLists.txt:240-270]().

Sources:
- [libc/src/__support/math/CMakeLists.txt:1-150]()
- [libc/test/UnitTest/BUILD.bazel:185-207]()

## Freestanding C++ Utilities (`__support/CPP`)

To operate without dependency on an external standard library, LLVM libc includes a lightweight, freestanding C++ utility layer under `__support/CPP/`. This module implements subsets of standard containers and utilities such as `span`, `optional`, `unique_ptr`, `string_view`, and type traits.

Sources:
- [libc/src/__support/CPP/CMakeLists.txt:1-50]()
- [libc/test/src/__support/CPP/CMakeLists.txt:1-40]()

## Regular Expression Engine (`__support/regex`)

LLVM libc features an internal regex engine located in `libc/src/__support/regex/` designed for string searching and pattern matching routines within utility commands or extended functions. It includes components for parsing expressions (`regex_parser.cpp`), managing expression pools (`regex_expr_pool.h`), and evaluating matches (`matcher_test.cpp`).

Sources:
- [libc/src/__support/regex/CMakeLists.txt:1-30]()
- [libc/src/__support/regex/regex_parser.cpp:1-50]()
- [libc/src/regex/regcomp.cpp:1-50]()

## Unicode and Wide Character Support (`wctype`)

The `wctype` implementation handles Unicode character classification and mapping. To maintain a small memory footprint across diverse locales, it uses a two-level lookup table strategy for property resolution.

```mermaid
graph LR
    subgraph "wctype.h Logic"
        INPUT["wchar_t (wc)"]
        L1["Level 1 Table<br/>(Block Index)"]
        L2["Level 2 Table<br/>(Property Data)"]
    end
    
    INPUT -->|"(wc >> 8)"| L1
    L1 -->|Offset| L2
    L2 -->|"(wc & 0xFF)"| RESULT["Property Flags<br/>(e.g. iswalpha)"]
```

Sources:
- [libc/include/CMakeLists.txt:36-42]()
- [libc/config/linux/x86_64/headers.txt:98-98]()

## Memory Management Support Libraries

LLVM libc integrates memory management and support helper libraries, such as allocator components (`malloc`, `aligned_alloc`, `free`), OS abstraction wrappers via `OSUtil`, and system call wrappers ensuring hermetic operation across platforms.

Sources:
- [libc/config/linux/x86_64/entrypoints.txt:1-215]()
- [libc/src/__support/OSUtil/linux/syscall_wrappers/CMakeLists.txt:1-286]()

## Build System and Configuration

LLVM libc uses a specialized build system to handle "entrypoints"—specific functions that are included in the library based on the target platform and architecture.

### Header Generation (`hdrgen`)
The library uses a Python-based tool, `hdrgen`, to generate public headers from YAML specifications. This ensures that the public API exactly matches the internal implementation and target capabilities.
*   **Main Entry**: `utils/hdrgen/hdrgen/main.py` [utils/bazel/llvm-project-overlay/libc/BUILD.bazel:151-155]()
*   **YAML Templates**: Headers like `math`, `string`, and `stdlib` are defined in `include/*.yaml` [utils/bazel/llvm-project-overlay/libc/BUILD.bazel:159-243]()
*   **Header Rules**: CMake macros like `add_header_macro` manage the generation of files like `ctype.h` and `math.h` [libc/include/CMakeLists.txt:25-225]()

### Platform-Specific Entrypoint Configuration
Targets define their supported API surface in `entrypoints.txt` files, allowing fine-grained control over which functions are available on specific platforms:
*   **x86_64 Linux**: [libc/config/linux/x86_64/entrypoints.txt:1-215]()
*   **AArch64 Linux**: [libc/config/linux/aarch64/entrypoints.txt:1-209]()
*   **RISC-V Linux**: [libc/config/linux/riscv/entrypoints.txt:1-215]()
*   **ARM Linux**: [libc/config/linux/arm/entrypoints.txt:1-214]()

Sources:
- [utils/bazel/llvm-project-overlay/libc/BUILD.bazel:151-243]()
- [libc/include/CMakeLists.txt:25-225]()
- [libc/config/linux/x86_64/entrypoints.txt:1-215]()
- [libc/config/linux/aarch64/entrypoints.txt:1-209]()
- [libc/config/linux/riscv/entrypoints.txt:1-215]()
- [libc/config/linux/arm/entrypoints.txt:1-214]()

## Testing Infrastructure

LLVM libc employs a multi-tiered testing infrastructure:
1.  **Test Rules (`LLVMLibCTestRules.cmake`)**: Provides cmake functions such as `_get_common_test_compile_options` and `_get_hermetic_test_compile_options` to configure compiler flags, freestanding options, and death test behaviors [libc/cmake/modules/LLVMLibCTestRules.cmake:7-137]().
2.  **Unit Test Framework (`UnitTest`)**: Defines test libraries (`LibcTest`, `LibcCTest`, `FPTestHelpers`, `MemoryMatcher`, `PrintfMatcher`) to handle assertions, floating-point exception matchers, and logger facilities [utils/bazel/llvm-project-overlay/libc/test/UnitTest/BUILD.bazel:34-221]().
3.  **Module Tests**: Standard tests for subsystems like `stdlib` (`strtod_test`, `strtof_test`, `atol_test`) using specialized test support headers [libc/test/src/stdlib/CMakeLists.txt:3-195]().

Sources:
- [libc/cmake/modules/LLVMLibCTestRules.cmake:1-181]()
- [utils/bazel/llvm-project-overlay/libc/test/UnitTest/BUILD.bazel:1-240]()
- [libc/test/src/stdlib/CMakeLists.txt:1-356]()

---

# Page: Flang Fortran Compiler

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

# Page: Flang Semantics and Expression Evaluation

# Flang Semantics and Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/Options/FlangOptions.td](clang/include/clang/Options/FlangOptions.td)
- [clang/lib/Driver/ToolChains/Flang.cpp](clang/lib/Driver/ToolChains/Flang.cpp)
- [flang-rt/test/Driver/implicit-module-prefix.f90](flang-rt/test/Driver/implicit-module-prefix.f90)
- [flang/docs/Extensions.md](flang/docs/Extensions.md)
- [flang/docs/ReleaseNotes.md](flang/docs/ReleaseNotes.md)
- [flang/include/flang/Frontend/CodeGenOptions.def](flang/include/flang/Frontend/CodeGenOptions.def)
- [flang/include/flang/Lower/SymbolMap.h](flang/include/flang/Lower/SymbolMap.h)
- [flang/include/flang/Optimizer/HLFIR/Passes.td](flang/include/flang/Optimizer/HLFIR/Passes.td)
- [flang/include/flang/Optimizer/Passes/CommandLineOpts.h](flang/include/flang/Optimizer/Passes/CommandLineOpts.h)
- [flang/include/flang/Parser/openmp-utils.h](flang/include/flang/Parser/openmp-utils.h)
- [flang/include/flang/Semantics/openmp-directive-sets.h](flang/include/flang/Semantics/openmp-directive-sets.h)
- [flang/include/flang/Semantics/openmp-modifiers.h](flang/include/flang/Semantics/openmp-modifiers.h)
- [flang/include/flang/Semantics/openmp-utils.h](flang/include/flang/Semantics/openmp-utils.h)
- [flang/include/flang/Semantics/scope.h](flang/include/flang/Semantics/scope.h)
- [flang/include/flang/Semantics/semantics.h](flang/include/flang/Semantics/semantics.h)
- [flang/include/flang/Semantics/symbol.h](flang/include/flang/Semantics/symbol.h)
- [flang/include/flang/Support/Fortran-features.h](flang/include/flang/Support/Fortran-features.h)
- [flang/include/flang/Tools/CrossToolHelpers.h](flang/include/flang/Tools/CrossToolHelpers.h)
- [flang/lib/Frontend/CompilerInvocation.cpp](flang/lib/Frontend/CompilerInvocation.cpp)
- [flang/lib/Lower/SymbolMap.cpp](flang/lib/Lower/SymbolMap.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/InlineHLFIRAssign.cpp](flang/lib/Optimizer/HLFIR/Transforms/InlineHLFIRAssign.cpp)
- [flang/lib/Optimizer/Passes/CommandLineOpts.cpp](flang/lib/Optimizer/Passes/CommandLineOpts.cpp)
- [flang/lib/Optimizer/Passes/Pipelines.cpp](flang/lib/Optimizer/Passes/Pipelines.cpp)
- [flang/lib/Optimizer/Transforms/FunctionAttr.cpp](flang/lib/Optimizer/Transforms/FunctionAttr.cpp)
- [flang/lib/Parser/openmp-parsers.cpp](flang/lib/Parser/openmp-parsers.cpp)
- [flang/lib/Parser/openmp-utils.cpp](flang/lib/Parser/openmp-utils.cpp)
- [flang/lib/Semantics/CMakeLists.txt](flang/lib/Semantics/CMakeLists.txt)
- [flang/lib/Semantics/check-declarations.cpp](flang/lib/Semantics/check-declarations.cpp)
- [flang/lib/Semantics/check-omp-atomic.cpp](flang/lib/Semantics/check-omp-atomic.cpp)
- [flang/lib/Semantics/check-omp-loop.cpp](flang/lib/Semantics/check-omp-loop.cpp)
- [flang/lib/Semantics/check-omp-structure.cpp](flang/lib/Semantics/check-omp-structure.cpp)
- [flang/lib/Semantics/check-omp-structure.h](flang/lib/Semantics/check-omp-structure.h)
- [flang/lib/Semantics/check-omp-syntax.cpp](flang/lib/Semantics/check-omp-syntax.cpp)
- [flang/lib/Semantics/check-omp-variant.cpp](flang/lib/Semantics/check-omp-variant.cpp)
- [flang/lib/Semantics/mod-file.cpp](flang/lib/Semantics/mod-file.cpp)
- [flang/lib/Semantics/openmp-utils.cpp](flang/lib/Semantics/openmp-utils.cpp)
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
- [flang/test/Integration/OpenMP/parallel-private-reduction-worstcase.f90](flang/test/Integration/OpenMP/parallel-private-reduction-worstcase.f90)
- [flang/test/Integration/loop-tripcount-versioning.f90](flang/test/Integration/loop-tripcount-versioning.f90)
- [flang/test/Lower/CUDA/scalar-to-array-assign-device-O0.cuf](flang/test/Lower/CUDA/scalar-to-array-assign-device-O0.cuf)
- [flang/test/Lower/OpenACC/acc-routine-bind-cuda-modfile.cuf](flang/test/Lower/OpenACC/acc-routine-bind-cuda-modfile.cuf)
- [flang/test/Lower/OpenMP/Todo/assumes.f90](flang/test/Lower/OpenMP/Todo/assumes.f90)
- [flang/test/Lower/OpenMP/Todo/metadirective-nothing-apply.f90](flang/test/Lower/OpenMP/Todo/metadirective-nothing-apply.f90)
- [flang/test/Lower/OpenMP/assumption-noopenmp-submodule.f90](flang/test/Lower/OpenMP/assumption-noopenmp-submodule.f90)
- [flang/test/Lower/OpenMP/assumption.f90](flang/test/Lower/OpenMP/assumption.f90)
- [flang/test/Lower/OpenMP/masked_taskloop.f90](flang/test/Lower/OpenMP/masked_taskloop.f90)
- [flang/test/Lower/implicit-module-prefix-shadow.f90](flang/test/Lower/implicit-module-prefix-shadow.f90)
- [flang/test/Lower/implicit-module-prefix.f90](flang/test/Lower/implicit-module-prefix.f90)
- [flang/test/Parser/OpenMP/assumption.f90](flang/test/Parser/OpenMP/assumption.f90)
- [flang/test/Parser/OpenMP/dims-modifier.f90](flang/test/Parser/OpenMP/dims-modifier.f90)
- [flang/test/Semantics/CUDA/cuf-use-cublas-blas-generic.cuf](flang/test/Semantics/CUDA/cuf-use-cublas-blas-generic.cuf)
- [flang/test/Semantics/CUDA/cuf03.cuf](flang/test/Semantics/CUDA/cuf03.cuf)
- [flang/test/Semantics/OpenMP/allocate_do1.f90](flang/test/Semantics/OpenMP/allocate_do1.f90)
- [flang/test/Semantics/OpenMP/atomic-capture-same-storage-v51.f90](flang/test/Semantics/OpenMP/atomic-capture-same-storage-v51.f90)
- [flang/test/Semantics/OpenMP/atomic-capture-same-storage-v52.f90](flang/test/Semantics/OpenMP/atomic-capture-same-storage-v52.f90)
- [flang/test/Semantics/OpenMP/atomic-compare-capture-invalid.f90](flang/test/Semantics/OpenMP/atomic-compare-capture-invalid.f90)
- [flang/test/Semantics/OpenMP/clause-validity01.f90](flang/test/Semantics/OpenMP/clause-validity01.f90)
- [flang/test/Semantics/OpenMP/declarative-directive01.f90](flang/test/Semantics/OpenMP/declarative-directive01.f90)
- [flang/test/Semantics/OpenMP/defaultmap-clause-none.f90](flang/test/Semantics/OpenMP/defaultmap-clause-none.f90)
- [flang/test/Semantics/OpenMP/depend05.f90](flang/test/Semantics/OpenMP/depend05.f90)
- [flang/test/Semantics/OpenMP/depobj-construct-v52.f90](flang/test/Semantics/OpenMP/depobj-construct-v52.f90)
- [flang/test/Semantics/OpenMP/doacross.f90](flang/test/Semantics/OpenMP/doacross.f90)
- [flang/test/Semantics/OpenMP/from-clause-v45.f90](flang/test/Semantics/OpenMP/from-clause-v45.f90)
- [flang/test/Semantics/OpenMP/linear-clause02.f90](flang/test/Semantics/OpenMP/linear-clause02.f90)
- [flang/test/Semantics/OpenMP/local-variables-3.f90](flang/test/Semantics/OpenMP/local-variables-3.f90)
- [flang/test/Semantics/OpenMP/local-variables-4.f90](flang/test/Semantics/OpenMP/local-variables-4.f90)
- [flang/test/Semantics/OpenMP/map-modifiers-v60.f90](flang/test/Semantics/OpenMP/map-modifiers-v60.f90)
- [flang/test/Semantics/OpenMP/substring-bounds.f90](flang/test/Semantics/OpenMP/substring-bounds.f90)
- [flang/test/Semantics/OpenMP/substring-invalid.f90](flang/test/Semantics/OpenMP/substring-invalid.f90)
- [flang/test/Semantics/OpenMP/task-depend.f90](flang/test/Semantics/OpenMP/task-depend.f90)
- [flang/test/Semantics/OpenMP/task-implicit-save-01.f90](flang/test/Semantics/OpenMP/task-implicit-save-01.f90)
- [flang/test/Semantics/OpenMP/task-implicit-save-02.f90](flang/test/Semantics/OpenMP/task-implicit-save-02.f90)
- [flang/test/Semantics/OpenMP/to-clause-v45.f90](flang/test/Semantics/OpenMP/to-clause-v45.f90)
- [flang/test/Semantics/OpenMP/uses-allocators-version50.f90](flang/test/Semantics/OpenMP/uses-allocators-version50.f90)
- [flang/test/Semantics/OpenMP/uses-allocators-version51.f90](flang/test/Semantics/OpenMP/uses-allocators-version51.f90)
- [flang/test/Semantics/bind-c20.f90](flang/test/Semantics/bind-c20.f90)
- [flang/test/Semantics/bind-c21.f90](flang/test/Semantics/bind-c21.f90)
- [flang/test/Semantics/bind-c22.f90](flang/test/Semantics/bind-c22.f90)
- [flang/test/Semantics/elemental04.f90](flang/test/Semantics/elemental04.f90)
- [flang/test/Semantics/modfile89.f90](flang/test/Semantics/modfile89.f90)
- [flang/test/Semantics/resolve133.f90](flang/test/Semantics/resolve133.f90)
- [flang/test/Semantics/substring-stride.f90](flang/test/Semantics/substring-stride.f90)
- [flang/tools/bbc/bbc.cpp](flang/tools/bbc/bbc.cpp)
- [llvm/include/llvm/Frontend/Directive/DirectiveBase.td](llvm/include/llvm/Frontend/Directive/DirectiveBase.td)
- [llvm/include/llvm/Frontend/OpenMP/OMPVersion.h](llvm/include/llvm/Frontend/OpenMP/OMPVersion.h)
- [llvm/test/TableGen/directive1.td](llvm/test/TableGen/directive1.td)
- [llvm/test/TableGen/directive2.td](llvm/test/TableGen/directive2.td)
- [llvm/unittests/Frontend/OpenMPDirectiveNameParserTest.cpp](llvm/unittests/Frontend/OpenMPDirectiveNameParserTest.cpp)
- [llvm/utils/TableGen/Basic/DirectiveEmitter.cpp](llvm/utils/TableGen/Basic/DirectiveEmitter.cpp)
- [mlir/test/Conversion/FuncToLLVM/convert-funcs.mlir](mlir/test/Conversion/FuncToLLVM/convert-funcs.mlir)

</details>



This page documents Flang's semantic analysis infrastructure, covering name resolution (`resolve-names.cpp`), expression evaluation (`expression.cpp`, `Evaluate/tools.cpp`, `intrinsics.cpp`), call checking, OpenMP semantic checking (`check-omp-loop.cpp`, `check-omp-structure.cpp`, `check-omp-atomic.cpp`, `check-omp-syntax.cpp`), OpenACC directive resolution, the Fortran driver / `CompilerInvocation`, and Fortran language extensions and features (`Fortran-features`).

## Name Resolution and Symbol Table

Name resolution associates names in Fortran source code with specific entities such as variables, procedures, and types. This infrastructure is primarily implemented in `resolve-names.cpp`.

### Key Components
*   **`ResolveNamesVisitor`**: The primary visitor class traversing the parse tree to populate the symbol table [flang/lib/Semantics/resolve-names.cpp:154-155]().
*   **`Scope`**: Represents a Fortran scope (e.g., Module, Subprogram, Block). Scopes contain a mapping from names to `Symbol` objects [flang/lib/Semantics/resolve-names.cpp:38-42]().
*   **`Symbol`**: Represents a named entity, holding details like `ObjectEntityDetails` or `SubprogramDetails` [flang/lib/Semantics/resolve-names.cpp:40-42]().
*   **`ImplicitRules`**: Manages implicit typing rules within a scope, mapping initial characters to `DeclTypeSpec` [flang/lib/Semantics/resolve-names.cpp:71-75]().
*   **`MessageHandler`**: Tracks statement source locations and records messages and diagnostics [flang/lib/Semantics/resolve-names.cpp:113-138]().

### Data Flow in Name Resolution
The visitor maintains a stack of contexts and scopes. As declarations are encountered, it invokes symbol creation and insertion methods to build the hierarchical scope tree.

Title: "NameResolutionDataFlow"
```mermaid
graph TD
    parser_Program["parser::Program"] --> ResolveNamesVisitor_Walk["ResolveNamesVisitor::Walk()"]
    ResolveNamesVisitor_Walk --> ScopeHandler_PushScope["ScopeHandler::PushScope()"]
    ResolveNamesVisitor_Walk --> DeclarationVisitor_DeclareEntity["DeclarationVisitor::DeclareEntity()"]
    DeclarationVisitor_DeclareEntity --> Scope_try_emplace["Scope::try_emplace()"]
    Scope_try_emplace --> SymbolTable["SymbolTable (Scope Tree)"]
    ImplicitRules_GetType["ImplicitRules::GetType()"] -.-> DeclarationVisitor_DeclareEntity
```
Sources: [flang/lib/Semantics/resolve-names.cpp:71-161]()

## Expression Evaluation and Intrinsics

Expression evaluation transforms parse tree representations of expressions (`parser::Expr`) into strongly-typed representations (`evaluate::Expr<T>`).

### Implementation Details
*   **`ExpressionAnalyzer`**: The main interface for analyzing expressions, handling literal constants, designators, and operator applications [flang/lib/Semantics/expression.cpp:126-128]().
*   **`ArgumentAnalyzer`**: Specialized helper for analyzing actual arguments in procedure calls against dummy argument characteristics [flang/lib/Semantics/expression.cpp:124-131]().
*   **`FoldingContext`**: Provides the evaluation environment for constant folding, intrinsic procedure tables, and target characteristics [flang/lib/Semantics/expression.cpp:170-172]().
*   **`IsVariableHelper`**: Determines whether an expression represents a variable, handling designators, components, array references, and substrings [flang/include/flang/Evaluate/tools.h:40-79]().
*   **`AsGenericExpr`**: Templated functions wrapping specific expression types into `Expr<SomeType>` or generic category types [flang/include/flang/Evaluate/tools.h:113-165]().
*   **`Parenthesize`**: Wraps expressions in `Parentheses` for explicit grouping [flang/lib/Evaluate/tools.cpp:47-65]().
*   **`ConvertRealOperands`**: Handles type promotion and conversions for `COMPLEX` components [flang/lib/Evaluate/tools.cpp:118-169]().

### Procedure Call Checking
Procedure call analysis ensures type, rank, and optionality consistency between actual and dummy arguments, checking implicit interfaces and storage sequence associations.

Sources: [flang/lib/Semantics/expression.cpp:9-172](), [flang/include/flang/Evaluate/tools.h:40-165](), [flang/lib/Evaluate/tools.cpp:47-169]()

## OpenMP Semantic Checking

OpenMP semantics are verified by checking directive structures, clause validity, data-sharing attributes, and loop nesting rules.

### Structure and Nesting Checkers
*   **`OmpStructureChecker`**: Validates construct structures, required clauses, and valid nesting using TableGen-generated maps from `OMP.inc` [flang/lib/Semantics/check-omp-structure.cpp:163-169](), [flang/lib/Semantics/check-omp-structure.h:81-92]().
*   **`DirectiveAttributeVisitor`**: Manages data-sharing attribute (DSA) contexts and default mappings across directive blocks [flang/lib/Semantics/resolve-directives.cpp:38-72]().
*   **`AssociatedLoopChecker`**: Validates `CYCLE` and `EXIT` statements within OpenMP `DO` loops to ensure they do not illegally terminate non-innermost loops [flang/lib/Semantics/check-omp-loop.cpp:45-113]().
*   **`CheckSIMDNest`**: Verifies that only permitted nested constructs (`atomic`, `loop`, `simd`, `ordered` with `simd`) appear within a `simd` region [flang/lib/Semantics/check-omp-loop.cpp:172-191]().
*   **`VerifyVersions`, `VerifyRequired`, `VerifyUnique`**: Template utilities in `check-omp-syntax.cpp` that query `llvm::omp::descriptor` to validate clause versions, required elements, and uniqueness [flang/lib/Semantics/check-omp-syntax.cpp:123-199]().

Title: "OpenMPSemanticCheckHierarchy"
```mermaid
graph TD
    parser_OpenMPConstruct["parser::OpenMPConstruct"] --> OmpStructureChecker_Enter["OmpStructureChecker::Enter()"]
    OmpStructureChecker_Enter --> OmpStructureChecker_CheckAllowed["OmpStructureChecker::CheckAllowed()"]
    OmpStructureChecker_Enter --> OmpStructureChecker_HasInvalidDistributeNesting["OmpStructureChecker::HasInvalidDistributeNesting()"]
    OmpStructureChecker_Enter --> OmpStructureChecker_HasInvalidLoopBinding["OmpStructureChecker::HasInvalidLoopBinding()"]
    OmpStructureChecker_Enter --> OmpStructureChecker_CheckSIMDNest["OmpStructureChecker::CheckSIMDNest()"]
    OmpStructureChecker_CheckAllowed --> llvm_omp_DirectiveClauseMap["llvm::Frontend::OpenMP::OMP.inc"]
    OmpStructureChecker_HasInvalidDistributeNesting --> context_Say["context_.Say(Error)"]
    OmpStructureChecker_HasInvalidLoopBinding --> context_Say
    OmpStructureChecker_CheckSIMDNest --> context_Say
```
Sources: [flang/lib/Semantics/check-omp-structure.cpp:163-169](), [flang/lib/Semantics/check-omp-structure.h:81-92](), [flang/lib/Semantics/check-omp-loop.cpp:45-191](), [flang/lib/Semantics/check-omp-syntax.cpp:123-199](), [flang/lib/Semantics/resolve-directives.cpp:38-72]()

## OpenACC Directive Resolution

OpenACC directive resolution follows a parallel pattern to OpenMP, managing compute regions, data clauses, and data-sharing attributes via `AccAttributeVisitor` and structure checkers (`check-acc-structure.cpp`) to establish symbol associations before lowering to MLIR operations.

Sources: [flang/lib/Semantics/resolve-directives.cpp:174-180]()

## Fortran Driver and CompilerInvocation

The Fortran driver integrates command-line option parsing with compiler invocation state management.

### Key Components
*   **`CompilerInvocation` & `CompilerInvocationBase`**: Manages frontend options, diagnostics, preprocessor configuration, and target initialization (`CompilerInvocation.cpp`) [flang/lib/Frontend/CompilerInvocation.cpp:60-66](). It parses diagnostic options (`parseDiagnosticArgs`) and debug options [flang/lib/Frontend/CompilerInvocation.cpp:125-131]().
*   **`Flang` Toolchain**: The Clang driver wrapper mapping driver options (`-fopenmp`, optimization levels, fixed/free form, diagnostic colors) into frontend actions (`flang -fc1`) [clang/lib/Driver/ToolChains/Flang.cpp]().

Sources: [flang/lib/Frontend/CompilerInvocation.cpp:60-131](), [clang/lib/Driver/ToolChains/Flang.cpp]()

## Fortran Language Extensions and Features

Flang supports numerous legacy features, non-conforming extensions, and modern Fortran standard enhancements managed via `LanguageFeatureControl` and language flags (`Fortran-features.h`).

| Category | Implementation/Flag | Description |
| :--- | :--- | :--- |
| **Language Features** | `LanguageFeature` enum | Controls non-conforming extensions like `BackslashEscapes`, `CrayPointer`, `Hollerith`, and `DoubleComplex` [flang/include/flang/Support/Fortran-features.h:20-66](). |
| **Usage Warnings** | `UsageWarning` enum | Configures warnings for portability, deprecated features, and strict standard adherence [flang/include/flang/Support/Fortran-features.h:68-94](). |
| **Extension Rules** | `LanguageFeatureControl` | Enables or disables feature groups and controls warning propagation (`WarnOnAllNonstandard`) [flang/include/flang/Support/Fortran-features.h:102-125](). |
| **Intentional Violations** | `Extensions.md` | Documents permitted non-standard behaviors such as scalar integer actual argument conversions and flexible `BLOCK DATA` rules [flang/docs/Extensions.md:9-34](). |

Sources: [flang/include/flang/Support/Fortran-features.h:20-125](), [flang/docs/Extensions.md:9-34]()

---

# Page: Flang FIR Dialect and Lowering

# Flang FIR Dialect and Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp](clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp)
- [clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp](clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp)
- [flang-rt/lib/cuda/init.cpp](flang-rt/lib/cuda/init.cpp)
- [flang-rt/lib/cuda/registration.cpp](flang-rt/lib/cuda/registration.cpp)
- [flang/docs/OpenMPSupport.md](flang/docs/OpenMPSupport.md)
- [flang/include/flang/Lower/OpenACC.h](flang/include/flang/Lower/OpenACC.h)
- [flang/include/flang/Optimizer/Analysis/AliasAnalysis.h](flang/include/flang/Optimizer/Analysis/AliasAnalysis.h)
- [flang/include/flang/Optimizer/Builder/CUFCommon.h](flang/include/flang/Optimizer/Builder/CUFCommon.h)
- [flang/include/flang/Optimizer/Builder/FIRBuilder.h](flang/include/flang/Optimizer/Builder/FIRBuilder.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td)
- [flang/include/flang/Optimizer/Dialect/FIROps.td](flang/include/flang/Optimizer/Dialect/FIROps.td)
- [flang/include/flang/Optimizer/Dialect/FIROpsSupport.h](flang/include/flang/Optimizer/Dialect/FIROpsSupport.h)
- [flang/include/flang/Optimizer/Dialect/FortranVariableInterface.td](flang/include/flang/Optimizer/Dialect/FortranVariableInterface.td)
- [flang/include/flang/Optimizer/Support/Utils.h](flang/include/flang/Optimizer/Support/Utils.h)
- [flang/include/flang/Optimizer/Transforms/Passes.td](flang/include/flang/Optimizer/Transforms/Passes.td)
- [flang/include/flang/Runtime/CUDA/registration.h](flang/include/flang/Runtime/CUDA/registration.h)
- [flang/lib/Lower/Allocatable.cpp](flang/lib/Lower/Allocatable.cpp)
- [flang/lib/Lower/Bridge.cpp](flang/lib/Lower/Bridge.cpp)
- [flang/lib/Lower/OpenMP/ClauseProcessor.cpp](flang/lib/Lower/OpenMP/ClauseProcessor.cpp)
- [flang/lib/Lower/OpenMP/ClauseProcessor.h](flang/lib/Lower/OpenMP/ClauseProcessor.h)
- [flang/lib/Lower/OpenMP/OpenMP.cpp](flang/lib/Lower/OpenMP/OpenMP.cpp)
- [flang/lib/Lower/OpenMP/Utils.cpp](flang/lib/Lower/OpenMP/Utils.cpp)
- [flang/lib/Lower/OpenMP/Utils.h](flang/lib/Lower/OpenMP/Utils.h)
- [flang/lib/Optimizer/Analysis/AliasAnalysis.cpp](flang/lib/Optimizer/Analysis/AliasAnalysis.cpp)
- [flang/lib/Optimizer/Builder/CMakeLists.txt](flang/lib/Optimizer/Builder/CMakeLists.txt)
- [flang/lib/Optimizer/Builder/CUFCommon.cpp](flang/lib/Optimizer/Builder/CUFCommon.cpp)
- [flang/lib/Optimizer/Builder/FIRBuilder.cpp](flang/lib/Optimizer/Builder/FIRBuilder.cpp)
- [flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp](flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp)
- [flang/lib/Optimizer/Dialect/FIROps.cpp](flang/lib/Optimizer/Dialect/FIROps.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp](flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp)
- [flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp](flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp)
- [flang/lib/Optimizer/Support/Utils.cpp](flang/lib/Optimizer/Support/Utils.cpp)
- [flang/lib/Optimizer/Transforms/CMakeLists.txt](flang/lib/Optimizer/Transforms/CMakeLists.txt)
- [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFSharedTypeInfo.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFSharedTypeInfo.cpp)
- [flang/lib/Optimizer/Transforms/LoopTripCountVersioning.cpp](flang/lib/Optimizer/Transforms/LoopTripCountVersioning.cpp)
- [flang/lib/Optimizer/Transforms/LoopVersioning.cpp](flang/lib/Optimizer/Transforms/LoopVersioning.cpp)
- [flang/lib/Semantics/check-allocate.cpp](flang/lib/Semantics/check-allocate.cpp)
- [flang/test/Analysis/AliasAnalysis/alias-analysis-access-path-record-type.fir](flang/test/Analysis/AliasAnalysis/alias-analysis-access-path-record-type.fir)
- [flang/test/Analysis/AliasAnalysis/alias-analysis-host-assoc.fir](flang/test/Analysis/AliasAnalysis/alias-analysis-host-assoc.fir)
- [flang/test/Analysis/AliasAnalysis/modref-call-intent.fir](flang/test/Analysis/AliasAnalysis/modref-call-intent.fir)
- [flang/test/Analysis/AliasAnalysis/modref-call-no-symbol-lookups.fir](flang/test/Analysis/AliasAnalysis/modref-call-no-symbol-lookups.fir)
- [flang/test/Driver/function-attr-readonly.f90](flang/test/Driver/function-attr-readonly.f90)
- [flang/test/Fir/CUDA/cuda-constructor-2.f90](flang/test/Fir/CUDA/cuda-constructor-2.f90)
- [flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir](flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir)
- [flang/test/Fir/CUDA/cuda-data-transfer-defer-acc-routine.mlir](flang/test/Fir/CUDA/cuda-data-transfer-defer-acc-routine.mlir)
- [flang/test/Fir/CUDA/cuda-data-transfer.fir](flang/test/Fir/CUDA/cuda-data-transfer.fir)
- [flang/test/Fir/CUDA/cuda-device-is-active.mlir](flang/test/Fir/CUDA/cuda-device-is-active.mlir)
- [flang/test/Fir/CUDA/cuda-global-addr.mlir](flang/test/Fir/CUDA/cuda-global-addr.mlir)
- [flang/test/Fir/CUDA/cuda-managed-descriptor-component.fir](flang/test/Fir/CUDA/cuda-managed-descriptor-component.fir)
- [flang/test/Fir/CUDA/cuda-managed-pointer-linkage.cuf](flang/test/Fir/CUDA/cuda-managed-pointer-linkage.cuf)
- [flang/test/Fir/CUDA/cuda-shared-type-info-no-managed.mlir](flang/test/Fir/CUDA/cuda-shared-type-info-no-managed.mlir)
- [flang/test/Fir/CUDA/cuda-shared-type-info-used.mlir](flang/test/Fir/CUDA/cuda-shared-type-info-used.mlir)
- [flang/test/Fir/CUDA/cuda-shared-type-info.mlir](flang/test/Fir/CUDA/cuda-shared-type-info.mlir)
- [flang/test/Fir/convert-fold.fir](flang/test/Fir/convert-fold.fir)
- [flang/test/Fir/cuf.mlir](flang/test/Fir/cuf.mlir)
- [flang/test/Fir/global-attributes.fir](flang/test/Fir/global-attributes.fir)
- [flang/test/Fir/loop-versioning-slices-target-layout.fir](flang/test/Fir/loop-versioning-slices-target-layout.fir)
- [flang/test/Fir/mem2reg.mlir](flang/test/Fir/mem2reg.mlir)
- [flang/test/HLFIR/declare-codegen-loc.fir](flang/test/HLFIR/declare-codegen-loc.fir)
- [flang/test/HLFIR/inline-hlfir-assign-select-type.fir](flang/test/HLFIR/inline-hlfir-assign-select-type.fir)
- [flang/test/HLFIR/simplify-hlfir-intrinsics-eoshift.fir](flang/test/HLFIR/simplify-hlfir-intrinsics-eoshift.fir)
- [flang/test/Integration/OpenMP/atomic-capture-release.f90](flang/test/Integration/OpenMP/atomic-capture-release.f90)
- [flang/test/Integration/OpenMP/privatization-barrier.f90](flang/test/Integration/OpenMP/privatization-barrier.f90)
- [flang/test/Integration/debug-prologue-end.f90](flang/test/Integration/debug-prologue-end.f90)
- [flang/test/Lower/CUDA/cuda-allocatable.cuf](flang/test/Lower/CUDA/cuda-allocatable.cuf)
- [flang/test/Lower/CUDA/cuda-gpu-managed-components-order.cuf](flang/test/Lower/CUDA/cuda-gpu-managed-components-order.cuf)
- [flang/test/Lower/CUDA/cuda-gpu-managed-components.cuf](flang/test/Lower/CUDA/cuda-gpu-managed-components.cuf)
- [flang/test/Lower/CUDA/cuda-gpu-managed.cuf](flang/test/Lower/CUDA/cuda-gpu-managed.cuf)
- [flang/test/Lower/CUDA/cuda-pointer-sync-call.cuf](flang/test/Lower/CUDA/cuda-pointer-sync-call.cuf)
- [flang/test/Lower/CUDA/cuda-program-global.cuf](flang/test/Lower/CUDA/cuda-program-global.cuf)
- [flang/test/Lower/CUDA/cuda-return01.cuf](flang/test/Lower/CUDA/cuda-return01.cuf)
- [flang/test/Lower/CUDA/cuda-return02.cuf](flang/test/Lower/CUDA/cuda-return02.cuf)
- [flang/test/Lower/CUDA/cuf-defined-assignment-rhs.cuf](flang/test/Lower/CUDA/cuf-defined-assignment-rhs.cuf)
- [flang/test/Lower/HLFIR/convert-variable-assumed-rank.f90](flang/test/Lower/HLFIR/convert-variable-assumed-rank.f90)
- [flang/test/Lower/HLFIR/elemental-array-ops.f90](flang/test/Lower/HLFIR/elemental-array-ops.f90)
- [flang/test/Lower/HLFIR/elemental-polymorphic-merge.f90](flang/test/Lower/HLFIR/elemental-polymorphic-merge.f90)
- [flang/test/Lower/HLFIR/elemental-result-length.f90](flang/test/Lower/HLFIR/elemental-result-length.f90)
- [flang/test/Lower/OpenACC/acc-declare-cuda-pinned.f90](flang/test/Lower/OpenACC/acc-declare-cuda-pinned.f90)
- [flang/test/Lower/OpenACC/acc-declare-host-associated-allocatable.f90](flang/test/Lower/OpenACC/acc-declare-host-associated-allocatable.f90)
- [flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90](flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90)
- [flang/test/Lower/OpenMP/lastprivate-iv.f90](flang/test/Lower/OpenMP/lastprivate-iv.f90)
- [flang/test/Lower/OpenMP/linear-allocatable.f90](flang/test/Lower/OpenMP/linear-allocatable.f90)
- [flang/test/Lower/OpenMP/loop-pointer-variable.f90](flang/test/Lower/OpenMP/loop-pointer-variable.f90)
- [flang/test/Lower/OpenMP/simd-linear.f90](flang/test/Lower/OpenMP/simd-linear.f90)
- [flang/test/Lower/OpenMP/taskloop.f90](flang/test/Lower/OpenMP/taskloop.f90)
- [flang/test/Lower/duplicate-global-identifier.f90](flang/test/Lower/duplicate-global-identifier.f90)
- [flang/test/Lower/if-loc.f90](flang/test/Lower/if-loc.f90)
- [flang/test/Lower/main_location.f90](flang/test/Lower/main_location.f90)
- [flang/test/Lower/specification-part-loc.f90](flang/test/Lower/specification-part-loc.f90)
- [flang/test/Semantics/CUDA/cuf32.cuf](flang/test/Semantics/CUDA/cuf32.cuf)
- [flang/test/Semantics/OpenMP/taskwait-nowait.f90](flang/test/Semantics/OpenMP/taskwait-nowait.f90)
- [flang/test/Transforms/licm-acc-atomic.fir](flang/test/Transforms/licm-acc-atomic.fir)
- [flang/test/Transforms/loop-tripcount-versioning-no-module.fir](flang/test/Transforms/loop-tripcount-versioning-no-module.fir)
- [flang/test/Transforms/loop-tripcount-versioning-target-device.fir](flang/test/Transforms/loop-tripcount-versioning-target-device.fir)
- [flang/test/Transforms/loop-tripcount-versioning.fir](flang/test/Transforms/loop-tripcount-versioning.fir)
- [flang/test/Transforms/loop-versioning-pointers.f90](flang/test/Transforms/loop-versioning-pointers.f90)
- [flang/test/Transforms/loop-versioning-slices-option-scope.fir](flang/test/Transforms/loop-versioning-slices-option-scope.fir)
- [flang/test/Transforms/loop-versioning-slices-source.f90](flang/test/Transforms/loop-versioning-slices-source.f90)
- [flang/test/Transforms/loop-versioning-unit-slices.fir](flang/test/Transforms/loop-versioning-unit-slices.fir)
- [flang/test/Transforms/loop-versioning.fir](flang/test/Transforms/loop-versioning.fir)
- [flang/test/lib/Analysis/AliasAnalysis/TestAliasAnalysis.cpp](flang/test/lib/Analysis/AliasAnalysis/TestAliasAnalysis.cpp)
- [llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h](llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h)
- [llvm/include/llvm/Transforms/Utils/CodeExtractor.h](llvm/include/llvm/Transforms/Utils/CodeExtractor.h)
- [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp](llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp)
- [llvm/lib/Transforms/Utils/CodeExtractor.cpp](llvm/lib/Transforms/Utils/CodeExtractor.cpp)
- [llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp](llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp)
- [llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp](llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp)
- [mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td](mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td](mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td](mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td](mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td)
- [mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp](mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp)
- [mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp](mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp)
- [mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir](mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir)
- [mlir/test/Dialect/OpenACC/ops.mlir](mlir/test/Dialect/OpenACC/ops.mlir)
- [mlir/test/Dialect/OpenACC/side-effects.mlir](mlir/test/Dialect/OpenACC/side-effects.mlir)
- [mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir](mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects-critical.mlir](mlir/test/Dialect/OpenMP/memory-effects-critical.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects.mlir](mlir/test/Dialect/OpenMP/memory-effects.mlir)
- [mlir/test/Dialect/OpenMP/ops.mlir](mlir/test/Dialect/OpenMP/ops.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-wsloop.mlir](mlir/test/Target/LLVMIR/omptarget-wsloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-dispatch.mlir](mlir/test/Target/LLVMIR/openmp-dispatch.mlir)
- [mlir/test/Target/LLVMIR/openmp-iterator.mlir](mlir/test/Target/LLVMIR/openmp-iterator.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir](mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm.mlir](mlir/test/Target/LLVMIR/openmp-llvm.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-charbox.mlir](mlir/test/Target/LLVMIR/openmp-task-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-privatization.mlir](mlir/test/Target/LLVMIR/openmp-task-privatization.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop.mlir](mlir/test/Target/LLVMIR/openmp-taskloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir](mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir)
- [mlir/test/Target/LLVMIR/openmp-todo.mlir](mlir/test/Target/LLVMIR/openmp-todo.mlir)
- [mlir/test/lib/IR/TestSideEffects.cpp](mlir/test/lib/IR/TestSideEffects.cpp)

</details>



This page documents the Fortran Intermediate Representation (FIR) and High-Level FIR (HLFIR) dialects within the MLIR infrastructure, the process of lowering Fortran AST to these dialects, and the subsequent code generation to LLVM IR. It also covers the integration of OpenMP and OpenACC directives within the Flang lowering pipeline, CUDA Fortran (CUF) support, optimizer pass pipelines, and the `flang-rt` runtime library.

---

## 1. FIR Dialect (Fortran IR)

FIR is an MLIR dialect designed to model Fortran-specific concepts such as multidimensional arrays, character types, derived types, and descriptors. It serves as the primary intermediate representation for high-level optimizations before lowering to the LLVM dialect.

### Core Operations and Types
FIR operations are defined in TableGen (`FIROps.td`) and implemented in C++ (`FIROps.cpp`). Key memory and structural operations include:
*   `fir.alloca`: Allocates storage on the stack for a temporary or local variable [flang/include/flang/Optimizer/Dialect/FIROps.td:1-170]().
*   `fir.allocmem`: Allocates storage on the heap [flang/lib/Optimizer/Dialect/FIROps.cpp:116-160]().
*   `fir.box`: Encapsulates a Fortran descriptor containing base data pointers, rank, shape, and type information [flang/include/flang/Optimizer/Dialect/FIROps.td:1-170]().
*   `fir.coordinate_of`: Computes the address of a sub-element within an array or derived type [flang/lib/Optimizer/Dialect/FIROps.cpp:1-175]().

The dialect implementation includes custom parsers, printers, and verifiers (`verifyInType`) to ensure the structural integrity of sequence types, pointers, and record types [flang/lib/Optimizer/Dialect/FIROps.cpp:71-175](). Operations like `fir.alloca` accept optional attributes such as `uniq_name`, `bindc_name`, and `pinned` to assist in symbol tracking across scoping units [flang/include/flang/Optimizer/Dialect/FIROps.td:1-170]().

**Table: Key FIR Dialect Components**
| Component | Files | Description |
| :--- | :--- | :--- |
| **Op Definitions** | `FIROps.td` | TableGen definitions for FIR operations, constraints, and traits. |
| **Op Logic** | `FIROps.cpp` | C++ implementation of verification routines, folding, and builders. |
| **Type System** | `FIRType.h` | Definitions for `!fir.ref`, `!fir.box`, `!fir.array`, and record types. |

Sources: [flang/include/flang/Optimizer/Dialect/FIROps.td:1-170](), [flang/lib/Optimizer/Dialect/FIROps.cpp:1-175]()

---

## 2. HLFIR Dialect and Lowering from Fortran AST

Lowering translates the Fortran Parse Tree (constructed via `PFTBuilder`) into MLIR operations. This is coordinated by the lowering bridge (`Bridge.cpp`), which interfaces semantic structures with the `AbstractConverter` [flang/lib/Lower/Bridge.cpp:1-163]().

### HLFIR (High-Level FIR)
HLFIR sits above FIR and preserves high-level Fortran expression semantics (such as array assignments, elemental operations, and user-defined derived type operations) rather than forcing immediate scalarization into explicit loops and pointer arithmetic. HLFIR uses interfaces like `FortranVariableInterface` to track attributes such as allocatables, pointers, and CUDA data attributes [flang/lib/Optimizer/Analysis/AliasAnalysis.cpp:59-74]().

### Lowering Architecture and Data Flow
The `Bridge` orchestrates the conversion of PFT (Program Flow Tree) evaluations into FIR and HLFIR nodes using `StatementContext` for managing cleanups, finalizations, and temporary deallocations [flang/lib/Lower/Bridge.cpp:152-161](). The `ConvertExprToHLFIR` component is responsible for converting Fortran expressions from the AST into HLFIR operations [flang/lib/Lower/Bridge.cpp:20-20](). Allocatable variables are handled by `Allocatable.cpp` [flang/lib/Lower/Bridge.cpp:16-16]().

```mermaid
graph TD
    AST["FortranAST"] --> PFT["PFTBuilder"]
    PFT --> Bridge["Bridge.cpp"]
    Bridge --> Expr["ConvertExprToHLFIR"]
    Expr --> HLFIR["HLFIROps"]
    Bridge --> Alloc["Allocatable.cpp"]
    Alloc --> FIR["FIROps"]
    HLFIR --> FIR
```

Sources: [flang/lib/Lower/Bridge.cpp:1-163](), [flang/lib/Optimizer/Analysis/AliasAnalysis.cpp:59-74]()

---

## 3. FIR Optimizer Pass Pipelines and CUDA Fortran Passes

Flang provides comprehensive pass pipelines to optimize FIR, promote structures, and lower them toward LLVM IR. These are defined in `Passes.td` and assembled in `Pipelines.cpp`.

### Pass Pipelines
Key transformation passes include:
*   `AbstractResultOpt`: Converts composite function results (`fir.array`, `fir.box`, `fir.rec`) into hidden function arguments [flang/include/flang/Optimizer/Transforms/Passes.td:19-36]().
*   `CFGConversion`: Transforms structured control flow operations (`fir.do_loop`, `fir.if`, `fir.iterate_while`) into basic blocks and conditional branches [flang/include/flang/Optimizer/Transforms/Passes.td:147-165]().
*   `FIRToSCFPass`: Converts FIR structured control flow operations to the SCF dialect [flang/include/flang/Optimizer/Transforms/Passes.td:95-110]().
*   `SelectOpsConversion`: Lowers `fir.select`, `fir.select_case`, and `fir.select_rank` to control-flow dialect operations [flang/include/flang/Optimizer/Transforms/Passes.td:79-93]().

### CUDA Fortran (CUF) Passes
CUDA Fortran extensions are processed via specialized passes such as `CUFAddConstructor`, which injects module-level registration routines and manages unified memory managed pointers [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:80-134](). Global symbols targeting GPU devices are registered via `cuf.register_variable_static` to bind host pointers with device memory [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:135-163]().

```mermaid
graph TD
    InputFIR["InputFIRModule"] --> AROpt["AbstractResultOpt"]
    AROpt --> CFGConv["CFGConversion"]
    CFGConv --> SCF["FIRToSCFPass"]
    SCF --> SelectConv["SelectOpsConversion"]
    SelectConv --> CUFCtor["CUFAddConstructor"]
    CUFCtor --> CodeGen["FIRToLLVMCodeGen"]
```

Sources: [flang/include/flang/Optimizer/Transforms/Passes.td:1-165](), [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:80-163]()

---

## 4. OpenMP and OpenACC Lowering

Flang supports OpenMP and OpenACC by lowering high-level directive constructs into `omp` and `acc` MLIR dialect operations.

### OpenMP Clause Processing and Lowering
OpenMP directives and clauses are validated in the semantics phase and lowered via `OpenMP.cpp` and `ClauseProcessor.cpp` [flang/lib/Lower/OpenMP/OpenMP.cpp:1-171](). The `ClauseProcessor` parses and converts clauses such as `allocate`, `if`, `private`, and `reduction` into MLIR operands and attributes [flang/lib/Lower/OpenMP/OpenMP.cpp:1-50](). The `OpenMPIRBuilder` class in LLVM provides a convenient way to create LLVM instructions for OpenMP directives [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:1-166](). The `OpenMPToLLVMIRTranslation.cpp` file implements the translation from the MLIR OpenMP dialect to LLVM IR, including handling schedule kinds and linear clause processing [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:1-177]().

### OpenACC Lowering
OpenACC directives are lowered using `OpenACC.cpp`, where data clauses create structured or unstructured data mapping operations using helper utilities [flang/lib/Lower/OpenMP/OpenMP.cpp:1-60]().

```mermaid
graph TD
    ASTDir["FortranDirectiveAST"] --> OMP["OpenMP.cpp"]
    OMP --> ClauseProc["ClauseProcessor.cpp"]
    ClauseProc --> OmpDialect["mlir::omp Dialect Ops"]
    OmpDialect --> OmpTrans["OpenMPToLLVMIRTranslation.cpp"]
    OmpTrans --> LLVMIR["LLVMIR"]

    ASTDir --> ACC["OpenACC.cpp"]
    ACC --> AccDialect["mlir::acc Dialect Ops"]
    AccDialect --> LLVMIR
```

Sources: [flang/lib/Lower/OpenMP/OpenMP.cpp:1-171](), [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:1-166](), [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:1-177]()

---

## 5. Code Generation from FIR to LLVM IR

The code generation phase lowers FIR, HLFIR, and allied MLIR dialects (such as `arith`, `cf`, `func`, `omp`, `acc`) down to the `llvm` dialect.

### Implementation Details
*   **Type Conversion**: `fir::LLVMTypeConverter` maps FIR-specific types like `!fir.box` and `!fir.array` to LLVM descriptor structures and array types [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:13-15]().
*   **Memory Operations**: `fir.alloca`, `fir.load`, and `fir.store` are converted to LLVM instructions with appropriate ABI alignment attributes [flang/lib/Optimizer/Dialect/FIROps.cpp:1-175]().

Sources: [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:1-30](), [flang/lib/Optimizer/Dialect/FIROps.cpp:1-175]()

---

## 6. Flang Runtime Library (`flang-rt`)

The `flang-rt` library provides runtime support for Fortran execution, descriptor handling, and accelerator integration.

### Core Capabilities
*   **Descriptor Management**: Routines for allocating, initializing, and destroying Fortran descriptors used by allocatables and pointers [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:20-25]().
*   **CUDA Support**: Interfacing with the CUDA runtime for memory allocation and cooperative kernel launches via runtime registration hooks in `CUFAddConstructor.cpp` and `flang-rt` registration sources [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:20-25]().

Sources: [flang/lib/Optimizer/Transforms/CUDA/CUFAddConstructor.cpp:20-25]()

---

# Page: Supporting Tools and Runtimes

# Supporting Tools and Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-rt/lib/tsan/go/tsan_go.cpp](compiler-rt/lib/tsan/go/tsan_go.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_defs.h](compiler-rt/lib/tsan/rtl/tsan_defs.h)
- [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp](compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp](compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_mman.cpp](compiler-rt/lib/tsan/rtl/tsan_mman.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.cpp](compiler-rt/lib/tsan/rtl/tsan_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.h](compiler-rt/lib/tsan/rtl/tsan_report.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.h](compiler-rt/lib/tsan/rtl/tsan_rtl.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp)
- [compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp](compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp)
- [compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp](compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp)
- [compiler-rt/test/tsan/signal_abort_on_error.cpp](compiler-rt/test/tsan/signal_abort_on_error.cpp)
- [compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp](compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp)
- [lld/Common/CommonLinkerContext.cpp](lld/Common/CommonLinkerContext.cpp)
- [lld/ELF/Arch/ARM.cpp](lld/ELF/Arch/ARM.cpp)
- [lld/ELF/Config.h](lld/ELF/Config.h)
- [lld/ELF/Driver.cpp](lld/ELF/Driver.cpp)
- [lld/ELF/DriverUtils.cpp](lld/ELF/DriverUtils.cpp)
- [lld/ELF/EhFrame.cpp](lld/ELF/EhFrame.cpp)
- [lld/ELF/EhFrame.h](lld/ELF/EhFrame.h)
- [lld/ELF/InputFiles.cpp](lld/ELF/InputFiles.cpp)
- [lld/ELF/InputFiles.h](lld/ELF/InputFiles.h)
- [lld/ELF/InputSection.cpp](lld/ELF/InputSection.cpp)
- [lld/ELF/InputSection.h](lld/ELF/InputSection.h)
- [lld/ELF/LinkerScript.cpp](lld/ELF/LinkerScript.cpp)
- [lld/ELF/MapFile.cpp](lld/ELF/MapFile.cpp)
- [lld/ELF/MarkLive.cpp](lld/ELF/MarkLive.cpp)
- [lld/ELF/Options.td](lld/ELF/Options.td)
- [lld/ELF/OutputSections.cpp](lld/ELF/OutputSections.cpp)
- [lld/ELF/Relocations.cpp](lld/ELF/Relocations.cpp)
- [lld/ELF/SymbolTable.cpp](lld/ELF/SymbolTable.cpp)
- [lld/ELF/SymbolTable.h](lld/ELF/SymbolTable.h)
- [lld/ELF/Symbols.cpp](lld/ELF/Symbols.cpp)
- [lld/ELF/Symbols.h](lld/ELF/Symbols.h)
- [lld/ELF/SyntheticSections.cpp](lld/ELF/SyntheticSections.cpp)
- [lld/ELF/SyntheticSections.h](lld/ELF/SyntheticSections.h)
- [lld/ELF/Writer.cpp](lld/ELF/Writer.cpp)
- [lld/docs/ReleaseNotes.md](lld/docs/ReleaseNotes.md)
- [lld/docs/ld.lld.1](lld/docs/ld.lld.1)
- [lld/test/ELF/common-archive-lookup.s](lld/test/ELF/common-archive-lookup.s)
- [lld/test/ELF/driver.test](lld/test/ELF/driver.test)
- [lld/test/ELF/eh-frame-dynrel-offset.s](lld/test/ELF/eh-frame-dynrel-offset.s)
- [lld/test/ELF/eh-frame-fde-encoding.s](lld/test/ELF/eh-frame-fde-encoding.s)
- [lld/test/ELF/eh-frame-hdr-sdata8.s](lld/test/ELF/eh-frame-hdr-sdata8.s)
- [lld/test/ELF/eh-frame-hdr-zero-range.s](lld/test/ELF/eh-frame-hdr-zero-range.s)
- [lld/test/ELF/eh-frame-merge.s](lld/test/ELF/eh-frame-merge.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata2.s](lld/test/ELF/eh-frame-negative-pcrel-sdata2.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata4.s](lld/test/ELF/eh-frame-negative-pcrel-sdata4.s)
- [lld/test/ELF/invalid-cie-reference.s](lld/test/ELF/invalid-cie-reference.s)
- [lld/test/ELF/invalid/ehframe-broken-relocation.test](lld/test/ELF/invalid/ehframe-broken-relocation.test)
- [lld/test/ELF/keep-data-section-prefix.s](lld/test/ELF/keep-data-section-prefix.s)
- [lld/test/ELF/link-open-file.test](lld/test/ELF/link-open-file.test)
- [lld/test/ELF/linkerscript/nobits-offset.s](lld/test/ELF/linkerscript/nobits-offset.s)
- [lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s](lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/map-file.s](lld/test/ELF/map-file.s)
- [lld/test/ELF/ppc64-long-branch-rel14.s](lld/test/ELF/ppc64-long-branch-rel14.s)
- [lld/test/ELF/randomize-section-padding.test](lld/test/ELF/randomize-section-padding.test)
- [lld/test/ELF/riscv-eh-frame-hdr-zero-range.s](lld/test/ELF/riscv-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/sectionstart.s](lld/test/ELF/sectionstart.s)
- [lld/test/ELF/systemz-gotent-relax-align.s](lld/test/ELF/systemz-gotent-relax-align.s)
- [lld/test/ELF/tls-mismatch.s](lld/test/ELF/tls-mismatch.s)
- [lld/test/ELF/warn-backrefs.s](lld/test/ELF/warn-backrefs.s)
- [lld/test/ELF/why-live.test](lld/test/ELF/why-live.test)
- [lld/test/ELF/wrap-dynamic-debug.test](lld/test/ELF/wrap-dynamic-debug.test)
- [lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s](lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s)
- [lld/test/ELF/x86-64-plt.s](lld/test/ELF/x86-64-plt.s)
- [lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s](lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s)
- [lldb/include/lldb/Host/windows/PseudoConsole.h](lldb/include/lldb/Host/windows/PseudoConsole.h)
- [lldb/include/lldb/Target/Memory.h](lldb/include/lldb/Target/Memory.h)
- [lldb/include/lldb/Target/Process.h](lldb/include/lldb/Target/Process.h)
- [lldb/include/lldb/Target/ThreadPlanStack.h](lldb/include/lldb/Target/ThreadPlanStack.h)
- [lldb/source/API/SBProcess.cpp](lldb/source/API/SBProcess.cpp)
- [lldb/source/Host/windows/ConnectionConPTYWindows.cpp](lldb/source/Host/windows/ConnectionConPTYWindows.cpp)
- [lldb/source/Host/windows/PseudoConsole.cpp](lldb/source/Host/windows/PseudoConsole.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp](lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.h](lldb/source/Plugins/Platform/Windows/PlatformWindows.h)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp)
- [lldb/source/Target/Memory.cpp](lldb/source/Target/Memory.cpp)
- [lldb/source/Target/Process.cpp](lldb/source/Target/Process.cpp)
- [lldb/source/Target/ThreadList.cpp](lldb/source/Target/ThreadList.cpp)
- [lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp](lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp)
- [lldb/source/Target/ThreadPlanStack.cpp](lldb/source/Target/ThreadPlanStack.cpp)
- [lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py](lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py](lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py](lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py)
- [lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml](lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c)
- [lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py](lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py)
- [lldb/test/API/python_api/process/address-masks/TestAddressMasks.py](lldb/test/API/python_api/process/address-masks/TestAddressMasks.py)
- [lldb/unittests/Target/CMakeLists.txt](lldb/unittests/Target/CMakeLists.txt)
- [lldb/unittests/Target/MemoryTest.cpp](lldb/unittests/Target/MemoryTest.cpp)
- [lldb/unittests/Target/ThreadPlanStackTest.cpp](lldb/unittests/Target/ThreadPlanStackTest.cpp)
- [llvm/docs/DynamicDebugging.md](llvm/docs/DynamicDebugging.md)
- [llvm/include/llvm/Support/Compiler.h](llvm/include/llvm/Support/Compiler.h)
- [llvm/include/llvm/Support/FileOutputBuffer.h](llvm/include/llvm/Support/FileOutputBuffer.h)
- [llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp](llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp)
- [llvm/lib/Support/FileOutputBuffer.cpp](llvm/lib/Support/FileOutputBuffer.cpp)
- [llvm/unittests/Support/FileOutputBufferTest.cpp](llvm/unittests/Support/FileOutputBufferTest.cpp)
- [orc-rt/CMakeLists.txt](orc-rt/CMakeLists.txt)
- [orc-rt/include/CMakeLists.txt](orc-rt/include/CMakeLists.txt)
- [orc-rt/include/orc-rt-c/bedrock/Session.h](orc-rt/include/orc-rt-c/bedrock/Session.h)
- [orc-rt/include/orc-rt-c/config.h.in](orc-rt/include/orc-rt-c/config.h.in)
- [orc-rt/include/orc-rt-c/support/Compiler.h](orc-rt/include/orc-rt-c/support/Compiler.h)
- [orc-rt/include/orc-rt-c/support/LogLevel.h](orc-rt/include/orc-rt-c/support/LogLevel.h)
- [orc-rt/include/orc-rt-c/support/Logging.h](orc-rt/include/orc-rt-c/support/Logging.h)
- [orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h](orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h)
- [orc-rt/include/orc-rt-internal/support/Environment.h](orc-rt/include/orc-rt-internal/support/Environment.h)
- [orc-rt/include/orc-rt-internal/support/sys/CacheControl.h](orc-rt/include/orc-rt-internal/support/sys/CacheControl.h)
- [orc-rt/include/orc-rt-internal/support/sys/Errno.h](orc-rt/include/orc-rt-internal/support/sys/Errno.h)
- [orc-rt/include/orc-rt-internal/tools/OptionParser.h](orc-rt/include/orc-rt-internal/tools/OptionParser.h)
- [orc-rt/include/orc-rt/connect-tcp/TCPConnector.h](orc-rt/include/orc-rt/connect-tcp/TCPConnector.h)
- [orc-rt/include/orc-rt/support/BitmaskEnum.h](orc-rt/include/orc-rt/support/BitmaskEnum.h)
- [orc-rt/include/orc-rt/support/Compiler.h](orc-rt/include/orc-rt/support/Compiler.h)
- [orc-rt/include/orc-rt/support/ExecutorAddress.h](orc-rt/include/orc-rt/support/ExecutorAddress.h)
- [orc-rt/include/orc-rt/support/Mangling.h](orc-rt/include/orc-rt/support/Mangling.h)
- [orc-rt/include/orc-rt/support/bit.h](orc-rt/include/orc-rt/support/bit.h)
- [orc-rt/lib/bedrock/CMakeLists.txt](orc-rt/lib/bedrock/CMakeLists.txt)
- [orc-rt/lib/bedrock/GDBJITRegistrar.cpp](orc-rt/lib/bedrock/GDBJITRegistrar.cpp)
- [orc-rt/lib/connect-socket/CMakeLists.txt](orc-rt/lib/connect-socket/CMakeLists.txt)
- [orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp](orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp)
- [orc-rt/lib/connect-tcp/CMakeLists.txt](orc-rt/lib/connect-tcp/CMakeLists.txt)
- [orc-rt/lib/connect-tcp/TCPConnectConnector.cpp](orc-rt/lib/connect-tcp/TCPConnectConnector.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp](orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.h](orc-rt/lib/connect-tcp/TCPConnectorHelpers.h)
- [orc-rt/lib/connect-tcp/TCPListenConnector.cpp](orc-rt/lib/connect-tcp/TCPListenConnector.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp)
- [orc-rt/lib/connect/CMakeLists.txt](orc-rt/lib/connect/CMakeLists.txt)
- [orc-rt/lib/support/CMakeLists.txt](orc-rt/lib/support/CMakeLists.txt)
- [orc-rt/test/tools/CMakeLists.txt](orc-rt/test/tools/CMakeLists.txt)
- [orc-rt/test/tools/orc-rt-log-check.cpp](orc-rt/test/tools/orc-rt-log-check.cpp)
- [orc-rt/test/tools/orc-rt-process-info-check.cpp](orc-rt/test/tools/orc-rt-process-info-check.cpp)
- [orc-rt/test/unit/CMakeLists.txt](orc-rt/test/unit/CMakeLists.txt)
- [orc-rt/test/unit/support/CAPICompileTest.c](orc-rt/test/unit/support/CAPICompileTest.c)
- [orc-rt/test/unit/support/CompilerTest.cpp](orc-rt/test/unit/support/CompilerTest.cpp)
- [orc-rt/test/unit/support/LoggingTest.cpp](orc-rt/test/unit/support/LoggingTest.cpp)
- [orc-rt/test/unit/support/ManglingTest.cpp](orc-rt/test/unit/support/ManglingTest.cpp)
- [orc-rt/test/unit/tools/OptionParserTest.cpp](orc-rt/test/unit/tools/OptionParserTest.cpp)
- [orc-rt/tools/ogre/CMakeLists.txt](orc-rt/tools/ogre/CMakeLists.txt)
- [orc-rt/tools/ogre/ogre.cpp](orc-rt/tools/ogre/ogre.cpp)

</details>



The LLVM project extends beyond the core compiler and optimizer, providing a comprehensive ecosystem of tools and runtime libraries required for modern software development. These components handle everything from final binary generation and debugging to post-link optimization, standard libraries, and high-performance parallel or heterogeneous execution, orchestrated via the top-level runtimes build infrastructure.

### LLD Linker
LLD is a high-performance linker that acts as a drop-in replacement for system linkers. It is designed for speed and supports multiple binary formats including ELF, COFF, MachO, and WebAssembly. The linker architecture is divided into target-independent logic and architecture-specific backends. For example, the ELF linker manages relocation processing and synthetic sections like `GnuPropertySection` [lld/ELF/SyntheticSections.cpp:148-191]() and `EhFrameSection` [lld/ELF/SyntheticSections.h:45-67](), driven by the main driver logic [lld/ELF/Driver.cpp:1-176]().

For details, see [LLD Linker](#8.1).

Sources: [lld/ELF/SyntheticSections.cpp:148-191](), [lld/ELF/SyntheticSections.h:45-67](), [lld/ELF/Driver.cpp:1-176]()

### LLDB Debugger
LLDB is a next-generation debugger built as a set of reusable components. It leverages the Clang AST for expression evaluation and type resolution. LLDB provides a robust platform abstraction layer to handle OS-specific process and symbol management. The core `Process` class [lldb/include/lldb/Target/Process.h:1-200]() and its implementation [lldb/source/Target/Process.cpp:1-186]() manage the debuggee's state, including memory, threads, and breakpoints, with protocol plugins like `ProcessGDBRemote` [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201](). It also includes a Debug Adapter Protocol (DAP) server (`lldb-dap`) for integration with modern IDEs.

For details, see [LLDB Debugger](#8.2).

Sources: [lldb/include/lldb/Target/Process.h:1-200](), [lldb/source/Target/Process.cpp:1-186](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201]()

### Compiler-RT: Sanitizers and Builtins
The `compiler-rt` project provides low-level target-specific hooks and runtime libraries. This includes the "Sanitizers" (ASan, MSan, TSan, HWASan, UBSan, etc.) which detect memory errors and data races at runtime. For example, ThreadSanitizer (`TSan`) implements report formatting and stack symbolization via `SymbolizeStack` in `tsan_rtl_report.cpp` [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136]() and POSIX interceptors in `tsan_interceptors_posix.cpp` [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202](). Additionally, it contains the `builtins` library, which provides generic and architecture-optimized implementations for core runtime functions.

For details, see [Compiler-RT: Sanitizers and Runtime Libraries](#8.3).

Sources: [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136](), [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202]()

### libcxx and libcxxabi: C++ Standard Library
LLVM's C++ standard library, `libc++`, is a high-performance implementation of the C++ standard. It is modularized into headers to improve compilation times and follows a strict ABI policy. The project also includes `libc++abi` for low-level features like exception handling and demangling, and `libunwind` for stack unwinding, all managed under the runtimes infrastructure.

For details, see [libcxx and libcxxabi: C++ Standard Library](#8.4).

Sources: [orc-rt/lib/bedrock/CMakeLists.txt:1-110]()

### BOLT Post-Link Optimizer
BOLT (Binary Optimization and Layout Tool) is a post-link optimizer that reorders code within a binary based on execution profiles to improve cache utilization and branch prediction. It operates on a rewriting pipeline, transforming functions into `BinaryFunction` objects stored in a `BinaryContext` to apply advanced optimization passes like identical code folding and long jump relaxation.

For details, see [BOLT Post-Link Optimizer](#8.5).

Sources: [orc-rt/tools/ogre/ogre.cpp:1-176]()

### OpenMP Runtime and Offload Infrastructure
The OpenMP implementation provides a runtime library (`libomp`) for multi-threaded execution on CPUs and an "offload" infrastructure for GPU execution. The offload system supports AMDGPU, CUDA, and Level Zero through a plugin architecture and `liboffload`. The `OMPIRBuilder` handles the generation of OpenMP-specific LLVM IR to ensure efficient execution on heterogeneous systems.

For details, see [OpenMP Runtime and Offload Infrastructure](#8.6).

Sources: [orc-rt/include/CMakeLists.txt:1-112]()

### libclc, ORC JIT Runtime, libsycl, and Polly
This section covers specialized runtimes and optimization tools:
*   **libclc**: An implementation of the OpenCL C standard library for GPU targets like AMDGPU, NVPTX, and SPIR-V.
*   **ORC JIT**: A modular JIT infrastructure (`orc-rt`) for on-request compilation of LLVM IR, structured around bedrock services (`Session`, `SimpleNativeMemoryMap`, `NativeDylibManager`, `ThreadPoolRunner`) [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), Simple Packed Serialization (SPS), and tools like the ORC Generic Runtime Environment (`ogre`) [orc-rt/tools/ogre/ogre.cpp:1-176]() and `OrcRTUnitTests` [orc-rt/test/unit/CMakeLists.txt:1-193]().
*   **libsycl**: The SYCL 2020 runtime library implementation.
*   **Polly**: A polyhedral loop optimizer that performs advanced loop transformations to improve data locality and parallelism.

For details, see [libclc, ORC JIT Runtime, libsycl, and Polly](#8.7).

Sources: [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), [orc-rt/tools/ogre/ogre.cpp:1-176](), [orc-rt/test/unit/CMakeLists.txt:1-193](), [orc-rt/include/CMakeLists.txt:1-112]()

---

## Tooling Interaction Overview

The following diagram illustrates how these supporting tools interact during the lifecycle of a program, from linking to post-link optimization and debugging.

### Lifecycle of an LLVM-based Binary
```mermaid
graph TD
    subgraph "Build_Time"
        OBJ["Object_Files_(.o)" ] --> LLD["lld::elf::link"]
        LLD --> BIN["Linked_Binary"]
    end

    subgraph "Post_Link"
        BIN --> BOLT["bolt::RewriteInstance"]
        PROF["Profile_Data"] --> BOLT
        BOLT --> OPT_BIN["Optimized_Binary"]
    end

    subgraph "Runtime"
        OPT_BIN --> CR["compiler-rt_Sanitizers"]
        OPT_BIN --> ORCRT["orc_rt::Session"]
        OPT_BIN --> OMP["OpenMP_/_Offload"]
    end

    subgraph "Debugging"
        OPT_BIN --> LLDB["lldb_private::Process"]
        LLDB -- "DWARF" --> SYM["Symbol_File"]
    end

    style LLD stroke-width:2px
    style LLDB stroke-width:2px
    style BOLT stroke-width:2px
```
Sources: [lld/ELF/Driver.cpp:1-176](), [orc-rt/tools/ogre/ogre.cpp:1-176]()

---

## System Entities to Code Mapping

This table and diagram bridge high-level system components to their primary implementation files and configurations.

| System Component | Core Code Entity | Primary Location |
| :--- | :--- | :--- |
| **LLD ELF Driver** | `lld::elf::link` | [lld/ELF/Driver.cpp:1-176]() |
| **LLD Synthetic Sections** | `GnuPropertySection` | [lld/ELF/SyntheticSections.cpp:148-191]() |
| **LLDB Process Abstraction** | `lldb_private::Process` | [lldb/include/lldb/Target/Process.h:1-200]() |
| **GDB-Remote Process Plugin** | `lldb_private::process_gdb_remote::ProcessGDBRemote` | [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201]() |
| **ThreadSanitizer Reports** | `__tsan::SymbolizeStack` | [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136]() |
| **ORC JIT Runtime Bedrock** | `orc_rt::Session` | [orc-rt/lib/bedrock/CMakeLists.txt:1-110]() |
| **ORC Generic Runtime Environment** | `ogre` tool | [orc-rt/tools/ogre/ogre.cpp:1-176]() |

### Code Entity Relationship Diagram
```mermaid
graph LR
    subgraph "Linker_Space"
        Driver["lld/ELF/Driver.cpp::link"]
        Synth["lld/ELF/SyntheticSections.cpp::GnuPropertySection"]
    end

    subgraph "Debugger_Space"
        ProcH["lldb/include/lldb/Target/Process.h::Process"]
        ProcCPP["lldb/source/Target/Process.cpp::Process"]
        GDBRemote["lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp::ProcessGDBRemote"]
    end

    subgraph "Sanitizer_Space"
        TsanReport["compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp::SymbolizeStack"]
        TsanInter["compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp"]
    end

    subgraph "ORC_JIT_Space"
        Bedrock["orc-rt/lib/bedrock/CMakeLists.txt::orc-rt-bedrock"]
        Ogre["orc-rt/tools/ogre/ogre.cpp::main"]
    end

    Driver -- "Constructs" --> Synth
    ProcH -- "Implemented_by" --> ProcCPP
    ProcCPP -- "Delegates_To" --> GDBRemote
    TsanReport -- "Uses" --> TsanInter
    Ogre -- "Initializes" --> Bedrock
```
Sources: [lld/ELF/Driver.cpp:1-176](), [lld/ELF/SyntheticSections.cpp:148-191](), [lldb/include/lldb/Target/Process.h:1-200](), [lldb/source/Target/Process.cpp:1-186](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201](), [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136](), [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202](), [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), [orc-rt/tools/ogre/ogre.cpp:1-176]()

---

# Page: LLD Linker

# LLD Linker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lld/Common/CommonLinkerContext.cpp](lld/Common/CommonLinkerContext.cpp)
- [lld/ELF/Arch/ARM.cpp](lld/ELF/Arch/ARM.cpp)
- [lld/ELF/Config.h](lld/ELF/Config.h)
- [lld/ELF/Driver.cpp](lld/ELF/Driver.cpp)
- [lld/ELF/DriverUtils.cpp](lld/ELF/DriverUtils.cpp)
- [lld/ELF/EhFrame.cpp](lld/ELF/EhFrame.cpp)
- [lld/ELF/EhFrame.h](lld/ELF/EhFrame.h)
- [lld/ELF/InputFiles.cpp](lld/ELF/InputFiles.cpp)
- [lld/ELF/InputFiles.h](lld/ELF/InputFiles.h)
- [lld/ELF/InputSection.cpp](lld/ELF/InputSection.cpp)
- [lld/ELF/InputSection.h](lld/ELF/InputSection.h)
- [lld/ELF/LinkerScript.cpp](lld/ELF/LinkerScript.cpp)
- [lld/ELF/MapFile.cpp](lld/ELF/MapFile.cpp)
- [lld/ELF/MarkLive.cpp](lld/ELF/MarkLive.cpp)
- [lld/ELF/Options.td](lld/ELF/Options.td)
- [lld/ELF/OutputSections.cpp](lld/ELF/OutputSections.cpp)
- [lld/ELF/Relocations.cpp](lld/ELF/Relocations.cpp)
- [lld/ELF/SymbolTable.cpp](lld/ELF/SymbolTable.cpp)
- [lld/ELF/SymbolTable.h](lld/ELF/SymbolTable.h)
- [lld/ELF/Symbols.cpp](lld/ELF/Symbols.cpp)
- [lld/ELF/Symbols.h](lld/ELF/Symbols.h)
- [lld/ELF/SyntheticSections.cpp](lld/ELF/SyntheticSections.cpp)
- [lld/ELF/SyntheticSections.h](lld/ELF/SyntheticSections.h)
- [lld/ELF/Writer.cpp](lld/ELF/Writer.cpp)
- [lld/docs/ReleaseNotes.md](lld/docs/ReleaseNotes.md)
- [lld/docs/ld.lld.1](lld/docs/ld.lld.1)
- [lld/test/ELF/common-archive-lookup.s](lld/test/ELF/common-archive-lookup.s)
- [lld/test/ELF/driver.test](lld/test/ELF/driver.test)
- [lld/test/ELF/eh-frame-dynrel-offset.s](lld/test/ELF/eh-frame-dynrel-offset.s)
- [lld/test/ELF/eh-frame-fde-encoding.s](lld/test/ELF/eh-frame-fde-encoding.s)
- [lld/test/ELF/eh-frame-hdr-sdata8.s](lld/test/ELF/eh-frame-hdr-sdata8.s)
- [lld/test/ELF/eh-frame-hdr-zero-range.s](lld/test/ELF/eh-frame-hdr-zero-range.s)
- [lld/test/ELF/eh-frame-merge.s](lld/test/ELF/eh-frame-merge.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata2.s](lld/test/ELF/eh-frame-negative-pcrel-sdata2.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata4.s](lld/test/ELF/eh-frame-negative-pcrel-sdata4.s)
- [lld/test/ELF/invalid-cie-reference.s](lld/test/ELF/invalid-cie-reference.s)
- [lld/test/ELF/invalid/ehframe-broken-relocation.test](lld/test/ELF/invalid/ehframe-broken-relocation.test)
- [lld/test/ELF/keep-data-section-prefix.s](lld/test/ELF/keep-data-section-prefix.s)
- [lld/test/ELF/link-open-file.test](lld/test/ELF/link-open-file.test)
- [lld/test/ELF/linkerscript/nobits-offset.s](lld/test/ELF/linkerscript/nobits-offset.s)
- [lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s](lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/map-file.s](lld/test/ELF/map-file.s)
- [lld/test/ELF/ppc64-long-branch-rel14.s](lld/test/ELF/ppc64-long-branch-rel14.s)
- [lld/test/ELF/randomize-section-padding.test](lld/test/ELF/randomize-section-padding.test)
- [lld/test/ELF/riscv-eh-frame-hdr-zero-range.s](lld/test/ELF/riscv-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/sectionstart.s](lld/test/ELF/sectionstart.s)
- [lld/test/ELF/systemz-gotent-relax-align.s](lld/test/ELF/systemz-gotent-relax-align.s)
- [lld/test/ELF/tls-mismatch.s](lld/test/ELF/tls-mismatch.s)
- [lld/test/ELF/warn-backrefs.s](lld/test/ELF/warn-backrefs.s)
- [lld/test/ELF/why-live.test](lld/test/ELF/why-live.test)
- [lld/test/ELF/wrap-dynamic-debug.test](lld/test/ELF/wrap-dynamic-debug.test)
- [lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s](lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s)
- [lld/test/ELF/x86-64-plt.s](lld/test/ELF/x86-64-plt.s)
- [lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s](lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s)
- [llvm/docs/DynamicDebugging.md](llvm/docs/DynamicDebugging.md)
- [llvm/include/llvm/Support/Compiler.h](llvm/include/llvm/Support/Compiler.h)
- [llvm/include/llvm/Support/FileOutputBuffer.h](llvm/include/llvm/Support/FileOutputBuffer.h)
- [llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp](llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp)
- [llvm/lib/Support/FileOutputBuffer.cpp](llvm/lib/Support/FileOutputBuffer.cpp)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info.test)
- [llvm/test/tools/llvm-readobj/ELF/stack-sizes.test](llvm/test/tools/llvm-readobj/ELF/stack-sizes.test)
- [llvm/tools/llvm-readobj/ELFDumper.cpp](llvm/tools/llvm-readobj/ELFDumper.cpp)
- [llvm/unittests/Support/FileOutputBufferTest.cpp](llvm/unittests/Support/FileOutputBufferTest.cpp)

</details>



The LLD linker is a high-performance, drop-in replacement linker from the LLVM project, designed to outperform traditional system linkers like GNU `ld` or MSVC `link.exe`. It supports multiple binary formats including ELF (Unix/Linux), COFF (Windows), Mach-O (macOS/iOS), and WebAssembly.

---

## 1. ELF Linker Architecture and Driver

The ELF linker utilizes a multi-pass, parallel architecture implemented across several core modules (`lld/ELF/`) to resolve symbols, scan relocations, manage input sections, and write out finalized binaries. The entry point and command-line parsing are driven by `link()` in `lld/ELF/Driver.cpp` `[lld/ELF/Driver.cpp:129-141]()`.

### 1.1 Input Section and Object File Handling
Input files (`ObjFile`, `SharedFile`, `BitcodeFile`) are parsed into internal representations. Sections are represented by `InputSectionBase` and its subclasses (`InputSection`, `MergeInputSection`, `EhInputSection`) `[lld/ELF/InputSection.h]()`.
*   **Decompression**: Compressed sections (e.g., via `SHF_COMPRESSED`) are detected in `InputSectionBase::InputSectionBase()` and decompressed using Zlib or Zstd `[lld/ELF/InputSection.cpp:82-85, 122-139]()`.
*   **Crel/Rela Handling**: Modern ELF Crel compressed relocations are decoded into standard `Rela` entries on-demand via `InputSectionBase::relsOrRelas()` `[lld/ELF/InputSection.cpp:142-174]()`.

```mermaid
graph TD
    subgraph "Driver & Context"
        DRIVER["lld::elf::link (Driver.cpp)"]
        CTX["Ctx (Config.h)"]
    end

    subgraph "Input Processing"
        OBJ["ObjFile (InputFiles.h)"]
        SEC["InputSectionBase (InputSection.h)"]
        DECOMP["decompressAux (InputSection.cpp)"]
    end

    subgraph "Symbol Resolution"
        SYMTAB["SymbolTable (SymbolTable.cpp)"]
        SYM_INS["SymbolTable::insert (SymbolTable.cpp)"]
    end

    DRIVER --> CTX
    CTX --> OBJ
    OBJ --> SEC
    SEC --> DECOMP
    SEC --> SYMTAB
    SYMTAB --> SYM_INS
```
Sources: `[lld/ELF/Driver.cpp:129-141](), [lld/ELF/InputSection.cpp:82-139](), [lld/ELF/SymbolTable.cpp:73-105]()`.

---

## 2. Relocation Processing and Scanning

Relocation processing in LLD is split into a multi-phase pipeline:
1.  **Scanning (`scanRelocations`)**: Iterates over all input sections, examining relocations to determine what auxiliary structures (such as GOT entries, PLT entries, TLS descriptors, or dynamic relocations) are needed `[lld/ELF/Relocations.cpp:1-26]()`.
2.  **Application (`InputSection::writeTo`)**: Evaluates the final addresses and writes relocated values back into the section buffer.

### 2.1 Relocation Expressions (`RelExpr`)
Target-independent relocation semantics are abstracted using the `RelExpr` enum (e.g., `R_ABS`, `R_PC`, `R_GOT`) `[lld/ELF/Relocations.cpp:131-152]()`. Functions like `needsGot()` and `needsPlt()` decide whether an indirection via a global offset table or procedure linkage table is required `[lld/ELF/Relocations.cpp:132-143]()`.

```mermaid
classDiagram
    class TargetInfo {
        <<abstract>>
        +relocate(loc, rel, val) void
        +getRelExpr(type, s, loc) RelExpr
        +writePltHeader(buf) void
        +scanSection(sec) void
    }
    class Relocation {
        +uint32_t Type
        +uint32_t Symbol
        +uint64_t Offset
        +int64_t Addend
    }
    class InputSectionBase {
        +SmallVector~Relocation, 0~ relocations
        +relsOrRelas() RelsOrRelas
    }
    TargetInfo --> Relocation : "evaluates"
    InputSectionBase --> Relocation : "contains"
```
Sources: `[lld/ELF/Relocations.cpp:1-26](), [lld/ELF/InputSection.cpp:142-174]()`.

---

## 3. Synthetic Sections and EhFrame Handling

Synthetic sections represent linker-created data chunks designed as input sections so they can participate fully in linker script placement and ordering `[lld/ELF/SyntheticSections.h:9-18]()`.

### 3.1 EhFrame Handling (`.eh_frame` and `.eh_frame_hdr`)
*   **`EhFrameSection`**: Manages DWARF call frame information. It parses CIE and FDE records, deduplicates Common Information Entries (CIEs), and drops dead FDEs during garbage collection via `isFdeLive()` `[lld/ELF/SyntheticSections.h:50-67]()`.
*   **`EhFrameHeader`**: Generates a binary search table (`.eh_frame_hdr`) covered by the `PT_GNU_EH_FRAME` program header segment, allowing runtime unwinders (such as `dl_iterate_phdr`) to locate FDEs efficiently `[lld/ELF/SyntheticSections.h:69-91]()`.

| Section | Class Name | Purpose |
| :--- | :--- | :--- |
| `.got` | `GotSection` | Manages Global Offset Table entries, TLS pointers, and authenticated pointer entries `[lld/ELF/SyntheticSections.h:93-131]()`. |
| `.eh_frame` | `EhFrameSection` | Collects, deduplicates, and filters DWARF unwind info `[lld/ELF/SyntheticSections.h:50-67]()`. |
| `.eh_frame_hdr` | `EhFrameHeader` | Binary search acceleration table for exception unwinding `[lld/ELF/SyntheticSections.h:69-91]()`. |
| `.comment` | `createCommentSection` | Embeds the LLD version string for inspection via `readelf --string-dump .comment` `[lld/ELF/SyntheticSections.cpp:85-91]()`. |
| `.note.gnu.property` | `GnuPropertySection` | Merges processor-specific feature flags (e.g., x86 IBT/Shadow Stack, AArch64 Pauth, RISC-V features) by computing the logical AND across input files `[lld/ELF/SyntheticSections.cpp:143-191]()`. |

Sources: `[lld/ELF/SyntheticSections.cpp:85-191](), [lld/ELF/SyntheticSections.h:50-148]()`.

---

## 4. Thunks and Jump Management

When branch instructions exceed their architecture-specific displacement limits (e.g., out-of-range PC-relative jumps), LLD inserts `Thunk` objects to act as intermediate trampolines.

### 4.1 Thunk Architecture
*   **`Thunk`**: Base class defining virtual hooks for size calculation (`getSize()`), code emission (`writeTo()`), and symbol population `[lld/ELF/Thunks.h]`().
*   **`ThunkCreator`**: Manages multi-pass placement and collision resolution, inserting `ThunkSection` instances during `finalizeAddressDependentContent()` in the `Writer` pipeline `[lld/ELF/Writer.cpp:89-90]()`.
*   **Branch Target Identification**: Supports specialized landing pads and stubs for architectures enforcing strict control-flow integrity (e.g., AArch64 BTI) `[lld/ELF/Thunks.h]()`.

Sources: `[lld/ELF/Thunks.h](), [lld/ELF/Writer.cpp:89-90]()`.

---

## 5. Architecture-Specific Backends

LLD abstracts target particulars behind the `TargetInfo` interface. Major backends customize relocation resolution, relaxation, and stub generation.

### 5.1 RISC-V Backend
The RISC-V backend implements instruction relaxation (e.g., compressing `AUIPC`/`JALR` pairs into direct jumps where possible), handles `R_RISCV_HI20` and `R_RISCV_PCREL_HI20` relocations, and validates ELF header attributes and ISA extensions `[lld/ELF/Arch/RISCV.cpp]()`.

### 5.2 X86 Backend
Focuses on high-throughput relocation processing, GOT PC-relative relaxations, and merging `.note.gnu.property` notes for x86-64 CET (Control-flow Enforcement Technology) features `[lld/ELF/SyntheticSections.cpp:154-158]()`.

### 5.3 AArch64 Backend
Implements ARM64-specific errata fixes (`AArch64ErrataFix.cpp`), Pointer Authentication (PAC) ABI signing information via `GnuPropertySection`, and Branch Target Identification (BTI) padding `[lld/ELF/SyntheticSections.cpp:159-161]()`.

### 5.4 PPC64 Backend
Manages the 64-bit PowerPC Table of Contents (TOC), linking `.got`, `.toc`, and `.sdata` sections around the `.TOC.` base symbol, alongside specialized call stub generation `[lld/ELF/Writer.cpp:173-189]()`.

Sources: `[lld/ELF/Arch/RISCV.cpp](), [lld/ELF/SyntheticSections.cpp:154-191](), [lld/ELF/Writer.cpp:173-189]()`.

---

## 6. COFF, MachO, and WebAssembly Linkers

In addition to ELF, LLD includes complete linker implementations for other object formats:
*   **COFF Linker (`lld-link`)**: Targets Windows PE/COFF files, supporting MSVC-compatible command-line syntax, resource files (`.res`), export definition files, and incremental linking metadata.
*   **Mach-O Linker**: Targets Apple platforms (macOS/iOS), handling compact unwind tables, Objective-C selector/class list merging, branch islands for far calls, and ARM64 pointer authentication.
*   **WebAssembly Linker**: Processes `.wasm` object files, performing symbol resolution across modules, managing linear memory boundaries, table offsets, and importing/exporting native functions for WebAssembly runtimes.

Sources: `[lld/ELF/Driver.cpp:129-141]()`.

---

# Page: LLDB Debugger

# LLDB Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lldb/bindings/interface/SBValueDocstrings.i](lldb/bindings/interface/SBValueDocstrings.i)
- [lldb/docs/resources/formatterbytecode.md](lldb/docs/resources/formatterbytecode.md)
- [lldb/examples/python/formatter_bytecode.py](lldb/examples/python/formatter_bytecode.py)
- [lldb/include/lldb/API/SBExpressionOptions.h](lldb/include/lldb/API/SBExpressionOptions.h)
- [lldb/include/lldb/API/SBValue.h](lldb/include/lldb/API/SBValue.h)
- [lldb/include/lldb/DataFormatters/FormatterBytecode.def](lldb/include/lldb/DataFormatters/FormatterBytecode.def)
- [lldb/include/lldb/DataFormatters/FormatterBytecode.h](lldb/include/lldb/DataFormatters/FormatterBytecode.h)
- [lldb/include/lldb/DataFormatters/TypeSummary.h](lldb/include/lldb/DataFormatters/TypeSummary.h)
- [lldb/include/lldb/DataFormatters/TypeSynthetic.h](lldb/include/lldb/DataFormatters/TypeSynthetic.h)
- [lldb/include/lldb/Host/windows/PseudoConsole.h](lldb/include/lldb/Host/windows/PseudoConsole.h)
- [lldb/include/lldb/Interpreter/Interfaces/ScriptedSyntheticChildrenInterface.h](lldb/include/lldb/Interpreter/Interfaces/ScriptedSyntheticChildrenInterface.h)
- [lldb/include/lldb/Target/Memory.h](lldb/include/lldb/Target/Memory.h)
- [lldb/include/lldb/Target/Process.h](lldb/include/lldb/Target/Process.h)
- [lldb/include/lldb/Target/RegisterTypeBuilder.h](lldb/include/lldb/Target/RegisterTypeBuilder.h)
- [lldb/include/lldb/Target/ThreadPlanStack.h](lldb/include/lldb/Target/ThreadPlanStack.h)
- [lldb/include/module.modulemap](lldb/include/module.modulemap)
- [lldb/source/API/SBProcess.cpp](lldb/source/API/SBProcess.cpp)
- [lldb/source/API/SBTypeFilter.cpp](lldb/source/API/SBTypeFilter.cpp)
- [lldb/source/API/SBValue.cpp](lldb/source/API/SBValue.cpp)
- [lldb/source/DataFormatters/FormatterBytecode.cpp](lldb/source/DataFormatters/FormatterBytecode.cpp)
- [lldb/source/DataFormatters/FormatterSection.cpp](lldb/source/DataFormatters/FormatterSection.cpp)
- [lldb/source/DataFormatters/TypeSummary.cpp](lldb/source/DataFormatters/TypeSummary.cpp)
- [lldb/source/DataFormatters/TypeSynthetic.cpp](lldb/source/DataFormatters/TypeSynthetic.cpp)
- [lldb/source/Host/windows/ConnectionConPTYWindows.cpp](lldb/source/Host/windows/ConnectionConPTYWindows.cpp)
- [lldb/source/Host/windows/PseudoConsole.cpp](lldb/source/Host/windows/PseudoConsole.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp](lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.h](lldb/source/Plugins/Platform/Windows/PlatformWindows.h)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h)
- [lldb/source/Plugins/ScriptInterpreter/Python/Interfaces/ScriptedSyntheticChildrenPythonInterface.cpp](lldb/source/Plugins/ScriptInterpreter/Python/Interfaces/ScriptedSyntheticChildrenPythonInterface.cpp)
- [lldb/source/Plugins/ScriptInterpreter/Python/Interfaces/ScriptedSyntheticChildrenPythonInterface.h](lldb/source/Plugins/ScriptInterpreter/Python/Interfaces/ScriptedSyntheticChildrenPythonInterface.h)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp)
- [lldb/source/Target/Memory.cpp](lldb/source/Target/Memory.cpp)
- [lldb/source/Target/Process.cpp](lldb/source/Target/Process.cpp)
- [lldb/source/Target/ThreadList.cpp](lldb/source/Target/ThreadList.cpp)
- [lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp](lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp)
- [lldb/source/Target/ThreadPlanStack.cpp](lldb/source/Target/ThreadPlanStack.cpp)
- [lldb/source/ValueObject/ValueObjectSynthetic.cpp](lldb/source/ValueObject/ValueObjectSynthetic.cpp)
- [lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/Makefile](lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/Makefile)
- [lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/TestCreateValueFromExpression.py](lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/TestCreateValueFromExpression.py)
- [lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/main.cpp](lldb/test/API/commands/frame/var-dil/expr/CreateValueFromExpression/main.cpp)
- [lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py](lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py](lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py](lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py)
- [lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml](lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c)
- [lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py](lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py)
- [lldb/test/API/python_api/formatters/TestFormattersSBAPI.py](lldb/test/API/python_api/formatters/TestFormattersSBAPI.py)
- [lldb/test/API/python_api/process/address-masks/TestAddressMasks.py](lldb/test/API/python_api/process/address-masks/TestAddressMasks.py)
- [lldb/test/API/python_api/watchpoint/TestSetWatchpoint.py](lldb/test/API/python_api/watchpoint/TestSetWatchpoint.py)
- [lldb/test/API/python_api/watchpoint/main.c](lldb/test/API/python_api/watchpoint/main.c)
- [lldb/test/Shell/ScriptInterpreter/Python/Inputs/FormatterBytecode/RigidArrayLLDBFormatterC.txt](lldb/test/Shell/ScriptInterpreter/Python/Inputs/FormatterBytecode/RigidArrayLLDBFormatterC.txt)
- [lldb/test/Shell/ScriptInterpreter/Python/Inputs/FormatterBytecode/RigidArrayLLDBFormatterSwift.txt](lldb/test/Shell/ScriptInterpreter/Python/Inputs/FormatterBytecode/RigidArrayLLDBFormatterSwift.txt)
- [lldb/unittests/DataFormatter/FormatterBytecodeTest.cpp](lldb/unittests/DataFormatter/FormatterBytecodeTest.cpp)
- [lldb/unittests/DataFormatter/FormatterSectionTest.cpp](lldb/unittests/DataFormatter/FormatterSectionTest.cpp)
- [lldb/unittests/Target/CMakeLists.txt](lldb/unittests/Target/CMakeLists.txt)
- [lldb/unittests/Target/MemoryTest.cpp](lldb/unittests/Target/MemoryTest.cpp)
- [lldb/unittests/Target/ThreadPlanStackTest.cpp](lldb/unittests/Target/ThreadPlanStackTest.cpp)

</details>



The LLDB debugger provides the high-performance debugging infrastructure for the LLVM project. It is designed as a modular library set leveraging existing LLVM components, such as the Clang AST for type resolution and the LLVM disassembler for instruction inspection.

---

## 1. Target/Process Abstraction Layer and GDB-Remote Plugin

LLDB separates debugging concerns into abstract layers: `Target` represents the static program state, symbols, and breakpoints; `Process` manages the execution lifetime, memory, and threads of a running inferior process [lldb/include/lldb/Target/Process.h:100-101](), [lldb/source/Target/Process.cpp:116-117]().

*   **Target (`Target`)**: Manages executable modules, section load addresses (`SectionLoadList`), breakpoints (`BreakpointList`), watchpoints (`WatchpointList`), and source-mapping configurations [lldb/include/lldb/Target/Target.h:181-190](), [lldb/source/Target/Target.cpp:180-188]().
*   **Process (`Process`)**: A base class controlling process state (`eStateRunning`, `eStateStopped`), thread lists, virtual memory reads/writes, and signal handling. It also manages a `MemoryCache` for efficient memory access [lldb/include/lldb/Target/Process.h:100-101](), [lldb/source/Target/Process.cpp:116-117](). The `MemoryCache` uses a two-level caching scheme (`m_L1_cache` and `m_L2_cache`) to store recently accessed memory regions [lldb/source/Target/Memory.cpp:116-117]().
*   **ProcessGDBRemote (`ProcessGDBRemote`)**: A concrete plugin implementing the GDB remote serial protocol client. It manages network/file descriptor connections via `GDBRemoteCommunicationClient`, packet timeouts, multi-register caching, and multi-memory read optimizations (`SendMultiMemReadPacket`) [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h:50-152](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-50]().

### Target and Process Control Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Debugging Target"["Debugging Target"]
        "Execution Engine"["Execution Engine"]
        "Remote Communication"["Remote Communication"]
    end

    subgraph "Code Entity Space"
        Target["class Target"]
        Process["class Process"]
        ProcessGDBRemote["class ProcessGDBRemote"]
        GDBRemoteCommunicationClient["class GDBRemoteCommunicationClient"]
        MemoryCache["class MemoryCache"]
    end

    Target --> Process
    Process -- "Inherited by" --> ProcessGDBRemote
    ProcessGDBRemote --> GDBRemoteCommunicationClient
    Target -- "Holds Modules" --> ModuleList["class ModuleList"]
    Process -- "Uses" --> MemoryCache
```
Sources: [lldb/include/lldb/Target/Target.h:181-190](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h:50-58](), [lldb/source/Target/Target.cpp:180-188](), [lldb/include/lldb/Target/Process.h:100-101](), [lldb/source/Target/Process.cpp:116-117](), [lldb/source/Target/Memory.cpp:116-117]().

---

## 2. Dynamic Register Info and Register Type Building

LLDB handles target architectures whose register sets are discovered dynamically at runtime (e.g., via GDB target XML descriptions) rather than being statically compiled [lldb/test/API/functionalities/gdb_remote_client/TestXMLRegisterFlags.py:1-60]().

*   **DynamicRegisterInfo (`DynamicRegisterInfo`)**: Parses dynamic register dictionaries (`StructuredData::Dictionary`), computes register offsets, manages alternative names, and maps register kinds across DWARF, EH frame, and generic numbering [lldb/include/lldb/Target/DynamicRegisterInfo.h:24-43]().
*   **RegisterTypeBuilderClang (`RegisterTypeBuilderClang`)**: Bridges raw register bit definitions to Clang `CompilerType` objects [lldb/source/Plugins/RegisterTypeBuilder/RegisterTypeBuilderClang.cpp:34-66](). It constructs builtin types, enumeration types, and bitfield/flag structures (`RegisterTypeFlags`) [lldb/source/Plugins/RegisterTypeBuilder/RegisterTypeBuilderClang.cpp:69-142]().
*   **DumpRegisterValue (`DumpRegisterValue`)**: Formats and prints register values alongside their parsed bitfield components (such as AArch64 permission overlay registers like `por_el0`) [lldb/source/Core/DumpRegisterValue.cpp:25-61](), [lldb/test/API/linux/aarch64/permission_overlay/TestAArch64LinuxPOE.py:12-35]().
*   **NativeRegisterContextLinux_arm64**: This class provides the Linux-specific implementation for AArch64 register contexts, handling different register set types like GPR, FPR, SVE, PAC, MTE, TLS, ZA, ZT, FPMR, GCS, and POE [lldb/source/Plugins/Process/elf-core/RegisterContextPOSIXCore_riscv32.cpp:73-169]().

### Register Parsing and Type Construction

```mermaid
graph LR
    subgraph "Input Space"
        XML["target.xml"]
    end

    subgraph "Code Entity Space"
        DRI["class DynamicRegisterInfo"]
        RTBC["class RegisterTypeBuilderClang"]
        RTF["class RegisterTypeFlags"]
        CT["class CompilerType"]
        NRC["class NativeRegisterContextLinux_arm64"]
    end

    XML --> DRI
    DRI -- "register_type" --> RTBC
    RTBC -- "BuildFlagsType" --> RTF
    RTBC -- "CreateRecordType" --> CT
    NRC -- "Provides register set info" --> DRI
```
Sources: [lldb/include/lldb/Target/DynamicRegisterInfo.h:24-43](), [lldb/source/Plugins/RegisterTypeBuilder/RegisterTypeBuilderClang.cpp:99-142](), [lldb/test/API/functionalities/gdb_remote_client/TestXMLRegisterFlags.py:60-91](), [lldb/source/Plugins/Process/elf-core/RegisterContextPOSIXCore_riscv32.cpp:73-169]().

---

## 3. TypeSystem and Clang Integration for Type Resolution

LLDB uses `TypeSystemClang` to perform type resolution and expression evaluation for C-family languages. Unlike other debuggers that use simplified internal type representations, LLDB creates a full `clang::ASTContext` for each module to ensure high fidelity with the compiler.

*   **Language Support**: Identifying and managing types for specific languages via the `Language` and `LanguageRuntime` plugins [lldb/source/Target/Process.cpp:49-50]().
*   **Type Resolution**: Resolving types across module boundaries using the `TypeSystem` interface [lldb/source/Core/Module.cpp:33-37]().
*   **Memory Layout**: Querying the target architecture to determine pointer sizes and alignment, which is critical for correctly interpreting raw memory as high-level types [lldb/source/Commands/CommandObjectMemory.cpp:141-156]().

Sources: [lldb/source/Core/Module.cpp:33-37](), [lldb/source/Target/Process.cpp:49-50](), [lldb/source/Commands/CommandObjectMemory.cpp:141-156](), [lldb/source/Plugins/TypeSystem/Clang/TypeSystemClang.cpp:1-50]().

---

## 4. DWARF Symbol File Parsing and DWARFExpression Evaluation

LLDB parses executable binaries and debug symbols through the `ObjectFile` and `SymbolFile` abstractions.

*   **DWARF Expression Evaluation (`DWARFExpression`)**: Evaluates DWARF opcodes to locate variables in memory or registers using `EvalContext` to hold execution context, stacks, and pieces [lldb/source/Expression/DWARFExpression.cpp:59-107](), [lldb/source/Expression/DWARFExpression.cpp:156-189]().
*   **Testing Infrastructure**: `DWARFExpressionTest.cpp` implements test scaffolding with mock delegates (`MockDwarfDelegate`) and mock processes (`MockProcess`) to unit-test DWARF stack operations [lldb/unittests/Expression/DWARFExpressionTest.cpp:44-172]().

### DWARF Expression Evaluation Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        "DWARF Opcodes"["DWARF Opcodes"]
        "Evaluation Context"["Evaluation Context"]
        "Evaluated Location"["Evaluated Location"]
    end

    subgraph "Code Entity Space"
        DE["class DWARFExpression"]
        EC["struct EvalContext"]
        Val["class Value"]
        Proc["class Process"]
        MockDwarfDelegate["class MockDwarfDelegate"]
        MockProcess["struct MockProcess"]
    end

    DE -- "evaluates with" --> EC
    EC --> Proc
    EC -- "pushes to stack" --> Val
    DE -- "ReadRegisterValueAsScalar" --> RegCtx["class RegisterContext"]
    MockDwarfDelegate -- "implements DWARFExpression::Delegate" --> DE
    MockProcess -- "inherits Process" --> Proc
```
Sources: [lldb/source/Expression/DWARFExpression.cpp:59-107](), [lldb/source/Expression/DWARFExpression.cpp:156-189](), [lldb/unittests/Expression/DWARFExpressionTest.cpp:44-92]().

---

## 5. ValueObject and SBValue APIs

The `ValueObject` hierarchy represents values of variables, expressions, and registers, serving as the backbone for both CLI formatting and the Python/C++ `SBValue` API.

*   **ValueObject (`ValueObject`)**: Tracks update points, value validity, checksums for change detection, and child hierarchies (`ValueObjectChild`, `ValueObjectDynamicValue`, `ValueObjectSynthetic`) [lldb/source/ValueObject/ValueObjectRegister.cpp:90-116](), [lldb/source/ValueObject/ValueObjectRegister.cpp:121-196]().
*   **SBValue (`SBValue`)**: Provides a stable public API exposed to Python bindings and external consumers for querying names, types, values, and synthetic children [lldb/bindings/interface/SBValueExtensions.i]().

Sources: [lldb/source/ValueObject/ValueObjectRegister.cpp:90-196](), [lldb/bindings/interface/SBValueExtensions.i]().

---

## 6. Debug Information Language (DIL) Expression Evaluator

LLDB includes the Debug Information Language (DIL) expression evaluator, designed for fast, non-JITed evaluation of simple expressions using debug information.

*   **Parser**: The `DILParser` performs lexical and syntactic analysis of DIL expressions [lldb/source/ValueObject/DILParser.cpp:1-40]().
*   **Interpreter**: The `Interpreter` class evaluates the resulting AST. It handles basic type conversions, such as `UnaryConversion` for bitfield promotion [lldb/source/ValueObject/DILEval.cpp:59-114]() and `PromoteSignedInteger` for arithmetic operations [lldb/source/ValueObject/DILEval.cpp:175-190]().
*   **ValueObject Integration**: DIL leverages `ValueObject` to represent results and interact with the target's memory and registers [lldb/source/ValueObject/DILEval.cpp:35-45]().

Sources: [lldb/source/ValueObject/DILParser.cpp:1-40](), [lldb/source/ValueObject/DILEval.cpp:35-114](), [lldb/source/ValueObject/DILEval.cpp:175-190]().

---

## 7. DAP (Debug Adapter Protocol) Server (`lldb-dap`)

`lldb-dap` is an implementation of the Debug Adapter Protocol server for LLDB, allowing code editors and IDEs (such as VS Code) to communicate with LLDB over JSON-RPC. It runs entirely on top of the public `SB` API (`SBTarget`, `SBThread`, `SBProcess`, `SBFrame`), translating DAP requests (like `launch`, `attach`, `breakpoint`, `stackTrace`) into LLDB API calls and emitting DAP events (`stopped`, `terminated`, `output`).

Sources: [tools/lldb-dap/]().

---

## 8. Python Scripting and Formatter Bytecode

LLDB provides a robust Python API (the `SB` API) for automation and custom data visualization.

### Formatter Bytecode
To improve performance and portability of data formatters, LLDB uses a bytecode format for "synthetic children" and summaries.
*   **Opcodes**: Stack-based operations like `op_dup` (1), `op_drop` (2), and arithmetic `op_plus` (0x30) [lldb/examples/python/formatter_bytecode.py:48-88]().
*   **Selectors**: Pre-defined functions for accessing object properties, such as `@get_num_children` (0x10) or `@read_memory` (0x46) [lldb/examples/python/formatter_bytecode.py:117-151]().
*   **Implementation**: Formatters are segmented by signature (e.g., `summary`, `get_child_at_index`) and compiled into binary sections [lldb/examples/python/formatter_bytecode.py:176-194]().

### Formatter Execution Diagram

```mermaid
graph LR
    subgraph "Formatter Logic"
        Asm["Assembler (.py)"]
        BC["Bytecode (.bin)"]
    end

    subgraph "LLDB Runtime"
        ValueObj["ValueObject"]
        Interp["Bytecode Interpreter"]
    end

    Asm -- "compile" --> BC
    BC -- "load" --> Interp
    Interp -- "query" --> ValueObj
    ValueObj -- "data" --> Interp
    Interp -- "formatted string" --> UI["Debugger UI"]
```
Sources: [lldb/examples/python/formatter_bytecode.py:28-151](), [lldb/examples/python/formatter_bytecode.py:176-194](), [lldb/test/API/functionalities/data-formatter/bytecode-synthetic/TestBytecodeSynthetic.py:1-30]().

---

## 9. LLDB Test Infrastructure

LLDB uses a two-tiered testing approach:
1.  **Shell Tests (Lit)**: Lightweight tests that run `lldb` and check the output using `FileCheck`.
2.  **API Tests (Dotest.py)**: Heavyweight tests that use the Python `SB` API to drive the debugger and inspect internal state [lldb/packages/Python/lldbsuite/test/lldbtest.py:1-28]().

The test suite includes:
*   **Makefile.rules**: A complex cross-platform build system for generating test binaries (inferiors) with specific compiler flags and SDKs [lldb/packages/Python/lldbsuite/test/make/Makefile.rules:1-135]().
*   **Platform Support**: Utilities to detect host vs. target platform capabilities (e.g., `is_exe`, `pointer_size`) [lldb/packages/Python/lldbsuite/test/lldbtest.py:229-238]().
*   **Unit Tests**: C++ GTest-based tests for internal components like `PlatformDarwin` [lldb/unittests/Platform/PlatformDarwinTest.cpp:101-127]() and `DWARFExpressionTest.cpp` [lldb/unittests/Expression/DWARFExpressionTest.cpp:1-40]().
*   **Memory Cache Tests**: `MemoryTest.cpp` provides unit tests for the `MemoryCache` functionality, including `MockABI`, `DummyProcess`, and `TestMemoryCache` to verify caching behavior and interactions with `Process::ReadMemory` [lldb/unittests/Target/MemoryTest.cpp:34-164]().
*   **Breakpoint Write-Over Tests**: `TestWriteOverSoftwareBreakpoint.py` and `TestWriteMemoryWithHWBreakpoint.py` verify that writing memory over breakpoint locations (software or hardware) does not corrupt the breakpoint instruction and that the original data is restored when the breakpoint is removed [lldb/test/API/functionalities/breakpoint/write_over_software_breakpoint/TestWriteOverSoftwareBreakpoint.py:1-160](), [lldb/test/API/functionalities/breakpoint/hardware_breakpoints/write_memory_with_hw_breakpoint/TestWriteMemoryWithHWBreakpoint.py:1-50]().

Sources: [lldb/packages/Python/lldbsuite/test/lldbtest.py:1-238](), [lldb/packages/Python/lldbsuite/test/make/Makefile.rules:1-135](), [lldb/unittests/Expression/DWARFExpressionTest.cpp:1-40](), [lldb/unittests/Target/MemoryTest.cpp:34-164](), [lldb/test/API/functionalities/breakpoint/write_over_software_breakpoint/TestWriteOverSoftwareBreakpoint.py:1-160](), [lldb/test/API/functionalities/breakpoint/hardware_breakpoints/write_memory_with_hw_breakpoint/TestWriteMemoryWithHWBreakpoint.py:1-50]().

---

# Page: Compiler-RT: Sanitizers and Runtime Libraries

# Compiler-RT: Sanitizers and Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-rt/lib/tsan/go/tsan_go.cpp](compiler-rt/lib/tsan/go/tsan_go.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_defs.h](compiler-rt/lib/tsan/rtl/tsan_defs.h)
- [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp](compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp](compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_mman.cpp](compiler-rt/lib/tsan/rtl/tsan_mman.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.cpp](compiler-rt/lib/tsan/rtl/tsan_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.h](compiler-rt/lib/tsan/rtl/tsan_report.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.h](compiler-rt/lib/tsan/rtl/tsan_rtl.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp)
- [compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp](compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp)
- [compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp](compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp)
- [compiler-rt/test/tsan/signal_abort_on_error.cpp](compiler-rt/test/tsan/signal_abort_on_error.cpp)
- [compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp](compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp)
- [llvm/docs/CommandGuide/llvm-profdata.md](llvm/docs/CommandGuide/llvm-profdata.md)
- [llvm/include/llvm/Analysis/DOTGraphTraitsPass.h](llvm/include/llvm/Analysis/DOTGraphTraitsPass.h)
- [llvm/include/llvm/Analysis/TypeMetadataUtils.h](llvm/include/llvm/Analysis/TypeMetadataUtils.h)
- [llvm/include/llvm/IR/AttributeMask.h](llvm/include/llvm/IR/AttributeMask.h)
- [llvm/include/llvm/ProfileData/SampleProf.h](llvm/include/llvm/ProfileData/SampleProf.h)
- [llvm/include/llvm/ProfileData/SampleProfWriter.h](llvm/include/llvm/ProfileData/SampleProfWriter.h)
- [llvm/include/llvm/Support/LEB128.h](llvm/include/llvm/Support/LEB128.h)
- [llvm/include/llvm/Transforms/IPO/Attributor.h](llvm/include/llvm/Transforms/IPO/Attributor.h)
- [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h](llvm/include/llvm/Transforms/IPO/LowerTypeTests.h)
- [llvm/lib/ProfileData/SampleProfReader.cpp](llvm/lib/ProfileData/SampleProfReader.cpp)
- [llvm/lib/ProfileData/SampleProfWriter.cpp](llvm/lib/ProfileData/SampleProfWriter.cpp)
- [llvm/lib/Transforms/IPO/Attributor.cpp](llvm/lib/Transforms/IPO/Attributor.cpp)
- [llvm/lib/Transforms/IPO/AttributorAttributes.cpp](llvm/lib/Transforms/IPO/AttributorAttributes.cpp)
- [llvm/lib/Transforms/IPO/CrossDSOCFI.cpp](llvm/lib/Transforms/IPO/CrossDSOCFI.cpp)
- [llvm/lib/Transforms/IPO/FatLTOCleanup.cpp](llvm/lib/Transforms/IPO/FatLTOCleanup.cpp)
- [llvm/lib/Transforms/IPO/LowerTypeTests.cpp](llvm/lib/Transforms/IPO/LowerTypeTests.cpp)
- [llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp](llvm/lib/Transforms/IPO/ThinLTOBitcodeWriter.cpp)
- [llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll](llvm/test/ThinLTO/X86/cfi-import-internal-coroutine.ll)
- [llvm/test/Transforms/Attributor/ArgumentPromotion/sret.ll](llvm/test/Transforms/Attributor/ArgumentPromotion/sret.ll)
- [llvm/test/Transforms/Attributor/ArgumentPromotion/tail-padding.ll](llvm/test/Transforms/Attributor/ArgumentPromotion/tail-padding.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/openmp_parallel_for.ll](llvm/test/Transforms/Attributor/IPConstantProp/openmp_parallel_for.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/pthreads.ll](llvm/test/Transforms/Attributor/IPConstantProp/pthreads.ll)
- [llvm/test/Transforms/Attributor/IPConstantProp/thread_local_acs.ll](llvm/test/Transforms/Attributor/IPConstantProp/thread_local_acs.ll)
- [llvm/test/Transforms/Attributor/allocator.ll](llvm/test/Transforms/Attributor/allocator.ll)
- [llvm/test/Transforms/Attributor/cleanup-no-seeding.ll](llvm/test/Transforms/Attributor/cleanup-no-seeding.ll)
- [llvm/test/Transforms/Attributor/constant-vector-store-offset-order.ll](llvm/test/Transforms/Attributor/constant-vector-store-offset-order.ll)
- [llvm/test/Transforms/Attributor/dead-arg-ub-implying-attrs.ll](llvm/test/Transforms/Attributor/dead-arg-ub-implying-attrs.ll)
- [llvm/test/Transforms/Attributor/invariant-load-indirect-call.ll](llvm/test/Transforms/Attributor/invariant-load-indirect-call.ll)
- [llvm/test/Transforms/Attributor/issue87856.ll](llvm/test/Transforms/Attributor/issue87856.ll)
- [llvm/test/Transforms/Attributor/memory-location-null-cast.ll](llvm/test/Transforms/Attributor/memory-location-null-cast.ll)
- [llvm/test/Transforms/Attributor/misc_crash.ll](llvm/test/Transforms/Attributor/misc_crash.ll)
- [llvm/test/Transforms/Attributor/nocapture-null-pointer-is-valid.ll](llvm/test/Transforms/Attributor/nocapture-null-pointer-is-valid.ll)
- [llvm/test/Transforms/Attributor/openmp_parallel.ll](llvm/test/Transforms/Attributor/openmp_parallel.ll)
- [llvm/test/Transforms/Attributor/pointer-info.ll](llvm/test/Transforms/Attributor/pointer-info.ll)
- [llvm/test/Transforms/Attributor/returned.ll](llvm/test/Transforms/Attributor/returned.ll)
- [llvm/test/Transforms/Attributor/value-simplify-local-remote.ll](llvm/test/Transforms/Attributor/value-simplify-local-remote.ll)
- [llvm/test/Transforms/CrossDSOCFI/basic.ll](llvm/test/Transforms/CrossDSOCFI/basic.ll)
- [llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll](llvm/test/Transforms/FatLTOCleanup/remove-type-checked-load.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness-summary.ll)
- [llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll](llvm/test/Transforms/LowerTypeTests/cfi-jumptable-hotness.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load-no-type-test.ll)
- [llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll](llvm/test/Transforms/LowerTypeTests/drop-type-checked-load.ll)
- [llvm/test/Transforms/LowerTypeTests/promoted-internal.ll](llvm/test/Transforms/LowerTypeTests/promoted-internal.ll)
- [llvm/test/Transforms/SampleProfile/Inputs/composite-cs-profile.proftext](llvm/test/Transforms/SampleProfile/Inputs/composite-cs-profile.proftext)
- [llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.map](llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.map)
- [llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.prof](llvm/test/Transforms/SampleProfile/Inputs/remapper-reread-loaded-profile.prof)
- [llvm/test/Transforms/SampleProfile/Inputs/vtable-prof-fs-discriminator.prof](llvm/test/Transforms/SampleProfile/Inputs/vtable-prof-fs-discriminator.prof)
- [llvm/test/Transforms/SampleProfile/composite-cs-profile.ll](llvm/test/Transforms/SampleProfile/composite-cs-profile.ll)
- [llvm/test/Transforms/SampleProfile/csspgo-inline-icall.ll](llvm/test/Transforms/SampleProfile/csspgo-inline-icall.ll)
- [llvm/test/Transforms/SampleProfile/remapper-reread-loaded-profile.ll](llvm/test/Transforms/SampleProfile/remapper-reread-loaded-profile.ll)
- [llvm/test/Transforms/SampleProfile/vtable-prof-fs-discriminator.ll](llvm/test/Transforms/SampleProfile/vtable-prof-fs-discriminator.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-functions-hotness.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-icall-static-inline-asm.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi-relative-vtable.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/cfi_dso_local_equivalent.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/comdat.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal-alias.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal1.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-internal2.ll)
- [llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll](llvm/test/Transforms/ThinLTOBitcodeWriter/split-vfunc-internal.ll)
- [llvm/test/tools/llvm-profdata/Inputs/composite-duplicate-type.profdata](llvm/test/tools/llvm-profdata/Inputs/composite-duplicate-type.profdata)
- [llvm/test/tools/llvm-profdata/Inputs/composite-empty-section.profdata](llvm/test/tools/llvm-profdata/Inputs/composite-empty-section.profdata)
- [llvm/test/tools/llvm-profdata/profile-symbol-list.test](llvm/test/tools/llvm-profdata/profile-symbol-list.test)
- [llvm/unittests/ProfileData/SampleProfTest.cpp](llvm/unittests/ProfileData/SampleProfTest.cpp)
- [llvm/unittests/Support/LEB128Test.cpp](llvm/unittests/Support/LEB128Test.cpp)
- [llvm/unittests/Transforms/IPO/LowerTypeTests.cpp](llvm/unittests/Transforms/IPO/LowerTypeTests.cpp)

</details>



The `compiler-rt` project provides low-level target-specific and platform-specific runtime libraries, including the "builtins" library (support for low-level operations like floating-point emulation), comprehensive sanitizer runtimes (ASan, MSan, TSan, HWASan, UBSan, LSan, MemProf, RTSan, NSan, TySan), memory allocators (Scudo, GWP-ASan), profiling runtime, and XRay function call tracing. Additionally, LLVM's transformation passes implement runtime safety features such as Control Flow Integrity (CFI) lowering via `LowerTypeTests`.

---

## Builtins Library

The builtins library contains generic and optimized architecture-specific implementations of core runtime functions [compiler-rt/lib/builtins/CMakeLists.txt:1-3](). These routines are linked into programs to provide functionality that target hardware may lack directly.

### Core Components
- **Floating-Point Emulation**: Implements IEEE-754 arithmetic (`add`, `sub`, `mul`, `div`) for types like `half` (`__bf16`), `float`, `double`, and `long double` [compiler-rt/lib/builtins/CMakeLists.txt:89-93](). Specific implementations include `adddf3.c` [compiler-rt/lib/builtins/adddf3.c:1-10]() and optimized assembly files like `arm/adddf3.S` [compiler-rt/lib/builtins/arm/adddf3.S:1-20]().
- **Integer Arithmetic**: Multi-precision integer operations, including 128-bit (`ti`) and 64-bit (`di`) division, multiplication, and bitwise manipulation [compiler-rt/lib/builtins/CMakeLists.txt:113-120]().
- **Target-Specific Optimizations**: Architecture-specific subdirectories (`i386`, `x86_64`, `arm`, `aarch64`) provide assembly routines [compiler-rt/lib/builtins/CMakeLists.txt:303-313]().
- **Atomic Operations**: Provides `atomic.c` for synchronization primitives [compiler-rt/lib/builtins/CMakeLists.txt:270-275]().

### Code-to-Entity Mapping: Builtins Build System
The build system uses CMake utility functions to detect target capabilities and select appropriate source files.

Title: "BuiltinsTargetSelectionLogic"
```mermaid
graph TD
    subgraph "CMake Configuration Space"
        A["detect_target_arch"] --> B{"Architecture Check"}
        B -- "__x86_64__" --> C["x86_64/floatundisf.S"]
        B -- "__arm__" --> D["arm/adddf3.S"]
    end

    subgraph "Feature Detection"
        E["check_compile_definition"] --> F{"Has Feature?"}
        F -- "Yes" --> G["COMPILER_RT_SUPPORTED_ARCH"]
    end

    subgraph "Target Output Artifacts"
        C --> H["clang_rt.builtins-x86_64"]
        D --> I["clang_rt.builtins-arm"]
    end
```
Sources: [compiler-rt/cmake/Modules/CompilerRTUtils.cmake:149-206](), [compiler-rt/lib/builtins/CMakeLists.txt:303-316]()

---

## Sanitizer Runtimes Overview

`compiler-rt` hosts a broad suite of runtime verification tools designed to detect memory errors, race conditions, undefined behavior, and security vulnerabilities:

| Sanitizer | Description | Key Mechanism |
| :--- | :--- | :--- |
| **ASan** (AddressSanitizer) | Detects out-of-bounds accesses, use-after-free | Shadow memory with redzones and quarantine |
| **MSan** (MemorySanitizer) | Detects uninitialized reads | Shadow memory propagation (8 shadow bits per byte) |
| **TSan** (ThreadSanitizer) | Detects data races in multi-threaded code | Happens-before memory access race detector |
| **HWASan** (HWAddressSanitizer) | Tag-based memory error detector | Pointer tagging using AArch64 TBI |
| **UBSan** (UndefinedBehaviorSanitizer) | Catches language-level undefined behavior | Compiler instrumentation of integer overflow, null ptrs |
| **LSan** (LeakSanitizer) | Detects memory leaks | Heap reachability analysis at exit |
| **MemProf** (Memory Profiler) | Detects memory leaks and allocation hotspots | Call-stack profiling of heap allocations |
| **RTSan** (RealtimeSanitizer) | Detects realtime violation calls (e.g. malloc in audio threads) | Interception of blocking/non-deterministic APIs |
| **NSan** (NumericalSanitizer) | Detects numerical instability and floating-point errors | Shadow type propagation for float precision tracking |
| **TySan** (TypeSanitizer) | Detects type-based alias violations | Tracking active dynamic types against access types |

Sources: [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:1-45](), [llvm/lib/Transforms/Instrumentation/HWAddressSanitizer.cpp:1-30]()

---

## ThreadSanitizer (TSan) Implementation & Synchronization Tracking

ThreadSanitizer detects data races and synchronization bugs using vector clocks and shadow memory.

### Core Data Structures and Execution Flow
- **`ThreadState`**: Stored in thread-local storage (`TLS`), tracking execution states, shadow stacks, and mutex sets [compiler-rt/lib/tsan/rtl/tsan_rtl.h:163-207]().
- **Mutex Interception**: Mutex creations (`MutexCreate`), destructions (`MutexDestroy`), and locking operations (`MutexPostLock`) update internal synchronization maps and thread synchronization sets [compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp:85-189]().
- **Reporting**: When a race or locking violation is detected, `ScopedReport` formats the diagnostic description and `SymbolizeStack` resolves stack traces via `StackDepotGet` [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:30-136]().

### Code-to-Entity Mapping: TSan Runtime Synchronization Flow

Title: "TSanMutexAndThreadStateExecution"
```mermaid
graph TD
    subgraph "Interface Entrypoints"
        A["__tsan_mutex_post_lock"] --> B["MutexPostLock"]
        C["__tsan_mutex_create"] --> D["MutexCreate"]
    end

    subgraph "Core Runtime State"
        B --> E["ThreadState"]
        D --> F["SyncVar"]
        E --> G["MutexSet::AddAddr"]
        F --> H["MetaMap::GetSyncOrCreate"]
    end

    subgraph "Diagnostics / Reporting"
        I["ShouldReport"] --> J["ScopedReport"]
        J --> K["SymbolizeStack"]
        K --> L["StackDepotGet"]
    end
```
Sources: [compiler-rt/lib/tsan/rtl/tsan_rtl.h:163-207](), [compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp:85-189](), [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:30-136]()

---

## MemorySanitizer (MSan) and Instrumentation Pass

MemorySanitizer instruments every memory load and store to propagate shadow metadata through arithmetic and logical operations [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:10-35]().

### Instrumentation Details
- **Shadow Mapping**: Direct address translation maps application memory to shadow memory [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:30-35]().
- **TLS Propagation**: Thread-local storage (`__msan_param_tls` and `__msan_retval_tls`) propagates shadow bits for parameters and return values passed in registers [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:39-43]().
- **Origin Tracking**: When enabled via `-msan-track-origins`, a 4-byte origin ID is tracked for every 4 bytes of application memory [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:45-55]().

Sources: [llvm/lib/Transforms/Instrumentation/MemorySanitizer.cpp:1-130]()

---

## HWAddressSanitizer and Stack Tagging Infrastructure

HWAddressSanitizer relies on pointer tagging (AArch64 Top Byte Ignore) and shadow memory verification.

### Stack Tagging
Stack allocations are tagged by modifying `alloca` instructions and invoking runtime tagging functions:
1. **Generate Tag**: A random 8-bit tag is generated via `__hwasan_generate_tag()` [compiler-rt/lib/hwasan/hwasan_dynamic_shadow.cpp:1-50]().
2. **Update Pointer**: The tag is embedded into the top byte of the address.
3. **Tag Shadow**: `__hwasan_tag_memory` initializes shadow cells with the matching tag [llvm/lib/Transforms/Utils/MemoryTaggingSupport.cpp:1-35]().

Sources: [llvm/lib/Transforms/Instrumentation/HWAddressSanitizer.cpp:73-80](), [llvm/lib/Transforms/Utils/MemoryTaggingSupport.cpp:1-28]()

---

## Shared Infrastructure: sanitizer_common, Scudo, and GWP-ASan

- **sanitizer_common**: Provides low-level allocators, platform abstractions for threads and virtual memory, and common test execution helpers (`lit`) [compiler-rt/test/lit.common.cfg.py:1-15]().
- **Scudo Hardened Allocator**: A modular allocator designed to mitigate heap-based vulnerabilities (such as double-frees, heap overflows, and use-after-free) through entropy, checksums, and segregated size classes.
- **GWP-ASan**: A sampling allocation-guard mechanism that detects heap memory errors in production environments with negligible performance overhead.

Sources: [compiler-rt/test/lit.common.cfg.py:68-108]()

---

## Control Flow Integrity (CFI) Lowering: LowerTypeTests

Control Flow Integrity (CFI) is implemented via type metadata and lowered through the `LowerTypeTests` pass [llvm/lib/Transforms/IPO/LowerTypeTests.cpp:1-14]().

### Implementation Details
- **BitSet Construction**: The `BitSetBuilder` class aggregates global offsets and computes minimum/maximum alignments to generate compressed `BitSetInfo` bitmaps [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h:44-86]().
- **Global Layout Optimization**: `GlobalLayoutBuilder` groups virtual tables and type hierarchies to minimize bitset ranges and optimize jump table placement [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h:134-160]().
- **Summary Actions & ThinLTO**: The pass interacts with module summary indices to export and import type identifier resolutions across ThinLTO boundaries [llvm/lib/Transforms/IPO/LowerTypeTests.cpp:110-135]().

### Code-to-Entity Mapping: CFI Type Lowering Architecture

Title: "LowerTypeTestsPassArchitecture"
```mermaid
graph TD
    subgraph "Pass Pipeline Input"
        A["llvm.type.test"] --> B["LowerTypeTests"]
        C["llvm.icall.branch.funnel"] --> B
    end

    subgraph "Layout and BitSet Classes"
        B --> D["BitSetBuilder"]
        B --> E["GlobalLayoutBuilder"]
        D --> F["BitSetInfo"]
        E --> G["Fragments & Aliases"]
    end

    subgraph "Code Generation Output"
        F --> H["Jump Table Generation"]
        G --> H
        H --> I["ELF Section / Asm Printer"]
    end
```
Sources: [llvm/lib/Transforms/IPO/LowerTypeTests.cpp:1-14](), [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h:44-86](), [llvm/include/llvm/Transforms/IPO/LowerTypeTests.h:134-160]()

---

## Profile Runtime and Profile Data Formats

LLVM supports two primary profiling frameworks: instrumentation-based (`InstrProf`) and sample-based (`SampleProf`).

### SampleProf Data Formats
`SampleProf` reads and writes sample profiles in text, binary, and extensible binary (`SPF_Ext_Binary`) formats [llvm/include/llvm/ProfileData/SampleProf.h:99-106]().
- **Versioning**: Managed via `MinSupportedVersion` (103), `DefaultVersion` (103), and `LatestVersion` (104) [llvm/include/llvm/ProfileData/SampleProf.h:122-129](). The `CompositeProfileVersion` (105) is the first version that permits composite profile sections [llvm/include/llvm/ProfileData/SampleProf.h:130-131]().
- **Extensible Binary Sections**: Organized using `SecType` enums such as `SecProfSummary`, `SecNameTable`, `SecFuncOffsetTable`, and `SecFuncMetadata` [llvm/include/llvm/ProfileData/SampleProf.h:143-154](). `SecCompositeProfile` (33) is used for composite profile representation [llvm/include/llvm/ProfileData/SampleProf.h:161-162]().
- **Profile Types**: `ProfTypes` enum defines types of profiles that can be placed in `SecCompositeProfile`, e.g., `ProfTypeLBR` (0) [llvm/include/llvm/ProfileData/SampleProf.h:194-198]().
- **Profile Pruning**: `SampleProfileWriter` supports `writeWithSizeLimit` to reduce profile size by pruning functions using a `FunctionPruningStrategy` [llvm/include/llvm/ProfileData/SampleProfWriter.h:109-114](). The `DefaultFunctionPruningStrategy` removes functions with the fewest samples first [llvm/include/llvm/ProfileData/SampleProfWriter.h:70-88]().

### Code-to-Entity Mapping: SampleProfile Reader and Writer Architecture

Title: "SampleProfileIOArchitecture"
```mermaid
graph TD
    subgraph "Consumer / Client"
        A["SampleProfileReader::create"] --> B["SampleProfileReaderExtBinary"]
        C["SampleProfileWriter::create"] --> D["SampleProfileWriterExtBinaryBase"]
    end

    subgraph "Profile Data Entities"
        B --> E["FunctionSamples"]
        B --> F["SecHdrTableEntry"]
        D --> G["SecType::SecProfSummary"]
        D --> H["SecType::SecNameTable"]
        D --> I["SecType::SecCompositeProfile"]
    end

    subgraph "Serialization / Deserialization"
        E --> J["llvm::raw_ostream"]
        F --> J
        G --> J
        H --> J
        I --> J
    end
```
Sources: [llvm/include/llvm/ProfileData/SampleProf.h:143-189](), [llvm/include/llvm/ProfileData/SampleProfReader.h:1-30](), [llvm/include/llvm/ProfileData/SampleProfWriter.h:89-140](), [llvm/lib/ProfileData/SampleProfReader.cpp:1-50](), [llvm/lib/ProfileData/SampleProfWriter.cpp:1-50](), [llvm/include/llvm/ProfileData/SampleProf.h:130-131](), [llvm/include/llvm/ProfileData/SampleProf.h:161-162](), [llvm/include/llvm/ProfileData/SampleProf.h:194-198](), [llvm/include/llvm/ProfileData/SampleProfWriter.h:109-114](), [llvm/include/llvm/ProfileData/SampleProfWriter.h:70-88]()

---

## XRay Function Call Tracing

XRay instruments functions by inserting low-overhead no-op code sleds at function entry and exit points. At runtime, these sleds can be dynamically patched to record execution traces, timestamps, and argument values with minimal overhead.

### XRay Instrumentation in AsmPrinter
The `AsmPrinter` class in LLVM backends is responsible for emitting the XRay sleds. For example, the RISC-V backend's `RISCVAsmPrinter` overrides methods to handle XRay-specific pseudo-instructions:
- `LowerPATCHABLE_FUNCTION_ENTER`: Emits the sled for function entry [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:133]().
- `LowerPATCHABLE_FUNCTION_EXIT`: Emits the sled for function exit [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:134]().
- `LowerPATCHABLE_TAIL_CALL`: Emits the sled for tail calls [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:135]().
- `emitSled`: A helper function to emit the actual sled instructions [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:136]().

Similar implementations exist in other backends like X86 and SystemZ [llvm/lib/Target/X86/X86AsmPrinter.cpp:1-50](), [llvm/lib/Target/SystemZ/SystemZAsmPrinter.cpp:1-50]().

Sources: [llvm/lib/Target/RISCV/RISCVAsmPrinter.cpp:133-136](), [llvm/lib/CodeGen/AsmPrinter/AsmPrinter.cpp:1-10]()

---

# Page: libcxx and libcxxabi: C++ Standard Library

# libcxx and libcxxabi: C++ Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/libcxx-benchmark-cron.yml](.github/workflows/libcxx-benchmark-cron.yml)
- [.github/workflows/libcxx-lnt-pipeline-libstdcxx.yml](.github/workflows/libcxx-lnt-pipeline-libstdcxx.yml)
- [.github/workflows/libcxx-lnt-pipeline.yml](.github/workflows/libcxx-lnt-pipeline.yml)
- [.github/workflows/libcxx-lnt-refine-commits.yml](.github/workflows/libcxx-lnt-refine-commits.yml)
- [.github/workflows/libcxx-pr-benchmark.yml](.github/workflows/libcxx-pr-benchmark.yml)
- [.github/workflows/libcxx-pr-conformance-tests.yaml](.github/workflows/libcxx-pr-conformance-tests.yaml)
- [.github/workflows/libcxx-pr-test-tools.yml](.github/workflows/libcxx-pr-test-tools.yml)
- [.github/workflows/libcxx-run-ab-benchmarks.yml](.github/workflows/libcxx-run-ab-benchmarks.yml)
- [.github/workflows/libcxx-run-benchmarks.yml](.github/workflows/libcxx-run-benchmarks.yml)
- [.github/workflows/libcxx-run-libstdcxx-benchmarks.yml](.github/workflows/libcxx-run-libstdcxx-benchmarks.yml)
- [.github/workflows/lnt-submit.requirements.lock.txt](.github/workflows/lnt-submit.requirements.lock.txt)
- [.github/workflows/lnt-submit.requirements.txt](.github/workflows/lnt-submit.requirements.txt)
- [.github/workflows/lnt-submit.yml](.github/workflows/lnt-submit.yml)
- [libcxx/include/CMakeLists.txt](libcxx/include/CMakeLists.txt)
- [libcxx/include/__algorithm/pstl.h](libcxx/include/__algorithm/pstl.h)
- [libcxx/include/__pstl/backend_fwd.h](libcxx/include/__pstl/backend_fwd.h)
- [libcxx/include/__pstl/backends/default.h](libcxx/include/__pstl/backends/default.h)
- [libcxx/include/__pstl/backends/libdispatch.h](libcxx/include/__pstl/backends/libdispatch.h)
- [libcxx/include/__pstl/backends/serial.h](libcxx/include/__pstl/backends/serial.h)
- [libcxx/include/__pstl/backends/std_thread.h](libcxx/include/__pstl/backends/std_thread.h)
- [libcxx/include/module.modulemap.in](libcxx/include/module.modulemap.in)
- [libcxx/test/configs/installed-libc++.cfg.in](libcxx/test/configs/installed-libc++.cfg.in)
- [libcxx/test/libcxx/algorithms/pstl.iterator-requirements.verify.cpp](libcxx/test/libcxx/algorithms/pstl.iterator-requirements.verify.cpp)
- [libcxx/test/libcxx/algorithms/pstl.nodiscard.verify.cpp](libcxx/test/libcxx/algorithms/pstl.nodiscard.verify.cpp)
- [libcxx/test/std/algorithms/pstl.exception_handling.pass.cpp](libcxx/test/std/algorithms/pstl.exception_handling.pass.cpp)
- [libcxx/utils/ci/lnt/README.md](libcxx/utils/ci/lnt/README.md)
- [libcxx/utils/ci/lnt/common.py](libcxx/utils/ci/lnt/common.py)
- [libcxx/utils/ci/lnt/detect-changepoints](libcxx/utils/ci/lnt/detect-changepoints)
- [libcxx/utils/ci/lnt/dispatch-benchmarks](libcxx/utils/ci/lnt/dispatch-benchmarks)
- [libcxx/utils/ci/lnt/machines.json](libcxx/utils/ci/lnt/machines.json)
- [libcxx/utils/ci/lnt/plan-benchmarks](libcxx/utils/ci/lnt/plan-benchmarks)
- [libcxx/utils/ci/lnt/requirements.txt](libcxx/utils/ci/lnt/requirements.txt)
- [libcxx/utils/ci/lnt/run-benchmarks](libcxx/utils/ci/lnt/run-benchmarks)
- [libcxx/utils/ci/lnt/run-libstdcxx-benchmarks](libcxx/utils/ci/lnt/run-libstdcxx-benchmarks)
- [libcxx/utils/ci/lnt/schemas/libcxx.json](libcxx/utils/ci/lnt/schemas/libcxx.json)
- [libcxx/utils/ci/lnt/schemas/libstdcxx.json](libcxx/utils/ci/lnt/schemas/libstdcxx.json)
- [libcxx/utils/ci/lnt/select-anchor-commits](libcxx/utils/ci/lnt/select-anchor-commits)
- [libcxx/utils/ci/run-buildbot](libcxx/utils/ci/run-buildbot)
- [libcxx/utils/test-at-commit](libcxx/utils/test-at-commit)
- [llvm/utils/gn/build/BUILD.gn](llvm/utils/gn/build/BUILD.gn)
- [llvm/utils/gn/build/BUILDCONFIG.gn](llvm/utils/gn/build/BUILDCONFIG.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn)
- [llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn](llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn)
- [llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn](llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/include/BUILD.gn](llvm/utils/gn/secondary/libcxx/include/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/src/BUILD.gn](llvm/utils/gn/secondary/libcxx/src/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn)

</details>



The LLVM project offers a comprehensive and high-performance implementation of the C++ Standard Library, covering standards from C++11 through C++26. This implementation consists of three closely integrated components:
- **libc++**: The high-level C++ Standard Library, providing containers, algorithms, iterators, utilities, and standard facilities.
- **libc++abi**: The low-level ABI library supporting runtime features such as RTTI, exception handling, and demangling.
- **libunwind**: The low-level stack unwinding library used during exception propagation.

Sources: [.github/workflows/libcxx-pr-conformance-tests.yaml:1-30]()

---

## Modular Header Structure and Module Maps

`libc++` is structured to avoid large monolithic header files by breaking down the library's implementation into fine-grained modular components placed in subdirectories under `libcxx/include/`. These are organized roughly by functionality:

- The **algorithm** submodule is subdivided into many small headers under `__algorithm/` implementing individual algorithm operations and concepts (`libcxx/include/CMakeLists.txt:2-197()`).
- The **ranges** interfaces are implemented with headers supporting the range-based algorithms and utilities inside `__algorithm/` and `__ranges/`.
- The **type_traits** facilities including trait definitions and template metaprogramming utilities are placed under `__type_traits/`.
- The **vector** container and associated helpers and ADL customizations are within `__vector/` (`libcxx/include/__vector/vector.h:12-78()`).
- Memory management components are implemented in `__memory/`.

The build system and Clang modules facility is driven by a modular map file template `module.modulemap.in` located inside `libcxx/include/`. This file declaratively groups headers into logical Clang modules such as `std_config` and `std_core` (`libcxx/include/module.modulemap.in:1-41()`). Configuration generation and file synchronization are handled through CMake (`libcxx/include/CMakeLists.txt:1-213()`) and GN build rules (`llvm/utils/gn/secondary/libcxx/include/BUILD.gn:1-76()`).

### Module Map and Header Structure Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_CONFIG["ConfigurationHeaders"]
        NL_VECTOR["VectorImplementation"]
        NL_ALGOS["AlgorithmSubheaders"]
    end

    subgraph "CodeEntitySpace"
        CE_CONFIG["libcxx/include/module.modulemap.in"]
        CE_CMAKE["libcxx/include/CMakeLists.txt"]
        CE_GN["llvm/utils/gn/secondary/libcxx/include/BUILD.gn"]
        CE_ALG["libcxx/include/__algorithm/copy.h"]
    end

    NL_CONFIG --> CE_CONFIG
    NL_CONFIG --> CE_CMAKE
    NL_CONFIG --> CE_GN
    NL_ALGOS --> CE_ALG
```

Sources: `libcxx/include/CMakeLists.txt:1-213()`, `libcxx/include/module.modulemap.in:1-41()`, `llvm/utils/gn/secondary/libcxx/include/BUILD.gn:1-76()`

---

## Parallel Algorithms (`__pstl` Backends)

`libc++` includes an implementation of the Parallel Standard Template Library (PSTL), enabling standard algorithms to be executed under parallel execution policies (e.g., `std::execution::par`). This introduces a flexible backend architecture that supports multiple scheduling and execution frameworks.

The parallel backend framework is defined declaratively in `libcxx/include/__pstl/backend_fwd.h` which declares backend tag types like `__default_backend_tag`, `__serial_backend_tag`, `__libdispatch_backend_tag`, and `__std_thread_backend_tag` (`libcxx/include/__pstl/backend_fwd.h:35-69()`).

Specific backend implementations reside in dedicated headers such as `libcxx/include/__pstl/backends/default.h`, `libcxx/include/__pstl/backends/serial.h`, `libcxx/include/__pstl/backends/std_thread.h`, and `libcxx/include/__pstl/backends/libdispatch.h`. Internally, failures such as allocation errors within parallel kernels return disengaged `optional` values. This mechanism propagates internal errors safely to the PSTL frontend, which typically reacts by calling `std::__throw_bad_alloc()` or terminating (`libcxx/include/__pstl/backend_fwd.h:32-40()`).

### PSTL Backend Dispatch Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_POLICY["ExecutionPolicyDispatch"]
        NL_FWD["BackendForwardDeclarations"]
        NL_DEFAULT["DefaultPSTLBackend"]
    end

    subgraph "CodeEntitySpace"
        CE_FWD["libcxx/include/__pstl/backend_fwd.h"]
        CE_DEF["libcxx/include/__pstl/backends/default.h"]
        CE_SERIAL["libcxx/include/__pstl/backends/serial.h"]
    end

    NL_POLICY --> CE_FWD
    NL_FWD --> CE_FWD
    NL_DEFAULT --> CE_DEF
    NL_POLICY --> CE_SERIAL
```

Sources: `libcxx/include/__pstl/backend_fwd.h:35-69()`, `libcxx/include/__pstl/backends/default.h()`

---

## C++ Standard Conformance and Feature Test Macros

`libc++` maintains detailed tracking of its conformance status against C++ standards drafts and officially ratified issues via tracking tables. Standard feature test macros declared in `<version>` are generated and verified automatically to reflect implementation status (`libcxx/include/module.modulemap.in:18()`).

Conformance test pipelines are executed across multiple stages in CI (`.github/workflows/libcxx-pr-conformance-tests.yaml:1-191()`):
- **Stage 1 & 2**: Serve as smoke tests running basic configurations across C++03 through C++26 standards (`.github/workflows/libcxx-pr-conformance-tests.yaml:38-119()`).
- **Stage 3**: Validates specialized hardening modes (`generic-hardening-mode-debug`, `generic-hardening-mode-fast`), no-exceptions, no-rtti, sanitizers (ASan, MSan, TSan, UBSan), and alternative standard library configurations (`.github/workflows/libcxx-pr-conformance-tests.yaml:144-191()`).

Sources: `.github/workflows/libcxx-pr-conformance-tests.yaml:1-191()`, `libcxx/include/module.modulemap.in:18()`

---

## Benchmarking and LNT Continuous Integration Infrastructure

To prevent performance regressions and track longitudinal performance, `libc++` uses the LLVM Numeric Test (LNT) benchmarking infrastructure integrated with GitHub Actions workflows (`libcxx/utils/ci/lnt/README.md:1-55()`).

Key components and workflows include:
- **`libcxx-pr-benchmark.yml`**: Triggers benchmark runs in pull requests via a comment (`/libcxx-bot benchmark <benchmark-filter>`), comparing the PR candidate commit against the baseline branch merge base (`.github/workflows/libcxx-pr-benchmark.yml:1-50()`).
- **`libcxx-lnt-refine-commits.yml`**: Selects anchor and refinement commits to bisect performance changepoints detected in historical series data (`.github/workflows/libcxx-lnt-refine-commits.yml:1-40()`).
- **`machines.json`**: Declares supported machine runners, compilers, CMake cache setups, and Lit test parameters (`libcxx/utils/ci/lnt/machines.json:1-30()`).
- **`run-benchmarks`**: Python script responsible for environment setup, Lit test execution, metrics extraction, and LNT-compatible JSON report generation (`libcxx/utils/ci/lnt/run-benchmarks:1-50()`).

### Benchmarking CI Pipeline Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PR["PRBenchmarkWorkflow"]
        NL_REFINE["RefinementCommitSelection"]
        NL_MACH["MachineConfiguration"]
        NL_RUN["BenchmarkExecutionScript"]
    end

    subgraph "CodeEntitySpace"
        CE_PR[".github/workflows/libcxx-pr-benchmark.yml"]
        CE_REF[".github/workflows/libcxx-lnt-refine-commits.yml"]
        CE_MACH["libcxx/utils/ci/lnt/machines.json"]
        CE_RUN["libcxx/utils/ci/lnt/run-benchmarks"]
    end

    NL_PR --> CE_PR
    NL_REFINE --> CE_REF
    NL_MACH --> CE_MACH
    NL_RUN --> CE_RUN
```

Sources: `.github/workflows/libcxx-pr-benchmark.yml:1-50()`, `.github/workflows/libcxx-lnt-refine-commits.yml:1-40()`, `libcxx/utils/ci/lnt/README.md:1-55()`, `libcxx/utils/ci/lnt/machines.json:1-30()`, `libcxx/utils/ci/lnt/run-benchmarks:1-50()`

---

## libc++abi and libunwind: Low-Level ABI and Stack Unwinding

`libc++abi` is the runtime ABI support library that underpins key language features requiring runtime support:
- **Exception Handling**: Functions like `__cxa_throw` allocate and initiate exception propagation. Personality functions such as `__gxx_personality_v0` integrate with `libunwind` during stack unwinding to locate handlers and execute cleanup.
- **Demangling**: The demangle API `__cxa_demangle` converts mangled symbol names into human-readable forms.
- **RTTI Support**: Facilities for `typeid` and `dynamic_cast` involving type info data structures and runtime type comparison.

`libunwind` works at a low level, manipulating platform registers and interpreting DWARF unwind data (`.eh_frame`) to perform two phases of stack unwinding during exceptions:
1. **Search Phase**: Scans stack frames for a handler matching the exception.
2. **Cleanup Phase**: Invokes destructors and transfers control to the handler.

### C++ Exception Propagation Flow

```mermaid
sequenceDiagram
    participant User as UserCode
    participant LibCpp as libc++
    participant LibCppABI as libc++abi (__cxa_throw)
    participant Unwind as libunwind (_Unwind_RaiseException)

    User->>LibCpp: throw std::exception()
    LibCpp->>LibCppABI: Allocate exception object
    LibCppABI->>Unwind: Initiate Unwinding
    loop Search Phase
        Unwind->>LibCppABI: __gxx_personality_v0 (Find Handler)
    end
    loop Cleanup Phase
        Unwind->>User: Call Destructors (RAII)
        Unwind->>LibCppABI: __gxx_personality_v0 (Install Context)
    end
    LibCppABI->>User: Jump to catch block
```

Sources: `libcxx/include/__vector/vector.h:12-78()`

---

# Page: BOLT Post-Link Optimizer

# BOLT Post-Link Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lld/wasm/Writer.cpp](lld/wasm/Writer.cpp)
- [llvm/include/llvm/CodeGen/MachineBasicBlock.h](llvm/include/llvm/CodeGen/MachineBasicBlock.h)
- [llvm/include/llvm/CodeGen/MachineConstantPool.h](llvm/include/llvm/CodeGen/MachineConstantPool.h)
- [llvm/include/llvm/CodeGen/MachineFunction.h](llvm/include/llvm/CodeGen/MachineFunction.h)
- [llvm/include/llvm/IR/InlineAsm.h](llvm/include/llvm/IR/InlineAsm.h)
- [llvm/lib/CodeGen/LiveIntervalUnion.cpp](llvm/lib/CodeGen/LiveIntervalUnion.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.cpp](llvm/lib/CodeGen/MIRParser/MILexer.cpp)
- [llvm/lib/CodeGen/MIRParser/MILexer.h](llvm/lib/CodeGen/MIRParser/MILexer.h)
- [llvm/lib/CodeGen/MIRParser/MIParser.cpp](llvm/lib/CodeGen/MIRParser/MIParser.cpp)
- [llvm/lib/CodeGen/MachineBasicBlock.cpp](llvm/lib/CodeGen/MachineBasicBlock.cpp)
- [llvm/lib/CodeGen/MachineSink.cpp](llvm/lib/CodeGen/MachineSink.cpp)
- [llvm/lib/CodeGen/PHIElimination.cpp](llvm/lib/CodeGen/PHIElimination.cpp)
- [llvm/lib/CodeGen/ProcessImplicitDefs.cpp](llvm/lib/CodeGen/ProcessImplicitDefs.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.h)
- [llvm/lib/Target/ARM/ARMFrameLowering.cpp](llvm/lib/Target/ARM/ARMFrameLowering.cpp)
- [llvm/lib/Target/ARM/ARMSubtarget.cpp](llvm/lib/Target/ARM/ARMSubtarget.cpp)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-split-critical-edge-undef-phi-source.mir)
- [llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir](llvm/test/CodeGen/AMDGPU/phi-elimination-subrange-liveintervals.mir)
- [llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir](llvm/test/CodeGen/AMDGPU/process-implicit-defs-set-dead.mir)
- [llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir](llvm/test/CodeGen/Hexagon/phi-elim-subreg-lanes.mir)
- [llvm/test/CodeGen/MIR/Generic/basic-blocks.mir](llvm/test/CodeGen/MIR/Generic/basic-blocks.mir)
- [llvm/test/CodeGen/MIR/Generic/fp-infinity.mir](llvm/test/CodeGen/MIR/Generic/fp-infinity.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-cleanup-funclet-entry.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-ehcont-target.mir)
- [llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir](llvm/test/CodeGen/MIR/Generic/machine-basic-block-max-bytes-for-alignment-errors.mir)
- [llvm/test/CodeGen/X86/phi-elimination-dead-def.mir](llvm/test/CodeGen/X86/phi-elimination-dead-def.mir)
- [llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir](llvm/test/CodeGen/X86/postra-machine-sink-eh-pad.mir)
- [llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir](llvm/test/CodeGen/X86/process-implicit-defs-physreg-dead.mir)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info-warn-malformed.test)
- [llvm/test/tools/llvm-readobj/ELF/call-graph-info.test](llvm/test/tools/llvm-readobj/ELF/call-graph-info.test)
- [llvm/test/tools/llvm-readobj/ELF/stack-sizes.test](llvm/test/tools/llvm-readobj/ELF/stack-sizes.test)
- [llvm/tools/llvm-readobj/ELFDumper.cpp](llvm/tools/llvm-readobj/ELFDumper.cpp)

</details>



BOLT (Binary Optimization and Link-Link Profile Guided Feedback-Guided Profile Information Information Feedback) Source: `# BOLT Post-Link Optimizer`

BOLT (Binary Optimization and Binary Optimization and Link-Link) is a post-link binary optimization framework developed by Meta to optimize post-link binaries (ELF format) using execution profile data. It operates by analyzing executable or shared library binaries, collecting profile data (e.g., from Linux `perf`), and rebuilding the binary with optimized code layout, function reordering, basic block reordering, and updated metadata (such as DWARF debug info and relocations).

## 1. Overview and Scope

BOLT operates directly on a stripped or unstripped ELF binary. Unlike source-based profile-guided optimization (PGO), BOLT requires no access to source code or compiler intermediate representation (LLVM IR). It parses the binary's ELF sections, constructs function CFGs, profiles the execution hot spots, applies a series of binary-level optimization passes, and writes out a fully functional, optimized binary.

---

### Sources
- `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`
- `[bolt/include/bolt/Core/BinaryContext.h:193-207]()`
- `[bolt/include/bolt/Core/BinaryFunction.h]()`

---

## 2. System Architecture and Data Flow

The central orchestrator of BOLT's pipeline is the `RewriteInstance` class. It manages the lifecycle of binary processing: parsing the input file, discovering symbols and functions, building Control Flow Graphs (CFGs), applying profile information, running optimization passes, and emitting the rewritten binary.

```mermaid
graph TD
    InputBin["Input Binary (ELFObjectFileBase)"] --> RI_Create["RewriteInstance::create()"]
    RI_Create --> Discover["RewriteInstance::discoverFileObjects()"]
    
    subgraph Profile_Aggregation ["Profile Data Aggregation"]
        PerfData["perf.data"] --> DataAggr["DataAggregator::readProfile()"]
        DataAggr --> BF_Profile["BinaryFunction::applyProfileData()"]
    end

    Discover --> Disasm["RewriteInstance::disassembleFunctions()"]
    Disasm --> CFG["RewriteInstance::buildFunctionsCFG()"]
    CFG --> BF_Profile
    
    subgraph Optimization_Passes ["Binary Optimization Passes"]
        ICF["IdenticalCodeFolding"]
        Reorder["ReorderFunctions"]
        LongJmp["LongJmpPass"]
    end
    
    BF_Profile --> Optimization_Passes
    Optimization_Passes --> Emit["RewriteInstance::run()"]
    Emit --> OutputBin["Optimized Binary"]
```

### Key Functions and Classes in the Pipeline
- `RewriteInstance::create()`: Sets up the initial binary state and target context `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`.
- `RewriteInstance::discoverFileObjects()`: Locates functions, symbols, and sections in the ELF binary `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`.
- `RewriteInstance::disassembleFunctions()`: Decodes machine instructions into internal representations `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`.
- `RewriteInstance::buildFunctionsCFG()`: Builds basic blocks and control flow edges `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`.
- `DataAggregator::readProfile()`: Parses raw profiling feeds (`perf.data` or YAML/pre-aggregated) `[bolt/lib/Profile/DataAggregator.cpp:1-14]()`.
- `BinaryFunction::applyProfileData()`: Maps execution counts to basic blocks and edges `[bolt/include/bolt/Core/BinaryFunction.h]()`.
- `RewriteInstance::run()`: Executes optimization passes and emits the binary `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`.

---

### Sources
- `[bolt/lib/Rewrite/RewriteInstance.cpp:9-38]()`
- `[bolt/lib/Profile/DataAggregator.cpp:1-14]()`
- `[bolt/include/bolt/Core/BinaryFunction.h]()`

---

## 3. Core Abstractions

### BinaryContext

`BinaryContext` is the central repository of global state for the binary being optimized. It wraps LLVM MC layer infrastructure and holds references to target definitions, sections, symbols, and relocations.

- **Target and Encoding**: Manages `MCAsmInfo`, `MCInstrInfo`, `MCSubtargetInfo`, `MCRegisterInfo`, and `MCDisassembler` pointers `[bolt/lib/Core/BinaryContext.cpp:150-172]()`.
- **Sections and Symbols**: Maintains mappings of ELF sections, symbols, and address ranges `[bolt/include/bolt/Core/BinaryContext.h:205-207]()`.
- **Debug Context**: Holds DWARF contexts for updating debug information `[bolt/lib/Core/BinaryContext.cpp:166]()`.
- **Relocations**: Tracks and processes binary-level relocations `[bolt/lib/Core/Relocation.cpp]()`.
- **Build Properties**: Manages build IDs, GNU property notes (e.g., Branch Target Identification - BTI) `[bolt/include/bolt/Core/BinaryContext.h:199-203]()`.

---

### BinaryFunction

`BinaryFunction` represents an individual function in the binary, holding its decoded machine instructions organized into a set of `BinaryBasicBlock` objects forming a CFG.

- **Layout**: Tracks basic block sequences, entry points, and padding `[bolt/include/bolt/Core/BinaryFunction.h]()`.
- **Profiling Metadata**: Stores execution counts, branch misprediction rates, and hot/cold status `[bolt/include/bolt/Core/BinaryFunction.h]()`.
- **Exception Handling**: Manages landing pads and exception-handling tables (LSDA) `[bolt/include/bolt/Core/BinaryFunction.h]()`.
- **Loop Analysis**: Integrates loop information structures for nested loop optimizations `[bolt/include/bolt/Core/BinaryFunction.h]()`.

---

### Sources
- `[bolt/lib/Core/BinaryContext.cpp:150-181]()`
- `[bolt/include/bolt/Core/BinaryContext.h:193-207]()`
- `[bolt/include/bolt/Core/BinaryFunction.h]()`
- `[bolt/lib/Core/Relocation.cpp]()`

---

## 4. Profile Data Aggregation

The `DataAggregator` component parses execution profiles and translates them into internal edge and block execution weights.

### Supported Profile Formats
- **perf.data**: Linux `perf` record samples containing Last Branch Record (LBR) stacks or basic execution samples `[bolt/lib/Profile/DataAggregator.cpp:145-146]()`.
- **Pre-aggregated Profile (`--pa`)**: Compact text/binary format containing pre-computed branch taken and fall-through counts `[bolt/lib/Profile/DataAggregator.cpp:125-128]()`.
- **YAML Profile**: Human-readable and symbolized profile representation used for testing and deterministic builds `[bolt/lib/Rewrite/RewriteInstance.cpp:29]()`.

```mermaid
graph TD
    subgraph DataAggregator_Class ["DataAggregator (bolt/lib/Profile/DataAggregator.cpp)"]
        TraceMap["Traces: std::vector<Trace>"]
        BasicSamples["BasicSamples: std::unordered_map<uint64_t, uint64_t>"]
        MemSamples["MemSamples: std::vector<PerfMemSample>"]
        Returns["Returns: std::unordered_set<uint64_t>"]
    end

    subgraph Profile_Entities ["Code Entities"]
        Trace["struct Trace { uint64_t From, To, TakenCount, MispredCount }"]
        PerfMemSample["struct PerfMemSample"]
    end

    TraceMap -- "Contains" --> Trace
    MemSamples -- "Contains" --> PerfMemSample
```

### Key DataAggregator Methods
- `DataAggregator::addInputFile(StringRef Filename)`: Enqueues profile inputs for multi-threaded parsing `[bolt/lib/Profile/DataAggregator.cpp:168-170]()`.
- `DataAggregator::mergeFrom(const DataAggregator &Other)`: Combines counts and traces across runs or worker threads `[bolt/lib/Profile/DataAggregator.cpp:172-188]()`.

---

### Sources
- `[bolt/lib/Profile/DataAggregator.cpp:125-190]()`
- `[bolt/lib/Rewrite/RewriteInstance.cpp:29]()`

---

## 5. Relocation Handling

Because BOLT reorders functions and basic blocks, absolute and relative addresses within code sections change. BOLT uses a robust relocation resolution layer to update instruction operands and data references.

### Supported Architectures
- **X86-64**: Handles relocations such as `R_X86_64_PC32`, `R_X86_64_PLT32`, and `R_X86_64_GOTPCREL` `[bolt/lib/Core/Relocation.cpp:33-52]()`.
- **AArch64**: Manages ARM64 branch and data relocations including `R_AARCH64_CALL26`, `R_AARCH64_JUMP26`, and `R_AARCH64_ADR_PREL_LO21` `[bolt/lib/Core/Relocation.cpp:56-92]()`.
- **RISC-V**: Supports essential relocation types for target instruction patching `[bolt/lib/Core/Relocation.cpp:92]()`.

### Key Relocation Functions
- `isSupportedX86(uint32_t Type)`: Validates X86 relocation compatibility `[bolt/lib/Core/Relocation.cpp:33-52]()`.
- `isSupportedAArch64(uint32_t Type)`: Validates AArch64 relocation compatibility `[bolt/lib/Core/Relocation.cpp:56-92]()`.
- `getSizeForTypeX86(uint32_t Type)`: Returns patch byte-width for X86 relocations `[bolt/lib/Core/Relocation.cpp:92]()`.
- `getSizeForTypeAArch64(uint32_t Type)`: Returns patch byte-width for AArch64 relocations `[bolt/lib/Core/Relocation.cpp:92]()`.

---

### Sources
- `[bolt/lib/Core/Relocation.cpp:31-92]()`

---

## 6. DWARF Rewriting

When code blocks are moved, split, or modified, debugging metadata (`.debug_info`, `.debug_line`, `.debug_ranges`, `.debug_loc`) must be updated to maintain accurate stack traces and line number mappings.

### DWARFRewriter Processing Pipeline
- `getOrCreateDebugInfoThreadPool()`: Initializes thread pools to parallelize DWARF DIE updates across compilation units `[bolt/lib/Rewrite/DWARFRewriter.cpp:102-104]()`.
- `translateInputToOutputRanges()`: Remaps address ranges in debug line tables and range lists from input addresses to rewritten output locations `[bolt/lib/Rewrite/DWARFRewriter.cpp:106-140]()`.
- `translateInputToOutputLocationList()`: Adjusts location list entries (`DW_AT_location`) to match register and stack updates resulting from layout optimization `[bolt/lib/Rewrite/DWARFRewriter.cpp:142-190]()`.

---

### Sources
- `[bolt/lib/Rewrite/DWARFRewriter.cpp:102-190]()`

---

## 7. Optimization Passes

BOLT runs a sequence of optimization passes over the CFG representation of binary functions.

### Identical Code Folding (ICF)
Identifies functions or basic block sequences with identical instruction patterns, hashing them to merge duplicates and shrink binary footprint.
- Controlled via `--icf` and `IdenticalCodeFolding::ICFLevel` `[bolt/lib/Rewrite/RewriteInstance.cpp:100-102]()`.
- Registered as part of the optimization pass pipeline in `RewriteInstance` `[bolt/lib/Rewrite/RewriteInstance.cpp:21]()`.

### Function Reordering and Layout
- `ReorderFunctions`: Groups hot functions together and pushes cold functions to separate sections to maximize instruction cache locality `[bolt/lib/Rewrite/RewriteInstance.cpp:24]()`.
- Basic block reordering uses execution profiles to place frequently executed basic block chains sequentially.

### Architecture-Specific Passes
- **LongJmpPass**: Automatically inserts branch trampolines when basic block reordering pushes jump targets out of immediate range `[bolt/include/bolt/Passes/LongJmp.h]()`, `[bolt/lib/Passes/LongJmp.cpp]()`.
- **PAuthGadgetScanner**: Scans AArch64 binaries for security vulnerabilities or pointer authentication bypasses and instruments mitigations `[bolt/lib/Rewrite/RewriteInstance.cpp:23]()`.

---

### Sources
- `[bolt/lib/Rewrite/RewriteInstance.cpp:20-24]`
- `[bolt/lib/Rewrite/RewriteInstance.cpp:100-102]`
- `[bolt/include/bolt/Passes/LongJmp.h]()`
- `[bolt/lib/Passes/LongJmp.cpp]()`

---

## 8. Target Support Matrix

| Feature / Subsystem | X86-64 Implementation | AArch64 Implementation |
| :--- | :--- | :--- |
| **Instruction Decoding / Encoding** | LLVM X86 MC Layer | LLVM AArch64 MC Layer |
| **Relocation Types** | `R_X86_64_*` (PC32, PLT32, GOTPCREL) `[bolt/lib/Core/Relocation.cpp:33-52]()` | `R_AARCH64_*` (CALL26, JUMP26, ADR_PREL_LO21) `[bolt/lib/Core/Relocation.cpp:56-92]()` |
| **Branch Long Jumps** | Relocation/Stub patching | Trampoline insertion via `LongJmpPass` `[bolt/lib/Passes/LongJmp.cpp]()` |
| **Security / Extensions** | Control-flow enforcement (CET) support | Pointer Authentication (PAuth) & BTI support `[bolt/lib/Rewrite/RewriteInstance.cpp:23]()` |

---

### Sources
- `[bolt/lib/Core/Relocation.cpp:33-92]()`
- `[bolt/lib/Passes/LongJmp.cpp]()`
- `[bolt/lib/Rewrite/RewriteInstance.cpp:23]()`

---

# Page: OpenMP Runtime and Offload Infrastructure

# OpenMP Runtime and Offload Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/AST/Attr.h](clang/include/clang/AST/Attr.h)
- [clang/include/clang/AST/OpenMPClause.h](clang/include/clang/AST/OpenMPClause.h)
- [clang/include/clang/Basic/DiagnosticParseKinds.td](clang/include/clang/Basic/DiagnosticParseKinds.td)
- [clang/include/clang/Basic/DiagnosticSerializationKinds.td](clang/include/clang/Basic/DiagnosticSerializationKinds.td)
- [clang/include/clang/Basic/Module.h](clang/include/clang/Basic/Module.h)
- [clang/include/clang/Lex/ModuleMap.h](clang/include/clang/Lex/ModuleMap.h)
- [clang/include/clang/Sema/SemaOpenMP.h](clang/include/clang/Sema/SemaOpenMP.h)
- [clang/include/clang/Serialization/ASTBitCodes.h](clang/include/clang/Serialization/ASTBitCodes.h)
- [clang/include/clang/Serialization/ASTReader.h](clang/include/clang/Serialization/ASTReader.h)
- [clang/include/clang/Serialization/ASTWriter.h](clang/include/clang/Serialization/ASTWriter.h)
- [clang/include/clang/Serialization/ModuleFile.h](clang/include/clang/Serialization/ModuleFile.h)
- [clang/include/clang/Serialization/SourceLocationEncoding.h](clang/include/clang/Serialization/SourceLocationEncoding.h)
- [clang/lib/AST/AttrImpl.cpp](clang/lib/AST/AttrImpl.cpp)
- [clang/lib/AST/OpenMPClause.cpp](clang/lib/AST/OpenMPClause.cpp)
- [clang/lib/Basic/Module.cpp](clang/lib/Basic/Module.cpp)
- [clang/lib/CodeGen/CGOpenMPRuntime.cpp](clang/lib/CodeGen/CGOpenMPRuntime.cpp)
- [clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp](clang/lib/CodeGen/CGOpenMPRuntimeGPU.cpp)
- [clang/lib/CodeGen/CGStmtOpenMP.cpp](clang/lib/CodeGen/CGStmtOpenMP.cpp)
- [clang/lib/Lex/ModuleMap.cpp](clang/lib/Lex/ModuleMap.cpp)
- [clang/lib/Parse/ParseOpenMP.cpp](clang/lib/Parse/ParseOpenMP.cpp)
- [clang/lib/Sema/SemaOpenMP.cpp](clang/lib/Sema/SemaOpenMP.cpp)
- [clang/lib/Serialization/ASTReader.cpp](clang/lib/Serialization/ASTReader.cpp)
- [clang/lib/Serialization/ASTWriter.cpp](clang/lib/Serialization/ASTWriter.cpp)
- [clang/lib/Serialization/GlobalModuleIndex.cpp](clang/lib/Serialization/GlobalModuleIndex.cpp)
- [clang/test/ClangScanDeps/modules-directory-deps.c](clang/test/ClangScanDeps/modules-directory-deps.c)
- [clang/test/Modules/added-implicit-members.cpp](clang/test/Modules/added-implicit-members.cpp)
- [clang/test/Modules/cxx20-import-paths.cpp](clang/test/Modules/cxx20-import-paths.cpp)
- [clang/test/Modules/prune-non-affecting-module-map-skipped-ranges.m](clang/test/Modules/prune-non-affecting-module-map-skipped-ranges.m)
- [clang/test/Modules/stdin-source-locations.cppm](clang/test/Modules/stdin-source-locations.cppm)
- [clang/test/Modules/validate-directory-dependencies.c](clang/test/Modules/validate-directory-dependencies.c)
- [clang/test/OpenMP/debug-info-ompirbuilder-handoff.c](clang/test/OpenMP/debug-info-ompirbuilder-handoff.c)
- [clang/test/OpenMP/flatten_codegen.cpp](clang/test/OpenMP/flatten_codegen.cpp)
- [clang/test/OpenMP/flatten_floating_bounds_sema.c](clang/test/OpenMP/flatten_floating_bounds_sema.c)
- [clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp](clang/test/OpenMP/nvptx_target_teams_ompx_bare_kernel_environment_codegen.cpp)
- [clang/test/OpenMP/requires_module.cpp](clang/test/OpenMP/requires_module.cpp)
- [clang/test/OpenMP/requires_pch.cpp](clang/test/OpenMP/requires_pch.cpp)
- [clang/test/OpenMP/target_map_address_space_codegen.c](clang/test/OpenMP/target_map_address_space_codegen.c)
- [clang/test/OpenMP/target_vtable_codegen_incomplete.cpp](clang/test/OpenMP/target_vtable_codegen_incomplete.cpp)
- [clang/test/OpenMP/teams_generic_loop_codegen.cpp](clang/test/OpenMP/teams_generic_loop_codegen.cpp)
- [clang/test/OpenMP/teams_generic_loop_reduction_codegen.cpp](clang/test/OpenMP/teams_generic_loop_reduction_codegen.cpp)
- [clang/test/OpenMP/teams_generic_loop_reduction_distribute_codegen.cpp](clang/test/OpenMP/teams_generic_loop_reduction_distribute_codegen.cpp)
- [clang/unittests/Serialization/CMakeLists.txt](clang/unittests/Serialization/CMakeLists.txt)
- [clang/unittests/Serialization/ResolveImportedPathTest.cpp](clang/unittests/Serialization/ResolveImportedPathTest.cpp)
- [clang/unittests/Serialization/SourceLocationEncodingTest.cpp](clang/unittests/Serialization/SourceLocationEncodingTest.cpp)
- [flang/docs/OpenMPSupport.md](flang/docs/OpenMPSupport.md)
- [flang/lib/Lower/OpenMP/ClauseProcessor.cpp](flang/lib/Lower/OpenMP/ClauseProcessor.cpp)
- [flang/lib/Lower/OpenMP/ClauseProcessor.h](flang/lib/Lower/OpenMP/ClauseProcessor.h)
- [flang/lib/Lower/OpenMP/OpenMP.cpp](flang/lib/Lower/OpenMP/OpenMP.cpp)
- [flang/lib/Lower/OpenMP/Utils.cpp](flang/lib/Lower/OpenMP/Utils.cpp)
- [flang/lib/Lower/OpenMP/Utils.h](flang/lib/Lower/OpenMP/Utils.h)
- [flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp](flang/lib/Optimizer/OpenACC/Transforms/ACCUseDeviceCanonicalizer.cpp)
- [flang/test/Integration/OpenMP/atomic-capture-release.f90](flang/test/Integration/OpenMP/atomic-capture-release.f90)
- [flang/test/Integration/OpenMP/privatization-barrier.f90](flang/test/Integration/OpenMP/privatization-barrier.f90)
- [flang/test/Lower/OpenMP/lastprivate-iv.f90](flang/test/Lower/OpenMP/lastprivate-iv.f90)
- [flang/test/Lower/OpenMP/linear-allocatable.f90](flang/test/Lower/OpenMP/linear-allocatable.f90)
- [flang/test/Lower/OpenMP/loop-pointer-variable.f90](flang/test/Lower/OpenMP/loop-pointer-variable.f90)
- [flang/test/Lower/OpenMP/simd-linear.f90](flang/test/Lower/OpenMP/simd-linear.f90)
- [flang/test/Lower/OpenMP/taskloop.f90](flang/test/Lower/OpenMP/taskloop.f90)
- [flang/test/Semantics/OpenMP/taskwait-nowait.f90](flang/test/Semantics/OpenMP/taskwait-nowait.f90)
- [flang/test/Transforms/licm-acc-atomic.fir](flang/test/Transforms/licm-acc-atomic.fir)
- [llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h](llvm/include/llvm/Frontend/OpenMP/OMPIRBuilder.h)
- [llvm/include/llvm/Transforms/Utils/CodeExtractor.h](llvm/include/llvm/Transforms/Utils/CodeExtractor.h)
- [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp](llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp)
- [llvm/lib/Transforms/Utils/CodeExtractor.cpp](llvm/lib/Transforms/Utils/CodeExtractor.cpp)
- [llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp](llvm/unittests/Frontend/OpenMPIRBuilderTest.cpp)
- [llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp](llvm/unittests/Transforms/Utils/CodeExtractorTest.cpp)
- [mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td](mlir/include/mlir/Dialect/OpenACC/OpenACCOps.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td](mlir/include/mlir/Dialect/OpenMP/OpenMPClauses.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td](mlir/include/mlir/Dialect/OpenMP/OpenMPEnums.td)
- [mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td](mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td)
- [mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp](mlir/lib/Dialect/OpenACC/Transforms/ACCEmitRemarksData.cpp)
- [mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp](mlir/lib/Dialect/OpenMP/IR/OpenMPDialect.cpp)
- [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp](mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp)
- [mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir](mlir/test/Dialect/OpenACC/acc-emit-remarks-data.mlir)
- [mlir/test/Dialect/OpenACC/ops.mlir](mlir/test/Dialect/OpenACC/ops.mlir)
- [mlir/test/Dialect/OpenACC/side-effects.mlir](mlir/test/Dialect/OpenACC/side-effects.mlir)
- [mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir](mlir/test/Dialect/OpenMP/cli-canonical_loop-invalid.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects-critical.mlir](mlir/test/Dialect/OpenMP/memory-effects-critical.mlir)
- [mlir/test/Dialect/OpenMP/memory-effects.mlir](mlir/test/Dialect/OpenMP/memory-effects.mlir)
- [mlir/test/Dialect/OpenMP/ops.mlir](mlir/test/Dialect/OpenMP/ops.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-runtime-call-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir](mlir/test/Target/LLVMIR/omptarget-debug-shared-alloc-loc.mlir)
- [mlir/test/Target/LLVMIR/omptarget-wsloop.mlir](mlir/test/Target/LLVMIR/omptarget-wsloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-dispatch.mlir](mlir/test/Target/LLVMIR/openmp-dispatch.mlir)
- [mlir/test/Target/LLVMIR/openmp-iterator.mlir](mlir/test/Target/LLVMIR/openmp-iterator.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir](mlir/test/Target/LLVMIR/openmp-llvm-invalid.mlir)
- [mlir/test/Target/LLVMIR/openmp-llvm.mlir](mlir/test/Target/LLVMIR/openmp-llvm.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-charbox.mlir](mlir/test/Target/LLVMIR/openmp-task-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-task-privatization.mlir](mlir/test/Target/LLVMIR/openmp-task-privatization.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancel.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-cancellation-point.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir](mlir/test/Target/LLVMIR/openmp-taskloop-charbox.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskloop.mlir](mlir/test/Target/LLVMIR/openmp-taskloop.mlir)
- [mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir](mlir/test/Target/LLVMIR/openmp-taskwait-depend.mlir)
- [mlir/test/Target/LLVMIR/openmp-todo.mlir](mlir/test/Target/LLVMIR/openmp-todo.mlir)
- [mlir/test/lib/IR/TestSideEffects.cpp](mlir/test/lib/IR/TestSideEffects.cpp)
- [offload/include/OpenMP/Mapping.h](offload/include/OpenMP/Mapping.h)
- [offload/include/OpenMP/OffloadRTL.h](offload/include/OpenMP/OffloadRTL.h)
- [offload/include/PluginManager.h](offload/include/PluginManager.h)
- [offload/include/Shared/SourceInfo.h](offload/include/Shared/SourceInfo.h)
- [offload/include/device.h](offload/include/device.h)
- [offload/liboffload/API/Context.td](offload/liboffload/API/Context.td)
- [offload/liboffload/API/Device.td](offload/liboffload/API/Device.td)
- [offload/liboffload/API/Memory.td](offload/liboffload/API/Memory.td)
- [offload/liboffload/API/Platform.td](offload/liboffload/API/Platform.td)
- [offload/liboffload/API/Program.td](offload/liboffload/API/Program.td)
- [offload/liboffload/API/Queue.td](offload/liboffload/API/Queue.td)
- [offload/liboffload/src/OffloadImpl.cpp](offload/liboffload/src/OffloadImpl.cpp)
- [offload/libompaccsupport/Mapping.cpp](offload/libompaccsupport/Mapping.cpp)
- [offload/libompaccsupport/PluginManager.cpp](offload/libompaccsupport/PluginManager.cpp)
- [offload/libompaccsupport/device.cpp](offload/libompaccsupport/device.cpp)
- [offload/libomptarget/OffloadRTL.cpp](offload/libomptarget/OffloadRTL.cpp)
- [offload/libomptarget/OpenMP/API.cpp](offload/libomptarget/OpenMP/API.cpp)
- [offload/libomptarget/OpenMP/InteropAPI.cpp](offload/libomptarget/OpenMP/InteropAPI.cpp)
- [offload/libomptarget/interface.cpp](offload/libomptarget/interface.cpp)
- [offload/libomptarget/omptarget.cpp](offload/libomptarget/omptarget.cpp)
- [offload/libomptarget/private.h](offload/libomptarget/private.h)
- [offload/plugins-nextgen/amdgpu/dynamic_hsa/hsa.cpp](offload/plugins-nextgen/amdgpu/dynamic_hsa/hsa.cpp)
- [offload/plugins-nextgen/amdgpu/dynamic_hsa/hsa_ext_amd.h](offload/plugins-nextgen/amdgpu/dynamic_hsa/hsa_ext_amd.h)
- [offload/plugins-nextgen/amdgpu/src/rtl.cpp](offload/plugins-nextgen/amdgpu/src/rtl.cpp)
- [offload/plugins-nextgen/common/include/OffloadError.h](offload/plugins-nextgen/common/include/OffloadError.h)
- [offload/plugins-nextgen/common/include/PluginInterface.h](offload/plugins-nextgen/common/include/PluginInterface.h)
- [offload/plugins-nextgen/common/src/PluginInterface.cpp](offload/plugins-nextgen/common/src/PluginInterface.cpp)
- [offload/plugins-nextgen/cuda/src/rtl.cpp](offload/plugins-nextgen/cuda/src/rtl.cpp)
- [offload/plugins-nextgen/host/src/rtl.cpp](offload/plugins-nextgen/host/src/rtl.cpp)
- [offload/plugins-nextgen/level_zero/include/L0Device.h](offload/plugins-nextgen/level_zero/include/L0Device.h)
- [offload/plugins-nextgen/level_zero/include/L0Kernel.h](offload/plugins-nextgen/level_zero/include/L0Kernel.h)
- [offload/plugins-nextgen/level_zero/src/L0Device.cpp](offload/plugins-nextgen/level_zero/src/L0Device.cpp)
- [offload/plugins-nextgen/level_zero/src/L0Kernel.cpp](offload/plugins-nextgen/level_zero/src/L0Kernel.cpp)
- [offload/test/offloading/disable_default_device.c](offload/test/offloading/disable_default_device.c)
- [offload/test/offloading/force-usm.cpp](offload/test/offloading/force-usm.cpp)
- [offload/test/offloading/info.c](offload/test/offloading/info.c)
- [offload/test/offloading/info_nowait.c](offload/test/offloading/info_nowait.c)
- [offload/test/offloading/offload_disabled.c](offload/test/offloading/offload_disabled.c)
- [offload/test/offloading/target_map_incomplete_type.cpp](offload/test/offloading/target_map_incomplete_type.cpp)
- [offload/unittests/OffloadAPI/CMakeLists.txt](offload/unittests/OffloadAPI/CMakeLists.txt)
- [offload/unittests/OffloadAPI/common/Properties.hpp](offload/unittests/OffloadAPI/common/Properties.hpp)
- [offload/unittests/OffloadAPI/device/olGetDeviceInfo.cpp](offload/unittests/OffloadAPI/device/olGetDeviceInfo.cpp)
- [offload/unittests/OffloadAPI/device/olGetDeviceInfoSize.cpp](offload/unittests/OffloadAPI/device/olGetDeviceInfoSize.cpp)
- [offload/unittests/OffloadAPI/memory/olMemIsAccessible.cpp](offload/unittests/OffloadAPI/memory/olMemIsAccessible.cpp)
- [offload/unittests/OffloadAPI/memory/olMemcpy.cpp](offload/unittests/OffloadAPI/memory/olMemcpy.cpp)
- [offload/unittests/OffloadAPI/platform/olGetPlatformInfo.cpp](offload/unittests/OffloadAPI/platform/olGetPlatformInfo.cpp)
- [offload/unittests/OffloadAPI/platform/olGetPlatformInfoSize.cpp](offload/unittests/OffloadAPI/platform/olGetPlatformInfoSize.cpp)
- [offload/unittests/OffloadAPI/platform/olIteratePlatforms.cpp](offload/unittests/OffloadAPI/platform/olIteratePlatforms.cpp)
- [offload/unittests/OffloadAPI/program/olIterateCompatibleDevices.cpp](offload/unittests/OffloadAPI/program/olIterateCompatibleDevices.cpp)
- [openmp/runtime/test/transform/flatten/floating-bounds.c](openmp/runtime/test/transform/flatten/floating-bounds.c)
- [openmp/runtime/test/transform/flatten/mixed-sign.c](openmp/runtime/test/transform/flatten/mixed-sign.c)

</details>



This page documents the LLVM OpenMP infrastructure, spanning frontend semantic analysis in Clang (`SemaOpenMP`), IR generation via `OMPIRBuilder` and MLIR, the core CPU runtime library (`libomp`), and the unified offloading framework (`offload/` and `libompaccsupport`) used to execute OpenMP target regions on accelerators like AMDGPU, NVIDIA GPUs, and Intel Level Zero devices [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:10-13](), [offload/liboffload/src/OffloadImpl.cpp:1-12](), [clang/lib/Sema/SemaOpenMP.cpp:1-13]().

---

## 1. Overview of the OpenMP Stack

The OpenMP implementation in LLVM consists of three primary layers:
1.  **Frontend/IR Generation**: Clang (`SemaOpenMP.cpp`) and Flang (`OpenMP.cpp`) perform semantic checks and use `OMPIRBuilder` to lower directives into LLVM IR and runtime calls [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:10-13](), [clang/lib/Sema/SemaOpenMP.cpp:8-12](), [flang/lib/Lower/OpenMP/OpenMP.cpp:1-15]().
2.  **Host Runtime (`libomp`)**: Manages CPU threads (`kmp_runtime.cpp`), tasking (`kmp_tasking.cpp`), and synchronization barriers (`kmp_barrier.cpp`) in `openmp/runtime` [openmp/runtime/src/kmp_runtime.cpp:1-12]()].
3.  **Offload Infrastructure**: A target-independent runtime layer (`offload/libompaccsupport` and `offload/liboffload`) bridging host execution to target-specific plugins (`plugins-nextgen`) [offload/libompaccsupport/device.cpp:1-15](), [offload/liboffload/src/OffloadImpl.cpp:1-12]().

### Component Interaction Diagram
The following diagram maps the logical flow from source code to device execution, bridging system components to concrete code entities.

"OpenMP Stack: Source to Device"
```mermaid
graph TD
    subgraph Frontend_Space
        Clang["Clang Frontend (SemaOpenMP.cpp)"] -- "Semantic Analysis" --> OMPIRB["OMPIRBuilder (OMPIRBuilder.cpp)"]
        Flang["Flang Frontend (OpenMP.cpp)"] -- "Lowering" --> OMPIRB
        OMPIRB -- "Generates" --> LLVMIR["LLVM IR with Runtime Calls"]
    end

    subgraph Host_Runtime_Space_openmp
        LLVMIR -- "CPU Execution" --> libomp["libomp (kmp_runtime.cpp)"]
        libomp -- "Manages Tasks" --> Tasks["kmp_tasking.cpp"]
        libomp -- "Sync" --> Barriers["kmp_barrier.cpp"]
    end

    subgraph Offload_Space_offload
        LLVMIR -- "Target Region" --> liboffload["liboffload / libompaccsupport (OffloadImpl.cpp)"]
        liboffload -- "Plugin Interface" --> PluginCommon["GenericPluginTy (PluginInterface.h)"]
        
        PluginCommon --> AMDGPU["AMDGPUPluginTy (rtl.cpp)"]
        PluginCommon --> CUDA["CUDAPluginTy (rtl.cpp)"]
        PluginCommon --> L0["L0PluginTy (L0Plugin.cpp)"]
    end

    AMDGPU --> GCN["AMD GPU Hardware"]
    CUDA --> NV["NVIDIA GPU Hardware"]
    L0 --> Intel["Intel GPU Hardware"]
```
Sources: [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:10-15](), [offload/plugins-nextgen/common/include/PluginInterface.h:60-65](), [offload/liboffload/src/OffloadImpl.cpp:14-20](), [clang/lib/Sema/SemaOpenMP.cpp:8-12](), [flang/lib/Lower/OpenMP/OpenMP.cpp:13]()

---

## 2. Clang Semantic Analysis for OpenMP (`SemaOpenMP`)

Clang's semantic analysis layer for OpenMP is implemented in `clang/lib/Sema/SemaOpenMP.cpp` and `clang/include/clang/Sema/SemaOpenMP.h`. It validates syntax, scopes, clauses, and data-sharing attributes for directives [clang/lib/Sema/SemaOpenMP.cpp:8-12]().

### Key Data Structures and Mechanisms
- **`DSAStackTy`**: A stack structure that tracks variable declarations used in OpenMP directives and clauses, managing data-sharing attributes (`DSA_shared`, `DSA_private`, `DSA_firstprivate`, `DSA_none`) [clang/lib/Sema/SemaOpenMP.cpp:72-112]().
- **`DSAVarData`**: Stores details about a variable's data-sharing attribute, including the directive kind (`DKind`), clause kind (`CKind`), modifiers, and private copies [clang/lib/Sema/SemaOpenMP.cpp:96-112]().
- **Map Clause Validation**: Functions such as `checkMapClauseExpressionBase` validate expressions passed to `map` clauses in target directives [clang/lib/Sema/SemaOpenMP.cpp:64-68]().

Sources: [clang/lib/Sema/SemaOpenMP.cpp:1-120]()

---

## 3. OMPIRBuilder and MLIR OpenMP Dialect Translation

The `OMPIRBuilder` is a target-independent utility used by Clang, Flang, and MLIR to generate LLVM IR for OpenMP directives, abstracting outlined functions for parallel regions and data environments [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:10-13]().

### Key Classes and Functions
- **`OpenMPIRBuilder`**: The central builder interface for generating instructions for directives like `parallel`, `for`, `task`, and `target` [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:10-13]().
- **`CanonicalLoopInfo`**: Represents a loop in canonical form manipulated during worksharing transformations [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:92-97]().
- **`OMPGridValues`**: Provides hardware-specific constants (warp size, max threads) for GPU target lowerings [llvm/include/llvm/Frontend/OpenMP/OMPGridValues.h]().

### MLIR Integration and Dialect Translation
- **MLIR OpenMP Dialect**: Defines operations such as `omp.parallel`, `omp.target`, and `omp.private` (`PrivateClauseOp`) [mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td]().
- **Translation**: `OpenMPToLLVMIRTranslation.cpp` maps MLIR operations and clause attributes (such as `ClauseScheduleKind`) to LLVM OpenMP builder calls [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:53-79]().
- **Allocation Stack Frames**: `OpenMPAllocStackFrame` tracks basic blocks where `alloca` instructions and deallocations occur during region translation [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:83-94]().
- **`LinearClauseProcessor`**: Manages state for translating `linear` clauses across basic blocks for `omp.wsloop` and `omp.simd` operations [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:143-177]().

Sources: [llvm/lib/Frontend/OpenMP/OMPIRBuilder.cpp:1-40](), [mlir/lib/Target/LLVMIR/Dialect/OpenMP/OpenMPToLLVMIRTranslation.cpp:13-177](), [mlir/include/mlir/Dialect/OpenMP/OpenMPOps.td]()

---

## 4. Host Runtime (`libomp` Architecture)

The host OpenMP runtime library (`libomp`), residing in `openmp/runtime`, implements multi-threaded CPU execution primitives.

### Core Source Files
- **`kmp_runtime.cpp`**: Manages global runtime initialization, thread pool allocation, environment variable parsing, and execution state coordination [openmp/runtime/src/kmp_runtime.cpp:1-50]().
- **`kmp_tasking.cpp`**: Implements task scheduling, task creation (`__kmpc_omp_task`), work-stealing queues, and task synchronization [openmp/runtime/src/kmp_tasking.cpp:1-50]().
- **`kmp_barrier.cpp`**: Implements scalable barrier synchronization mechanisms, including dissemination barriers and tree-structured barriers [openmp/runtime/src/kmp_barrier.cpp:1-50]().

Sources: [openmp/runtime/src/kmp_runtime.cpp:1-50](), [openmp/runtime/src/kmp_tasking.cpp:1-50](), [openmp/runtime/src/kmp_barrier.cpp:1-50]()

---

## 5. Offload Infrastructure, `libompaccsupport`, and Plugins-Nextgen

The offload infrastructure (`offload/`) coordinates target device execution via `libompaccsupport`, `liboffload`, and target-independent plugins (`plugins-nextgen`) [offload/libompaccsupport/device.cpp:1-15](), [offload/liboffload/src/OffloadImpl.cpp:1-12]().

### Plugin Interface Hierarchy
The plugin interface (`offload/plugins-nextgen/common/include/PluginInterface.h`) defines abstract base classes implemented by hardware backends.

| Base Class | Purpose | Key Implementations |
| :--- | :--- | :--- |
| `GenericPluginTy` | Manages driver initialization, device discovery, and plugin state. | `AMDGPUPluginTy` [offload/plugins-nextgen/amdgpu/src/rtl.cpp](), `L0PluginTy` [offload/plugins-nextgen/level_zero/src/L0Plugin.cpp]() |
| `GenericDeviceTy` | Represents a physical accelerator; manages memory allocation (`allocData`) and queues. | `AMDGPUDeviceTy` [offload/plugins-nextgen/amdgpu/src/rtl.cpp](), `L0DeviceTy` [offload/plugins-nextgen/level_zero/src/L0Device.cpp:162-169]() |
| `GenericKernelTy` | Represents an executable kernel on the device; manages launch arguments and execution modes. | `AMDGPUKernelTy` [offload/plugins-nextgen/amdgpu/src/rtl.cpp](), `L0KernelTy` [offload/plugins-nextgen/level_zero/src/L0Kernel.cpp]() |
| `GlobalHandler` | Manages global variable symbol lookup and data transfer between host and device images. | `GlobalHandler` [offload/plugins-nextgen/common/include/PluginInterface.h:34]() |

### Implementation Details: Level Zero Plugin
The Level Zero plugin (Intel GPUs) uses the OneAPI Level Zero driver interface [offload/plugins-nextgen/level_zero/src/L0Device.cpp:1-15]().
- **Queue and Device Discovery**: `L0DeviceTy::scanQueueGroups` queries command queue groups to identify compute-capable queues and cooperative kernel support [offload/plugins-nextgen/level_zero/src/L0Device.cpp:104-138]().

### Implementation Details: AMDGPU Plugin
The AMDGPU plugin interfaces with the HSA runtime [offload/plugins-nextgen/amdgpu/src/rtl.cpp:1-15]().
- **Timestamp Queries**: `getSystemTimestampInNs` queries HSA system timestamps for profiling and OMPT tracing [offload/plugins-nextgen/amdgpu/src/rtl.cpp:156-165]().

### The `liboffload` API and `libompaccsupport`
The `liboffload` library (`offload/liboffload/`) provides a clean C API (`ol_*` functions) implemented over the plugin infrastructure [offload/liboffload/src/OffloadImpl.cpp:1-20](), while `libompaccsupport` (`offload/libompaccsupport/`) bridges OpenMP target constructs with device management.
- **`ol_platform_impl_t`**: Wraps `GenericPluginTy` and manages active platforms and device lists [offload/liboffload/src/OffloadImpl.cpp:29-70]().
- **`ol_device_impl_t`**: Wraps `GenericDeviceTy` and node information trees (`InfoTreeNode`) [offload/liboffload/src/OffloadImpl.cpp:74-84]().
- **`DeviceTy`**: Manages device geometry properties (`initGeometryProps`), thread limits, and contexts in `offload/libompaccsupport/device.cpp` [offload/libompaccsupport/device.cpp:78-146]().

"Offload Plugin Entity Mapping"
```mermaid
classDiagram
    class GenericPluginTy {
        +init()
        +deinit()
        +getNumDevices()
        +getDevice(Id)
    }
    class GenericDeviceTy {
        +dataAlloc(size)
        +synchronize(async_info)
        +getMaxBlockSharedMemSize()
    }
    class GenericKernelTy {
        +init(GenericDevice, Image)
        +launch(GenericDevice, LaunchArgs, AsyncInfoWrapper)
        +getName()
    }
    class AMDGPUPluginTy
    class L0PluginTy
    class AMDGPUDeviceTy
    class L0DeviceTy {
        +scanQueueGroups()
        +initImpl()
    }
    class ol_platform_impl_t {
        +UniquePtr~GenericPluginTy~ Plugin
        +SmallVector~ol_device_impl_t~ Devices
        +init()
        +destroy()
    }
    class ol_device_impl_t {
        +GenericDeviceTy* Device
        +ol_platform_impl_t& Platform
    }
    class AsyncInfoWrapperTy {
        +synchronize()
        +finalize(Error&)
    }

    GenericPluginTy <|-- AMDGPUPluginTy
    GenericPluginTy <|-- L0PluginTy
    GenericDeviceTy <|-- AMDGPUDeviceTy
    GenericDeviceTy <|-- L0DeviceTy

    ol_platform_impl_t --> GenericPluginTy : owns
    ol_platform_impl_t --> ol_device_impl_t : manages
    ol_device_impl_t --> GenericDeviceTy : wraps
```
Sources: [offload/plugins-nextgen/common/include/PluginInterface.h:60-70](), [offload/liboffload/src/OffloadImpl.cpp:29-84](), [offload/libompaccsupport/device.cpp:78-146](), [offload/plugins-nextgen/level_zero/src/L0Device.cpp:104-138]()

---

## 6. Kernel Launch, Environment, and Error Handling

The offload runtime manages execution environments for kernel launches to support OpenMP target constructs, reductions, and dynamic group memory.

- **Kernel Launch and Execution**: `GenericKernelTy::launch` performs thread limit validation, block memory checks, and invokes `launchImpl` along with profiler callbacks [offload/plugins-nextgen/common/src/PluginInterface.cpp:73-138]().
- **Asynchronous Wrappers**: `AsyncInfoWrapperTy` wraps `__tgt_async_info` to manage asynchronous device queues and ensure associated allocations are freed only after synchronization [offload/plugins-nextgen/common/include/PluginInterface.h:118-178](), [offload/plugins-nextgen/common/src/PluginInterface.cpp:41-67]().
- **Error Handling**: The framework defines a unified error handling system using `Plugin::error` and `Plugin::check` to wrap driver status codes into LLVM `Error` objects [offload/plugins-nextgen/common/include/PluginInterface.h:71-104]().

Sources: [offload/plugins-nextgen/common/src/PluginInterface.cpp:41-143](), [offload/plugins-nextgen/common/include/PluginInterface.h:71-178]()

---

# Page: libclc, ORC JIT Runtime, libsycl, and Polly

# libclc, ORC JIT Runtime, libsycl, and Polly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/Analysis/MustExecute.h](llvm/include/llvm/Analysis/MustExecute.h)
- [llvm/lib/Analysis/MustExecute.cpp](llvm/lib/Analysis/MustExecute.cpp)
- [llvm/lib/Transforms/Scalar/ADCE.cpp](llvm/lib/Transforms/Scalar/ADCE.cpp)
- [llvm/lib/Transforms/Scalar/DFAJumpThreading.cpp](llvm/lib/Transforms/Scalar/DFAJumpThreading.cpp)
- [llvm/lib/Transforms/Scalar/EarlyCSE.cpp](llvm/lib/Transforms/Scalar/EarlyCSE.cpp)
- [llvm/lib/Transforms/Scalar/ExpandMemCmp.cpp](llvm/lib/Transforms/Scalar/ExpandMemCmp.cpp)
- [llvm/lib/Transforms/Scalar/Float2Int.cpp](llvm/lib/Transforms/Scalar/Float2Int.cpp)
- [llvm/lib/Transforms/Scalar/JumpTableToSwitch.cpp](llvm/lib/Transforms/Scalar/JumpTableToSwitch.cpp)
- [llvm/lib/Transforms/Scalar/LICM.cpp](llvm/lib/Transforms/Scalar/LICM.cpp)
- [llvm/lib/Transforms/Scalar/LoopIdiomRecognize.cpp](llvm/lib/Transforms/Scalar/LoopIdiomRecognize.cpp)
- [llvm/lib/Transforms/Scalar/LoopPredication.cpp](llvm/lib/Transforms/Scalar/LoopPredication.cpp)
- [llvm/lib/Transforms/Scalar/LowerMatrixIntrinsics.cpp](llvm/lib/Transforms/Scalar/LowerMatrixIntrinsics.cpp)
- [llvm/lib/Transforms/Scalar/MergeICmps.cpp](llvm/lib/Transforms/Scalar/MergeICmps.cpp)
- [llvm/lib/Transforms/Scalar/PartiallyInlineLibCalls.cpp](llvm/lib/Transforms/Scalar/PartiallyInlineLibCalls.cpp)
- [llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp](llvm/lib/Transforms/Scalar/SimpleLoopUnswitch.cpp)
- [llvm/lib/Transforms/Utils/LoopUnrollAndJam.cpp](llvm/lib/Transforms/Utils/LoopUnrollAndJam.cpp)
- [llvm/test/Analysis/MustExecute/no-preheader.ll](llvm/test/Analysis/MustExecute/no-preheader.ll)
- [llvm/test/Transforms/EarlyCSE/commute.ll](llvm/test/Transforms/EarlyCSE/commute.ll)
- [llvm/test/Transforms/JumpTableToSwitch/callee-type-mismatch.ll](llvm/test/Transforms/JumpTableToSwitch/callee-type-mismatch.ll)
- [llvm/test/Transforms/JumpTableToSwitch/gep-flags.ll](llvm/test/Transforms/JumpTableToSwitch/gep-flags.ll)
- [llvm/test/Transforms/JumpTableToSwitch/ub-calls.ll](llvm/test/Transforms/JumpTableToSwitch/ub-calls.ll)
- [llvm/test/Transforms/LICM/Inputs/thread-model-single.ll](llvm/test/Transforms/LICM/Inputs/thread-model-single.ll)
- [llvm/test/Transforms/LICM/hoist-binop.ll](llvm/test/Transforms/LICM/hoist-binop.ll)
- [llvm/test/Transforms/LICM/promote-single-thread.ll](llvm/test/Transforms/LICM/promote-single-thread.ll)
- [llvm/test/Transforms/LICM/scalar-promote-aa-tags.ll](llvm/test/Transforms/LICM/scalar-promote-aa-tags.ll)
- [llvm/test/Transforms/LoopIdiom/X86/ctlz.ll](llvm/test/Transforms/LoopIdiom/X86/ctlz.ll)
- [llvm/test/Transforms/LoopIdiom/memset-inline-intrinsic.ll](llvm/test/Transforms/LoopIdiom/memset-inline-intrinsic.ll)
- [llvm/test/Transforms/LoopIdiom/right-shift-until-bittest.ll](llvm/test/Transforms/LoopIdiom/right-shift-until-bittest.ll)
- [llvm/test/Transforms/LoopIdiom/strlen.ll](llvm/test/Transforms/LoopIdiom/strlen.ll)
- [llvm/test/Transforms/LoopIdiom/wcslen-align.ll](llvm/test/Transforms/LoopIdiom/wcslen-align.ll)
- [llvm/test/Transforms/LoopSimplifyCFG/loop-not-in-simplify-form.ll](llvm/test/Transforms/LoopSimplifyCFG/loop-not-in-simplify-form.ll)
- [llvm/test/Transforms/PhaseOrdering/X86/ctlz-loop.ll](llvm/test/Transforms/PhaseOrdering/X86/ctlz-loop.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/nontrivial-unswitch-trivial-select.ll](llvm/test/Transforms/SimpleLoopUnswitch/nontrivial-unswitch-trivial-select.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/pr138509.ll](llvm/test/Transforms/SimpleLoopUnswitch/pr138509.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/pr219510.ll](llvm/test/Transforms/SimpleLoopUnswitch/pr219510.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-header-phi.ll](llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-header-phi.ll)
- [llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-parent-dedicated-exits.ll](llvm/test/Transforms/SimpleLoopUnswitch/trivial-unswitch-parent-dedicated-exits.ll)
- [llvm/utils/gn/build/BUILD.gn](llvm/utils/gn/build/BUILD.gn)
- [llvm/utils/gn/build/BUILDCONFIG.gn](llvm/utils/gn/build/BUILDCONFIG.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn](llvm/utils/gn/secondary/clang/lib/CodeGenUtils/BUILD.gn)
- [llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn](llvm/utils/gn/secondary/clang/tools/clang-repl/BUILD.gn)
- [llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn](llvm/utils/gn/secondary/clang/unittests/Interpreter/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/include/BUILD.gn](llvm/utils/gn/secondary/libcxx/include/BUILD.gn)
- [llvm/utils/gn/secondary/libcxx/src/BUILD.gn](llvm/utils/gn/secondary/libcxx/src/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn](llvm/utils/gn/secondary/llvm/lib/ExecutionEngine/Orc/Shared/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llc/lib/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/lli/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/llvm-jitlink/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn](llvm/utils/gn/secondary/llvm/tools/opt/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/Analysis/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/CodeGen/CGPluginTest/BUILD.gn)
- [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn](llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn)
- [orc-rt/CMakeLists.txt](orc-rt/CMakeLists.txt)
- [orc-rt/include/CMakeLists.txt](orc-rt/include/CMakeLists.txt)
- [orc-rt/include/orc-rt-c/bedrock/Session.h](orc-rt/include/orc-rt-c/bedrock/Session.h)
- [orc-rt/include/orc-rt-c/config.h.in](orc-rt/include/orc-rt-c/config.h.in)
- [orc-rt/include/orc-rt-c/support/Compiler.h](orc-rt/include/orc-rt-c/support/Compiler.h)
- [orc-rt/include/orc-rt-c/support/LogLevel.h](orc-rt/include/orc-rt-c/support/LogLevel.h)
- [orc-rt/include/orc-rt-c/support/Logging.h](orc-rt/include/orc-rt-c/support/Logging.h)
- [orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h](orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h)
- [orc-rt/include/orc-rt-internal/support/Environment.h](orc-rt/include/orc-rt-internal/support/Environment.h)
- [orc-rt/include/orc-rt-internal/support/sys/CacheControl.h](orc-rt/include/orc-rt-internal/support/sys/CacheControl.h)
- [orc-rt/include/orc-rt-internal/support/sys/Errno.h](orc-rt/include/orc-rt-internal/support/sys/Errno.h)
- [orc-rt/include/orc-rt-internal/tools/OptionParser.h](orc-rt/include/orc-rt-internal/tools/OptionParser.h)
- [orc-rt/include/orc-rt/connect-tcp/TCPConnector.h](orc-rt/include/orc-rt/connect-tcp/TCPConnector.h)
- [orc-rt/include/orc-rt/support/BitmaskEnum.h](orc-rt/include/orc-rt/support/BitmaskEnum.h)
- [orc-rt/include/orc-rt/support/Compiler.h](orc-rt/include/orc-rt/support/Compiler.h)
- [orc-rt/include/orc-rt/support/ExecutorAddress.h](orc-rt/include/orc-rt/support/ExecutorAddress.h)
- [orc-rt/include/orc-rt/support/Mangling.h](orc-rt/include/orc-rt/support/Mangling.h)
- [orc-rt/include/orc-rt/support/bit.h](orc-rt/include/orc-rt/support/bit.h)
- [orc-rt/lib/bedrock/CMakeLists.txt](orc-rt/lib/bedrock/CMakeLists.txt)
- [orc-rt/lib/bedrock/GDBJITRegistrar.cpp](orc-rt/lib/bedrock/GDBJITRegistrar.cpp)
- [orc-rt/lib/connect-socket/CMakeLists.txt](orc-rt/lib/connect-socket/CMakeLists.txt)
- [orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp](orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp)
- [orc-rt/lib/connect-tcp/CMakeLists.txt](orc-rt/lib/connect-tcp/CMakeLists.txt)
- [orc-rt/lib/connect-tcp/TCPConnectConnector.cpp](orc-rt/lib/connect-tcp/TCPConnectConnector.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp](orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.h](orc-rt/lib/connect-tcp/TCPConnectorHelpers.h)
- [orc-rt/lib/connect-tcp/TCPListenConnector.cpp](orc-rt/lib/connect-tcp/TCPListenConnector.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp)
- [orc-rt/lib/connect/CMakeLists.txt](orc-rt/lib/connect/CMakeLists.txt)
- [orc-rt/lib/support/CMakeLists.txt](orc-rt/lib/support/CMakeLists.txt)
- [orc-rt/test/tools/CMakeLists.txt](orc-rt/test/tools/CMakeLists.txt)
- [orc-rt/test/tools/orc-rt-log-check.cpp](orc-rt/test/tools/orc-rt-log-check.cpp)
- [orc-rt/test/tools/orc-rt-process-info-check.cpp](orc-rt/test/tools/orc-rt-process-info-check.cpp)
- [orc-rt/test/unit/CMakeLists.txt](orc-rt/test/unit/CMakeLists.txt)
- [orc-rt/test/unit/support/CAPICompileTest.c](orc-rt/test/unit/support/CAPICompileTest.c)
- [orc-rt/test/unit/support/CompilerTest.cpp](orc-rt/test/unit/support/CompilerTest.cpp)
- [orc-rt/test/unit/support/LoggingTest.cpp](orc-rt/test/unit/support/LoggingTest.cpp)
- [orc-rt/test/unit/support/ManglingTest.cpp](orc-rt/test/unit/support/ManglingTest.cpp)
- [orc-rt/test/unit/tools/OptionParserTest.cpp](orc-rt/test/unit/tools/OptionParserTest.cpp)
- [orc-rt/tools/ogre/CMakeLists.txt](orc-rt/tools/ogre/CMakeLists.txt)
- [orc-rt/tools/ogre/ogre.cpp](orc-rt/tools/ogre/ogre.cpp)

</details>



This page documents specialized runtime libraries, JIT infrastructures, polyhedral optimization frameworks, and analysis utilities within the LLVM project. This includes **libclc** for OpenCL C kernel execution, the **ORC-RT** bedrock and LLVM-side execution engine components, **llvm-jitlink**, the **libsycl** SYCL 2020 runtime implementation, **Polly** for polyhedral loop optimization, **llvm-ir2vec**, and **llvm-calc-occupancy`.

---

## 1. libclc: OpenCL C Library Implementation

`libclc` provides an implementation of the OpenCL C standard library for targets lacking native vendor libraries, targeting `amdgcn` (AMD GPU), `nvptx` (NVIDIA GPU), and SPIR-V architectures [libclc/CMakeLists.txt:25-29]().

### 1.1 Architecture and Build System
The library uses a tiered structure where target-specific overrides take precedence over portable generic implementations during the build [libclc/cmake/modules/AddLibclc.cmake:1-4]().

*   **Generic Layer**: Located in `clc/lib/generic`, containing portable definitions for math, atomic operations, and geometric primitives [libclc/CMakeLists.txt:198-203]().
*   **Target Overrides**: Target directories supply hardware-optimized routines and address space mappings (e.g., mapping private address space to value `5` for `amdgcn` [libclc/CMakeLists.txt:142-144]() and generic address space to `4` for SPIR-V [libclc/CMakeLists.txt:145-147]()).

Sources: [libclc/CMakeLists.txt:25-29](), [libclc/cmake/modules/AddLibclc.cmake:1-4](), [libclc/CMakeLists.txt:142-147](), [libclc/CMakeLists.txt:198-203]()

### 1.2 Math Function Implementation
Math primitives (`sin`, `cos`, `tan`) rely on minimax polynomial approximations compiled into optimized LLVM bitcode or SPIR-V modules [libclc/cmake/modules/AddLibclc.cmake:162-188]().

**libclc Compilation Pipeline (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    subgraph "Source Space"
        Generic["Generic Sources clc/lib/generic/*.cl"]
        TargetSpec["Target Sources clc/lib/amdgpu/*.cl"]
    end

    subgraph "Build Process"
        Merge["AddLibclc.cmake: libclc_add_sources()"]
        Compile["Clang (Target Triple)"]
        Link["llvm-link --internalize --only-needed"]
        Opt["opt -O3"]
    end

    Generic --> Merge
    TargetSpec --> Merge
    Merge --> Compile
    Compile --> Link
    Link --> Opt
    Opt --> FinalBC["target_name.bc / .spv"]

    style FinalBC stroke-width:2px
```
Sources: [libclc/CMakeLists.txt:171-192](), [libclc/cmake/modules/AddLibclc.cmake:8-41](), [libclc/cmake/modules/AddLibclc.cmake:155-190]()

---

## 2. ORC JIT Runtime (`orc-rt`) and LLVM-Side Execution Engine

The ORC JIT Runtime (`orc-rt`) provides executor-side bedrock infrastructure, coordinating memory management, symbol resolution, and task dispatching with the LLVM controller process.

### 2.1 Bedrock Architecture (`orc-rt`)
The bedrock runtime is structured around core coordination components:
*   `orc_rt::Session`: Manages executor-side state transitions (`Start`, `Attached`, `Detached`, `Shutdown`) [orc-rt/include/orc-rt/bedrock/Session.h:49-114](). Unit tests for `Session` are in `orc-rt/test/unit/bedrock/SessionTest.cpp` [orc-rt/test/unit/CMakeLists.txt:112]().
*   `orc_rt::Service`: Base interface for runtime extensions such as memory mappers and unwind info registrars [orc-rt/include/orc-rt/bedrock/Service.h:12-35]().
*   `orc_rt::SimpleNativeMemoryMap`: Implements low-level memory allocation, segment protection (`mprotect`), and execution of allocation actions (`reserve`, `initialize`, `deinitialize`, `release`) [orc-rt/include/orc-rt/bedrock/SimpleNativeMemoryMap.h:20-65](). Unit tests for `SimpleNativeMemoryMap` are in `orc-rt/test/unit/bedrock/SimpleNativeMemoryMapTest.cpp` and `orc-rt/test/unit/bedrock/sps/SimpleNativeMemoryMapSPSCITest.cpp` [orc-rt/test/unit/CMakeLists.txt:113](), [orc-rt/test/unit/CMakeLists.txt:122]().
*   `orc_rt::NativeDylibManager`: Handles dynamic library loading and symbol lookup on the target executor [orc-rt/include/orc-rt/bedrock/NativeDylibManager.h:25-70](). Unit tests for `NativeDylibManager` are in `orc-rt/test/unit/bedrock/NativeDylibManagerTest.cpp` and `orc-rt/test/unit/bedrock/sps/NativeDylibManagerSPSCITest.cpp` [orc-rt/test/unit/CMakeLists.txt:110](), [orc-rt/test/unit/CMakeLists.txt:120]().
*   **Simple Packed Serialization (SPS)**: Binary serialization protocol used for safe cross-process argument marshalling between the LLVM controller and target executor [orc-rt/include/orc-rt/connect/sps/SimpleRemoteCA.h:10-50](). The `orc-rt/test/unit/CMakeLists.txt` defines tests for SPS components like `SPSAllocActionTest.cpp` and `SimplePackedSerializationTest.cpp` [orc-rt/test/unit/CMakeLists.txt:75](), [orc-rt/test/unit/CMakeLists.txt:80](). The `SimpleRemoteCATest.cpp` tests the transport-independent half of the SimpleRemote protocol, covering payload encodings and the pending-call table [orc-rt/test/unit/CMakeLists.txt:136]().
*   `orc_rt::InProcessControllerAccess`: Facilitates in-process controller communication when running JIT tests or self-hosted execution [orc-rt/include/orc-rt/bedrock/InProcessControllerAccess.h:18-50](). Unit tests for this component are found in `bedrock/InProcessControllerAccessTest.cpp` [orc-rt/test/unit/CMakeLists.txt:109]().

Sources: [orc-rt/include/orc-rt/bedrock/Session.h:49-114](), [orc-rt/include/orc-rt/bedrock/Service.h:12-35](), [orc-rt/include/orc-rt/bedrock/SimpleNativeMemoryMap.h:20-65](), [orc-rt/include/orc-rt/bedrock/NativeDylibManager.h:25-70](), [orc-rt/include/orc-rt/connect/sps/SimpleRemoteCA.h:10-50](), [orc-rt/include/orc-rt/bedrock/InProcessControllerAccess.h:18-50](), [orc-rt/test/unit/CMakeLists.txt:75](), [orc-rt/test/unit/CMakeLists.txt:80](), [orc-rt/test/unit/CMakeLists.txt:109](), [orc-rt/test/unit/CMakeLists.txt:110](), [orc-rt/test/unit/CMakeLists.txt:112](), [orc-rt/test/unit/CMakeLists.txt:113](), [orc-rt/test/unit/CMakeLists.txt:120](), [orc-rt/test/unit/CMakeLists.txt:122](), [orc-rt/test/unit/CMakeLists.txt:136]()

### 2.2 LLVM-Side ORC ExecutionEngine Integration
On the LLVM compiler side, the execution engine connects to the executor via IPC and bridging mechanisms:
*   `SimpleRemoteEPC`: Manages remote executor process control messages, wrapper function calls, and asynchronous result handlers [llvm/lib/ExecutionEngine/Orc/SimpleRemoteEPC.cpp:31-79](). It handles messages like `Setup`, `Hangup`, `Result`, and `CallWrapper` [llvm/lib/ExecutionEngine/Orc/SimpleRemoteEPC.cpp:133-180](). Unit tests for `SimpleRemoteEPC` are in `llvm/unittests/ExecutionEngine/Orc/SimpleRemoteEPCUtilsTest.cpp` [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn:51]().
*   `OrcRTBridge`: Defines symbol and function names for bootstrapping executor-side memory managers and registrars (`__llvm_orc_SimpleExecutorMemoryManager_Instance`, `__orc_rt_jit_dispatch`) [llvm/lib/ExecutionEngine/Orc/Shared/OrcRTBridge.cpp:15-39]().
*   `COFFPlatform`: Handles platform-specific initialization, EH frame registration, and dynamic initializers for COFF/Windows targets [llvm/lib/ExecutionEngine/Orc/COFFPlatform.cpp:178-181](). It uses `COFFHeaderMaterializationUnit` to create the COFF header for the JIT'd code [llvm/lib/ExecutionEngine/Orc/COFFPlatform.cpp:73-77]().

**ORC JIT Communication Architecture (Natural Language Space to Code Entity Space)**
```mermaid
graph LR
    subgraph "LLVM Controller Process"
        JIT["llvm::orc::SimpleRemoteEPC"]
        Bridge["llvm::orc::rt::OrcRTBridge"]
        COFFPlatform["llvm::orc::COFFPlatform"]
    end

    subgraph "Target Executor Process [orc-rt]"
        S["orc_rt::Session"]
        CA["orc_rt::InProcessControllerAccess"]
        SNMM["orc_rt::SimpleNativeMemoryMap"]
        NDM["orc_rt::NativeDylibManager"]
        SPS["Simple Packed Serialization"]
    end

    JIT -- "IPC (SPS serialized messages)" --> CA
    CA -- "dispatch()" --> S
    S -- "Memory Management" --> SNMM
    S -- "Dynamic Library Loading" --> NDM
    JIT -- "Symbol Lookup/Apply" --> Bridge
    JIT -- "Platform Specifics" --> COFFPlatform
    JIT -- "Serialization/Deserialization" --> SPS

    style JIT stroke-width:2px
    style S stroke-width:2px
```
Sources: [llvm/lib/ExecutionEngine/Orc/SimpleRemoteEPC.cpp:31-79](), [llvm/lib/ExecutionEngine/Orc/SimpleRemoteEPC.cpp:133-180](), [llvm/lib/ExecutionEngine/Orc/Shared/OrcRTBridge.cpp:15-39](), [llvm/lib/ExecutionEngine/Orc/COFFPlatform.cpp:73-77](), [llvm/lib/ExecutionEngine/Orc/COFFPlatform.cpp:178-181](), [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn:51]()

---

## 3. llvm-jitlink Tool

`llvm-jitlink` is a utility for testing JITLink memory managers, object linking layers, and runtime bootstrap protocols [llvm/tools/llvm-jitlink/llvm-jitlink.cpp:9-12](). It loads object files, resolves symbols through JITLink, links them into target memory, and executes entry points. It relies on internal graph-based dependency trackers and memory mappers to coordinate asynchronous symbol readiness. Unit tests for ORC JIT components, including `JITLinkRedirectionManagerTest.cpp`, are defined in `llvm/unittests/ExecutionEngine/Orc/CMakeLists.txt` [llvm/unittests/ExecutionEngine/Orc/CMakeLists.txt:59]() and `llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn` [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn:27](). The tool supports various options for speculation, lazy linking, and recording lazy executions [llvm/tools/llvm-jitlink/llvm-jitlink.cpp:101-125]().

Sources: [llvm/tools/llvm-jitlink/llvm-jitlink.cpp:9-12](), [llvm/tools/llvm-jitlink/llvm-jitlink.cpp:101-125](), [llvm/unittests/ExecutionEngine/Orc/CMakeLists.txt:59](), [llvm/utils/gn/secondary/llvm/unittests/ExecutionEngine/Orc/BUILD.gn:27]()

---

## 4. libsycl: SYCL 2020 Runtime Library

`libsycl` implements the SYCL 2020 standard runtime. It manages device discovery, asynchronous command queues, kernel invocation submission, and memory buffer allocation across heterogeneous host and accelerator devices. It interfaces closely with Clang's SYCL frontend lowering pass and the LLVM SPIR-V backend to compile and execute heterogeneous workloads. The `libsycl/unittests/mock/helpers.cpp` file provides mock implementations for the `liboffload` interface, which is used by `libsycl` for device and platform management [libsycl/unittests/mock/helpers.cpp:13-181](). This includes mocking `olInit`, `olShutDown`, `olGetPlatformInfo`, `olGetDeviceInfo`, and `olIterateDevices` [libsycl/unittests/mock/helpers.cpp:33-159]().

Sources: [.ci/compute_projects.py:30-45](), [libsycl/unittests/mock/helpers.cpp:13-181](), [libsycl/unittests/mock/helpers.cpp:33-159]()

---

## 5. Polly: Polyhedral Loop Optimizer

Polly is LLVM's polyhedral loop optimization framework, capable of executing complex loop transformations such as tiling, loop fusion, and interchange.

### 5.1 ISL Integration and Architecture
Polly uses the **Integer Set Library (ISL)** to represent dynamic loop nests as mathematical polyhedra bounded by affine constraints. This permits precise dependence analysis and schedule generation that exceed traditional AST-based loop transforms.

| Component | Role |
| :--- | :--- |
| **ScopDetection** | Identifies Static Control Parts (Scops) suitable for polyhedral modeling. |
| **DependenceAnalysis** | Computes data flow and memory access relations via ISL. |
| **Polyhedral Transformations** | Optimizes execution schedules through ISL tile/fusion transformations. |
| **CodeGeneration** | Lowers optimized polyhedral domains back into standard LLVM IR. |

Sources: [.ci/compute_projects.py:35-40]()

---

## 6. Supporting Analysis Tools: llvm-ir2vec and llvm-calc-occupancy

*   **`llvm-ir2vec`**: A tool for extracting structural and semantic vector embeddings from LLVM IR instructions and basic blocks. These embeddings serve as feature representations for machine learning models applied to phase ordering, register allocation heuristics, and compiler optimization tuning.
*   **`llvm-calc-occupancy`**: A diagnostic utility for GPU target backends (such as AMDGPU) that calculates register and shared memory occupancy limits based on kernel resource usage, assisting engineers in tuning workgroup sizes and register pressures. The main source file for this tool is `llvm/tools/llvm-calc-occupancy/llvm-calc-occupancy.cpp` [llvm/tools/llvm-calc-occupancy/llvm-calc-occupancy.cpp]().

Sources: [.ci/compute_projects.py:35-50](), [llvm/tools/llvm-calc-occupancy/llvm-calc-occupancy.cpp]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clang/include/clang/CIR/Dialect/IR/CIRAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td](clang/include/clang/CIR/Dialect/IR/CIRCUDAAttrs.td)
- [clang/include/clang/CIR/Dialect/IR/CIRDialect.td](clang/include/clang/CIR/Dialect/IR/CIRDialect.td)
- [clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td](clang/include/clang/CIR/Dialect/IR/CIREnumAttr.td)
- [clang/include/clang/CIR/Dialect/IR/CIROps.td](clang/include/clang/CIR/Dialect/IR/CIROps.td)
- [clang/include/clang/CIR/MissingFeatures.h](clang/include/clang/CIR/MissingFeatures.h)
- [clang/lib/CIR/CodeGen/CIRGenAtomic.cpp](clang/lib/CIR/CodeGen/CIRGenAtomic.cpp)
- [clang/lib/CIR/CodeGen/CIRGenBuilder.h](clang/lib/CIR/CodeGen/CIRGenBuilder.h)
- [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp](clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp](clang/lib/CIR/CodeGen/CIRGenCUDANV.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCall.cpp](clang/lib/CIR/CodeGen/CIRGenCall.cpp)
- [clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp](clang/lib/CIR/CodeGen/CIRGenCoroutine.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExpr.cpp](clang/lib/CIR/CodeGen/CIRGenExpr.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp](clang/lib/CIR/CodeGen/CIRGenExprAggregate.cpp)
- [clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp](clang/lib/CIR/CodeGen/CIRGenExprScalar.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.cpp](clang/lib/CIR/CodeGen/CIRGenFunction.cpp)
- [clang/lib/CIR/CodeGen/CIRGenFunction.h](clang/lib/CIR/CodeGen/CIRGenFunction.h)
- [clang/lib/CIR/CodeGen/CIRGenModule.cpp](clang/lib/CIR/CodeGen/CIRGenModule.cpp)
- [clang/lib/CIR/CodeGen/CIRGenModule.h](clang/lib/CIR/CodeGen/CIRGenModule.h)
- [clang/lib/CIR/CodeGen/Targets/NVPTX.cpp](clang/lib/CIR/CodeGen/Targets/NVPTX.cpp)
- [clang/lib/CIR/Dialect/IR/CIRAttrs.cpp](clang/lib/CIR/Dialect/IR/CIRAttrs.cpp)
- [clang/lib/CIR/Dialect/IR/CIRDialect.cpp](clang/lib/CIR/Dialect/IR/CIRDialect.cpp)
- [clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp](clang/lib/CIR/Dialect/IR/CIRMemorySlot.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp](clang/lib/CIR/Dialect/Transforms/CIRCanonicalize.cpp)
- [clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp](clang/lib/CIR/Dialect/Transforms/CIRSimplify.cpp)
- [clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp](clang/lib/CIR/Dialect/Transforms/LoweringPrepare.cpp)
- [clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp](clang/lib/CIR/Dialect/Transforms/TargetLowering/Targets/AMDGPU.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp)
- [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp](clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVMIR.cpp)
- [clang/test/CIR/CodeGen/assign-operator.cpp](clang/test/CIR/CodeGen/assign-operator.cpp)
- [clang/test/CIR/CodeGen/atomic-libcall.c](clang/test/CIR/CodeGen/atomic-libcall.c)
- [clang/test/CIR/CodeGen/atomic-padded-in-if.c](clang/test/CIR/CodeGen/atomic-padded-in-if.c)
- [clang/test/CIR/CodeGen/atomic-scoped.c](clang/test/CIR/CodeGen/atomic-scoped.c)
- [clang/test/CIR/CodeGen/atomic.c](clang/test/CIR/CodeGen/atomic.c)
- [clang/test/CIR/CodeGen/matrix-add.c](clang/test/CIR/CodeGen/matrix-add.c)
- [clang/test/CIR/CodeGen/matrix-sub.c](clang/test/CIR/CodeGen/matrix-sub.c)
- [clang/test/CIR/CodeGen/matrix.cpp](clang/test/CIR/CodeGen/matrix.cpp)
- [clang/test/CIR/CodeGen/pack-indexing.cpp](clang/test/CIR/CodeGen/pack-indexing.cpp)
- [clang/test/CIR/CodeGen/union-copy-move-assignment.cpp](clang/test/CIR/CodeGen/union-copy-move-assignment.cpp)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c](clang/test/CIR/CodeGenBuiltins/X86/avx512-reduceMinMaxIntrin.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512fp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c](clang/test/CIR/CodeGenBuiltins/X86/avx512vlfp16-builtins.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c](clang/test/CIR/CodeGenBuiltins/builtin-fpclassify.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c](clang/test/CIR/CodeGenBuiltins/builtin-isfpclass.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c](clang/test/CIR/CodeGenBuiltins/builtin-isinf-sign.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic-sve.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c](clang/test/CIR/CodeGenBuiltins/builtin-reduce-arithmetic.c)
- [clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp](clang/test/CIR/CodeGenBuiltins/builtin-undef-rvalue.cpp)
- [clang/test/CIR/CodeGenCUDA/device-stub.cu](clang/test/CIR/CodeGenCUDA/device-stub.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-call.cu](clang/test/CIR/CodeGenCUDA/kernel-call.cu)
- [clang/test/CIR/CodeGenCUDA/kernel-declaration.cu](clang/test/CIR/CodeGenCUDA/kernel-declaration.cu)
- [clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu](clang/test/CIR/CodeGenCUDA/missing-gpubinary.cu)
- [clang/test/CIR/CodeGenCUDA/surface.cu](clang/test/CIR/CodeGenCUDA/surface.cu)
- [clang/test/CIR/CodeGenCUDA/template-class-static-member.cu](clang/test/CIR/CodeGenCUDA/template-class-static-member.cu)
- [clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h](clang/test/CIR/CodeGenCoroutines/Inputs/coroutine.h)
- [clang/test/CIR/CodeGenCoroutines/coro-agg.cpp](clang/test/CIR/CodeGenCoroutines/coro-agg.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp](clang/test/CIR/CodeGenCoroutines/coro-await-suspend-bool.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp](clang/test/CIR/CodeGenCoroutines/coro-builtins.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp](clang/test/CIR/CodeGenCoroutines/coro-exceptions.cpp)
- [clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp](clang/test/CIR/CodeGenCoroutines/coro-fallthrough.cpp)
- [clang/test/CIR/CodeGenHIP/atomic-options.hip](clang/test/CIR/CodeGenHIP/atomic-options.hip)
- [clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip](clang/test/CIR/CodeGenHIP/kernel-handle-linkage.hip)
- [clang/test/CIR/CodeGenHIP/managed-var.hip](clang/test/CIR/CodeGenHIP/managed-var.hip)
- [clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp](clang/test/CIR/CodeGenSYCL/kernel-caller-entry-point.cpp)
- [clang/test/CIR/Diagnostics/mlir-error-routing.cpp](clang/test/CIR/Diagnostics/mlir-error-routing.cpp)
- [clang/test/CIR/IR/await.cir](clang/test/CIR/IR/await.cir)
- [clang/test/CIR/IR/cleanup-scope.cir](clang/test/CIR/IR/cleanup-scope.cir)
- [clang/test/CIR/IR/co-return.cir](clang/test/CIR/IR/co-return.cir)
- [clang/test/CIR/IR/coro-align.cir](clang/test/CIR/IR/coro-align.cir)
- [clang/test/CIR/IR/coro-noop.cir](clang/test/CIR/IR/coro-noop.cir)
- [clang/test/CIR/IR/coro-suspend.cir](clang/test/CIR/IR/coro-suspend.cir)
- [clang/test/CIR/IR/coroutine.cir](clang/test/CIR/IR/coroutine.cir)
- [clang/test/CIR/IR/enum-attrs.cir](clang/test/CIR/IR/enum-attrs.cir)
- [clang/test/CIR/IR/invalid-cuda-device-binary.cir](clang/test/CIR/IR/invalid-cuda-device-binary.cir)
- [clang/test/CIR/IR/invalid-lang-attr.cir](clang/test/CIR/IR/invalid-lang-attr.cir)
- [clang/test/CIR/IR/invalid-loop-cleanup.cir](clang/test/CIR/IR/invalid-loop-cleanup.cir)
- [clang/test/CIR/IR/invalid-matrix.cir](clang/test/CIR/IR/invalid-matrix.cir)
- [clang/test/CIR/IR/matrix.cir](clang/test/CIR/IR/matrix.cir)
- [clang/test/CIR/Lowering/call-llvm-intrinsic.cir](clang/test/CIR/Lowering/call-llvm-intrinsic.cir)
- [clang/test/CIR/Lowering/coro-align.cir](clang/test/CIR/Lowering/coro-align.cir)
- [clang/test/CIR/Lowering/coro-noop.cir](clang/test/CIR/Lowering/coro-noop.cir)
- [clang/test/CIR/Lowering/matrix-add.cir](clang/test/CIR/Lowering/matrix-add.cir)
- [clang/test/CIR/Lowering/matrix-sub.cir](clang/test/CIR/Lowering/matrix-sub.cir)
- [clang/test/CIR/Transforms/flatten-coroutine.cir](clang/test/CIR/Transforms/flatten-coroutine.cir)
- [clang/test/CIR/Transforms/switch-fold.cir](clang/test/CIR/Transforms/switch-fold.cir)
- [flang/include/flang/Lower/OpenACC.h](flang/include/flang/Lower/OpenACC.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.h)
- [flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td](flang/include/flang/Optimizer/Dialect/CUF/CUFOps.td)
- [flang/lib/Lower/Bridge.cpp](flang/lib/Lower/Bridge.cpp)
- [flang/lib/Optimizer/Builder/CMakeLists.txt](flang/lib/Optimizer/Builder/CMakeLists.txt)
- [flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp](flang/lib/Optimizer/Dialect/CUF/CUFOps.cpp)
- [flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp](flang/lib/Optimizer/HLFIR/Transforms/ConvertToFIR.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversion.cpp)
- [flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp](flang/lib/Optimizer/Transforms/CUDA/CUFOpConversionLate.cpp)
- [flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir](flang/test/Fir/CUDA/cuda-data-transfer-char-len.fir)
- [flang/test/Fir/CUDA/cuda-data-transfer.fir](flang/test/Fir/CUDA/cuda-data-transfer.fir)
- [flang/test/Fir/CUDA/cuda-device-is-active.mlir](flang/test/Fir/CUDA/cuda-device-is-active.mlir)
- [flang/test/Fir/CUDA/cuda-global-addr.mlir](flang/test/Fir/CUDA/cuda-global-addr.mlir)
- [flang/test/Fir/cuf.mlir](flang/test/Fir/cuf.mlir)
- [flang/test/HLFIR/declare-codegen-loc.fir](flang/test/HLFIR/declare-codegen-loc.fir)
- [flang/test/Integration/debug-prologue-end.f90](flang/test/Integration/debug-prologue-end.f90)
- [flang/test/Lower/CUDA/cuda-return01.cuf](flang/test/Lower/CUDA/cuda-return01.cuf)
- [flang/test/Lower/CUDA/cuda-return02.cuf](flang/test/Lower/CUDA/cuda-return02.cuf)
- [flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90](flang/test/Lower/OpenACC/acc-loop-collapse-directive-between-loops.f90)
- [flang/test/Lower/if-loc.f90](flang/test/Lower/if-loc.f90)
- [flang/test/Lower/main_location.f90](flang/test/Lower/main_location.f90)
- [flang/test/Lower/specification-part-loc.f90](flang/test/Lower/specification-part-loc.f90)
- [llvm/docs/LangRef.md](llvm/docs/LangRef.md)
- [llvm/include/llvm/AsmParser/LLToken.h](llvm/include/llvm/AsmParser/LLToken.h)
- [llvm/include/llvm/Bitcode/LLVMBitCodes.h](llvm/include/llvm/Bitcode/LLVMBitCodes.h)
- [llvm/include/llvm/IR/Instructions.h](llvm/include/llvm/IR/Instructions.h)
- [llvm/include/llvm/IR/ModuleSummaryIndex.h](llvm/include/llvm/IR/ModuleSummaryIndex.h)
- [llvm/include/llvm/IR/Verifier.h](llvm/include/llvm/IR/Verifier.h)
- [llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h](llvm/include/llvm/Transforms/IPO/MemProfContextDisambiguation.h)
- [llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h](llvm/include/llvm/Transforms/Vectorize/LoopVectorize.h)
- [llvm/lib/Analysis/InlineCost.cpp](llvm/lib/Analysis/InlineCost.cpp)
- [llvm/lib/Analysis/ModuleSummaryAnalysis.cpp](llvm/lib/Analysis/ModuleSummaryAnalysis.cpp)
- [llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp](llvm/lib/Analysis/TypeBasedAliasAnalysis.cpp)
- [llvm/lib/AsmParser/LLLexer.cpp](llvm/lib/AsmParser/LLLexer.cpp)
- [llvm/lib/AsmParser/LLParser.cpp](llvm/lib/AsmParser/LLParser.cpp)
- [llvm/lib/Bitcode/Reader/BitcodeReader.cpp](llvm/lib/Bitcode/Reader/BitcodeReader.cpp)
- [llvm/lib/Bitcode/Writer/BitcodeWriter.cpp](llvm/lib/Bitcode/Writer/BitcodeWriter.cpp)
- [llvm/lib/IR/AsmWriter.cpp](llvm/lib/IR/AsmWriter.cpp)
- [llvm/lib/IR/Verifier.cpp](llvm/lib/IR/Verifier.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp](llvm/lib/Target/AMDGPU/AMDGPUAsmPrinter.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h](llvm/lib/Target/AMDGPU/AMDGPUISelDAGToDAG.h)
- [llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp](llvm/lib/Target/AMDGPU/AMDGPUISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp](llvm/lib/Target/AMDGPU/AMDGPUInstructionSelector.cpp)
- [llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td](llvm/lib/Target/AMDGPU/AMDGPUSchedModels.td)
- [llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp](llvm/lib/Target/AMDGPU/AsmParser/AMDGPUAsmParser.cpp)
- [llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp](llvm/lib/Target/AMDGPU/Disassembler/AMDGPUDisassembler.cpp)
- [llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp](llvm/lib/Target/AMDGPU/GCNDPPCombine.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.cpp)
- [llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h](llvm/lib/Target/AMDGPU/GCNHazardRecognizer.h)
- [llvm/lib/Target/AMDGPU/GCNSubtarget.h](llvm/lib/Target/AMDGPU/GCNSubtarget.h)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUInstPrinter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUMCCodeEmitter.cpp)
- [llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h](llvm/lib/Target/AMDGPU/MCTargetDesc/AMDGPUTargetStreamer.h)
- [llvm/lib/Target/AMDGPU/SIISelLowering.cpp](llvm/lib/Target/AMDGPU/SIISelLowering.cpp)
- [llvm/lib/Target/AMDGPU/SIISelLowering.h](llvm/lib/Target/AMDGPU/SIISelLowering.h)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.cpp](llvm/lib/Target/AMDGPU/SIInstrInfo.cpp)
- [llvm/lib/Target/AMDGPU/SIInstrInfo.h](llvm/lib/Target/AMDGPU/SIInstrInfo.h)
- [llvm/lib/Target/AMDGPU/SISchedule.td](llvm/lib/Target/AMDGPU/SISchedule.td)
- [llvm/lib/Target/AMDGPU/SMInstructions.td](llvm/lib/Target/AMDGPU/SMInstructions.td)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.cpp)
- [llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h](llvm/lib/Target/AMDGPU/Utils/AMDGPUBaseInfo.h)
- [llvm/lib/Transforms/IPO/FunctionImport.cpp](llvm/lib/Transforms/IPO/FunctionImport.cpp)
- [llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp](llvm/lib/Transforms/IPO/MemProfContextDisambiguation.cpp)
- [llvm/lib/Transforms/IPO/SCCP.cpp](llvm/lib/Transforms/IPO/SCCP.cpp)
- [llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h](llvm/lib/Transforms/Vectorize/LoopVectorizationPlanner.h)
- [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp](llvm/lib/Transforms/Vectorize/LoopVectorize.cpp)
- [llvm/lib/Transforms/Vectorize/VPlan.cpp](llvm/lib/Transforms/Vectorize/VPlan.cpp)
- [llvm/lib/Transforms/Vectorize/VPlan.h](llvm/lib/Transforms/Vectorize/VPlan.h)
- [llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp](llvm/lib/Transforms/Vectorize/VPlanConstruction.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp](llvm/lib/Transforms/Vectorize/VPlanEVLTailFolding.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanHelpers.h](llvm/lib/Transforms/Vectorize/VPlanHelpers.h)
- [llvm/lib/Transforms/Vectorize/VPlanLowering.cpp](llvm/lib/Transforms/Vectorize/VPlanLowering.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp](llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp](llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanTransforms.h](llvm/lib/Transforms/Vectorize/VPlanTransforms.h)
- [llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp](llvm/lib/Transforms/Vectorize/VPlanUnroll.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp](llvm/lib/Transforms/Vectorize/VPlanUtils.cpp)
- [llvm/lib/Transforms/Vectorize/VPlanUtils.h](llvm/lib/Transforms/Vectorize/VPlanUtils.h)
- [llvm/lib/Transforms/Vectorize/VPlanValue.h](llvm/lib/Transforms/Vectorize/VPlanValue.h)
- [llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll](llvm/test/Analysis/TypeBasedAliasAnalysis/merge-immutable.ll)
- [llvm/test/Assembler/flags.ll](llvm/test/Assembler/flags.ll)
- [llvm/test/Assembler/thinlto-summary.ll](llvm/test/Assembler/thinlto-summary.ll)
- [llvm/test/Bitcode/compatibility.ll](llvm/test/Bitcode/compatibility.ll)
- [llvm/test/Bitcode/flags.ll](llvm/test/Bitcode/flags.ll)
- [llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll](llvm/test/Bitcode/thinlto-func-summary-vtableref-pgo.ll)
- [llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll](llvm/test/Bitcode/thinlto-function-summary-callgraph-indirect.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine.mir](llvm/test/CodeGen/AMDGPU/dpp_combine.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_gfx11.mir)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.ll)
- [llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir](llvm/test/CodeGen/AMDGPU/dpp_combine_rev_opcode.mir)
- [llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll](llvm/test/CodeGen/AMDGPU/fcanonicalize.bf16.ll)
- [llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll](llvm/test/CodeGen/AMDGPU/gfx950-pk-f32-invalid-op-sel.ll)
- [llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll](llvm/test/CodeGen/AMDGPU/itofp-odd-width-load.ll)
- [llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll](llvm/test/CodeGen/AMDGPU/llvm.amdgcn.rcp.f16.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i1.ll](llvm/test/CodeGen/AMDGPU/load-constant-i1.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i16.ll](llvm/test/CodeGen/AMDGPU/load-constant-i16.ll)
- [llvm/test/CodeGen/AMDGPU/load-constant-i8.ll](llvm/test/CodeGen/AMDGPU/load-constant-i8.ll)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx90a.mir)
- [llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir](llvm/test/CodeGen/AMDGPU/mai-hazards-gfx942.mir)
- [llvm/test/CodeGen/AMDGPU/min.ll](llvm/test/CodeGen/AMDGPU/min.ll)
- [llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir](llvm/test/CodeGen/AMDGPU/wmma-coexecution-valu-hazards.mir)
- [llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir](llvm/test/CodeGen/AMDGPU/wmma-hazards-gfx1250-w32.mir)
- [llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s](llvm/test/MC/AMDGPU/gfx1250_asm_vopd_errs.s)
- [llvm/test/MC/AMDGPU/gfx950_err.s](llvm/test/MC/AMDGPU/gfx950_err.s)
- [llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s](llvm/test/MC/AMDGPU/misaligned-vgpr-tuples-err.s)
- [llvm/test/MC/AMDGPU/out-of-range-registers.s](llvm/test/MC/AMDGPU/out-of-range-registers.s)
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
- [llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll](llvm/test/Transforms/LoopVectorize/AArch64/alias-mask-uniforms.ll)
- [llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll](llvm/test/Transforms/LoopVectorize/AArch64/select-index.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll](llvm/test/Transforms/LoopVectorize/VPlan/PowerPC/vplan-force-tail-with-evl.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll](llvm/test/Transforms/LoopVectorize/VPlan/X86/vplan-vp-intrinsics.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll](llvm/test/Transforms/LoopVectorize/VPlan/conditional-scalar-assignment-vplan.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll](llvm/test/Transforms/LoopVectorize/VPlan/epilogue-vectorization-printing.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll](llvm/test/Transforms/LoopVectorize/VPlan/first-order-recurrence-sink-replicate-region.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-print-before-after-all.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-printing-alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll](llvm/test/Transforms/LoopVectorize/VPlan/vplan-sink-scalars-and-merge.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll](llvm/test/Transforms/LoopVectorize/alias-mask-interleave-groups.ll)
- [llvm/test/Transforms/LoopVectorize/alias-mask.ll](llvm/test/Transforms/LoopVectorize/alias-mask.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll](llvm/test/Transforms/LoopVectorize/epilog-iv-select-cmp.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-function-entry-count.ll)
- [llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll](llvm/test/Transforms/LoopVectorize/epilog-vectorization-reductions.ll)
- [llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll](llvm/test/Transforms/LoopVectorize/select-min-max-last-index-epilogue.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/matching-calls.ll)
- [llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll](llvm/test/Transforms/MemProfContextDisambiguation/mergenodes-matching-calls.ll)
- [llvm/test/Transforms/SCCP/assume-equality-pointers.ll](llvm/test/Transforms/SCCP/assume-equality-pointers.ll)
- [llvm/test/Verifier/tbaa-cyclic-access-type.ll](llvm/test/Verifier/tbaa-cyclic-access-type.ll)
- [llvm/test/Verifier/tbaa-struct.ll](llvm/test/Verifier/tbaa-struct.ll)
- [llvm/test/Verifier/va_arg-aggregate.ll](llvm/test/Verifier/va_arg-aggregate.ll)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-strict-wmma-cycles.s)
- [llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s](llvm/test/tools/llvm-mca/AMDGPU/gfx1250-wmma-cycles.s)
- [llvm/unittests/Bitcode/BitReaderTest.cpp](llvm/unittests/Bitcode/BitReaderTest.cpp)
- [mlir/include/mlir/Target/LLVMIR/ModuleImport.h](mlir/include/mlir/Target/LLVMIR/ModuleImport.h)
- [mlir/test/Target/LLVMIR/Import/function-metadata.ll](mlir/test/Target/LLVMIR/Import/function-metadata.ll)
- [mlir/test/Target/LLVMIR/Import/global-variables.ll](mlir/test/Target/LLVMIR/Import/global-variables.ll)
- [mlir/test/Target/LLVMIR/Import/import-failure.ll](mlir/test/Target/LLVMIR/Import/import-failure.ll)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used across the LLVM project. It provides technical details on implementation and data flow, along with pointers to relevant code entities for onboarding engineers.

## Core Infrastructure Terms

### SelectionDAG (Directed Acyclic Graph)
The SelectionDAG is an intermediate representation used during the instruction selection phase of the LLVM backend. It represents code as a graph where nodes (`SDNode`) are operations and edges represent data flow or control dependencies (chains) [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-118]().

*   **Implementation**: The `SelectionDAG` class manages the lifecycle of `SDNode` objects and provides utilities for DAG combining and legalization.
*   **Legalization**: The process of converting types or operations not supported by the target into supported ones (e.g., breaking a 64-bit integer addition into two 32-bit additions on a 32-bit target). Target-specific lowering is configured in the constructor of `TargetLowering` subclasses [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100]().
*   **SDValue**: A wrapper around an `SDNode` and a result index, representing a specific output of an operation [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:117-118]().
*   **DAGCombiner**: A pass that combines DAG nodes to form fewer, simpler nodes, primarily intended to handle simplifications exposed by codegen lowering phases [llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]().

Sources: [llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp:13-118](), [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100](), [llvm/lib/CodeGen/SelectionDAG/DAGCombiner.cpp:9-16]()

---

### VPlan
VPlan is the infrastructure used by the Loop Vectorizer to model and optimize vectorized loops. It allows the vectorizer to represent multiple vectorization candidates and perform transformations on them before generating LLVM IR [llvm/lib/Transforms/Vectorize/VPlan.h:9-20]().

*   **Recipe**: A high-level descriptor of how to generate vector code for a set of original scalar instructions. Examples include `VPWidenRecipe`, `VPWidenLoadRecipe`, and `VPWidenIntrinsicRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:112-123](). `VPRecipeBase` is the base class for all recipes [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:63-66]().
*   **VPBlockBase**: The building block of the Hierarchical Control-Flow Graph (H-CFG). A `VPBlockBase` can be either a `VPBasicBlock` or a `VPRegionBlock` [llvm/lib/Transforms/Vectorize/VPlan.h:91-93]().
*   **Transformation**: Utility functions in `VPlanTransforms` convert high-level `VPInstruction` objects into concrete recipes based on cost modeling and legality [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-73]().

Sources: [llvm/lib/Transforms/Vectorize/VPlan.h:9-93](), [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-123](), [llvm/lib/Transforms/Vectorize/VPlanRecipes.cpp:63-66]()

---

### KnownBits & FoldingSet
*   **KnownBits**: An analysis framework used to track which bits of a value are known to be zero or one. This is critical for optimizations like `InstCombine` and target-specific DAG combining [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:87-87]().
*   **FoldingSet**: A uniquing hash set used across LLVM to remove duplication of nodes in a graph (such as `SelectionDAG` nodes or `SCEV` expressions) via open-addressing and content profiling.

Sources: [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:87-87]()

---

## Clang Intermediate Representation (CIR)

CIR is an MLIR-based dialect system that sits between the Clang AST and LLVM IR, providing a higher-level representation for C/C++ specific optimizations and analysis [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:9-10]().

*   **CIRGenModule**: The internal per-translation-unit state used for CIR generation from the Clang AST [clang/lib/CIR/CodeGen/CIRGenModule.cpp:9-10](). It caches common types like `voidTy`, `sInt32Ty`, and `floatTy` [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-114]().
*   **CIRGenFunction**: Handles the generation of CIR for individual functions, including expression emission via builders [clang/lib/CIR/CodeGen/CIRGenFunction.h:100-100]().
*   **Lowering**: CIR operations (defined in `CIROps.td`) can be automatically lowered to LLVM IR dialects using `LLVMLoweringInfo` [clang/include/clang/CIR/Dialect/IR/CIROps.td:87-90](). The `LowerToLLVM.cpp` file implements the lowering of CIR operations to LLVM IR [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:9-10]().

### CIR Type System
The CIR dialect defines its own type system, which closely mirrors C/C++ types.

*   **`cir.int`**: Represents integer types, including `_BitInt` types. It can specify width and signedness [clang/lib/CIR/CodeGen/CIRGenModule.cpp:98-109]().
*   **`cir.ptr`**: Represents pointer types, optionally with an address space [clang/lib/CIR/CodeGen/CIRGenModule.cpp:97-97]().
*   **`cir.void`**: Represents the void type [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-96]().
*   **`cir.float` / `cir.double` / `cir.fp16` / `cir.bf16` / `cir.fp80` / `cir.fp128`**: Represent various floating-point types [clang/lib/CIR/CodeGen/CIRGenModule.cpp:110-114]().
*   **`cir.record`**: Represents C/C++ struct/class types [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:48-55]().

### CIR Builtins
CIR provides operations for C/C++ built-in functions, such as bit manipulation intrinsics.

*   **`cir.bit.clz` / `cir.bit.ctz`**: Count leading/trailing zeros. These can have an optional `poisonZero` argument to specify behavior when the input is zero [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:92-99]().
*   **`cir.bit.popcount`**: Count set bits.
*   **`cir.bit.ceil`**: Computes the smallest power of two greater than or equal to the input [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:161-177]().
*   **`cir.bit.firstbit`**: Finds the position of the first set bit [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:134-159]().

Title: CIR Generation Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AST["Clang AST Nodes"] --> CG["CIR Generation"]
        CG --> Dialect["CIR Dialect Operations"]
        Dialect --> LLVM["LLVM IR Generation"]
    end

    subgraph CodeEntitySpace
        AST_E["clang::Stmt / clang::Expr"] --> CG_E["clang::CIRGen::CIRGenFunction::emitStmt"]
        CG_E --> Dialect_E["mlir::cir::AllocaOp / mlir::cir::LoadOp"]
        Dialect_E --> LLVM_E["clang::CIR::CIRFooOpLowering"]
    end

    AST -.-> AST_E
    CG -.-> CG_E
    Dialect -.-> Dialect_E
    LLVM -.-> LLVM_E
```
Sources: [clang/lib/CIR/CodeGen/CIRGenModule.cpp:9-10](), [clang/lib/CIR/CodeGen/CIRGenModule.cpp:96-114](), [clang/lib/CIR/CodeGen/CIRGenFunction.h:100-100](), [clang/include/clang/CIR/Dialect/IR/CIROps.td:87-90](), [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:9-10](), [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:9-10](), [clang/lib/CIR/Dialect/IR/CIRDialect.cpp:48-55](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:92-99](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:161-177](), [clang/lib/CIR/CodeGen/CIRGenBuiltin.cpp:134-159]()

---

## Vectorization Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VF (Vectorization Factor)** | The number of scalar iterations combined into a single vector iteration. | [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:17-17]() |
| **Epilogue Vectorization** | The process of vectorizing the remaining iterations of a loop that are fewer than the main VF. | [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:173-173]() |
| **Widen Recipe** | A VPlan recipe that generates a vector instruction from a scalar instruction. For example, `VPWidenLoadRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-107]() or `VPWidenStoreRecipe` [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:108-113](). | [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-113]() |
| **VPInstruction** | A concrete Recipe and VPUser modeling a single planned instruction within VPlan [llvm/lib/Transforms/Vectorize/VPlan.h:17-18](). | [llvm/lib/Transforms/Vectorize/VPlan.h:17-18]() |
| **`VPExpandSCEVRecipe`** | A VPlan recipe used to expand a Scalar Evolution (SCEV) expression into a sequence of VPlan operations. This is particularly useful for handling complex induction variables or memory access patterns [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66](). | [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66]() |
| **`poisonGuaranteesUB`** | A utility function that checks if a `VPValue` being poison is guaranteed to trigger Undefined Behavior (UB) because it propagates to the address of a memory recipe (e.g., load/store) [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115](). | [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115]() |

Title: VPlan Transformation Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Analyze Scalar Loop"] --> B["Create Initial VPlan"]
        B --> C["Transform to Recipes"]
        C --> D["Optimize VPlan"]
    end

    subgraph CodeEntitySpace
        A1["LoopVectorizationPlanner::plan"] --> B1["VPlan::getVectorLoopRegion"]
        B1 --> C1["VPlanTransforms::tryToConvertVPInstructionsToVPRecipes"]
        C1 --> D1["VPlanTransforms::optimizeInductions"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```
Sources: [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:70-73](), [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:17-17](), [llvm/lib/Transforms/Vectorize/LoopVectorize.cpp:173-173](), [llvm/lib/Transforms/Vectorize/VPlanTransforms.cpp:103-113](), [llvm/lib/Transforms/Vectorize/VPlan.h:17-18](), [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:60-66](), [llvm/lib/Transforms/Vectorize/VPlanUtils.cpp:70-115]()

---

## Fortran IR (FIR)

FIR is an MLIR dialect for Fortran, providing a high-level representation that captures Fortran-specific semantics before lowering to more generic MLIR dialects or LLVM IR.

*   **`PFTBuilder`**: A component responsible for building the Program Fortran Tree (PFT), which is then used to generate FIR [flang/lib/Lower/PFTBuilder.cpp]().
*   **`ConvertExprToHLFIR`**: This function is part of the lowering process from the Fortran AST to High-Level FIR (HLFIR), converting Fortran expressions into HLFIR operations [flang/lib/Lower/ConvertExprToHLFIR.cpp]().
*   **`Allocatable`**: Refers to the handling of Fortran allocatable arrays and variables, including their allocation, deallocation, and associated metadata [flang/lib/Lower/Allocatable.h]().
*   **`Bridge.cpp`**: This file acts as the main bridge for lowering Fortran constructs from the AST to MLIR, orchestrating the use of `PFTBuilder`, `ConvertExprToHLFIR`, and handling allocatables, among other things [flang/lib/Lower/Bridge.cpp:13-35]().

Sources: [flang/lib/Lower/PFTBuilder.cpp](), [flang/lib/Lower/ConvertExprToHLFIR.cpp](), [flang/lib/Lower/Allocatable.h](), [flang/lib/Lower/Bridge.cpp:13-35]()

---

## Target-Specific Jargon and Subsystems

### AMDGPU RegBankLegalize
The GlobalISel framework for AMDGPU uses a specific legalizer to handle register bank assignments (`SGPR` vs `VGPR`) and ensure instructions are valid for the chosen bank.

*   **Uniformity**: Decisions are based on whether a value is uniform (same for all threads in a wavefront) or divergent.
*   **Rules**: Implementation defines mapping rules for opcodes based on `LLT` (Low Level Type) and uniformity.

Sources: [llvm/lib/Target/AMDGPU/SIISelLowering.cpp:98-100]()

---

### RISC-V P-Extension (Packed SIMD)
The RISC-V P-extension provides DSP-like instructions that operate on GPRs (General Purpose Registers) as small vectors (e.g., two 16-bit values in a 32-bit register).

*   **Lowering**: Handled in `RISCVTargetLowering` by defining custom logic for `MVT::v2i16` or `MVT::v4i8` when the P-extension is present.
*   **Instruction Templates**: Defined in TableGen using classes like `RVPLoadImm_i` and `RVPWideningBase` to generate instructions like `pli.b` or widening binary ops.

Sources: [llvm/lib/IR/Verifier.cpp:103-104]()

---

### XeGPU Dialect
The XeGPU dialect in MLIR is designed for Intel GPU architectures, focusing on workgroup distribution and layout propagation.

*   **XeGPUWgToSgDistribute**: A pass that distributes workgroup-level operations to subgroup-level operations.
*   **Layout Propagation**: The `XeGPUPropagateLayout` pass handles the movement of data layout information across operations to ensure hardware-aligned access.

Sources: [clang/lib/CIR/Lowering/DirectToLLVM/LowerToLLVM.cpp:21-28]()