<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake.toml](cmake.toml)
- [docs/REWRITE_BASELINE.md](docs/REWRITE_BASELINE.md)
- [docs/SCOPE.md](docs/SCOPE.md)
- [images/graph.png](images/graph.png)
- [images/mergen_dec.png](images/mergen_dec.png)
- [images/mergen_disass.png](images/mergen_disass.png)
- [lifter/semantics/Semantics_Helpers.ipp](lifter/semantics/Semantics_Helpers.ipp)

</details>



This document provides a high-level introduction to Mergen, a binary-to-LLVM-IR lifting tool designed for deobfuscation and devirtualization of x86-64 PE binaries. This page covers the tool's purpose, core architecture, and execution model. For detailed information about specific subsystems, see: [System Architecture](#1.1), [Core Lifting System](#2), [Memory Management System](#3), [Control Flow and Optimization](#4), and [Build and Installation](#1.2).

## Purpose and Scope

Mergen converts obfuscated x86-64 assembly code from PE binary files into optimized LLVM Intermediate Representation (IR). The tool is specifically engineered for:
- **Deobfuscation**: Resolving complex, opaque logic into readable IR [README.md:20]().
- **Devirtualization**: Recovering original control flow from virtual machine-based protectors like VMProtect and Themida [README.md:22](), [docs/SCOPE.md:30-32]().
- **Optimization**: Producing clean, recompilable LLVM IR suitable for downstream analysis or decompilation [README.md:24]().

Mergen performs **symbolic lifting** at the function level, treating instructions and basic blocks contextually rather than in isolation [README.md:28](). It supports x86-64 PE binaries and a wide range of integer, bitwise, and SSE2 instructions [docs/SCOPE.md:11-12]().

**Sources:** [README.md:1-28](), [docs/SCOPE.md:5-16]()

## What is Symbolic Lifting?

Mergen does not perform traditional instruction-by-instruction translation. Instead, it symbolically executes entire functions while maintaining state awareness across basic blocks. This approach allows Mergen to understand control flow that obfuscators hide behind indirect jumps [README.md:28]().

The tool distinguishes between **symbolic memory** (regions that may contain unknown values at runtime, such as writable data sections) and **concrete memory** (regions with known constant values, such as code sections and read-only data). This "concolic" execution model enables aggressive optimization while preserving correctness [lifter/core/LifterApplication.hpp:75-99]().

```mermaid
graph TD
    INPUT["PE Binary File<br/>(Obfuscated x86-64)"]
    ENTRY["main() in Lifter.cpp"]
    APP["LifterApplication::run()"]
    DRIVER["LiftDriver::runLifterPipeline()"]
    LIFTER["lifterClass (CRTP)"]
    OUTPUT1["output_no_opts.ll<br/>(Unoptimized IR)"]
    OUTPUT2["output.ll<br/>(Optimized IR)"]
    
    INPUT --> ENTRY
    ENTRY --> APP
    APP --> DRIVER
    DRIVER --> LIFTER
    LIFTER --> OUTPUT1
    OUTPUT1 --> OUTPUT2
```

**Diagram: Mergen Execution Pipeline**

**Sources:** [lifter/core/Lifter.cpp:192-235](), [lifter/core/LifterApplication.hpp:10-50](), [lifter/core/LiftDriver.hpp:15-45]()

## High-Level Architecture

Mergen's architecture is refactored into distinct subdirectories to separate concerns:

| Subsystem | Directory | Key Components | Purpose |
|-----------|-----------|----------------|---------|
| **Core** | `lifter/core/` | `LifterClass`, `LiftDriver`, `AbiCallContract` | Orchestration, lifting logic, and ABI modeling |
| **Semantics** | `lifter/semantics/` | `Semantics.ipp`, `OperandUtils.ipp` | Instruction-to-IR translation logic |
| **Analysis** | `lifter/analysis/` | `PathSolver`, `CustomPasses` | Control flow resolution and IR optimization |
| **Memory** | `lifter/memory/` | `GEPTracker`, `MemoryPolicy`, `FileReader` | Memory tracking and PE file access |
| **Disasm** | `lifter/disasm/` | `CommonDisassembler`, `IcedDisassembler`, `ZydisDisassembler` | Multi-backend disassembly abstraction |
| **Test** | `lifter/test/` | `Tester`, `TestInstructions` | Unit and integration testing framework |

**Sources:** [CMakeLists.txt:133-140](), [cmake.toml:39-48]()

## System Architecture Overview

```mermaid
graph TB
    subgraph Input["Input: PE Binary"]
        BIN["PE File (x86-64)"]
        ADDR["Function Entry Address"]
    end
    
    subgraph Parsing["Binary Parsing"]
        FR["FileReader"]
        RIC["RuntimeImageContext"]
        PE_HDR["linux-pe Headers"]
    end
    
    subgraph Disasm["Disassembly Backend"]
        CHOICE{"Build Variant?"}
        ZYDIS["ZydisDisassembler"]
        ICED["IcedDisassembler"]
        COMMON["CommonDisassembler<br/>MergenDisassembledInstruction"]
    end
    
    subgraph Lifting["Core Lifting Engine"]
        LIFTER["lifterClassBase (CRTP)"]
        CONCOLIC["lifterConcolic"]
        SYMBOLIC["lifterSymbolic"]
        DRIVER["LiftDriver::runLifterPipeline()"]
    end
    
    subgraph State["State Management"]
        REG["RegisterManager"]
        MEM["GEPTracker"]
        POLICY["MemoryPolicy"]
    end
    
    subgraph Analysis["Control Flow Analysis"]
        PATH["PathSolver::solvePath()"]
        SIGNATURES["FunctionSignatures"]
    end
    
    subgraph Output["Output Generation"]
        UNOPT["output_no_opts.ll"]
        PASSES["CustomPasses.hpp"]
        OPT["output.ll"]
    end
    
    BIN --> FR
    ADDR --> DRIVER
    FR --> RIC
    RIC --> PE_HDR
    
    DRIVER --> LIFTER
    LIFTER --> CONCOLIC
    LIFTER --> SYMBOLIC
    
    LIFTER --> CHOICE
    CHOICE -->|"zydis"| ZYDIS
    CHOICE -->|"iced"| ICED
    ZYDIS --> COMMON
    ICED --> COMMON
    
    COMMON --> LIFTER
    LIFTER --> REG
    LIFTER --> MEM
    MEM --> POLICY
    
    LIFTER --> PATH
    LIFTER --> SIGNATURES
    
    DRIVER --> UNOPT
    UNOPT --> PASSES
    PASSES --> OPT
```

**Diagram: Complete System Architecture with Code Entities**

**Sources:** [lifter/core/LifterClass.hpp:10-100](), [lifter/core/LiftDriver.hpp:1-50](), [lifter/memory/MemoryPolicy.hpp:1-30]()

## Entry Point and Execution Flow

The tool's entry point is `main()` in [lifter/core/Lifter.cpp:192-235](). The execution flow proceeds as follows:

### 1. Initialization Phase
The `main()` function uses `argparser::parseArguments()` to handle CLI inputs [lifter/core/CommandLineHelpers.hpp:10-40](). It then initializes a `LifterApplication` which sets up the `RuntimeImageContext` and configures the `MemoryPolicy` based on PE section characteristics [lifter/core/LifterApplication.hpp:50-80]().

### 2. Lifting Loop
The `LiftDriver` manages the lifting worklist. It processes basic blocks starting from the entry point, using the `lifterClass` to decode instructions via the `CommonDisassembler` and lift them into LLVM IR [lifter/core/LiftDriver.hpp:20-60]().

### 3. Path Solving and Inlining
During lifting, if a branch or call is encountered, the `PathSolver` is invoked to resolve potential targets [lifter/analysis/PathSolver.ipp:10-100](). The `FunctionInlinePolicy` determines if calls should be inlined for deeper analysis [lifter/core/InlinePolicy.hpp:5-30]().

### 4. Optimization and Output
Once lifting is complete, the `MergenPB` (Pass Builder) applies custom optimizations defined in `CustomPasses.hpp`, such as `PromotePseudoStackPass` and `GEPLoadPass`, to produce the final optimized IR [lifter/core/MergenPB.hpp:5-40](), [lifter/analysis/CustomPasses.hpp:10-100]().

## Build and Installation

Mergen supports multiple build configurations:
- **Disassembler Backends**: Choose between `Zydis` or `Iced` (which includes a Rust FFI layer) [CMakeLists.txt:162-173]().
- **Environment**: Supports native Windows builds (MSVC/clang-cl) and Docker-based environments [docs/BUILDING.md:1-50]().
- **Testing**: A comprehensive test suite includes instruction microtests and semantic validation against an oracle [lifter/test/Tester.hpp:5-50](), [docs/REWRITE_BASELINE.md:1-20]().

For details, see [Build and Installation](#1.2).

**Sources:** [CMakeLists.txt:1-180](), [docs/REWRITE_BASELINE.md:1-40]()

---

