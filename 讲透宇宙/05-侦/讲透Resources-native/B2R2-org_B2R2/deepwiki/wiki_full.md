# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [B2R2.sln](B2R2.sln)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



This page provides a high-level introduction to the B2R2 binary analysis framework, its architecture, design principles, and core capabilities. For detailed information about specific subsystems, refer to the following pages:

- For the architecture and component interaction details, see [Architecture Overview](#1.1)
- For installation and basic usage examples, see [Getting Started](#1.2)
- For core type system details, see [Core Foundation](#2)
- For binary parsing and lifting, see [Front-End: Binary Parsing and Lifting](#3)
- For analysis capabilities, see [Middle-End: Analysis Components](#4)
- For command-line tools, see [Rear-End: Tools and Utilities](#5)

## What is B2R2?

B2R2 is a collection of algorithms, functions, and tools for binary analysis, written purely in F# as fully-managed .NET code. The name is derived from "B2-R2" (inspired by the Star Wars droid R2-D2), where "B" and "2" represent "binary", and "R" stands for "reversing". The framework is designed to be analysis-friendly, fast, cross-platform, and interoperable with any CLI-supported language.

**Key Characteristics:**

| Characteristic | Description |
|---------------|-------------|
| **Analysis-Friendly** | Written in F# with pattern matching, algebraic data types, and functional composition |
| **Performant** | Functional-first design enables pure parallelism for lifting, CFG recovery, and analysis |
| **Dependency-Free** | Fully-managed library with minimal external dependencies (FParsec, System.Reflection.Metadata, etc.) |
| **Cross-Platform** | Runs on any platform supporting .NET 9 (Linux, macOS, Windows) |
| **Interoperable** | Usable from any CLI-supported language (C#, VB.NET, etc.) |

Sources: [README.md:11-46](), [Directory.Build.props:1-21]()

## Three-Tier Architecture

B2R2 is organized into three architectural tiers, each with distinct responsibilities. The system processes binaries through a pipeline from low-level parsing to high-level analysis.

```mermaid
graph TB
    subgraph FrontEnd["Front-End Namespace: B2R2.FrontEnd"]
        BinFile["B2R2.FrontEnd.BinFile<br/>FileFormat, BinHandle"]
        BinLifter["B2R2.FrontEnd.BinLifter<br/>IInstructionParsable, LiftingUnit"]
        Intel["B2R2.FrontEnd.Intel<br/>IntelLifter"]
        ARM32["B2R2.FrontEnd.ARM32<br/>ARMLifter"]
        ARM64["B2R2.FrontEnd.ARM64<br/>AArch64Lifter"]
        MIPS["B2R2.FrontEnd.MIPS<br/>MIPSLifter"]
        EVM["B2R2.FrontEnd.EVM<br/>EVMLifter"]
        Others["Other Architectures<br/>SPARC, RISC-V, AVR, PPC, etc."]
        
        BinFile --> BinLifter
        BinLifter --> Intel
        BinLifter --> ARM32
        BinLifter --> ARM64
        BinLifter --> MIPS
        BinLifter --> EVM
        BinLifter --> Others
    end
    
    subgraph MiddleEnd["Middle-End Namespace: B2R2.MiddleEnd"]
        CFG["B2R2.MiddleEnd.ControlFlowGraph<br/>LowUIRCFG, SSACFG"]
        CFA["B2R2.MiddleEnd.ControlFlowAnalysis<br/>RecoveryMission, TaskManager"]
        DataFlow["B2R2.MiddleEnd.DataFlow<br/>ConstantPropagation, SSALifter"]
        SSA["B2R2.MiddleEnd.SSA<br/>SSATransformer"]
        BinGraph["B2R2.MiddleEnd.BinGraph<br/>Function, Dominance"]
        ConcEval["B2R2.MiddleEnd.ConcEval<br/>Evaluator, EvalState"]
        
        CFA --> CFG
        CFG --> DataFlow
        DataFlow --> SSA
        CFG --> BinGraph
    end
    
    subgraph RearEnd["Rear-End Namespace: B2R2.RearEnd"]
        FileViewer["B2R2.RearEnd.FileViewer<br/>Binary inspector"]
        BinDump["B2R2.RearEnd.BinDump<br/>Disassembler"]
        Transformer["B2R2.RearEnd.Transformer<br/>Action pipeline"]
        Repl["B2R2.RearEnd.Repl<br/>Interactive REPL"]
        Assembler["B2R2.RearEnd.Assembler<br/>LowUIR assembler"]
    end
    
    subgraph Core["Core Namespace: B2R2.Core & B2R2.BinIR"]
        ISAType["B2R2.ISA<br/>Architecture, Endian, WordSize"]
        BitVec["B2R2.BitVector<br/>Arbitrary-precision values"]
        BinIR["B2R2.BinIR<br/>Expr, Stmt (LowUIR & SSA)"]
        OpTypes["B2R2.BinIR<br/>BinOpType, UnOpType, RelOpType"]
    end
    
    BinLifter --> BinIR
    BinIR --> CFG
    CFG --> FileViewer
    CFG --> BinDump
    CFG --> Transformer
    CFG --> Repl
    DataFlow --> Repl
    
    ISAType --> BinFile
    ISAType --> BinLifter
    BitVec --> BinIR
    OpTypes --> BinIR
```

**Front-End (B2R2.FrontEnd):** Parses binary file formats (ELF, PE, Mach-O, WebAssembly) and lifts machine instructions to the BinIR intermediate representation. Each architecture (Intel, ARM, MIPS, EVM, etc.) has a dedicated lifter module that implements `IInstructionParsable` and translates native instructions to architecture-independent BinIR statements.

**Middle-End (B2R2.MiddleEnd):** Performs program analysis including control flow graph (CFG) recovery, dataflow analysis, SSA transformation, dominance computation, and concrete evaluation. The `RecoveryMission` orchestrates multi-threaded CFG construction while analysis passes like `ConstantPropagation` and `SSALifter` enable sophisticated reasoning about program behavior.

**Rear-End (B2R2.RearEnd):** Provides user-facing command-line tools and interactive interfaces. Tools include `FileViewer` for binary inspection, `BinDump` for disassembly, `Transformer` for binary transformation pipelines, `Repl` for interactive analysis, and `Assembler` for compiling LowUIR back to machine code.

Sources: [README.md:47-206](), [B2R2.sln:1-134]()

## Core Foundation Types

B2R2's type system provides fundamental abstractions used throughout the framework. These types are defined in the `B2R2.Core` and `B2R2.BinIR` projects.

```mermaid
graph TB
    subgraph CoreTypes["B2R2.Core Types"]
        ISA["ISA<br/>Arch + Endian + WordSize + Flags"]
        Architecture["Architecture enum<br/>Intel, ARMv7, ARMv8, MIPS, EVM, etc."]
        Endian["Endian enum<br/>Little, Big"]
        WordSize["WordSize enum<br/>Bit8, Bit16, Bit32, Bit64, Bit256"]
        RegType["RegType<br/>Type-level bit width"]
        BitVector["BitVector<br/>Small: uint64, Big: bigint"]
        RegisterID["RegisterID<br/>Platform-independent register"]
        
        ISA --> Architecture
        ISA --> Endian
        ISA --> WordSize
    end
    
    subgraph BinIRTypes["B2R2.BinIR Types"]
        Expr["LowUIR.Expr<br/>Num, Var, Load, BinOp, etc."]
        Stmt["LowUIR.Stmt<br/>Put, Store, Jmp, CJmp, etc."]
        BinOpType["BinOpType enum<br/>ADD, SUB, MUL, AND, CONCAT"]
        UnOpType["UnOpType enum<br/>NEG, NOT, FSQRT"]
        RelOpType["RelOpType enum<br/>EQ, GT, LT, FEQ"]
        CastKind["CastKind enum<br/>SignExt, ZeroExt, Float"]
        
        SSAExpr["SSA.Expr<br/>SSA expressions"]
        SSAStmt["SSA.Stmt<br/>SSA statements"]
        SSAVariable["SSA.Variable<br/>RegVar, TempVar, StackVar, MemVar"]
        
        Expr --> BinOpType
        Expr --> UnOpType
        Expr --> RelOpType
        Expr --> CastKind
        Stmt --> Expr
        
        SSAStmt --> SSAExpr
        SSAExpr --> SSAVariable
    end
    
    subgraph CFGTypes["B2R2.MiddleEnd.ControlFlowGraph"]
        LowUIRBBL["LowUIRBasicBlock<br/>Contains LiftedInstructions"]
        SSABBL["SSABasicBlock<br/>Contains SSA statements"]
        LowUIRCFG["LowUIRCFG<br/>DiGraph of LowUIRBasicBlock"]
        SSACFG["SSACFG<br/>DiGraph of SSABasicBlock"]
        
        LowUIRBBL --> LowUIRCFG
        SSABBL --> SSACFG
    end
    
    BitVector --> Expr
    RegisterID --> Expr
    RegType --> Expr
    Stmt --> LowUIRBBL
    SSAStmt --> SSABBL
```

**ISA Type:** Encapsulates instruction set architecture specification with properties for `Arch` (Architecture), `Endian`, `WordSize`, and architecture-specific `Flags`. The type supports string-based construction (`ISA("x86")`) and provides active patterns for matching (`X86`, `X64`, `ARM32`, etc.). Defined in [src/Core/ISA.fs:27-434]().

**BitVector Type:** Provides arbitrary-precision integer arithmetic with optimized paths for small values (≤64 bits using `uint64`) and large values (>64 bits using `bigint`). Used throughout BinIR for representing concrete values and enables efficient computation. Defined in `B2R2.Core`.

**Operation Types:** Enumerations defining all supported operations:
- `BinOpType`: Binary operations (ADD, SUB, MUL, DIV, AND, OR, XOR, CONCAT, FADD, etc.)
- `UnOpType`: Unary operations (NEG, NOT, FSQRT, FCOS, FSIN, etc.)
- `RelOpType`: Relational operations (EQ, NEQ, GT, LT, FEQ, FGT, etc.)
- `CastKind`: Type casting operations (SignExt, ZeroExt, Float conversions)

Defined in [src/BinIR/B2R2.BinIR.fsproj:14-17]().

**BinIR AST:** Two intermediate representation forms:
- **LowUIR:** Low-level IR with `Expr` (expressions) and `Stmt` (statements) types defined in [src/BinIR/LowUIR/]()
- **SSA Form:** Static Single Assignment form with `SSA.Expr`, `SSA.Stmt`, and explicit `SSA.Variable` kinds defined in [src/BinIR/SSA/]()

Sources: [src/Core/ISA.fs:27-434](), [src/BinIR/B2R2.BinIR.fsproj:11-33]()

## Data Flow Through B2R2

The following diagram illustrates how binary data flows through B2R2's processing pipeline, from raw bytes to high-level analysis results:

```mermaid
graph LR
    Binary["Binary File<br/>ELF/PE/Mach-O/WASM"]
    
    subgraph Parsing["Parsing Layer"]
        FileFormat["FileFormat<br/>Parse headers, sections, symbols"]
        BinHandle["BinHandle<br/>Unified interface"]
    end
    
    subgraph Lifting["Lifting Layer"]
        Reader["BinReader<br/>Read bytes"]
        Parser["IInstructionParsable<br/>Parse instructions"]
        Lifter["ILiftable<br/>Lift to BinIR"]
        LiftingUnit["LiftingUnit<br/>Coordinate parsing & lifting"]
    end
    
    subgraph IR["Intermediate Representation"]
        LowUIR["LowUIR<br/>Expr, Stmt"]
        BBL["LowUIRBasicBlock<br/>Basic blocks"]
        CFG["LowUIRCFG<br/>Control flow graph"]
    end
    
    subgraph Analysis["Analysis Layer"]
        DataFlow["DataFlow Analysis<br/>ConstantPropagation, StackPointer"]
        SSATransform["SSA Transformation<br/>Phi placement, Renaming"]
        SSACFG["SSACFG<br/>SSA-form CFG"]
        Dominance["Dominance Analysis<br/>Lengauer-Tarjan, Cooper"]
    end
    
    subgraph Results["Results"]
        Function["Function<br/>Entry, CFG, Callees, NoRet"]
        Tools["Command-Line Tools<br/>FileViewer, BinDump, etc."]
    end
    
    Binary --> FileFormat
    FileFormat --> BinHandle
    BinHandle --> Reader
    BinHandle --> Parser
    Parser --> Lifter
    Lifter --> LiftingUnit
    LiftingUnit --> LowUIR
    LowUIR --> BBL
    BBL --> CFG
    CFG --> DataFlow
    CFG --> SSATransform
    SSATransform --> SSACFG
    SSACFG --> Dominance
    CFG --> Function
    SSACFG --> Function
    Function --> Tools
```

**Binary Parsing:** The `FileFormat` class (from `B2R2.FrontEnd.BinFile`) parses the binary file structure to extract headers, sections, segments, symbols, and relocations. The `BinHandle` class provides a unified interface for accessing this information regardless of the underlying format (ELF, PE, Mach-O, or WASM).

**Instruction Lifting:** The `BinReader` reads raw bytes, the `IInstructionParsable` interface parses them into instruction objects, and the `ILiftable` interface translates instructions to BinIR. The `LiftingUnit` class (from `B2R2.FrontEnd.BinLifter`) coordinates this process.

**CFG Construction:** The `BBLFactory` (from `B2R2.MiddleEnd.ControlFlowGraph`) scans, parses, and lifts instructions into `LowUIRBasicBlock` objects. The `RecoveryMission` (from `B2R2.MiddleEnd.ControlFlowAnalysis`) orchestrates multi-threaded CFG recovery with inter-procedural analysis.

**Analysis Pipeline:** Dataflow analyses like `ConstantPropagation` and `StackPointerPropagation` operate on the `LowUIRCFG`. The `SSALifter` transforms the CFG to SSA form through Phi placement, variable renaming, and stack promotion, producing an `SSACFG`. Dominance analyses (Lengauer-Tarjan, Cooper algorithms) compute dominator trees and frontiers.

**Final Results:** The `Function` type (from `B2R2.MiddleEnd.BinGraph`) encapsulates a function's entry point, CFG, non-returning status, callers/callees, and jump tables. These results are consumed by rear-end tools for inspection, transformation, and interactive analysis.

Sources: [src/FrontEnd/BinFile/](), [src/FrontEnd/BinLifter/](), [src/MiddleEnd/ControlFlowGraph/](), [src/MiddleEnd/ControlFlowAnalysis/]()

## Supported Platforms

B2R2 provides varying levels of support for multiple CPU architectures and binary file formats. The table below summarizes the current support status (as of version 0.9.1):

### Architecture Support

| Architecture | Parsing | Disassembly | Lifting | CFG Recovery | Assembly |
|-------------|---------|-------------|---------|--------------|----------|
| **x86** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✓ Full |
| **x86-64** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✓ Full |
| **ARMv7** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **ARMv8 (AArch64)** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **MIPS32/64** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **EVM** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✗ None |
| **SPARC** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **RISC-V** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **AVR** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **PPC32** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ✗ None |
| **S390/S390X** | ✓ Full | ✓ Full | ✗ None | ◐ Partial | ✗ None |
| **PA-RISC** | ✓ Full | ✓ Full | ✗ None | ◐ Partial | ✗ None |
| **SH4** | ✓ Full | ✓ Full | ✗ None | ◐ Partial | ✗ None |
| **TMS320C6000** | ✓ Full | ✓ Full | ✗ None | ◐ Partial | ✗ None |

Architecture lifters are organized in separate projects under `src/FrontEnd/` (e.g., `B2R2.FrontEnd.Intel`, `B2R2.FrontEnd.ARM32`, `B2R2.FrontEnd.EVM`). The Intel lifter supports over 1500 opcodes including SSE, AVX, and AVX-512 extensions. The EVM lifter includes specialized CFG recovery for Ethereum bytecode with path-sensitive analysis.

### File Format Support

| Format | Parsing | Sections | Symbols | Relocations | Dynamic Linking |
|--------|---------|----------|---------|-------------|-----------------|
| **ELF** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✓ Full |
| **PE** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✓ Full |
| **Mach-O** | ✓ Full | ✓ Full | ✓ Full | ✓ Full | ✓ Full |
| **WebAssembly** | ✓ Full | ✓ Full | ✓ Full | ◐ Partial | ◐ Partial |

File format parsers are located in `src/FrontEnd/BinFile/` with format-specific implementations. The `BinHandle` class provides a unified abstraction layer that works identically across all formats.

### ISA String Identifiers

The `ISA` type accepts string identifiers for convenient construction:

```fsharp
let x86 = ISA "x86"          // Intel x86 32-bit
let x64 = ISA "amd64"        // Intel x86-64
let arm = ISA "armv7"        // ARM 32-bit little-endian
let aarch64 = ISA "aarch64"  // ARM 64-bit little-endian
let mips = ISA "mips32le"    // MIPS 32-bit little-endian
let evm = ISA "evm"          // Ethereum Virtual Machine
```

Complete list of supported identifiers in [src/Core/ISA.fs:157-234]().

Sources: [README.md:61-206](), [src/Core/ISA.fs:157-234](), [B2R2.sln:3-78]()

## Key Abstractions

B2R2 provides several key abstractions that simplify working with binary analysis across different architectures and formats:

**BinHandle:** The primary entry point for binary analysis. Provides unified access to binary file contents, instruction parsing, lifting, and metadata regardless of the underlying file format or architecture. Located in `B2R2.FrontEnd.BinFile`.

```fsharp
// Example: Create a BinHandle from a file
let hdl = BinHandle.Init(ISA.OfString "x86-64", "/path/to/binary")
let lifter = hdl.NewLiftingUnit()  // Get lifting unit
let ins = lifter.ParseInstruction addr  // Parse instruction at address
```

**LiftingUnit:** Coordinates instruction parsing and lifting. Implements both `IInstructionParsable` (for parsing bytes into instruction objects) and `ILiftable` (for translating instructions to BinIR). Located in `B2R2.FrontEnd.BinLifter`.

**Parser:** The `LowUIR.Parser` class (from `B2R2.BinIR`) parses textual LowUIR statements back into the AST. Used by the Assembler and REPL tools to support interactive development and testing. Example usage in [src/RearEnd/Repl/Program.fs:88]() and [src/RearEnd/Assembler/Program.fs:61]().

Sources: [src/FrontEnd/BinFile/](), [src/FrontEnd/BinLifter/](), [src/BinIR/LowUIR/Parser.fs:38-402]()

## Design Philosophy

B2R2's design emphasizes several core principles:

**Functional-First Architecture:** Written in F# to leverage immutability, pattern matching, and algebraic data types. This enables robust analysis passes and makes the codebase more maintainable. Pure functional design naturally supports parallelism without race conditions.

**Minimal Dependencies:** The framework uses only a handful of external packages (FParsec, System.Reflection.Metadata, System.IO.Hashing, Microsoft.FSharpLu.Json, FSharp.Compiler.Service) to minimize dependency conflicts. As of version 0.9.1, B2R2 targets .NET 9.

**Architecture Independence:** The BinIR intermediate representation provides a unified abstraction layer. Analysis passes written for BinIR work across all supported architectures without modification. Architecture-specific details are isolated in lifter modules.

**Performance:** Multi-threaded CFG recovery via the `TaskManager` and `TaskWorker` system (see [Middle-End: Analysis Components](#4)) achieves efficient parallelism. The `BitVector` type uses optimized small-value paths. Local optimizations reduce IR complexity during lifting.

**Extensibility:** Clear interfaces (`IInstructionParsable`, `ILiftable`, `ICFGBuildingStrategy`, `IStmtPostProcessor`) enable custom implementations. New architectures can be added by implementing the lifter interface. Custom analysis passes can be plugged into the dataflow framework.

Sources: [README.md:23-46](), [Directory.Build.props:3](), [CHANGELOG.md:1-226]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [B2R2.sln](B2R2.sln)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



## Purpose and Scope

This document describes B2R2's three-tier architecture, showing how components interact to transform binary files into analyzable representations. It covers the overall system design, data flow from binary input to analysis results, and the key abstractions that enable extensibility.

For specific details about individual components: see Core Foundation ([2](#2)), Front-End modules ([3](#3)), Middle-End analysis ([4](#4)), and Rear-End tools ([5](#5)).

---

## System Architecture

B2R2 follows a three-tier architecture that separates concerns into distinct layers: Front-End (parsing and lifting), Middle-End (analysis and transformation), and Rear-End (tools and utilities). All layers build upon a Core Foundation that provides fundamental types and abstractions.

### Three-Tier Architecture Diagram

```mermaid
graph TB
    subgraph Core["Core Foundation Layer"]
        ISA["ISA<br/>Architecture specification"]
        BitVector["BitVector<br/>Arbitrary-precision values"]
        BinIR["BinIR AST<br/>Expr, Stmt types"]
        OpTypes["Operation Types<br/>BinOpType, UnOpType, RelOpType, CastKind"]
    end
    
    subgraph FrontEnd["Front-End Layer: Binary Input Processing"]
        BinFile["BinFile Parsers<br/>ELF, PE, Mach-O, WASM"]
        BinHandle["BinHandle<br/>Unified binary interface"]
        LiftingUnit["LiftingUnit<br/>Parse and lift instructions"]
        ArchLifters["Architecture Lifters<br/>Intel, ARM, MIPS, EVM, etc."]
    end
    
    subgraph MiddleEnd["Middle-End Layer: Analysis & Transformation"]
        BBLFactory["BBLFactory<br/>Basic block factory"]
        CFGRecovery["RecoveryMission + TaskManager<br/>Multi-threaded CFG recovery"]
        DataFlow["DataFlow Analyses<br/>ConstantPropagation, StackPointer"]
        SSALifter["SSALifter<br/>SSA transformation"]
        ConcEval["ConcEval<br/>Concrete evaluator"]
    end
    
    subgraph RearEnd["Rear-End Layer: User-Facing Tools"]
        FileViewer["FileViewer<br/>Binary inspection"]
        BinDump["BinDump<br/>Disassembly tool"]
        Transformer["Transformer<br/>Action pipeline"]
        REPL["REPL<br/>Interactive analysis"]
        Assembler["Assembler<br/>LowUIR compiler"]
    end
    
    ISA --> BinHandle
    BitVector --> BinIR
    OpTypes --> BinIR
    
    BinFile --> BinHandle
    BinHandle --> LiftingUnit
    LiftingUnit --> ArchLifters
    ArchLifters --> BinIR
    
    BinHandle --> BBLFactory
    BBLFactory --> CFGRecovery
    BinIR --> DataFlow
    DataFlow --> CFGRecovery
    BinIR --> SSALifter
    BinIR --> ConcEval
    
    BinHandle --> FileViewer
    BinHandle --> BinDump
    BinHandle --> Transformer
    BinHandle --> REPL
    BinHandle --> Assembler
    CFGRecovery --> FileViewer
    DataFlow --> REPL
```

**Sources:** [README.md:1-60](), [B2R2.sln:1-50](), [Directory.Build.props:1-21]()

---

## Core Foundation Layer

The Core Foundation provides fundamental types used throughout B2R2. This layer is architecture-independent and defines the basic abstractions for binary analysis.

### Core Type System

| Component | Purpose | Key Types | Project |
|-----------|---------|-----------|---------|
| **ISA** | Architecture specification | `ISA`, `Architecture`, `Endian`, `WordSize` | `B2R2.Core` |
| **BitVector** | Arbitrary-precision arithmetic | `BitVector` (optimized for ≤64-bit and >64-bit) | `B2R2.Core` |
| **BinIR** | Intermediate representation | `Expr`, `Stmt`, `Label`, `SideEffect` | `B2R2.BinIR` |
| **Operations** | Operation type enumerations | `BinOpType`, `UnOpType`, `RelOpType`, `CastKind` | `B2R2.BinIR` |

**Sources:** [src/Core/ISA.fs:1-434](), [src/BinIR/B2R2.BinIR.fsproj:1-48]()

### ISA Type

The `ISA` type encapsulates all architecture-specific configuration. It is constructed from an architecture identifier and optionally endianness, word size, and flags.

```mermaid
graph LR
    ISA["ISA Type"]
    ISA --> Arch["Architecture<br/>Intel, ARM, MIPS, EVM, etc."]
    ISA --> Endian["Endian<br/>Little/Big"]
    ISA --> WordSize["WordSize<br/>8/16/32/64/256 bits"]
    ISA --> Flags["Flags<br/>CILKind, PythonVersion"]
```

The `ISA` type provides active patterns for architecture matching (`X86`, `X64`, `ARM32`, `AArch64`, `MIPS`, etc.) defined in [src/Core/ISA.fs:312-434](). These patterns are used throughout the codebase for architecture-specific logic.

**Sources:** [src/Core/ISA.fs:27-434]()

### BinIR: Intermediate Representation

B2R2 uses two IR forms:
- **LowUIR**: Low-level IR with explicit register and memory operations ([src/BinIR/LowUIR/Expr.fs](), [src/BinIR/LowUIR/Stmt.fs]())
- **SSA**: Static Single Assignment form with phi nodes and variable versioning ([src/BinIR/SSA/Expr.fs](), [src/BinIR/SSA/Stmt.fs]())

Both forms share the same operation type enumerations (`BinOpType`, `UnOpType`, `RelOpType`, `CastKind`) which cover arithmetic, bitwise, floating-point, and casting operations.

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:11-36]()

---

## Front-End Layer: Binary Input Processing

The Front-End layer handles binary file parsing and instruction lifting. It provides a unified interface (`BinHandle`) that abstracts over different binary formats and architectures.

### Front-End Component Structure

```mermaid
graph TB
    Input["Binary File Input"]
    
    subgraph Parsers["Binary Format Parsers"]
        ELF["ELFBinFile<br/>src/FrontEnd/BinFile/ELF/"]
        PE["PEBinFile<br/>src/FrontEnd/BinFile/PE/"]
        MachO["MachBinFile<br/>src/FrontEnd/BinFile/Mach/"]
        WASM["WASMBinFile<br/>src/FrontEnd/BinFile/WASM/"]
    end
    
    BinHandle["BinHandle<br/>Unified binary interface<br/>src/FrontEnd/BinLifter/BinHandle.fs"]
    
    subgraph Lifting["Instruction Parsing & Lifting"]
        LiftingUnit["LiftingUnit<br/>src/FrontEnd/BinLifter/LiftingUnit.fs"]
        Intel["Intel Lifter<br/>src/FrontEnd/Intel/"]
        ARM["ARM Lifters<br/>src/FrontEnd/ARM32/, ARM64/"]
        MIPS["MIPS Lifter<br/>src/FrontEnd/MIPS/"]
        EVM["EVM Lifter<br/>src/FrontEnd/EVM/"]
        Others["Other Architectures<br/>SPARC, RISC-V, AVR, PPC, etc."]
    end
    
    Output["LowUIR Statements<br/>Expr, Stmt"]
    
    Input --> ELF
    Input --> PE
    Input --> MachO
    Input --> WASM
    
    ELF --> BinHandle
    PE --> BinHandle
    MachO --> BinHandle
    WASM --> BinHandle
    
    BinHandle --> LiftingUnit
    
    LiftingUnit --> Intel
    LiftingUnit --> ARM
    LiftingUnit --> MIPS
    LiftingUnit --> EVM
    LiftingUnit --> Others
    
    Intel --> Output
    ARM --> Output
    MIPS --> Output
    EVM --> Output
    Others --> Output
```

**Sources:** [B2R2.sln:27-78]()

### BinHandle: Unified Binary Interface

`BinHandle` is the primary abstraction for working with binaries. It provides:

- **Binary file access**: File format parsing, section enumeration, symbol resolution
- **Instruction parsing**: Through `LiftingUnit`, which dispatches to architecture-specific parsers
- **Lifting**: Converts machine instructions to LowUIR statements
- **Register access**: Via `RegisterFactory` for architecture-specific register definitions

The typical usage pattern is:
1. Create `BinHandle` from a file path or byte array with an `ISA`
2. Use `NewLiftingUnit()` to get a `LiftingUnit`
3. Parse instructions with `ParseInstruction(addr)`
4. Lift instructions with `LiftInstruction(ins)`

**Sources:** [README.md:253-271]()

### Architecture-Specific Lifters

Each supported architecture has a dedicated lifter project:

| Architecture | Project | Key Features |
|-------------|---------|--------------|
| Intel x86/x64 | `B2R2.FrontEnd.Intel` | 1500+ opcodes, VEX prefix handling, SSE/AVX/AVX-512 |
| ARM32 | `B2R2.FrontEnd.ARM32` | ARM and Thumb mode switching |
| ARM64 | `B2R2.FrontEnd.ARM64` | AArch64 instruction set |
| MIPS | `B2R2.FrontEnd.MIPS` | MIPS32/64 support |
| EVM | `B2R2.FrontEnd.EVM` | Ethereum bytecode with specialized CFG recovery |

All lifters implement a common interface through `LiftingUnit`, enabling uniform processing regardless of architecture.

**Sources:** [B2R2.sln:41-78](), [README.md:61-206]()

---

## Middle-End Layer: Analysis & Transformation

The Middle-End performs sophisticated program analysis on the lifted IR. The most complex component is CFG recovery, which uses multi-threaded task management.

### CFG Recovery System Architecture

```mermaid
graph TB
    subgraph Orchestration["Orchestration Layer"]
        RM["RecoveryMission<br/>Entry point<br/>src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-44"]
        TM["TaskManager<br/>Coordinator<br/>src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:47-91"]
        TS["TaskScheduler<br/>Agent-based state management<br/>src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-39"]
        Workers["TaskWorker[]<br/>Parallel execution<br/>src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:94-125"]
    end
    
    subgraph Builders["Builder Management"]
        CBT["CFGBuilderTable<br/>All function builders<br/>src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:33-140"]
        IFB["InternalFnCFGBuilder<br/>Binary functions<br/>src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:38-209"]
        EFB["ExternalFnCFGBuilder<br/>Library functions<br/>src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105"]
        FDM["FunctionDependenceMap<br/>Inter-function dependencies<br/>src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-161"]
    end
    
    subgraph Strategy["CFG Building Strategy"]
        ICFG["ICFGBuildingStrategy<br/>Interface<br/>src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:130-183"]
        CFGRec["CFGRecovery<br/>Implementation<br/>src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-234"]
        Actions["CFGAction<br/>InitiateCFG, ExpandCFG, MakeCall, etc."]
    end
    
    subgraph Context["Building Context"]
        Ctx["CFGBuildingContext<br/>Per-function context<br/>src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-108"]
        BBLFac["BBLFactory<br/>Basic block creation"]
        CP["ConstantPropagation<br/>Dataflow analysis"]
    end
    
    RM --> TM
    TM --> TS
    TM --> Workers
    TM --> CBT
    TS --> CBT
    TS --> FDM
    
    Workers --> ICFG
    ICFG --> CFGRec
    CFGRec --> Actions
    
    CBT --> IFB
    CBT --> EFB
    IFB --> Ctx
    
    Ctx --> BBLFac
    Ctx --> CP
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:1-126](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:1-50](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:1-140]()

### CFG Recovery Process

The CFG recovery follows this execution model:

1. **Initialization**: `RecoveryMission.Execute()` creates a `TaskManager` with N/2 worker threads
2. **Task Management**: `TaskScheduler` agent receives commands and manages builder state
3. **Parallel Building**: `TaskWorker` threads pull builders from `TaskWorkerCommandStream` and execute `Build()`
4. **Action Processing**: Each builder processes `CFGAction`s (InitiateCFG, ExpandCFG, MakeCall, etc.) according to `ICFGBuildingStrategy`
5. **Dependency Handling**: `FunctionDependenceMap` tracks inter-function dependencies and detects cycles using Tarjan's SCC algorithm
6. **Completion**: When all builders finish, results are collected into `Function` objects

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-91](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-234]()

### CFGBuildingContext Structure

Each function being recovered has a `CFGBuildingContext` that maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `FunctionAddress` | `Addr` | Entry point of the function |
| `BinHandle` | `BinHandle` | Binary file access |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | Mapping from program points to CFG vertices |
| `CFG` | `LowUIRCFG` | The control flow graph being built |
| `CP` | `ConstantPropagation` | Incremental constant propagation |
| `BBLFactory` | `BBLFactory` | Factory for creating basic blocks |
| `ActionQueue` | `CFGActionQueue` | Queue of pending CFG actions |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting for callees |
| `JumpTables` | `List<JmpTableInfo>` | Jump tables discovered in the function |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-108]()

### DataFlow Analysis Integration

DataFlow analyses operate on the CFG as it is being built. Key analyses include:

- **ConstantPropagation**: Tracks constant values to resolve indirect jumps
- **StackPointerPropagation**: Identifies stack frame layout
- **UntouchedValueAnalysis**: Supports non-returning function detection
- **SSAConstantPropagation**: More precise analysis on SSA form

These analyses integrate with CFG recovery by providing information needed to resolve control flow targets.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:193-210]()

---

## Rear-End Layer: User-Facing Tools

The Rear-End provides command-line tools that leverage B2R2's analysis capabilities.

### Tool Overview

```mermaid
graph LR
    subgraph Tools["Command-Line Tools"]
        FV["FileViewer<br/>src/RearEnd/FileViewer/"]
        BD["BinDump<br/>src/RearEnd/BinDump/"]
        TF["Transformer<br/>src/RearEnd/Transformer/"]
        RP["REPL<br/>src/RearEnd/Repl/"]
        AS["Assembler<br/>src/RearEnd/Assembler/"]
    end
    
    subgraph Infrastructure["Shared Infrastructure"]
        BH["BinHandle"]
        LU["LiftingUnit"]
        CFG["CFG Recovery"]
    end
    
    FV --> BH
    BD --> BH
    BD --> LU
    TF --> BH
    TF --> CFG
    RP --> BH
    RP --> LU
    AS --> BH
```

**Sources:** [B2R2.sln:113-132]()

### Tool Functionality

| Tool | Purpose | Key Features |
|------|---------|-------------|
| **FileViewer** | Binary file inspection | Displays headers, sections, symbols, relocations for ELF/PE/Mach-O |
| **BinDump** | Disassembly | Outputs disassembly or LowUIR, handles architecture mode switching |
| **Transformer** | Binary transformation | Action pipeline (load → slice → disasm → winnowing → detect) for similarity analysis |
| **REPL** | Interactive analysis | Evaluates LowUIR statements, shows register state changes |
| **Assembler** | LowUIR compilation | Parses LowUIR syntax and compiles to machine code |

**Sources:** [README.md:50-59]()

### REPL Architecture

The REPL demonstrates integration of multiple Front-End and Middle-End components:

```mermaid
graph LR
    Console["FsReadLine.Console"]
    Input["User Input"]
    
    subgraph Parsing["Parsing Layer"]
        BP["BinParser<br/>Machine code"]
        UP["LowUIR.Parser<br/>IR statements"]
    end
    
    subgraph Execution["Execution Layer"]
        AS["Assembler<br/>Lower to bytes"]
        LF["Lifter<br/>Parse and lift"]
        CE["ConcEval<br/>Concrete evaluation"]
    end
    
    State["ReplState<br/>Register state"]
    Display["Display.printRegisters"]
    
    Console --> Input
    Input --> BP
    Input --> UP
    
    BP --> AS
    AS --> LF
    LF --> CE
    UP --> CE
    
    CE --> State
    State --> Display
    Display --> Console
```

**Sources:** [src/RearEnd/Repl/Program.fs:1-97]()

---

## Data Flow Through the System

This section traces a typical end-to-end workflow from binary input to analysis results.

### End-to-End Processing Pipeline

```mermaid
graph TB
    Input["Binary File<br/>ELF/PE/Mach-O"]
    
    subgraph FE["Front-End Processing"]
        Parse["BinFile Parser<br/>Extract sections, symbols"]
        BH["BinHandle<br/>Create from file"]
        LU["LiftingUnit<br/>Parse instructions"]
        Lift["Architecture Lifter<br/>Generate LowUIR"]
    end
    
    subgraph ME["Middle-End Processing"]
        BBL["BBLFactory<br/>Scan and create basic blocks"]
        CFG["RecoveryMission<br/>Build function CFGs"]
        DF["DataFlow<br/>Constant propagation, etc."]
        SSA["SSALifter<br/>Transform to SSA form"]
    end
    
    subgraph Output["Analysis Results"]
        Func["Function objects<br/>Entry, CFG, callees, etc."]
        SSACFG["SSACFG<br/>SSA control flow graph"]
    end
    
    Input --> Parse
    Parse --> BH
    BH --> LU
    LU --> Lift
    
    Lift --> BBL
    BBL --> CFG
    CFG --> DF
    DF --> CFG
    CFG --> SSA
    
    CFG --> Func
    SSA --> SSACFG
```

**Sources:** [README.md:228-271]()

### Example: Parsing and Lifting an Instruction

```
1. Input: Binary bytes [0x65, 0xff, 0x15, 0x10, 0x00, 0x00, 0x00] at address 0x0

2. BinHandle creation:
   - ISA = Intel x86-64
   - Create BinHandle from bytes

3. Instruction parsing:
   - LiftingUnit.ParseInstruction(0x0) 
   - Intel parser identifies opcode, operands
   - Returns Instruction object

4. Instruction lifting:
   - LiftingUnit.LiftInstruction(ins)
   - Intel lifter generates LowUIR statements
   - Returns array of Stmt objects
```

**Sources:** [README.md:253-271]()

---

## Key Abstractions and Interfaces

B2R2's architecture relies on several key abstractions that enable extensibility.

### Core Interfaces

| Interface | Purpose | Implementors |
|-----------|---------|-------------|
| `ISA` | Architecture specification | Intel, ARM, MIPS, EVM, etc. |
| `BinHandle` | Unified binary access | All binary formats |
| `LiftingUnit` | Instruction parsing/lifting | All architecture lifters |
| `ICFGBuildingStrategy` | CFG recovery strategy | `CFGRecovery`, `EVMCFGRecovery` |
| `ICFGBuildable` | Function builder | `InternalFnCFGBuilder`, `ExternalFnCFGBuilder` |
| `IManagerAccessible` | TaskManager communication | Channel in `CFGBuildingContext` |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:1-183](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:237-303]()

### Extensibility Points

To add support for a new architecture:

1. Create parser project in `src/FrontEnd/[Architecture]/`
2. Implement instruction parsing to generate `Instruction` objects
3. Implement lifting to generate `LowUIR.Stmt[]` from instructions
4. Register in `LiftingUnit` dispatch logic

To add a custom analysis:

1. Implement `ICFGAnalysis<'FnCtx>` interface
2. Compose with existing analyses using `<+>` operator
3. Pass to `CFGRecovery` constructor as `postAnalysis` parameter

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:193-210]()

### Project Structure

The solution file defines the dependency structure:

- **Core**: Foundation types (`B2R2.Core`, `B2R2.BinIR`)
- **FrontEnd**: Binary parsing and lifting (`B2R2.FrontEnd.*`)
- **MiddleEnd**: Analysis components (`B2R2.MiddleEnd.*`)
- **RearEnd**: User-facing tools (`B2R2.RearEnd.*`)
- **Assembly**: Binary assembly support (`B2R2.Assembly.*`)

All projects target .NET 9.0 as specified in [Directory.Build.props:3]().

**Sources:** [B2R2.sln:1-137](), [Directory.Build.props:1-21]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [B2R2.sln](B2R2.sln)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



This page provides a quick start guide for using B2R2, covering installation, basic API usage patterns, and an overview of available command-line tools. For architectural details about B2R2's three-tier design, see [Architecture Overview](#1.1). For information about building B2R2 from source or contributing, see [Build System](#6.1).

## Prerequisites

B2R2 requires **.NET 9 SDK or above**. The framework is purely managed code with minimal external dependencies, making it OS-independent and easy to deploy on Linux, Mac, Windows, or any platform supporting .NET.

**Installation Check:**
```bash
dotnet --version  # Should be 9.0.0 or higher
```

Sources: [README.md:276-285](), [Directory.Build.props:3]()

## Installation Methods

### Option 1: NuGet Packages (Recommended)

Add B2R2 packages to your project using the `dotnet` CLI:

```bash
# For front-end binary analysis (parsing, lifting)
dotnet add package B2R2.FrontEnd.API

# For middle-end analysis (CFG recovery, dataflow)
dotnet add package B2R2.MiddleEnd.API

# For command-line tools
dotnet tool install -g B2R2.RearEnd.Launcher
```

The current stable version is **0.9.1** as indicated in the version prefix.

### Option 2: Building from Source

Clone the repository and build:

```bash
git clone https://github.com/B2R2-org/B2R2
cd B2R2
dotnet build -c Release  # Release build
# or
dotnet build             # Debug build
```

Sources: [README.md:233-285](), [Directory.Build.props:7](), [CHANGELOG.md:3-15]()

## Core Concepts and Entry Points

Before using B2R2, understanding these key types is essential:

```mermaid
graph LR
    ISA["ISA<br/>(Instruction Set Architecture)"]
    BinHandle["BinHandle<br/>(Unified Binary Interface)"]
    LiftingUnit["LiftingUnit<br/>(Parse & Lift)"]
    BinFile["BinFile<br/>(ELF/PE/Mach-O/WASM)"]
    
    ISA -->|"passed to"| BinHandle
    BinFile -->|"parsed into"| BinHandle
    BinHandle -->|"creates"| LiftingUnit
    LiftingUnit -->|"produces"| LowUIR["LowUIR Statements"]
    
    style ISA fill:#f9f9f9
    style BinHandle fill:#f9f9f9
    style LiftingUnit fill:#f9f9f9
```

**Key Types:**
- **`ISA`**: Encapsulates architecture, endianness, word size, and flags
- **`BinHandle`**: Main entry point for binary analysis, provides unified access to parsed binaries
- **`LiftingUnit`**: Parses and lifts machine instructions to BinIR
- **`Instruction`**: Represents a single parsed machine instruction

Sources: [src/Core/ISA.fs:27-53](), [README.md:254-271]()

## Basic Usage Examples

### Example 1: Parsing and Lifting Instructions from Raw Bytes

This example demonstrates the most basic B2R2 workflow: parsing raw bytes and lifting them to LowUIR.

```fsharp
open B2R2
open B2R2.FrontEnd

[<EntryPoint>]
let main argv =
  // Step 1: Create ISA specification
  let isa = ISA "amd64"
  
  // Step 2: Create BinHandle from raw bytes
  let bytes = [| 0x65uy; 0xffuy; 0x15uy; 0x10uy; 0x00uy; 0x00uy; 0x00uy |]
  let hdl = BinHandle(bytes, isa)
  
  // Step 3: Create LiftingUnit
  let lifter = hdl.NewLiftingUnit()
  
  // Step 4: Parse instruction at offset 0
  let ins = lifter.ParseInstruction 0UL
  
  // Step 5: Lift to LowUIR and print
  lifter.LiftInstruction ins |> printfn "%A"
  
  0
```

This produces an array of LowUIR statements representing the semantic meaning of the Intel instruction.

Sources: [README.md:254-271]()

### Example 2: Parsing Binary Files

B2R2 supports ELF, PE, Mach-O, and WebAssembly formats through `BinHandle`:

```fsharp
open B2R2
open B2R2.FrontEnd

let analyzeBinary path =
  // BinHandle automatically detects file format
  let hdl = BinHandle(path)
  
  // Access ISA information
  printfn "Architecture: %s" (hdl.ISA.ToString())
  printfn "Entry Point: 0x%x" hdl.File.EntryPoint
  
  // Get lifting unit
  let lifter = hdl.NewLiftingUnit()
  
  // Parse instruction at entry point
  let ins = lifter.ParseInstruction hdl.File.EntryPoint
  printfn "First instruction: %s" (ins.Disasm())
```

Sources: [README.md:53-54]()

### Example 3: Working with Different Architectures

The `ISA` type supports multiple initialization patterns:

```fsharp
open B2R2

// Using architecture enum
let isa1 = ISA(Architecture.Intel, WordSize.Bit64)

// Using string identifiers (case-insensitive)
let isa2 = ISA "x86-64"     // Intel 64-bit
let isa3 = ISA "aarch64"    // ARM 64-bit
let isa4 = ISA "mips32le"   // MIPS 32-bit little-endian
let isa5 = ISA "evm"        // Ethereum Virtual Machine

// Accessing ISA properties
printfn "Word size: %A" isa2.WordSize
printfn "Endianness: %A" isa2.Endian

// Using active patterns for architecture matching
match isa2 with
| X64 -> printfn "This is x86-64"
| ARM32 -> printfn "This is ARM 32-bit"
| _ -> printfn "Other architecture"
```

**Supported Architecture Strings:**

| String Identifier | Architecture | Word Size | Endianness |
|------------------|--------------|-----------|------------|
| `x86`, `i386` | Intel x86 | 32-bit | Little |
| `x64`, `x86-64`, `amd64` | Intel x86-64 | 64-bit | Little |
| `armv7`, `armel`, `armhf` | ARMv7 | 32-bit | Little |
| `aarch64`, `armv8a64` | ARMv8 64-bit | 64-bit | Little |
| `mips32le`, `mipsel` | MIPS32 | 32-bit | Little |
| `mips32`, `mips32be` | MIPS32 | 32-bit | Big |
| `evm` | Ethereum VM | 256-bit | Big |
| `wasm` | WebAssembly | 32-bit | Little |

Sources: [src/Core/ISA.fs:27-234](), [README.md:61-206]()

### Example 4: Disassembling Instructions

```fsharp
open B2R2
open B2R2.FrontEnd

let disassembleRange hdl startAddr count =
  let lifter = hdl.NewLiftingUnit()
  
  let rec loop addr remaining =
    if remaining = 0 then ()
    else
      let ins = lifter.ParseInstruction addr
      printfn "0x%08x: %s" addr (ins.Disasm())
      loop (addr + uint64 ins.Length) (remaining - 1)
  
  loop startAddr count
```

Sources: [src/RearEnd/Assembler/Program.fs:37-41]()

## API Organization by Layer

B2R2's APIs are organized into three tiers matching its architecture:

```mermaid
graph TB
    subgraph "Front-End APIs"
        FrontEndAPI["B2R2.FrontEnd.API<br/>BinHandle, ISA, LiftingUnit"]
        BinFile["B2R2.FrontEnd.BinFile<br/>ELF, PE, MachO, WASM parsers"]
        BinLifter["B2R2.FrontEnd.BinLifter<br/>Architecture-specific lifters"]
    end
    
    subgraph "Middle-End APIs"
        MiddleEndAPI["B2R2.MiddleEnd.API<br/>CFG recovery, analysis"]
        DataFlow["B2R2.MiddleEnd.DataFlow<br/>Constant propagation, SSA"]
        BinGraph["B2R2.MiddleEnd.BinGraph<br/>Graph structures"]
    end
    
    subgraph "Rear-End APIs"
        Launcher["B2R2.RearEnd.Launcher<br/>CLI tool framework"]
        Utils["B2R2.RearEnd.Utils<br/>Console utilities"]
    end
    
    subgraph "Core Foundation"
        Core["B2R2.Core<br/>BitVector, ISA, Addr"]
        BinIR["B2R2.BinIR<br/>LowUIR, SSA AST"]
    end
    
    FrontEndAPI --> Core
    FrontEndAPI --> BinIR
    MiddleEndAPI --> FrontEndAPI
    Launcher --> MiddleEndAPI
```

Sources: [B2R2.sln:1-136]()

## Command-Line Tools Overview

B2R2 provides several command-line tools accessible through the launcher:

### Installing the Launcher

```bash
dotnet tool install -g B2R2.RearEnd.Launcher
```

### Available Tools

```mermaid
graph LR
    Launcher["b2r2 launcher"]
    
    FileViewer["fileviewer<br/>Inspect binary formats"]
    BinDump["bindump<br/>Disassemble binaries"]
    REPL["repl<br/>Interactive LowUIR shell"]
    Assembler["assembler<br/>LowUIR assembler"]
    Transformer["transformer<br/>Binary transformation pipeline"]
    
    Launcher -->|"fileviewer"| FileViewer
    Launcher -->|"bindump"| BinDump
    Launcher -->|"repl"| REPL
    Launcher -->|"assembler"| Assembler
    Launcher -->|"transformer"| Transformer
```

**Tool Purposes:**

| Tool | Purpose | Documentation |
|------|---------|---------------|
| **fileviewer** | Display headers, sections, symbols, relocations from ELF/PE/Mach-O files | [FileViewer](#5.1) |
| **bindump** | Disassemble binaries to assembly or LowUIR format | [BinDump](#5.2) |
| **transformer** | Apply composable actions (slice, winnowing, jaccard, dbscan) for binary analysis | [Transformer](#5.3) |
| **repl** | Interactive Read-Eval-Print Loop for evaluating LowUIR statements | [REPL](#5.4) |
| **assembler** | Compile LowUIR statements or assembly to machine code | [Assembler](#5.5) |

Sources: [README.md:50-59](), [B2R2.sln:113-128]()

### Quick Tool Examples

**Viewing Binary Information:**
```bash
b2r2 fileviewer /bin/ls --header --sections
```

**Disassembling with Address Range:**
```bash
b2r2 bindump /bin/ls --start-addr 0x1000 --end-addr 0x2000
```

**Interactive LowUIR Evaluation:**
```bash
b2r2 repl --isa x86-64
```

Sources: [src/RearEnd/FileViewer/B2R2.RearEnd.FileViewer.fsproj](), [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj](), [src/RearEnd/Repl/Program.fs:34-96]()

## LowUIR Parser and REPL Usage

B2R2 includes a parser for LowUIR statements, useful for testing and interactive analysis:

### Using the LowUIR Parser API

```fsharp
open B2R2
open B2R2.BinIR.LowUIR

let isa = ISA "x86-64"
let regFactory = /* obtain from BinHandle */
let parser = Parser(isa, regFactory, regFactory)

// Parse LowUIR statements
match parser.Parse "RAX := 0x42:I64" with
| Ok stmts -> 
    stmts |> Array.iter (PrettyPrinter.ToString >> printfn "%s")
| Error err -> 
    printfn "Parse error: %s" err
```

### Interactive REPL Mode

The REPL tool provides two parser modes:

1. **Binary Parser Mode**: Assembles machine instructions and lifts to LowUIR
2. **LowUIR Parser Mode**: Directly evaluates LowUIR statements

```bash
# Start REPL in x86-64 mode
b2r2 repl --isa x86-64

# Commands:
# - switch-parser: Toggle between binary and LowUIR modes
# - show: Display register state
# - exit/quit: Exit REPL
```

**Example REPL Session:**
```
B2R2> mov rax, 42
# Shows lifted LowUIR and register changes

B2R2> switch-parser
# Now in LowUIR mode

B2R2> RAX := RAX + 0x10:I64
# Directly evaluates LowUIR

B2R2> show
# Display all register values
```

Sources: [src/BinIR/LowUIR/Parser.fs:35-402](), [src/RearEnd/Repl/Program.fs:34-96](), [src/RearEnd/Assembler/Program.fs:47-66]()

## Assembler Tool Usage

The assembler tool supports two modes for converting higher-level representations to machine code:

```mermaid
graph LR
    Input["Input"]
    GeneralMode["General Mode<br/>(Machine Assembly)"]
    LowUIRMode["LowUIR Mode<br/>(IR Statements)"]
    Output["Machine Code"]
    
    Input -->|"mov rax, 42"| GeneralMode
    Input -->|"RAX := 0x2a:I64"| LowUIRMode
    GeneralMode --> Output
    LowUIRMode --> Output
```

**General Mode Example:**
```bash
# Assemble x86-64 instructions from stdin
b2r2 assembler --isa x86-64

> mov rax, 42;;
00000000: 48C7C02A000000       mov rax, 0x2a

> add rbx, rcx;;
00000007: 4801CB               add rbx, rcx
```

**LowUIR Mode Example:**
```bash
# Assemble LowUIR statements
b2r2 assembler --isa x86-64 --lowuir

> RAX := 0x42:I64;;
# Outputs equivalent machine code
```

Sources: [src/RearEnd/Assembler/Program.fs:47-114]()

## Supported Binary Formats

B2R2 provides comprehensive support for multiple binary formats:

| Format | Supported Features |
|--------|-------------------|
| **ELF** | Headers, sections, symbols, relocations, DWARF info, exception frames |
| **PE** | Headers, sections, imports, exports, resources, delayed imports |
| **Mach-O** | Headers, segments, sections, symbols, fat binaries |
| **WebAssembly** | Module structure, sections, function signatures |

All formats are accessed uniformly through `BinHandle`:

```fsharp
// Automatic format detection
let hdl1 = BinHandle("/path/to/elf_binary")
let hdl2 = BinHandle("/path/to/pe_binary.exe")
let hdl3 = BinHandle("/path/to/macho_binary")

// All expose the same interface
hdl1.File.EntryPoint
hdl2.File.GetSymbols()
hdl3.File.GetSections()
```

Sources: [README.md:53-54]()

## Error Handling Patterns

B2R2 APIs use F# `Result` types for operations that can fail:

```fsharp
// Parser returns Result<Stmt[], string>
match parser.Parse "RAX := invalid" with
| Ok stmts -> processStatements stmts
| Error errMsg -> printfn "Error: %s" errMsg

// Assembler returns Result<byte[] list, string>
match assembler.Lower "mov rax, rbx" with
| Ok binaries -> binaries |> List.iter processBytes
| Error errMsg -> printfn "Assembly failed: %s" errMsg
```

Sources: [src/RearEnd/Assembler/Program.fs:43-46](), [src/BinIR/LowUIR/Parser.fs:376-402]()

## Type System Quick Reference

Key types for getting started:

```mermaid
graph TB
    ISA["ISA<br/>Architecture + Endian + WordSize"]
    Addr["Addr<br/>uint64"]
    BitVector["BitVector<br/>Arbitrary-precision value"]
    RegType["RegType<br/>Type annotation (8/16/32/64/128/256 bits)"]
    
    Expr["Expr<br/>LowUIR expression"]
    Stmt["Stmt<br/>LowUIR statement"]
    Instruction["Instruction<br/>Parsed machine instruction"]
    
    ISA --> Instruction
    Addr --> Instruction
    Instruction -->|"lifts to"| Stmt
    Stmt -->|"contains"| Expr
    Expr -->|"operates on"| BitVector
    BitVector -->|"has"| RegType
```

- **`ISA`**: Instruction Set Architecture specification
- **`Addr`**: Memory address (alias for `uint64`)
- **`BitVector`**: Arbitrary-precision integer value (optimized for ≤64 bits)
- **`RegType`**: Type annotation for register width (8, 16, 32, 64, 128, 256 bits)
- **`Expr`**: LowUIR expression (operands, operations)
- **`Stmt`**: LowUIR statement (assignments, jumps, side effects)
- **`Instruction`**: Parsed machine instruction with disassembly capability

Sources: [src/Core/ISA.fs:27-42](), [README.md:254-271]()

## Next Steps

After completing this quick start guide:

- **For Binary Format Details**: See [Binary File Formats](#3.1) for ELF, PE, Mach-O, WASM specifics
- **For Architecture Support**: See [Intel Architecture Support](#3.2) and [Other Architecture Support](#3.3)
- **For CFG Recovery**: See [CFG Recovery System](#4.1) for control flow analysis
- **For Analysis**: See [DataFlow Analysis Framework](#4.3) for constant propagation and SSA
- **For Tool Usage**: See [Rear-End: Tools and Utilities](#5) for detailed tool documentation
- **For Contributing**: See [Development and Contributing](#6) for build instructions and testing

Sources: [README.md:1-321](), [CHANGELOG.md:1-226]()

---

# Page: Core Foundation

# Core Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/BinOpType.fs](src/BinIR/BinOpType.fs)
- [src/BinIR/CastKind.fs](src/BinIR/CastKind.fs)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/BinIR/RelOpType.fs](src/BinIR/RelOpType.fs)
- [src/BinIR/UnOpType.fs](src/BinIR/UnOpType.fs)
- [src/Core/BitVector.fs](src/Core/BitVector.fs)
- [src/Core/Endian.fs](src/Core/Endian.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/Core/RegisterID.fs](src/Core/RegisterID.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



## Purpose and Scope

The Core Foundation provides the fundamental types and abstractions upon which all B2R2 analysis components are built. This includes value representation through `BitVector`, operation type definitions, ISA specifications, and the BinIR intermediate representation (IR) structure. These types form the foundation layer shown in Diagram 1 of the [Architecture Overview](#1.1).

For details on how these types are used in binary parsing and instruction lifting, see [Front-End: Binary Parsing and Lifting](#3). For analysis components that consume these types, see [Middle-End: Analysis Components](#4).

## Type System Overview

The Core Foundation consists of several interconnected type systems that work together to represent binary code abstractly:

```mermaid
graph TB
    subgraph "Value Representation"
        BV["BitVector<br/>src/Core/BitVector.fs"]
        IBV["IBV interface<br/>Private abstraction"]
        BVSmall["BitVectorSmall<br/>≤64 bits: uint64"]
        BVBig["BitVectorBig<br/>>64 bits: bigint"]
        
        BV --> IBV
        IBV --> BVSmall
        IBV --> BVBig
    end
    
    subgraph "Operation Types"
        BinOp["BinOpType<br/>src/BinIR/BinOpType.fs"]
        UnOp["UnOpType<br/>src/BinIR/UnOpType.fs"]
        RelOp["RelOpType<br/>src/BinIR/RelOpType.fs"]
        Cast["CastKind<br/>src/BinIR/CastKind.fs"]
    end
    
    subgraph "Architecture Specification"
        ISA["ISA<br/>src/Core/ISA.fs"]
        Arch["Architecture enum"]
        Endian["Endian<br/>src/Core/Endian.fs"]
        WordSize["WordSize"]
        RegID["RegisterID<br/>src/Core/RegisterID.fs"]
        
        ISA --> Arch
        ISA --> Endian
        ISA --> WordSize
    end
    
    subgraph "BinIR AST"
        Expr["LowUIR.Expr<br/>src/BinIR/LowUIR/Expr.fs"]
        Stmt["LowUIR.Stmt<br/>src/BinIR/LowUIR/Stmt.fs"]
        SSAExpr["SSA.Expr<br/>src/BinIR/SSA/Expr.fs"]
        SSAStmt["SSA.Stmt<br/>src/BinIR/SSA/Stmt.fs"]
        
        Stmt --> Expr
        SSAStmt --> SSAExpr
    end
    
    BV -.->|"values"| Expr
    RegID -.->|"register refs"| Expr
    BinOp -.->|"operations"| Expr
    UnOp -.->|"operations"| Expr
    RelOp -.->|"operations"| Expr
    Cast -.->|"operations"| Expr
    Endian -.->|"memory ops"| Stmt
    Expr -.->|"transforms to"| SSAExpr
```

**Sources:** [src/Core/BitVector.fs:1-1500](), [src/Core/ISA.fs:1-434](), [src/BinIR/B2R2.BinIR.fsproj:1-47](), [src/Core/RegisterID.fs:1-47]()

## BitVector: Arbitrary-Precision Value Representation

The `BitVector` type provides arbitrary-precision arithmetic with optimized paths for common bit widths. It uses a **two-tier internal representation** to balance performance and flexibility.

### Internal Structure

```mermaid
graph LR
    subgraph "Public Interface"
        BitVector["BitVector<br/>Public type"]
    end
    
    subgraph "Private Implementation"
        IBV["IBV interface<br/>Common operations"]
        
        SmallImpl["BitVectorSmall<br/>len: RegType<br/>n: uint64<br/>(≤64 bits)"]
        
        BigImpl["BitVectorBig<br/>len: RegType<br/>n: bigint<br/>(>64 bits)"]
    end
    
    subgraph "Operations"
        Arith["Arithmetic<br/>Add, Sub, Mul, Div, Mod"]
        Bitwise["Bitwise<br/>And, Or, Xor, Not"]
        Shift["Shifts<br/>Shl, Shr, Sar"]
        Float["Floating Point<br/>FAdd, FSub, FMul, FDiv"]
        Compare["Comparison<br/>Eq, Lt, Gt, SGt, etc."]
        Convert["Conversions<br/>Cast, SExt, ZExt, Extract"]
    end
    
    BitVector --> IBV
    IBV --> SmallImpl
    IBV --> BigImpl
    
    SmallImpl --> Arith
    SmallImpl --> Bitwise
    SmallImpl --> Shift
    SmallImpl --> Float
    SmallImpl --> Compare
    SmallImpl --> Convert
    
    BigImpl --> Arith
    BigImpl --> Bitwise
    BigImpl --> Shift
    BigImpl --> Compare
    BigImpl --> Convert
```

**Sources:** [src/Core/BitVector.fs:75-281](), [src/Core/BitVector.fs:285-868](), [src/Core/BitVector.fs:872-1074]()

### Key Design Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Small Values** | `BitVectorSmall` using `uint64` | Fast operations for ≤64-bit values (common case) |
| **Big Values** | `BitVectorBig` using `bigint` | Support for arbitrary precision (e.g., EVM's 256-bit words) |
| **Adaptation** | `adaptSmall`, `adaptBig` functions | Ensure values fit within their declared bit width |
| **Sign Handling** | `isSmallPositive`, `isBigPositive` | Support signed operations via two's complement |
| **Type Safety** | `RegType` unit of measure | Prevent mixing values of different bit widths |

**Sources:** [src/Core/BitVector.fs:38-50](), [src/Core/BitVector.fs:285-305](), [src/Core/BitVector.fs:872-895]()

### Operation Categories

The `IBV` interface defines over 50 operations across multiple categories:

**Arithmetic Operations** ([src/Core/BitVector.fs:91-125]()):
- Basic: `Add`, `Sub`, `Mul`, `Div`, `Mod`
- Signed variants: `SDiv`, `SMod`
- Both operate on matching `RegType` lengths

**Bitwise Operations** ([src/Core/BitVector.fs:127-144]()):
- `And`, `Or`, `Xor`, `Not`
- Available with both `uint64` and `IBV` overloads

**Shift Operations** ([src/Core/BitVector.fs:145-152]()):
- `Shl` (logical left)
- `Shr` (logical right)
- `Sar` (arithmetic right with sign extension)

**Floating-Point Operations** ([src/Core/BitVector.fs:209-270]()):
- Arithmetic: `FAdd`, `FSub`, `FMul`, `FDiv`
- Transcendental: `FSqrt`, `FSin`, `FCos`, `FTan`, `FATan`, `FLog`, `FPow`
- Comparisons: `FGt`, `FGe`, `FLt`, `FLe`
- Conversions: `FCast`, `Itof`, `FtoiTrunc`, `FtoiRound`, `FtoiFloor`, `FtoiCeil`

**Type Conversions** ([src/Core/BitVector.fs:160-174]()):
- `Cast` - change bit width (truncate or zero-extend)
- `Extract` - extract sub-range of bits
- `Concat` - concatenate two values
- `SExt` - sign-extend to larger width
- `ZExt` - zero-extend to larger width

**Sources:** [src/Core/BitVector.fs:74-281]()

### Example: Sign-Extended Arithmetic Right Shift

The `Sar` operation demonstrates the complexity handled internally:

```mermaid
graph TD
    Input["Sar operation<br/>v1 >>> v2"]
    CheckSize["Check v2 ≥ 64?"]
    CheckSign["Check sign bit<br/>isSmallPositive?"]
    FullMask["Return all 1s<br/>(negative → -1)"]
    LogicalShift["Perform v1 >>> v2"]
    AddPad["Calculate sign pad<br/>Fill upper bits with 1s"]
    Result["Apply pad<br/>res ||| pad"]
    
    Input --> CheckSize
    CheckSize -->|"Yes"| FullMask
    CheckSize -->|"No"| LogicalShift
    LogicalShift --> CheckSign
    CheckSign -->|"Positive"| Result
    CheckSign -->|"Negative"| AddPad
    AddPad --> Result
```

**Sources:** [src/Core/BitVector.fs:429-447](), [src/Core/BitVector.fs:1002-1014]()

### Floating-Point Encoding

B2R2 supports three floating-point formats through specialized encoding/decoding:

| Format | Bit Width | Encoding Function | Notes |
|--------|-----------|-------------------|-------|
| **Float32** | 32 bits | `toFloat32` | IEEE 754 single precision |
| **Float64** | 64 bits | `toFloat64` | IEEE 754 double precision |
| **Float80** | 80 bits | `toBigFloat`, `encodeBigFloat` | x87 extended precision |

The 80-bit format requires special handling to convert to/from 64-bit representation:

**Sources:** [src/Core/BitVector.fs:52-72](), [src/Core/BitVector.fs:684-717]()

## Operation Type Enumerations

B2R2 defines four operation type enumerations that categorize all operations available in the IR. Each includes bidirectional string conversion for parsing and pretty-printing.

### BinOpType: Binary Operations

```mermaid
graph LR
    subgraph "Integer Arithmetic"
        ADD["ADD +"]
        SUB["SUB -"]
        MUL["MUL *"]
        DIV["DIV /"]
        SDIV["SDIV ?/"]
        MOD["MOD %"]
        SMOD["SMOD ?%"]
    end
    
    subgraph "Bitwise"
        AND["AND &"]
        OR["OR |"]
        XOR["XOR ^"]
    end
    
    subgraph "Shifts"
        SHL["SHL <<"]
        SHR["SHR >>"]
        SAR["SAR ?>>"]
    end
    
    subgraph "Floating Point"
        FADD["FADD +."]
        FSUB["FSUB -."]
        FMUL["FMUL *."]
        FDIV["FDIV /."]
        FPOW["FPOW ^^"]
        FLOG["FLOG lg"]
    end
    
    subgraph "Special"
        CONCAT["CONCAT ++"]
        APP["APP @"]
    end
```

**Complete Operator List** ([src/BinIR/BinOpType.fs:28-71]()):
- **Arithmetic**: `ADD`, `SUB`, `MUL`, `DIV`, `SDIV`, `MOD`, `SMOD`
- **Bitwise**: `AND`, `OR`, `XOR`
- **Shifts**: `SHL`, `SHR`, `SAR`
- **Structural**: `CONCAT` (concatenate), `APP` (function application)
- **Floating-Point**: `FADD`, `FSUB`, `FMUL`, `FDIV`, `FPOW`, `FLOG`

Each operator has string representations defined in [src/BinIR/BinOpType.fs:77-120]() for pretty-printing (e.g., `"+"` for `ADD`, `"?/"` for `SDIV`).

**Sources:** [src/BinIR/BinOpType.fs:1-121]()

### UnOpType: Unary Operations

```mermaid
graph TD
    UnOpType["UnOpType enum"]
    
    NEG["NEG<br/>Two's complement<br/>Symbol: -"]
    NOT["NOT<br/>One's complement<br/>Symbol: ~"]
    FSQRT["FSQRT<br/>Square root<br/>Symbol: sqrt"]
    FSIN["FSIN<br/>Sine<br/>Symbol: sin"]
    FCOS["FCOS<br/>Cosine<br/>Symbol: cos"]
    FTAN["FTAN<br/>Tangent<br/>Symbol: tan"]
    FATAN["FATAN<br/>Arc tangent<br/>Symbol: atan"]
    
    UnOpType --> NEG
    UnOpType --> NOT
    UnOpType --> FSQRT
    UnOpType --> FSIN
    UnOpType --> FCOS
    UnOpType --> FTAN
    UnOpType --> FATAN
```

**Sources:** [src/BinIR/UnOpType.fs:28-76]()

### RelOpType: Relational Operations

The relational operators return 1-bit `BitVector` values (`Value.T` for true, `Value.F` for false):

| Category | Operators | String Syntax |
|----------|-----------|---------------|
| **Equality** | `EQ`, `NEQ` | `=`, `!=` |
| **Unsigned** | `GT`, `GE`, `LT`, `LE` | `>`, `>=`, `<`, `<=` |
| **Signed** | `SGT`, `SGE`, `SLT`, `SLE` | `?>`, `?>=`, `?<`, `?<=` |
| **Floating** | `FEQ`, `FNEQ`, `FGT`, `FGE`, `FLT`, `FLE` | `=.`, `!=.`, `>.`, `>=.`, `<.`, `<=.` |

**Sources:** [src/BinIR/RelOpType.fs:28-112]()

### CastKind: Type Conversion Operations

`CastKind` defines conversion operations between different type representations:

```mermaid
graph TB
    subgraph "Integer Extensions"
        SignExt["SignExt<br/>Sign-extend"]
        ZeroExt["ZeroExt<br/>Zero-extend"]
    end
    
    subgraph "Int ↔ Float"
        SIntToFloat["SIntToFloat<br/>Signed int to float"]
        UIntToFloat["UIntToFloat<br/>Unsigned int to float"]
        FtoIRound["FtoIRound<br/>Round to nearest"]
        FtoICeil["FtoICeil<br/>Round toward +∞"]
        FtoIFloor["FtoIFloor<br/>Round toward -∞"]
        FtoITrunc["FtoITrunc<br/>Truncate toward 0"]
    end
    
    subgraph "Float ↔ Float"
        FloatCast["FloatCast<br/>Change precision"]
        FtoFRound["FtoFRound<br/>Round to nearest"]
        FtoFCeil["FtoFCeil<br/>Round toward +∞"]
        FtoFFloor["FtoFFloor<br/>Round toward -∞"]
        FtoFTrunc["FtoFTrunc<br/>Truncate toward 0"]
    end
```

**Overflow Behavior**: When a float is too large to represent as an integer, float-to-integer conversions return `MIN_INT` (e.g., `0x80000000` for 32-bit, `0x8000000000000000` for 64-bit).

**Sources:** [src/BinIR/CastKind.fs:30-117]()

## ISA Type System

The `ISA` class encapsulates all properties that define an instruction set architecture, providing a unified way to specify target platforms throughout B2R2.

### ISA Construction

```mermaid
graph TB
    subgraph "Construction Methods"
        Default["new ISA(arch)<br/>Default endian + word size"]
        WithEndian["new ISA(arch, endian)<br/>Default word size"]
        WithWordSize["new ISA(arch, wordSize)<br/>Default endian"]
        Full["new ISA(arch, endian, wordSize)"]
        WithFlags["new ISA(arch, endian, wordSize, flags)<br/>For CIL/Python"]
        FromString["new ISA(isaName: string)<br/>Parse from string"]
        FromCIL["new ISA(cilKind: CILKind)"]
        FromPython["new ISA(pythonVer: PythonVersion)"]
    end
    
    subgraph "Architecture Examples"
        X86["x86: Intel, Little, 32-bit"]
        X64["x86-64: Intel, Little, 64-bit"]
        ARM32["ARMv7: ARMv7, Little, 32-bit"]
        ARM64["ARMv8: ARMv8, Little, 64-bit"]
        MIPS32["MIPS32: MIPS, Big, 32-bit"]
        EVM["EVM: EVM, Big, 256-bit"]
    end
    
    Default --> X86
    Default --> ARM64
    Default --> MIPS32
    Default --> EVM
    Full --> X64
    Full --> ARM32
```

**Sources:** [src/Core/ISA.fs:28-234]()

### ISA Components

The `ISA` type ([src/Core/ISA.fs:28-42]()) consists of four fields:

| Field | Type | Description |
|-------|------|-------------|
| `Arch` | `Architecture` | CPU architecture enum (Intel, ARMv7, ARMv8, MIPS, etc.) |
| `Endian` | `Endian` | Byte order: `Little` or `Big` |
| `WordSize` | `WordSize` | Native word size: 8, 16, 32, 64, 128, or 256 bits |
| `Flags` | `int` | Architecture-specific flags (used for `CILKind` and `PythonVersion`) |

### Architecture-Specific Flags

Two architectures use the `Flags` field for variant specification:

**CILKind** ([src/Core/ISA.fs:283-290]()):
```
CILOnly  = 0  // Pure CIL bytecode
CILx86   = 1  // CIL with x86 native interop
CILx64   = 2  // CIL with x64 native interop
```

**PythonVersion** ([src/Core/ISA.fs:292-309]()):
```
Python308 = 308   // Python 3.8
Python309 = 309   // Python 3.9
...
Python315 = 315   // Python 3.15
```

**Sources:** [src/Core/ISA.fs:149-155](), [src/Core/ISA.fs:283-309]()

### Active Patterns for Architecture Matching

B2R2 provides active patterns for convenient ISA matching in pattern-matching expressions:

```mermaid
graph LR
    subgraph "Intel Patterns"
        X86_P["|X86|_|<br/>32-bit Intel"]
        X64_P["|X64|_|<br/>64-bit Intel"]
        Intel_P["|Intel|_|<br/>Any Intel"]
    end
    
    subgraph "ARM Patterns"
        ARMv7_P["|ARMv7|_|<br/>ARMv7"]
        ARM32_P["|ARM32|_|<br/>ARMv7 or ARMv8-32"]
        AArch64_P["|AArch64|_|<br/>ARMv8-64"]
    end
    
    subgraph "Other Patterns"
        MIPS_P["|MIPS|_|<br/>Any MIPS"]
        MIPS32_P["|MIPS32|_|<br/>32-bit MIPS"]
        MIPS64_P["|MIPS64|_|<br/>64-bit MIPS"]
        EVM_P["|EVM|_|<br/>Ethereum VM"]
        Others["More patterns:<br/>PPC32, RISCV64, SPARC<br/>S390, SH4, PARISC, etc."]
    end
```

These patterns check both `isa.Arch` and `isa.WordSize` as needed. Example usage:

```fsharp
match isa with
| X86 -> (* handle 32-bit x86 *)
| X64 -> (* handle 64-bit x86 *)
| ARM32 -> (* handle any 32-bit ARM *)
| _ -> (* other architectures *)
```

**Sources:** [src/Core/ISA.fs:312-434]()

### String Parsing and Serialization

The ISA type supports string-based construction and serialization for user-facing interfaces:

**String Constructors** accept various common architecture names:
- `"x86"`, `"i386"` → Intel 32-bit
- `"x64"`, `"x86-64"`, `"amd64"` → Intel 64-bit
- `"armv7"`, `"armel"`, `"armhf"` → ARMv7
- `"aarch64"`, `"armv8a64"` → ARMv8 64-bit
- `"mips32le"`, `"mips64be"` → MIPS variants
- `"evm"` → Ethereum VM

**ToString Method** produces canonical names matching the above.

**Sources:** [src/Core/ISA.fs:157-234](), [src/Core/ISA.fs:236-281]()

## RegisterID: Platform-Independent Register Identification

The `RegisterID` type provides a platform-independent way to identify registers across architectures using F#'s **units of measure** feature.

### Design Pattern

```mermaid
graph TB
    subgraph "Type Definition"
        Measure["[<Measure>] type T<br/>Private unit type"]
        Create["RegisterID.create: int → int<T>"]
        Type["type RegisterID = int<RegisterID.T>"]
        
        Measure --> Create
        Create --> Type
    end
    
    subgraph "Usage"
        Factory["Architecture-specific<br/>register factories"]
        Expr["LowUIR.Expr.Var<br/>Contains RegisterID"]
        SSAVar["SSA.Variable.RegVar<br/>Contains RegisterID"]
        
        Factory -->|"Creates"| Type
        Type --> Expr
        Type --> SSAVar
    end
```

**Key Properties**:
- **Type Safety**: Cannot accidentally use raw integers as RegisterIDs
- **Zero-Cost**: Unit of measure erased at runtime (no performance overhead)
- **Platform Independence**: Each architecture assigns its own ID space

**Sources:** [src/Core/RegisterID.fs:1-47]()

## BinIR AST Structure

The BinIR (Binary Intermediate Representation) defines abstract syntax trees for both **LowUIR** (Low-level Unified Intermediate Representation) and **SSA** (Static Single Assignment) forms. These ASTs represent machine instructions abstractly, enabling architecture-independent analysis.

### Two-Level IR Hierarchy

```mermaid
graph TB
    subgraph "Source Representation"
        MachineCode["Machine Instructions<br/>Architecture-specific"]
    end
    
    subgraph "LowUIR Layer"
        LExpr["LowUIR.Expr<br/>Expressions"]
        LStmt["LowUIR.Stmt<br/>Statements"]
        LLabel["Label<br/>Jump targets"]
        
        LStmt --> LExpr
        LStmt --> LLabel
    end
    
    subgraph "SSA Layer"
        SSAExpr["SSA.Expr<br/>Expressions"]
        SSAStmt["SSA.Stmt<br/>Statements"]
        SSAVar["SSA.Variable<br/>RegVar, TempVar,<br/>StackVar, MemVar"]
        
        SSAStmt --> SSAExpr
        SSAExpr --> SSAVar
    end
    
    MachineCode -->|"Lifting"| LStmt
    LStmt -->|"SSA Transform"| SSAStmt
```

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:11-33]()

### LowUIR Expression Types

The `LowUIR.Expr` type ([src/BinIR/LowUIR/Expr.fs]()) represents values and computations:

| Expression | Purpose | Example Syntax |
|------------|---------|----------------|
| **Num** | Constant value | `0x42:I64` |
| **Var** | Register reference | `RAX` |
| **TempVar** | Temporary storage | `T_1:I32` |
| **UnOp** | Unary operation | `-RAX`, `~EAX` |
| **BinOp** | Binary operation | `RAX + 0x10:I64` |
| **RelOp** | Comparison | `RAX > RBX` |
| **Load** | Memory read | `[RAX]:I64` |
| **Store** | Memory write | `[RAX] := RBX` |
| **Ite** | Conditional | `CF ? RAX : RBX` |
| **Cast** | Type conversion | `zext:I64(EAX)` |
| **Extract** | Bit extraction | `RAX[31:0]` |
| **Undefined** | Undefined value | `?? (comment)` |

Each expression carries a `RegType` indicating its bit width.

**Sources:** [src/BinIR/LowUIR/Expr.fs](), [src/BinIR/LowUIR/Parser.fs:101-244]()

### LowUIR Statement Types

The `LowUIR.Stmt` type ([src/BinIR/LowUIR/Stmt.fs]()) represents side effects and control flow:

| Statement | Purpose | Example |
|-----------|---------|---------|
| **Put** | Assignment | `RAX := RAX + 0x1:I64` |
| **Store** | Memory write | `[RAX] := RBX` |
| **Jmp** | Unconditional jump | `jmp label_1` |
| **CJmp** | Conditional jump | `if ZF = 0x1:I1 then jmp t else jmp f` |
| **InterJmp** | Indirect jump | `ijmp RAX` |
| **InterCJmp** | Indirect conditional | `if ... then ijmp ... else ijmp ...` |
| **ISMark** | Instruction start | `(addr) {` |
| **IEMark** | Instruction end | `} // len` |
| **LMark** | Label definition | `:label_1` |
| **SideEffect** | Side effects | `!! syscall`, `!! breakpoint` |

**Sources:** [src/BinIR/LowUIR/Stmt.fs]()

### SSA Variable Types

SSA form introduces explicit variable kinds to distinguish different storage locations:

```mermaid
graph TB
    SSAVariable["SSA.Variable"]
    
    RegVar["RegVar<br/>Physical registers<br/>e.g., RAX, RBX"]
    TempVar["TempVar<br/>Compiler temporaries<br/>e.g., T_1, T_2"]
    StackVar["StackVar<br/>Stack-promoted locals<br/>e.g., Stack_8"]
    MemVar["MemVar<br/>Memory locations<br/>e.g., Mem_1"]
    
    SSAVariable --> RegVar
    SSAVariable --> TempVar
    SSAVariable --> StackVar
    SSAVariable --> MemVar
```

Each variable type serves a distinct purpose in SSA-level analysis. For details on SSA transformation and these variable types, see [SSA Transformation](#4.3.2).

**Sources:** [src/BinIR/SSA/Variable.fs]()

### Parser Integration

B2R2 provides a `LowUIR.Parser` class for parsing textual LowUIR syntax, used by tools like the [REPL](#5.4) and [Assembler](#5.5):

```mermaid
graph LR
    Input["Text Input<br/>'RAX := RAX + 0x1:I64'"]
    Parser["LowUIR.Parser<br/>FParsec-based"]
    AST["Stmt array"]
    
    RegNameAccessor["IRegisterNameAccessor<br/>Architecture-specific names"]
    RegVarAccessor["IRegisterVarAccessor<br/>Creates Var expressions"]
    ISA["ISA<br/>Determines endianness"]
    
    RegNameAccessor --> Parser
    RegVarAccessor --> Parser
    ISA --> Parser
    
    Input --> Parser
    Parser --> AST
```

The parser constructor ([src/BinIR/LowUIR/Parser.fs:38-40]()) requires:
- `ISA` - determines endianness for load/store operations
- `IRegisterNameAccessor` - provides valid register names for the architecture
- `IRegisterVarAccessor` - creates `Var` expressions with correct `RegisterID`s

**Sources:** [src/BinIR/LowUIR/Parser.fs:35-402](), [src/RearEnd/Assembler/Program.fs:59-65](), [src/RearEnd/Repl/Program.fs:52-57]()

## Type Relationships and Data Flow

The following diagram shows how Core Foundation types flow through B2R2's analysis pipeline:

```mermaid
graph TB
    subgraph "Input Layer"
        Binary["Binary File<br/>Raw bytes"]
    end
    
    subgraph "Front-End Processing"
        BinHandle["BinHandle<br/>Uses ISA"]
        Parser["InstructionParser<br/>Uses ISA"]
        Lifter["InstructionLifter<br/>Uses ISA, RegisterID"]
    end
    
    subgraph "IR Generation"
        LiftedIns["Array<Stmt><br/>Uses all operation types"]
        BBL["BasicBlock<br/>Contains Stmt arrays"]
    end
    
    subgraph "Analysis"
        CFG["ControlFlowGraph<br/>Graph of BasicBlocks"]
        DataFlow["DataFlow Analysis<br/>Propagates BitVectors"]
        SSATransform["SSA Transform<br/>Creates SSA.Variable"]
    end
    
    subgraph "Core Types Used Throughout"
        ISA_Core["ISA"]
        BV_Core["BitVector"]
        RegID_Core["RegisterID"]
        Ops_Core["Operation Types"]
    end
    
    Binary --> BinHandle
    BinHandle --> Parser
    Parser --> Lifter
    Lifter --> LiftedIns
    LiftedIns --> BBL
    BBL --> CFG
    CFG --> DataFlow
    CFG --> SSATransform
    
    ISA_Core -.-> BinHandle
    ISA_Core -.-> Parser
    ISA_Core -.-> Lifter
    
    BV_Core -.-> LiftedIns
    BV_Core -.-> DataFlow
    
    RegID_Core -.-> Lifter
    RegID_Core -.-> LiftedIns
    
    Ops_Core -.-> LiftedIns
```

**Sources:** [src/Core/BitVector.fs:1-1500](), [src/Core/ISA.fs:1-434](), [src/BinIR/B2R2.BinIR.fsproj:1-47]()

## Key Interfaces and Extension Points

B2R2's Core Foundation defines several interfaces for architecture-specific customization:

| Interface | Location | Purpose |
|-----------|----------|---------|
| **IRegisterNameAccessor** | BinIR | Provides register name strings for an architecture |
| **IRegisterVarAccessor** | BinIR | Creates `Var` expressions with correct `RegisterID`s |
| **IInstructionParsable** | FrontEnd | Parses bytes into instructions |
| **IRegisterFactory** | FrontEnd | Creates and manages register-related types |

These interfaces enable architecture-specific implementations while maintaining a uniform API. For example, the Intel, ARM, and MIPS front-ends each implement these interfaces differently but expose the same operations to analysis components.

**Sources:** [src/BinIR/LowUIR/IRegisterVarAccessor.fs](), [src/BinIR/LowUIR/Parser.fs:33-40]()

## Summary

The Core Foundation provides:

1. **BitVector** - Efficient arbitrary-precision arithmetic with small/big value optimization
2. **Operation Types** - Four enumerations (BinOpType, UnOpType, RelOpType, CastKind) defining all IR operations
3. **ISA** - Unified architecture specification with active patterns for matching
4. **RegisterID** - Type-safe, zero-cost register identification
5. **BinIR AST** - Two-level IR (LowUIR and SSA) for representing instructions abstractly

These components form the bedrock upon which all B2R2 analysis is built. For information on:
- How these types are populated from binary files, see [Binary File Formats](#3.1)
- How instructions are lifted to BinIR, see [Instruction Lifting Process](#3.4)  
- How BinIR is analyzed and transformed, see [Middle-End: Analysis Components](#4)
- How BinIR is used in tools, see [Rear-End: Tools and Utilities](#5)

---

# Page: BitVector and Value Representation

# BitVector and Value Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BinIR/BinOpType.fs](src/BinIR/BinOpType.fs)
- [src/BinIR/CastKind.fs](src/BinIR/CastKind.fs)
- [src/BinIR/RelOpType.fs](src/BinIR/RelOpType.fs)
- [src/BinIR/UnOpType.fs](src/BinIR/UnOpType.fs)
- [src/Core/BitVector.fs](src/Core/BitVector.fs)
- [src/Core/Endian.fs](src/Core/Endian.fs)
- [src/Core/RegisterID.fs](src/Core/RegisterID.fs)

</details>



## Purpose and Scope

This page documents B2R2's `BitVector` type system, which provides arbitrary-precision arithmetic and bitwise operations for binary analysis. BitVector is the fundamental value representation used throughout B2R2's intermediate representation (BinIR) and serves as the foundation for all expression evaluation and dataflow analysis.

For information about how BitVector integrates with BinIR expressions and statements, see [BinIR: Intermediate Representation](#2.4). For details on specific operation types that map to BitVector operations, see [Operation Types](#2.2).

**Sources:** [src/Core/BitVector.fs:1-1300]()

---

## Overview

The BitVector type represents fixed-width binary values of arbitrary bit length with two distinct implementation paths for optimal performance:

| Implementation | Bit Length | Internal Storage | Use Case |
|---------------|------------|------------------|----------|
| `BitVectorSmall` | ≤ 64 bits | `uint64` | Fast path for most operations (8/16/32/64-bit values) |
| `BitVectorBig` | > 64 bits | `bigint` | Arbitrary precision (80-bit floats, 128/256-bit values) |

Both implementations share a common `IBV` interface, allowing transparent switching between representations based on value size. Operations automatically adapt results to the correct bit length using masking functions.

**Sources:** [src/Core/BitVector.fs:285-293, 872-876]()

---

## Type System Architecture

```mermaid
graph TB
    subgraph "Public API"
        Value["BitVector<br/>(discriminated union)"]
    end
    
    subgraph "Private Implementation"
        IBV["IBV Interface<br/>75+ operations"]
        Small["BitVectorSmall<br/>n: uint64<br/>len: RegType"]
        Big["BitVectorBig<br/>n: bigint<br/>len: RegType"]
        
        IBV --> Small
        IBV --> Big
    end
    
    subgraph "Helper Functions"
        adaptSmall["adaptSmall<br/>Mask to bit length"]
        adaptBig["adaptBig<br/>Mask to bit length"]
        isSmallPositive["isSmallPositive<br/>Check MSB = 0"]
        isBigPositive["isBigPositive<br/>Check MSB = 0"]
    end
    
    Value --> Small
    Value --> Big
    
    Small --> adaptSmall
    Small --> isSmallPositive
    Big --> adaptBig
    Big --> isBigPositive
    
    subgraph "Type Parameters"
        RegType["RegType<br/>1rt, 8rt, 16rt, 32rt, 64rt,<br/>80rt, 128rt, 256rt"]
    end
    
    Small --> RegType
    Big --> RegType
```

**Diagram: BitVector Type Hierarchy and Helper Functions**

The private `IBV` interface defines the contract that both `BitVectorSmall` and `BitVectorBig` implement. The `RegType` unit of measure ensures type-safe bit length tracking throughout operations.

**Sources:** [src/Core/BitVector.fs:31-74, 75-281, 285-291, 872-884]()

---

## Value Creation and Adaptation

### Constructors

Both implementations provide multiple constructors for different source types:

```fsharp
// BitVectorSmall constructors
BitVectorSmall(n: uint64, len: RegType)
BitVectorSmall(n: int64, len: RegType)
BitVectorSmall(n: int32, len: RegType)
BitVectorSmall(n: uint32, len: RegType)
// ... and int16, uint16, int8, uint8
```

**Sources:** [src/Core/BitVector.fs:285-303]()

### Adaptation Functions

Values are automatically masked to their declared bit length to maintain semantic correctness:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `adaptSmall` | Mask uint64 to bit length | `(UInt64.MaxValue >>> (64 - int len)) &&& n` |
| `adaptBig` | Mask bigint to bit length | `((1I <<< int len) - 1I) &&& n` |

These functions ensure that operations like addition or shifts don't produce values exceeding the declared bit width.

**Sources:** [src/Core/BitVector.fs:38-42]()

---

## Operation Categories

```mermaid
graph LR
    subgraph "Arithmetic Operations"
        Add["Add<br/>Sub<br/>Mul"]
        Div["Div / SDiv<br/>Mod / SMod"]
    end
    
    subgraph "Bitwise Operations"
        Logic["And<br/>Or<br/>Xor"]
        Unary["Not<br/>Neg"]
    end
    
    subgraph "Shift Operations"
        Shift["Shl<br/>Shr<br/>Sar"]
    end
    
    subgraph "Comparison Operations"
        Cmp["Eq / Neq<br/>Gt / Ge / Lt / Le<br/>SGt / SGe / SLt / SLe"]
    end
    
    subgraph "Bit Manipulation"
        Manip["Cast<br/>Extract<br/>Concat<br/>SExt / ZExt"]
    end
    
    subgraph "Floating-Point"
        Float["FAdd / FSub / FMul / FDiv<br/>FSqrt / FTan / FSin / FCos<br/>FCast / Itof / FtoiTrunc"]
    end
    
    IBV["IBV Interface"]
    
    Add --> IBV
    Div --> IBV
    Logic --> IBV
    Unary --> IBV
    Shift --> IBV
    Cmp --> IBV
    Manip --> IBV
    Float --> IBV
```

**Diagram: Operation Categories in IBV Interface**

**Sources:** [src/Core/BitVector.fs:75-281]()

---

## Arithmetic Operations

### Integer Arithmetic

Both signed and unsigned variants are provided:

| Operation | Methods | Signed Handling |
|-----------|---------|-----------------|
| Addition | `Add(uint64)`, `Add(IBV)` | Two's complement overflow |
| Subtraction | `Sub(uint64)`, `Sub(IBV)` | Two's complement underflow |
| Multiplication | `Mul(uint64)`, `Mul(IBV)` | Modular multiplication |
| Division | `Div(uint64/IBV)`, `SDiv(IBV)` | Sign-aware for SDiv |
| Modulo | `Mod(uint64/IBV)`, `SMod(IBV)` | Sign-aware for SMod |

**Signed Division Example** (BitVectorSmall):

```fsharp
member _.SDiv(rhs: IBV) =
  let v1 = n
  let v2 = rhs.SmallValue
  let isPos1 = isSmallPositive len v1
  let isPos2 = isSmallPositive len v2
  let v1 = int64 (if isPos1 then v1 else ((~~~ v1) + 1UL) |> adaptSmall len)
  let v2 = int64 (if isPos2 then v2 else ((~~~ v2) + 1UL) |> adaptSmall len)
  let result = if isPos1 = isPos2 then v1 / v2 else - (v1 / v2)
  BitVectorSmall(result |> uint64 |> adaptSmall len, len)
```

The implementation converts to absolute values, performs division, then adjusts the sign.

**Sources:** [src/Core/BitVector.fs:331-390, 912-967]()

---

## Bitwise and Shift Operations

### Bitwise Operations

Standard bitwise operations with automatic length adaptation:

- **AND** (`And`): Bitwise conjunction, result masked to bit length
- **OR** (`Or`): Bitwise disjunction, result masked to bit length
- **XOR** (`Xor`): Bitwise exclusive-or, result masked to bit length
- **NOT** (`Not`): One's complement, `(~~~ n) |> adaptSmall len`
- **NEG** (`Neg`): Two's complement negation, `((~~~ n) + 1UL) |> adaptSmall len`

**Sources:** [src/Core/BitVector.fs:392-453, 969-1020]()

### Shift Operations

Three shift variants handle different use cases:

| Shift Type | Method | Behavior | Special Case |
|------------|--------|----------|--------------|
| Logical Left | `Shl` | Zero fill from right | Shifts ≥ bit length return 0 |
| Logical Right | `Shr` | Zero fill from left | Shifts ≥ bit length return 0 |
| Arithmetic Right | `Sar` | Sign extend from left | Preserves sign bit |

**Arithmetic Right Shift Implementation** (BitVectorSmall):

```fsharp
member this.Sar(rhs: IBV) =
  let v1 = n
  let v2 = rhs.SmallValue
  if v2 >= 64UL then
    BitVectorSmall(UInt64.MaxValue |> adaptSmall len, len)
  else
    let res = v1 >>> (int v2)
    if len = 1<rt> then this
    elif isSmallPositive len v1 then BitVectorSmall(res, len)
    else
      let pad = (UInt64.MaxValue >>> (64 - int len))
                - (if int len <= int v2 then 0UL
                   else UInt64.MaxValue >>> (64 - (int len - int v2)))
      BitVectorSmall(res ||| pad, len)
```

The `Sar` operation pads with 1s from the left when shifting negative values.

**Sources:** [src/Core/BitVector.fs:414-448, 990-1014]()

---

## Comparison Operations

```mermaid
graph TB
    subgraph "Unsigned Comparisons"
        Gt["Gt: n > rhs.SmallValue"]
        Ge["Ge: n >= rhs.SmallValue"]
        Lt["Lt: n < rhs.SmallValue"]
        Le["Le: n <= rhs.SmallValue"]
    end
    
    subgraph "Signed Comparisons"
        SGt["SGt: Sign-aware >"]
        SGe["SGe: Sign-aware >="]
        SLt["SLt: Sign-aware <"]
        SLe["SLe: Sign-aware <="]
    end
    
    subgraph "Sign Check Logic"
        CheckPos["isSmallPositive len v"]
        SignMatrix["Positive vs Negative<br/>determines result"]
    end
    
    subgraph "Equality"
        Eq["Eq: len = rhs.Length && n = rhs.Value"]
        Neq["Neq: !(Eq)"]
    end
    
    subgraph "Result"
        ValueT["Value.T (1:1)"]
        ValueF["Value.F (0:1)"]
    end
    
    SGt --> CheckPos
    SGe --> CheckPos
    SLt --> CheckPos
    SLe --> CheckPos
    CheckPos --> SignMatrix
    
    Gt --> ValueT
    Lt --> ValueT
    Eq --> ValueT
    
    Gt --> ValueF
    Lt --> ValueF
    Eq --> ValueF
```

**Diagram: Comparison Operation Flow**

### Signed Comparison Logic

Signed comparisons require checking the sign bit before comparing magnitudes:

```fsharp
member _.SGt rhs =
  let v1 = n
  let v2 = rhs.SmallValue
  let isPos1 = isSmallPositive len v1
  let isPos2 = isSmallPositive len v2
  match isPos1, isPos2 with
  | true, false -> Value.T  // Positive > Negative
  | false, true -> Value.F  // Negative < Positive
  | _ -> if v1 > v2 then Value.T else Value.F  // Same sign, compare magnitudes
```

This pattern applies to all signed comparison operations (SGt, SGe, SLt, SLe).

**Sources:** [src/Core/BitVector.fs:510-589, 1064-1139]()

---

## Bit Manipulation Operations

### Type Casting and Extension

| Operation | Method | Description |
|-----------|--------|-------------|
| Cast | `Cast(targetLen)` | Truncate or zero-extend to target length |
| Extract | `Extract(targetLen, pos)` | Extract sub-bitvector from position |
| Concat | `Concat(rhs)` | Concatenate two bitvectors (this << rhs) |
| Sign Extend | `SExt(targetLen)` | Extend preserving sign bit |
| Zero Extend | `ZExt(targetLen)` | Extend with zeros |

**Extract Implementation Flow:**

```mermaid
graph TB
    Extract["Extract(targetLen, pos)"]
    
    CheckLen{"len < targetLen?"}
    Extract --> CheckLen
    
    SameLen{"len = targetLen?"}
    CheckLen -->|No| SameLen
    CheckLen -->|Yes| Error["raise ArithTypeMismatchException"]
    
    SameLen -->|Yes| ReturnThis["return this"]
    SameLen -->|No| Shift["n >>> pos"]
    
    Shift --> Adapt["adaptSmall targetLen"]
    Adapt --> NewBV["BitVectorSmall(result, targetLen)"]
```

**Diagram: Extract Operation Decision Flow**

**Sources:** [src/Core/BitVector.fs:455-509, 1022-1063]()

### Sign Extension Logic

Sign extension preserves the semantic value when expanding bit width:

```fsharp
member this.SExt targetLen =
  if targetLen <= 64<rt> then
    if isSmallPositive len n then
      BitVectorSmall(n, targetLen)  // Already positive, just extend length
    else
      let mask = (UInt64.MaxValue >>> (64 - int targetLen))
                 - (UInt64.MaxValue >>> (64 - int len))
      BitVectorSmall(n + mask, targetLen)  // Fill high bits with 1s
  else
    // Convert to BitVectorBig for larger target lengths
```

For negative values, high-order bits are filled with 1s to maintain two's complement representation.

**Sources:** [src/Core/BitVector.fs:479-499, 1046-1058]()

---

## Floating-Point Operations

### Representation and Conversion

B2R2 supports three floating-point formats:

| Format | Bit Length | Storage | Conversion Function |
|--------|------------|---------|---------------------|
| Single Precision | 32-bit | IEEE 754 | `toFloat32` |
| Double Precision | 64-bit | IEEE 754 | `toFloat64` |
| Extended Precision | 80-bit | x87 format | `toBigFloat` / `encodeBigFloat` |

**Float Conversion Helpers:**

```fsharp
let inline toFloat32 (n: uint64) =
  n |> int32 |> BitConverter.Int32BitsToSingle

let inline toFloat64 (n: uint64) =
  n |> int64 |> BitConverter.Int64BitsToDouble

let inline toBigFloat (n: bigint) =
  let sign = n >>> 79 <<< 63 |> uint64
  let exponent = n >>> 64 &&& 32767I
  let adjustedExp = exponent - 15360I |> uint64 <<< 52
  let significand = n &&& (bigint 0x7FFFFFFFFFFFFFFFUL) |> uint64 >>> 11
  let f64 = sign ||| adjustedExp ||| significand
  f64 |> int64 |> BitConverter.Int64BitsToDouble
```

**Sources:** [src/Core/BitVector.fs:52-73]()

### Floating-Point Arithmetic

Standard floating-point operations follow IEEE 754 semantics:

```mermaid
graph LR
    subgraph "Binary Operations"
        FAdd["FAdd<br/>Floating add"]
        FSub["FSub<br/>Floating subtract"]
        FMul["FMul<br/>Floating multiply"]
        FDiv["FDiv<br/>Floating divide"]
        FPow["FPow<br/>Power x1^x2"]
        FLog["FLog<br/>log_x1(x2)"]
    end
    
    subgraph "Unary Operations"
        FSqrt["FSqrt<br/>Square root"]
        FTan["FTan<br/>Tangent"]
        FSin["FSin<br/>Sine"]
        FCos["FCos<br/>Cosine"]
        FATan["FATan<br/>Arc tangent"]
    end
    
    subgraph "Conversions"
        FCast["FCast<br/>Float to float"]
        Itof["Itof<br/>Int to float"]
        FtoiTrunc["FtoiTrunc<br/>Float to int (truncate)"]
        FtoiRound["FtoiRound<br/>Float to int (round)"]
        FtoiFloor["FtoiFloor<br/>Float to int (floor)"]
        FtoiCeil["FtoiCeil<br/>Float to int (ceil)"]
    end
    
    subgraph "Comparisons"
        FGt["FGt / FGe<br/>FLt / FLe"]
    end
```

**Diagram: Floating-Point Operation Categories**

**Sources:** [src/Core/BitVector.fs:594-862]()

### Float-to-Integer Conversion Modes

Four rounding modes are supported for float-to-integer conversion:

| Mode | CastKind | Behavior | Example |
|------|----------|----------|---------|
| Truncate | `FtoITrunc` | Round toward zero | 23.7 → 23, -23.7 → -23 |
| Round | `FtoIRound` | Round to nearest (ties to even) | 23.5 → 24, 22.5 → 22 |
| Floor | `FtoIFloor` | Round toward -∞ | 23.7 → 23, -23.2 → -24 |
| Ceil | `FtoICeil` | Round toward +∞ | 23.2 → 24, -23.7 → -23 |

**Implementation Example (FtoiTrunc):**

```fsharp
member this.FtoiTrunc targetLen =
  let f =
    match len with
    | 32<rt> -> this.Value |> toFloat32 |> float |> truncate
    | 64<rt> -> this.Value |> toFloat64 |> truncate
    | _ -> raise ArithTypeMismatchException
  if targetLen <= 64<rt> then
    BitVectorSmall(adaptSmall targetLen (uint64 f), targetLen)
  else BitVectorBig(adaptBig targetLen (bigint f), targetLen)
```

**Sources:** [src/Core/BitVector.fs:720-760]()

---

## Integration with BinIR Operation Types

```mermaid
graph TB
    subgraph "BinIR Operation Enums"
        BinOpType["BinOpType<br/>ADD, SUB, MUL, DIV, SDIV<br/>AND, OR, XOR, SHL, SHR, SAR<br/>FADD, FSUB, FMUL, FDIV<br/>CONCAT, APP"]
        UnOpType["UnOpType<br/>NEG, NOT<br/>FSQRT, FCOS, FSIN<br/>FTAN, FATAN"]
        RelOpType["RelOpType<br/>EQ, NEQ, GT, GE, LT, LE<br/>SGT, SGE, SLT, SLE<br/>FGT, FGE, FLT, FLE"]
        CastKind["CastKind<br/>SignExt, ZeroExt<br/>SIntToFloat, UIntToFloat<br/>FtoITrunc, FtoIRound<br/>FloatCast"]
    end
    
    subgraph "BitVector Operations"
        BinOps["Arithmetic:<br/>Add, Sub, Mul, Div, SDiv<br/>Bitwise:<br/>And, Or, Xor, Shl, Shr, Sar<br/>Float:<br/>FAdd, FSub, FMul, FDiv<br/>Concat"]
        UnOps["Neg, Not<br/>FSqrt, FCos, FSin<br/>FTan, FATan"]
        RelOps["Eq, Neq<br/>Gt, Ge, Lt, Le<br/>SGt, SGe, SLt, SLe<br/>FGt, FGe, FLt, FLe"]
        CastOps["SExt, ZExt<br/>Itof(signed/unsigned)<br/>FtoiTrunc, FtoiRound<br/>FtoiFloor, FtoiCeil<br/>FCast"]
    end
    
    BinOpType --> BinOps
    UnOpType --> UnOps
    RelOpType --> RelOps
    CastKind --> CastOps
    
    BinOps --> Eval["Evaluator.evalBinOp"]
    UnOps --> Eval
    RelOps --> Eval
    CastOps --> Eval
```

**Diagram: BinIR Operation Type to BitVector Method Mapping**

The evaluator in B2R2's concrete evaluation system dispatches BinIR operation types to corresponding BitVector methods. For example:

- `BinOpType.ADD` → `BitVector.Add()`
- `UnOpType.NEG` → `BitVector.Neg()`
- `RelOpType.SGT` → `BitVector.SGt()`
- `CastKind.SignExt` → `BitVector.SExt()`

**Sources:** [src/BinIR/BinOpType.fs:28-71](), [src/BinIR/UnOpType.fs:28-43](), [src/BinIR/RelOpType.fs:28-61](), [src/BinIR/CastKind.fs:30-72]()

---

## Performance Characteristics

### Small vs Big Path Selection

The system automatically selects the optimal implementation based on bit length:

```mermaid
graph TB
    Start["BitVector Operation"]
    
    CheckLen{"Bit Length<br/>≤ 64?"}
    Start --> CheckLen
    
    Small["Use BitVectorSmall<br/>uint64 storage<br/>Fast native operations"]
    Big["Use BitVectorBig<br/>bigint storage<br/>Arbitrary precision"]
    
    CheckLen -->|Yes| Small
    CheckLen -->|No| Big
    
    CheckResult{"Result Length<br/>≤ 64?"}
    
    Small --> CheckResult
    Big --> CheckResult
    
    CheckResult -->|Yes| ReturnSmall["Return BitVectorSmall"]
    CheckResult -->|No| ReturnBig["Return BitVectorBig"]
    
    Examples1["Examples:<br/>8-bit: 0xFF<br/>32-bit: 0x12345678<br/>64-bit: 0xFFFFFFFFFFFFFFFF"]
    Examples2["Examples:<br/>80-bit: x87 float<br/>128-bit: SIMD registers<br/>256-bit: AVX registers"]
    
    Small --> Examples1
    Big --> Examples2
```

**Diagram: Dynamic Path Selection Based on Bit Length**

Operations that may change bit length (like `Concat`, `SExt`, `Cast`) automatically transition between implementations:

```fsharp
member this.Concat(rhs: IBV) =
  let rLen = rhs.Length
  let targetLen = len + rLen
  if targetLen <= 64<rt> then
    BitVectorSmall((n <<< int rLen) + rhs.SmallValue, targetLen)
  else
    let v1 = bigint this.Value
    let v2 = rhs.BigValue
    BitVectorBig((v1 <<< int rLen) + v2, targetLen)
```

**Sources:** [src/Core/BitVector.fs:469-478, 1039-1045]()

### Type Checking and Safety

All binary operations enforce type compatibility through length checking:

```fsharp
member _.Add(rhs: IBV) =
  if len <> rhs.Length then raise ArithTypeMismatchException else ()
  BitVectorSmall(n + rhs.SmallValue |> adaptSmall len, len) :> IBV
```

The `ArithTypeMismatchException` prevents operations on bitvectors of different lengths, maintaining type safety throughout analysis.

**Sources:** [src/Core/BitVector.fs:33, 334-336]()

---

## Related Types

### RegisterID

Platform-independent register identifiers are represented as a unit-of-measure constrained integer:

```fsharp
[<Measure>] type private T
type RegisterID = int<RegisterID.T>

let inline create n: int<T> = LanguagePrimitives.Int32WithMeasure(n)
```

This provides type-safe register identification without runtime overhead.

**Sources:** [src/Core/RegisterID.fs:34-46]()

### Endian

Binary endianness is represented as a simple enumeration:

```fsharp
type Endian =
  | Little = 1
  | Big = 2
```

This affects how multi-byte values are loaded from memory but does not directly impact BitVector operations (which operate on already-loaded values).

**Sources:** [src/Core/Endian.fs:30-35]()

---

## Usage Patterns

### Creating BitVectors

```fsharp
// Small values (≤ 64 bits)
let bv8 = BitVectorSmall(0x42UL, 8<rt>)
let bv32 = BitVectorSmall(0x12345678UL, 32<rt>)
let bv64 = BitVectorSmall(0xFFFFFFFFFFFFFFFFUL, 64<rt>)

// Large values (> 64 bits)
let bv80 = BitVectorBig(bigint 0x123456789ABCDEF0123I, 80<rt>)
let bv128 = BitVectorBig(bigint 0, 128<rt>)
```

### Performing Operations

```fsharp
// Arithmetic
let sum = (bv32 :> IBV).Add(bv32)

// Bitwise
let masked = (bv32 :> IBV).And(0xFFUL)

// Comparison
let isGreater = (bv32 :> IBV).SGt(bv32)  // Returns Value.T or Value.F

// Bit manipulation
let extracted = (bv32 :> IBV).Extract(8<rt>, 8)  // Extract byte at offset 8
let extended = (bv32 :> IBV).SExt(64<rt>)  // Sign-extend to 64 bits
```

**Sources:** [src/Core/BitVector.fs:285-868]()

---

## Summary

The BitVector type system provides:

1. **Dual Implementation**: Optimized paths for small (≤64-bit) and large (>64-bit) values
2. **Comprehensive Operations**: 75+ operations covering arithmetic, bitwise, floating-point, and bit manipulation
3. **Type Safety**: RegType ensures correct bit-length handling across all operations
4. **IEEE 754 Support**: Full floating-point arithmetic with multiple precision levels (32/64/80-bit)
5. **BinIR Integration**: Direct mapping to BinOpType, UnOpType, RelOpType, and CastKind enumerations

This foundation enables B2R2 to accurately represent and manipulate values from diverse architectures (8-bit AVR to 256-bit AVX-512) while maintaining performance through the small-value fast path.

**Sources:** [src/Core/BitVector.fs:1-1300](), [src/BinIR/BinOpType.fs:28-71](), [src/BinIR/UnOpType.fs:28-43](), [src/BinIR/RelOpType.fs:28-61](), [src/BinIR/CastKind.fs:30-72]()

---

# Page: Operation Types

# Operation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BinIR/BinOpType.fs](src/BinIR/BinOpType.fs)
- [src/BinIR/CastKind.fs](src/BinIR/CastKind.fs)
- [src/BinIR/RelOpType.fs](src/BinIR/RelOpType.fs)
- [src/BinIR/UnOpType.fs](src/BinIR/UnOpType.fs)
- [src/Core/BitVector.fs](src/Core/BitVector.fs)
- [src/Core/Endian.fs](src/Core/Endian.fs)
- [src/Core/RegisterID.fs](src/Core/RegisterID.fs)

</details>



## Purpose and Scope

This document describes the four operation type enumerations that define all computational operations supported by B2R2's intermediate representation. These enumerations (`BinOpType`, `UnOpType`, `RelOpType`, and `CastKind`) categorize the 40+ operations available for expressing binary program semantics in the BinIR layer. Each operation type maps to corresponding methods in the `BitVector` type for concrete evaluation.

For information about the `BitVector` implementation that executes these operations, see [BitVector and Value Representation](#2.1). For details on how these operations are used within expressions and statements, see [BinIR: Intermediate Representation](#2.4).

## Operation Type Hierarchy

B2R2 defines four distinct categories of operations, each captured in a separate enumeration:

```mermaid
graph TB
    subgraph "Operation Type Enumerations"
        BinOpType["BinOpType<br/>(Binary Operations)<br/>22 operations"]
        UnOpType["UnOpType<br/>(Unary Operations)<br/>7 operations"]
        RelOpType["RelOpType<br/>(Relational Operations)<br/>16 operations"]
        CastKind["CastKind<br/>(Type Conversions)<br/>13 operations"]
    end
    
    subgraph "BinIR Usage"
        Expr["LowUIR.Expr"]
        BinOp["BinOp(BinOpType, Expr, Expr)"]
        UnOp["UnOp(UnOpType, Expr)"]
        RelOp["RelOp(RelOpType, Expr, Expr)"]
        Cast["Cast(CastKind, RegType, Expr)"]
        
        Expr --> BinOp
        Expr --> UnOp
        Expr --> RelOp
        Expr --> Cast
        
        BinOp --> BinOpType
        UnOp --> UnOpType
        RelOp --> RelOpType
        Cast --> CastKind
    end
    
    subgraph "Execution Layer"
        BitVector["BitVector (IBV interface)<br/>Implements all operations"]
        
        BinOpType -.->|"maps to"| BitVector
        UnOpType -.->|"maps to"| BitVector
        RelOpType -.->|"maps to"| BitVector
        CastKind -.->|"maps to"| BitVector
    end
```

**Sources:** [src/BinIR/BinOpType.fs](), [src/BinIR/UnOpType.fs](), [src/BinIR/RelOpType.fs](), [src/BinIR/CastKind.fs]()

## BinOpType: Binary Operations

The `BinOpType` enumeration defines 22 binary operations that take two operands and produce a result. These are organized into four semantic categories: integer arithmetic, bitwise logic, vector operations, and floating-point arithmetic.

### Integer Arithmetic Operations

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `ADD` | 0 | `+` | Addition |
| `SUB` | 1 | `-` | Subtraction |
| `MUL` | 2 | `*` | Multiplication |
| `DIV` | 3 | `/` | Unsigned division |
| `SDIV` | 4 | `?/` | Signed division |
| `MOD` | 5 | `%` | Unsigned modulo |
| `SMOD` | 6 | `?%` | Signed modulo |

### Bitwise Operations

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `SHL` | 7 | `<<` | Shift left |
| `SHR` | 8 | `>>` | Logical shift right |
| `SAR` | 9 | `?>>` | Arithmetic shift right (sign-extended) |
| `AND` | 10 | `&` | Bitwise AND |
| `OR` | 11 | `\|` | Bitwise OR |
| `XOR` | 12 | `^` | Bitwise XOR |

### Vector Operations

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `CONCAT` | 13 | `++` | Concatenate two bit vectors |
| `APP` | 14 | `@` | Apply a function |

### Floating-Point Operations

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `FADD` | 16 | `+.` | Floating-point addition |
| `FSUB` | 17 | `-.` | Floating-point subtraction |
| `FMUL` | 18 | `*.` | Floating-point multiplication |
| `FDIV` | 19 | `/.` | Floating-point division |
| `FPOW` | 20 | `^^` | Power (x1^x2) |
| `FLOG` | 21 | `lg` | Logarithm (log of x2 in base x1) |

**Sources:** [src/BinIR/BinOpType.fs:28-71](), [src/BinIR/BinOpType.fs:77-98]()

## UnOpType: Unary Operations

The `UnOpType` enumeration defines 7 unary operations that take a single operand. These include basic negation operations and mathematical functions.

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `NEG` | 0 | `-` | Two's complement negation |
| `NOT` | 1 | `~` | One's complement (bitwise NOT) |
| `FSQRT` | 2 | `sqrt` | Floating-point square root |
| `FCOS` | 5 | `cos` | Floating-point cosine |
| `FSIN` | 6 | `sin` | Floating-point sine |
| `FTAN` | 7 | `tan` | Floating-point tangent |
| `FATAN` | 8 | `atan` | Floating-point arc tangent |

**Sources:** [src/BinIR/UnOpType.fs:28-42](), [src/BinIR/UnOpType.fs:53-61]()

## RelOpType: Relational Operations

The `RelOpType` enumeration defines 16 relational (comparison) operations that evaluate to a 1-bit result (true/false). These are organized into integer comparisons and floating-point comparisons, each with both unsigned and signed variants.

### Integer Comparisons

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `EQ` | 0 | `=` | Equal |
| `NEQ` | 1 | `!=` | Not equal |
| `GT` | 2 | `>` | Unsigned greater than |
| `GE` | 3 | `>=` | Unsigned greater than or equal |
| `SGT` | 4 | `?>` | Signed greater than |
| `SGE` | 5 | `?>=` | Signed greater than or equal |
| `LT` | 6 | `<` | Unsigned less than |
| `LE` | 7 | `<=` | Unsigned less than or equal |
| `SLT` | 8 | `?<` | Signed less than |
| `SLE` | 9 | `?<=` | Signed less than or equal |

### Floating-Point Comparisons

| Operation | Enum Value | Symbol | Description |
|-----------|------------|--------|-------------|
| `FEQ` | 10 | `=.` | Floating-point equal |
| `FNEQ` | 11 | `!=.` | Floating-point not equal |
| `FGT` | 12 | `>.` | Floating-point greater than |
| `FGE` | 13 | `>=.` | Floating-point greater than or equal |
| `FLT` | 14 | `<.` | Floating-point less than |
| `FLE` | 15 | `<=.` | Floating-point less than or equal |

**Sources:** [src/BinIR/RelOpType.fs:28-60](), [src/BinIR/RelOpType.fs:71-88]()

## CastKind: Type Conversion Operations

The `CastKind` enumeration defines 13 casting operations that convert values between different types and precisions. These are organized into four categories: integer conversions, integer-to-float conversions, float-to-integer conversions, and float-to-float conversions.

### Integer Conversions

| Operation | Enum Value | Keyword | Description |
|-----------|------------|---------|-------------|
| `SignExt` | 0 | `sext` | Sign-extending conversion |
| `ZeroExt` | 1 | `zext` | Zero-extending conversion |

### Integer-to-Float Conversions

| Operation | Enum Value | Keyword | Description |
|-----------|------------|---------|-------------|
| `SIntToFloat` | 2 | `sfloat` | Signed integer to float conversion |
| `UIntToFloat` | 3 | `ufloat` | Unsigned integer to float conversion |

### Float-to-Integer Conversions

| Operation | Enum Value | Keyword | Description |
|-----------|------------|---------|-------------|
| `FtoIRound` | 4 | `round` | Float to integer with rounding (ties to even) |
| `FtoICeil` | 5 | `ceil` | Float to integer rounded up (toward +∞) |
| `FtoIFloor` | 6 | `floor` | Float to integer rounded down (toward -∞) |
| `FtoITrunc` | 7 | `trunc` | Float to integer truncated (toward zero) |

### Float-to-Float Conversions

| Operation | Enum Value | Keyword | Description |
|-----------|------------|---------|-------------|
| `FloatCast` | 8 | `fext` | Float to float with different precision |
| `FtoFRound` | 9 | `roundf` | Float to float rounded to nearest integer |
| `FtoFCeil` | 10 | `ceilf` | Float to float rounded toward +∞ |
| `FtoFFloor` | 11 | `floorf` | Float to float rounded toward -∞ |
| `FtoFTrunc` | 12 | `truncf` | Float to float rounded toward zero |

**Note:** When a float value is too large to be represented as an integer, float-to-integer conversions return `MIN_INT` (`0x80000000` for 32-bit, `0x8000000000000000` for 64-bit).

**Sources:** [src/BinIR/CastKind.fs:30-71](), [src/BinIR/CastKind.fs:82-96]()

## Operation-to-BitVector Mapping

Each operation type directly maps to methods in the `IBV` interface implemented by `BitVectorSmall` and `BitVectorBig`. The diagram below shows how operation types are realized through the BitVector API:

```mermaid
graph LR
    subgraph "BinOpType Operations"
        ADD_OP["ADD"]
        MUL_OP["MUL"]
        AND_OP["AND"]
        CONCAT_OP["CONCAT"]
        FADD_OP["FADD"]
    end
    
    subgraph "UnOpType Operations"
        NEG_OP["NEG"]
        NOT_OP["NOT"]
        FSQRT_OP["FSQRT"]
    end
    
    subgraph "RelOpType Operations"
        EQ_OP["EQ"]
        GT_OP["GT"]
        SGT_OP["SGT"]
        FGT_OP["FGT"]
    end
    
    subgraph "CastKind Operations"
        SEXT_OP["SignExt"]
        ZEXT_OP["ZeroExt"]
        SITOF_OP["SIntToFloat"]
    end
    
    subgraph "IBV Interface Methods"
        Add["Add(IBV): IBV"]
        Mul["Mul(IBV): IBV"]
        And["And(IBV): IBV"]
        Concat["Concat(IBV): IBV"]
        FAdd["FAdd(IBV): IBV"]
        
        Neg["Neg(): IBV"]
        Not["Not(): IBV"]
        FSqrt["FSqrt(): IBV"]
        
        Eq["Eq(IBV): IBV"]
        Gt["Gt(IBV): IBV"]
        SGt["SGt(IBV): IBV"]
        FGt["FGt(IBV): IBV"]
        
        SExt["SExt(RegType): IBV"]
        ZExt["ZExt(RegType): IBV"]
        Itof["Itof(RegType, bool): IBV"]
    end
    
    ADD_OP --> Add
    MUL_OP --> Mul
    AND_OP --> And
    CONCAT_OP --> Concat
    FADD_OP --> FAdd
    
    NEG_OP --> Neg
    NOT_OP --> Not
    FSQRT_OP --> FSqrt
    
    EQ_OP --> Eq
    GT_OP --> Gt
    SGT_OP --> SGt
    FGT_OP --> FGt
    
    SEXT_OP --> SExt
    ZEXT_OP --> ZExt
    SITOF_OP --> Itof
```

**Sources:** [src/Core/BitVector.fs:74-281]()

### Binary Operation Mappings

The following table shows how each `BinOpType` maps to `IBV` interface methods:

| BinOpType | IBV Method | Return Type |
|-----------|------------|-------------|
| `ADD` | `Add(IBV)` | `IBV` |
| `SUB` | `Sub(IBV)` | `IBV` |
| `MUL` | `Mul(IBV)` | `IBV` |
| `DIV` | `Div(IBV)` | `IBV` |
| `SDIV` | `SDiv(IBV)` | `IBV` |
| `MOD` | `Mod(IBV)` | `IBV` |
| `SMOD` | `SMod(IBV)` | `IBV` |
| `SHL` | `Shl(IBV)` | `IBV` |
| `SHR` | `Shr(IBV)` | `IBV` |
| `SAR` | `Sar(IBV)` | `IBV` |
| `AND` | `And(IBV)` | `IBV` |
| `OR` | `Or(IBV)` | `IBV` |
| `XOR` | `Xor(IBV)` | `IBV` |
| `CONCAT` | `Concat(IBV)` | `IBV` |
| `FADD` | `FAdd(IBV)` | `IBV` |
| `FSUB` | `FSub(IBV)` | `IBV` |
| `FMUL` | `FMul(IBV)` | `IBV` |
| `FDIV` | `FDiv(IBV)` | `IBV` |
| `FPOW` | `FPow(IBV)` | `IBV` |
| `FLOG` | `FLog(IBV)` | `IBV` |

**Sources:** [src/Core/BitVector.fs:331-682]()

### Unary Operation Mappings

| UnOpType | IBV Method | Return Type |
|----------|------------|-------------|
| `NEG` | `Neg()` | `IBV` |
| `NOT` | `Not()` | `IBV` |
| `FSQRT` | `FSqrt()` | `IBV` |
| `FCOS` | `FCos()` | `IBV` |
| `FSIN` | `FSin()` | `IBV` |
| `FTAN` | `FTan()` | `IBV` |
| `FATAN` | `FATan()` | `IBV` |

**Sources:** [src/Core/BitVector.fs:449-809]()

### Relational Operation Mappings

All relational operations return `Value.T` (1-bit true) or `Value.F` (1-bit false):

| RelOpType | IBV Method | Return Type |
|-----------|------------|-------------|
| `EQ` | `Eq(IBV)` | `IBV` |
| `NEQ` | `Neq(IBV)` | `IBV` |
| `GT` | `Gt(IBV)` | `IBV` |
| `GE` | `Ge(IBV)` | `IBV` |
| `SGT` | `SGt(IBV)` | `IBV` |
| `SGE` | `SGe(IBV)` | `IBV` |
| `LT` | `Lt(IBV)` | `IBV` |
| `LE` | `Le(IBV)` | `IBV` |
| `SLT` | `SLt(IBV)` | `IBV` |
| `SLE` | `SLe(IBV)` | `IBV` |
| `FGT` | `FGt(IBV)` | `IBV` |
| `FGe` | `FGe(IBV)` | `IBV` |
| `FLT` | `FLt(IBV)` | `IBV` |
| `FLE` | `FLe(IBV)` | `IBV` |

**Sources:** [src/Core/BitVector.fs:510-861]()

### Cast Operation Mappings

| CastKind | IBV Method | Parameters |
|----------|------------|------------|
| `SignExt` | `SExt(RegType)` | Target type |
| `ZeroExt` | `ZExt(RegType)` | Target type |
| `SIntToFloat` | `Itof(RegType, bool)` | Target type, isSigned=true |
| `UIntToFloat` | `Itof(RegType, bool)` | Target type, isSigned=false |
| `FtoIRound` | `FtoiRound(RegType)` | Target type |
| `FtoICeil` | `FtoiCeil(RegType)` | Target type |
| `FtoIFloor` | `FtoiFloor(RegType)` | Target type |
| `FtoITrunc` | `FtoiTrunc(RegType)` | Target type |
| `FloatCast` | `FCast(RegType)` | Target type |

**Sources:** [src/Core/BitVector.fs:455-759]()

## String Representations

Each operation type enumeration provides bidirectional string conversion via `toString` and `ofString` functions. These are used for serialization, parsing, and debugging.

### Operation Symbol Summary

The following diagram shows the complete mapping of operations to their symbolic representations:

```mermaid
graph TB
    subgraph "Arithmetic Symbols"
        A1["+: ADD"]
        A2["-: SUB"]
        A3["*: MUL"]
        A4["/: DIV"]
        A5["?/: SDIV"]
        A6["%: MOD"]
        A7["?%: SMOD"]
    end
    
    subgraph "Bitwise Symbols"
        B1["<<: SHL"]
        B2[">>: SHR"]
        B3["?>>: SAR"]
        B4["&: AND"]
        B5["|: OR"]
        B6["^: XOR"]
        B7["~: NOT"]
    end
    
    subgraph "Float Symbols"
        F1["+.: FADD"]
        F2["-.: FSUB"]
        F3["*.: FMUL"]
        F4["/.: FDIV"]
        F5["^^: FPOW"]
        F6["lg: FLOG"]
        F7["sqrt: FSQRT"]
    end
    
    subgraph "Comparison Symbols"
        C1["=: EQ"]
        C2["!=: NEQ"]
        C3[">: GT"]
        C4[">=: GE"]
        C5["?>: SGT"]
        C6["?>=: SGE"]
        C7["<: LT"]
        C8["<=: LE"]
        C9["?<: SLT"]
        C10["?<=: SLE"]
    end
    
    subgraph "Cast Keywords"
        K1["sext: SignExt"]
        K2["zext: ZeroExt"]
        K3["sfloat: SIntToFloat"]
        K4["ufloat: UIntToFloat"]
        K5["round: FtoIRound"]
        K6["trunc: FtoITrunc"]
        K7["fext: FloatCast"]
    end
```

**Sources:** [src/BinIR/BinOpType.fs:77-98](), [src/BinIR/UnOpType.fs:53-75](), [src/BinIR/RelOpType.fs:71-111](), [src/BinIR/CastKind.fs:82-116]()

### Parsing and Serialization

Each enumeration module provides two key functions:

- **`toString`**: Converts an operation type enum value to its string representation
- **`ofString`**: Parses a string to the corresponding operation type enum value

Both functions raise `IllegalASTTypeException` when encountering invalid values.

**Example usage patterns:**

```fsharp
// Serialization
BinOpType.toString BinOpType.ADD     // Returns "+"
UnOpType.toString UnOpType.NEG       // Returns "-"
RelOpType.toString RelOpType.SGT     // Returns "?>"
CastKind.toString CastKind.SignExt   // Returns "sext"

// Parsing
BinOpType.ofString "+"               // Returns BinOpType.ADD
UnOpType.ofString "sqrt"             // Returns UnOpType.FSQRT
RelOpType.ofString "?>="             // Returns RelOpType.SGE
CastKind.ofString "zext"             // Returns CastKind.ZeroExt
```

**Sources:** [src/BinIR/BinOpType.fs:113-120](), [src/BinIR/UnOpType.fs:52-75](), [src/BinIR/RelOpType.fs:70-111](), [src/BinIR/CastKind.fs:78-116]()

## Implementation Details

### Type Mismatch Handling

All `IBV` interface methods that operate on multiple bit vectors validate that operands have matching lengths (types). Operations on mismatched types raise `ArithTypeMismatchException`:

```fsharp
exception ArithTypeMismatchException
```

This exception is raised when:
- Binary operations receive operands of different lengths
- Relational operations compare values of different types
- Cast operations specify invalid target types

**Sources:** [src/Core/BitVector.fs:33]()

### Small vs. Big Value Optimization

The `BitVector` type uses two internal implementations:

- **`BitVectorSmall`**: For values ≤64 bits, stored as `uint64`, providing fast native operations
- **`BitVectorBig`**: For values >64 bits, stored as `bigint`, supporting arbitrary precision

Both implement the same `IBV` interface, ensuring operation type semantics are consistent regardless of value size.

**Sources:** [src/Core/BitVector.fs:285-289](), [src/Core/BitVector.fs:872-876]()

### Floating-Point Type Support

Floating-point operations support three precision levels:

- **32-bit**: Standard IEEE 754 single precision (`float32`)
- **64-bit**: Standard IEEE 754 double precision (`float64`)
- **80-bit**: Extended precision (x87 format), stored using custom encoding

Operations on unsupported floating-point sizes raise `ArithTypeMismatchException`.

**Sources:** [src/Core/BitVector.fs:52-72](), [src/Core/BitVector.fs:594-682]()

---

# Page: ISA Definitions

# ISA Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



This page documents the `ISA` type, which encapsulates the Instruction Set Architecture specification used throughout B2R2. The ISA type combines architecture, endianness, word size, and optional flags into a single immutable object that defines the target platform for binary analysis. This type is consumed by all Front-End components (parsers, lifters), Middle-End analysis passes, and Rear-End tools.

For information about the BinIR intermediate representation that ISA definitions target, see [BinIR: Intermediate Representation](#2.4). For architecture-specific lifting implementations, see [Intel Architecture Support](#3.2) and [Other Architecture Support](#3.3).

---

## ISA Type Structure

The `ISA` type is defined in [src/Core/ISA.fs:28-281]() as a class with four fundamental properties.

```mermaid
graph TB
    ISA["ISA Class"]
    Arch["Arch: Architecture<br/>CPU architecture type"]
    Endian["Endian: Endian<br/>Little or Big"]
    WordSize["WordSize: WordSize<br/>8/16/32/64/128/256 bits"]
    Flags["Flags: int<br/>Architecture-specific flags"]
    
    ISA --> Arch
    ISA --> Endian
    ISA --> WordSize
    ISA --> Flags
    
    Arch --> ArchEnum["Architecture enum:<br/>Intel, ARMv7, ARMv8,<br/>MIPS, EVM, Python,<br/>CIL, WASM, etc."]
    Endian --> EndianEnum["Endian enum:<br/>Little, Big"]
    WordSize --> WordSizeEnum["WordSize enum:<br/>Bit8, Bit16, Bit32,<br/>Bit64, Bit128, Bit256"]
    Flags --> FlagUsage["Used for CILKind<br/>and PythonVersion"]
```

**Properties:**
| Property | Type | Description |
|----------|------|-------------|
| `Arch` | `Architecture` | The CPU architecture (Intel, ARM, MIPS, etc.) |
| `Endian` | `Endian` | Byte ordering: `Endian.Little` or `Endian.Big` |
| `WordSize` | `WordSize` | Native word size in bits |
| `Flags` | `int` | Architecture-specific flags (used for CIL and Python versions) |

The ISA type also provides convenience properties `IsX86` and `IsX64` for checking Intel architectures [src/Core/ISA.fs:44-49]().

**Sources:** [src/Core/ISA.fs:28-42]()

---

## Architecture Enumeration

The `Architecture` enum defines the supported CPU architectures. While the enum definition is not shown in the provided files, it is referenced extensively in the ISA constructors [src/Core/ISA.fs:58-76]() and includes:

**Supported Architectures:**
- `Architecture.Intel` - x86/x86-64
- `Architecture.ARMv7` - ARM 32-bit (v7)
- `Architecture.ARMv8` - ARM 64-bit (AArch64) and 32-bit (AArch32)
- `Architecture.MIPS` - MIPS32/MIPS64
- `Architecture.PPC` - PowerPC
- `Architecture.RISCV` - RISC-V
- `Architecture.SPARC` - SPARC
- `Architecture.S390` - IBM System/390
- `Architecture.SH4` - SuperH 4
- `Architecture.PARISC` - PA-RISC
- `Architecture.AVR` - Atmel AVR (8-bit)
- `Architecture.TMS320C6000` - Texas Instruments DSP
- `Architecture.EVM` - Ethereum Virtual Machine
- `Architecture.Python` - Python bytecode
- `Architecture.WASM` - WebAssembly
- `Architecture.CIL` - Common Intermediate Language (.NET)
- `Architecture.UnknownISA` - Fallback for unrecognized architectures

**Sources:** [src/Core/ISA.fs:58-76](), [src/Core/ISA.fs:157-234]()

---

## Endianness and Word Size

```mermaid
graph LR
    subgraph "Endian Enum"
        LE["Endian.Little<br/>LSB at lowest address"]
        BE["Endian.Big<br/>MSB at lowest address"]
    end
    
    subgraph "WordSize Enum"
        W8["WordSize.Bit8<br/>AVR"]
        W16["WordSize.Bit16"]
        W32["WordSize.Bit32<br/>x86, ARMv7, MIPS32"]
        W64["WordSize.Bit64<br/>x86-64, ARMv8, MIPS64"]
        W128["WordSize.Bit128<br/>RISC-V"]
        W256["WordSize.Bit256<br/>EVM"]
    end
```

The `Endian` type specifies byte ordering for multi-byte values. The `WordSize` type specifies the native register width of the architecture. Different architectures support different combinations - for example, Intel is little-endian only, while MIPS supports both big and little endian [src/Core/ISA.fs:175-182]().

**Sources:** [src/Core/ISA.fs:34-38]()

---

## Architecture-Specific Flags

The `Flags` property enables architecture-specific metadata without extending the ISA type for each special case. Currently used for two purposes:

### CILKind Enumeration

```mermaid
graph LR
    CILKind["CILKind enum"]
    CILOnly["CILOnly = 0<br/>Platform-independent CIL"]
    CILx86["CILx86 = 1<br/>CIL for x86 target"]
    CILx64["CILx64 = 2<br/>CIL for x86-64 target"]
    
    CILKind --> CILOnly
    CILKind --> CILx86
    CILKind --> CILx64
```

The `CILKind` enum [src/Core/ISA.fs:284-290]() distinguishes between pure CIL bytecode and CIL compiled for specific native targets. This affects how certain operations are interpreted during analysis.

### PythonVersion Enumeration

```mermaid
graph LR
    PythonVersion["PythonVersion enum"]
    PythonVersion --> P38["Python308 = 308<br/>Python 3.8"]
    PythonVersion --> P39["Python309 = 309<br/>Python 3.9"]
    PythonVersion --> P310["Python310 = 310<br/>Python 3.10"]
    PythonVersion --> P311["Python311 = 311<br/>Python 3.11"]
    PythonVersion --> P312["Python312 = 312<br/>Python 3.12"]
    PythonVersion --> P313["Python313 = 313<br/>Python 3.13"]
    PythonVersion --> P314["Python314 = 314<br/>Python 3.14"]
    PythonVersion --> P315["Python315 = 315<br/>Python 3.15"]
```

The `PythonVersion` enum [src/Core/ISA.fs:293-309]() specifies the Python bytecode version, which is necessary because Python's bytecode format changes between versions.

**Sources:** [src/Core/ISA.fs:40-41](), [src/Core/ISA.fs:284-309]()

---

## ISA Construction

The ISA type provides multiple constructor overloads to accommodate different use cases. The constructors enforce architecture-specific constraints (e.g., Intel must be little-endian).

```mermaid
graph TB
    ISAConstr["ISA Constructors"]
    
    C1["ISA(arch, endian, wordSize, flags)<br/>Full specification"]
    C2["ISA(arch, endian, wordSize)<br/>No flags default: flags=0"]
    C3["ISA(arch)<br/>Use default endian and wordSize"]
    C4["ISA(arch, endian)<br/>Use default wordSize"]
    C5["ISA(arch, wordSize)<br/>Use default endian"]
    C6["ISA(cilKind: CILKind)<br/>Create CIL ISA"]
    C7["ISA(pythonVer: PythonVersion)<br/>Create Python ISA"]
    C8["ISA(isaName: string)<br/>Parse from string"]
    
    ISAConstr --> C1
    ISAConstr --> C2
    ISAConstr --> C3
    ISAConstr --> C4
    ISAConstr --> C5
    ISAConstr --> C6
    ISAConstr --> C7
    ISAConstr --> C8
    
    C1 --> Primary["Primary constructor<br/>src/Core/ISA.fs:28"]
    C2 --> Trampoline1["src/Core/ISA.fs:53"]
    C3 --> Defaults1["src/Core/ISA.fs:57-76"]
    C4 --> Defaults2["src/Core/ISA.fs:81-102"]
    C5 --> Defaults3["src/Core/ISA.fs:106-147"]
    C6 --> CILCtor["src/Core/ISA.fs:149-151"]
    C7 --> PythonCtor["src/Core/ISA.fs:153-155"]
    C8 --> StringCtor["src/Core/ISA.fs:157-234"]
```

### Default Values by Architecture

When using simplified constructors, default values are assigned based on architecture [src/Core/ISA.fs:58-76]():

| Architecture | Default Endian | Default WordSize |
|--------------|----------------|------------------|
| Intel | Little | 64-bit |
| ARMv7 | Little | 32-bit |
| ARMv8 | Little | 64-bit |
| MIPS | Big | 32-bit |
| PPC | Big | 32-bit |
| RISCV | Little | 64-bit |
| SPARC | Big | 64-bit |
| EVM | Big | 256-bit |
| AVR | Little | 8-bit |
| Python | Little | 32-bit (with Python312 flag) |

### String-based Construction

The string constructor [src/Core/ISA.fs:157-234]() accepts architecture names in various formats:

**Example Input Strings:**
```
"x86", "i386"           → Intel 32-bit
"x64", "x86-64", "amd64" → Intel 64-bit
"armv7", "armv7le"      → ARMv7 little-endian
"aarch64"               → ARMv8 64-bit
"mips32le"              → MIPS32 little-endian
"riscv64"               → RISC-V 64-bit
"evm"                   → Ethereum VM
"python3.12"            → Python 3.12
"cil-x64"               → CIL for x86-64
```

**Sources:** [src/Core/ISA.fs:53-234]()

---

## Active Patterns for Architecture Matching

The ISA module provides active patterns [src/Core/ISA.fs:312-433]() for convenient pattern matching against specific architectures. These patterns use F#'s struct options for performance.

```mermaid
graph TB
    ActivePatterns["ISA Active Patterns<br/>src/Core/ISA.fs:312-433"]
    
    Intel_Group["Intel Patterns"]
    ARM_Group["ARM Patterns"]
    MIPS_Group["MIPS Patterns"]
    Other_Group["Other Patterns"]
    
    ActivePatterns --> Intel_Group
    ActivePatterns --> ARM_Group
    ActivePatterns --> MIPS_Group
    ActivePatterns --> Other_Group
    
    Intel_Group --> X86["(|X86|_|)<br/>Intel 32-bit"]
    Intel_Group --> X64["(|X64|_|)<br/>Intel 64-bit"]
    Intel_Group --> Intel["(|Intel|_|)<br/>Any Intel"]
    
    ARM_Group --> ARMv7["(|ARMv7|_|)<br/>ARMv7"]
    ARM_Group --> ARM32["(|ARM32|_|)<br/>ARMv7 or ARMv8 32-bit"]
    ARM_Group --> AArch64["(|AArch64|_|)<br/>ARMv8 64-bit"]
    
    MIPS_Group --> MIPS["(|MIPS|_|)<br/>Any MIPS"]
    MIPS_Group --> MIPS32["(|MIPS32|_|)<br/>MIPS 32-bit"]
    MIPS_Group --> MIPS64["(|MIPS64|_|)<br/>MIPS 64-bit"]
    
    Other_Group --> PPC32["(|PPC32|_|)"]
    Other_Group --> RISCV64["(|RISCV64|_|)"]
    Other_Group --> SPARC["(|SPARC|_|)"]
    Other_Group --> EVM["(|EVM|_|)"]
    Other_Group --> Python["(|Python|_|)"]
    Other_Group --> WASM["(|WASM|_|)"]
```

### Usage Example

```fsharp
// Pattern matching with ISA
match isa with
| X86 -> (* Handle 32-bit Intel *)
| X64 -> (* Handle 64-bit Intel *)
| ARM32 -> (* Handle 32-bit ARM *)
| EVM -> (* Handle Ethereum VM *)
| _ -> (* Other architectures *)
```

The active patterns check both the `Arch` property and sometimes the `WordSize` property to distinguish variants (e.g., `X86` vs `X64`, or `ARM32` vs `AArch64`). They return `ValueSome()` for matches and `ValueNone` for non-matches, using struct options for efficiency [src/Core/ISA.fs:315-433]().

**Sources:** [src/Core/ISA.fs:312-433]()

---

## String Representation

The `ToString()` method [src/Core/ISA.fs:236-281]() converts an ISA object back to a canonical string representation. This method is used for debugging, logging, and display in tools.

```mermaid
graph LR
    ToString["ISA.ToString()"]
    
    ToString --> IntelStr["x86 or x86-64"]
    ToString --> ARMStr["armv7, armv7be,<br/>aarch32, aarch64, etc."]
    ToString --> MIPSStr["mips32, mips32le,<br/>mips64, mips64be"]
    ToString --> PythonStr["python3.8 through<br/>python3.15"]
    ToString --> CILStr["cil, cil-x86, cil-x64"]
    ToString --> OtherStr["sparc64, evm,<br/>wasm, etc."]
    
    IntelStr --> Check["Check WordSize<br/>Bit32 → 'x86'<br/>Bit64 → 'x86-64'"]
    ARMStr --> CheckARM["Check Arch + Endian<br/>+ WordSize combo"]
    PythonStr --> CheckFlag["Check Flags field<br/>for PythonVersion"]
    CILStr --> CheckFlag2["Check Flags field<br/>for CILKind"]
```

The string representation matches the format expected by the string constructor, enabling round-trip conversion: `ISA(isa.ToString())` reconstructs the original ISA.

**Sources:** [src/Core/ISA.fs:236-281]()

---

## ISA Usage Throughout B2R2

The ISA type is consumed pervasively throughout the framework. Here are the key integration points:

```mermaid
graph TB
    ISA["ISA Type"]
    
    subgraph "Front-End Components"
        BinHandle["BinHandle<br/>Uses ISA to initialize<br/>architecture-specific parsers"]
        LiftingUnit["LiftingUnit<br/>Dispatches to lifters<br/>based on ISA"]
        Lifters["Architecture Lifters<br/>Intel, ARM, MIPS, etc.<br/>Receive ISA"]
    end
    
    subgraph "Middle-End Components"
        CFGBuilder["CFG Builders<br/>Architecture-specific<br/>analysis based on ISA"]
        DataFlow["DataFlow Analysis<br/>Uses WordSize and Endian<br/>for value interpretation"]
        SSALifter["SSA Lifter<br/>Creates SSA form<br/>using ISA context"]
    end
    
    subgraph "Rear-End Tools"
        BinDump["BinDump<br/>Requires ISA for<br/>disassembly"]
        Assembler["Assembler<br/>Uses ISA to target<br/>specific architecture"]
        REPL["REPL<br/>Creates evaluation context<br/>with ISA"]
    end
    
    ISA --> BinHandle
    ISA --> LiftingUnit
    ISA --> Lifters
    ISA --> CFGBuilder
    ISA --> DataFlow
    ISA --> SSALifter
    ISA --> BinDump
    ISA --> Assembler
    ISA --> REPL
```

### Key Usage Examples

**1. Creating a BinHandle** (from any Front-End component):
```fsharp
let isa = ISA(Architecture.Intel, WordSize.Bit64)
let hdl = BinHandle(isa)
```
Source: [src/RearEnd/Repl/Program.fs:82]()

**2. Initializing the LowUIR Parser** (requires ISA for endianness and type context):
```fsharp
let parser = LowUIR.Parser(isa, regFactory, regFactory)
```
Sources: [src/RearEnd/Repl/Program.fs:88](), [src/RearEnd/Assembler/Program.fs:61]()

**3. Creating an Assembler** (targets specific ISA):
```fsharp
let asm = Assembler(isa, baseAddr)
```
Sources: [src/RearEnd/Assembler/Program.fs:53](), [src/RearEnd/Repl/Program.fs:84]()

**4. Accessing ISA Properties** (in analysis and lifting):
```fsharp
// Check endianness for load/store operations
AST.load isa.Endian typ addr
AST.store isa.Endian addr value

// Check word size for address calculations
let ptrSize = int isa.WordSize
```
Sources: [src/BinIR/LowUIR/Parser.fs:125](), [src/BinIR/LowUIR/Parser.fs:278]()

**Sources:** [src/RearEnd/Repl/Program.fs:82-88](), [src/RearEnd/Assembler/Program.fs:49-66](), [src/BinIR/LowUIR/Parser.fs:38-40]()

---

## ISA Construction in Practice

Different tools and components construct ISA objects using different strategies based on their context:

| Component | Construction Method | Rationale |
|-----------|---------------------|-----------|
| **BinHandle** | From binary file format metadata | Automatically detects architecture from ELF/PE/Mach-O headers |
| **Command-line tools** | From string argument (`--isa x86-64`) | User specifies target via CLI option |
| **REPL** | Default or from options | Interactive mode with sensible default (Intel x64) |
| **Assembler** | From mode specification | Either general mode or LowUIR mode with ISA |
| **Tests** | Direct constructor | Explicit ISA for reproducible test cases |

**Example from REPL:** The REPL tool uses `ReplOpts` which contains an ISA field, allowing users to specify the target architecture when launching the REPL [src/RearEnd/Repl/Program.fs:82-88]().

**Example from Parser Tests:** Test code explicitly constructs ISA with `ISA(Architecture.Intel)` to ensure consistent test behavior [src/BinIR.Tests/ParserTests.fs:45]().

**Sources:** [src/RearEnd/Repl/Program.fs:81-88](), [src/BinIR.Tests/ParserTests.fs:45](), [src/RearEnd/Assembler/Program.fs:47-58]()

---

# Page: BinIR: Intermediate Representation

# BinIR: Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/BinOpType.fs](src/BinIR/BinOpType.fs)
- [src/BinIR/CastKind.fs](src/BinIR/CastKind.fs)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/BinIR/RelOpType.fs](src/BinIR/RelOpType.fs)
- [src/BinIR/UnOpType.fs](src/BinIR/UnOpType.fs)
- [src/Core/BitVector.fs](src/Core/BitVector.fs)
- [src/Core/Endian.fs](src/Core/Endian.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/Core/RegisterID.fs](src/Core/RegisterID.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



This page documents B2R2's intermediate representation (IR) layer, which provides an abstract representation of machine instructions for analysis and transformation. BinIR defines two primary forms: **LowUIR** (Low-level Unified Intermediate Representation), a platform-independent representation of lifted machine code, and **SSA** (Static Single Assignment), a refined form used for advanced dataflow analysis.

For information about the fundamental value types used in expressions, see [BitVector and Value Representation](#2.1). For details on architecture definitions that guide lifting, see [ISA Definitions](#2.3).

## Overview and Architecture

BinIR serves as the core abstraction layer between the Front-End (instruction lifting) and Middle-End (analysis). Machine instructions are first lifted to LowUIR statements, which can then be optionally transformed into SSA form for more precise analysis.

```mermaid
graph TD
    subgraph "BinIR Layer"
        OpTypes["Operation Types<br/>BinOpType, UnOpType<br/>RelOpType, CastKind"]
        
        subgraph "LowUIR Form"
            LExpr["LowUIR.Expr<br/>Num, Var, Load, Extract<br/>BinOp, UnOp, RelOp, Cast, etc."]
            LStmt["LowUIR.Stmt<br/>Put, Store, Jmp, CJmp<br/>InterJmp, SideEffect, etc."]
            LSupport["Supporting Types<br/>Label, SideEffect<br/>InterJmpKind"]
        end
        
        subgraph "SSA Form"
            SSAVar["SSA.Variable<br/>RegVar, TempVar<br/>StackVar, MemVar"]
            SSAExpr["SSA.Expr<br/>Num, Var, Load<br/>BinOp, UnOp, etc."]
            SSAStmt["SSA.Stmt<br/>Def, Phi, Jmp<br/>CJmp, InterJmp, etc."]
        end
        
        subgraph "Utilities"
            Parser["LowUIR.Parser<br/>Text to AST"]
            PP["PrettyPrinter<br/>AST to Text"]
            TC["TypeCheck<br/>Type verification"]
        end
    end
    
    OpTypes --> LExpr
    OpTypes --> SSAExpr
    LExpr --> LStmt
    LSupport --> LStmt
    
    SSAVar --> SSAExpr
    SSAExpr --> SSAStmt
    
    LStmt -.->|"SSA Transformation"| SSAStmt
    
    Parser --> LStmt
    LStmt --> PP
    SSAStmt --> PP
    TC --> LStmt
```

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:11-32]()

## Operation Types

BinIR defines four categories of operations that form the building blocks of expressions:

| Type | File | Operations |
|------|------|------------|
| **BinOpType** | [src/BinIR/BinOpType.fs]() | Integer arithmetic (ADD, SUB, MUL, DIV, SDIV, MOD, SMOD), bitwise (AND, OR, XOR, SHL, SHR, SAR), floating-point (FADD, FSUB, FMUL, FDIV, FPOW, FLOG), and structural (CONCAT, APP) |
| **UnOpType** | [src/BinIR/UnOpType.fs]() | Unary negation (NEG), bitwise NOT, floating-point functions (FSQRT, FCOS, FSIN, FTAN, FATAN) |
| **RelOpType** | [src/BinIR/RelOpType.fs]() | Unsigned comparisons (EQ, NEQ, GT, GE, LT, LE), signed comparisons (SGT, SGE, SLT, SLE), floating-point comparisons (FEQ, FNEQ, FGT, FGE, FLT, FLE) |
| **CastKind** | [src/BinIR/CastKind.fs]() | Sign/zero extension (SignExt, ZeroExt), integer-float conversions (SIntToFloat, UIntToFloat), float-integer with rounding (FtoIRound, FtoICeil, FtoIFloor, FtoITrunc), float-float conversions (FloatCast, FtoFRound, FtoFCeil, FtoFFloor, FtoFTrunc) |

Each operation type provides `toString` and `ofString` functions for serialization, using operator symbols like `"+"`, `"-"`, `"?/"` (signed division), `"?>>"` (signed shift right), etc.

**Sources:** [src/BinIR/BinOpType.fs:27-120](), [src/BinIR/UnOpType.fs:27-75](), [src/BinIR/RelOpType.fs:27-111](), [src/BinIR/CastKind.fs:27-116]()

## LowUIR: Expression Language

LowUIR expressions (`LowUIR.Expr`) represent computations that produce values. The expression AST is defined in [src/BinIR/LowUIR/Expr.fs]().

### Expression Types

```mermaid
graph LR
    subgraph "LowUIR Expression Types"
        Num["Num<br/>BitVector constant"]
        Var["Var<br/>Register variable<br/>(RegType, RegisterID, string)"]
        TmpVar["TmpVar<br/>Temporary variable<br/>(RegType, int)"]
        PCVar["PCVar<br/>Program counter<br/>(RegType, string)"]
        
        UnOp["UnOp<br/>Unary operation<br/>(UnOpType, Expr)"]
        BinOp["BinOp<br/>Binary operation<br/>(BinOpType, Expr, Expr)"]
        RelOp["RelOp<br/>Relational operation<br/>(RelOpType, Expr, Expr)"]
        
        Load["Load<br/>Memory read<br/>(Endian, RegType, Expr)"]
        Store["Store (in Stmt)<br/>Memory write"]
        
        Ite["Ite<br/>Conditional expression<br/>(Expr, Expr, Expr)"]
        Cast["Cast<br/>Type conversion<br/>(CastKind, RegType, Expr)"]
        Extract["Extract<br/>Bit slice<br/>(Expr, RegType, int)"]
        
        Undef["Undefined<br/>Undefined value<br/>(RegType, string)"]
    end
```

Key expression constructors:
- **Num**: Wraps a `BitVector` constant value
- **Var**: Named register with `RegisterID`, type, and name
- **TmpVar**: Temporary variable with type and numeric ID
- **Load**: Memory read at address expression with endianness and type
- **BinOp/UnOp/RelOp**: Arithmetic and logical operations
- **Ite**: Ternary conditional `(condition ? true_expr : false_expr)`
- **Cast**: Type conversions between integer/float representations
- **Extract**: Extracts bit range `[n:pos]` from an expression
- **Undefined**: Represents undefined behavior with a comment string

**Sources:** [src/BinIR/LowUIR/Expr.fs]() (specific line numbers not visible but references in Parser.fs)

## LowUIR: Statement Language

LowUIR statements (`LowUIR.Stmt`) represent side-effecting operations and control flow. The statement AST is defined in [src/BinIR/LowUIR/Stmt.fs]().

### Statement Types

```mermaid
graph TD
    subgraph "LowUIR Statement Types"
        Put["Put<br/>Register assignment<br/>(Var, Expr)"]
        Store["Store<br/>Memory write<br/>(Endian, Expr, Expr)"]
        
        Jmp["Jmp<br/>Unconditional jump<br/>(Expr)"]
        CJmp["CJmp<br/>Conditional jump<br/>(Expr, Expr, Expr)"]
        InterJmp["InterJmp<br/>Indirect/computed jump<br/>(Expr, InterJmpKind)"]
        InterCJmp["InterCJmp<br/>Conditional indirect jump<br/>(Expr, Expr, Expr)"]
        
        SideEffect["SideEffect<br/>Side effects<br/>(SideEffect type)"]
        
        ISMark["ISMark<br/>Instruction start marker<br/>(Addr, uint32)"]
        IEMark["IEMark<br/>Instruction end marker<br/>(uint32)"]
        LMark["LMark<br/>Label marker<br/>(Label)"]
    end
    
    Put --> |"dest"| Var
    Put --> |"src"| Expr
    Store --> |"addr"| Expr
    Store --> |"value"| Expr
    
    Jmp --> |"target"| Expr
    CJmp --> |"cond/true/false"| Expr
```

Statement categories:
- **Assignment**: `Put` for register assignment, `Store` for memory writes
- **Control Flow**: `Jmp` (unconditional), `CJmp` (conditional), `InterJmp` (indirect with `InterJmpKind.Base` or `InterJmpKind.IsCall`), `InterCJmp` (conditional indirect)
- **Markers**: `ISMark`/`IEMark` delimit instruction boundaries with address and length; `LMark` marks jump targets with `Label` containing symbol name, ID, and address
- **Side Effects**: `SideEffect` represents special operations like system calls, exceptions, interrupts, locks, fences, etc.

**Sources:** [src/BinIR/LowUIR/Stmt.fs](), [src/BinIR/Label.fs](), [src/BinIR/SideEffect.fs](), [src/BinIR/InterJmpKind.fs]()

## SideEffect Types

The `SideEffect` discriminated union represents operations with external effects beyond register/memory state:

| SideEffect | Description |
|------------|-------------|
| `Breakpoint` | Software breakpoint |
| `ClockCounter` | Read performance counter |
| `Fence` | Memory fence/barrier |
| `Delay` | Delay slot |
| `Terminate` | Program termination |
| `Interrupt n` | Hardware interrupt with number |
| `Exception s` | Exception with name |
| `Lock` | Atomic lock prefix |
| `ProcessorID` | Read CPU ID |
| `SysCall` | System call |
| `UndefinedInstr` | Undefined instruction |
| `UnsupportedFP` | Unsupported floating-point |
| `UnsupportedPrivInstr` | Privileged instruction |
| `UnsupportedFAR` | Unsupported feature |
| `UnsupportedExtension` | CPU extension not supported |

**Sources:** [src/BinIR/SideEffect.fs]()

## SSA Form

The SSA (Static Single Assignment) representation is a transformed version of LowUIR where each variable is assigned exactly once. This form enables more precise dataflow analysis by making def-use chains explicit through variable renaming and Phi functions.

### SSA Variable Types

```mermaid
graph TD
    subgraph "SSA Variable Hierarchy"
        SSAVar["SSA.Variable"]
        
        RegVar["RegVar<br/>Physical register<br/>(RegisterID, string, int)"]
        TempVar["TempVar<br/>Temporary<br/>(int, int)"]
        StackVar["StackVar<br/>Stack location<br/>(int64, RegType, int)"]
        MemVar["MemVar<br/>Memory location<br/>(int)"]
        
        SSAVar --> RegVar
        SSAVar --> TempVar
        SSAVar --> StackVar
        SSAVar --> MemVar
    end
    
    RegVar --> |"ID, name, version"| RegVarInfo["RegisterID<br/>string name<br/>int version"]
    TempVar --> |"ID, version"| TempVarInfo["int id<br/>int version"]
    StackVar --> |"offset, type, version"| StackVarInfo["int64 offset<br/>RegType<br/>int version"]
```

SSA variables extend LowUIR variables with **version numbers** to ensure single assignment:
- **RegVar**: Physical register with `RegisterID`, name, and version number
- **TempVar**: Temporary variable with ID and version
- **StackVar**: Stack location identified by offset, type, and version (result of stack promotion)
- **MemVar**: Abstract memory location with version (for memory SSA)

**Sources:** [src/BinIR/SSA/Variable.fs]()

### SSA Statements

```mermaid
graph TD
    subgraph "SSA Statement Types"
        Def["Def<br/>Variable definition<br/>(Variable, Expr)"]
        Phi["Phi<br/>Phi function<br/>(Variable, Expr array)"]
        
        Jmp["Jmp<br/>Jump<br/>(Expr)"]
        CJmp["CJmp<br/>Conditional jump<br/>(Expr, Expr, Expr)"]
        InterJmp["InterJmp<br/>Indirect jump<br/>(Expr, Expr, InterJmpKind)"]
        InterCJmp["InterCJmp<br/>Conditional indirect<br/>(Expr, Expr, Expr, Expr)"]
        
        SideEffect["SideEffect<br/>Side effects"]
        LMark["LMark<br/>Label marker"]
    end
    
    Def --> |"assigns to"| Variable["SSA.Variable"]
    Phi --> |"merges"| Variable
    Phi --> |"from predecessors"| ExprArray["Expr[]"]
```

Key SSA statement types:
- **Def**: Assigns an expression to an SSA variable (replaces LowUIR `Put`)
- **Phi**: Merges values from multiple control flow predecessors at join points
- **Control Flow**: Similar to LowUIR but with SSA-form expressions
- **SideEffect/LMark**: Unchanged from LowUIR

The SSA transformation is performed by the SSALifter (see [SSA Transformation](#4.3.2) documentation).

**Sources:** [src/BinIR/SSA/Stmt.fs](), [src/BinIR/SSA/Expr.fs]()

## LowUIR Parser

The `LowUIR.Parser` class provides parsing from textual representation to LowUIR AST, enabling tools like the REPL and assembler to work with human-readable IR.

### Parser Architecture

```mermaid
graph LR
    subgraph "Parser Components"
        Input["Text Input"]
        FParsec["FParsec Library<br/>Parser combinators"]
        
        ExprParser["Expression Parser<br/>pExpr, pOps"]
        StmtParser["Statement Parser<br/>pStatement"]
        
        TypeCheck["TypeCheck.stmt<br/>Type verification"]
        
        Output["Stmt array"]
    end
    
    Input --> FParsec
    FParsec --> ExprParser
    FParsec --> StmtParser
    ExprParser --> StmtParser
    StmtParser --> TypeCheck
    TypeCheck --> Output
    
    subgraph "Dependencies"
        ISA["ISA<br/>Architecture info"]
        RegNameAccessor["IRegisterNameAccessor<br/>Name lookup"]
        RegVarAccessor["IRegisterVarAccessor<br/>Variable creation"]
    end
    
    ISA --> ExprParser
    RegNameAccessor --> ExprParser
    RegVarAccessor --> ExprParser
```

Parser capabilities:
- **Expressions**: Parses numbers (hex/binary/decimal), registers, temporaries, operators, loads, casts, extracts, undefined values
- **Statements**: Parses assignments, stores, jumps, conditional jumps, indirect jumps, side effects, markers, labels
- **Operator Precedence**: Uses FParsec's `OperatorPrecedenceParser` with proper associativity
- **Type Inference**: Infers expression types and validates type consistency
- **Error Handling**: Provides detailed error messages with line context

Example parser usage:
```fsharp
let parser = LowUIR.Parser(isa, regNameAccessor, regVarAccessor)
let result = parser.Parse "R := 0x1:I64 + R[0:31]"
```

**Sources:** [src/BinIR/LowUIR/Parser.fs:35-402]()

### Parser Syntax Reference

| Construct | Syntax Example | Description |
|-----------|----------------|-------------|
| Assignment | `R := 0x42:I64` | Register assignment |
| Temporary | `T_1:I32 := RAX + 1` | Temporary variable |
| Load | `[RSP]:I64` | Memory load |
| Store | `[RSP] := RAX` | Memory store |
| Extract | `RAX[31:0]` | Bit extraction |
| Cast | `zext:I64(EAX)` | Type cast |
| Binary Op | `RAX + RBX`, `RAX << 2` | Arithmetic/bitwise |
| Relational | `RAX > 0`, `RAX ?< RBX` | Comparisons |
| Conditional | `CF ? 1 : 0` | Ternary operator |
| Jump | `jmp target` | Unconditional jump |
| Cond Jump | `if ZF then jmp t else jmp f` | Conditional jump |
| Indirect | `ijmp RAX` | Indirect jump |
| Side Effect | `!! syscall` | System call |
| Label | `:label_name` | Label definition |
| ISMark | `(0x401000) {` | Instruction start |
| IEMark | `} // 4` | Instruction end (4 bytes) |
| Undefined | `?? (explanation text)` | Undefined value |

**Sources:** [src/BinIR/LowUIR/Parser.fs:45-371]()

## Type System and Type Checking

BinIR includes a type checking system to ensure well-formedness of IR statements. All expressions have a `RegType` representing their bit width.

### Type Checking Rules

The `TypeCheck` module in [src/BinIR/LowUIR/TypeCheck.fs]() validates:
- **Assignment**: Destination and source types must match
- **Binary Operations**: Both operands must have the same type
- **Memory Operations**: Address expressions must match pointer width
- **Casts**: Source and target types must be compatible with cast kind
- **Conditionals**: Condition must be 1-bit (boolean)

The parser integrates type checking at parse time, rejecting ill-typed statements.

**Sources:** [src/BinIR/LowUIR/TypeCheck.fs](), [src/BinIR/LowUIR/Parser.fs:355-357]()

## Hash Consing and Optimization

BinIR uses hash consing to share identical sub-expressions and reduce memory usage. The `HashConsingInfo` type tracks hash values for efficient equality checking and deduplication.

The `ValueOptimizer` in [src/BinIR/LowUIR/ValueOptimizer.fs]() performs constant folding and algebraic simplifications during expression construction.

**Sources:** [src/BinIR/HashConsingInfo.fs](), [src/BinIR/LowUIR/ValueOptimizer.fs]()

## Pretty Printing

The `PrettyPrinter` module provides functions to convert BinIR AST back to textual representation for debugging and display purposes.

```fsharp
// Convert expression to string
let exprStr = PrettyPrinter.ToString(expr)

// Convert statement to string  
let stmtStr = PrettyPrinter.ToString(stmt)
```

The output format matches the parser syntax, enabling round-trip conversion.

**Sources:** [src/BinIR/PrettyPrint.fs]()

## Integration with Tools

BinIR is used throughout B2R2's tooling:

### Assembler Tool

The assembler ([src/RearEnd/Assembler/Program.fs]()) operates in two modes:
- **GeneralMode**: Assembles machine instructions and displays LowUIR
- **LowUIRMode**: Directly parses and evaluates LowUIR statements

```fsharp
let uirParser = LowUIR.Parser(isa, regFactory, regFactory)
match uirParser.Parse input with
| Ok stmts -> Array.iter (PrettyPrinter.ToString >> printfn "%s") stmts
| Error msg -> printfn "Error: %s" msg
```

**Sources:** [src/RearEnd/Assembler/Program.fs:59-66]()

### REPL Tool

The REPL ([src/RearEnd/Repl/Program.fs]()) allows interactive execution of both machine instructions and LowUIR statements:

```fsharp
let binParser = GroundWork.CreateParser(reader, isa)
let uirParser = LowUIR.Parser(isa, regFactory, regFactory)

match state.CurrentParser with
| LowUIRParser -> uirParser.Parse(input.Trim())
| _ -> lift asm builder binParser asm.StartAddress input
```

Users can switch between parsing modes to work with either assembly or LowUIR syntax.

**Sources:** [src/RearEnd/Repl/Program.fs:50-58](), [src/RearEnd/Repl/Program.fs:82-91]()

## Testing

BinIR includes comprehensive tests in [src/BinIR.Tests/]():
- **BinIRTests.fs**: Tests for core expression and statement construction
- **PpTests.fs**: Pretty-printing round-trip tests
- **ParserTests.fs**: Parser functionality tests with sample inputs

Example test structure:
```fsharp
let p = Parser(ISA Architecture.Intel, regNameAccessor, regVarAccessor)
let result = p.Parse "R := 0x1:I64" |> get |> Array.head
let expected = AST.put (AST.var 64<rt> regID "R") (AST.num bv)
Assert.AreEqual<Stmt>(expected, result)
```

**Sources:** [src/BinIR.Tests/ParserTests.fs:31-76](), [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj:7-10]()

---

# Page: Front-End: Binary Parsing and Lifting

# Front-End: Binary Parsing and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [scripts/genOpcode.fsx](scripts/genOpcode.fsx)
- [scripts/intelVEXOpCodes.fsx](scripts/intelVEXOpCodes.fsx)
- [src/FrontEnd/Intel/IntelSupportedOpcodes.txt](src/FrontEnd/Intel/IntelSupportedOpcodes.txt)

</details>



## Purpose and Scope

This page documents B2R2's Front-End layer, which provides the foundation for binary analysis by parsing executable file formats and lifting machine instructions into an intermediate representation. The Front-End is responsible for:

- Parsing binary file formats (ELF, PE, Mach-O, WebAssembly) into structured metadata
- Disassembling machine code from multiple CPU architectures
- Lifting native instructions to BinIR (LowUIR), B2R2's intermediate representation
- Providing unified access to binary contents via the `BinHandle` abstraction

For information about BinIR and the intermediate representation types, see [BinIR: Intermediate Representation](#2.4). For analysis capabilities built on top of the Front-End, see [Middle-End: Analysis Components](#4). For command-line tools that utilize the Front-End, see [Rear-End: Tools and Utilities](#5).

---

## Core Front-End Architecture

The Front-End is organized around three primary abstractions that work together to provide unified access to binaries across different file formats and CPU architectures.

```mermaid
graph TB
    subgraph "User Entry Points"
        BH[BinHandle]
        LU[LiftingUnit]
    end
    
    subgraph "File Format Layer"
        BP[BinFile Parsers]
        ELF[ELFFileInfo]
        PE[PEFileInfo]
        MACHO[MachFileInfo]
        WASM[WasmFileInfo]
        
        BP --> ELF
        BP --> PE
        BP --> MACHO
        BP --> WASM
    end
    
    subgraph "Architecture Layer"
        ISA[ISA Type]
        ARCH[Architecture Enum]
        PARSERS[Instruction Parsers]
        LIFTERS[Instruction Lifters]
        
        ISA --> ARCH
        ISA --> PARSERS
        ISA --> LIFTERS
    end
    
    subgraph "Output"
        INS[Instruction]
        LOWUIR[LowUIR Statements]
    end
    
    BH --> BP
    BH --> ISA
    BH --> LU
    LU --> PARSERS
    LU --> LIFTERS
    PARSERS --> INS
    LIFTERS --> LOWUIR
```

**Sources:** [README.md:50-54](), Diagram 1 from system architecture

### BinHandle: Unified Binary Interface

`BinHandle` serves as the primary entry point for interacting with binaries. It abstracts away differences between file formats and provides consistent APIs for accessing binary contents, metadata, and instruction lifting capabilities.

**Key responsibilities:**
- Loading binary files from disk or byte arrays
- Exposing file format metadata (headers, sections, symbols, relocations)
- Creating `LiftingUnit` instances for instruction parsing/lifting
- Managing ISA (Instruction Set Architecture) information
- Providing address translation and memory access methods

**Sources:** [README.md:258-266](), Diagram 1 from system architecture

### ISA Type: Architecture Specification

The `ISA` type encapsulates all architecture-specific information required for parsing and lifting instructions. It is consumed by all architecture-specific components.

| Property | Type | Description |
|----------|------|-------------|
| Architecture | `Architecture` enum | CPU architecture (Intel, ARM, MIPS, EVM, etc.) |
| Endianness | `Endian` enum | Little or Big endian |
| WordSize | `WordSize` enum | Native word size (8/16/32/64/256 bits) |

The `ISA` type provides active patterns for architecture matching, enabling convenient architecture-specific code paths:

```fsharp
match isa with
| IntelArch -> (* Intel-specific logic *)
| ARMArch -> (* ARM-specific logic *)
| _ -> (* Generic logic *)
```

**Sources:** [README.md:260](), Diagram 5 from system architecture

### LiftingUnit: Instruction Processing Pipeline

`LiftingUnit` provides methods for parsing and lifting individual instructions. It is created by `BinHandle` and configured for the binary's specific ISA.

**Primary methods:**
- `ParseInstruction(addr)`: Parse a single instruction at the given address
- `LiftInstruction(ins)`: Lift an `Instruction` to LowUIR statements
- `ParseAndLift(addr)`: Combined parse and lift operation

**Sources:** [README.md:263-265](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557]()

---

## Binary File Format Support

B2R2 supports four major executable file formats through format-specific parser implementations. Each parser extracts metadata including headers, sections, segments, symbols, and relocations.

```mermaid
graph LR
    subgraph "Format Parsers"
        ELFP["ELFFileInfo<br/>(ELF32/ELF64)"]
        PEP["PEFileInfo<br/>(PE32/PE32+)"]
        MACHOP["MachFileInfo<br/>(Mach-O 32/64)"]
        WASMP["WasmFileInfo"]
    end
    
    subgraph "Metadata Extracted"
        HEADERS["Headers<br/>(Entry point, flags, etc.)"]
        SECTIONS["Sections<br/>(Code, data, BSS, etc.)"]
        SYMBOLS["Symbols<br/>(Functions, globals)"]
        RELOCS["Relocations<br/>(Dynamic linking info)"]
        EXFRAME["Exception Frames<br/>(Unwinding info)"]
    end
    
    ELFP --> HEADERS
    PEP --> HEADERS
    MACHOP --> HEADERS
    WASMP --> HEADERS
    
    ELFP --> SECTIONS
    PEP --> SECTIONS
    MACHOP --> SECTIONS
    WASMP --> SECTIONS
    
    ELFP --> SYMBOLS
    PEP --> SYMBOLS
    MACHOP --> SYMBOLS
    
    ELFP --> RELOCS
    PEP --> RELOCS
    MACHOP --> RELOCS
    
    ELFP --> EXFRAME
```

### ELF (Executable and Linkable Format)

Supports both 32-bit and 64-bit ELF binaries. The parser handles:
- Program headers (segments for loading)
- Section headers (code, data, BSS sections)
- Symbol tables (static and dynamic)
- Relocation entries
- Exception frame information (DWARF CFI)
- PLT/GOT for dynamic linking

**Sources:** [README.md:53-54](), [CHANGELOG.md:88-89]()

### PE (Portable Executable)

Supports Windows PE32 and PE32+ formats. The parser handles:
- DOS and PE headers
- Section headers
- Import/Export tables
- Delayed import directory
- Relocation tables
- Resource sections

**Sources:** [README.md:53-54](), [CHANGELOG.md:149]()

### Mach-O (Mach Object)

Supports macOS/iOS Mach-O 32-bit and 64-bit formats, including fat binaries (universal binaries containing multiple architectures).

**Sources:** [README.md:53-54](), [CHANGELOG.md:196]()

### WebAssembly

Supports WebAssembly binary format (.wasm files).

**Sources:** [README.md:54](), [CHANGELOG.md:83]()

---

## Supported Architectures

B2R2 provides instruction parsing and lifting for 15+ CPU architectures with varying levels of completeness. The table below summarizes support status based on implemented features.

| Architecture | Instruction Parsing | Disassembly | Lifting | CFG Recovery | Assembly |
|-------------|---------------------|-------------|---------|--------------|----------|
| **Intel x86/x64** | Full (1500+ opcodes) | Full | Full | Full | Full |
| **ARM32** | Full | Full | Full | Partial | - |
| **ARM64 (AArch64)** | Full | Full | Full | Partial | - |
| **MIPS32/64** | Full | Full | Full | Partial | - |
| **EVM** | Full | Full | Full | Full (specialized) | - |
| **RISC-V** | Full | Full | Full | Partial | - |
| **SPARC** | Full | Full | Full | Partial | - |
| **PowerPC (PPC32)** | Full | Full | Full | Partial | - |
| **AVR** | Full | Full | Full | Partial | - |
| **TMS320C6000** | Full | Full | - | Partial | - |
| **PA-RISC** | Full | Full | - | Partial | - |
| **SH4** | Full | Full | - | Partial | - |
| **S390/S390x** | Full | Full | - | Partial | - |

**Sources:** [README.md:61-206]()

---

## Instruction Parsing and Lifting Pipeline

The process of converting raw bytes to BinIR involves multiple stages coordinated by `BinHandle` and `LiftingUnit`.

```mermaid
graph TB
    subgraph "Input"
        BYTES["Binary Bytes<br/>(Memory or File)"]
        ADDR["Address"]
    end
    
    subgraph "Stage 1: Parsing"
        PARSER["Architecture Parser<br/>(IntelParser, ARMParser, etc.)"]
        DECODE["Instruction Decode<br/>(Opcode, operands, prefixes)"]
    end
    
    subgraph "Stage 2: Instruction Object"
        INS["Instruction Type<br/>- Address<br/>- Opcode<br/>- Operands<br/>- Length<br/>- Mode flags"]
    end
    
    subgraph "Stage 3: Lifting"
        LIFTER["Architecture Lifter<br/>(IntelLifter, ARMLifter, etc.)"]
        IRGEN["LowUIR Generation<br/>(Expr, Stmt sequences)"]
    end
    
    subgraph "Output"
        LOWUIR["LowUIR Statements<br/>- Put (register writes)<br/>- Store (memory writes)<br/>- Jmp (control flow)<br/>- SideEffect (special ops)"]
    end
    
    BYTES --> PARSER
    ADDR --> PARSER
    PARSER --> DECODE
    DECODE --> INS
    INS --> LIFTER
    LIFTER --> IRGEN
    IRGEN --> LOWUIR
```

### Parsing Stage

The parser reads bytes from the specified address and decodes them into an `Instruction` object. Architecture-specific parsers handle:
- Variable-length instruction decoding (e.g., x86)
- Fixed-length instruction decoding (e.g., ARM, MIPS)
- Prefix handling (e.g., x86 REX, VEX, EVEX prefixes)
- Mode switching (e.g., ARM/Thumb transitions)
- Operand extraction and type identification

**Sources:** [README.md:263-264]()

### Lifting Stage

The lifter translates the parsed `Instruction` into a sequence of LowUIR statements. This process:
- Maps opcode semantics to LowUIR operations
- Converts architecture-specific registers to `RegisterID` values
- Generates intermediate temporary variables as needed
- Handles implicit operations (e.g., flag updates, stack adjustments)
- Produces side effects (e.g., system calls, exceptions)

**Sources:** [README.md:265](), Diagram 3 from system architecture

---

## Intel Architecture: Detailed Implementation

Intel x86/x64 receives the most comprehensive support in B2R2, with full instruction parsing, lifting, and assembly capabilities. The implementation handles over 1500 instructions including legacy, SSE, AVX, and AVX-512 instruction sets.

```mermaid
graph TB
    subgraph "Opcode Organization"
        OPCODES["IntelSupportedOpcodes.txt<br/>(Human-readable list)"]
        SCRIPT["genOpcode.fsx<br/>(Code generator)"]
        ENUM["Opcode Enum<br/>(~1500 values)"]
        
        OPCODES --> SCRIPT
        SCRIPT --> ENUM
    end
    
    subgraph "VEX Prefix Handling"
        VEXSCRIPT["intelVEXOpCodes.fsx<br/>(VEX mapping generator)"]
        VEXTABLES["VEX Opcode Tables<br/>(opNor vs opVex)"]
        
        VEXSCRIPT --> VEXTABLES
    end
    
    subgraph "Parser Components"
        PARSER["IntelParser"]
        PREFIXES["Prefix Decoder<br/>(REX, VEX, EVEX)"]
        MODRM["ModR/M + SIB<br/>Decoder"]
        OPERANDS["Operand Extractor"]
    end
    
    subgraph "Lifter Components"
        LIFTER["IntelLifter"]
        REGEXPRS["IntelRegisterExpressions<br/>(x86/x64 registers)"]
        SEMFUNCS["Semantic Functions<br/>(Per-opcode lifting)"]
    end
    
    ENUM --> PARSER
    VEXTABLES --> PARSER
    PARSER --> PREFIXES
    PREFIXES --> MODRM
    MODRM --> OPERANDS
    
    PARSER --> LIFTER
    REGEXPRS --> LIFTER
    LIFTER --> SEMFUNCS
```

### Opcode Definition System

Intel opcodes are maintained in a human-readable text file and converted to F# enums via code generation:

1. **[src/FrontEnd/Intel/IntelSupportedOpcodes.txt]()**: Contains opcode names and descriptions (1557 lines)
2. **[scripts/genOpcode.fsx]()**: F# script that parses the text file and generates enum definitions
3. **Generated Opcode enum**: Assigns numeric values to each opcode

Example entries from `IntelSupportedOpcodes.txt`:
```
/// ASCII Adjust After Addition.
AAA
/// ASCII Adjust AX Before Division.
AAD
/// Unsigned integer add with carry.
ADCX
```

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557](), [scripts/genOpcode.fsx:1-51]()

### VEX Prefix Support

VEX (Vector Extensions) and EVEX (Enhanced VEX) prefixes enable extended instruction encodings for SIMD operations. B2R2 handles prefix-based variants through lookup tables:

- **opNor tables**: Non-VEX instruction mappings
- **opVex tables**: VEX-prefixed instruction mappings
- **opEVex tables**: EVEX-prefixed instruction mappings

The [scripts/intelVEXOpCodes.fsx]() script generates these tables as packed 64-bit integers where each 16-bit segment represents an opcode variant for different prefix combinations (None, 66h, F3h, F2h).

Example from VEX opcode mapping:
```fsharp
("opNor0F10", [| Opcode.MOVUPS; Opcode.MOVUPD;
                 Opcode.MOVSS; Opcode.MOVSD |])
("opVex0F10Mem", [| Opcode.VMOVUPS; Opcode.VMOVUPD;
                    Opcode.VMOVSS; Opcode.VMOVSD |])
```

This allows the parser to select the correct opcode based on:
- Presence of VEX/EVEX prefix
- Memory vs. register operands
- Mandatory prefix (66h, F2h, F3h)

**Sources:** [scripts/intelVEXOpCodes.fsx:1-724](), Diagram 6 from system architecture

### Instruction Set Coverage

The Intel lifter supports:
- **x86-32 and x86-64**: All general-purpose, FPU, MMX instructions
- **SSE/SSE2/SSE3/SSSE3/SSE4**: Streaming SIMD extensions
- **AVX/AVX2**: 256-bit vector operations
- **AVX-512**: 512-bit vector operations with opmask registers
- **BMI/BMI2**: Bit manipulation instructions
- **AES-NI**: Hardware AES acceleration
- **SHA**: Hardware SHA acceleration
- **MPX**: Memory protection extensions
- **CET**: Control-flow enforcement technology

**Sources:** [README.md:72-87](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557]()

---

## Architecture-Specific Features

### ARM Mode Switching

ARM architectures support multiple instruction sets that can be switched at runtime:
- **ARM mode**: 32-bit fixed-length instructions
- **Thumb mode**: 16-bit (and some 32-bit) variable-length instructions
- **Thumb-2**: Enhanced Thumb mode with broader instruction support

The parser tracks mode state and selects appropriate decoding logic. Mode switches occur via:
- `BX` (Branch and Exchange) instructions
- `BLX` (Branch with Link and Exchange) instructions
- Exception returns that restore processor mode

**Sources:** Diagram 6 from system architecture, [CHANGELOG.md:176]()

### EVM Specialized Analysis

Ethereum Virtual Machine (EVM) bytecode requires specialized handling due to its unique characteristics:
- Stack-based architecture (no registers)
- Dynamic jump targets computed at runtime
- Shared code regions (library patterns)
- Function entry detection via heuristics

B2R2 provides EVM-specific CFG recovery that uses path-sensitive dataflow analysis to identify function boundaries and resolve computed jumps. See [EVM-Specific Analysis](#4.4) for details.

**Sources:** [README.md:126-132](), Diagram 6 from system architecture

### MIPS Instruction Variants

MIPS supports multiple instruction set variants:
- MIPS32/MIPS64: Base instruction sets
- MIPS16: Compressed 16-bit instructions (similar to ARM Thumb)
- microMIPS: Reduced-size instruction encoding

**Sources:** [README.md:108-123](), [CHANGELOG.md:7]()

### WebAssembly Binary Format

WebAssembly uses a structured binary format rather than linear machine code:
- Module-based organization with sections
- Type signatures for functions
- Linear memory model with explicit bounds
- Structured control flow (blocks, loops, if/else)

The WASM parser handles these structural elements and exposes them through the `BinHandle` interface.

**Sources:** [README.md:54](), [CHANGELOG.md:83]()

---

## Usage Example

The following example demonstrates the complete Front-End workflow from loading a binary to lifting instructions:

```fsharp
open B2R2
open B2R2.FrontEnd

// Create ISA for x86-64
let isa = ISA "amd64"

// Load binary from bytes
let bytes = [| 0x65uy; 0xffuy; 0x15uy; 0x10uy; 0x00uy; 0x00uy; 0x00uy |]
let hdl = BinHandle(bytes, isa)

// Create lifting unit
let lifter = hdl.NewLiftingUnit()

// Parse instruction at address 0
let ins = lifter.ParseInstruction 0UL

// Lift to LowUIR
let stmts = lifter.LiftInstruction ins
printfn "%A" stmts
```

**Sources:** [README.md:254-271]()

---

## Related Components

The Front-End provides the foundation for higher-level analysis:
- **[BinIR: Intermediate Representation](#2.4)**: Details on the LowUIR AST structure
- **[Basic Block Management](#4.2)**: How instructions are grouped into basic blocks
- **[CFG Recovery System](#4.1)**: Control flow graph construction using lifted instructions
- **[BinDump](#5.2)**: Command-line disassembly tool built on the Front-End

---

# Page: Binary File Formats

# Binary File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/RearEnd/FileViewer/DisplayItem.fs](src/RearEnd/FileViewer/DisplayItem.fs)
- [src/RearEnd/FileViewer/ELFViewer.fs](src/RearEnd/FileViewer/ELFViewer.fs)
- [src/RearEnd/FileViewer/Helper.fs](src/RearEnd/FileViewer/Helper.fs)
- [src/RearEnd/FileViewer/MachViewer.fs](src/RearEnd/FileViewer/MachViewer.fs)
- [src/RearEnd/FileViewer/PEViewer.fs](src/RearEnd/FileViewer/PEViewer.fs)
- [src/RearEnd/FileViewer/Program.fs](src/RearEnd/FileViewer/Program.fs)

</details>



## Purpose and Scope

This document describes B2R2's support for multiple binary file formats including ELF (Executable and Linkable Format), PE (Portable Executable), Mach-O (Mach Object), and WebAssembly. It explains how `BinHandle` provides a unified interface for accessing binary files regardless of their format, and documents the format-specific parsers and data structures that extract metadata such as headers, sections, symbols, and relocations.

For information about how binaries are parsed and instructions are lifted to BinIR, see [Instruction Lifting Process](#3.4). For details about the FileViewer tool that displays binary metadata, see [FileViewer](#5.1).

## Binary Format Support Overview

B2R2 provides comprehensive parsing support for four major binary formats, each implemented as a specialized parser that exposes format-specific metadata while conforming to a common `IBinFile` interface. The README confirms this capability:

> B2R2 currently supports four binary file formats: ELF, PE, Mach-O, and WebAssembly.

[README.md:53-54]()

```mermaid
graph TB
    subgraph "Binary Format Parsers"
        ELFParser["ELFBinFile<br/>Linux/Unix binaries"]
        PEParser["PEBinFile<br/>Windows binaries"]
        MachParser["MachBinFile<br/>macOS/iOS binaries"]
        WASMParser["WASMBinFile<br/>WebAssembly modules"]
    end
    
    subgraph "Unified Interface"
        IBinFile["IBinFile<br/>Common interface for all formats"]
    end
    
    subgraph "Format-Specific Metadata"
        ELFMeta["ELF Components<br/>Program headers, sections,<br/>dynamic symbols, relocations,<br/>.eh_frame, LSDA"]
        PEMeta["PE Components<br/>COFF header, sections,<br/>import/export tables,<br/>relocations, CLR metadata"]
        MachMeta["Mach-O Components<br/>Load commands, segments,<br/>sections, symbols,<br/>dylib dependencies"]
        WASMMeta["WASM Components<br/>Module sections,<br/>function tables,<br/>memory definitions"]
    end
    
    ELFParser --> IBinFile
    PEParser --> IBinFile
    MachParser --> IBinFile
    WASMParser --> IBinFile
    
    ELFParser -.-> ELFMeta
    PEParser -.-> PEMeta
    MachParser -.-> MachMeta
    WASMParser -.-> WASMMeta
```

**Format Coverage by Architecture**

| Format | Primary Platform | Common Architectures | B2R2 Support Level |
|--------|-----------------|---------------------|-------------------|
| ELF | Linux, Unix, BSD | x86, x86-64, ARM, MIPS, RISC-V, SPARC | Full |
| PE | Windows | x86, x86-64 | Full |
| Mach-O | macOS, iOS | x86-64, ARM64 (Apple Silicon) | Full |
| WebAssembly | Web, Server | WASM VM | Full |

Sources: [README.md:53-54]()

## BinHandle: Unified Binary Access

The `BinHandle` class provides a unified interface to binary files regardless of their underlying format. It serves as the primary entry point for binary analysis operations and abstracts away format-specific details.

```mermaid
graph TB
    subgraph "Client Code"
        UserCode["Analysis code"]
        Tools["Tools: FileViewer, BinDump, etc."]
    end
    
    subgraph "BinHandle Abstraction"
        BinHandle["BinHandle<br/>Unified binary interface"]
        File["File: IBinFile<br/>Format-specific parser"]
        ISA["ISA<br/>Architecture info"]
        LiftingUnit["LiftingUnit<br/>Instruction parser/lifter"]
        RegisterFactory["RegisterFactory<br/>Architecture registers"]
    end
    
    subgraph "Concrete File Types"
        ELFBinFile["ELFBinFile"]
        PEBinFile["PEBinFile"]
        MachBinFile["MachBinFile"]
        WASMBinFile["WASMBinFile"]
    end
    
    UserCode --> BinHandle
    Tools --> BinHandle
    
    BinHandle --> File
    BinHandle --> ISA
    BinHandle --> LiftingUnit
    BinHandle --> RegisterFactory
    
    File -.-> ELFBinFile
    File -.-> PEBinFile
    File -.-> MachBinFile
    File -.-> WASMBinFile
```

### BinHandle Creation

`BinHandle` can be instantiated from a file path or byte array:

```fsharp
// From file path
let hdl = BinHandle(filePath, isa, baseAddress)

// From byte array
let bytes = [| 0x65uy; 0xffuy; 0x15uy; 0x10uy; 0x00uy; 0x00uy; 0x00uy |]
let hdl = BinHandle(bytes, isa)
```

The handle automatically detects the binary format and instantiates the appropriate parser. This is demonstrated in the FileViewer tool:

[src/RearEnd/FileViewer/Program.fs:226]()

```fsharp
let dumpFile (opts: FileViewerOpts) (filePath: string) =
  let hdl = BinHandle(filePath, opts.ISA, opts.BaseAddress)
  let file = hdl.File
```

### IBinFile Interface

All format-specific parsers implement the `IBinFile` interface, which provides:

**Common Properties:**
- `Format`: The file format type (ELF, PE, Mach-O, WASM)
- `ISA`: Architecture and endianness information
- `EntryPoint`: Program entry point address (optional)
- `BaseAddress`: Base loading address
- `RawBytes`: Raw binary content
- `IsStripped`: Whether debug symbols are removed
- `IsNXEnabled`: Whether DEP/NX protection is enabled
- `IsRelocatable`: Whether the binary is position-independent (PIE)

**Common Methods:**
- `Slice(addr, size)`: Extract a byte span from the binary
- `TryFindFunctionSymbol(addr)`: Look up function symbol at address
- `GetFunctionAddresses()`: Enumerate all function entry points
- `GetLinkageTableEntries()`: Get PLT/IAT entries
- `TryFindName(addr)`: Resolve symbol name for address

The FileViewer demonstrates accessing these common properties:

[src/RearEnd/FileViewer/Program.fs:32-41]()

Sources: [src/RearEnd/FileViewer/Program.fs:226-231](), [README.md:254-271]()

## ELF Format Support

The `ELFBinFile` class provides comprehensive parsing for ELF (Executable and Linkable Format) files, the standard binary format for Linux, Unix, and BSD systems.

```mermaid
graph LR
    subgraph "ELFBinFile Components"
        ELFBinFile["ELFBinFile"]
        
        subgraph "Header Information"
            Header["Header<br/>ELF header metadata"]
            PHdrs["ProgramHeaders[]<br/>Segment descriptors"]
            SHdrs["SectionHeaders[]<br/>Section descriptors"]
        end
        
        subgraph "Symbol Tables"
            Symbols["Symbols<br/>Static and dynamic symbols"]
            StaticSymbols["StaticSymbols[]"]
            DynamicSymbols["DynamicSymbols[]"]
        end
        
        subgraph "Relocation Data"
            RelocationInfo["RelocationInfo<br/>Relocation entries"]
        end
        
        subgraph "Exception Handling"
            ExceptionFrame["ExceptionFrame<br/>.eh_frame data"]
            LSDATable["LSDATable<br/>Language-Specific Data Area"]
        end
        
        subgraph "Dynamic Linking"
            DynamicArrayEntries["DynamicArrayEntries[]<br/>.dynamic section"]
        end
    end
    
    ELFBinFile --> Header
    ELFBinFile --> PHdrs
    ELFBinFile --> SHdrs
    ELFBinFile --> Symbols
    ELFBinFile --> RelocationInfo
    ELFBinFile --> ExceptionFrame
    ELFBinFile --> LSDATable
    ELFBinFile --> DynamicArrayEntries
    
    Symbols --> StaticSymbols
    Symbols --> DynamicSymbols
```

### ELF Header Structure

The ELF header contains essential metadata about the binary:

| Field | Type | Description |
|-------|------|-------------|
| `Class` | `WordSize` | 32-bit or 64-bit |
| `Endian` | `Endian` | Little or big endian |
| `OSABI` | `OSABI` | Target OS/ABI |
| `ELFType` | `ELFType` | Executable, shared object, relocatable |
| `MachineType` | Architecture enum | Target CPU architecture |
| `EntryPoint` | `uint64` | Program entry address |
| `PHdrTblOffset` | `uint64` | Program header table offset |
| `SHdrTblOffset` | `uint64` | Section header table offset |

The ELFViewer displays this information:

[src/RearEnd/FileViewer/ELFViewer.fs:48-69]()

### Section Headers

ELF sections organize the binary into logical segments. Each `SectionHeader` contains:

- `SecName`: Section name (e.g., ".text", ".data", ".bss")
- `SecType`: Section type (PROGBITS, SYMTAB, STRTAB, RELA, etc.)
- `SecFlags`: Attributes (writable, allocatable, executable)
- `SecAddr`: Virtual address when loaded
- `SecOffset`: File offset
- `SecSize`: Section size in bytes
- `SecEntrySize`: Size of fixed-size entries (for symbol/relocation tables)

The verbose section header display shows all metadata:

[src/RearEnd/FileViewer/ELFViewer.fs:75-124]()

### Program Headers (Segments)

Program headers define memory segments for loading:

| Field | Description |
|-------|-------------|
| `PHType` | Segment type (LOAD, DYNAMIC, INTERP, NOTE, etc.) |
| `PHFlags` | Permissions (read, write, execute) |
| `PHAddr` | Virtual address |
| `PHPhyAddr` | Physical address |
| `PHFileSize` | Size in file |
| `PHMemSize` | Size in memory (may be larger for .bss) |
| `PHAlignment` | Alignment constraint |

[src/RearEnd/FileViewer/ELFViewer.fs:326-382]()

### Symbol Tables

ELF files contain two symbol tables:

**Static Symbols** (from `.symtab`):
- Available in non-stripped binaries
- Contains local and global symbols
- Includes debug information

**Dynamic Symbols** (from `.dynsym`):
- Always present for dynamic linking
- Contains imported/exported symbols
- Required for PLT/GOT resolution

Each symbol includes:
- `SymName`: Symbol name
- `SymAddr`: Symbol address
- `SymType`: Function, object, section, etc.
- `Bind`: Local, global, weak
- `Vis`: Visibility (default, hidden, protected)
- `VerInfo`: Version information (for dynamic symbols)

[src/RearEnd/FileViewer/ELFViewer.fs:193-242]()

### Relocations

The `RelocationInfo` structure contains relocation entries needed for dynamic linking and position-independent code:

[src/RearEnd/FileViewer/ELFViewer.fs:247-266]()

Each relocation entry specifies:
- `RelOffset`: Address to patch
- `RelKind`: Relocation type (architecture-specific)
- `RelSymbol`: Associated symbol (optional)
- `RelAddend`: Addend value for calculation

### Dynamic Section

The `.dynamic` section contains metadata for dynamic linking:

[src/RearEnd/FileViewer/ELFViewer.fs:303-324]()

Common dynamic tags include:
- `DT_NEEDED`: Required shared libraries
- `DT_SONAME`: Shared object name
- `DT_RPATH`/`DT_RUNPATH`: Library search paths
- `DT_STRTAB`/`DT_SYMTAB`: String/symbol table addresses

### Exception Handling Support

ELF files store exception handling information in two structures:

**`.eh_frame` Section:**
- Contains Call Frame Information (CFI)
- Describes how to unwind the stack
- Uses CIE (Common Information Entry) and FDE (Frame Description Entry) structures

[src/RearEnd/FileViewer/ELFViewer.fs:452-480]()

**`.gcc_except_table` Section (LSDA):**
- Language-Specific Data Area for C++ exceptions
- Maps code ranges to catch blocks
- Accessed via `LSDATable` property

[src/RearEnd/FileViewer/ELFViewer.fs:482-496]()

### Linkage Tables

The PLT (Procedure Linkage Table) and GOT (Global Offset Table) enable lazy binding of dynamic symbols:

[src/RearEnd/FileViewer/ELFViewer.fs:384-438]()

Each linkage table entry contains:
- `TrampolineAddress`: PLT stub address
- `TableAddress`: GOT entry address  
- `FuncName`: Target function name
- `LibraryName`: Providing library

Sources: [src/RearEnd/FileViewer/ELFViewer.fs:1-500]()

## PE Format Support

The `PEBinFile` class parses PE (Portable Executable) files, the standard binary format for Windows executables and DLLs.

```mermaid
graph LR
    subgraph "PEBinFile Components"
        PEBinFile["PEBinFile"]
        
        subgraph "PE Headers"
            PEHeaders["PEHeaders<br/>.NET metadata wrapper"]
            CoffHeader["CoffHeader<br/>COFF file header"]
            PEHeader["PEHeader<br/>Optional header"]
            CorHeader["CorHeader<br/>CLR/managed metadata"]
        end
        
        subgraph "Sections"
            SectionHeaders["SectionHeaders[]<br/>System.Reflection.PortableExecutable"]
        end
        
        subgraph "Import/Export"
            ImportedSymbols["ImportedSymbols<br/>Map<RVA, ImportedSymbol>"]
            ExportedSymbols["ExportedSymbols<br/>Exports and Forwards"]
        end
        
        subgraph "Relocations"
            RelocBlocks["RelocBlocks[]<br/>Base relocation blocks"]
        end
        
        subgraph "Symbols"
            Symbols["Symbols<br/>Symbol collection"]
        end
    end
    
    PEBinFile --> PEHeaders
    PEHeaders --> CoffHeader
    PEHeaders --> PEHeader
    PEHeaders --> CorHeader
    
    PEBinFile --> SectionHeaders
    PEBinFile --> ImportedSymbols
    PEBinFile --> ExportedSymbols
    PEBinFile --> RelocBlocks
    PEBinFile --> Symbols
```

### PE Header Structure

PE files use a multi-layered header structure:

**COFF Header:**
[src/RearEnd/FileViewer/PEViewer.fs:50-66]()

| Field | Description |
|-------|-------------|
| `Machine` | Target architecture (I386, AMD64, ARM64, etc.) |
| `NumberOfSections` | Count of section headers |
| `TimeDateStamp` | Build timestamp |
| `Characteristics` | File attributes (executable, DLL, stripped, etc.) |

**Optional Header (PE Header):**
Contains detailed execution metadata including:
- Image base address
- Section/file alignment
- Subsystem type (GUI, console, driver)
- Entry point RVA
- Data directory locations (imports, exports, resources, etc.)

[src/RearEnd/FileViewer/PEViewer.fs:327-463]()

**CLR Header:**
For .NET assemblies, contains managed metadata:
- Runtime version
- Metadata directory
- Strong name signature
- Flags (IL only, 32-bit required, etc.)

[src/RearEnd/FileViewer/PEViewer.fs:479-528]()

### Section Headers

PE section headers define the layout of executable regions:

[src/RearEnd/FileViewer/PEViewer.fs:86-156]()

Each `SectionHeader` (from `System.Reflection.PortableExecutable`) contains:
- `Name`: Section name (e.g., ".text", ".data", ".rdata")
- `VirtualAddress`: RVA when loaded
- `VirtualSize`: Size in memory
- `SizeOfRawData`: Size in file
- `PointerToRawData`: File offset
- `SectionCharacteristics`: Attributes (code, initialized data, readable, writable, executable, discardable)

Common characteristics include:
- `TypeReg`: Regular section
- `ContainsCode`: Executable code
- `ContainsInitializedData`: Initialized data
- `ContainsUninitializedData`: BSS-like section
- `MemExecute`, `MemRead`, `MemWrite`: Permission flags

### Symbol Tables

PE files organize symbols into three categories:

**Static Symbols:**
From the COFF symbol table (available in debug builds):
[src/RearEnd/FileViewer/PEViewer.fs:210-211]()

**Imported Symbols:**
Functions imported from DLLs via the Import Address Table (IAT):
[src/RearEnd/FileViewer/PEViewer.fs:212-220]()

Represented as `ImportedSymbol`:
- `ByOrdinal(ordinal, dllname)`: Import by ordinal number
- `ByName(hint, functionName, dllname)`: Import by name

**Exported Symbols:**
Functions exported for use by other binaries:
[src/RearEnd/FileViewer/PEViewer.fs:221-234]()

Includes:
- `Exports`: Map from address to function names
- `Forwards`: Map from name to forwarded function (e.g., "KERNEL32!GetProcAddress")

### Import/Export Tables

**Import Table:**
Lists DLLs and their imported functions:

[src/RearEnd/FileViewer/PEViewer.fs:268-285]()

Each import entry contains:
- Function name or ordinal
- DLL name
- IAT address (where resolved address is stored)

**Export Table:**
Lists functions exported by this binary:

[src/RearEnd/FileViewer/PEViewer.fs:287-307]()

Exports may be:
- Direct exports (function implemented in this binary)
- Forwarded exports (redirect to another DLL)

### Base Relocations

The `RelocBlocks` array contains base relocation information for address rebasing:

[src/RearEnd/FileViewer/PEViewer.fs:239-250]()

Each `RelocationBlock` contains:
- `PageRVA`: Base RVA for this block
- `Entries`: Array of relocation entries with offset and type

Relocation types include:
- `IMAGE_REL_BASED_ABSOLUTE`: Placeholder (no-op)
- `IMAGE_REL_BASED_HIGHLOW`: 32-bit address
- `IMAGE_REL_BASED_DIR64`: 64-bit address

### Dependencies

PE files declare DLL dependencies in the import table:

[src/RearEnd/FileViewer/PEViewer.fs:530-534]()

Dependencies can be enumerated via:
```fsharp
file.GetLinkageTableEntries()
|> Seq.map (fun e -> e.LibraryName)
|> Set.ofSeq
```

Sources: [src/RearEnd/FileViewer/PEViewer.fs:1-535]()

## Mach-O Format Support

The `MachBinFile` class parses Mach-O (Mach Object) files, the binary format used by macOS, iOS, and other Apple platforms. Mach-O has a unique architecture based on load commands that describe how to load and link the binary.

```mermaid
graph TB
    subgraph "MachBinFile Components"
        MachBinFile["MachBinFile"]
        
        subgraph "Headers"
            Header["Header<br/>Mach-O file header"]
            FatHeader["Fat Binary Support<br/>Universal binaries"]
        end
        
        subgraph "Load Commands"
            Commands["Commands[]<br/>Array of load commands"]
            
            Segment["Segment<br/>Memory segment"]
            SymTab["SymTab<br/>Symbol table"]
            DySymTab["DySymTab<br/>Dynamic symbol table"]
            DyLib["DyLib<br/>Dynamic library"]
            DyLdInfo["DyLdInfo<br/>Dyld binding info"]
            FuncStarts["FuncStarts<br/>Function start addresses"]
            Main["Main<br/>Entry point"]
        end
        
        subgraph "Sections"
            Sections["Sections[]<br/>Section headers"]
        end
        
        subgraph "Symbols"
            StaticSymbols["StaticSymbols[]"]
            DynamicSymbols["DynamicSymbols[]"]
            SymbolMap["Symbols.SymbolMap<br/>Address-to-symbol mapping"]
        end
        
        subgraph "Relocations"
            Relocations["Relocations[]<br/>Relocation entries"]
        end
    end
    
    MachBinFile --> Header
    MachBinFile --> FatHeader
    MachBinFile --> Commands
    MachBinFile --> Sections
    MachBinFile --> StaticSymbols
    MachBinFile --> DynamicSymbols
    MachBinFile --> SymbolMap
    MachBinFile --> Relocations
    
    Commands --> Segment
    Commands --> SymTab
    Commands --> DySymTab
    Commands --> DyLib
    Commands --> DyLdInfo
    Commands --> FuncStarts
    Commands --> Main
```

### Mach-O Header

The Mach-O header identifies the binary type and architecture:

[src/RearEnd/FileViewer/MachViewer.fs:49-63]()

| Field | Type | Description |
|-------|------|-------------|
| `Magic` | `uint32` | File signature (0xFEEDFACE, 0xFEEDFACF, 0xCAFEBABE for fat) |
| `CPUType` | Enum | Target CPU (X86, X86_64, ARM, ARM64, etc.) |
| `CPUSubType` | `uint32` | CPU variant |
| `FileType` | Enum | Executable, dynamic library, object file, etc. |
| `NumCmds` | `uint32` | Number of load commands |
| `SizeOfCmds` | `uint32` | Total size of load commands |
| `Flags` | Enum | File attributes (dylib, PIE, etc.) |

The flags field supports multiple values including:
- `MH_NOUNDEFS`: No undefined symbols
- `MH_DYLDLINK`: Uses dynamic linker
- `MH_PIE`: Position-independent executable
- `MH_TWOLEVEL`: Two-level namespace bindings

[src/RearEnd/FileViewer/MachViewer.fs:36-47]()

### Universal (Fat) Binaries

Mach-O supports "fat" or "universal" binaries containing multiple architecture slices:

[src/RearEnd/FileViewer/MachViewer.fs:297-312]()

Each architecture entry specifies:
- `CPUType`: Target architecture
- `CPUSubType`: Architecture variant
- `Offset`: File offset to this slice
- `Size`: Size of this slice

This enables a single binary to run on both Intel and Apple Silicon Macs.

### Load Commands

Mach-O's distinctive feature is its load command architecture. Each load command describes an aspect of how to load/link the binary:

**Segment Command:**
Defines a memory segment and its contained sections:

[src/RearEnd/FileViewer/MachViewer.fs:314-328]()

Fields:
- `SegCmdName`: Segment name ("__TEXT", "__DATA", "__LINKEDIT")
- `VMAddr`, `VMSize`: Virtual memory address and size
- `FileOff`, `FileSize`: File offset and size
- `MaxProt`, `InitProt`: Maximum and initial memory protection
- `NumSecs`: Number of sections in this segment

**Symbol Table Command:**
Locates the symbol table:

[src/RearEnd/FileViewer/MachViewer.fs:330-339]()

**Dynamic Symbol Table Command:**
Extends symbol table with dynamic linking information:

[src/RearEnd/FileViewer/MachViewer.fs:341-364]()

**Dynamic Library Command:**
Declares a dynamic library dependency:

[src/RearEnd/FileViewer/MachViewer.fs:370-379]()

Contains:
- `DyLibName`: Library path
- `DyLibTimeStamp`: Build timestamp
- `DyLibCurVer`: Current version
- `DyLibCmpVer`: Compatibility version

**Dyld Info Command:**
Provides binding and rebase information for the dynamic linker:

[src/RearEnd/FileViewer/MachViewer.fs:381-396]()

**Function Starts Command:**
Lists function entry point offsets:

[src/RearEnd/FileViewer/MachViewer.fs:398-403]()

**Main Command:**
Specifies the entry point for executables:

[src/RearEnd/FileViewer/MachViewer.fs:405-412]()

### Sections

Unlike ELF, Mach-O sections are nested within segments:

[src/RearEnd/FileViewer/MachViewer.fs:79-147]()

Each section contains:
- `SecName`: Section name (e.g., "__text", "__data", "__bss")
- `SegName`: Parent segment name
- `SecAddr`: Virtual address
- `SecSize`: Section size
- `SecOffset`: File offset
- `SecAlignment`: Alignment requirement
- `SecType`: Section type (regular, zerofill, symbol stubs, etc.)
- `SecAttrib`: Attributes (pure instructions, no dead strip, etc.)

Section attributes include:
- `S_ATTR_PURE_INSTRUCTIONS`: Only instructions (no data)
- `S_ATTR_SOME_INSTRUCTIONS`: Mixed code and data
- `S_ATTR_NO_DEAD_STRIP`: Don't remove during dead stripping
- `S_ATTR_SELF_MODIFYING_CODE`: Self-modifying code

[src/RearEnd/FileViewer/MachViewer.fs:65-77]()

### Symbol Tables

Mach-O symbols include version information for library versioning:

[src/RearEnd/FileViewer/MachViewer.fs:215-262]()

Each symbol (`Mach.Symbol`) contains:
- `SymAddr`: Symbol address
- `SymName`: Symbol name
- `SymType`: Type (undefined, absolute, defined in section, etc.)
- `SymDesc`: Description flags
- `IsExternal`: Whether externally visible
- `SecNum`: Section number (if defined in a section)
- `VerInfo`: Version information (library name, compatibility/current versions)

[src/RearEnd/FileViewer/MachViewer.fs:172-190]()

### Relocations

Mach-O relocations differ from ELF by embedding section references:

[src/RearEnd/FileViewer/MachViewer.fs:267-279]()

Each relocation contains:
- `RelocSection`: Section containing the relocation
- `RelocAddr`: Address offset within section
- Associated symbol or section reference

### Shared Libraries

Library dependencies are extracted from `DyLib` load commands:

[src/RearEnd/FileViewer/MachViewer.fs:442-454]()

This lists all required dynamic libraries with their version information.

Sources: [src/RearEnd/FileViewer/MachViewer.fs:1-455]()

## WebAssembly Format Support

B2R2 includes support for WebAssembly (WASM) module parsing, representing a modern binary format designed for web and portable execution environments. The `WASMBinFile` class handles WASM-specific structures.

While detailed viewer code is not present in the provided files, the README confirms WASM support is implemented:

[README.md:53-54]()

WebAssembly modules use a structured format containing:
- Module header and version
- Type section (function signatures)
- Import section (imported functions, tables, memories, globals)
- Function section (function type indices)
- Table section (indirect function tables)
- Memory section (linear memory definitions)
- Global section (global variables)
- Export section (exported functions, memories, tables, globals)
- Start section (startup function)
- Element section (table initialization)
- Code section (function bodies)
- Data section (memory initialization)
- Custom sections (debug info, name mappings)

The WASM format differs significantly from traditional executable formats:
- No fixed addresses (module is loaded anywhere)
- Structured control flow (no arbitrary jumps)
- Type-safe memory access
- Explicit import/export of functions and globals

Sources: [README.md:53-54](), [CHANGELOG.md:149]()

## Format Detection and Dispatch

B2R2 automatically detects the binary format and instantiates the appropriate parser. The FileViewer demonstrates format-specific dispatch using type matching:

```mermaid
graph TB
    BinHandle["BinHandle<br/>Unified interface"]
    
    subgraph "Format Detection"
        File["hdl.File: IBinFile"]
        
        TypeMatch["Type pattern matching"]
    end
    
    subgraph "Format-Specific Handlers"
        ELFHandler["ELFViewer.dumpFileHeader"]
        PEHandler["PEViewer.dumpFileHeader"]
        MachHandler["MachViewer.dumpFileHeader"]
        BadAccess["badAccess<br/>(Unsupported format)"]
    end
    
    BinHandle --> File
    File --> TypeMatch
    
    TypeMatch -->|":? ELFBinFile"| ELFHandler
    TypeMatch -->|":? PEBinFile"| PEHandler
    TypeMatch -->|":? MachBinFile"| MachHandler
    TypeMatch -->|"Other"| BadAccess
```

The `dumpSpecific` function in FileViewer encapsulates this pattern:

[src/RearEnd/FileViewer/Program.fs:51-58]()

```fsharp
let dumpSpecific opts (file: IBinFile) title elf pe mach =
  Terminal.Out.PrintSectionTitle title
  match file with
  | :? ELFBinFile as file -> elf opts file
  | :? PEBinFile as file -> pe opts file
  | :? MachBinFile as file -> mach opts file
  | _ -> Terminator.futureFeature ()
```

This pattern is used throughout FileViewer to dispatch format-specific operations:

[src/RearEnd/FileViewer/Program.fs:60-160]()

Each format-specific viewer module (`ELFViewer`, `PEViewer`, `MachViewer`) implements parallel functions:
- `dumpFileHeader`
- `dumpSectionHeaders`
- `dumpSectionDetails`
- `dumpSymbols`
- `dumpRelocs`
- `dumpFunctions`

Format-exclusive operations (e.g., PLT for ELF, imports for PE, load commands for Mach-O) call `badAccess` for unsupported formats.

Sources: [src/RearEnd/FileViewer/Program.fs:51-160]()

## Format Comparison

The following table compares key characteristics of the supported formats:

| Feature | ELF | PE | Mach-O | WebAssembly |
|---------|-----|----|----|-------------|
| **Primary Platform** | Linux/Unix | Windows | macOS/iOS | Web/Server |
| **Architecture Model** | Segments + Sections | Sections only | Segments contain sections | Module-based |
| **Symbol Tables** | Static + Dynamic | Static + Import/Export | Static + Dynamic | Import/Export only |
| **Relocations** | Section-based | Block-based | Section-based | N/A (position-independent) |
| **Dynamic Linking** | PLT/GOT, .dynamic | IAT, import table | Dyld, load commands | Import section |
| **Entry Point** | Single entry point | Single entry point | LC_MAIN command | Start function |
| **Exception Handling** | .eh_frame, .gcc_except_table | SEH/C++ metadata | Unwind info in __TEXT | WASM exception handling |
| **Debug Info** | DWARF | PDB/DWARF | DWARF | Name section, source maps |
| **Fat Binaries** | No | No | Yes (universal binaries) | N/A |
| **Security Features** | RELRO, PIE | DEP, ASLR, CFG | PIE, code signing | Memory safety built-in |

Sources: [src/RearEnd/FileViewer/ELFViewer.fs:1-500](), [src/RearEnd/FileViewer/PEViewer.fs:1-535](), [src/RearEnd/FileViewer/MachViewer.fs:1-455]()

## Common Binary Information

Despite format differences, `IBinFile` provides unified access to common information:

**Security Properties:**

[src/RearEnd/FileViewer/Program.fs:43-49]()

```fsharp
let dumpSecurity (file: IBinFile) =
  Terminal.Out.PrintSectionTitle "Security Information"
  Terminal.Out
  <== [ "Stripped binary:"; file.IsStripped.ToString() ]
  <== [ "DEP (NX) enabled:"; file.IsNXEnabled.ToString() ]
  <=/ [ "Relocatable (PIE):"; file.IsRelocatable.ToString() ]
```

**Basic Metadata:**

[src/RearEnd/FileViewer/Program.fs:32-41]()

```fsharp
let dumpBasic (file: IBinFile) =
  let entry = ColoredString(Green, String.ofEntryPointOpt file.EntryPoint)
  Terminal.Out.PrintSectionTitle "Basic Information"
  Terminal.Out
  <== [ "File format:"; FileFormat.toString file.Format ]
  <== [ "Architecture:"; file.ISA.ToString() ]
  <== [ "Endianness:"; Endian.toString file.ISA.Endian ]
  <== [ "Word size:"; WordSize.toString file.ISA.WordSize + " bit" ]
  <=/ [ OutputNormal "Entry point:"; OutputColored entry ]
```

This abstraction allows tools like FileViewer, BinDump, and analysis engines to work uniformly across all supported formats.

Sources: [src/RearEnd/FileViewer/Program.fs:32-49]()

---

# Page: Intel Architecture Support

# Intel Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/genOpcode.fsx](scripts/genOpcode.fsx)
- [scripts/intelVEXOpCodes.fsx](scripts/intelVEXOpCodes.fsx)
- [src/FrontEnd/Intel/IntelSupportedOpcodes.txt](src/FrontEnd/Intel/IntelSupportedOpcodes.txt)

</details>



## Purpose and Scope

This document covers B2R2's support for Intel x86 and x86-64 architectures, including instruction parsing, opcode definitions, VEX prefix handling, and lifting to BinIR. The Intel architecture support is the most comprehensive in B2R2, with over 1500 opcodes covering base x86/x64 instructions and SIMD extensions (SSE, AVX, AVX-512).

For information about binary file format parsing (ELF, PE, etc.), see [Binary File Formats](#3.1). For the generic lifting process and how instructions are converted to BinIR, see [Instruction Lifting Process](#3.4).

## Opcode Definitions

### The Opcode Enumeration

B2R2 defines Intel opcodes in a human-readable text format located at [src/FrontEnd/Intel/IntelSupportedOpcodes.txt](). This file contains over 1500 opcode mnemonics with their descriptions, structured as comment-description pairs:

```
/// ASCII Adjust After Addition.
AAA
/// Add with Carry.
ADC
/// Unsigned integer add with carry.
ADCX
```

The file covers a comprehensive range of instruction categories:

| Category | Example Opcodes | Lines |
|----------|----------------|-------|
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `IMUL`, `IDIV` | 13-255 |
| Logical | `AND`, `OR`, `XOR`, `NOT`, `TEST` | 42-882 |
| Data Movement | `MOV`, `MOVAPS`, `MOVDQA`, `PUSH`, `POP` | 786-858 |
| Control Flow | `JMP`, `CALL`, `RET`, `Jcc` (conditional jumps) | 549-604 |
| Floating-Point (x87) | `FADD`, `FMUL`, `FSQRT`, `FSIN`, `FCOS` | 286-480 |
| SSE/SSE2 | `ADDPS`, `MULPD`, `SQRTSS`, `CVTPS2PD` | 16-268 |
| AVX/AVX2 | `VADDPS`, `VMULPD`, `VFMADD132PS` | 1426-1784 |
| AVX-512 | `KADDB`, `VBROADCASTI32X4`, `VCOMPRESSPD` | 605-706, 1469-1500 |
| BMI/BMI2 | `ANDN`, `BEXTR`, `PDEP`, `PEXT`, `MULX` | 44-100 |

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-2500]()

### Code Generation Process

The opcode enumeration is generated from the text file using an F# script:

```mermaid
graph LR
    TextFile["IntelSupportedOpcodes.txt<br/>Human-readable list"]
    GenScript["genOpcode.fsx<br/>Parser script"]
    Opcode["Opcode enumeration<br/>F# discriminated union"]
    
    TextFile --> GenScript
    GenScript --> Opcode
    
    GenScript -.-> |"Regex parsing"| Parser["split function<br/>Extracts description, op, comment"]
    GenScript -.-> |"Sequential numbering"| Print["print function<br/>Assigns enum values"]
```

The script at [scripts/genOpcode.fsx:1-51]() parses each line using a regular expression to extract:
1. **Description** (triple-slash comment): `/// Add with Carry.`
2. **Opcode mnemonic**: `ADC`
3. **Optional comment**: `(* special notes *)`

The `split` function [scripts/genOpcode.fsx:28-31]() uses this regex pattern:
```fsharp
let r = new Regex("(\/\/\/ .+)?([a-zA-Z0-9]+)?\s*(\(\*.+\*\))?")
```

The `print` function [scripts/genOpcode.fsx:33-37]() then generates F# enum entries with sequential numbering.

**Sources:** [scripts/genOpcode.fsx:1-51]()

## VEX Prefix Handling

### Overview of VEX Encoding

Intel's VEX (Vector Extensions) encoding scheme allows instructions to have multiple variants based on prefix bytes. The same base opcode can behave differently with different prefixes:
- **No prefix** (opNor): Legacy SSE encoding
- **0x66 prefix**: Packed double-precision or integer operations
- **0xF3 prefix**: Scalar single-precision operations
- **0xF2 prefix**: Scalar double-precision operations

B2R2 handles this through opcode mapping tables that select the correct opcode based on the prefix.

### VEX Opcode Mapping Architecture

```mermaid
graph TB
    subgraph "Opcode Byte Parsing"
        Byte["Opcode Byte<br/>(e.g., 0x10)"]
        Prefix["Prefix Byte<br/>(None, 0x66, 0xF3, 0xF2)"]
    end
    
    subgraph "Lookup Tables"
        OpNor["opNor0F10<br/>Non-VEX table"]
        OpVex["opVex0F10<br/>VEX table"]
        
        OpNor --> Array1["[MOVUPS, MOVUPD,<br/>MOVSS, MOVSD]"]
        OpVex --> Array2["[VMOVUPS, VMOVUPD,<br/>VMOVSS, VMOVSD]"]
    end
    
    subgraph "Selection"
        Index["Prefix Index<br/>(0=none, 1=0x66,<br/>2=0xF3, 3=0xF2)"]
        Result["Selected Opcode"]
    end
    
    Byte --> OpNor
    Byte --> OpVex
    Prefix --> Index
    Array1 --> Result
    Array2 --> Result
    Index --> Result
```

The mapping is defined in [scripts/intelVEXOpCodes.fsx:34-706]() as a list of tuples:

```fsharp
let opVEX =
  [
   ("opNor0F10", [| Opcode.MOVUPS; Opcode.MOVUPD;
                    Opcode.MOVSS; Opcode.MOVSD |])
   ("opVex0F10Mem", [| Opcode.VMOVUPS; Opcode.VMOVUPD;
                       Opcode.VMOVSS; Opcode.VMOVSD |])
   // ... hundreds more entries
  ]
```

### VEX Table Categories

The VEX opcode mappings are organized by:

| Table Suffix | Meaning | Example |
|--------------|---------|---------|
| `opNor0F__` | Non-VEX (legacy) instructions in 0F escape | `opNor0F10` |
| `opVex0F__` | VEX-prefixed 0F escape instructions | `opVex0F10` |
| `opVex0F__Mem` | VEX with memory operand variant | `opVex0F10Mem` |
| `opVex0F__Reg` | VEX with register operand variant | `opVex0F10Reg` |
| `opVex0F38__` | VEX-prefixed 0F 38 escape | `opVex0F3800` |
| `opVex0F3A__` | VEX-prefixed 0F 3A escape | `opVex0F3A0F` |
| `opEVex0F__` | EVEX-prefixed (AVX-512) | `opEVex0F6FB64` |

### Literal Encoding

The script encodes these 4-element arrays into 64-bit literals for efficient lookup [scripts/intelVEXOpCodes.fsx:709-721]():

```fsharp
let toInt64 (opcode: Opcode) =
  LanguagePrimitives.EnumToValue opcode |> int64

let combineDescs descs =
  descs
  |> Array.mapi (fun idx desc -> desc <<< (48 - idx * 16))
  |> Array.fold (fun acc desc -> desc ||| acc) 0L
```

Each opcode is packed into 16 bits, allowing 4 opcodes per 64-bit literal. This enables fast table lookups without array allocations.

**Sources:** [scripts/intelVEXOpCodes.fsx:1-724]()

## Instruction Set Extensions

### Coverage by Category

B2R2's Intel support encompasses multiple instruction set extensions:

```mermaid
graph TB
    Base["Base x86/x64<br/>General-purpose, control flow"]
    
    FPU["x87 FPU<br/>FADD, FMUL, FSQRT, etc."]
    MMX["MMX<br/>PADDB, PMULLW, etc."]
    SSE["SSE Family"]
    AVX["AVX Family"]
    Other["Other Extensions"]
    
    Base --> FPU
    Base --> MMX
    Base --> SSE
    Base --> AVX
    Base --> Other
    
    SSE --> SSE1["SSE<br/>Single-precision FP"]
    SSE --> SSE2["SSE2<br/>Double-precision FP<br/>Integer SIMD"]
    SSE --> SSE3["SSE3/SSSE3<br/>Horizontal ops"]
    SSE --> SSE4["SSE4.1/4.2<br/>String, blend, extract"]
    
    AVX --> AVX1["AVX<br/>256-bit vectors"]
    AVX --> AVX2["AVX2<br/>Integer operations"]
    AVX --> FMA["FMA3<br/>Fused multiply-add"]
    AVX --> AVX512["AVX-512<br/>512-bit vectors, opmasks"]
    
    Other --> BMI["BMI/BMI2<br/>Bit manipulation"]
    Other --> AES["AES-NI<br/>Encryption"]
    Other --> SHA["SHA Extensions"]
    Other --> CET["CET<br/>Shadow stack"]
```

### SSE Instructions

SSE (Streaming SIMD Extensions) instructions operate on XMM registers with 128-bit packed data:

| Prefix | Opcode | Non-VEX Mnemonic | VEX Mnemonic | Description |
|--------|--------|------------------|--------------|-------------|
| None | 0F 58 | `ADDPS` | `VADDPS` | Add packed single-precision |
| 0x66 | 0F 58 | `ADDPD` | `VADDPD` | Add packed double-precision |
| 0xF3 | 0F 58 | `ADDSS` | `VADDSS` | Add scalar single-precision |
| 0xF2 | 0F 58 | `ADDSD` | `VADDSD` | Add scalar double-precision |

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:15-22](), [scripts/intelVEXOpCodes.fsx:140-143]()

### AVX and AVX-512

AVX extends SIMD to 256-bit YMM registers, and AVX-512 further extends to 512-bit ZMM registers with opmask registers:

**AVX Fused Multiply-Add variants** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1657-1724]():
```
VFMADD132PD  // dest = dest * src2 + src1
VFMADD213PD  // dest = src1 * dest + src2
VFMADD231PD  // dest = src1 * src2 + dest
```

**AVX-512 opmask operations** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:605-706]():
```
KADDB   // Add 8-bit opmasks
KANDB   // AND 8-bit opmasks
KORTESTB // OR and test 8-bit opmasks
```

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:605-706](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1417-1862]()

### Specialized Extensions

**AES-NI (Advanced Encryption Standard New Instructions)** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:29-40]():
- `AESENC`, `AESDEC`: Encryption/decryption rounds
- `AESIMC`: Inverse mix columns
- `AESKEYGENASSIST`: Key expansion

**SHA Extensions** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1311-1324]():
- `SHA1RNDS4`: Four rounds of SHA-1
- `SHA256RNDS2`: Two rounds of SHA-256
- `SHA1MSG1`, `SHA256MSG1`: Message schedule updates

**BMI/BMI2 (Bit Manipulation Instructions)** [scripts/intelVEXOpCodes.fsx:656-667]():
- `ANDN`: Logical AND NOT
- `BEXTR`: Bit field extract
- `PDEP`, `PEXT`: Parallel deposit/extract
- `MULX`: Unsigned multiply without flags

**CET (Control-flow Enforcement Technology)** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:276-278]():
- `ENDBR32`, `ENDBR64`: End branch markers
- `INCSSPD`, `INCSSPQ`: Shadow stack pointer increment
- `RDSSPD`, `RDSSPQ`: Read shadow stack pointer

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:29-40](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1311-1324](), [scripts/intelVEXOpCodes.fsx:656-667]()

## Instruction Parsing and Lifting

### Integration with BinHandle

The Intel lifter integrates with B2R2's unified front-end interface through the `LiftingUnit`:

```mermaid
graph LR
    BinHandle["BinHandle<br/>Unified binary interface"]
    ISA["ISA<br/>Architecture=Intel<br/>WordSize=32/64"]
    LiftingUnit["LiftingUnit<br/>Generic lifting interface"]
    
    IntelParser["IntelParser<br/>Byte stream → Instructions"]
    IntelLifter["IntelLifter<br/>Instructions → BinIR"]
    
    OpcodeMap["Opcode Mapping<br/>VEX tables"]
    RegExpr["IntelRegExprs<br/>Register expressions"]
    
    BinHandle --> ISA
    BinHandle --> LiftingUnit
    LiftingUnit --> IntelParser
    IntelParser --> IntelLifter
    
    IntelParser --> OpcodeMap
    IntelLifter --> RegExpr
    IntelLifter --> BinIR["LowUIR Statements"]
```

The lifting process proceeds through these stages:
1. **Byte parsing**: Parse instruction bytes including prefixes, opcodes, ModR/M, SIB, displacement, and immediate
2. **Opcode lookup**: Use prefix and opcode byte to index into VEX tables
3. **Operand decoding**: Decode operands based on addressing mode
4. **Register expression generation**: Create `Expr` nodes for register accesses
5. **Statement generation**: Emit `Stmt` nodes representing instruction semantics

**Sources:** Based on system architecture from high-level diagrams

### Register Expressions

Intel register expressions handle the complex x86/x64 register hierarchy:

```mermaid
graph TB
    subgraph "64-bit Mode"
        RAX["RAX (64-bit)"]
        EAX["EAX (32-bit)"]
        AX["AX (16-bit)"]
        AL["AL (8-bit)"]
        AH["AH (8-bit high)"]
        
        RAX -.-> |"Low 32 bits"| EAX
        EAX -.-> |"Low 16 bits"| AX
        AX -.-> |"Low 8 bits"| AL
        AX -.-> |"High 8 bits"| AH
    end
    
    subgraph "SIMD Registers"
        ZMM0["ZMM0 (512-bit)"]
        YMM0["YMM0 (256-bit)"]
        XMM0["XMM0 (128-bit)"]
        
        ZMM0 -.-> |"Low 256 bits"| YMM0
        YMM0 -.-> |"Low 128 bits"| XMM0
    end
    
    subgraph "Segment Registers"
        CS["CS, DS, ES,<br/>FS, GS, SS"]
    end
```

The lifter must correctly handle:
- **Register aliasing**: Writing to `EAX` zero-extends to `RAX`, but writing to `AX` preserves upper bits
- **Segment prefixes**: Override default segment for memory accesses
- **Legacy vs. VEX encoding**: VEX encoding uses different register numbering

**Sources:** Based on system architecture from high-level diagrams

## Example: Opcode Variant Resolution

Consider the opcode byte `0x10` with different prefixes:

### Non-VEX Encoding

[scripts/intelVEXOpCodes.fsx:40-41]():
```fsharp
("opNor0F10", [| Opcode.MOVUPS; Opcode.MOVUPD;
                 Opcode.MOVSS; Opcode.MOVSD |])
```

| Prefix | Index | Opcode | Operation |
|--------|-------|--------|-----------|
| None | 0 | `MOVUPS` | Move unaligned packed single-precision |
| 0x66 | 1 | `MOVUPD` | Move unaligned packed double-precision |
| 0xF3 | 2 | `MOVSS` | Move scalar single-precision |
| 0xF2 | 3 | `MOVSD` | Move scalar double-precision |

### VEX Encoding with Memory Operand

[scripts/intelVEXOpCodes.fsx:42-43]():
```fsharp
("opVex0F10Mem", [| Opcode.VMOVUPS; Opcode.VMOVUPD;
                    Opcode.VMOVSS; Opcode.VMOVSD |])
```

The VEX prefix changes the mnemonic to the `V*` variant and enables 3-operand forms.

### VEX Encoding with Register Operand

[scripts/intelVEXOpCodes.fsx:44-45]():
```fsharp
("opVex0F10Reg", [| Opcode.VMOVUPS; Opcode.VMOVUPD;
                    Opcode.VMOVSS; Opcode.VMOVSD |])
```

Some instructions have different behavior based on whether the source operand is memory or a register, requiring separate lookup tables.

**Sources:** [scripts/intelVEXOpCodes.fsx:40-51]()

## Summary

B2R2's Intel architecture support provides comprehensive coverage of x86/x64 instruction sets through:

1. **Extensive opcode definitions**: 1500+ opcodes covering base instructions through AVX-512
2. **VEX prefix handling**: Efficient 64-bit literal encoding for fast prefix-based opcode lookup
3. **Code generation**: F# scripts generate opcode enumerations from human-readable lists
4. **Instruction set extensions**: Full support for SSE, AVX, AVX-512, BMI, AES-NI, SHA, and CET
5. **Register expression handling**: Correct modeling of x86/x64 register aliasing and SIMD register hierarchies
6. **Unified interface**: Integration with `BinHandle` and `LiftingUnit` for consistent cross-architecture APIs

The Intel lifter is the most comprehensive architecture support in B2R2, reflecting the complexity and widespread use of the x86/x64 instruction set.

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-2500](), [scripts/intelVEXOpCodes.fsx:1-724](), [scripts/genOpcode.fsx:1-51]()

---

# Page: Other Architecture Support

# Other Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/ICFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/ICFGRecovery.fs)
- [src/MiddleEnd/DataFlow/IDataFlowComputable.fs](src/MiddleEnd/DataFlow/IDataFlowComputable.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveConstantPropagation.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlowHelper.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlowHelper.fs)
- [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs](src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs)
- [src/MiddleEnd/DataFlow/SSAEdges.fs](src/MiddleEnd/DataFlow/SSAEdges.fs)
- [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs](src/MiddleEnd/DataFlow/SSASparseDataFlow.fs)

</details>



This page documents B2R2's support for architectures beyond Intel x86/x64, including ARM, MIPS, EVM, SPARC, RISC-V, and others. For Intel-specific support, see [Intel Architecture Support](#3.2). For the general lifting process that applies to all architectures, see [Instruction Lifting Process](#3.4).

B2R2 supports varying levels of functionality across different architectures, ranging from basic instruction parsing to full CFG recovery. The Ethereum Virtual Machine (EVM) is particularly notable with specialized path-sensitive CFG recovery designed to handle the unique challenges of smart contract bytecode analysis.

## Architecture Support Matrix

B2R2 provides different levels of support for each architecture. The following table summarizes the capabilities:

| Architecture | Parsing | Disassembly | Lifting | CFG Recovery | Assembly |
|--------------|---------|-------------|---------|--------------|----------|
| ARMv7 | Full | Full | Full | Partial | None |
| ARMv8 (AArch64) | Full | Full | Full | Partial | None |
| MIPS32/64 | Full | Full | Full | Partial | None |
| EVM | Full | Full | Full | **Full** | None |
| PPC32 | Full | Full | Full | Partial | None |
| SPARC | Full | Full | Full | Partial | None |
| RISC-V | Full | Full | Full | Partial | None |
| AVR | Full | Full | Full | Partial | None |
| TMS320C6000 | Full | Full | None | Partial | None |
| PA-RISC | Full | Full | None | Partial | None |
| SH4 | Full | Full | None | Partial | None |
| S390/S390x | Full | Full | None | Partial | None |

**"Full"** CFG recovery indicates architecture-specific strategies; **"Partial"** indicates generic CFG recovery without architecture-specific optimizations. EVM is the only non-Intel architecture with full, specialized CFG recovery.

Sources: [README.md:61-206]()

## Architecture Lifter Interface

All architecture lifters implement a common interface through `LiftingUnit`, which provides uniform access to parsing and lifting operations regardless of the underlying architecture:

```mermaid
graph TB
    BinHandle["BinHandle<br/>Unified interface"]
    LiftingUnit["LiftingUnit<br/>Parse & lift abstraction"]
    
    IntelLifter["Intel Lifter<br/>x86/x64"]
    ARMLifter["ARM Lifter<br/>ARM32/ARM64/Thumb"]
    MIPSLifter["MIPS Lifter<br/>MIPS32/MIPS64"]
    EVMLifter["EVM Lifter<br/>Ethereum bytecode"]
    SPARCLifter["SPARC Lifter"]
    RISCVLifter["RISC-V Lifter"]
    OtherLifters["Other Lifters<br/>AVR, PPC, S390, etc."]
    
    BinHandle --> LiftingUnit
    LiftingUnit --> IntelLifter
    LiftingUnit --> ARMLifter
    LiftingUnit --> MIPSLifter
    LiftingUnit --> EVMLifter
    LiftingUnit --> SPARCLifter
    LiftingUnit --> RISCVLifter
    LiftingUnit --> OtherLifters
    
    IntelLifter --> LowUIR["LowUIR Statements"]
    ARMLifter --> LowUIR
    MIPSLifter --> LowUIR
    EVMLifter --> LowUIR
    SPARCLifter --> LowUIR
    RISCVLifter --> LowUIR
    OtherLifters --> LowUIR
```

The `LiftingUnit` provides methods like `ParseInstruction` and `LiftInstruction` that work uniformly across all architectures. Each lifter translates architecture-specific instructions into the common LowUIR intermediate representation.

Sources: [README.md:229-271]()

## ARM Architecture Support

B2R2 supports both 32-bit ARM (ARMv7) and 64-bit ARM (AArch64/ARMv8), including automatic mode switching between ARM and Thumb instruction sets.

### ARM Mode Switching

ARM processors can execute instructions in different modes:

```mermaid
graph LR
    ARMMode["ARM Mode<br/>32-bit instructions"]
    ThumbMode["Thumb Mode<br/>16-bit instructions"]
    
    ARMMode -->|"BX/BLX with LSB=1"| ThumbMode
    ThumbMode -->|"BX/BLX with LSB=0"| ARMMode
    
    subgraph "Mode Detection"
        LSB["Check LSB of<br/>target address"]
    end
    
    LSB --> ARMMode
    LSB --> ThumbMode
```

The lifter automatically detects and handles mode transitions during CFG construction. Branch instructions that change modes (BX, BLX) are tracked, and the CFG builder switches the instruction set accordingly.

### Architecture Variants

- **ARM32 (ARMv7)**: 32-bit ARM with Thumb-2 support
- **ARM64 (AArch64)**: 64-bit ARM with new instruction encoding
- **Thumb**: Compressed 16-bit instruction set for ARM32

The ARM lifters parse both regular ARM instructions and SIMD instructions (NEON), though SIMD support is still being expanded.

Sources: [README.md:90-106]()

## MIPS Architecture Support

B2R2 supports both MIPS32 and MIPS64 architectures with full instruction parsing, disassembly, and lifting to LowUIR.

### MIPS Features

```mermaid
graph TB
    subgraph "MIPS Characteristics"
        RISC["RISC architecture<br/>Simple instruction set"]
        DelaySlot["Branch delay slots<br/>One instruction after branch"]
        Endian["Big/Little endian<br/>Configurable"]
    end
    
    subgraph "MIPS Variants"
        MIPS32["MIPS32<br/>32-bit addressing"]
        MIPS64["MIPS64<br/>64-bit addressing"]
    end
    
    RISC --> MIPS32
    RISC --> MIPS64
    DelaySlot --> MIPS32
    DelaySlot --> MIPS64
    Endian --> MIPS32
    Endian --> MIPS64
```

The MIPS lifter correctly handles:
- Branch delay slots (the instruction following a branch executes regardless)
- Conditional moves
- Load/store alignment requirements
- Exception frame parsing in ELF binaries

MIPS CFG recovery uses generic strategies rather than architecture-specific techniques, which is sufficient for most binaries but may miss some complex control flow patterns.

Sources: [README.md:108-124](), [CHANGELOG.md:78-89]()

## EVM Architecture and Specialized CFG Recovery

The Ethereum Virtual Machine (EVM) has unique characteristics that require specialized CFG recovery strategies. EVM bytecode presents significant challenges for static analysis due to its stack-based architecture, computed jumps, and lack of explicit function boundaries.

### EVM CFG Recovery System

```mermaid
graph TB
    subgraph "EVM-Specific Context"
        EVMFuncUserContext["EVMFuncUserContext<br/>Stack tracking & conditions"]
        EVMExeCtx["EVMExeCtx<br/>Stack offset & path conditions"]
        CP["LowUIRSensitiveConstantPropagation<br/>Path-sensitive analysis"]
    end
    
    subgraph "Function Detection"
        PubFunc["Public Function Detection<br/>msg.data & function signatures"]
        FuncEntry["Function Entry Detection<br/>Multi-def analysis"]
        SharedRegion["Shared Region Detection<br/>Multiple entry points"]
    end
    
    subgraph "CFG Building"
        EVMCFGRecovery["EVMCFGRecovery<br/>Main strategy"]
        PathSensitive["Path-sensitive dataflow<br/>Track execution contexts"]
        PolyJump["Polymorphic Jump Handling<br/>Multiple definition sites"]
    end
    
    EVMFuncUserContext --> CP
    CP --> PathSensitive
    
    PathSensitive --> EVMCFGRecovery
    PubFunc --> EVMCFGRecovery
    FuncEntry --> EVMCFGRecovery
    SharedRegion --> EVMCFGRecovery
    PolyJump --> EVMCFGRecovery
```

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:1-900](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:1-201]()

### Path-Sensitive Execution Context

EVM CFG recovery tracks execution contexts to handle path-sensitive analysis:

```mermaid
graph TB
    subgraph "Execution Context"
        StackOffset["Stack Offset<br/>Current stack depth"]
        Conditions["Path Conditions<br/>Map[ProgramPoint -> bool]"]
    end
    
    subgraph "Context Management"
        MaxCtx["Maximum Contexts Per Vertex<br/>Limit: 8"]
        FixpointCheck["Fixpoint Detection<br/>Back edge handling"]
        Pruning["Infeasible Path Pruning<br/>Condition inconsistency"]
    end
    
    StackOffset --> MaxCtx
    Conditions --> Pruning
    Pruning --> FixpointCheck
    
    subgraph "Use Cases"
        CallDetect["Call Fallthrough Detection<br/>Distinguish calls from jumps"]
        TryCatch["Try-Catch Handling<br/>Avoid infeasible paths"]
    end
    
    FixpointCheck --> CallDetect
    Pruning --> TryCatch
```

The `EVMExeCtx` type [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:192-198]() tracks:
- **Stack Offset**: The current stack pointer offset from function entry
- **Conditions**: A map from program points to boolean values representing path conditions

This enables the analysis to:
1. Distinguish different execution paths through the same code
2. Detect infeasible paths by checking condition consistency
3. Handle EVM's try-catch mechanism by avoiding impossible exception paths

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:192-198](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:192-198]()

### Public Function Detection

EVM contracts expose public functions through a dispatcher mechanism. The analyzer detects these patterns:

```mermaid
graph LR
    MsgData["msg.data<br/>Calldata input"]
    Division["Division or Shift<br/>Extract 4-byte selector"]
    Bitmask["AND with 0xffffffff<br/>Isolate function signature"]
    Compare["EQ comparison<br/>Match function hash"]
    
    MsgData --> Division
    Division --> Bitmask
    Bitmask --> Compare
    Compare --> Branch["Conditional Branch<br/>Jump to function"]
```

The function `tryDetectPubFunc` [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:96-106]() identifies this pattern by checking for:
- `msg.data` division or shift operations (extracting the function selector)
- AND operation with `0xffffffff` (4-byte mask)
- Equality comparison with a constant hash value

When detected, the analysis treats the branch target as a public function entry point and marks it in the `EVMFuncUserContext`.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:64-106]()

### Function Entry Detection

Unlike traditional binaries with explicit function symbols, EVM bytecode requires heuristic-based function entry detection:

```mermaid
graph TB
    PolyJump["Polymorphic Jump<br/>Multiple definition sites"]
    
    DefSites["Collect Definition Sites<br/>Where jump target is defined"]
    
    FindPath["Find Feasible Path<br/>BFS from each def site"]
    
    Intersect["Intersect Paths<br/>Find common ancestors"]
    
    EntryPoint["Function Entry Point<br/>Earliest common vertex"]
    
    Heuristics["Entry Point Heuristics<br/>Filter invalid candidates"]
    
    PolyJump --> DefSites
    DefSites --> FindPath
    FindPath --> Intersect
    Intersect --> EntryPoint
    EntryPoint --> Heuristics
    
    subgraph "Heuristic Filters"
        NotAbstract["Not an abstract vertex"]
        NotFallthrough["Not after fallthrough"]
        NotCondBranch["Not conditional target"]
    end
    
    Heuristics --> NotAbstract
    Heuristics --> NotFallthrough
    Heuristics --> NotCondBranch
```

The `findFunctionEntry` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:280-307]() applies heuristics:
1. **Not already a function**: Skip abstract vertices
2. **Not after call-fallthrough**: The instruction after a call cannot be an entry
3. **Not after fallthrough**: A non-branch successor cannot be an entry
4. **Avoid conditional targets**: Conditional branch targets are less likely to be entries

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:226-307]()

### Shared Region Detection

Shared regions are code segments reachable from multiple functions. The analysis detects these by identifying polymorphic jumps (jumps with multiple definition sites):

```mermaid
graph TB
    Function1["Function A"] --> SharedCode["Shared Code Region"]
    Function2["Function B"] --> SharedCode
    Function3["Function C"] --> SharedCode
    
    SharedCode --> Exit["Common Exit"]
    
    subgraph "Detection"
        MultiDef["Multiple Def Sites<br/>Jump target defined in >1 place"]
        PathIntersect["Path Intersection<br/>Find common entry point"]
    end
    
    MultiDef --> PathIntersect
    PathIntersect --> IntroduceShared["Introduce Shared Region<br/>Mark as separate function"]
```

The function `findAndIntroduceSharedRegion` [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:226-240]() handles this by:
1. Finding paths from all definition sites to the jump vertex
2. Computing the intersection of these paths
3. Identifying the earliest common vertex as the shared region entry
4. Marking it as a shared region in the `EVMFuncUserContext`

This prevents incorrect function boundaries and enables proper inter-procedural analysis.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:226-240]()

### Stack Pointer Tracking

EVM's stack-based architecture requires precise stack pointer tracking to resolve indirect jumps and detect return instructions:

```mermaid
graph LR
    subgraph "Stack Operations"
        Push["PUSH operations<br/>Increment stack"]
        Pop["POP/DUP operations<br/>Modify stack"]
        Swap["SWAP operations<br/>Reorder stack"]
    end
    
    subgraph "Stack Analysis"
        Delta["Compute Stack Delta<br/>Per basic block"]
        Offset["Track Stack Offset<br/>Per execution context"]
        ReturnDetect["Return Detection<br/>Jump uses incoming var"]
    end
    
    Push --> Delta
    Pop --> Delta
    Swap --> Delta
    
    Delta --> Offset
    Offset --> ReturnDetect
```

The `computeStackPointerDelta` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:116-147]() analyzes each statement to track stack depth changes. The `findLatestStackOffset` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:328-334]() combines this with execution context information to determine the exact stack state at any program point.

Return instruction detection (`analyzeReturnInfo` [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:342-353]()) uses this information:
- Jumps using incoming variables (fake vars with identifier 0) are returns
- The return target's stack offset is extracted
- The function's stack pointer difference is recorded

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:328-353](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:116-147]()

### EVM Function Summarization

The `EVMFunctionSummarizer` creates abstract representations of EVM functions:

```mermaid
graph TB
    subgraph "Function Summary Inputs"
        RetStatus["Return Status<br/>NoRet/NotNoRet"]
        Unwinding["Unwinding Bytes<br/>Stack cleanup amount"]
        RetStackOff["Return Target Stack Offset<br/>Where return addr is stored"]
    end
    
    subgraph "Rundown Generation"
        LoadJumpDst["Load Jump Destination<br/>From stack[retStackOff]"]
        AdjustSP["Adjust Stack Pointer<br/>Add unwinding amount"]
        InterJmp["Inter-procedural Jump<br/>Return to caller"]
    end
    
    RetStatus --> Rundown["Generate Rundown"]
    Unwinding --> Rundown
    RetStackOff --> Rundown
    
    Rundown --> LoadJumpDst
    LoadJumpDst --> AdjustSP
    AdjustSP --> InterJmp
    
    InterJmp --> FunctionAbstraction["FunctionAbstraction<br/>Used for abstract vertices"]
```

The summarizer generates a "rundown" sequence [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:45-62]() that simulates the function's effect:
- Loads the return address from the stack at the computed offset
- Adjusts the stack pointer by the unwinding amount
- Performs an inter-procedural jump back to the caller

This abstraction is used to create abstract vertices in the CFG representing function calls.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:38-76]()

## SPARC Architecture

SPARC (Scalable Processor Architecture) support includes:
- Full instruction parsing and disassembly
- Lifting to LowUIR
- Register window mechanism support

SPARC's register windows are a unique feature where function calls shift the register set, providing automatic parameter passing and local variable allocation. The lifter handles this by modeling register window operations explicitly in the IR.

Sources: [README.md:171-178](), [CHANGELOG.md:65-66]()

## RISC-V Architecture

RISC-V is a modern, open-source RISC ISA with multiple variants:
- **RV32**: 32-bit base integer instruction set
- **RV64**: 64-bit base integer instruction set
- **Extensions**: Support for multiply/divide (M), atomic (A), floating-point (F, D), and compressed (C) instructions

B2R2 provides full parsing, disassembly, and lifting for RISC-V instructions. The modular extension model is reflected in the parser, which handles standard and compressed instruction formats.

Sources: [README.md:189-196](), [CHANGELOG.md:59]()

## Other Architectures

### AVR (Atmel AVR)

AVR is an 8-bit microcontroller architecture commonly used in Arduino and embedded systems:
- Full instruction parsing, disassembly, and lifting
- Support for Harvard architecture (separate program and data memory)
- Flash program memory addressing

Sources: [README.md:144-151](), [CHANGELOG.md:110]()

### PowerPC (PPC32)

PowerPC 32-bit architecture support includes:
- Complete instruction set parsing and lifting
- Big-endian byte order
- AltiVec/VMX vector instruction support (partial)

Sources: [README.md:162-169](), [CHANGELOG.md:59,72]()

### S390/S390x

IBM System/390 (31-bit) and z/Architecture (64-bit) support:
- Instruction parsing and disassembly
- Big-endian byte order
- CISC-style instruction set

Sources: [README.md:198-205](), [CHANGELOG.md:20-21]()

### TMS320C6000

Texas Instruments DSP architecture:
- Instruction parsing and disassembly only
- No lifting to LowUIR (architecture-specific features complicate IR generation)

Sources: [README.md:135-142]()

### PA-RISC

HP Precision Architecture:
- 32-bit and 64-bit variants
- Instruction parsing and disassembly
- No lifting support yet

Sources: [README.md:153-160](), [CHANGELOG.md:20,43]()

### SH4 (SuperH)

Renesas SuperH 4 architecture:
- Instruction parsing and disassembly
- No lifting support
- Commonly found in embedded devices

Sources: [README.md:180-187]()

## Architecture Selection

The ISA type encapsulates architecture selection throughout B2R2:

```mermaid
graph TB
    ISA["ISA Type<br/>Architecture specification"]
    
    subgraph "ISA Components"
        Arch["Architecture enum<br/>Intel/ARM/MIPS/EVM/etc."]
        Endian["Endianness<br/>Little/Big"]
        WordSize["Word Size<br/>8/16/32/64/256 bits"]
    end
    
    ISA --> Arch
    ISA --> Endian
    ISA --> WordSize
    
    subgraph "Active Patterns"
        IsX86["IsX86<br/>Match Intel x86"]
        IsARM["IsARM<br/>Match ARM variants"]
        IsMIPS["IsMIPS<br/>Match MIPS variants"]
    end
    
    ISA --> IsX86
    ISA --> IsARM
    ISA --> IsMIPS
    
    subgraph "Consumers"
        BinHandle["BinHandle"]
        Lifters["Architecture Lifters"]
        Analysis["Analysis Components"]
    end
    
    ISA --> BinHandle
    BinHandle --> Lifters
    BinHandle --> Analysis
```

The ISA type provides active patterns for convenient architecture matching throughout the codebase, enabling conditional logic based on the target architecture. For details on the ISA type, see [ISA Definitions](#2.3).

Sources: [README.md:260-261]()

---

# Page: Instruction Lifting Process

# Instruction Lifting Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [B2R2.sln](B2R2.sln)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



## Purpose and Scope

This page documents the instruction lifting pipeline in B2R2's Front-End layer, explaining how raw binary bytes are transformed into architecture-independent LowUIR statements. The process involves three key components: `ISA` (architecture specification), `BinHandle` (unified binary access interface), and `LiftingUnit` (instruction parsing and lifting interface).

For information about binary file format parsing (ELF, PE, Mach-O), see [Binary File Formats](#3.1). For architecture-specific lifting details, see [Intel Architecture Support](#3.2) and [Other Architecture Support](#3.3). For the BinIR intermediate representation itself, see [BinIR: Intermediate Representation](#2.4).

---

## Lifting Pipeline Overview

The instruction lifting process transforms raw bytes into architecture-independent intermediate representation through a multi-stage pipeline:

```mermaid
graph TB
    Bytes["Raw Bytes<br/>(byte array)"]
    ISA["ISA Object<br/>Architecture + Endian + WordSize"]
    BinHandle["BinHandle<br/>Unified Binary Interface"]
    LiftingUnit["LiftingUnit<br/>Parsing and Lifting"]
    Parser["Architecture-Specific Parser<br/>IInstructionParsable"]
    Instruction["Parsed Instruction<br/>Architecture-specific type"]
    Lifter["Architecture-Specific Lifter<br/>Translate to IR"]
    LowUIR["LowUIR Statements<br/>Stmt[]"]
    
    Bytes --> BinHandle
    ISA --> BinHandle
    BinHandle -->|"NewLiftingUnit()"| LiftingUnit
    LiftingUnit -->|"ParseInstruction(addr)"| Parser
    Parser --> Instruction
    LiftingUnit -->|"LiftInstruction(ins)"| Lifter
    Instruction --> Lifter
    Lifter --> LowUIR
    
    style BinHandle fill:#e1f5ff,stroke:#333,stroke-width:2px
    style LiftingUnit fill:#ffe1e1,stroke:#333,stroke-width:2px
    style LowUIR fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Lifting Pipeline Flow**

The process follows these steps:

1. **ISA Configuration**: Create an `ISA` object specifying the target architecture, endianness, word size, and optional flags
2. **BinHandle Creation**: Construct a `BinHandle` with binary bytes and the ISA specification
3. **LiftingUnit Acquisition**: Obtain a `LiftingUnit` instance from the `BinHandle`
4. **Instruction Parsing**: Use `ParseInstruction(addr)` to decode bytes at a specific address into an architecture-specific instruction object
5. **IR Lifting**: Use `LiftInstruction(ins)` to translate the parsed instruction into an array of LowUIR statements

Sources: [README.md:254-271]()

---

## ISA Type: Architecture Specification

The `ISA` type encapsulates all architecture-specific configuration required for instruction parsing and lifting. It is immutable and serves as the primary way to specify target architecture throughout B2R2.

### ISA Construction

`ISA` provides multiple constructors to support various initialization patterns:

| Constructor Pattern | Example | Description |
|---------------------|---------|-------------|
| `ISA(arch)` | `ISA(Architecture.Intel)` | Uses default endianness and word size for architecture |
| `ISA(arch, wordSize)` | `ISA(Architecture.Intel, WordSize.Bit32)` | Specifies word size, uses default endianness |
| `ISA(arch, endian)` | `ISA(Architecture.ARMv7, Endian.Big)` | Specifies endianness, uses default word size |
| `ISA(arch, endian, wordSize)` | `ISA(Architecture.MIPS, Endian.Little, WordSize.Bit64)` | Full manual specification |
| `ISA(arch, endian, wordSize, flags)` | `ISA(Architecture.Python, Endian.Little, WordSize.Bit64, int PythonVersion.Python312)` | Includes architecture-specific flags |
| `ISA(isaName: string)` | `ISA("amd64")` | String-based initialization |

### Supported ISA Strings

The string constructor accepts various common architecture names:

```fsharp
// Intel architectures
ISA("x86")        // 32-bit Intel
ISA("x64")        // 64-bit Intel (also: "x86-64", "amd64", "i386")

// ARM architectures
ISA("armv7")      // ARMv7 little-endian (also: "armv7le", "armel", "armhf")
ISA("armv7be")    // ARMv7 big-endian
ISA("aarch64")    // ARMv8 64-bit (also: "armv8a64")
ISA("aarch32")    // ARMv8 32-bit (also: "armv8a32")

// MIPS architectures
ISA("mips32")     // MIPS32 big-endian
ISA("mips32le")   // MIPS32 little-endian (also: "mipsel")
ISA("mips64")     // MIPS64 big-endian
ISA("mips64le")   // MIPS64 little-endian (also: "mips64el")

// Other architectures
ISA("evm")        // Ethereum Virtual Machine
ISA("wasm")       // WebAssembly
ISA("riscv64")    // RISC-V 64-bit
ISA("sparc64")    // SPARC 64-bit
```

### ISA Properties

```fsharp
type ISA =
    member Arch: Architecture       // CPU architecture enum
    member Endian: Endian          // Little or Big endian
    member WordSize: WordSize      // Bit width (8, 16, 32, 64, 128, 256)
    member Flags: int              // Architecture-specific flags
    member IsX86: bool             // True if 32-bit Intel
    member IsX64: bool             // True if 64-bit Intel
```

### Architecture-Specific Flags

Some architectures use the `Flags` field for version or variant specification:

- **Python**: Stores `PythonVersion` enum (Python308 through Python315)
- **CIL**: Stores `CILKind` enum (CILOnly, CILx86, CILx64)

```fsharp
// Python with specific version
let isa = ISA(PythonVersion.Python312)
// CIL with target platform
let isa = ISA(CILKind.CILx64)
```

### Active Patterns for ISA Matching

The `ISA` module provides active patterns for convenient architecture detection:

```fsharp
match isa with
| X86 -> (* 32-bit Intel *)
| X64 -> (* 64-bit Intel *)
| Intel -> (* Any Intel *)
| ARMv7 -> (* ARMv7 *)
| ARM32 -> (* ARMv7 or ARMv8 32-bit *)
| AArch64 -> (* ARMv8 64-bit *)
| MIPS -> (* Any MIPS *)
| MIPS32 -> (* MIPS 32-bit *)
| MIPS64 -> (* MIPS 64-bit *)
| EVM -> (* Ethereum VM *)
| _ -> (* Other architectures *)
```

Sources: [src/Core/ISA.fs:28-434](), [README.md:260]()

---

## BinHandle: Unified Binary Interface

`BinHandle` provides a unified interface for accessing binary files and creating lifting infrastructure. It abstracts away format-specific details (ELF, PE, Mach-O, WebAssembly) and provides consistent access to binary content regardless of the underlying file format.

### BinHandle Construction

```mermaid
graph LR
    subgraph "BinHandle Constructors"
        C1["BinHandle(bytes, ISA)"]
        C2["BinHandle(ISA)"]
        C3["BinHandle(filePath, ISA)"]
        C4["BinHandle(FileInfo)"]
    end
    
    subgraph "Internal Components"
        BinFile["BinFile<br/>Format parser"]
        BinReader["BinReader<br/>Endian-aware reader"]
        RegFactory["RegisterFactory<br/>Register definitions"]
    end
    
    C1 --> BinFile
    C2 --> BinFile
    C3 --> BinFile
    C4 --> BinFile
    
    BinFile --> BinReader
    BinFile --> RegFactory
```

**BinHandle Construction Patterns**

| Constructor | Use Case | Example |
|-------------|----------|---------|
| `BinHandle(bytes: byte[], isa: ISA)` | Raw byte analysis | `BinHandle([| 0x90uy |], ISA("x64"))` |
| `BinHandle(isa: ISA)` | Empty handle for lifting setup | `BinHandle(ISA("armv7"))` |
| `BinHandle(path: string, isa: ISA)` | File-based analysis | `BinHandle("./a.out", ISA("x64"))` |
| `BinHandle(fileInfo: FileInfo)` | Automatic ISA detection from file | `BinHandle(FileInfo("./a.out"))` |

### Key BinHandle Members

```fsharp
type BinHandle =
    member ISA: ISA                           // Architecture specification
    member File: IFileFormat                  // Parsed binary file (ELF/PE/Mach-O)
    member RegisterFactory: IRegisterFactory  // Architecture register definitions
    member NewLiftingUnit(): LiftingUnit      // Create instruction lifter
```

The `RegisterFactory` provides access to architecture-specific register definitions:

- Register name to `RegisterID` mapping
- Register variable creation for IR building
- Register metadata (size, type, aliases)

Sources: [README.md:262](), [src/RearEnd/Repl/Program.fs:82]()

---

## LiftingUnit: Parsing and Lifting Interface

`LiftingUnit` is the primary interface for parsing instructions from bytes and lifting them to LowUIR. Each `BinHandle` can create a `LiftingUnit` instance that is configured for its architecture.

### LiftingUnit Workflow

```mermaid
sequenceDiagram
    participant Client
    participant LiftingUnit
    participant Parser as "IInstructionParsable"
    participant Lifter as "Architecture Lifter"
    participant Builder as "IRBuilder"
    
    Client->>LiftingUnit: ParseInstruction(addr)
    LiftingUnit->>Parser: Parse(bytes, addr)
    Parser-->>LiftingUnit: Instruction object
    LiftingUnit-->>Client: Instruction
    
    Client->>LiftingUnit: LiftInstruction(ins)
    LiftingUnit->>Lifter: Translate(builder)
    Lifter->>Builder: Build LowUIR
    Builder-->>Lifter: Stmt[]
    Lifter-->>LiftingUnit: Stmt[]
    LiftingUnit-->>Client: Stmt[]
```

**LiftingUnit Operation Sequence**

### Core Lifting Operations

The `LiftingUnit` interface provides two primary operations:

**Instruction Parsing**:
```fsharp
member ParseInstruction: addr: Addr -> Instruction
```

Decodes raw bytes at the specified address into an architecture-specific `Instruction` object. The parser:
- Reads bytes from the binary starting at `addr`
- Determines instruction length based on architecture rules
- Creates an `Instruction` object containing opcode, operands, and metadata
- Handles architecture-specific decoding (e.g., VEX prefixes on Intel, mode switching on ARM)

**Instruction Lifting**:
```fsharp
member LiftInstruction: ins: Instruction -> Stmt[]
```

Translates an `Instruction` into an array of LowUIR statements. The lifter:
- Constructs an `IRBuilder` for the target architecture
- Calls the instruction's `Translate(builder)` method
- Returns the array of `Stmt` objects representing the instruction's semantics

### Example Usage

```fsharp
open B2R2
open B2R2.FrontEnd

let isa = ISA("amd64")
let bytes = [| 0x65uy; 0xffuy; 0x15uy; 0x10uy; 0x00uy; 0x00uy; 0x00uy |]
let hdl = BinHandle(bytes, isa)
let lifter = hdl.NewLiftingUnit()

// Parse instruction at offset 0
let ins = lifter.ParseInstruction(0UL)
printfn "Disassembly: %s" (ins.Disasm())

// Lift to LowUIR
let stmts = lifter.LiftInstruction(ins)
stmts |> Array.iter (fun stmt ->
    printfn "%s" (PrettyPrinter.ToString(stmt)))
```

Sources: [README.md:263-266](), [src/RearEnd/Assembler/Program.fs:39-41]()

---

## Architecture-Specific Components

The lifting process delegates to architecture-specific implementations through well-defined interfaces.

### Component Architecture

```mermaid
graph TB
    subgraph "Generic Interfaces"
        IParsable["IInstructionParsable<br/>ParseInstruction()"]
        IRegFactory["IRegisterFactory<br/>Register definitions"]
        IRegNameAccessor["IRegisterNameAccessor<br/>GetRegisterName()"]
        IRegVarAccessor["IRegisterVarAccessor<br/>GetRegVar()"]
    end
    
    subgraph "Intel Implementation"
        IntelParser["Intel Parser<br/>Opcode decoding"]
        IntelLifter["Intel Lifter<br/>IR translation"]
        IntelRegFactory["Intel RegisterFactory<br/>x86/x64 registers"]
    end
    
    subgraph "ARM Implementation"
        ARMParser["ARM Parser<br/>ARM/Thumb decoding"]
        ARMLifter["ARM Lifter<br/>IR translation"]
        ARMRegFactory["ARM RegisterFactory<br/>ARM registers"]
    end
    
    subgraph "Other Architectures"
        MIPSImpl["MIPS Implementation"]
        EVMImpl["EVM Implementation"]
        OtherImpl["SPARC, RISC-V, AVR, etc."]
    end
    
    IParsable -.->|implements| IntelParser
    IParsable -.->|implements| ARMParser
    IRegFactory -.->|implements| IntelRegFactory
    IRegFactory -.->|implements| ARMRegFactory
    
    IntelParser --> IntelLifter
    ARMParser --> ARMLifter
```

**Architecture-Specific Implementation Structure**

### IInstructionParsable Interface

The parser interface defines instruction decoding:

```fsharp
type IInstructionParsable =
    abstract Parse: bytes: byte[] * addr: Addr -> Instruction
```

Each architecture implements this to handle:
- Variable-length instruction decoding (Intel, ARM Thumb)
- Fixed-length instruction decoding (ARM, MIPS, RISC-V)
- Opcode table lookup
- Operand extraction
- Instruction metadata (e.g., side effects, control flow)

### Register Factory Interfaces

Register definitions are accessed through factory interfaces:

**IRegisterNameAccessor**: Maps register IDs to names
```fsharp
type IRegisterNameAccessor =
    abstract GetRegisterName: RegisterID -> string
    abstract GetAllRegisterNames: unit -> string[]
```

**IRegisterVarAccessor**: Creates register variables for IR building
```fsharp
type IRegisterVarAccessor =
    abstract GetRegVar: RegisterID -> Expr
    abstract GetRegVar: string -> Expr
    abstract GetPseudoRegVar: PseudoRegisterID * int<rt> -> Expr
    abstract GetAllRegVars: unit -> Expr[]
    abstract GetGeneralRegVars: unit -> Expr[]
```

### GroundWork Factory Methods

The `GroundWork` module provides factory methods for creating architecture-specific components:

```fsharp
// Create instruction parser
GroundWork.CreateParser(reader: BinReader, isa: ISA): IInstructionParsable

// Create IR builder
GroundWork.CreateBuilder(isa: ISA, regFactory: IRegisterFactory): IRBuilder

// Create register factory
GroundWork.CreateRegisterFactory(isa: ISA): IRegisterFactory
```

These factory methods select the appropriate architecture implementation based on the `ISA` parameter.

Sources: [src/RearEnd/Assembler/Program.fs:50-52](), [src/RearEnd/Repl/Program.fs:84-88](), [src/BinIR.Tests/ParserTests.fs:33-44]()

---

## Instruction Object

The parsed `Instruction` object is an architecture-specific type that represents a single machine instruction. While the exact type varies by architecture, all instruction objects share common functionality.

### Common Instruction Interface

```fsharp
type Instruction =
    member Address: Addr                         // Instruction address
    member Length: uint32                        // Byte length
    member Bytes: byte[]                         // Raw bytes
    member Disasm: unit -> string               // Assembly string
    member Translate: IRBuilder -> Stmt[]       // Lift to LowUIR
    member GetNextAddrs: unit -> Addr[]         // Possible next addresses
```

### Instruction Properties

| Property | Type | Description |
|----------|------|-------------|
| `Address` | `Addr` (uint64) | Virtual address where instruction is located |
| `Length` | `uint32` | Size of instruction in bytes (variable for Intel, fixed for most RISC) |
| `Bytes` | `byte[]` | Raw byte representation of the instruction |
| `Disasm()` | `string` | Human-readable assembly syntax |
| `Translate(builder)` | `Stmt[]` | Semantic translation to LowUIR statements |
| `GetNextAddrs()` | `Addr[]` | Possible successor addresses (for control flow) |

### Architecture-Specific Instruction Types

Each architecture has its own instruction type with additional architecture-specific properties:

- **Intel**: VEX prefix information, REX prefix, opcode variants
- **ARM**: Condition codes, mode (ARM/Thumb), SIMD vector information
- **MIPS**: Delay slot information, branch likelihood hints
- **EVM**: Gas cost, stack effect

Sources: [src/RearEnd/Assembler/Program.fs:38-40]()

---

## LowUIR Statement Array

The lifting process produces an array of `Stmt` (statement) objects that represent the instruction's semantics in architecture-independent form.

### Statement Types

LowUIR defines several statement types, each serving a specific purpose:

| Statement Type | Syntax Example | Purpose |
|----------------|----------------|---------|
| `ISMark` | `(1) {` | Marks instruction start with unique ID |
| `IEMark` | `} // 1` | Marks instruction end with ID |
| `LMark` | `:label` | Defines a label for control flow |
| `Put` | `RAX := 0x1:I64` | Assigns value to register/temporary |
| `Store` | `[0x1000:I64] := RAX` | Writes to memory |
| `Jmp` | `jmp label` | Unconditional intraprocedural jump |
| `CJmp` | `if T_1:I1 then jmp L1 else jmp L2` | Conditional intraprocedural jump |
| `InterJmp` | `ijmp RAX` | Indirect interprocedural jump |
| `InterCJmp` | `if T_1:I1 then ijmp RAX else ijmp RBX` | Conditional interprocedural jump |
| `ExtCall` | `call printf(args):I32` | External function call |
| `SideEffect` | `!! syscall` | Side effects (syscalls, exceptions, etc.) |

### LowUIR Expression Types

Statements contain expressions built from these primitives:

- **Num**: Bit-vector constants with explicit type (e.g., `0x42:I64`)
- **Var**: Register variables (e.g., `RAX`, `R0`)
- **TmpVar**: Temporary variables (e.g., `T_1:I64`)
- **Load**: Memory reads (e.g., `[RAX]:I64`)
- **UnOp**: Unary operations (e.g., `-RAX`, `~RBX`)
- **BinOp**: Binary operations (e.g., `RAX + RBX`, `RAX & 0xFF:I64`)
- **RelOp**: Relational operations (e.g., `RAX > RBX`, `RAX = 0:I64`)
- **Cast**: Type conversions (e.g., `zext:I64(AL)`, `sext:I32(AX)`)
- **Ite**: Conditional expressions (e.g., `CF ? 1:I1 : 0:I1`)
- **Extract**: Bit extraction (e.g., `RAX[7:0]`)
- **Undefined**: Undefined values for unsupported operations

### Instruction Boundaries

Each lifted instruction is wrapped with `ISMark` and `IEMark` statements to delimit instruction boundaries:

```fsharp
[|
  ISMark(1u)              // Start of instruction 1
  (* ... instruction statements ... *)
  IEMark(1u)              // End of instruction 1
  ISMark(2u)              // Start of instruction 2
  (* ... instruction statements ... *)
  IEMark(2u)              // End of instruction 2
|]
```

This allows tools to track which IR statements correspond to which machine instructions, crucial for debugging, visualization, and program analysis.

Sources: [src/BinIR/LowUIR/Stmt.fs](), [src/BinIR.Tests/ParserTests.fs:51-75]()

---

## Complete Lifting Example

Here is a complete example demonstrating the full lifting pipeline from raw bytes to LowUIR statements:

```fsharp
open B2R2
open B2R2.FrontEnd
open B2R2.BinIR.LowUIR

// Step 1: Define architecture
let isa = ISA("amd64")
printfn "Architecture: %s" (isa.ToString())
// Output: Architecture: x86-64

// Step 2: Create BinHandle with bytes
let bytes = [| 0x48uy; 0x89uy; 0xC3uy |]  // mov rbx, rax
let hdl = BinHandle(bytes, isa)

// Step 3: Create LiftingUnit
let lifter = hdl.NewLiftingUnit()

// Step 4: Parse instruction
let ins = lifter.ParseInstruction(0UL)
printfn "Address: 0x%X" ins.Address
printfn "Length: %d bytes" ins.Length
printfn "Disassembly: %s" (ins.Disasm())
// Output: Address: 0x0
//         Length: 3 bytes
//         Disassembly: mov rbx, rax

// Step 5: Lift to LowUIR
let stmts = lifter.LiftInstruction(ins)
printfn "LowUIR (%d statements):" stmts.Length
stmts |> Array.iter (fun stmt ->
    printfn "  %s" (PrettyPrinter.ToString(stmt)))
// Output: LowUIR (3 statements):
//           (1) {
//           RBX := RAX
//           } // 1
```

### Multi-Instruction Lifting

For lifting sequences of instructions:

```fsharp
let liftSequence (lifter: LiftingUnit) startAddr count =
    let rec liftNext addr remaining acc =
        if remaining = 0 then List.rev acc
        else
            let ins = lifter.ParseInstruction(addr)
            let stmts = lifter.LiftInstruction(ins)
            let nextAddr = addr + uint64 ins.Length
            liftNext nextAddr (remaining - 1) (stmts :: acc)
    liftNext startAddr count []
    |> Array.concat

// Lift 5 instructions starting at address 0x1000
let allStmts = liftSequence lifter 0x1000UL 5
```

### Handling Lifting Errors

Architecture-specific lifters may generate `Undefined` expressions or `SideEffect` statements for unsupported instructions:

```fsharp
let checkForUnsupported (stmts: Stmt[]) =
    stmts |> Array.exists (function
        | Put(_, Undefined(_, comment)) ->
            printfn "Warning: Undefined operation: %s" comment
            true
        | SideEffect(UnsupportedExtension) ->
            printfn "Warning: Unsupported CPU extension"
            true
        | SideEffect(UnsupportedFP) ->
            printfn "Warning: Unsupported floating-point operation"
            true
        | _ -> false)
```

Sources: [README.md:254-271](), [src/RearEnd/Assembler/Program.fs:37-58]()

---

## Integration with Analysis Pipeline

The lifted LowUIR statements serve as input to B2R2's middle-end analysis components.

```mermaid
graph LR
    subgraph "Front-End Output"
        Stmts["LowUIR Stmt[]<br/>from LiftingUnit"]
    end
    
    subgraph "Middle-End Consumers"
        BBLFactory["BBLFactory<br/>Basic block construction"]
        ConcEval["ConcEval<br/>Concrete evaluation"]
        CFGRecovery["CFG Recovery<br/>Control flow analysis"]
    end
    
    subgraph "Further Processing"
        LowUIRCFG["LowUIRCFG<br/>Control flow graph"]
        SSALifter["SSA Lifter<br/>SSA transformation"]
        SSACFG["SSACFG<br/>SSA form CFG"]
    end
    
    Stmts --> BBLFactory
    Stmts --> ConcEval
    Stmts --> CFGRecovery
    
    BBLFactory --> LowUIRCFG
    CFGRecovery --> LowUIRCFG
    LowUIRCFG --> SSALifter
    SSALifter --> SSACFG
```

**Integration with Middle-End Analysis**

The lifted statements flow into:

- **BBLFactory** ([Basic Block Management](#4.2)): Organizes statements into basic blocks
- **ConcEval** ([Concrete Evaluation](#4.7)): Executes IR statements concretely for testing
- **CFG Recovery** ([CFG Recovery System](#4.1)): Builds control flow graphs from IR
- **SSA Transformation** ([SSA Transformation](#4.3.2)): Converts to Static Single Assignment form

Sources: High-level architecture diagrams

---

## Summary

The instruction lifting process in B2R2 follows this pipeline:

1. **ISA Configuration**: Specify target architecture via `ISA` object
2. **BinHandle Creation**: Construct unified binary interface with `BinHandle(bytes, isa)`
3. **LiftingUnit Acquisition**: Get architecture-configured lifter via `hdl.NewLiftingUnit()`
4. **Instruction Parsing**: Decode bytes to instruction via `lifter.ParseInstruction(addr)`
5. **IR Lifting**: Translate instruction to LowUIR via `lifter.LiftInstruction(ins)`
6. **Middle-End Processing**: Feed LowUIR statements to analysis components

Key interfaces:
- `ISA`: Immutable architecture specification
- `BinHandle`: Unified binary access and lifter factory
- `LiftingUnit`: Parsing and lifting interface
- `IInstructionParsable`: Architecture-specific parser contract
- `IRegisterFactory`: Register definition and IR variable creation

This architecture enables B2R2 to support multiple architectures (Intel, ARM, MIPS, EVM, etc.) through a common lifting interface while allowing architecture-specific optimizations in the implementation.

Sources: [README.md:254-271](), [src/Core/ISA.fs:28-434](), [src/RearEnd/Assembler/Program.fs:47-58](), [src/RearEnd/Repl/Program.fs:82-91]()

---

# Page: Middle-End: Analysis Components

# Middle-End: Analysis Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



## Purpose and Scope

The Middle-End provides sophisticated program analysis capabilities that operate on the intermediate representation (BinIR) produced by the Front-End. This layer transforms low-level binary code into analyzable structures and performs various analyses to understand program behavior. The Middle-End consists of:

- **CFG Recovery** - Reconstructing control flow graphs from binary code
- **DataFlow Analysis** - Tracking value propagation through programs
- **SSA Transformation** - Converting to Static Single Assignment form
- **Dominance Analysis** - Computing dominance relationships in control flow

For details on binary parsing and instruction lifting, see [Front-End: Binary Parsing and Lifting](#3). For user-facing tools built on these analyses, see [Rear-End: Tools and Utilities](#5).

This page provides an architectural overview of these components. Detailed documentation for each subsystem is available in:
- [CFG Recovery System](#4.1) - Multi-threaded CFG recovery
- [DataFlow Analysis Framework](#4.3) - Sparse dataflow computation
- [SSA Transformation](#4.3.2) - Phi placement and variable renaming
- [Dominance Analysis](#4.5) - Dominance computation algorithms

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](), [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj]()

## Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        RM["RecoveryMission<br/>Initiates analysis"]
    end
    
    subgraph "CFG Recovery"
        TM["TaskManager<br/>Coordinates workers"]
        TS["TaskScheduler<br/>State machine agent"]
        Workers["TaskWorker[]<br/>Parallel builders"]
        BuilderTable["CFGBuilderTable<br/>All function builders"]
        Strategy["ICFGBuildingStrategy<br/>CFGRecovery implementation"]
    end
    
    subgraph "Builder System"
        InternalBuilder["InternalFnCFGBuilder<br/>Binary functions"]
        ExternalBuilder["ExternalFnCFGBuilder<br/>Library functions"]
        Context["CFGBuildingContext<br/>Per-function state"]
        BBLFactory["BBLFactory<br/>Basic block creation"]
    end
    
    subgraph "DataFlow Analysis"
        ConstProp["ConstantPropagation<br/>Tracks constant values"]
        StackPtrProp["StackPointerPropagation<br/>Frame pointer tracking"]
        UntouchedVal["UntouchedValueAnalysis<br/>Parameter tracking"]
        VarPoint["VarPoint<br/>Variable at program point"]
    end
    
    subgraph "SSA Transformation"
        SSALifter["SSALifterFactory<br/>Creates SSA lifters"]
        PhiPlacement["Phi Placement<br/>Dominance frontier"]
        Renaming["Variable Renaming<br/>ID assignment"]
        Promotion["Stack Promotion<br/>Mem to StackVar"]
    end
    
    subgraph "Analysis Strategies"
        NoRetAnalysis["CondAwareNoretAnalysis<br/>Non-return detection"]
        JmpTblAnalysis["JmpTableAnalysis<br/>Switch tables"]
        FuncSummarizer["FunctionSummarizer<br/>Inter-procedural"]
    end
    
    subgraph "Output"
        Function["Function<br/>CFG + metadata"]
        LowUIRCFG["LowUIRCFG<br/>Control flow graph"]
        SSACFG["SSACFG<br/>SSA control flow graph"]
    end
    
    RM --> TM
    TM --> TS
    TM --> Workers
    TS --> BuilderTable
    Workers --> Strategy
    
    BuilderTable --> InternalBuilder
    BuilderTable --> ExternalBuilder
    InternalBuilder --> Context
    Context --> BBLFactory
    Context --> ConstProp
    
    Strategy --> NoRetAnalysis
    Strategy --> JmpTblAnalysis
    Strategy --> FuncSummarizer
    
    Context --> LowUIRCFG
    ConstProp --> VarPoint
    StackPtrProp --> VarPoint
    UntouchedVal --> VarPoint
    
    LowUIRCFG --> SSALifter
    SSALifter --> PhiPlacement
    PhiPlacement --> Renaming
    Renaming --> Promotion
    Promotion --> SSACFG
    
    InternalBuilder --> Function
    Function --> LowUIRCFG
    Function --> SSACFG
```

**Diagram: Middle-End Component Architecture**

This diagram shows the main classes and their relationships. The analysis proceeds from `RecoveryMission` which initiates the task-based parallel CFG recovery. Each function is built by a builder (`InternalFnCFGBuilder` or `ExternalFnCFGBuilder`) using a strategy (`ICFGBuildingStrategy`). DataFlow analyses operate on `VarPoint` abstractions to track values. SSA transformation converts the CFG to SSA form through phi placement and renaming.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](), [src/MiddleEnd/DataFlow/VarPoint.fs](), [src/MiddleEnd/SSA/SSALifterFactory.fs]()

## CFG Recovery System Overview

The CFG recovery system is the most important Middle-End component (cluster importance: 161.73). It uses a **multi-threaded task-based architecture** to reconstruct control flow graphs from binary code.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `RecoveryMission<'FnCtx, 'GlCtx>` | Entry point | Initiates CFG recovery with configurable contexts |
| `TaskManager<'FnCtx, 'GlCtx>` | Coordinator | Creates worker threads and manages task distribution |
| `TaskScheduler<'FnCtx, 'GlCtx>` | State machine | Agent-based mailbox pattern for coordination |
| `TaskWorker<'FnCtx, 'GlCtx>` | Worker thread | Processes CFG building tasks in parallel |
| `CFGBuilderTable<'FnCtx, 'GlCtx>` | Builder registry | Maps addresses to function builders |
| `ICFGBuildable<'FnCtx, 'GlCtx>` | Builder interface | Defines function building operations |

### Builder Implementations

**InternalFnCFGBuilder**: Builds CFGs for functions defined in the binary. Maintains per-function state including:
- `CFGBuildingContext<'FnCtx, 'GlCtx>` - Function-specific context
- `LowUIRCFG` - Control flow graph in LowUIR form
- `ConstantPropagation` - Incremental dataflow analysis
- `BBLFactory` - Basic block factory
- `CFGActionQueue` - Queue of pending actions

**ExternalFnCFGBuilder**: Represents external library functions. Stores metadata without building a full CFG:
- Entry point address
- Function name
- Non-returning status (`NonReturningStatus`)
- Caller tracking

### Recovery Process

The recovery process follows these steps:

1. **Initialization**: `RecoveryMission.Execute()` creates a `TaskManager` with `Environment.ProcessorCount / 2` worker threads
2. **Candidate Selection**: Strategy's `FindCandidates()` identifies initial function entry points
3. **Task Distribution**: `TaskScheduler` manages builder states via an agent mailbox
4. **Parallel Building**: `TaskWorker` threads process `CFGAction`s concurrently
5. **Dependency Management**: `FunctionDependenceMap` tracks inter-function dependencies using Tarjan's SCC algorithm for cycle detection
6. **Finalization**: Builders transition through states: `Initialized` → `InProgress` → `Verifying` → `Finished`

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:34-209](), [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs]()

## DataFlow Analysis Framework

The DataFlow Analysis Framework provides **sparse dataflow computation** on both LowUIR and SSA CFGs. All analyses operate on the `VarPoint` abstraction, which represents a variable at a specific program point.

### VarPoint Abstraction

```mermaid
graph LR
    VarPoint["VarPoint<br/>{ProgramPoint, VarKind}"]
    
    subgraph "VarKind Variants"
        Regular["Regular RegisterID<br/>Hardware registers"]
        Temporary["Temporary int<br/>IR temporaries"]
        Memory["Memory Addr option<br/>Memory locations"]
        StackLocal["StackLocal int<br/>Stack frame offsets"]
    end
    
    VarPoint --> Regular
    VarPoint --> Temporary
    VarPoint --> Memory
    VarPoint --> StackLocal
    
    subgraph "Used By"
        CP["ConstantPropagation"]
        SPP["StackPointerPropagation"]
        UVA["UntouchedValueAnalysis"]
    end
    
    Regular --> CP
    Regular --> SPP
    Regular --> UVA
    Temporary --> CP
    Memory --> CP
    StackLocal --> CP
    StackLocal --> SPP
```

**Diagram: VarPoint Type Structure**

The `VarPoint` type [src/MiddleEnd/DataFlow/VarPoint.fs:31-35]() combines a `ProgramPoint` (address + position) with a `VarKind` that categorizes the variable. This abstraction enables precise tracking of value flow through the program.

**Sources:** [src/MiddleEnd/DataFlow/VarPoint.fs]()

### Analysis Implementations

#### LowUIR-Level Analyses

**ConstantPropagation**: Tracks constant values through the CFG to resolve indirect branches and compute expressions. Uses sparse dataflow with incremental updates.

Key methods:
- `evaluateExpr()` - Evaluates expressions to constant domain values
- `MarkVertexAsPending()` - Marks vertices for reanalysis
- `MarkVertexAsRemoval()` - Handles vertex removal during CFG updates

**StackPointerPropagation**: Computes stack pointer values to identify stack frame accesses and local variables. Essential for understanding function calling conventions.

**UntouchedValueAnalysis**: Identifies parameters that are passed through unchanged, used by `CondAwareNoretAnalysis` to detect conditionally non-returning functions.

#### SSA-Level Analyses

Each LowUIR analysis has an SSA counterpart that operates more precisely on SSA form:
- `SSAConstantPropagation` - Conditional constant propagation on SSACFG
- `SSAStackPointerPropagation` - Stack pointer analysis on SSA
- `SSAUntouchedValueAnalysis` - Parameter tracking on SSA

**Sources:** [src/MiddleEnd/DataFlow/ConstantPropagation.fs](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](), [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](), [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](), [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs]()

### Sparse DataFlow Computation

The framework uses **sparse analysis** rather than dense dataflow, operating only on use-def chains rather than all program points. This provides significant performance improvements for large CFGs.

Key abstractions:
- `LowUIRSparseDataFlow.State<'Lattice>` - State for LowUIR analyses
- `SSASparseDataFlow.State<'Lattice>` - State for SSA analyses
- `ILattice<'T>` - Defines lattice operations (Bottom, Join, Subsume)
- `IDataFlowComputable<'VarPoint, 'Lattice, 'State, 'BasicBlock>` - Common interface

**Sources:** [src/MiddleEnd/DataFlow/VarPoint.fs:31-62](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]()

## SSA Transformation

The SSA transformation converts a `LowUIRCFG` into a `SSACFG` by applying the classical SSA construction algorithm with **phi placement** and **variable renaming**. Additionally, it performs **stack promotion** to convert memory operations on stack locals into SSA variables.

### Transformation Pipeline

```mermaid
graph TB
    Input["LowUIRCFG<br/>Input control flow graph"]
    
    Convert["convertToSSA<br/>Lift statements to SSA form"]
    DomInfo["computeDominatorInfo<br/>Lengauer-Tarjan algorithm"]
    FindDefs["findDefVars<br/>Identify definition sites"]
    PlacePhi["placePhis<br/>Use dominance frontier"]
    Rename["renameVars<br/>Variable renaming with counters"]
    Promote["promote<br/>Stack pointer propagation"]
    UpdatePhi["updatePhis<br/>Second phi placement pass"]
    
    Output["SSACFG<br/>SSA control flow graph"]
    
    Input --> Convert
    Convert --> DomInfo
    DomInfo --> FindDefs
    FindDefs --> PlacePhi
    PlacePhi --> Rename
    Rename --> UpdatePoints1["UpdatePPoints"]
    UpdatePoints1 --> Promote
    Promote --> UpdatePhi
    UpdatePhi --> UpdatePoints2["UpdatePPoints"]
    UpdatePoints2 --> Output
```

**Diagram: SSA Transformation Pipeline**

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:58-393]()

### Key Steps

**1. Convert to SSA**: The `convertToSSA()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:111-133]() lifts LowUIR statements to SSA form using `AST.translateStmts()`. It maintains mappings:
- `SSAVMap` - Maps LowUIR vertices to SSA vertices
- `AbstractVMap` - Maps call edges to abstract vertices

**2. Compute Dominance**: Uses `LengauerTarjanDominance.create()` to compute dominators and dominance frontiers [src/MiddleEnd/SSA/SSALifterFactory.fs:135-142]().

**3. Place Phis**: The `placePhis()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:188-209]() places phi functions at dominance frontiers using a worklist algorithm. Temporary variables are handled specially - phis are only placed at non-instruction-start positions.

**4. Rename Variables**: The `renameVars()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:313-320]() performs variable renaming using:
- `VarCountMap` - Counter for each variable kind
- `IDStack` - Stack of identifiers for each variable
- Depth-first traversal over the dominator tree

**5. Stack Promotion**: The `promote()` function [src/MiddleEnd/SSA/SSALifterFactory.fs:372-381]() runs `SSAStackPointerPropagation` to identify stack accesses at constant offsets and converts them to `StackVar` SSA variables. This eliminates memory operations where possible.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:58-425]()

### SSALifterFactory Usage

The factory provides multiple creation methods:

```
SSALifterFactory.Create(hdl: BinHandle)
SSALifterFactory.Create(hdl, stmtProcessor: IStmtPostProcessor)
SSALifterFactory.Create(hdl, callback: ISSAVertexCallback)
SSALifterFactory.Create(hdl, stmtProcessor, callback)
```

The `ISSAVertexCallback` interface [src/MiddleEnd/SSA/ISSAVertexCallback.fs:32-41]() allows custom processing during SSA vertex creation, used by the `SSALifter` strategy to compute frame distances.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:395-425](), [src/MiddleEnd/SSA/ISSAVertexCallback.fs]()

## Analysis Strategies

Analysis strategies implement the `ICFGBuildingStrategy<'FnCtx, 'GlCtx>` interface to customize CFG recovery behavior. They define how `CFGAction`s are processed and coordinate different analyses.

### Strategy Interface

The `ICFGBuildingStrategy` interface [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]() defines:

| Method | Purpose |
|--------|---------|
| `ActionPrioritizer` | Prioritizes CFG actions in the queue |
| `AllowBBLOverlap` | Whether to allow overlapping basic blocks |
| `FindCandidates` | Initial function entry points |
| `OnAction` | Processes each CFG action |
| `OnCreate` | Called when builder is created |
| `OnFinish` | Called when action queue is empty |
| `OnCyclicDependency` | Resolves cyclic dependencies |
| `FindCandidatesForPostProcessing` | Post-recovery candidates |

### CFGRecovery Strategy

The `CFGRecovery<'FnCtx, 'GlCtx>` class [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:137-235]() is the base CFG building strategy. It coordinates multiple sub-analyses:

**Components**:
- `IFunctionSummarizable<'FnCtx, 'GlCtx>` - Function summarization
- `IJmpTableAnalyzable<'FnCtx, 'GlCtx>` - Jump table recovery
- `ISyscallAnalyzable` - System call handling
- `ICFGAnalysis<_>` - Post-analysis (SSA lifting, NoRet analysis)

**Action Processing**: The `OnAction` method [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:168-170]() delegates to `onAction()` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]() which handles different `CFGAction` types:

- `InitiateCFG` - Starts CFG building by scanning initial BBLs
- `ExpandCFG` - Expands CFG by processing program points
- `MakeCall` / `MakeTlCall` - Creates call edges
- `MakeIndCall` - Handles indirect calls
- `MakeSyscall` - Connects system call edges
- `MakeIndEdges` - Recovers indirect branches via jump table analysis
- `StartTblRec` / `EndTblRec` - Jump table entry recovery
- `UpdateCallEdges` - Updates call edges when callee changes
- `WaitForCallee` - Suspends until callee is built

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

### CondAwareNoretAnalysis

The `CondAwareNoretAnalysis` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-262]() identifies non-returning functions, including **conditionally non-returning** functions that only return when certain parameters are non-zero (e.g., `assert()`, `error()`).

**Algorithm**:
1. Collect abstract call sites with fallthrough edges (`collectReturningAbsPPs`)
2. For each returning abstract vertex, check if it's conditionally non-returning
3. Use `UntouchedValueAnalysis` to track which parameter is checked
4. Compute dominance relationships to determine function's overall returning status
5. Assign status: `NoRet`, `ConditionalNoRet(nth)`, `NotNoRet`, or `UnknownNoRet`

The analysis operates on both LowUIR and SSA CFGs through the `ICFGAnalysis` interface, with SSA providing more precise results.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs]()

### JmpTableAnalysis

The `JmpTableAnalysis<'FnCtx, 'GlCtx>` [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]() identifies switch/jump tables through **symbolic expression analysis**. It performs:

1. **Expression Finding**: Locate indirect jump expression in CFG
2. **Symbolic Expansion**: Recursively substitute definitions up to `MaxDepth = 7`
3. **Pattern Matching**: Detect patterns like `base + Load(table + index * size)`
4. **Constant Folding**: Fold constants to extract table address and base
5. **Validation**: Check if table address is in text/data sections

The analysis uses either SSA-based or LowUIR-based constant propagation depending on configuration.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs]()

### SSALifter Strategy

The `SSALifter` strategy [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-92]() wraps SSA transformation as a post-analysis. It implements `ICFGAnalysis<unit -> SSACFG>` to:

1. Create an `SSALifterFactory` with a custom callback
2. The callback computes frame distances for call sites using stack pointer values
3. Lift the LowUIRCFG to SSACFG
4. Store frame distances in `IntraCallTable`

This enables precise parameter tracking for conditional non-returning analysis.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs]()

## Analysis Pipeline Flow

The following diagram shows how data flows through the complete analysis pipeline:

```mermaid
graph TD
    subgraph "1. Binary Input"
        Bytes["Raw Bytes"]
        Parser["Instruction Parser"]
        Lifter["Instruction Lifter"]
    end
    
    subgraph "2. CFG Construction"
        BBLFactory["BBLFactory<br/>Scan and create BBLs"]
        CFGBuilder["ICFGBuildable<br/>Build edges"]
        ActionQueue["CFGActionQueue<br/>Process actions"]
    end
    
    subgraph "3. Incremental DataFlow"
        CP["ConstantPropagation<br/>Resolve indirect jumps"]
        SPP["StackPointerPropagation<br/>Track stack frame"]
        JTA["JmpTableAnalysis<br/>Detect switch tables"]
    end
    
    subgraph "4. CFG Refinement"
        LowUIRCFG["LowUIRCFG<br/>Complete CFG"]
        Overlap["Check overlap with<br/>next function"]
        Rollback["Rollback if necessary"]
    end
    
    subgraph "5. SSA Transformation"
        SSAConvert["Convert to SSA"]
        DomAnalysis["Compute dominance"]
        PhiPlace["Place phi functions"]
        VarRename["Rename variables"]
        StackPromo["Promote stack vars"]
    end
    
    subgraph "6. SSA-Level Analysis"
        SSACFG["SSACFG"]
        SSAConstProp["SSAConstantPropagation<br/>More precise"]
        SSAUVA["SSAUntouchedValueAnalysis<br/>Parameter tracking"]
    end
    
    subgraph "7. Final Analysis"
        NoRetAnalysis["CondAwareNoretAnalysis<br/>Detect non-returning"]
        FuncOutput["Function<br/>CFG + metadata"]
    end
    
    Bytes --> Parser
    Parser --> Lifter
    Lifter --> BBLFactory
    
    BBLFactory --> CFGBuilder
    CFGBuilder --> ActionQueue
    ActionQueue --> CP
    CP -->|"Guides"| ActionQueue
    ActionQueue --> SPP
    ActionQueue --> JTA
    JTA -->|"Adds edges"| CFGBuilder
    
    CFGBuilder --> LowUIRCFG
    LowUIRCFG --> Overlap
    Overlap -->|"Conflict"| Rollback
    Rollback --> BBLFactory
    Overlap -->|"Valid"| SSAConvert
    
    SSAConvert --> DomAnalysis
    DomAnalysis --> PhiPlace
    PhiPlace --> VarRename
    VarRename --> StackPromo
    StackPromo --> SSACFG
    
    SSACFG --> SSAConstProp
    SSACFG --> SSAUVA
    SSAConstProp --> NoRetAnalysis
    SSAUVA --> NoRetAnalysis
    
    NoRetAnalysis --> FuncOutput
    LowUIRCFG --> FuncOutput
    SSACFG --> FuncOutput
```

**Diagram: Complete Analysis Pipeline Flow**

This diagram illustrates the complete data flow from raw bytes to the final `Function` object. The pipeline is iterative - constant propagation guides CFG construction by resolving indirect branches, and overlap detection can trigger rollbacks that restart the process. SSA transformation enables more precise analyses that feed back into the non-returning function detection.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134](), [src/MiddleEnd/SSA/SSALifterFactory.fs:111-393](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-262]()

## Integration with CFG Recovery

All analyses integrate with CFG recovery through well-defined interfaces and callbacks. The recovery process maintains an incremental view of the CFG, allowing analyses to guide construction:

### Analysis Integration Points

**1. During CFG Construction**: `ConstantPropagation` is created with the CFG vertices [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:126]() and incrementally updated via `MarkVertexAsPending()` when new vertices are added.

**2. Action Processing**: The `ICFGBuildingStrategy.OnAction()` method processes each action, invoking analyses like `JmpTableAnalysis.Identify()` to recover indirect branches.

**3. Post-Construction**: The `ICFGBuildingStrategy.OnFinish()` callback triggers post-analyses like `SSALifter` and `CondAwareNoretAnalysis` after the action queue is empty.

**4. Cycle Resolution**: The `ICFGBuildingStrategy.OnCyclicDependency()` callback is invoked when cyclic function dependencies are detected, allowing the strategy to choose which function to forcefully finish.

### State Management

The `CFGBuildingContext<'FnCtx, 'GlCtx>` [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-88]() maintains all per-function state:

- `Vertices` - Mapping from `ProgramPoint` to CFG vertices
- `CFG` - The `LowUIRCFG` being constructed
- `CP` - `ConstantPropagation` instance
- `BBLFactory` - Basic block factory
- `ActionQueue` - Queue of pending actions
- `NonReturningStatus` - Current returning status
- `JumpTables` - Discovered jump tables
- `IntraCallTable` - Internal call information
- `UserContext` - User-defined context of type `'FnCtx`

This context is reset via `Reset()` when rebuilding a function, but preserves `NonReturningStatus` to detect changes during iterative refinement.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-229](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108]()

---

# Page: CFG Recovery System

# CFG Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Purpose and Scope

The CFG Recovery System is B2R2's most sophisticated component, responsible for automatically reconstructing control flow graphs (CFGs) from binary code. It uses a multi-threaded, task-based architecture to analyze functions in parallel while handling complex scenarios including indirect jumps, inter-procedural calls, cyclic dependencies, and jump tables.

This page documents the orchestration layer, builder management, action processing, and dependency tracking mechanisms. For details on basic block creation, see [Basic Block Management](#4.2). For dataflow analyses used during recovery, see [DataFlow Analysis Framework](#4.3). For architecture-specific recovery strategies (e.g., EVM), see [EVM-Specific Analysis](#4.4).

## Architecture Overview

The CFG recovery system consists of four major layers:

```mermaid
graph TB
    subgraph "Entry & Orchestration"
        RecoveryMission["RecoveryMission<br/>(Entry Point)"]
        TaskManager["TaskManager<br/>(Thread Coordinator)"]
        TaskScheduler["TaskScheduler<br/>(Agent-based State Manager)"]
    end
    
    subgraph "Worker Pool"
        Worker1["TaskWorker (Thread 0)"]
        Worker2["TaskWorker (Thread 1)"]
        WorkerN["TaskWorker (Thread N)"]
        Stream["TaskWorkerCommandStream<br/>(Thread-safe Queue)"]
    end
    
    subgraph "Builder Management"
        BuilderTable["CFGBuilderTable<br/>(All Function Builders)"]
        InternalBuilder["InternalFnCFGBuilder<br/>(Binary Functions)"]
        ExternalBuilder["ExternalFnCFGBuilder<br/>(Library Functions)"]
    end
    
    subgraph "Dependency & State"
        DepMap["FunctionDependenceMap<br/>(Inter-function Dependencies)"]
        JmpNotes["JmpTableRecoveryNotebook<br/>(Jump Table Tracking)"]
    end
    
    RecoveryMission --> TaskManager
    TaskManager --> TaskScheduler
    TaskManager --> Worker1
    TaskManager --> Worker2
    TaskManager --> WorkerN
    TaskManager --> BuilderTable
    
    TaskScheduler --> Stream
    Worker1 --> Stream
    Worker2 --> Stream
    WorkerN --> Stream
    
    TaskScheduler --> DepMap
    TaskScheduler --> JmpNotes
    
    BuilderTable --> InternalBuilder
    BuilderTable --> ExternalBuilder
    
    Worker1 -.->|"Build(strategy)"| InternalBuilder
    Worker2 -.->|"Build(strategy)"| InternalBuilder
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

## Core Components

### RecoveryMission and Task Management

`RecoveryMission` is the entry point that initiates CFG recovery. It creates a `TaskManager` which coordinates multiple worker threads using an agent-based mailbox pattern.

| Component | Type | Responsibility |
|-----------|------|----------------|
| `RecoveryMission` | Class | Entry point; calls `Execute()` with builder table |
| `TaskManager` | Class | Creates worker threads and scheduler agent |
| `TaskScheduler` | Agent | Manages global state via mailbox (single-threaded) |
| `TaskWorker` | Task | Parallel worker that builds functions |
| `TaskWorkerCommandStream` | Thread-safe queue | Distributes build commands to workers |

The system uses `Environment.ProcessorCount / 2` threads by default:

[src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44]()

```fsharp
member _.Execute(builders: CFGBuilderTable<_, _>) =
  let numThreads = Environment.ProcessorCount / 2
  let manager = TaskManager<'FnCtx, 'GlCtx>(builders, strategy, numThreads)
  manager.Start()
```

Workers receive commands from a shared stream and post results back to the scheduler:

[src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:106-123]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-126]()

### Builder System

Every function (whether internal or external) has a builder that implements `ICFGBuildable<'FnCtx, 'GlCtx>`. The builder table manages all builders and maintains their ordering by address.

```mermaid
graph TB
    ICFGBuildable["ICFGBuildable Interface"]
    InternalFnCFGBuilder["InternalFnCFGBuilder<br/>(Binary Functions)"]
    ExternalFnCFGBuilder["ExternalFnCFGBuilder<br/>(Library Functions)"]
    
    ICFGBuildable -.->|"implements"| InternalFnCFGBuilder
    ICFGBuildable -.->|"implements"| ExternalFnCFGBuilder
    
    subgraph "InternalFnCFGBuilder State"
        State["BuilderState:<br/>Initialized → InProgress<br/>→ Verifying → Finished"]
        Context["CFGBuildingContext<br/>(Per-function data)"]
        DelayedQueue["DelayedBuilderRequests<br/>(Update queue)"]
    end
    
    subgraph "ExternalFnCFGBuilder State"
        ExtState["BuilderState:<br/>Always Finished"]
        ExtContext["CFGBuildingContext<br/>(Caller tracking only)"]
    end
    
    InternalFnCFGBuilder --> State
    InternalFnCFGBuilder --> Context
    InternalFnCFGBuilder --> DelayedQueue
    
    ExternalFnCFGBuilder --> ExtState
    ExternalFnCFGBuilder --> ExtContext
```

#### Builder States

Internal function builders transition through the following states:

| State | Description | Transitions To |
|-------|-------------|----------------|
| `Initialized` | Created but not started | `InProgress` |
| `InProgress` | Currently being built by a worker | `Stopped`, `Verifying` |
| `Stopped` | Waiting for dependencies | `InProgress` |
| `Verifying` | Built; checking delayed requests | `Finished` |
| `Finished` | Successfully completed | `Initialized` (for re-analysis) |
| `ForceFinished` | Under-approximated due to cyclic dependency | `Initialized` |
| `Invalid` | Fatal error occurred | - |

[src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:106-124]()

#### CFGBuildingContext

Each function builder has a `CFGBuildingContext` that stores per-function state:

| Field | Type | Purpose |
|-------|------|---------|
| `FunctionAddress` | `Addr` | Entry point of function |
| `CFG` | `LowUIRCFG` | Control flow graph |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | PP → Vertex mapping |
| `BBLFactory` | `BBLFactory` | Creates basic blocks |
| `CP` | `ConstantPropagation` | Incremental dataflow analysis |
| `ActionQueue` | `CFGActionQueue` | Pending actions |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting for callees |
| `CallerVertices` | `Dictionary<CallSite, IVertex>` | Call site → Caller vertex |
| `JumpTables` | `List<JmpTableInfo>` | Recovered jump tables |
| `VisitedPPoints` | `HashSet<ProgramPoint>` | Prevents revisiting BBLs |

[src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-87]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:30-183](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:38-209](), [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-303]()

### CFG Building Strategy

The `ICFGBuildingStrategy` interface defines how `CFGAction`s are processed. The primary implementation is `CFGRecovery`.

```mermaid
graph LR
    ICFGBuildingStrategy["ICFGBuildingStrategy Interface"]
    CFGRecovery["CFGRecovery<br/>(Main Strategy)"]
    EVMCFGRecovery["EVMCFGRecovery<br/>(EVM-specific)"]
    FunctionIdentification["FunctionIdentification<br/>(Entry Point Discovery)"]
    
    ICFGBuildingStrategy -.->|"implements"| CFGRecovery
    ICFGBuildingStrategy -.->|"implements"| EVMCFGRecovery
    ICFGBuildingStrategy -.->|"implements"| FunctionIdentification
    
    CFGRecovery --> Summarizer["FunctionSummarizer<br/>(Inter-procedural)"]
    CFGRecovery --> JmpTblAnalysis["JmpTableAnalysis<br/>(Switch detection)"]
    CFGRecovery --> SyscallAnalysis["SyscallAnalysis<br/>(System calls)"]
    CFGRecovery --> PostAnalysis["SSALifter +<br/>CondAwareNoretAnalysis"]
```

Strategy callbacks:

| Callback | Purpose |
|----------|---------|
| `FindCandidates` | Returns initial function addresses to analyze |
| `OnAction` | Processes each `CFGAction` |
| `OnFinish` | Called when action queue is empty |
| `OnCyclicDependency` | Resolves cyclic dependencies (returns builder to force-finish) |
| `FindCandidatesForPostProcessing` | Returns functions to re-analyze after initial pass |

[src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-235](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

## Action Processing

CFG recovery is action-driven. Workers pop actions from a priority queue, process them, and push new actions as needed.

### CFGAction Types

```mermaid
graph TB
    subgraph "Initialization"
        InitiateCFG["InitiateCFG<br/>(Start building)"]
    end
    
    subgraph "CFG Expansion"
        ExpandCFG["ExpandCFG(pps)<br/>(Add new BBLs)"]
    end
    
    subgraph "Call Edges"
        MakeCall["MakeCall(callSite, callee, info)<br/>(Direct call)"]
        MakeTlCall["MakeTlCall(callSite, callee, info)<br/>(Tail call)"]
        MakeIndCall["MakeIndCall(callsiteAddr)<br/>(Indirect call)"]
        MakeSyscall["MakeSyscall(callsiteAddr, isExit)<br/>(System call)"]
    end
    
    subgraph "Indirect Branches"
        MakeIndEdges["MakeIndEdges(bblAddr, insAddr)<br/>(Resolve indirect jump)"]
    end
    
    subgraph "Jump Tables"
        StartTblRec["StartTblRec(jmptbl, idx, src, dst)<br/>(Begin table entry)"]
        EndTblRec["EndTblRec(jmptbl, idx)<br/>(Finish table)"]
    end
    
    subgraph "Dependencies"
        WaitForCallee["WaitForCallee(calleeAddr)<br/>(Dependency wait)"]
        UpdateCallEdges["UpdateCallEdges(callee, info)<br/>(Propagate changes)"]
    end
    
    InitiateCFG --> ExpandCFG
    ExpandCFG --> MakeCall
    ExpandCFG --> MakeTlCall
    ExpandCFG --> MakeIndCall
    ExpandCFG --> MakeSyscall
    ExpandCFG --> MakeIndEdges
    MakeIndEdges --> StartTblRec
    StartTblRec --> EndTblRec
    MakeCall --> WaitForCallee
    WaitForCallee -.->|"resolved"| UpdateCallEdges
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGAction.fs]()

### Action Processing Flow

The `onAction` function in `CFGRecovery` handles each action type:

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]()

**InitiateCFG**: Scans initial BBL at function entry point and pushes `buildCFG` actions.

**ExpandCFG**: Receives a list of `ProgramPoint`s, scans BBLs, and builds CFG edges. Handles:
- Direct branches → adds edges
- Direct calls → creates `MakeCall` actions
- Indirect calls → creates `MakeIndCall` actions
- Indirect jumps → creates `MakeIndEdges` actions

**MakeCall/MakeTlCall**: Connects call edges. If callee is not yet built, creates dependency and pushes `WaitForCallee` action.

**MakeIndEdges**: Attempts to resolve indirect jump targets using constant propagation. If successful, creates `ExpandCFG` actions. For computed jumps, attempts jump table recovery.

**StartTblRec/EndTblRec**: Records jump table entries by symbolically exploring each table index.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]()

### CFGResult

Action processing returns a `CFGResult`:

| Result | Meaning | Next Action |
|--------|---------|-------------|
| `MoveOn` | Success; continue to next action | Pop next action from queue |
| `Wait` | Waiting for dependencies | Mark builder as `Stopped` |
| `StopAndReload` | Restart function from scratch | Reset and reschedule builder |
| `FailStop` | Fatal error | Rollback or invalidate builder |
| `MoveOnButReloadCallers` | Function changed; update callers | Notify callers to update |

[src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs:31-44]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs:31-44]()

## Dependency Management

The `FunctionDependenceMap` tracks inter-function dependencies to handle cases where one function calls another that hasn't been analyzed yet.

### Dependency Graphs

The system maintains two graphs:

| Graph | Purpose | Edge Type |
|-------|---------|-----------|
| Temporary Graph (`tg`) | Unconfirmed call edges (function still building) | `unit` |
| Call Graph (`cg`) | Confirmed call edges (function finished) | `uint` |

```mermaid
graph TB
    subgraph "Temporary Graph (tg)"
        T1["Function A<br/>(InProgress)"]
        T2["Function B<br/>(Stopped)"]
        T3["Function C<br/>(InProgress)"]
        
        T1 -->|"Unconfirmed"| T2
        T2 -->|"Unconfirmed"| T3
        T3 -->|"Unconfirmed"| T1
    end
    
    subgraph "Call Graph (cg)"
        C1["Function D<br/>(Finished)"]
        C2["Function E<br/>(Finished)"]
        C3["Function F<br/>(Finished)"]
        
        C1 -->|"Confirmed"| C2
        C2 -->|"Confirmed"| C3
    end
    
    T2 -.->|"Confirm"| C1
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-161]()

### Cyclic Dependency Detection

When all builders are stopped but not finished, the scheduler checks for cyclic dependencies using **Tarjan's Strongly Connected Components (SCC)** algorithm on the temporary graph:

[src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150]()

```fsharp
member _.GetCyclicDependencies() =
  SCC.Tarjan.compute tg
  |> Seq.choose (fun scc ->
    if scc.Count > 1 then
      let arr = Array.zeroCreate scc.Count
      let mutable i = 0
      for v in scc do arr[i] <- v.VData; i <- i + 1 done
      Some arr
    else None)
```

The strategy's `OnCyclicDependency` callback selects one function to **force-finish** by under-approximating it as non-returning:

[src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:173-189]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:173-240]()

## Jump Table Recovery

Jump tables (switch statements) are recovered through symbolic exploration coordinated by the `JmpTableRecoveryNotebook`.

### Recovery Process

1. **Detection**: `JmpTableAnalysis` identifies indirect jumps that match jump table patterns
2. **Registration**: Builder requests registration via `NotifyJumpTableRecovery`
3. **Symbolic Exploration**: For each table index:
   - Push `StartTblRec(jmptbl, idx, srcAddr, dstAddr)` action
   - Explore CFG path with symbolic index value
   - Push `EndTblRec(jmptbl, idx)` when done
4. **Validation**: Check for bogus entries and overlapping tables

### Jump Table Notebook

The `JmpTableRecoveryNotebook` prevents conflicting registrations:

| Conflict Type | Resolution |
|---------------|------------|
| Shared by functions | Rollback function with lower address |
| Shared by instructions | Ignore later instruction |
| Overlapping tables | Adjust endpoint of earlier table, possibly rollback |

[src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-461]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-499](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:105-121]()

## Rollback and Error Handling

When errors occur or conflicts are detected, the system can rollback builders:

### Rollback Process

```mermaid
graph TB
    Error["Error Detected<br/>(Overlap, Invalid JmpTbl, etc.)"]
    CheckJmpTbl{"Jump Table<br/>Being Recovered?"}
    
    Error --> CheckJmpTbl
    
    CheckJmpTbl -->|"Yes"| Rollback1["Rollback to Previous<br/>Jump Table Index"]
    CheckJmpTbl -->|"No"| Rollback2["Rollback Entire Function"]
    
    Rollback1 --> Restart1["Restart Builder"]
    Rollback2 --> InvalidateCallers["Invalidate All Callers"]
    
    InvalidateCallers --> Restart2["Restart Callers"]
    
    Rollback1 -.->|"Via"| DepMap["FunctionDependenceMap<br/>.RemoveTemporary()"]
    Rollback2 -.->|"Via"| DepMap
```

[src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:132-158]()

The rollback mechanism:

1. If currently recovering a jump table: revert to previous table index
2. Otherwise: invalidate builder and all its callers
3. Callers check their `DelayedBuilderRequests` queue for rollback notifications
4. Restart affected builders from scratch

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:132-158](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:89-108]()

## Delayed Builder Requests

When a builder is `InProgress`, other builders cannot directly modify it. Instead, they enqueue `DelayedBuilderRequest`s that are processed when the builder finishes:

| Request Type | Purpose |
|--------------|---------|
| `NotifyCalleeSuccess` | Callee finished; recharge pending actions |
| `NotifyCalleeChange` | Callee's status changed; update call edges |
| `Rollback` | Error in callee; rollback this function |
| `ResetBuilder` | Reset and rebuild from scratch |

[src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42]()

These are consumed in `consumeUntilPendingReset`:

[src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-283]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-283]()

## Manager Message Protocol

The `TaskScheduler` is an agent that processes messages via a mailbox. Workers and builders communicate with it using `TaskManagerCommand`:

| Command | Sender | Purpose |
|---------|--------|---------|
| `StartBuilding(addr)` | Scheduler itself, Builders | Begin building function at address |
| `AddDependency(caller, callee, ch)` | Builders | Add call edge and get callee context |
| `ReportCFGResult(addr, result)` | Workers | Report completion of build task |
| `GetNonReturningStatus(addr, ch)` | Builders | Query if function returns |
| `GetBuildingContext(addr, ch)` | Builders | Get current context of function |
| `GetNextFunctionAddress(addr, ch)` | Builders | Get next function boundary |
| `NotifyJumpTableRecovery(fn, tbl, ch)` | Builders | Register jump table |
| `NotifyBogusJumpTableEntry(fn, tbl, idx, ch)` | Builders | Report invalid table entry |
| `CancelJumpTableRecovery(fn, ins, tbl)` | Builders | Abort table recovery |
| `ReportJumpTableSuccess(fn, tbl, idx, next, ch)` | Builders | Confirm table entry |
| `AccessGlobalContext(accessor, ch)` | Builders | Read global state |
| `UpdateGlobalContext(updater)` | Builders | Modify global state |

[src/MiddleEnd/ControlFlowAnalysis/TaskManagerCommand.fs]()

The scheduler's `schedule` function processes these in a loop:

[src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-548]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-566](), [src/MiddleEnd/ControlFlowAnalysis/TaskManagerCommand.fs]()

## Usage Example

To recover CFGs from a binary:

```fsharp
// Create builder table
let builders = CFGBuilderTable(hdl, exnInfo, instrs, irBlkOptimizer)

// Create recovery strategy
let strategy = CFGRecovery(allowBBLOverlap = false, useSSA = true)

// Execute recovery
let mission = RecoveryMission(strategy)
let completedBuilders = mission.Execute(builders)

// Convert builders to functions
let functions =
  completedBuilders.Values
  |> Array.map (fun builder -> builder.ToFunction())
```

The system automatically:
- Discovers function boundaries
- Resolves indirect jumps using constant propagation
- Recovers jump tables through symbolic exploration
- Handles inter-procedural dependencies
- Detects and resolves cyclic dependencies

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:193-234]()

---

# Page: Task Management Architecture

# Task Management Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Purpose and Scope

This document describes the multi-threaded task management architecture used in B2R2's CFG recovery system. The architecture coordinates parallel analysis of multiple functions through an agent-based mailbox pattern, managing dependencies between function builders, and handling various recovery scenarios including cyclic dependencies and jump table analysis.

For details on the CFG building strategies that run within this architecture, see [4.1.3](#4.1.3). For information on how builders manage their internal state, see [4.1.2](#4.1.2). For dependency tracking mechanisms, see [4.1.4](#4.1.4).

## Architecture Overview

The task management system implements a hierarchical multi-threaded architecture where a central scheduler coordinates multiple worker threads through message passing. The design separates concerns between orchestration (scheduling and coordination), execution (workers processing builders), and state management (tracking dependencies and builder states).

### High-Level Component Diagram

```mermaid
graph TB
    RM["RecoveryMission<br/>(Entry Point)"]
    TM["TaskManager<br/>(Coordinator)"]
    TS["TaskScheduler<br/>(Agent-based State Manager)"]
    Stream["TaskWorkerCommandStream<br/>(Thread-safe Queue)"]
    
    subgraph Workers["Worker Pool"]
        W1["TaskWorker[0]"]
        W2["TaskWorker[1]"]
        WN["TaskWorker[n-1]"]
    end
    
    subgraph State["Shared State"]
        CBT["CFGBuilderTable<br/>(All Builders)"]
        FDM["FunctionDependenceMap<br/>(Dependency Graph)"]
        JTRN["JmpTableRecoveryNotebook<br/>(Jump Table State)"]
    end
    
    RM --> TM
    TM --> TS
    TM --> W1
    TM --> W2
    TM --> WN
    
    TS --> CBT
    TS --> FDM
    TS --> JTRN
    
    W1 --> Stream
    W2 --> Stream
    WN --> Stream
    
    Stream --> TS
    
    TS -.->|"Assigns Tasks"| Stream
    TS -.->|"Reports Results"| TS
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

## RecoveryMission

`RecoveryMission` is the entry point for the entire CFG recovery process. It initializes the multi-threaded infrastructure and blocks until all workers complete.

### Initialization Process

```mermaid
graph LR
    Start["RecoveryMission.Execute"]
    NumThreads["Calculate Thread Count<br/>(CPU Count / 2)"]
    CreateMgr["Create TaskManager"]
    InitLog["Initialize Debug Logger"]
    StartMgr["TaskManager.Start()"]
    Wait["Wait for All Workers"]
    Return["Return CFGBuilderTable"]
    
    Start --> NumThreads
    NumThreads --> CreateMgr
    CreateMgr --> InitLog
    InitLog --> StartMgr
    StartMgr --> Wait
    Wait --> Return
```

The thread count is computed as `Environment.ProcessorCount / 2` to avoid over-subscription and allow other system processes to run efficiently.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44]()

### Key Responsibilities

| Responsibility | Implementation |
|----------------|----------------|
| Thread Pool Size | Computes `numThreads = Environment.ProcessorCount / 2` |
| Manager Creation | Instantiates `TaskManager` with builders, strategy, and thread count |
| Debug Logging | Initializes per-thread loggers when `CFGDEBUG` is defined |
| Synchronization | Blocks on `Task.WhenAll` waiting for worker completion |
| Result Collection | Returns the populated `CFGBuilderTable` |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:32-91]()

## TaskManager

`TaskManager` orchestrates the entire recovery process by creating the scheduler, worker threads, and managing the initial task distribution.

### Component Creation and Startup

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant Stream as TaskWorkerCommandStream
    participant TS as TaskScheduler
    participant Workers as Worker Threads
    participant Builders as CFGBuilderTable
    
    TM->>Stream: Create command stream
    TM->>TS: Create scheduler(builders, strategy, stream, depMap)
    TM->>TS: Start(cancellationToken)
    TS-->>TM: Return msgbox
    
    loop For each thread
        TM->>Workers: Create TaskWorker(idx, scheduler, strategy, stream, token)
    end
    
    TM->>TS: Find candidate functions
    
    loop For each candidate
        TM->>Builders: GetOrCreateBuilder(msgbox, addr)
        alt Not external
            TM->>Builders: Reload(builder, msgbox)
        end
    end
    
    loop For each candidate
        TM->>TS: StartBuilding(addr)
    end
    
    TM->>Workers: Wait for all workers
    Workers-->>TM: All complete
    
    TM->>Builders: Update callers from depMap
    TM-->>TM: Return builders
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:46-91]()

### Startup Sequence Details

The `Start()` method follows a careful sequence to avoid race conditions:

1. **Find Candidates:** Uses `strategy.FindCandidates` to identify initial functions
2. **Create Builders:** For each candidate, creates or retrieves builders through `CFGBuilderTable`
3. **Reload Non-External:** External function builders skip reloading since they're already complete
4. **Schedule Tasks:** Posts `StartBuilding` commands only after all builders are ready
5. **Wait for Completion:** Blocks on `Task.WhenAll` until all workers finish
6. **Update Callers:** Populates each builder's caller set from the `FunctionDependenceMap`

**Key Implementation Detail:** Tasks are scheduled last (line 83) to prevent workers from accessing builders that haven't been fully initialized yet.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:74-91]()

## TaskScheduler

`TaskScheduler` is the central coordinator implemented as an F# `Agent` (mailbox processor). It maintains global state and handles all synchronization between workers.

### Agent Architecture

The scheduler runs in its own thread processing messages from a mailbox. This agent-based pattern provides thread-safe state management without explicit locking.

```mermaid
graph TB
    subgraph External["External Threads"]
        W1["Worker 1"]
        W2["Worker 2"]
        Builder["CFGBuilder"]
    end
    
    subgraph Agent["TaskScheduler Agent Thread"]
        Msgbox["Agent Mailbox<br/>(FIFO Queue)"]
        Schedule["schedule() Loop"]
        
        Msgbox --> Schedule
    end
    
    subgraph State["Scheduler State"]
        GlobalCtx["'GlCtx<br/>(Global Context)"]
        JTNotes["JmpTableRecoveryNotebook"]
        WorkingSet["HashSet&lt;Addr&gt;<br/>(Active Functions)"]
    end
    
    W1 -->|"Post Command"| Msgbox
    W2 -->|"Post Command"| Msgbox
    Builder -->|"PostAndReply"| Msgbox
    
    Schedule --> State
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

### Command Types

The scheduler processes various command types defined in `TaskManagerCommand`:

| Command | Purpose | Synchronous |
|---------|---------|-------------|
| `StartBuilding` | Schedule a function for analysis | No |
| `AddDependency` | Record caller-callee dependency | Yes (replies with context) |
| `ReportCFGResult` | Worker reports completion status | No |
| `GetNonReturningStatus` | Query if function returns | Yes |
| `GetBuildingContext` | Retrieve current builder context | Yes |
| `GetNextFunctionAddress` | Get address of next function | Yes |
| `NotifyJumpTableRecovery` | Register jump table recovery | Yes |
| `NotifyBogusJumpTableEntry` | Report invalid table entry | Yes |
| `CancelJumpTableRecovery` | Cancel table recovery | No |
| `ReportJumpTableSuccess` | Confirm table entry | Yes |
| `AccessGlobalContext` | Read global state | Yes |
| `UpdateGlobalContext` | Modify global state | No |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskManagerCommand.fs]() (referenced), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-549]()

### State Management

The scheduler maintains three critical pieces of state:

```mermaid
graph LR
    subgraph GlobalState["Scheduler State (Non-thread-safe)"]
        GC["globalCtx: 'GlCtx<br/>(User-defined global state)"]
        JN["jmptblNotes: JmpTableRecoveryNotebook<br/>(Jump table tracking)"]
        WS["workingSet: HashSet&lt;Addr&gt;<br/>(Functions currently building)"]
        MB["msgbox: Agent&lt;TaskManagerCommand&gt;<br/>(Message handler)"]
    end
    
    GC -.->|"Accessed via"| MB
    JN -.->|"Accessed via"| MB
    WS -.->|"Accessed via"| MB
```

All state access occurs through the agent's message processing loop, ensuring thread safety without explicit locks.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:43-49]()

### Builder Lifecycle Management

The scheduler implements a complex state machine for builder lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized: GetOrCreateBuilder
    Initialized --> InProgress: Authorize()
    InProgress --> Verifying: StartVerifying()
    InProgress --> Stopped: Stop()
    InProgress --> Invalid: Invalidate()
    
    Verifying --> Finished: Finalize()
    Verifying --> InProgress: Delayed request processed
    
    Stopped --> InProgress: Restart
    Stopped --> Invalid: Rollback
    
    Invalid --> [*]: Removed
    
    Finished --> Initialized: ReInitialize()
    ForceFinished --> Initialized: ReInitialize()
    
    InProgress --> ForceFinished: ForceFinish()
    ForceFinished --> [*]: Complete
    Finished --> [*]: Complete
    
    note right of InProgress
        Worker thread executing
    end note
    
    note right of Stopped
        Waiting for dependency
    end note
    
    note right of ForceFinished
        Cyclic dependency resolved
        by under-approximation
    end note
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:106-124](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:319-385]()

### Cyclic Dependency Resolution

When the working set is empty but builders remain unfinished, the scheduler checks for cyclic dependencies:

```mermaid
sequenceDiagram
    participant TS as TaskScheduler
    participant FDM as FunctionDependenceMap
    participant Tarjan as Tarjan's SCC Algorithm
    participant Strategy as ICFGBuildingStrategy
    
    TS->>TS: terminateIfAllDone()
    alt workingSet.Count = 0
        TS->>TS: checkAndResolveCyclicDependencies()
        TS->>FDM: GetCyclicDependencies()
        FDM->>Tarjan: Compute SCCs
        Tarjan-->>FDM: Return cycles
        FDM-->>TS: Return cycle sets
        
        loop For each cycle
            TS->>TS: getAllStoppedCycle(cycleAddrs)
            alt All stopped
                TS->>Strategy: OnCyclicDependency(deps)
                Strategy-->>TS: Return target builder
                TS->>TS: forceFinish(targetBuilder)
                Note over TS: Mark as NoRet and notify callers
            else Not all stopped
                Note over TS: Wait for more builders to stop
            end
        end
    end
```

The scheduler uses **Tarjan's Strongly Connected Components (SCC)** algorithm to detect cycles in the temporary dependency graph. When a cycle is detected and all functions in the cycle are stopped (waiting), the strategy selects one builder to force-finish as non-returning, breaking the cycle.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-217](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150]()

### Result Handling

When a worker reports completion, the scheduler processes the result and updates dependent builders:

```mermaid
graph TB
    Report["ReportCFGResult(entryPoint, result)"]
    Remove["Remove from workingSet"]
    
    Report --> Remove
    Remove --> CheckResult
    
    CheckResult{Result Type?}
    
    CheckResult -->|MoveOn| Verify1["StartVerifying()"]
    CheckResult -->|MoveOnButReloadCallers| Verify2["StartVerifying()"]
    CheckResult -->|Wait| Stop["Stop()"]
    CheckResult -->|StopAndReload| Restart["restartBuilder()"]
    CheckResult -->|FailStop| Rollback["rollback()"]
    
    Verify1 --> ConsumeReq1{Delayed<br/>Requests?}
    Verify2 --> ConsumeReq2{Delayed<br/>Requests?}
    Stop --> ConsumeReq3["consumeDelayedRequests()"]
    
    ConsumeReq1 -->|Yes| Done1["Handle requests"]
    ConsumeReq1 -->|No| Finalize1["finalizeBuilder()"]
    
    ConsumeReq2 -->|Yes| RestoreStatus["Restore previous status"]
    ConsumeReq2 -->|No| NotifyCallers["reloadCallersAndFinalizeBuilder()"]
    
    Finalize1 --> Notify["Notify confirmed callers"]
    NotifyCallers --> UpdateCallers["Update all callers"]
    UpdateCallers --> Notify
    
    Notify --> TermCheck["terminateIfAllDone()"]
    RestoreStatus --> TermCheck
    Done1 --> TermCheck
    ConsumeReq3 --> TermCheck
    Restart --> TermCheck
    Rollback --> TermCheck
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-385]()

## TaskWorker

Each `TaskWorker` runs in its own thread, consuming builders from the command stream and executing their build strategies.

### Worker Execution Loop

```mermaid
sequenceDiagram
    participant Stream as TaskWorkerCommandStream
    participant Worker as TaskWorker[tid]
    participant Builder as ICFGBuildable
    participant Strategy as ICFGBuildingStrategy
    participant Scheduler as TaskScheduler
    
    loop While not cancelled
        Worker->>Stream: Receive(cancellationToken)
        
        alt NotAvailable
            Stream-->>Worker: No more tasks
            Note over Worker: Exit loop
        else AvailableButNotReceived
            Stream-->>Worker: Try again later
            Note over Worker: Continue loop
        else Received(BuildCFG builder)
            Stream-->>Worker: Builder ready
            Worker->>Builder: Set ThreadID = tid
            
            Worker->>Builder: Build(strategy)
            Builder->>Strategy: Execute building logic
            Strategy-->>Builder: Return CFGResult
            Builder-->>Worker: Return result
            
            Worker->>Scheduler: PostCommand(ReportCFGResult)
            
            alt CFGDEBUG
                Worker->>Worker: flushLog(tid)
            end
        end
    end
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:93-126]()

### Error Handling

Workers wrap builder execution in exception handlers to prevent thread crashes:

```fsharp
try
  let res = builder.Build strategy
  scheduler.PostCommand <| ReportCFGResult(builder.EntryPoint, res)
with e ->
  Console.Error.WriteLine $"Worker ({tid}) failed:\n{e}"
  let failure = FailStop ErrorCase.UnexpectedError
  scheduler.PostCommand <| ReportCFGResult(builder.EntryPoint, failure)
```

This ensures that even if a builder throws an unexpected exception, the worker remains alive and the scheduler is notified of the failure.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:113-119]()

## TaskWorkerCommandStream

The command stream provides thread-safe communication between the scheduler and workers. It implements a mailbox-like interface optimized for the producer-consumer pattern.

### Stream Operations

```mermaid
graph LR
    subgraph Producer["Producer (Scheduler)"]
        Post["Post(BuildCFG builder)"]
        Close["Close()"]
    end
    
    subgraph Stream["TaskWorkerCommandStream"]
        Queue["Internal Queue"]
        State["Stream State"]
    end
    
    subgraph Consumers["Consumers (Workers)"]
        R1["Worker 1: Receive(token)"]
        R2["Worker 2: Receive(token)"]
        RN["Worker N: Receive(token)"]
    end
    
    Post --> Queue
    Close --> State
    
    Queue --> R1
    Queue --> R2
    Queue --> RN
```

The stream returns three possible results:

- **`Received(BuildCFG builder)`**: Successfully dequeued a builder to process
- **`AvailableButNotReceived`**: Another worker got the task, try again
- **`NotAvailable`**: Stream is closed, worker should terminate

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskWorkerCommandStream.fs]() (referenced), [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:55-67]()

## Communication Patterns

### Agent-Based Messaging

The architecture uses F# `Agent` (MailboxProcessor) for asynchronous message passing:

```mermaid
graph TB
    subgraph SyncCalls["Synchronous Calls (PostAndReply)"]
        SC1["AddDependency"]
        SC2["GetBuildingContext"]
        SC3["NotifyJumpTableRecovery"]
    end
    
    subgraph AsyncCalls["Asynchronous Calls (Post)"]
        AC1["StartBuilding"]
        AC2["ReportCFGResult"]
        AC3["CancelJumpTableRecovery"]
    end
    
    subgraph Agent["Agent Mailbox"]
        Queue["Message Queue"]
        Handler["schedule() Handler"]
    end
    
    SyncCalls -->|"Post + Wait"| Queue
    AsyncCalls -->|"Post"| Queue
    
    Queue --> Handler
    
    Handler -.->|"Reply"| SyncCalls
```

**Synchronous operations** use `PostAndReply` to wait for the agent to process the message and return a result. **Asynchronous operations** use `Post` for fire-and-forget messaging.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:54-95](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:500-549]()

### Builder-to-Scheduler Communication

Builders communicate with the scheduler through the `IManagerAccessible` interface:

```mermaid
classDiagram
    class IManagerAccessible {
        <<interface>>
        +StartBuilding(addr)
        +AddDependency(caller, callee) BuildingCtxMsg
        +GetNonReturningStatus(addr) NonReturningStatus
        +GetBuildingContext(addr) BuildingCtxMsg
        +GetNextFunctionAddress(addr) Addr option
        +NotifyJumpTableRecovery(fnAddr, jmptbl) JumpTableRecoveryDecision
        +NotifyBogusJumpTableEntry(fnAddr, tblAddr, idx) bool
        +CancelJumpTableRecovery(fnAddr, insAddr, tblAddr)
        +ReportJumpTableSuccess(fnAddr, tblAddr, idx, potentialNextTarget) bool
        +GetGlobalContext(accessor) 'Res
        +UpdateGlobalContext(updater)
    }
    
    class ManagerChannel {
        -msgbox: Agent~TaskManagerCommand~
        +Post(command)
        +PostAndReply(commandFactory)
    }
    
    class CFGBuildingContext {
        +ManagerChannel: IManagerAccessible
    }
    
    CFGBuildingContext --> IManagerAccessible
    ManagerChannel ..|> IManagerAccessible
    ManagerChannel --> TaskScheduler
```

This interface is implemented as an anonymous object in `InternalFnCFGBuilder` that forwards calls to the scheduler's agent.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:236-302](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95]()

## Thread Safety and Coordination

### Lock-Free Design

The architecture achieves thread safety without explicit locks by:

1. **Isolated Worker State**: Each worker only modifies its assigned builder's context
2. **Agent Serialization**: All shared state modifications go through the scheduler agent
3. **Immutable Messages**: Commands contain immutable data or addresses, not mutable references
4. **Copy-on-Return**: The scheduler returns copies or safe references, never internal state

### Synchronization Points

| Synchronization Point | Mechanism | Purpose |
|----------------------|-----------|---------|
| Builder Assignment | Agent msgbox | Ensures single worker per builder |
| Dependency Registration | Agent msgbox | Serializes dependency graph updates |
| Jump Table Registration | Agent msgbox | Prevents concurrent table modifications |
| Global Context Access | Agent msgbox | Serializes user-defined global state |
| Worker Termination | `Task.WhenAll` | Blocks until all workers complete |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-566]()

### Delayed Request Pattern

When a builder is actively running (`InProgress` state), the scheduler cannot directly modify its state. Instead, it enqueues `DelayedBuilderRequest` messages that are processed after the builder completes:

```mermaid
sequenceDiagram
    participant CallerBldr as Caller Builder
    participant Sched as Scheduler
    participant CalleeBldr as Callee Builder (InProgress)
    participant Queue as DelayedBuilderRequests
    
    CallerBldr->>Sched: Callee finished
    Sched->>CalleeBldr: Check state
    
    alt State = InProgress
        Sched->>Queue: Enqueue(NotifyCalleeSuccess)
        Note over Queue: Will process later
    else State != InProgress
        Sched->>CalleeBldr: Recharge action queue directly
        Sched->>Sched: Schedule builder
    end
    
    Note over CalleeBldr: Later, when result reported...
    
    CalleeBldr->>Sched: ReportCFGResult
    Sched->>Queue: consumeUntilPendingReset()
    
    loop While has requests
        Queue->>Sched: Dequeue request
        
        alt NotifyCalleeSuccess
            Sched->>CalleeBldr: Recharge action queue
        else Rollback
            Sched->>CalleeBldr: Reset and restart
        else NotifyCalleeChange
            Sched->>CalleeBldr: Push UpdateCallEdges action
        else ResetBuilder
            Sched->>CalleeBldr: Restart builder
        end
    end
```

This pattern prevents race conditions where multiple threads might try to modify a builder's action queue simultaneously.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282](), [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:1-43]()

## Performance Characteristics

### Thread Pool Sizing

The system uses half the available processors (`Environment.ProcessorCount / 2`) to balance:

- **Parallelism**: Enough threads to keep cores busy
- **Memory**: Each worker holds a builder context (can be large with dataflow state)
- **Contention**: More threads mean more scheduler contention

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:39]()

### Load Balancing

Load balancing is implicit through the command stream:

1. Scheduler posts builders to the stream
2. First available worker dequeues and processes
3. Worker reports result and becomes available again

This work-stealing approach ensures even distribution without explicit load tracking.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:65-73](), [src/MiddleEnd/ControlFlowAnalysis/TaskWorkerCommandStream.fs]() (referenced)

### Termination Detection

The scheduler tracks the `workingSet` (functions currently building) and checks termination conditions:

```mermaid
graph TD
    Check["terminateIfAllDone()"]
    WSEmpty{workingSet.Count = 0?}
    
    Check --> WSEmpty
    
    WSEmpty -->|No| Continue["Continue processing"]
    WSEmpty -->|Yes| GetStatus["builders.GetTerminationStatus()"]
    
    GetStatus --> Status{Status?}
    
    Status -->|AllDone| FindPost["FindCandidatesForPostProcessing"]
    Status -->|ForceTerminated| Restart["Restart force-finished builders"]
    Status -->|YetDone| CheckCycles["checkAndResolveCyclicDependencies()"]
    
    FindPost --> PostCand{Has<br/>Candidates?}
    PostCand -->|Yes| Schedule["Schedule post-processing"]
    PostCand -->|No| Terminate["terminateWorkers()"]
    
    CheckCycles --> Continue
    Restart --> Continue
    Schedule --> Continue
```

The system only terminates when:
1. No functions are actively building (`workingSet` is empty)
2. All builders are in a final state (`Finished` or `Invalid`)
3. No post-processing candidates exist

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:218-240]()

---

# Page: Builder System

# Builder System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Purpose and Scope

The Builder System is responsible for constructing Control Flow Graphs (CFGs) for individual functions within a binary. Each function has its own builder instance that manages the incremental discovery and construction of basic blocks, edges, and inter-function dependencies. This page documents the builder interface, implementations, state management, and lifecycle.

For information about how builders are scheduled and coordinated across multiple threads, see [Task Management Architecture](#4.1.1). For details on the specific strategies used to build CFGs, see [CFG Recovery Strategies](#4.1.3). For inter-function dependency tracking, see [Inter-Function Dependencies](#4.1.4).

## Overview

The Builder System provides a state-machine-based architecture where each function is assigned a builder instance (`ICFGBuildable`) that progresses through well-defined states. Builders come in two flavors: `InternalFnCFGBuilder` for functions defined in the binary, and `ExternalFnCFGBuilder` for external library functions. All builders are managed by a `CFGBuilderTable` which maintains ordering and handles creation/retrieval.

```mermaid
graph TB
    subgraph "Builder Interface"
        ICFGBuildable["ICFGBuildable&lt;'FnCtx, 'GlCtx&gt;<br/>interface"]
    end
    
    subgraph "Builder Implementations"
        InternalFnCFGBuilder["InternalFnCFGBuilder<br/>Internal function builder"]
        ExternalFnCFGBuilder["ExternalFnCFGBuilder<br/>External function builder"]
    end
    
    subgraph "Builder Management"
        CFGBuilderTable["CFGBuilderTable<br/>SortedList of builders"]
        CFGBuildingContext["CFGBuildingContext<br/>Per-function state"]
    end
    
    subgraph "State Management"
        CFGBuilderState["CFGBuilderState<br/>Initialized | InProgress |<br/>Stopped | Verifying |<br/>Finished | ForceFinished |<br/>Invalid"]
        DelayedBuilderRequest["DelayedBuilderRequest<br/>NotifyCalleeSuccess |<br/>Rollback | NotifyCalleeChange |<br/>ResetBuilder"]
    end
    
    subgraph "External Systems"
        TaskScheduler["TaskScheduler<br/>Coordinates builder execution"]
        ICFGBuildingStrategy["ICFGBuildingStrategy<br/>Defines build actions"]
    end
    
    ICFGBuildable --> InternalFnCFGBuilder
    ICFGBuildable --> ExternalFnCFGBuilder
    
    CFGBuilderTable --> ICFGBuildable
    InternalFnCFGBuilder --> CFGBuildingContext
    InternalFnCFGBuilder --> CFGBuilderState
    InternalFnCFGBuilder --> DelayedBuilderRequest
    
    TaskScheduler --> CFGBuilderTable
    TaskScheduler --> DelayedBuilderRequest
    InternalFnCFGBuilder --> ICFGBuildingStrategy
```

**Diagram: Builder System Architecture**

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:30-104](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:38-209](), [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:33-105](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:33-140]()

## Builder Interface: ICFGBuildable

The `ICFGBuildable` interface defines the contract for all function builders. It extends `ILinkage` and provides methods for state transitions, CFG construction, and context access.

| Member | Type | Purpose |
|--------|------|---------|
| `BuilderState` | `CFGBuilderState` | Current state in the builder state machine |
| `EntryPoint` | `Addr` | Function entry address |
| `NextFunctionAddress` | `Addr option` | Address of the next function in memory |
| `Context` | `CFGBuildingContext` | Building context with all function state |
| `DelayedBuilderRequests` | `Queue<DelayedBuilderRequest>` | Pending async updates |
| `HasJumpTable` | `bool` | Whether function contains jump tables |
| `IsExternal` | `bool` | Whether function is external/library |

**Table: Key ICFGBuildable Properties**

### State Transition Methods

The builder state machine is controlled by these methods:

- **`Authorize()`**: Transition from `Initialized` to `InProgress`. Called by `TaskScheduler` when assigning work to a worker thread.
- **`Stop()`**: Transition from `InProgress` to `Stopped`. Called when builder is waiting for dependencies.
- **`StartVerifying()`**: Transition from `InProgress` to `Verifying`. Called when action queue is empty and verification begins.
- **`Finalize()`**: Transition from `Verifying` to `Finished`. Called when verification completes successfully.
- **`ForceFinish()`**: Transition to `ForceFinished`. Called when cyclic dependencies are resolved by under-approximating the function as non-returning.
- **`ReInitialize()`**: Transition from `Finished`/`ForceFinished` to `Initialized`. Used in post-processing phase.
- **`Invalidate()`**: Transition to `Invalid`. Called when a fatal error occurs during building.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:58-90]()

### Core Building Methods

- **`Build(strategy)`**: Main building method that processes the action queue using the provided `ICFGBuildingStrategy`. Returns a `CFGResult` indicating success, wait, or failure.
- **`Reset()`**: Clear all state and prepare for rebuild. Called before restarting a builder.
- **`MakeNew(manager)`**: Create a copy of the builder with a new manager agent. Used when reloading builders.
- **`ToFunction()`**: Convert the builder to a `Function` object after successful completion.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:92-104]()

## Builder State Machine

Builders transition through a well-defined set of states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    
    Initialized --> InProgress: Authorize()
    
    InProgress --> Stopped: Stop()<br/>(waiting for dependencies)
    InProgress --> Verifying: StartVerifying()<br/>(action queue empty)
    InProgress --> Invalid: Invalidate()<br/>(fatal error)
    InProgress --> ForceFinished: ForceFinish()<br/>(cyclic dependency)
    
    Stopped --> InProgress: Authorize()<br/>(dependencies resolved)
    
    Verifying --> Finished: Finalize()<br/>(verification success)
    
    Finished --> Initialized: ReInitialize()<br/>(post-processing)
    ForceFinished --> Initialized: ReInitialize()<br/>(post-processing)
    
    Invalid --> Initialized: Reset() + schedule
    
    Finished --> [*]
    Invalid --> [*]
```

**Diagram: Builder State Transitions**

| State | Description | Can Transition To |
|-------|-------------|-------------------|
| `Initialized` | Builder created but not started | `InProgress` |
| `InProgress` | Worker thread actively building CFG | `Stopped`, `Verifying`, `Invalid`, `ForceFinished` |
| `Stopped` | Temporarily paused, waiting for dependencies | `InProgress` |
| `Verifying` | Action queue empty, performing verification | `Finished` |
| `Finished` | Successfully completed with valid CFG | `Initialized` (post-processing) |
| `ForceFinished` | Under-approximated due to cyclic dependency | `Initialized` (post-processing) |
| `Invalid` | Fatal error occurred, needs rebuild | `Initialized` (after reset) |

**Table: Builder States**

Sources: [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:106-124](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:161-194]()

## Internal Function Builder

`InternalFnCFGBuilder` is the primary builder implementation for functions defined within the binary. It maintains extensive state in a `CFGBuildingContext` and coordinates with the `TaskScheduler` through an `IManagerAccessible` channel.

### Manager Channel

The builder creates an `IManagerAccessible` channel to communicate with the `TaskScheduler`:

```mermaid
graph LR
    InternalFnCFGBuilder["InternalFnCFGBuilder"]
    IManagerAccessible["IManagerAccessible<br/>channel"]
    TaskScheduler["TaskScheduler<br/>Agent mailbox"]
    
    InternalFnCFGBuilder -->|"creates"| IManagerAccessible
    IManagerAccessible -->|"Post / PostAndReply"| TaskScheduler
    TaskScheduler -->|"replies"| IManagerAccessible
    
    subgraph "Channel Operations"
        StartBuilding["StartBuilding(addr)"]
        AddDependency["AddDependency(caller, callee)"]
        GetBuildingContext["GetBuildingContext(addr)"]
        NotifyJumpTable["NotifyJumpTableRecovery(...)"]
        GetGlobalContext["GetGlobalContext(accessor)"]
    end
    
    IManagerAccessible --> StartBuilding
    IManagerAccessible --> AddDependency
    IManagerAccessible --> GetBuildingContext
    IManagerAccessible --> NotifyJumpTable
    IManagerAccessible --> GetGlobalContext
```

**Diagram: Manager Channel Communication**

The channel provides these operations:
- **`StartBuilding(addr)`**: Request building of another function
- **`AddDependency(caller, callee)`**: Register dependency and get callee context
- **`GetNonReturningStatus(addr)`**: Query if function returns
- **`GetBuildingContext(addr)`**: Get current context of another builder
- **`GetNextFunctionAddress(addr)`**: Get boundary of function in memory
- **`NotifyJumpTableRecovery(...)`**: Coordinate jump table analysis
- **`NotifyBogusJumpTableEntry(...)`**: Report jump table errors
- **`CancelJumpTableRecovery(...)`**: Cancel jump table analysis
- **`ReportJumpTableSuccess(...)`**: Report successful jump table entry
- **`GetGlobalContext(accessor)`**: Access global analysis state
- **`UpdateGlobalContext(updater)`**: Modify global analysis state

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:236-302]()

### Build Loop

The main build loop processes actions from the `CFGActionQueue`:

```mermaid
flowchart TD
    Start["Build(strategy)"] --> CheckQueue{"ActionQueue<br/>empty?"}
    
    CheckQueue -->|"Yes"| OnFinish["strategy.OnFinish(ctx)"]
    CheckQueue -->|"No"| CheckState{"State<br/>Invalid?"}
    
    CheckState -->|"Yes"| FailStop["Return FailStop"]
    CheckState -->|"No"| PopAction["action = queue.Pop()"]
    
    PopAction --> OnAction["result = strategy.OnAction(ctx, queue, action)"]
    
    OnAction --> CheckResult{"Check<br/>result"}
    
    CheckResult -->|"MoveOn"| CheckQueue
    CheckResult -->|"Wait"| PushBack["queue.Push(action)"]
    CheckResult -->|"StopAndReload"| ReturnStop["Return StopAndReload"]
    CheckResult -->|"FailStop"| ReturnFail["Return FailStop"]
    
    PushBack --> ReturnWait["Return Wait"]
    
    OnFinish --> End["Return result"]
    FailStop --> End
    ReturnStop --> End
    ReturnFail --> End
    ReturnWait --> End
```

**Diagram: Builder Build Loop**

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107]()

### Construction and Initialization

The constructor creates all necessary components:

| Component | Type | Purpose |
|-----------|------|---------|
| `cfg` | `LowUIRCFG` | Control flow graph being built |
| `bblFactory` | `BBLFactory` | Creates and manages basic blocks |
| `CP` | `ConstantPropagation` | Dataflow analysis for constant values |
| `fnCtx` | `'FnCtx` | User-defined per-function context |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | Maps program points to CFG vertices |
| `ActionQueue` | `CFGActionQueue` | Prioritized queue of actions to process |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting on callee resolution |

**Table: Internal Builder Components**

Sources: [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:111-142]()

## External Function Builder

`ExternalFnCFGBuilder` handles external library functions (e.g., from PLT/GOT in ELF binaries). These builders are much simpler because external functions don't have CFGs to build.

### Differences from Internal Builder

| Aspect | InternalFnCFGBuilder | ExternalFnCFGBuilder |
|--------|---------------------|---------------------|
| CFG Construction | Full CFG with basic blocks and edges | No CFG (null) |
| State Machine | Full state transitions | Always `Finished` |
| Build Method | Processes action queue | Not callable |
| Context | Full `CFGBuildingContext` | Minimal context (most fields null) |
| Manager Channel | Full `IManagerAccessible` | Not applicable |
| Callers Tracking | Tracks callers via context | Tracks callers via context |

**Table: Internal vs External Builders**

The external builder maintains only:
- Function address (`entryPoint`)
- Function name (`name`)
- Non-returning status (`noretStatus`)
- Caller set (`Callers`)
- User context (`UserContext`)

When converted to a `Function`, it sets the `IsExternal` flag to `true`.

Sources: [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs:37-105]()

## Building Context: CFGBuildingContext

The `CFGBuildingContext` contains all state needed to build a function's CFG. It is created per-function and accessed only by a single worker thread.

```mermaid
graph TB
    subgraph "CFGBuildingContext Structure"
        BasicInfo["Basic Information<br/>FunctionAddress: Addr<br/>FunctionName: string<br/>BinHandle: BinHandle<br/>ExnInfo: ExceptionInfo<br/>ThreadID: int"]
        
        CFGState["CFG State<br/>Vertices: Dictionary<br/>CFG: LowUIRCFG<br/>BBLFactory: BBLFactory<br/>VisitedPPoints: HashSet"]
        
        Analysis["Analysis State<br/>CP: ConstantPropagation<br/>NonReturningStatus<br/>UnwindingBytes: int"]
        
        JumpTables["Jump Table State<br/>JumpTableRecoveryStatus: Stack<br/>JumpTables: List"]
        
        CallInfo["Call Information<br/>IntraCallTable<br/>Callers: HashSet<br/>CallerVertices: Dictionary<br/>PendingCallActions: Dictionary"]
        
        ActionMgmt["Action Management<br/>ActionQueue: CFGActionQueue<br/>ManagerChannel"]
        
        UserCtx["User Context<br/>UserContext: 'FnCtx<br/>IsExternal: bool"]
    end
    
    CFGBuildingContext --> BasicInfo
    CFGBuildingContext --> CFGState
    CFGBuildingContext --> Analysis
    CFGBuildingContext --> JumpTables
    CFGBuildingContext --> CallInfo
    CFGBuildingContext --> ActionMgmt
    CFGBuildingContext --> UserCtx
```

**Diagram: CFGBuildingContext Components**

### Key Context Fields

| Field | Type | Purpose |
|-------|------|---------|
| `FunctionAddress` | `Addr` | Entry point of the function being built |
| `Vertices` | `Dictionary<ProgramPoint, IVertex>` | Maps program points to CFG vertices |
| `CFG` | `LowUIRCFG` | The control flow graph being constructed |
| `CP` | `ConstantPropagation` | Dataflow analysis updated incrementally |
| `BBLFactory` | `BBLFactory` | Factory for creating basic blocks |
| `NonReturningStatus` | `NonReturningStatus` | Whether function returns (UnknownNoRet, NoRet, Returning, CondNoRet) |
| `JumpTableRecoveryStatus` | `Stack<Addr * int>` | Stack of (table addr, index) for nested jump table recovery |
| `JumpTables` | `List<JmpTableInfo>` | Jump tables found in this function |
| `IntraCallTable` | `IntraCallTable` | Tracks intra-function calls |
| `Callers` | `HashSet<Addr>` | Set of caller function addresses |
| `VisitedPPoints` | `HashSet<ProgramPoint>` | Prevents revisiting same basic blocks |
| `ActionQueue` | `CFGActionQueue` | Prioritized queue of CFGActions |
| `PendingCallActions` | `Dictionary<Addr, List<CFGAction>>` | Actions waiting for callee to be built |
| `CallerVertices` | `Dictionary<CallSite, IVertex>` | Maps call sites to caller vertices |
| `ManagerChannel` | `IManagerAccessible` | Channel to communicate with TaskScheduler |
| `UserContext` | `'FnCtx` | User-defined per-function context |

**Table: CFGBuildingContext Fields**

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:36-88]()

### Context Operations

The context provides these key operations:

- **`Reset()`**: Clear all mutable state for rebuild. Preserves `NonReturningStatus` for comparison before/after rebuild.
- **`ScanBBLs(entryPoints)`**: Delegate to `BBLFactory.ScanBBLs` to discover new basic blocks.
- **`FindOverlap(nextFnAddrOpt)`**: Detect overlapping vertices, either within the same function or beyond function boundary.
- **`AnalyzeGap(nextFnAddrOpt)`**: Find gaps in coverage between current and next function.

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:90-228]()

## Builder Table: CFGBuilderTable

`CFGBuilderTable` manages all function builders in a sorted collection by address. It handles creation, retrieval, and lifecycle management.

### Structure

```mermaid
graph TB
    CFGBuilderTable["CFGBuilderTable<br/>SortedList&lt;Addr, ICFGBuildable&gt;"]
    
    subgraph "Builder Creation"
        GetOrCreate["GetOrCreateBuilder(msgbox, addr)"]
        LoadPLT["loadFromPLT(elf)"]
    end
    
    subgraph "Builder Access"
        Item["Item[addr]<br/>Direct access"]
        TryGet["TryGetBuilder(addr)<br/>Safe access"]
        Values["Values<br/>All builders"]
    end
    
    subgraph "State Management"
        Reload["Reload(builder, msgbox)<br/>Update manager"]
        GetTermStatus["GetTerminationStatus()<br/>AllDone | ForceTerminated | YetDone"]
    end
    
    CFGBuilderTable --> GetOrCreate
    CFGBuilderTable --> LoadPLT
    CFGBuilderTable --> Item
    CFGBuilderTable --> TryGet
    CFGBuilderTable --> Values
    CFGBuilderTable --> Reload
    CFGBuilderTable --> GetTermStatus
    
    GetOrCreate -->|"creates"| InternalBuilder["InternalFnCFGBuilder"]
    LoadPLT -->|"creates"| ExternalBuilder["ExternalFnCFGBuilder"]
```

**Diagram: CFGBuilderTable Operations**

### Builder Creation and Ordering

When a builder is added to the table:

1. **Insert into sorted list** by address
2. **Update `NextFunctionAddress`** of previous builder to point to this address
3. **Set `NextFunctionAddress`** of new builder to next function (or `None` if last)

This maintains an ordered chain of functions in memory, enabling:
- Detection of function overlaps
- Analysis of gaps between functions
- Memory boundary checking during CFG expansion

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:42-69]()

### External Function Loading

For ELF binaries, the table pre-populates external function builders from the PLT (Procedure Linkage Table):

1. Iterate over `elf.PLT` entries
2. For each entry, check if it's an internal function (static binary PLT entries)
   - If internal: create `InternalFnCFGBuilder` and map PLT address to it
   - If external: create `ExternalFnCFGBuilder` with name and NoRet status from known functions
3. Add to builder table

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:72-87]()

### Termination Status

The table tracks overall termination status:

- **`AllDone`**: All builders are `Finished` or `Invalid`
- **`ForceTerminated`**: All builders finished, but some are `ForceFinished` (need reanalysis)
- **`YetDone`**: Some builders still in progress

This enables the scheduler to determine when CFG recovery is complete or when post-processing is needed.

Sources: [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs:89-113]()

## Delayed Builder Requests

`DelayedBuilderRequest` provides a mechanism for asynchronous updates to builders that are currently running. When a builder is in `InProgress` state and another component needs to update it, the update is queued in `DelayedBuilderRequests` and processed after the current build completes.

### Request Types

```mermaid
graph TB
    DelayedBuilderRequest["DelayedBuilderRequest"]
    
    NotifySuccess["NotifyCalleeSuccess<br/>callee: Addr<br/>calleeInfo: CalleeInfo"]
    Rollback["Rollback<br/>Undo current work"]
    NotifyChange["NotifyCalleeChange<br/>callee: Addr<br/>calleeInfo: CalleeInfo"]
    ResetBuilder["ResetBuilder<br/>Full reset"]
    
    DelayedBuilderRequest --> NotifySuccess
    DelayedBuilderRequest --> Rollback
    DelayedBuilderRequest --> NotifyChange
    DelayedBuilderRequest --> ResetBuilder
    
    NotifySuccess -->|"recharges"| ActionQueue["ActionQueue<br/>Resume waiting actions"]
    Rollback -->|"triggers"| RestartBuilder["Restart builder<br/>from beginning"]
    NotifyChange -->|"pushes"| UpdateAction["UpdateCallEdges action"]
    ResetBuilder -->|"triggers"| RestartBuilder
```

**Diagram: Delayed Request Types and Effects**

| Request | When Used | Effect |
|---------|-----------|--------|
| `NotifyCalleeSuccess` | Callee finished building | Recharge pending call actions in ActionQueue |
| `Rollback` | Callee failed or needs rebuild | Restart builder from scratch |
| `NotifyCalleeChange` | Callee's NoRet status changed | Push `UpdateCallEdges` action to queue |
| `ResetBuilder` | Another builder needs this one reset | Full reset and reschedule |

**Table: Delayed Request Types**

Sources: [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:29-42]()

### Request Processing

The `TaskScheduler` processes delayed requests through `consumeUntilPendingReset`:

1. **Dequeue request** from `DelayedBuilderRequests`
2. **Handle request** based on type:
   - `NotifyCalleeSuccess`: Call `rechargeActionQueue` to move pending actions to main queue
   - `Rollback`: Call `rollback` to restart builder (clears remaining requests)
   - `NotifyCalleeChange`: Push `UpdateCallEdges` action
   - `ResetBuilder`: Restart builder
3. **Continue processing** until queue empty or `Rollback`/`ResetBuilder` encountered

If builder has jump tables, it always restarts fully instead of incrementally updating, to avoid bogus edges from under-approximated CFGs.

Sources: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-277]()

## Builder Lifecycle

The following diagram illustrates the complete lifecycle of a builder from creation to completion:

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant TS as TaskScheduler
    participant TBL as CFGBuilderTable
    participant BLD as InternalFnCFGBuilder
    participant WKR as TaskWorker
    participant STR as ICFGBuildingStrategy
    
    TM->>TS: FindCandidates()
    TS->>TBL: GetOrCreateBuilder(addr)
    TBL->>BLD: new InternalFnCFGBuilder()
    BLD->>BLD: Create CFGBuildingContext
    BLD->>BLD: Create IManagerAccessible channel
    TBL-->>TS: Return builder
    
    TS->>BLD: Authorize()
    BLD->>BLD: State = InProgress
    TS->>WKR: BuildCFG(builder)
    
    WKR->>BLD: Build(strategy)
    BLD->>BLD: Push InitiateCFG to ActionQueue
    
    loop While ActionQueue not empty
        BLD->>BLD: Pop action
        BLD->>STR: OnAction(ctx, queue, action)
        STR->>STR: Process action<br/>(scan BBLs, add edges, etc)
        STR-->>BLD: Return CFGResult
        
        alt Result is MoveOn
            BLD->>BLD: Continue loop
        else Result is Wait
            BLD->>BLD: Push action back
            BLD-->>WKR: Return Wait
            WKR->>TS: ReportCFGResult(addr, Wait)
            TS->>BLD: Stop()
            BLD->>BLD: State = Stopped
        else Result is FailStop
            BLD-->>WKR: Return FailStop
            WKR->>TS: ReportCFGResult(addr, FailStop)
            TS->>BLD: Invalidate() or rollback()
        end
    end
    
    BLD->>STR: OnFinish(ctx)
    STR-->>BLD: Return MoveOn
    BLD-->>WKR: Return MoveOn
    
    WKR->>TS: ReportCFGResult(addr, MoveOn)
    TS->>BLD: StartVerifying()
    BLD->>BLD: State = Verifying
    
    alt Has DelayedRequests
        TS->>TS: consumeDelayedRequests()
        TS->>BLD: Schedule again
    else No DelayedRequests
        TS->>BLD: Finalize()
        BLD->>BLD: State = Finished
        TS->>TS: Notify callers
    end
    
    TS->>BLD: ToFunction()
    BLD-->>TS: Return Function object
```

**Diagram: Builder Lifecycle Sequence**

### Key Lifecycle Stages

1. **Creation**: `CFGBuilderTable.GetOrCreateBuilder` creates builder with context and manager channel
2. **Authorization**: `Authorize()` marks builder as `InProgress` and assigns to worker
3. **Building**: Worker calls `Build(strategy)` which processes action queue
4. **Action Processing**: Strategy generates actions (InitiateCFG, ExpandCFG, MakeCall, etc.) until queue empty or Wait/Fail
5. **Waiting**: If dependencies unresolved, builder enters `Stopped` state
6. **Verification**: When queue empty, `StartVerifying()` begins verification phase
7. **Delayed Request Processing**: Process any pending async updates
8. **Finalization**: `Finalize()` marks builder as `Finished`
9. **Conversion**: `ToFunction()` creates final `Function` object

Sources: [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:74-91](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-384]()

### Restart and Rollback

Builders can be restarted in several scenarios:

- **`StopAndReload` result**: Strategy requests reload (e.g., function overlap detected)
- **Rollback during jump table recovery**: Invalid jump table entry causes rollback
- **Callee change propagation**: When callee's NoRet status changes, callers with jump tables restart
- **Post-processing**: `ForceFinished` builders reanalyzed after cyclic dependencies resolved

The restart process:
1. Call `Reset()` on context (clears vertices, CFG, action queue, etc.)
2. Call `RemoveCallEdgesFrom()` on dependence map
3. Mark builder as `Initialized`
4. Post `StartBuilding` message to scheduler

Sources: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:77-95](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:191-194]()

## Integration with Task Management

The Builder System integrates tightly with the Task Management Architecture:

```mermaid
graph TB
    subgraph "Task Management Layer"
        RecoveryMission["RecoveryMission<br/>Entry point"]
        TaskManager["TaskManager<br/>Coordinator"]
        TaskScheduler["TaskScheduler<br/>Agent mailbox"]
        TaskWorker["TaskWorker<br/>Thread pool"]
    end
    
    subgraph "Builder Layer"
        CFGBuilderTable["CFGBuilderTable<br/>Builder registry"]
        ICFGBuildable["ICFGBuildable<br/>Builder interface"]
        IManagerAccessible["IManagerAccessible<br/>Communication channel"]
    end
    
    subgraph "Strategy Layer"
        ICFGBuildingStrategy["ICFGBuildingStrategy<br/>Build logic"]
        CFGAction["CFGAction<br/>Action types"]
    end
    
    RecoveryMission --> TaskManager
    TaskManager --> TaskScheduler
    TaskManager --> CFGBuilderTable
    
    TaskScheduler -->|"assigns work"| TaskWorker
    TaskScheduler -->|"manages"| CFGBuilderTable
    
    CFGBuilderTable --> ICFGBuildable
    ICFGBuildable --> IManagerAccessible
    IManagerAccessible -->|"posts messages"| TaskScheduler
    
    TaskWorker -->|"calls Build()"| ICFGBuildable
    ICFGBuildable -->|"uses"| ICFGBuildingStrategy
    ICFGBuildingStrategy -->|"generates"| CFGAction
```

**Diagram: Builder Integration with Task Management**

The builder system serves as the state-holding component between the task management layer (scheduling, coordination) and the strategy layer (CFG construction logic). Each builder maintains its own context and communicates with the scheduler through the manager channel, enabling decentralized decision-making while maintaining global coordination.

Sources: [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-44](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:32-39](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:53-95]()

---

# Page: CFG Recovery Strategies

# CFG Recovery Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Purpose and Scope

This document details the **strategy pattern** used in B2R2's CFG recovery system. It explains the `ICFGBuildingStrategy` interface, the default `CFGRecovery` implementation, and how `CFGAction`s are processed to incrementally build control flow graphs. The strategy pattern allows customizable recovery behavior while maintaining a consistent framework for multi-threaded CFG construction.

For information about the task management infrastructure that executes these strategies, see [Task Management Architecture](#4.1.1). For details on the builder state machine and lifecycle, see [Builder System](#4.1.2). For inter-function dependency tracking, see [Inter-Function Dependencies](#4.1.4).

---

## ICFGBuildingStrategy Interface

The `ICFGBuildingStrategy` interface defines the contract that all CFG recovery strategies must implement. It provides callbacks at key points in the CFG building process and allows customization of action prioritization, candidate selection, and dependency resolution.

```mermaid
graph TB
    Strategy["ICFGBuildingStrategy<'FnCtx, 'GlCtx>"]
    
    Strategy --> ActionPrioritizer["ActionPrioritizer: IPrioritizable"]
    Strategy --> AllowBBLOverlap["AllowBBLOverlap: bool"]
    Strategy --> FindCandidates["FindCandidates(builders) → Addr[]"]
    Strategy --> OnAction["OnAction(ctx, queue, action) → CFGResult"]
    Strategy --> OnCreate["OnCreate(ctx) → unit"]
    Strategy --> OnFinish["OnFinish(ctx) → CFGResult"]
    Strategy --> OnCyclicDependency["OnCyclicDependency(deps) → ICFGBuildable"]
    Strategy --> FindCandidatesPost["FindCandidatesForPostProcessing(builders) → Addr[]"]
    
    subgraph "Lifecycle Callbacks"
        OnCreate
        OnAction
        OnFinish
    end
    
    subgraph "Selection Methods"
        FindCandidates
        FindCandidatesPost
        OnCyclicDependency
    end
    
    subgraph "Configuration"
        ActionPrioritizer
        AllowBBLOverlap
    end
```

**Diagram: ICFGBuildingStrategy Interface Structure**

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `ActionPrioritizer` | Provides prioritization logic for CFGAction queue | `IPrioritizable` |
| `AllowBBLOverlap` | Controls whether basic blocks can overlap across functions | `bool` |
| `FindCandidates` | Identifies initial function entry points to analyze | `Addr[]` |
| `OnAction` | Processes each CFGAction and returns continuation decision | `CFGResult` |
| `OnCreate` | Called when a new builder is created | `unit` |
| `OnFinish` | Called when action queue is empty | `CFGResult` |
| `OnCyclicDependency` | Resolves which function to force-finish in a cycle | `ICFGBuildable` |
| `FindCandidatesForPostProcessing` | Identifies functions for post-recovery analysis | `Addr[]` |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

## CFGAction Types

CFG recovery progresses through a queue of **actions** that represent incremental building steps. Each action type handles a specific aspect of CFG construction.

```mermaid
graph LR
    subgraph "Initialization Actions"
        InitiateCFG["InitiateCFG<br/>Start building function"]
        ExpandCFG["ExpandCFG(pps)<br/>Add program points to CFG"]
    end
    
    subgraph "Call Edge Actions"
        MakeCall["MakeCall(callSite, callee, info)<br/>Direct call"]
        MakeTlCall["MakeTlCall(callSite, callee, info)<br/>Tail call"]
        MakeIndCall["MakeIndCall(callsite)<br/>Indirect call"]
        MakeSyscall["MakeSyscall(callsite, isExit)<br/>System call"]
    end
    
    subgraph "Indirect Branch Actions"
        MakeIndEdges["MakeIndEdges(bblAddr, insAddr)<br/>Resolve indirect jump"]
    end
    
    subgraph "Synchronization Actions"
        WaitForCallee["WaitForCallee(calleeAddr)<br/>Wait for callee to finish"]
    end
    
    subgraph "Jump Table Actions"
        StartTblRec["StartTblRec(jmptbl, idx, src, dst)<br/>Begin table entry recovery"]
        EndTblRec["EndTblRec(jmptbl, idx)<br/>Finalize table"]
    end
    
    subgraph "Update Actions"
        UpdateCallEdges["UpdateCallEdges(callee, info)<br/>Update after callee changes"]
    end
```

**Diagram: CFGAction Type Hierarchy**

### Action Processing Flow

Each action is processed by the `OnAction` callback, which returns a `CFGResult`:

| CFGResult | Meaning | Next Step |
|-----------|---------|-----------|
| `MoveOn` | Action processed successfully | Process next action |
| `Wait` | Waiting for dependency | Push action back, stop processing |
| `StopAndReload` | Need to restart from scratch | Reset builder and reschedule |
| `FailStop` | Fatal error occurred | Invalidate builder |
| `MoveOnButReloadCallers` | Changed callee info | Notify callers to update |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs:30-44]()

---

## CFGRecovery Implementation

The default `CFGRecovery` strategy implements comprehensive CFG recovery with support for jump tables, syscalls, and SSA transformation.

```mermaid
graph TB
    CFGRecovery["CFGRecovery<'FnCtx, 'GlCtx>"]
    
    CFGRecovery --> Summarizer["Summarizer: IFunctionSummarizable<br/>Inter-procedural analysis"]
    CFGRecovery --> JmpTblAnalysis["JmpTableAnalysis: IJmpTableAnalyzable<br/>Switch statement detection"]
    CFGRecovery --> SyscallAnalysis["SyscallAnalysis: ISyscallAnalyzable<br/>System call handling"]
    CFGRecovery --> PostAnalysis["PostAnalysis: ICFGAnalysis<br/>SSA + NoRet analysis"]
    CFGRecovery --> UseTailcall["UseTailcallHeuristic: bool"]
    CFGRecovery --> AllowOverlap["AllowBBLOverlap: bool"]
    CFGRecovery --> UseSSA["UseSSA: bool"]
    
    subgraph "Constructors"
        DefaultCtor["new() → CFGRecovery<br/>allowBBLOverlap=false, useSSA=false"]
        OverlapCtor["new(allowBBLOverlap) → CFGRecovery<br/>useSSA=false"]
        CustomCtor["new(summarizer, jmptblAnalysis, ...) → CFGRecovery<br/>Full customization"]
    end
    
    PostAnalysis --> SSALifter["SSALifter<br/>If useSSA=true"]
    PostAnalysis --> CondAwareNoret["CondAwareNoretAnalysis<br/>Always included"]
```

**Diagram: CFGRecovery Component Structure**

### Action Handlers

The core action processing logic is in the `onAction` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]():

#### InitiateCFG Handler

```
InitiateCFG → scanBBLs(fnAddr) → buildCFG(startPP)
```

Scans the initial basic block at the function entry point and initiates CFG construction.

#### ExpandCFG Handler

```
ExpandCFG(pps) → buildCFG(pps)
```

Continues CFG expansion from the given program points. This is used when new basic blocks are discovered during analysis.

#### MakeCall / MakeTlCall Handlers

```
MakeCall(callSite, calleeAddr, calleeInfo) → connectCallEdge(isTailCall=false)
MakeTlCall(callSite, calleeAddr, calleeInfo) → connectCallEdge(isTailCall=true)
```

Creates call edges between caller and callee. The `calleeInfo` contains the callee's non-returning status and unwinding bytes.

#### MakeIndCall Handler

```
MakeIndCall(callsiteAddr) → connectIndirectCallEdge()
```

Handles indirect calls where the target cannot be statically determined.

#### MakeSyscall Handler

```
MakeSyscall(callsiteAddr, isExit) → connectSyscallEdge()
```

Creates edges for system calls, using `SyscallAnalysis` to determine if the syscall is a process exit.

#### MakeIndEdges Handler

```
MakeIndEdges(bblAddr, insAddr) → recoverIndirectBranches()
```

Resolves indirect jumps using jump table analysis or path-sensitive dataflow.

#### WaitForCallee Handler

```
WaitForCallee(calleeAddr) →
  if pending actions exist → Wait
  elif callee failed → FailStop
  else → MoveOn
```

Checks if a callee has been built. Returns `Wait` if still building, allowing the worker to process other functions.

#### Jump Table Handlers

```
StartTblRec(jmptbl, idx, src, dst) →
  push recovery status →
  recoverJumpTableEntry()

EndTblRec(jmptbl, idx) →
  finalize table →
  notify manager
```

Manages incremental jump table entry recovery, maintaining state on a stack to handle nested recovery scenarios.

#### UpdateCallEdges Handler

```
UpdateCallEdges(calleeAddr, calleeInfo) →
  updateCallEdges(calleeAddr, calleeInfo)
```

Updates all call edges to a specific callee when its information (e.g., non-returning status) changes.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:34-134]()

---

## CFGRecovery Strategy Variants

The `CFGRecovery` type provides multiple constructors for different use cases:

### Default Constructor

```fsharp
new() → CFGRecovery<DummyContext, DummyContext>
```

Creates a basic strategy with:
- No custom contexts
- No basic block overlap
- No SSA transformation
- Uses default `FunctionSummarizer`, `JmpTableAnalysis`, `SyscallAnalysis`

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:216-217]()

### Overlap-Allowing Constructor

```fsharp
new(allowBBLOverlap: bool) → CFGRecovery<DummyContext, DummyContext>
```

Allows basic blocks to overlap across functions, useful for architectures with shared code regions.

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:219-220]()

### Generic Constructor with SSA

```fsharp
new(allowBBLOverlap: bool, useSSA: bool) → CFGRecovery<'FnCtx, 'GlCtx>
```

Optionally enables SSA transformation:
- When `useSSA=true`: Constructs `SSALifter` and performs SSA transformation
- Jump table analysis is configured to use SSA-based constant propagation
- Post-analysis includes both `SSALifter` and `CondAwareNoretAnalysis`

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:193-210]()

### Fully Custom Constructor

```fsharp
new(summarizer, jmptblAnalysis, syscallAnalysis, postAnalysis,
    useTailcallHeuristic, allowBBLOverlap) → CFGRecovery
```

Allows complete customization of all analysis components.

[src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:222-234]()

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-235]()

---

## Function Identification Strategy

The `FunctionIdentification` strategy is a minimal implementation that only identifies initial function entry points without performing full CFG recovery.

```mermaid
graph TB
    FunctionID["FunctionIdentification<'FnCtx, 'GlCtx>"]
    
    FunctionID --> GetInitialEPs["getInitialEntryPoints()<br/>Extract from binary"]
    
    GetInitialEPs --> SymbolTable["Symbol Table<br/>file.GetFunctionAddresses()"]
    GetInitialEPs --> ExnInfo["Exception Info<br/>exnInfo.FunctionEntryPoints"]
    GetInitialEPs --> EntryPoint["Binary Entry Point<br/>file.EntryPoint"]
    
    subgraph "Strategy Implementation"
        ActionPrio["ActionPrioritizer → constant(0)"]
        FindCand["FindCandidates → getInitialEntryPoints()"]
        OnAct["OnAction → MoveOn"]
        OnFin["OnFinish → MoveOn"]
        AllowOverlap["AllowBBLOverlap → false"]
    end
    
    FunctionID --> ActionPrio
    FunctionID --> FindCand
    FunctionID --> OnAct
    FunctionID --> OnFin
    FunctionID --> AllowOverlap
```

**Diagram: FunctionIdentification Strategy Components**

### Entry Point Sources

The `getInitialEntryPoints` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs:44-54]() collects entry points from:

1. **Symbol Table**: `file.GetFunctionAddresses()` - function symbols from ELF, PE, Mach-O
2. **Exception Information**: `exnInfo.FunctionEntryPoints` - from exception handling tables (e.g., .eh_frame, .pdata)
3. **Binary Entry Point**: `file.EntryPoint` - the `_start` or `main` entry point

The function returns a deduplicated array of all entry points. For stripped binaries, this will be incomplete and additional functions will be discovered during CFG recovery (e.g., through call instructions).

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs:33-70]()

---

## Action Prioritization

The `ICFGBuildingStrategy` interface includes an `ActionPrioritizer` property that returns an `IPrioritizable` object. This allows strategies to control the order in which actions are processed from the `CFGActionQueue`.

### Default Priority Strategy

The base `CFGRecovery` strategy uses a simple prioritizer defined in `CFGRecoveryCommon.fs`:

```
prioritizer: IPrioritizable with GetPriority(action) → int
```

Actions are processed using a priority queue, where **lower values** are processed first. The prioritizer typically implements:

- **High priority** (low numeric value): Actions that unblock other builders (e.g., `WaitForCallee`)
- **Normal priority**: Standard actions (e.g., `ExpandCFG`, `MakeCall`)
- **Low priority** (high numeric value): Actions that can be deferred (e.g., cleanup operations)

### Queue Management

The `CFGActionQueue` [src/MiddleEnd/ControlFlowAnalysis/CFGActionQueue.fs]() maintains a priority queue of pending actions for each builder. When an action returns `Wait`, it's pushed back onto the queue:

```
queue.Push(strategy.ActionPrioritizer, action)
```

This allows the strategy to control whether waiting actions should be retried immediately or deferred.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-176](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-107]()

---

## Integration with Analysis Components

The `CFGRecovery` strategy orchestrates multiple analysis components during CFG construction:

```mermaid
graph TB
    Strategy["CFGRecovery Strategy"]
    
    Strategy --> Summarizer["IFunctionSummarizable<br/>Function summarization"]
    Strategy --> JmpTbl["IJmpTableAnalyzable<br/>Jump table analysis"]
    Strategy --> Syscall["ISyscallAnalyzable<br/>System call analysis"]
    Strategy --> PostAnalysis["ICFGAnalysis<br/>Post-construction analysis"]
    
    Summarizer --> OnFinish["Called in OnFinish()"]
    
    JmpTbl --> MakeIndEdges["Called in MakeIndEdges handler"]
    JmpTbl --> ConstProp["Uses ConstantPropagation<br/>or SSAConstantPropagation"]
    
    Syscall --> MakeSyscall["Called in MakeSyscall handler"]
    Syscall --> ExitDetect["Detects exit syscalls<br/>(exit, exit_group, etc.)"]
    
    PostAnalysis --> Composite["Composable via <+> operator"]
    PostAnalysis --> SSA["SSALifter (optional)"]
    PostAnalysis --> NoRet["CondAwareNoretAnalysis"]
    
    subgraph "Execution Points"
        OnAction["OnAction<br/>Per-action processing"]
        OnFinishCall["OnFinish<br/>After queue empty"]
    end
    
    OnAction --> MakeIndEdges
    OnAction --> MakeSyscall
    OnFinishCall --> OnFinish
```

**Diagram: Analysis Component Integration Points**

### Component Roles

#### IFunctionSummarizable

Performs inter-procedural analysis to compute function summaries. Called in `OnFinish` after all actions are processed. See [Function Summarizer](#4.3.3).

#### IJmpTableAnalyzable

Analyzes indirect jumps to detect jump tables (switch statements). Called during `MakeIndEdges` action processing. Uses path-sensitive dataflow analysis to resolve jump targets.

#### ISyscallAnalyzable

Handles system call instructions. Called during `MakeSyscall` action processing. Determines if a syscall is a process exit (e.g., `exit`, `exit_group`), which affects the non-returning status.

#### ICFGAnalysis (Post-Analysis)

Performs post-construction analysis on the completed CFG. Multiple analyses can be composed using the `<+>` operator:

```fsharp
let postAnalysis = SSALifter() <+> CondAwareNoretAnalysis()
```

The default configuration includes:
- **SSALifter**: Transforms CFG to SSA form (if enabled)
- **CondAwareNoretAnalysis**: Detects non-returning functions using condition-aware analysis

### Callbacks During CFG Building

The strategy provides callbacks at key lifecycle points:

| Callback | When Called | Purpose |
|----------|-------------|---------|
| `OnCreate` | Builder created | Initialize custom context |
| `OnAction` | Each action processed | Handle specific action types |
| `OnAddVertex` | Vertex added to CFG | Mark for analysis (if not using SSA) |
| `OnAddEdge` | Edge added to CFG | Mark destination for analysis |
| `OnRemoveVertex` | Vertex removed | Mark for removal in analysis |
| `OnFinish` | Action queue empty | Run post-construction analysis |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:136-211](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

## Strategy Lifecycle

```mermaid
sequenceDiagram
    participant TM as TaskManager
    participant Worker as TaskWorker
    participant Builder as ICFGBuildable
    participant Strategy as ICFGBuildingStrategy
    
    TM->>Strategy: FindCandidates(builders)
    Strategy-->>TM: [entryAddr1, entryAddr2, ...]
    
    loop For each candidate
        TM->>Builder: GetOrCreateBuilder(addr)
        TM->>Strategy: OnCreate(ctx)
        TM->>Worker: Assign BuildCFG task
    end
    
    Worker->>Builder: Build(strategy)
    Builder->>Strategy: Push InitiateCFG action
    
    loop While queue not empty
        Builder->>Strategy: OnAction(ctx, queue, action)
        Strategy-->>Builder: CFGResult
        
        alt Result = MoveOn
            Note over Builder: Continue to next action
        else Result = Wait
            Note over Builder: Push action back, stop
        else Result = StopAndReload
            Note over Builder: Reset and reschedule
        else Result = FailStop
            Note over Builder: Mark invalid
        end
    end
    
    alt Queue empty
        Builder->>Strategy: OnFinish(ctx)
        Strategy-->>Builder: Final CFGResult
    end
    
    Worker->>TM: ReportCFGResult(addr, result)
    
    alt Cyclic dependency detected
        TM->>Strategy: OnCyclicDependency(deps)
        Strategy-->>TM: Builder to force-finish
    end
    
    alt All builders finished
        TM->>Strategy: FindCandidatesForPostProcessing(builders)
        Strategy-->>TM: [addr1, addr2, ...] or []
    end
```

**Diagram: Strategy Lifecycle Sequence**

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs:38-91](), [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:97-108](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-240]()

---

## Summary

The strategy pattern in B2R2's CFG recovery system provides:

- **Extensibility**: Custom strategies can override action processing, candidate selection, and dependency resolution
- **Composability**: Analysis components can be mixed and matched (e.g., SSA transformation, jump table analysis)
- **Modularity**: Strategies encapsulate recovery logic separately from task management infrastructure
- **Customization**: User-defined contexts (`'FnCtx`, `'GlCtx`) allow domain-specific analysis state

The default `CFGRecovery` strategy implements comprehensive CFG recovery with support for direct/indirect calls, syscalls, jump tables, and optional SSA transformation. Specialized strategies like `FunctionIdentification` and `EVMCFGRecovery` demonstrate the flexibility of the strategy pattern for different architectures and analysis goals.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:1-235](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:126-183]()

---

# Page: Inter-Function Dependencies

# Inter-Function Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj](src/MiddleEnd/ControlFlowAnalysis/B2R2.MiddleEnd.ControlFlowAnalysis.fsproj)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuilderTable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs](src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs](src/MiddleEnd/ControlFlowAnalysis/CFGResult.fs)
- [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs](src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/ExternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs](src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs](src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs)
- [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs](src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs)
- [src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs](src/MiddleEnd/ControlFlowAnalysis/RecoveryMission.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/FunctionIdentification.fs)
- [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs](src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs)

</details>



## Overview

This document describes the inter-function dependency management system in B2R2's CFG recovery engine. The system tracks call relationships between functions, detects cyclic dependencies, and coordinates the parallel building of interdependent functions to ensure correct analysis results.

For information about the overall CFG recovery architecture, see [CFG Recovery System](#4.1). For details on how individual functions are built, see [Builder System](#4.1.2) and [CFG Recovery Strategies](#4.1.3).

## Purpose and Key Challenges

During CFG recovery, functions often call other functions that have not yet been analyzed. The dependency management system addresses three critical challenges:

1. **Ordering Constraint**: A caller function needs information about its callee (e.g., whether it returns) to build accurate control flow
2. **Cyclic Dependencies**: Mutually recursive functions create cycles that must be detected and resolved
3. **Parallel Coordination**: Multiple threads building different functions must coordinate when dependencies are discovered

The `FunctionDependenceMap` class [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33]() is the central component managing these relationships.

## Two-Graph Architecture

The dependency system maintains two separate directed graphs to track function call relationships at different confidence levels:

```mermaid
graph TB
    subgraph "Temporary Graph (tg)"
        TG["ImperativeDiGraph&lt;Addr, unit&gt;"]
        TGVertices["Dictionary&lt;Addr, IVertex&lt;Addr&gt;&gt;<br/>tgVertices"]
        TG --> TGVertices
    end
    
    subgraph "Confirmed Call Graph (cg)"
        CG["ImperativeDiGraph&lt;Addr, uint&gt;"]
        CGVertices["Dictionary&lt;Addr, IVertex&lt;Addr&gt;&gt;<br/>cgVertices"]
        CG --> CGVertices
    end
    
    subgraph "Operations"
        AddDep["AddDependency(caller, callee, isTemp)"]
        Confirm["Confirm(callee)"]
        Remove["RemoveTemporary(callee)<br/>RemoveConfirmed(callee)"]
    end
    
    AddDep -->|"isTemp=true"| TG
    AddDep -->|"isTemp=false"| CG
    Confirm -->|"shift edges"| CG
    Remove --> TG
    Remove --> CG
    
    TG -.->|"Tarjan's SCC"| CycleDet["GetCyclicDependencies()"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-60]()

### Temporary Graph (tg)

Tracks **unconfirmed** call edges discovered during initial CFG building:
- Created when a caller discovers a call to an unfinished callee [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-516]()
- Edges represent "Function A calls Function B, but B is not fully analyzed yet"
- Used for cyclic dependency detection via Tarjan's strongly connected components algorithm [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150]()
- Edges are removed when shifted to confirmed graph or when builders fail

### Confirmed Call Graph (cg)

Tracks **confirmed** call edges after callee analysis completes:
- Edges shifted from temporary graph when callee building succeeds [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:124-131]()
- Represents reliable inter-procedural call relationships
- Used to propagate analysis updates (e.g., non-returning status changes) to callers [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:337-338]()
- Persistent throughout the recovery process

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:33-60]()

## Dependency State Machine

Function dependencies transition through distinct states as CFG building progresses:

```mermaid
stateDiagram-v2
    [*] --> Discovered: "Caller finds call to<br/>unanalyzed function"
    
    Discovered --> TemporaryEdge: "AddDependency(caller, callee, isTemp=true)"
    
    TemporaryEdge --> WaitingForCallee: "Builder encounters<br/>WaitForCallee action"
    
    WaitingForCallee --> PendingActions: "Store MakeCall/MakeTlCall<br/>in PendingCallActions"
    
    PendingActions --> Confirmed: "Callee finishes:<br/>Confirm(callee)"
    
    PendingActions --> Rollback: "Callee fails:<br/>InvalidateBuilder"
    
    Confirmed --> [*]: "Call edge established<br/>in CFG"
    
    Rollback --> [*]: "Retry from scratch"
    
    TemporaryEdge --> CycleDetected: "Tarjan's SCC finds<br/>mutual recursion"
    
    CycleDetected --> ForceFinished: "OnCyclicDependency<br/>picks victim"
    
    ForceFinished --> Confirmed: "Under-approximate<br/>as NoRet"
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:345-384]()

### Key State Transitions

| Transition | Trigger | Action | File Reference |
|------------|---------|--------|----------------|
| **Discovered → TemporaryEdge** | Caller identifies call to `callee` | `depMap.AddDependency(caller, callee, isTemp=true)` | [TaskScheduler.fs:513-516]() |
| **TemporaryEdge → WaitingForCallee** | `WaitForCallee` action processed | Builder state changes to `Stopped` | [CFGRecovery.fs:85-104]() |
| **WaitingForCallee → PendingActions** | Action requires callee info | Store in `ctx.PendingCallActions[callee]` | [TaskScheduler.fs:97-111]() |
| **PendingActions → Confirmed** | Callee building succeeds | `depMap.Confirm(callee)` shifts edges | [TaskScheduler.fs:124-127](), [FunctionDependenceMap.fs:124-131]() |
| **PendingActions → Rollback** | Callee building fails | `rollback()` invalidates caller | [TaskScheduler.fs:132-157]() |
| **TemporaryEdge → CycleDetected** | Tarjan's SCC detects cycle | `depMap.GetCyclicDependencies()` | [FunctionDependenceMap.fs:142-150](), [TaskScheduler.fs:191-216]() |

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-384](), [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161]()

## Cyclic Dependency Detection and Resolution

The system detects mutual recursion using **Tarjan's strongly connected components (SCC) algorithm** and resolves cycles by under-approximating one function as non-returning.

### Detection Algorithm

```mermaid
graph LR
    subgraph "Detection Phase"
        TempGraph["Temporary Graph<br/>(tg)"]
        Tarjan["SCC.Tarjan.compute(tg)"]
        SCCs["Strongly Connected<br/>Components"]
        
        TempGraph --> Tarjan
        Tarjan --> SCCs
    end
    
    subgraph "Resolution Phase"
        Filter["Filter SCCs with<br/>size > 1"]
        Check["getAllStoppedCycle:<br/>All builders in Stopped state?"]
        OnCyclic["strategy.OnCyclicDependency:<br/>Pick victim builder"]
        ForceFinish["forceFinish(victim):<br/>Set NoRet, reset builder"]
        Notify["notifySuccessToCaller:<br/>Propagate to callers"]
        
        SCCs --> Filter
        Filter -->|"Multiple nodes"| Check
        Check -->|"All stopped"| OnCyclic
        OnCyclic --> ForceFinish
        ForceFinish --> Notify
        Check -->|"Not all stopped"| Wait["Wait for more<br/>builders to stop"]
    end
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:142-150](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:159-216]()

### Resolution Strategy

When a cycle is detected:

1. **Wait for Stopped State**: All builders in the cycle must reach `Stopped` state [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:159-169]()
2. **Select Victim**: The strategy's `OnCyclicDependency` callback chooses which function to under-approximate [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:177-178]()
3. **Force Finish**: The victim builder is forcefully completed by treating all unknown callees as non-returning [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:173-189]()
4. **Confirm Dependencies**: Shift victim's temporary edges to confirmed graph [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:187]()
5. **Notify Callers**: Alert all callers of the victim that it's now available with `NoRet` status [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:188-189]()

```fsharp
// Example cycle: A calls B, B calls C, C calls A
// Cycle detected: [A, B, C]
// Strategy picks A as victim
// A is force-finished with NoRet status
// B and C can now complete, treating their calls to A as non-returning
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:191-216](), [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:172-174]()

## Inter-Function Call Actions

The CFG recovery system handles inter-function calls through specialized `CFGAction` types that coordinate between dependent builders.

### Call Action Types

```mermaid
graph TB
    subgraph "Direct Call Actions"
        MakeCall["MakeCall(callSite, calleeAddr, calleeInfo)"]
        MakeTlCall["MakeTlCall(callSite, calleeAddr, calleeInfo)"]
        MakeIndCall["MakeIndCall(callsiteAddr)"]
    end
    
    subgraph "Coordination Actions"
        WaitForCallee["WaitForCallee(calleeAddr)"]
        UpdateCallEdges["UpdateCallEdges(calleeAddr, calleeInfo)"]
    end
    
    subgraph "Dependency Operations"
        AddDep["AddDependency(caller, callee)"]
        GetBuildingCtx["GetBuildingContext(calleeAddr)"]
        PendingStore["Store in PendingCallActions"]
    end
    
    MakeCall -->|"Callee not ready"| WaitForCallee
    MakeTlCall -->|"Callee not ready"| WaitForCallee
    WaitForCallee --> AddDep
    AddDep --> GetBuildingCtx
    GetBuildingCtx -->|"StillBuilding"| PendingStore
    GetBuildingCtx -->|"FinalCtx"| MakeCall
    UpdateCallEdges -->|"Callee changed"| UpdateEdges["Update all call edges<br/>to callee in CFG"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGAction.fs:30-50](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:56-129]()

### MakeCall and MakeTlCall Processing

When a function discovers a call instruction:

1. **Initiate Callee Building**: Request callee builder from `ManagerChannel` [src/MiddleEnd/ControlFlowAnalysis/InternalFnCFGBuilder.fs:54-60]()
2. **Add Dependency**: `AddDependency(caller, callee)` returns `BuildingCtxMsg` [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-517]()
3. **Check Callee Status** [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:315-325]():
   - `FinalCtx`: Callee finished, connect edge immediately
   - `StillBuilding`: Callee in progress, store action in `PendingCallActions`
   - `FailedBuilding`: Callee failed, initiate rollback

4. **Connect Edge**: If callee available, call `connectCallEdge` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:250-280]()

**Tail Call Handling**: `MakeTlCall` differs from `MakeCall` by treating the call as a control flow transfer without return, similar to a jump [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:62-67]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:56-67](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:250-320]()

### WaitForCallee Action

The `WaitForCallee` action implements the waiting mechanism:

```fsharp
// From CFGRecovery.fs:85-104
| WaitForCallee calleeAddr ->
  if not (ctx.PendingCallActions.ContainsKey calleeAddr) then
    MoveOn  // No pending actions, callee already processed
  elif isFailedBuilding ctx calleeAddr then
    FailStop ErrorCase.FailedToRecoverCFG  // Callee failed
  else
    Wait  // Callee still building, defer this action
```

The action returns:
- `MoveOn`: No actions pending for this callee (already consumed)
- `FailStop`: Callee building failed, cannot proceed
- `Wait`: Callee still building, requeue this action

When `Wait` is returned, the builder's state changes to `Stopped` [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:366-371]() and the action is preserved for future processing.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:85-104](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:366-371]()

### UpdateCallEdges Action

When a callee's analysis completes and its non-returning status or unwinding bytes change, callers must update their CFGs:

```mermaid
sequenceDiagram
    participant Callee as "Callee Builder"
    participant Manager as "TaskScheduler"
    participant FuncDepMap as "FunctionDependenceMap"
    participant Caller as "Caller Builder"
    
    Callee->>Manager: "Building finished"
    Manager->>FuncDepMap: "Confirm(calleeAddr)"
    FuncDepMap->>Manager: "Return confirmed callers[]"
    
    loop For each confirmed caller
        Manager->>Caller: "Check BuilderState"
        alt Caller InProgress
            Manager->>Caller: "Enqueue NotifyCalleeChange<br/>in DelayedBuilderRequests"
        else Caller Finished/Stopped
            Manager->>Caller: "ReInitialize if needed"
            Manager->>Caller: "Push UpdateCallEdges action"
            Manager->>Caller: "Schedule building"
        end
    end
```

The `UpdateCallEdges` action iterates through all call sites to the callee and updates edge properties based on the new `calleeInfo` (non-returning status, unwinding bytes) [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs:560-595]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecovery.fs:122-129](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:291-315]()

## Pending Actions and Delayed Requests

The system uses two mechanisms to defer operations when dependencies are not ready:

### PendingCallActions

Stored in `CFGBuildingContext.PendingCallActions: Dictionary<Addr, List<CFGAction>>` [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:72-75]()

**Purpose**: Queue `MakeCall`/`MakeTlCall` actions for callees that are still building.

**Lifecycle**:
1. **Store**: When `AddDependency` returns `StillBuilding`, action stored by callee address
2. **Retrieve**: When callee completes, `rechargeActionQueue` retrieves all pending actions [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:97-111]()
3. **Process**: Actions pushed back to `ActionQueue` with updated `calleeInfo`
4. **Remove**: Key removed from dictionary after all actions processed

### DelayedBuilderRequests

Stored in `ICFGBuildable.DelayedBuilderRequests: Queue<DelayedBuilderRequest>` [src/MiddleEnd/ControlFlowAnalysis/ICFGBuildable.fs:49-53]()

**Purpose**: Queue notifications for builders that are currently `InProgress` (actively building on a worker thread).

**Request Types** [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42]():

| Type | Trigger | Action |
|------|---------|--------|
| `NotifyCalleeSuccess` | Callee finished | Recharge `PendingCallActions` for this callee |
| `NotifyCalleeChange` | Callee status changed | Push `UpdateCallEdges` action |
| `Rollback` | Callee failed | Rollback builder and its callers |
| `ResetBuilder` | External request | Reset builder to initial state |

**Processing**: Requests consumed by `consumeUntilPendingReset` after regular CFG actions are exhausted [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:72-77](), [src/MiddleEnd/ControlFlowAnalysis/DelayedBuilderRequest.fs:32-42](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:242-282]()

## Function Overlap and Jump Table Coordination

Inter-function dependencies become complex when functions overlap or share jump tables, requiring special coordination mechanisms.

### Overlap Detection

Functions may overlap when:
- A function's CFG extends beyond its expected boundary into the next function's address space
- Two functions share basic blocks (e.g., through jump tables or shared epilogue code)

The `FindOverlap` method detects overlaps [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:163-190]():

```mermaid
graph TB
    Start["FindOverlap(nextFnAddrOpt)"]
    
    BuildDict["Build address-to-vertex<br/>dictionary with ranges"]
    SortList["Create SortedList<br/>by address"]
    
    ScanOverlap["Scan for address with<br/>sum > 1 (multiple vertices)"]
    
    CheckBoundary["Check if any vertex<br/>exceeds nextFnAddr"]
    
    Start --> BuildDict
    BuildDict --> SortList
    SortList --> ScanOverlap
    ScanOverlap -->|"Found overlap"| ReturnVertex["Return overlapping<br/>vertex"]
    ScanOverlap -->|"No overlap"| CheckBoundary
    CheckBoundary -->|"Vertex beyond boundary"| ReturnVertex
    CheckBoundary -->|"All within bounds"| ReturnNone["Return None"]
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:163-190]()

### Jump Table Coordination

Jump tables can be shared across functions or involve overlapping address ranges, requiring coordination through `JmpTableRecoveryNotebook` [src/MiddleEnd/ControlFlowAnalysis/JmpTableRecoveryNotebook.fs]()

**Registration Process** [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-461]():

```mermaid
graph TB
    Register["NotifyJumpTableRecovery<br/>(fnAddr, jmptbl)"]
    
    Check1["Registration<br/>Succeeded?"]
    Check2["Shared by<br/>Functions?"]
    Check3["Shared by<br/>Instructions?"]
    Check4["Overlapping<br/>Note?"]
    
    Register --> Check1
    Check1 -->|"Success"| GoRecovery["GoRecovery:<br/>Continue normally"]
    Check1 -->|"Conflict"| Check2
    
    Check2 -->|"Yes"| CompareAddr["Compare oldFnAddr<br/>vs fnAddr"]
    CompareAddr -->|"oldFnAddr < fnAddr"| ReloadOld["Reload old function<br/>StopRecoveryButReload for new"]
    CompareAddr -->|"fnAddr < oldFnAddr"| StopReload["StopRecoveryButReload:<br/>Reload this function"]
    
    Check2 -->|"No"| Check3
    Check3 -->|"Yes"| StopContinue["StopRecoveryAndContinue:<br/>Ignore later instruction"]
    
    Check3 -->|"No"| Check4
    Check4 -->|"Yes"| HandleOverlap["Adjust potential endpoint<br/>Possibly reload host function"]
```

**Shared by Functions**: Two functions claim the same jump table. The function with the smaller address is reloaded, as the higher address function is likely the correct one [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:394-422]()

**Shared by Instructions**: Two instructions in the same function claim the same jump table. The later instruction's claim is ignored [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:423-432]()

**Overlapping Note**: New jump table overlaps with existing one. Adjust the potential endpoint of the existing table and possibly rollback its host function [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:433-461]()

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:386-498](), [src/MiddleEnd/ControlFlowAnalysis/JmpTableRecoveryNotebook.fs]()

## FunctionDependenceMap API

The complete API for managing inter-function dependencies:

### Core Methods

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `AddDependency` | `caller: Addr`<br/>`callee: Addr`<br/>`isTemp: bool` | `unit` | Add edge to temporary (if `isTemp=true`) or confirmed graph |
| `RemoveTemporary` | `callee: Addr` | `Addr[]` | Remove callee from temporary graph, return its callers |
| `RemoveConfirmed` | `callee: Addr` | `Addr[]` | Remove callee from confirmed graph, return its callers |
| `Confirm` | `callee: Addr` | `Addr[]` | Shift callee's temporary edges to confirmed graph, return callers |
| `GetConfirmedCallers` | `callee: Addr` | `Addr[]` | Get immediate confirmed callers (excluding recursion) |
| `GetCyclicDependencies` | - | `Addr[] seq` | Compute SCCs with size > 1 using Tarjan's algorithm |
| `RemoveCallEdgesFrom` | `entryAddr: Addr` | `unit` | Remove all outgoing edges from function (used in reset) |

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161]()

### Usage Example Flow

```mermaid
sequenceDiagram
    participant Worker as "TaskWorker"
    participant Builder as "InternalFnCFGBuilder"
    participant Scheduler as "TaskScheduler"
    participant DepMap as "FunctionDependenceMap"
    
    Worker->>Builder: "Process MakeCall(caller, callee)"
    Builder->>Scheduler: "AddDependency(caller, callee)"
    Scheduler->>DepMap: "AddDependency(caller, callee, isTemp=true)"
    DepMap->>DepMap: "Add edge to tg"
    Scheduler-->>Builder: "Return StillBuilding"
    Builder->>Builder: "Store in PendingCallActions"
    Builder->>Builder: "Push WaitForCallee action"
    
    Note over Worker,Builder: Later, when callee finishes...
    
    Scheduler->>DepMap: "Confirm(callee)"
    DepMap->>DepMap: "Shift edges from tg to cg"
    DepMap-->>Scheduler: "Return confirmed callers[]"
    
    loop For each caller
        Scheduler->>Builder: "Recharge ActionQueue"
        Builder->>Builder: "Process pending MakeCall actions"
    end
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:99-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:513-521]()

## Summary

The inter-function dependency system provides robust coordination for parallel CFG recovery:

- **Two-Graph Architecture**: Separates unconfirmed (temporary) from confirmed dependencies
- **Cyclic Detection**: Uses Tarjan's SCC algorithm to find and resolve mutual recursion
- **Action Queuing**: `PendingCallActions` and `DelayedBuilderRequests` defer operations until dependencies are ready
- **Rollback Mechanism**: Propagates failures through the dependency graph
- **Special Handling**: Jump table conflicts and function overlaps are detected and resolved
- **Thread Safety**: All operations on `FunctionDependenceMap` are single-threaded through `TaskScheduler`'s mailbox

This architecture enables B2R2 to recover accurate CFGs even for binaries with complex inter-function relationships and mutual recursion.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/FunctionDependenceMap.fs:1-161](), [src/MiddleEnd/ControlFlowAnalysis/TaskScheduler.fs:1-566](), [src/MiddleEnd/ControlFlowAnalysis/CFGBuildingContext.fs:1-326]()

---

# Page: Basic Block Management

# Basic Block Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs](src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGActionQueue.fs](src/MiddleEnd/ControlFlowAnalysis/CFGActionQueue.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGDebug.fs](src/MiddleEnd/ControlFlowAnalysis/CFGDebug.fs)
- [src/MiddleEnd/ControlFlowAnalysis/ILinkage.fs](src/MiddleEnd/ControlFlowAnalysis/ILinkage.fs)
- [src/MiddleEnd/ControlFlowAnalysis/IntraCallTable.fs](src/MiddleEnd/ControlFlowAnalysis/IntraCallTable.fs)
- [src/MiddleEnd/ControlFlowGraph/FunctionAbstraction.fs](src/MiddleEnd/ControlFlowGraph/FunctionAbstraction.fs)
- [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs](src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs)
- [src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs](src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs)

</details>



## Purpose and Scope

This document describes the basic block management system in B2R2, focusing on how machine instructions are organized into basic blocks for control flow analysis. Basic block management encompasses the creation, caching, and manipulation of basic blocks at both the LowUIR and SSA levels. For information about how these basic blocks are used in CFG construction, see [CFG Recovery System](#4.1). For details on the dataflow analyses that operate on basic blocks, see [DataFlow Analysis Framework](#4.3).

The basic block management system consists of two primary components:
1. **BBLFactory** - A per-function factory that scans, parses, lifts, and caches basic blocks
2. **Basic Block Types** - `LowUIRBasicBlock` for LowUIR statements and `SSABasicBlock` for SSA statements

---

## BBLFactory Architecture

The `BBLFactory` class serves as the central coordinator for creating and managing basic blocks within a single function. Each function has its own factory instance to ensure proper isolation and memoization.

### Core Responsibilities

```mermaid
graph TB
    subgraph "BBLFactory Core"
        Factory["BBLFactory"]
        InterLeaders["interLeaders<br/>ConcurrentDictionary&lt;Addr, unit&gt;"]
        BBLCache["bbls<br/>ConcurrentDictionary&lt;ProgramPoint, LowUIRBasicBlock&gt;"]
        BlkOptimizer["blkOptimizer<br/>IIRBlockOptimizable"]
    end
    
    subgraph "External Inputs"
        BinHandle["BinHandle"]
        InstrsCollection["InstructionCollection<br/>(instrs)"]
    end
    
    subgraph "Operations"
        ScanBBLs["ScanBBLs()<br/>Task-based scanning"]
        TryFind["TryFind(ProgramPoint)"]
        PeekBBL["PeekBBL(Addr)"]
        Contains["Contains(ProgramPoint)"]
    end
    
    BinHandle --> Factory
    InstrsCollection --> Factory
    Factory --> InterLeaders
    Factory --> BBLCache
    Factory --> BlkOptimizer
    
    Factory --> ScanBBLs
    Factory --> TryFind
    Factory --> PeekBBL
    Factory --> Contains
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:39-44](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:46-54]()

The factory maintains two critical data structures:
- **interLeaders**: Tracks addresses where basic blocks begin at the instruction level
- **bbls**: Caches created `LowUIRBasicBlock` instances indexed by `ProgramPoint`

---

## Basic Block Scanning Pipeline

The basic block creation process uses a producer-consumer pattern with `BufferBlock` for asynchronous processing.

### Scanning Flow Diagram

```mermaid
graph LR
    subgraph "Producer Thread"
        Start["Start Addresses"]
        Queue["Address Queue"]
        TryParse["tryParse()"]
        Channel["BufferBlock<br/>channel"]
    end
    
    subgraph "Consumer Thread"
        BBLLifter["bblLifter()"]
        LiftBlock["liftBlock()"]
        LiftAndFill["liftAndFill()"]
        ScanIntra["scanIntraLeaders()"]
    end
    
    subgraph "Output"
        BBLCache["BBLFactory.bbls<br/>(cached blocks)"]
    end
    
    Start --> Queue
    Queue --> TryParse
    TryParse --> |"(leader, instrs, count)"| Channel
    Channel --> BBLLifter
    BBLLifter --> LiftBlock
    LiftBlock --> LiftAndFill
    LiftBlock --> ScanIntra
    ScanIntra --> BBLCache
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:83-99](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:238-260]()

### Detailed Process Steps

| Phase | Function | Description |
|-------|----------|-------------|
| **1. Instruction Parsing** | `instrProducer` | Iteratively parses instructions from given addresses until terminators are reached |
| **2. Block Detection** | `parseBlock` | Identifies basic block boundaries by checking terminators and inter-instruction leaders |
| **3. Lifting** | `bblLifter` | Consumes parsed instruction lists and lifts them to LowUIR statements |
| **4. Optimization** | `blkOptimizer.Optimize` | Applies IR-level optimizations to statement arrays |
| **5. Intra-Leader Scanning** | `scanIntraLeaders` | Identifies intra-instruction control flow targets |
| **6. Block Creation** | `gatherIntraBBLs` | Creates one or more basic blocks from lifted instructions |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:56-79](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:225-236]()

---

## Intra-Instruction Leader Detection

Basic blocks may have multiple entry points within a single instruction's lifted statements due to intra-instruction control flow (e.g., labels, conditional jumps within complex instructions).

### Leader Scanning Process

```mermaid
graph TB
    subgraph "Lifted Instructions Array"
        LI0["LiftedInstruction[0]<br/>Stmts: ISMark, Put, Put, IEMark"]
        LI1["LiftedInstruction[1]<br/>Stmts: ISMark, LMark(L1), CJmp, IEMark"]
        LI2["LiftedInstruction[2]<br/>Stmts: ISMark, Jmp(L1), IEMark"]
    end
    
    subgraph "scanIntraLeaders()"
        Scan["Scan all statements"]
        DetectLMark["Detect LMark statements"]
        DetectSelfJmp["Detect JMP PC patterns"]
        BuildMap["Build lblMap<br/>Dictionary&lt;Label, ProgramPoint&gt;"]
        BuildLeaders["Build intraLeaders<br/>LinkedList&lt;(insNdx, stmtNdx)&gt;"]
    end
    
    subgraph "Output"
        LblMap["lblMap:<br/>L1 -> ProgramPoint(addr1, 1)"]
        Leaders["intraLeaders:<br/>(1, 1)"]
    end
    
    LI0 --> Scan
    LI1 --> Scan
    LI2 --> Scan
    Scan --> DetectLMark
    Scan --> DetectSelfJmp
    DetectLMark --> BuildMap
    DetectLMark --> BuildLeaders
    BuildMap --> LblMap
    BuildLeaders --> Leaders
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:143-165]()

The `scanIntraLeaders` function performs two critical tasks:

1. **Label Mapping**: Creates a `Dictionary<Label, ProgramPoint>` mapping labels to their program points
2. **Leader Detection**: Identifies statement positions that begin new basic blocks:
   - `LMark` statements (explicit labels)
   - `InterJmp(PCVar _, ...)` patterns (self-jumps, JMP PC)
   - `InterCJmp` with `PCVar` destinations

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:143-165]()

---

## LowUIRBasicBlock Structure

The `LowUIRBasicBlock` type represents a basic block containing lifted LowUIR statements.

### Type Definition and Interfaces

```mermaid
graph TB
    subgraph "LowUIRBasicBlock Class"
        LUBB["LowUIRBasicBlock"]
        PPoint["ProgramPoint pp"]
        FuncAbs["FunctionAbstraction<br/>funcAbs (optional)"]
        LiftedInss["LiftedInstruction[] liftedInss"]
        LblMap["ImmutableDictionary<br/>lblMap"]
        DomJT["domJT<br/>(Addr * int) option"]
    end
    
    subgraph "Interfaces"
        IAddressable["IAddressable"]
        IAbstractable["IAbstractable&lt;LowUIR.Stmt&gt;"]
        ILowUIRAccessible["ILowUIRAccessible"]
        IInstructionAccessible["IInstructionAccessible"]
        IVisualizable["IVisualizable"]
    end
    
    LUBB --> PPoint
    LUBB --> FuncAbs
    LUBB --> LiftedInss
    LUBB --> LblMap
    LUBB --> DomJT
    
    LUBB -.-> IAddressable
    LUBB -.-> IAbstractable
    LUBB -.-> ILowUIRAccessible
    LUBB -.-> IInstructionAccessible
    LUBB -.-> IVisualizable
```

**Sources:** [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:34-36](), [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:168-173]()

### Key Properties and Methods

| Member | Type | Description |
|--------|------|-------------|
| `PPoint` | `ProgramPoint` | Starting program point (address + statement index) |
| `Range` | `AddrRange` | Address range covered by the basic block |
| `LiftedInstructions` | `LiftedInstruction[]` | Array of lifted instructions with their statements |
| `Terminator` | `Stmt` | The terminating statement (Jmp, CJmp, InterJmp, etc.) |
| `LabelMap` | `ImmutableDictionary<Label, ProgramPoint>` | Intra-instruction label targets |
| `DominatingJumpTableEntry` | `(Addr * int) option` | Jump table entry that dominates this block |
| `Cut(Addr)` | `LowUIRBasicBlock * LowUIRBasicBlock` | Splits the block at a given address |

**Sources:** [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:94-151]()

### LiftedInstruction Structure

Each `LiftedInstruction` contains:
- **Original**: The original `IInstruction` object
- **Stmts**: Array of lifted `LowUIR.Stmt` statements
- **BBLAddr**: The address of the basic block containing this instruction

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:120-133]()

---

## SSABasicBlock Structure

The `SSABasicBlock` type represents a basic block in Static Single Assignment form, created during SSA transformation.

### SSA vs LowUIR Comparison

```mermaid
graph LR
    subgraph "LowUIRBasicBlock"
        LUBB_Content["LiftedInstruction[]<br/>Each contains:<br/>- Original IInstruction<br/>- LowUIR.Stmt[]<br/>- BBLAddr"]
        LUBB_Labels["LabelMap<br/>ImmutableDictionary"]
        LUBB_Terminator["Terminator<br/>LowUIR.Stmt"]
    end
    
    subgraph "SSABasicBlock"
        SSABB_Content["(ProgramPoint * SSA.Stmt)[]<br/>Flat array of statements"]
        SSABB_Phi["Phi functions<br/>at block entry"]
        SSABB_Dom["ImmDominator<br/>IVertex&lt;SSABasicBlock&gt;"]
        SSABB_Frontier["DomFrontier<br/>IVertex list"]
    end
    
    LUBB_Content --> |"SSA Transformation"| SSABB_Content
    LUBB_Labels -.-> |"Intra-block flow"| SSABB_Content
    LUBB_Terminator --> SSABB_Content
    SSABB_Content --> SSABB_Phi
    SSABB_Content --> SSABB_Dom
    SSABB_Content --> SSABB_Frontier
```

**Sources:** [src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs:36-42](), [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:35-36]()

### Key Differences

| Aspect | LowUIRBasicBlock | SSABasicBlock |
|--------|------------------|---------------|
| **Statement Format** | `LiftedInstruction[]` containing `Stmt[]` | Flat `(ProgramPoint * SSA.Stmt)[]` |
| **Variables** | Original register/temporary names | SSA variables with unique identifiers |
| **Phi Functions** | Not present | Present at block entry via `PrependPhi()` |
| **Dominance Info** | Not stored | Stores `ImmDominator` and `DomFrontier` |
| **Creation** | Created by `BBLFactory` | Created during SSA transformation |

**Sources:** [src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs:36-95](), [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:34-151]()

---

## Block Splitting and Overlap Handling

The `BBLFactory` handles overlapping basic blocks by splitting them when necessary.

### Overlap Detection and Splitting

```mermaid
graph TB
    subgraph "Initial State"
        Leaders["Sorted Leader Addresses:<br/>0x1000, 0x1003, 0x1008"]
        BBL1["BBL @ 0x1000<br/>Instructions at:<br/>0x1000, 0x1003, 0x1008"]
        BBL2["BBL @ 0x1003<br/>Instructions at:<br/>0x1003, 0x1008, 0x100A"]
    end
    
    subgraph "findOverlappingLeader()"
        CheckRange["Check if leader in<br/>current BBL range"]
        CheckInstruction["isInstructionAddress()<br/>Check instruction-level overlap"]
        Decision{"Overlap<br/>type?"}
    end
    
    subgraph "commit()"
        Split["Cut() current BBL<br/>at overlap point"]
        UpdateCache["Update bbls cache:<br/>- First part at original PPoint<br/>- Second part at overlap PPoint"]
        TrackEdge["Add (currPPoint, nextPPoint)<br/>to dividedEdges"]
    end
    
    Leaders --> CheckRange
    BBL1 --> CheckRange
    BBL2 --> CheckRange
    CheckRange --> CheckInstruction
    CheckInstruction --> Decision
    Decision --> |"Instruction-level"| Split
    Decision --> |"BBL-level only"| Skip["Skip (keep separate)"]
    Split --> UpdateCache
    UpdateCache --> TrackEdge
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:267-296](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:299-316]()

### Overlap Policy

The factory implements a specific policy regarding instruction-level overlaps:

**No Splitting for Instruction-Level Overlaps**: If two basic blocks share instructions but start at different addresses, they are *not* split. This design decision prevents bogus edges that could interfere with jump table analysis.

**Example Scenario**:
- BBL_1 at address 0x1: instructions (i_1, i_3, i_5)
- BBL_2 at address 0x2: instructions (i_2, i_3, i_5)
- If i_5 is an indirect jump (e.g., `jmp rcx`), splitting at i_3 would introduce a bogus edge reaching the jump instruction
- By keeping the blocks separate, dataflow analysis can correctly detect the jump table

**Splitting for BBL-Level Overlaps**: If a leader address falls within another basic block's range *at an instruction boundary*, the block is split using the `Cut()` method.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:271-296]()

---

## Abstract Basic Blocks

Both `LowUIRBasicBlock` and `SSABasicBlock` support abstract blocks for representing external function calls.

### Abstract Block Creation

```mermaid
graph TB
    subgraph "Function Call Site"
        CallInstr["Call instruction<br/>at callsite address"]
    end
    
    subgraph "FunctionAbstraction"
        EntryPoint["EntryPoint: Addr"]
        UnwindingBytes["UnwindingBytes: int"]
        Rundown["Rundown: Stmt[]<br/>(summary statements)"]
        IsExternal["IsExternal: bool"]
        ReturningStatus["ReturningStatus:<br/>NoRet/NotNoRet/ConditionalNoRet"]
    end
    
    subgraph "Abstract BasicBlock"
        AbstractBBL["LowUIRBasicBlock.CreateAbstract()<br/>or<br/>SSABasicBlock.CreateAbstract()"]
        EmptyInstrs["liftedInss = [||]"]
        RundownStmts["Stores Rundown<br/>as block content"]
    end
    
    CallInstr --> FunctionAbstraction
    FunctionAbstraction --> AbstractBBL
    EntryPoint --> AbstractBBL
    Rundown --> RundownStmts
    AbstractBBL --> EmptyInstrs
    AbstractBBL --> RundownStmts
```

**Sources:** [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:163-164](), [src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs:110-112](), [src/MiddleEnd/ControlFlowGraph/FunctionAbstraction.fs:32-49]()

### Abstract Block Properties

Abstract blocks represent function calls where the actual function body is not analyzed (e.g., library functions). They provide:

- **IsAbstract**: Returns `true` for abstract blocks
- **AbstractContent**: Returns the `FunctionAbstraction` containing the function summary
- **Rundown**: A summarized sequence of statements representing the function's effect
- **ReturningStatus**: Indicates if the function returns or not (used in no-return analysis)

Attempting to access regular properties (like `Range` or `LiftedInstructions`) on abstract blocks raises `AbstractBlockAccessException`.

**Sources:** [src/MiddleEnd/ControlFlowGraph/LowUIRBasicBlock.fs:104-108](), [src/MiddleEnd/ControlFlowGraph/SSABasicBlock.fs:66-74]()

---

## BBLFactory Public API

The `BBLFactory` provides several methods for basic block access and scanning.

### Method Summary

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ScanBBLs(addrs, allowOverlap)` | `Task<Result<List<...>>>` | Scans and creates basic blocks from given addresses asynchronously |
| `TryFind(ppoint)` | `Result<LowUIRBasicBlock>` | Attempts to find a cached basic block at the program point |
| `Find(ppoint)` | `LowUIRBasicBlock` | Retrieves a cached basic block (throws if not found) |
| `Contains(ppoint)` | `bool` | Checks if a basic block exists at the program point |
| `PeekBBL(addr)` | `Result<IInstruction list>` | Parses instructions at address without caching |
| `Count` | `int` | Returns the number of cached basic blocks |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:319-390]()

### ScanBBLs Parameters

- **addrs**: Array of starting addresses to scan from
- **allowOverlap** (optional, default: false): When `true`, prevents block splitting and allows overlapping basic blocks (useful for EVM analysis)

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:333-342]()

---

## Statement Validation

During debug builds, the factory validates lifted statements to ensure correct structure.

### Validation Checks

```mermaid
graph TB
    subgraph "hasProperISMark()"
        CheckFirst["Check stmts[0]"]
        ISMark{"Is ISMark?"}
    end
    
    subgraph "hasProperTerminator()"
        CheckLast["Check stmts[last]"]
        IsTerminator{"Is Jmp/CJmp/<br/>InterJmp/InterCJmp?"}
        CheckIEMark{"Is IEMark?"}
        CheckSecondLast["Check stmts[last-1]"]
    end
    
    subgraph "liftAndFill()"
        Lift["LiftingUnit.LiftInstruction()"]
        Optimize["blkOptimizer.Optimize()"]
        Assert1["assert hasProperISMark"]
        Assert2["assert hasProperTerminator"]
        Store["Store in LiftedInstruction"]
    end
    
    Lift --> Optimize
    Optimize --> Assert1
    Assert1 --> CheckFirst
    CheckFirst --> ISMark
    Assert1 --> Assert2
    Assert2 --> CheckLast
    CheckLast --> IsTerminator
    CheckLast --> CheckIEMark
    CheckIEMark --> CheckSecondLast
    Assert2 --> Store
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:101-117](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:126-129]()

The validation ensures:
1. **ISMark Presence**: Every lifted instruction's statement array begins with an `ISMark` (Instruction Start Mark)
2. **Terminator Presence**: The last statement (or second-to-last if `IEMark` is present) is a valid terminator: `Jmp`, `CJmp`, `InterJmp`, or `InterCJmp`

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:101-117]()

---

## Performance Considerations

The `BBLFactory` design incorporates several performance optimizations:

1. **Memoization**: Basic blocks are cached in `ConcurrentDictionary` to avoid re-parsing and re-lifting
2. **Concurrent Processing**: Uses `BufferBlock<T>` for producer-consumer parallelism
3. **Thread-Safe Operations**: `ConcurrentDictionary` for `interLeaders` and `bbls` allows safe concurrent access
4. **Lazy Leader Detection**: Inter-instruction leaders are detected incrementally during parsing
5. **Task-Based Async**: `instrProducer` and `bblLifter` run as async tasks for non-blocking operation

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:46-48](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:83-99](), [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:238-260]()

---

## Integration with CFG Recovery

The `BBLFactory` is used by the CFG recovery system (see [CFG Recovery System](#4.1)) as part of the builder architecture:

1. **CFG Builder** creates a `BBLFactory` for its function
2. **CFGAction** processing triggers `ScanBBLs()` with initial addresses
3. **BBLFactory** parses, lifts, and caches basic blocks
4. **CFG Builder** retrieves blocks via `TryFind()` and constructs edges
5. **Divided edges** (from block splitting) are used to update the CFG structure

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/BBLFactory.fs:333-342]()

---

# Page: DataFlow Analysis Framework

# DataFlow Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



The DataFlow Analysis Framework provides the foundational infrastructure for performing abstract interpretation-based program analyses in B2R2. It implements sparse dataflow analysis algorithms that operate on both LowUIR and SSA control flow graphs, supporting various analyses including constant propagation, stack pointer tracking, and untouched value analysis.

This page describes the framework architecture, core abstractions, and computation algorithms. For specific analysis implementations, see [Constant Propagation](#4.3.1), [SSA Transformation](#4.3.2), and [Analysis Strategies](#4.3.3). For CFG construction that uses these analyses, see [CFG Recovery System](#4.1).

## Framework Architecture

The DataFlow Analysis Framework is structured in three layers: **Core Abstractions** (VarPoint, domains, lattices), **Computation Engines** (sparse dataflow algorithms), and **Concrete Analyses** (specific analysis implementations).

```mermaid
graph TB
    subgraph "Core Abstractions"
        VarPoint["VarPoint<br/>Variable at program point"]
        VarKind["VarKind<br/>Regular | Temporary<br/>Memory | StackLocal"]
        Domains["Abstract Domains<br/>ConstantDomain<br/>StackPointerDomain<br/>UntouchedValueDomain<br/>VarDefDomain"]
        Lattice["ILattice<br/>Bottom, Join, Subsume"]
        
        VarPoint --> VarKind
        Domains --> Lattice
    end
    
    subgraph "Computation Engines"
        IDataFlowComputable["IDataFlowComputable<br/>Compute(cfg) interface"]
        LowUIREngine["LowUIRSparseDataFlow<br/>Sparse analysis for LowUIR"]
        SSAEngine["SSASparseDataFlow<br/>Sparse analysis for SSA"]
        Scheme["IScheme<br/>EvalExpr transfer function"]
        State["State<br/>UseDefMap, DomainSubState"]
        
        IDataFlowComputable --> LowUIREngine
        IDataFlowComputable --> SSAEngine
        LowUIREngine --> Scheme
        SSAEngine --> Scheme
        LowUIREngine --> State
        SSAEngine --> State
    end
    
    subgraph "Concrete Analyses: LowUIR"
        CP["ConstantPropagation"]
        SPP["StackPointerPropagation"]
        UVA["UntouchedValueAnalysis"]
        
        CP --> IDataFlowComputable
        SPP --> IDataFlowComputable
        UVA --> IDataFlowComputable
    end
    
    subgraph "Concrete Analyses: SSA"
        SSACP["SSAConstantPropagation"]
        SSASPP["SSAStackPointerPropagation"]
        SSAUVA["SSAUntouchedValueAnalysis"]
        
        SSACP --> IDataFlowComputable
        SSASPP --> IDataFlowComputable
        SSAUVA --> IDataFlowComputable
    end
    
    VarPoint --> State
    Domains --> State
    Lattice --> Scheme
    
    CP --> LowUIREngine
    SPP --> LowUIREngine
    UVA --> LowUIREngine
    
    SSACP --> SSAEngine
    SSASPP --> SSAEngine
    SSAUVA --> SSAEngine
```

**Framework Architecture Diagram**: Shows the three-layer structure with core abstractions, computation engines, and concrete analyses for both LowUIR and SSA forms.

Sources: [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj:1-44](), [src/MiddleEnd/DataFlow/VarPoint.fs:1-67](), [src/MiddleEnd/DataFlow/IDataFlowComputable.fs]()

## VarPoint System

The **VarPoint** represents a variable at a specific program point, forming the foundation for sparse dataflow analysis. Each VarPoint combines a `ProgramPoint` (address and position) with a `VarKind` that classifies the variable type.

### VarPoint and VarKind Types

```mermaid
graph LR
    subgraph "VarPoint Structure"
        VP["VarPoint"]
        PP["ProgramPoint<br/>Address + Position"]
        VK["VarKind"]
        
        VP --> PP
        VP --> VK
    end
    
    subgraph "VarKind Variants"
        Regular["Regular(RegisterID)<br/>Hardware register"]
        Temporary["Temporary(int)<br/>IR temporary variable"]
        Memory["Memory(Addr option)<br/>Memory instance"]
        StackLocal["StackLocal(int)<br/>Stack frame offset"]
        
        VK --> Regular
        VK --> Temporary
        VK --> Memory
        VK --> StackLocal
    end
    
    subgraph "Conversion Functions"
        ofIRExpr["VarKind.ofIRExpr<br/>LowUIR.Expr → VarKind"]
        ofSSAVarKind["VarKind.ofSSAVarKind<br/>SSA.VariableKind → VarKind"]
        
        ofIRExpr --> VK
        ofSSAVarKind --> VK
    end
```

**VarPoint Type System**: Illustrates how variables are tracked at specific program points with different kind classifications.

| VarKind | Description | Usage |
|---------|-------------|-------|
| `Regular(RegisterID)` | Hardware register (e.g., `RAX`, `ESP`) | Track register values across instructions |
| `Temporary(int)` | IR-level temporary variable | Track intermediate computation results |
| `Memory(Addr option)` | Memory location, optionally at constant address | Track memory state and stack accesses |
| `StackLocal(int)` | Stack frame variable at offset | Track local variables and parameters |

Sources: [src/MiddleEnd/DataFlow/VarPoint.fs:30-67]()

### VarKind Conversion

The framework provides conversion functions to map between different variable representations:

- **`VarKind.ofIRExpr`** [src/MiddleEnd/DataFlow/VarPoint.fs:50-54](): Converts `LowUIR.Expr` (`Var`, `TempVar`) to `VarKind`
- **`VarKind.ofSSAVarKind`** [src/MiddleEnd/DataFlow/VarPoint.fs:56-61](): Converts `SSA.VariableKind` (`RegVar`, `TempVar`, `StackVar`) to `VarKind`

## Abstract Domains and Lattices

Abstract domains define the abstract values that dataflow analyses track, organized as lattices for abstract interpretation. Each domain implements the **ILattice** interface with `Bottom`, `Join`, and `Subsume` operations.

### Domain Hierarchy

```mermaid
graph TB
    ILattice["ILattice&lt;T&gt;<br/>Bottom: T<br/>Join: T * T → T<br/>Subsume: T * T → bool"]
    
    subgraph "Abstract Domains"
        ConstantDomain["ConstantDomain.Lattice<br/>Undef | Const(BitVector)<br/>| NotAConst"]
        StackPointerDomain["StackPointerDomain.Lattice<br/>Undef | ConstSP(BitVector)<br/>| NotConstSP"]
        UntouchedValueDomain["UntouchedValueDomain.Lattice<br/>Undef | Untouched(Tag)<br/>| Touched"]
        VarDefDomain["VarDefDomain.Lattice<br/>Undefined | Defined<br/>| MayDefined"]
    end
    
    subgraph "Domain Operations"
        Const_ops["ConstantDomain ops:<br/>add, sub, mul, div, shl<br/>and, or, xor, concat<br/>signExt, zeroExt, extract"]
        SP_ops["StackPointerDomain ops:<br/>add, sub, and"]
        UV_ops["UntouchedValueDomain ops:<br/>join, subsume"]
    end
    
    ILattice --> ConstantDomain
    ILattice --> StackPointerDomain
    ILattice --> UntouchedValueDomain
    ILattice --> VarDefDomain
    
    ConstantDomain --> Const_ops
    StackPointerDomain --> SP_ops
    UntouchedValueDomain --> UV_ops
```

**Abstract Domain Hierarchy**: Shows the lattice structure and operations for different abstract domains.

Sources: [src/MiddleEnd/DataFlow/ConstantDomain.fs](), [src/MiddleEnd/DataFlow/StackPointerDomain.fs](), [src/MiddleEnd/DataFlow/UntouchedValueDomain.fs](), [src/MiddleEnd/DataFlow/VarDefDomain.fs]()

### Lattice Structure

Each abstract domain forms a lattice with three key operations:

| Operation | Purpose | Example (ConstantDomain) |
|-----------|---------|--------------------------|
| `Bottom` | Initial/undefined value | `Undef` |
| `Join(a, b)` | Merge values from different paths | `Const(5)` ⊔ `Const(5)` = `Const(5)` <br/> `Const(5)` ⊔ `Const(7)` = `NotAConst` |
| `Subsume(a, b)` | Check if `a` is more precise than `b` | `Undef` ⊑ `Const(5)` ⊑ `NotAConst` |

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:133-137](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:85-89]()

## Sparse Dataflow Computation

The framework implements **sparse dataflow analysis** using Static Single Assignment (SSA) properties to efficiently propagate information. Two computation engines are provided: `LowUIRSparseDataFlow` for pre-SSA CFGs and `SSASparseDataFlow` for SSA CFGs.

### LowUIR Sparse Dataflow

```mermaid
graph TB
    subgraph "Input"
        LowUIRCFG["LowUIRCFG<br/>Control flow graph"]
        Analysis["Concrete Analysis<br/>(e.g., ConstantPropagation)"]
    end
    
    subgraph "State Components"
        UseDefMap["UseDefMap<br/>VarPoint → DefVarPoint"]
        DomainSubState["DomainSubState<br/>DefVarPoint → AbstractValue"]
        PerVertexDefs["PerVertexIncomingDefs<br/>Vertex → (VarKind → DefVarPoint)"]
        Worklist["Worklist<br/>Pending VarPoints"]
    end
    
    subgraph "Computation"
        Init["Initialize:<br/>- Create def sites<br/>- Build use-def chains"]
        Iterate["Iterate:<br/>- Dequeue VarPoint<br/>- Evaluate expression<br/>- Update abstract value<br/>- Propagate to uses"]
        Fixpoint["Fixpoint:<br/>Worklist empty"]
    end
    
    subgraph "Scheme Interface"
        EvalExpr["IScheme.EvalExpr<br/>(pp, expr) → AbstractValue"]
    end
    
    LowUIRCFG --> Init
    Analysis --> EvalExpr
    
    Init --> UseDefMap
    Init --> DomainSubState
    Init --> PerVertexDefs
    Init --> Worklist
    
    UseDefMap --> Iterate
    DomainSubState --> Iterate
    Worklist --> Iterate
    
    Iterate --> EvalExpr
    EvalExpr --> DomainSubState
    
    Iterate --> Fixpoint
    Fixpoint --> DomainSubState
```

**LowUIR Sparse Dataflow Algorithm**: Shows the state structure and iteration process for sparse analysis on LowUIR CFGs.

The `LowUIRSparseDataFlow.State` class [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs]() maintains:

- **UseDefMap**: Maps each `VarPoint` (use) to its defining `VarPoint` (def)
- **DomainSubState**: Maps each defining `VarPoint` to its abstract value
- **PerVertexIncomingDefs**: Per-vertex mapping from `VarKind` to incoming definitions for PHI-like joins
- **Worklist**: Queue of `VarPoints` requiring re-evaluation

Sources: [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs]()

### SSA Sparse Dataflow

```mermaid
graph TB
    subgraph "Input"
        SSACFG["SSACFG<br/>SSA control flow graph"]
        Analysis["SSA Analysis<br/>(e.g., SSAConstantPropagation)"]
    end
    
    subgraph "State Components"
        RegValues["RegValues<br/>Variable → AbstractValue"]
        MemValues["MemValues<br/>(MemVar, Addr) → AbstractValue"]
        ExecutableEdges["ExecutableEdges<br/>Set of reachable edges"]
        Worklist["SSAWorkList<br/>- FlowWorklist (edges)<br/>- SSAWorklist (stmts)"]
    end
    
    subgraph "Computation"
        Init["Initialize:<br/>- Mark entry executable<br/>- Init stack pointer"]
        ProcessEdge["Process Edge:<br/>- Mark edge executable<br/>- Add dest block"]
        ProcessStmt["Process Stmt:<br/>- Transfer function<br/>- Evaluate expression<br/>- Update values"]
        Fixpoint["Fixpoint:<br/>Both worklists empty"]
    end
    
    subgraph "Scheme Interface"
        Transfer["IScheme.Transfer<br/>(stmt, cfg, blk)"]
        EvalExpr2["IScheme.EvalExpr<br/>(expr) → AbstractValue"]
    end
    
    SSACFG --> Init
    Analysis --> Transfer
    Analysis --> EvalExpr2
    
    Init --> RegValues
    Init --> MemValues
    Init --> ExecutableEdges
    Init --> Worklist
    
    Worklist --> ProcessEdge
    Worklist --> ProcessStmt
    
    ProcessEdge --> ExecutableEdges
    ProcessStmt --> Transfer
    Transfer --> EvalExpr2
    EvalExpr2 --> RegValues
    EvalExpr2 --> MemValues
    
    ProcessEdge --> Fixpoint
    ProcessStmt --> Fixpoint
    Fixpoint --> RegValues
    Fixpoint --> MemValues
```

**SSA Sparse Dataflow Algorithm**: Shows the flow-sensitive analysis on SSA form with executable edges tracking.

The `SSASparseDataFlow.State` class [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs]() implements a **sparse conditional constant propagation** algorithm with:

- **RegValues**: Maps `Variable` to abstract values
- **MemValues**: Maps memory locations to abstract values
- **ExecutableEdges**: Tracks reachable CFG edges for flow-sensitive analysis
- **Dual Worklists**: `FlowWorklist` for edges, `SSAWorklist` for statements

Sources: [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs]()

## Concrete Analysis Implementations

The framework supports both LowUIR-based and SSA-based analyses through the `IDataFlowComputable` interface.

### IDataFlowComputable Interface

```mermaid
graph LR
    IDataFlowComputable["IDataFlowComputable<br/>&lt;VarPoint, Lattice,<br/>State, BasicBlock&gt;"]
    Compute["Compute(cfg) → State"]
    
    subgraph "LowUIR Analyses"
        ConstProp["ConstantPropagation<br/>(hdl, vertices)"]
        StackPtrProp["StackPointerPropagation<br/>(hdl, vertices)"]
        UntouchedVal["UntouchedValueAnalysis<br/>(hdl, vertices)"]
    end
    
    subgraph "SSA Analyses"
        SSAConstProp["SSAConstantPropagation<br/>(hdl)"]
        SSAStackPtrProp["SSAStackPointerPropagation<br/>(hdl)"]
        SSAUntouchedVal["SSAUntouchedValueAnalysis<br/>(hdl)"]
    end
    
    IDataFlowComputable --> Compute
    
    ConstProp --> IDataFlowComputable
    StackPtrProp --> IDataFlowComputable
    UntouchedVal --> IDataFlowComputable
    
    SSAConstProp --> IDataFlowComputable
    SSAStackPtrProp --> IDataFlowComputable
    SSAUntouchedVal --> IDataFlowComputable
```

**Concrete Analysis Implementations**: Shows how different analyses implement the common interface.

Sources: [src/MiddleEnd/DataFlow/IDataFlowComputable.fs]()

### Analysis Instantiation Pattern

Each analysis follows a consistent instantiation pattern [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-161]():

1. **Define evaluation function**: `evaluateExpr` that maps expressions to abstract values
2. **Create lattice instance**: Implements `ILattice<T>` with domain operations
3. **Create scheme instance**: Implements `IScheme<T>` with `EvalExpr` transfer function
4. **Create state instance**: Instantiates `LowUIRSparseDataFlow.State<T>` or `SSASparseDataFlow.State<T>`
5. **Implement interface**: `IDataFlowComputable.Compute` calls the sparse dataflow engine

Example for `ConstantPropagation` [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]():

```
type ConstantPropagation(hdl, vs) =
  let rec evaluateExpr state pp e = ... (* evaluate expressions *)
  
  let lattice =
    { new ILattice<ConstantDomain.Lattice> with
        member _.Bottom = ConstantDomain.Undef
        member _.Join(a, b) = ConstantDomain.join a b
        member _.Subsume(a, b) = ConstantDomain.subsume a b }
  
  let rec scheme =
    { new LowUIRSparseDataFlow.IScheme<ConstantDomain.Lattice> with
        member _.EvalExpr(pp, expr) = evaluateExpr state pp expr }
  
  and state = ConstantPropagationState(hdl, lattice, scheme)
  
  interface IDataFlowComputable<...> with
    member _.Compute cfg = LowUIRSparseDataFlow.compute cfg state
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:42-110](), [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:34-100]()

## LowUIR vs SSA Analysis Comparison

The framework provides parallel implementations for LowUIR and SSA forms, each optimized for their respective representations.

| Aspect | LowUIR Analysis | SSA Analysis |
|--------|-----------------|--------------|
| **CFG Type** | `LowUIRCFG` with `LowUIRBasicBlock` | `SSACFG` with `SSABasicBlock` |
| **Variable Representation** | `VarPoint` (program point + kind) | `SSA.Variable` (kind + identifier) |
| **Use-Def Tracking** | Explicit `UseDefMap` built during analysis | Implicit in SSA form via identifiers |
| **PHI Handling** | Manual join at merge points via `PerVertexIncomingDefs` | Explicit PHI nodes in statements |
| **Memory Model** | Stack locals via `StackPointerDomain` evaluation | Promoted to `StackVar` during SSA lifting |
| **Flow Sensitivity** | Basic block level | Statement level with `ExecutableEdges` |
| **Example Classes** | `ConstantPropagation` [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]() | `SSAConstantPropagation` [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]() |

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]()

## Integration with CFG Recovery

Dataflow analyses integrate tightly with CFG recovery to resolve indirect jumps, detect jump tables, and identify non-returning functions.

```mermaid
graph TB
    subgraph "CFG Recovery"
        CFGBuilder["CFGBuilder<br/>Building CFG"]
        ExpandCFG["ExpandCFG Action<br/>Process indirect branch"]
        MakeCall["MakeCall Action<br/>Process function call"]
    end
    
    subgraph "Dataflow Analyses"
        CP["ConstantPropagation<br/>Resolve jump targets"]
        SPP["StackPointerPropagation<br/>Identify stack locals"]
        UVA["UntouchedValueAnalysis<br/>Track parameter flow"]
        JTA["JmpTableAnalysis<br/>Detect switch statements"]
    end
    
    subgraph "Analysis Applications"
        ResolveIndirect["Resolve Indirect Jump<br/>Evaluate jump expression"]
        DetectJumpTable["Detect Jump Table<br/>Symbolic expansion"]
        ComputeNoRet["Compute NoRet Status<br/>Conditional analysis"]
    end
    
    CFGBuilder --> CP
    CFGBuilder --> SPP
    
    ExpandCFG --> CP
    ExpandCFG --> JTA
    
    MakeCall --> UVA
    MakeCall --> CP
    
    CP --> ResolveIndirect
    JTA --> DetectJumpTable
    UVA --> ComputeNoRet
    
    ResolveIndirect --> CFGBuilder
    DetectJumpTable --> CFGBuilder
    ComputeNoRet --> CFGBuilder
```

**Dataflow Integration in CFG Recovery**: Shows how analyses support CFG construction decisions.

### Constant Propagation for Indirect Jumps

The `CFGRecovery` strategy [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:56-60]() uses constant propagation to resolve indirect branch targets:

1. Find the indirect branch expression from the LowUIR CFG
2. Evaluate the expression using the constant propagation state
3. If the result is a constant, resolve to a concrete target address
4. Otherwise, attempt jump table analysis via symbolic expansion

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:56-341]()

### UntouchedValueAnalysis for Non-Returning Functions

The `CondAwareNoretAnalysis` [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:117-191]() uses untouched value analysis to identify conditionally non-returning functions:

1. Compute `UntouchedValueAnalysis` on the function's CFG
2. At each call site, check if function parameters are untouched (passed through)
3. If a callee is conditionally non-returning based on parameter `n`, check if the caller's parameter `m` is untouched and maps to `n`
4. Propagate the conditional non-returning status with parameter mapping

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-291]()

## Integration with SSA Transformation

Dataflow analyses are essential for SSA transformation, particularly for stack variable promotion and frame distance calculation.

```mermaid
graph TB
    subgraph "SSA Lifting Pipeline"
        ConvertToSSA["convertToSSA<br/>Lift LowUIR to SSA"]
        UpdatePhis1["updatePhis<br/>Place PHI nodes, rename vars"]
        Promote["promote<br/>Stack promotion"]
        UpdatePhis2["updatePhis<br/>Re-run after promotion"]
    end
    
    subgraph "Stack Promotion"
        SSAStkPtrProp["SSAStackPointerPropagation<br/>Compute SP values"]
        MemStoreReplace["Replace Store<br/>Memory → StackVar"]
        LoadReplace["Replace Load<br/>Memory → StackVar"]
    end
    
    subgraph "Callback Integration"
        ISSAVertexCallback["ISSAVertexCallback<br/>OnVertexCreation"]
        UpdateFrameDistance["Update Frame Distance<br/>At abstract vertices"]
    end
    
    ConvertToSSA --> UpdatePhis1
    UpdatePhis1 --> Promote
    
    Promote --> SSAStkPtrProp
    SSAStkPtrProp --> MemStoreReplace
    SSAStkPtrProp --> LoadReplace
    
    MemStoreReplace --> UpdatePhis2
    LoadReplace --> UpdatePhis2
    
    ConvertToSSA --> ISSAVertexCallback
    ISSAVertexCallback --> SSAStkPtrProp
    SSAStkPtrProp --> UpdateFrameDistance
```

**Dataflow in SSA Transformation**: Shows how stack pointer propagation enables stack promotion and frame distance calculation.

### Stack Promotion Process

The `promote` function [src/MiddleEnd/SSA/SSALifterFactory.fs:372-381]() uses `SSAStackPointerPropagation` to convert memory operations to stack variables:

1. **Compute stack pointer values**: Run `SSAStackPointerPropagation.Compute` on SSACFG
2. **Evaluate memory addresses**: For each `Store` and `Load`, evaluate the address expression
3. **Detect constant stack offsets**: If address = `ConstSP(addr)`, compute frame offset
4. **Replace with StackVar**: Replace `Store(MemVar, addr, src)` with `Def(StackVar(offset), src)` and `Load(MemVar, addr)` with `Var(StackVar(offset))`
5. **Re-run PHI placement**: Call `updatePhis` to handle new `StackVar` definitions

Sources: [src/MiddleEnd/SSA/SSALifterFactory.fs:329-393]()

### Frame Distance Calculation

The `ISSAVertexCallback` interface [src/MiddleEnd/SSA/ISSAVertexCallback.fs:31-41]() allows custom processing during SSA vertex creation. The `SSALifter` strategy [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-92]() uses this to compute frame distances at call sites:

1. **Identify abstract vertices**: Abstract vertices represent function calls
2. **Find stack pointer reaching definition**: Locate the last definition of the stack pointer variable reaching the call
3. **Evaluate stack pointer value**: Use the `SSASparseDataFlow.State<StackPointerDomain.Lattice>` to get the abstract value
4. **Compute frame distance**: If `ConstSP(bv)`, calculate offset from initial stack pointer
5. **Update IntraCallTable**: Store frame distance for the call site

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-92](), [src/MiddleEnd/SSA/ISSAVertexCallback.fs:31-41]()

## Usage Examples

### Example 1: Running Constant Propagation

```
// On LowUIR CFG
let hdl = BinHandle.Init(...)
let cfg: LowUIRCFG = ...
let cp = ConstantPropagation(hdl, cfg.Vertices)
let dfa = cp :> IDataFlowComputable<_, _, _, _>
let state = dfa.Compute cfg

// Query constant value at a program point
let pp = ProgramPoint(0x401000UL, 0)
let varKind = Regular(raxRegId)
let vp = { ProgramPoint = pp; VarKind = varKind }
match state.UseDefMap.TryGetValue vp with
| true, defVp -> 
    let absValue = state.DomainSubState.GetAbsValue defVp
    // absValue : ConstantDomain.Lattice (Undef | Const | NotAConst)
| false, _ -> ()
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161]()

### Example 2: Running SSA Constant Propagation

```
// On SSA CFG
let hdl = BinHandle.Init(...)
let ssaCFG: SSACFG = ...
let ssaCP = SSAConstantPropagation(hdl)
let dfa = ssaCP :> IDataFlowComputable<_, _, _, _>
let state = dfa.Compute ssaCFG

// Query constant value for an SSA variable
let var = { Kind = RegVar(64<rt>, raxRegId, "RAX"); Identifier = 5 }
let absValue = state.GetRegValue var
// absValue : ConstantDomain.Lattice
```

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:123-128]()

### Example 3: Jump Table Detection with Symbolic Expansion

The `JmpTableAnalysis` [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]() demonstrates advanced usage:

1. **Find indirect branch expression**: Extract jump expression from SSA CFG
2. **Symbolic expansion**: Recursively substitute SSA definitions up to depth limit
3. **Pattern matching**: Detect `base + Load(table_addr + index * entry_size)` pattern
4. **Constant folding**: Use constant propagation to evaluate sub-expressions
5. **Validation**: Verify table address is in valid section

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]()

## State Management and Querying

### LowUIR State Querying

The `LowUIRSparseDataFlow.State<T>` class provides several query methods:

| Method | Purpose | Example |
|--------|---------|---------|
| `GetAbsValue(vp)` | Get abstract value for a `VarPoint` | Used to query constant values |
| `EvaluateStackPointerExpr(pp, expr)` | Evaluate expression in `StackPointerDomain` | Used to resolve stack offsets |
| `TryGetSSADef(var)` | Get SSA-style definition for variable | Used in `JmpTableAnalysis` |
| `GetTerminatorInSSA(vertex)` | Get terminator statement in SSA form | Used to find jump expressions |
| `MarkVertexAsPending(v)` | Add vertex to worklist | Used to trigger re-analysis |
| `MarkVertexAsRemoval(v)` | Mark vertex for removal | Used when CFG changes |

Sources: [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs]()

### SSA State Querying

The `SSASparseDataFlow.State<T>` class provides:

| Method | Purpose |
|--------|---------|
| `GetRegValue(var)` | Get abstract value for SSA variable |
| `SetRegValue(var, value)` | Update abstract value |
| `GetMemValue(memVar, rt, addr)` | Get abstract value for memory location |
| `EvalExpr(expr)` | Evaluate SSA expression |
| `GetExecutedSources(cfg, blk, ids)` | Get executed PHI source identifiers for flow-sensitive analysis |
| `MarkSuccessorsExecutable(cfg, blk)` | Mark outgoing edges as executable |

Sources: [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs]()

## Summary

The DataFlow Analysis Framework provides:

1. **Unified abstractions** via `VarPoint`, `VarKind`, and abstract domains
2. **Efficient sparse algorithms** for both LowUIR and SSA representations
3. **Extensible lattice framework** for defining new analyses
4. **Tight integration** with CFG recovery and SSA transformation
5. **Multiple concrete analyses**: constant propagation, stack pointer propagation, untouched value analysis

The framework enables sophisticated program analyses essential for binary analysis tasks including indirect jump resolution, jump table detection, stack frame analysis, and non-returning function identification.

Sources: [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj:1-44](), [src/MiddleEnd/DataFlow/VarPoint.fs:1-67](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:1-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:1-128](), [src/MiddleEnd/SSA/SSALifterFactory.fs:1-425]()

---

# Page: Constant Propagation

# Constant Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



## Purpose and Scope

This document describes the constant propagation analysis system in B2R2, which tracks constant values through control flow graphs to enable indirect jump resolution, jump table detection, and other program analyses. Constant propagation operates on both LowUIR and SSA forms of the intermediate representation.

For information about the broader dataflow analysis framework, see [DataFlow Analysis Framework](#4.3). For SSA transformation, see [SSA Transformation](#4.3.2). For applications of constant propagation in jump table detection, see [Analysis Strategies](#4.3.3).

## Overview

Constant propagation is a sparse dataflow analysis that tracks constant values of variables and expressions throughout a function's control flow graph. B2R2 implements two variants:

1. **`ConstantPropagation`** - Operates on `LowUIRCFG`, using `VarPoint` as the analysis unit
2. **`SSAConstantPropagation`** - Operates on `SSACFG`, using `SSAVarPoint` with explicit variable versioning

Both implementations use the `ConstantDomain` abstract lattice to represent constant values, with three states: `Undef` (bottom), `Const` (constant value), and `NotAConst` (top). The analysis is **sparse**, meaning it only tracks variables that are actually defined, and **conditional**, meaning it respects control flow feasibility when computing values at Phi nodes.

**Key Applications:**
- Resolving indirect jumps during CFG recovery
- Detecting jump table patterns for switch statement analysis
- Supporting conditional non-returning function analysis
- Enabling stack pointer propagation and stack variable identification

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:1-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:1-128]()

## System Architecture

### Component Relationships

```mermaid
graph TB
    subgraph "Abstract Domains"
        ConstantDomain["ConstantDomain<br/>Undef | Const bv | NotAConst"]
        StackPointerDomain["StackPointerDomain<br/>For address computation"]
    end
    
    subgraph "LowUIR Analysis"
        CP["ConstantPropagation<br/>hdl, vertices"]
        CPState["ConstantPropagationState<br/>extends LowUIRSparseDataFlow.State"]
        CPScheme["IScheme implementation<br/>EvalExpr"]
        
        CP --> CPState
        CP --> CPScheme
        CPState --> ConstantDomain
        CPScheme --> CPState
    end
    
    subgraph "SSA Analysis"
        SSACP["SSAConstantPropagation<br/>hdl"]
        SSACPState["State<ConstantDomain.Lattice><br/>extends SSASparseDataFlow.State"]
        SSACPScheme["IScheme implementation<br/>Transfer, EvalExpr"]
        
        SSACP --> SSACPState
        SSACP --> SSACPScheme
        SSACPState --> ConstantDomain
        SSACPScheme --> SSACPState
    end
    
    subgraph "Dataflow Framework"
        LowUIRSDF["LowUIRSparseDataFlow<br/>compute function"]
        SSASDF["SSASparseDataFlow<br/>compute function"]
        IDataFlowComputable["IDataFlowComputable<br/>interface"]
        
        CP -.->|implements| IDataFlowComputable
        SSACP -.->|implements| IDataFlowComputable
        LowUIRSDF --> CPState
        SSASDF --> SSACPState
    end
    
    subgraph "Clients"
        CFGRecovery["CFGRecovery Strategy<br/>Resolves indirect jumps"]
        JmpTableAnalysis["JmpTableAnalysis<br/>Detects jump tables"]
        CondAwareNoret["CondAwareNoretAnalysis<br/>Tracks function arguments"]
        SSALifter["SSALifterFactory<br/>Stack promotion"]
    end
    
    CFGRecovery --> CP
    JmpTableAnalysis --> CP
    JmpTableAnalysis --> SSACP
    CondAwareNoret --> SSACP
    SSALifter --> SSACP
    
    CPState --> StackPointerDomain
```

**Diagram: Constant Propagation Architecture** - Shows the relationship between constant propagation implementations, abstract domains, the dataflow framework, and client analyses.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128](), [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj:1-44]()

### Analysis Interface

Both constant propagation variants implement the `IDataFlowComputable` interface:

```mermaid
graph LR
    subgraph "IDataFlowComputable Interface"
        Interface["IDataFlowComputable<br/>&lt;VarPointType, LatticeType,<br/>StateType, BasicBlockType&gt;"]
        ComputeMethod["Compute: CFG → State"]
    end
    
    subgraph "LowUIR Implementation"
        CPImpl["ConstantPropagation"]
        CPTypes["VarPoint,<br/>ConstantDomain.Lattice,<br/>ConstantPropagationState,<br/>LowUIRBasicBlock"]
        CPCompute["Compute:<br/>LowUIRSparseDataFlow.compute"]
    end
    
    subgraph "SSA Implementation"
        SSACPImpl["SSAConstantPropagation"]
        SSACPTypes["SSAVarPoint,<br/>ConstantDomain.Lattice,<br/>State&lt;ConstantDomain.Lattice&gt;,<br/>SSABasicBlock"]
        SSACPCompute["Compute:<br/>SSASparseDataFlow.compute"]
    end
    
    Interface --> ComputeMethod
    CPImpl -.->|implements| Interface
    SSACPImpl -.->|implements| Interface
    
    CPImpl --> CPTypes
    CPImpl --> CPCompute
    SSACPImpl --> SSACPTypes
    SSACPImpl --> SSACPCompute
```

**Diagram: IDataFlowComputable Implementation** - Shows how both constant propagation variants implement the generic dataflow computation interface with different type parameters.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:123-127](), [src/MiddleEnd/DataFlow/IDataFlowComputable.fs]()

## LowUIR Constant Propagation

### Class Structure

The `ConstantPropagation` class is defined at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-164]() with the following structure:

| Component | Type | Purpose |
|-----------|------|---------|
| Constructor parameters | `hdl: BinHandle, vs: vertices` | Binary handle for architecture info, initial vertices to analyze |
| `state` | `ConstantPropagationState` | Maintains VarPoint-to-constant mappings and worklist |
| `lattice` | `ILattice<ConstantDomain.Lattice>` | Defines join, subsumption operations |
| `scheme` | `LowUIRSparseDataFlow.IScheme` | Defines how to evaluate expressions |
| `evaluateExpr` | function | Recursively evaluates IR expressions to constants |

The state is initialized with all vertices marked as pending for analysis. The `MarkVertexAsPending` and `MarkVertexAsRemoval` methods allow incremental updates during CFG construction.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:79-161]()

### Expression Evaluation

The `evaluateExpr` function at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:86-131]() performs recursive evaluation:

```mermaid
graph TB
    Start["evaluateExpr(state, pp, expr)"]
    
    PCVar["PCVar?<br/>Return program counter"]
    Num["Num?<br/>Return literal value"]
    Var["Var/TempVar?<br/>Look up VarPoint"]
    Load["Load?<br/>Check stack pointer"]
    UnOp["UnOp?<br/>Evaluate operand"]
    BinOp["BinOp?<br/>Evaluate both operands"]
    RelOp["RelOp?<br/>Evaluate comparison"]
    Ite["Ite?<br/>Conditional expression"]
    Cast["Cast?<br/>Sign/Zero extension"]
    Extract["Extract?<br/>Bit extraction"]
    
    Start --> PCVar
    Start --> Num
    Start --> Var
    Start --> Load
    Start --> UnOp
    Start --> BinOp
    Start --> RelOp
    Start --> Ite
    Start --> Cast
    Start --> Extract
    
    Var --> LookupVP["evaluateVarPoint<br/>Check UseDefMap"]
    Load --> CheckSP["EvaluateStackPointerExpr<br/>Resolve stack address"]
    CheckSP --> StackLocal["ConstSP?<br/>Look up StackLocal VarPoint"]
    CheckSP --> NotConst["NotConstSP?<br/>Return NotAConst"]
    
    BinOp --> EvalOps["Evaluate e1, e2<br/>Apply evalBinOp"]
    UnOp --> EvalOp["Evaluate e<br/>Apply evalUnOp"]
    RelOp --> EvalRel["Evaluate e1, e2<br/>Apply evalRelOp"]
    Cast --> EvalCast["Evaluate e<br/>Apply evalCast"]
    
    EvalOps --> ConstResult["ConstantDomain result"]
    EvalOp --> ConstResult
    EvalRel --> ConstResult
    EvalCast --> ConstResult
    LookupVP --> ConstResult
    StackLocal --> ConstResult
    NotConst --> ConstResult
```

**Diagram: Expression Evaluation Flow** - Shows how different expression types are evaluated to constant values, with special handling for memory loads via stack pointer analysis.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:86-131]()

### Integration with Stack Pointer Analysis

Constant propagation integrates with `StackPointerPropagation` to resolve memory loads from the stack. When evaluating a `Load` expression at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:94-107]():

1. The address expression is evaluated via `state.EvaluateStackPointerExpr(pp, addr)`
2. If the result is `StackPointerDomain.ConstSP bv`, the address is converted to a stack frame offset
3. The constant value is looked up via `evaluateVarPoint state pp (StackLocal offset)`
4. Size adjustments are applied (zero-extend if result is smaller, extract if larger)

This allows constant propagation to track values stored on the stack, which is essential for analyzing functions that spill registers or pass arguments via the stack.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:94-107](), [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs]()

### Constant Domain Operations

The `ConstantPropagation` module at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:33-77]() provides evaluation functions for operators:

| Operation Category | Functions | Example Operations |
|-------------------|-----------|-------------------|
| Unary Operations | `evalUnOp` | NEG (negation), NOT (bitwise not) |
| Binary Operations | `evalBinOp` | ADD, SUB, MUL, DIV, SHL, SHR, AND, OR, XOR, CONCAT |
| Relational Operations | `evalRelOp` | EQ, NEQ, GT, GE, SGT, SGE, LT, LE, SLT, SLE |
| Cast Operations | `evalCast` | SignExt (sign extension), ZeroExt (zero extension) |

Each function delegates to the corresponding `ConstantDomain` operation, which implements the actual constant folding logic using `BitVector` operations.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:33-77]()

## SSA Constant Propagation

### Key Differences from LowUIR

The `SSAConstantPropagation` class at [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]() differs from the LowUIR variant in several ways:

1. **Variable Identification**: Uses SSA variables with explicit identifiers (`Variable.Identifier`)
2. **Phi Node Handling**: Evaluates Phi nodes by joining values from executed predecessors only
3. **Control Flow Awareness**: Uses `GetExecutedSources` to determine which CFG edges are feasible
4. **Memory Model**: Evaluates `Load` expressions by first evaluating the address to a constant, then looking up memory

### Scheme Implementation

```mermaid
graph TB
    subgraph "SSA Scheme Transfer Function"
        Transfer["Transfer(stmt, ssaCFG, blk)"]
        
        DefCase["Def(var, e)?"]
        PhiCase["Phi(var, srcIDs)?"]
        JmpCase["Jmp?"]
        IgnoreCase["LMark/ExternalCall/SideEffect"]
        
        Transfer --> DefCase
        Transfer --> PhiCase
        Transfer --> JmpCase
        Transfer --> IgnoreCase
        
        DefCase --> EvalDef["evalDef:<br/>SetRegValue(var, evalExpr e)"]
        PhiCase --> EvalPhi["evalPhi:<br/>GetExecutedSources<br/>Join values<br/>SetRegValue"]
        JmpCase --> EvalJmp["evalJmp:<br/>MarkSuccessorsExecutable"]
    end
    
    subgraph "State Operations"
        GetRegValue["GetRegValue(var)<br/>Look up constant for variable"]
        SetRegValue["SetRegValue(var, const)<br/>Update variable mapping"]
        GetExecutedSources["GetExecutedSources<br/>Filter by feasible edges"]
    end
    
    EvalDef --> SetRegValue
    EvalPhi --> GetExecutedSources
    EvalPhi --> GetRegValue
    EvalPhi --> SetRegValue
    EvalJmp --> MarkSuccessors["Mark successors as executable<br/>if condition evaluates to const"]
```

**Diagram: SSA Scheme Transfer Function** - Shows how different SSA statement types are processed during constant propagation, with special handling for Phi nodes and control flow.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:72-108]()

### Phi Node Evaluation

Phi node evaluation at [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88]() is crucial for SSA constant propagation:

```mermaid
sequenceDiagram
    participant Client as Analysis Client
    participant State as State<ConstantDomain.Lattice>
    participant CFG as SSACFG
    
    Client->>State: evalPhi(ssaCFG, blk, dst, srcIDs)
    State->>State: GetExecutedSources(ssaCFG, blk, srcIDs)
    Note over State: Filters srcIDs to only<br/>predecessors with feasible edges
    
    alt No executed sources
        State->>Client: Return (no update)
    else Has executed sources
        loop For each executed source ID
            State->>State: GetRegValue({dst with Identifier = id})
        end
        State->>State: Array.reduce ConstantDomain.join
        State->>State: SetRegValue(dst, merged)
        State->>Client: Updated
    end
```

**Diagram: Phi Node Evaluation Sequence** - Shows how Phi nodes are evaluated by joining constant values only from executed (feasible) predecessors.

This conditional evaluation is more precise than naive Phi handling because it avoids joining values from infeasible paths, allowing more constants to be discovered.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88]()

### Initialization

Both implementations initialize the stack pointer to a symbolic constant value at [src/MiddleEnd/DataFlow/ConstantPropagation.fs:143-147]() and [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:110-121]():

```
InitialStackPointer = 0x8000_0000_0000_0000
```

This allows constant propagation to reason about stack-relative addresses without knowing the actual runtime stack pointer value.

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:110-121](), [src/MiddleEnd/DataFlow/Constants.fs]()

## Integration with CFG Recovery

### Jump Resolution Workflow

```mermaid
graph TB
    subgraph "CFG Recovery Process"
        ExpandBBL["ExpandCFG Action<br/>Disassemble block"]
        IndirectJmp["Indirect Jump<br/>Detected"]
        
        ExpandBBL --> IndirectJmp
    end
    
    subgraph "Constant Propagation Analysis"
        RunCP["Run ConstantPropagation<br/>Compute(cfg)"]
        GetState["Get state for block"]
        EvalJmpTarget["Evaluate jump target expression"]
        
        IndirectJmp --> RunCP
        RunCP --> GetState
        GetState --> EvalJmpTarget
    end
    
    subgraph "Target Resolution"
        IsConst{"Target is Const?"}
        ResolveTarget["Add target address<br/>to CFG worklist"]
        FallbackAnalysis["Try JmpTableAnalysis<br/>or mark as unresolved"]
        
        EvalJmpTarget --> IsConst
        IsConst -->|Yes| ResolveTarget
        IsConst -->|No| FallbackAnalysis
    end
    
    ResolveTarget --> ContinueCFG["Continue CFG<br/>construction"]
    FallbackAnalysis --> ContinueCFG
```

**Diagram: Constant Propagation in CFG Recovery** - Shows how constant propagation is invoked during CFG construction to resolve indirect jump targets.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161]()

### Usage in Jump Table Analysis

The `JmpTableAnalysis` class at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:38-342]() uses constant propagation extensively:

1. **Constant Folding** - The `constantFold` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-126]() recursively substitutes variables with their constant values
2. **Symbolic Expansion** - The `symbExpand` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:207-245]() expands expressions by following definitions up to a depth limit
3. **Pattern Detection** - The `detect` function at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202]() uses constant-folded expressions to identify jump table patterns

```mermaid
graph LR
    subgraph "Jump Table Detection Pipeline"
        IndirectJmp["Indirect Jump<br/>Expression"]
        CPState["ConstantPropagation<br/>or SSAConstantPropagation<br/>State"]
        
        IndirectJmp --> SymbExpand["symbExpand:<br/>Follow definitions,<br/>substitute constants"]
        CPState --> SymbExpand
        
        SymbExpand --> Simplify["simplify:<br/>Fold constant subexprs"]
        Simplify --> Detect["detect:<br/>Match jump table patterns"]
        
        Detect --> Pattern{"Pattern matches?"}
        Pattern -->|Yes| Extract["Extract table info:<br/>base addr, table addr,<br/>entry size"]
        Pattern -->|No| Recurse["Recurse with<br/>expanded expr<br/>up to MaxDepth=7"]
    end
```

**Diagram: Jump Table Detection Using Constant Propagation** - Shows how constant propagation state is used to symbolically expand and simplify indirect jump expressions to detect jump table patterns.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-316]()

### Example Pattern Detection

At [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202](), the analysis detects patterns like:

```
ADD(base, LOAD(_, t, MUL(index, scale)))  // Classic jump table
ADD(base, LOAD(_, t, SHL(index, shift)))  // Power-of-2 table
```

The `findConstFromIRCFG` and `findConstFromSSACFG` helper functions at [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-293]() retrieve constant values from the respective analysis states to support this pattern matching.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-293]()

## Integration with Non-Returning Function Analysis

The `CondAwareNoretAnalysis` at [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:1-291]() uses constant propagation indirectly through `UntouchedValueAnalysis` to track function arguments:

1. **Parameter Tracking** - Determines if function parameters remain untouched (not modified)
2. **Call Site Analysis** - For conditionally non-returning functions, checks if arguments are non-zero
3. **Dominance Checking** - Uses dominance analysis to determine which calls affect function return behavior

While `CondAwareNoretAnalysis` doesn't directly instantiate `ConstantPropagation`, it relies on the same sparse dataflow framework and evaluation mechanisms for tracking parameter values through the CFG.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:57-190]()

## Usage Patterns

### Creating and Running Analysis

**LowUIR Variant:**
```
let cp = ConstantPropagation(binHandle, cfg.Vertices)
let state = (cp :> IDataFlowComputable<_, _, _, _>).Compute(cfg)
// Access results via state
```

**SSA Variant:**
```
let ssacp = SSAConstantPropagation(binHandle)
let state = (ssacp :> IDataFlowComputable<_, _, _, _>).Compute(ssaCFG)
// Access results via state.GetRegValue(variable)
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:155-161](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:123-127]()

### Querying Results

For **LowUIR**, results are accessed via `VarPoint`:
```
let vp = { ProgramPoint = pp; VarKind = Regular regId }
let constValue = state.GetAbsValue(vp)
```

For **SSA**, results are accessed via SSA variables:
```
let var = { Kind = RegVar(rt, regId, name); Identifier = 3 }
let constValue = state.GetRegValue(var)
```

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:80-84](), [src/MiddleEnd/DataFlow/VarPoint.fs:30-62]()

### Incremental Updates

The LowUIR `ConstantPropagation` class supports incremental analysis during CFG construction:

```
cp.MarkVertexAsPending(newVertex)    // Add vertex to worklist
cp.MarkVertexAsRemoval(oldVertex)    // Mark vertex for removal
cp.Reset()                            // Reset entire state
```

This is used by `CFGRecovery` to efficiently update constant propagation results as new basic blocks are discovered and the CFG evolves.

Sources: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:149-153]()

## Lattice Properties

The `ConstantDomain` lattice used by both implementations has the following structure:

```mermaid
graph TB
    Top["NotAConst (⊤)<br/>Unknown/variable value"]
    
    ConstVals["Const bv₁<br/>Const bv₂<br/>...<br/>Const bvₙ<br/>(Concrete values)"]
    
    Bottom["Undef (⊥)<br/>Uninitialized"]
    
    Bottom --> ConstVals
    ConstVals --> Top
    
    style Top fill:#f9f9f9
    style Bottom fill:#f9f9f9
    style ConstVals fill:#f9f9f9
```

**Diagram: Constant Domain Lattice** - Shows the three-level lattice with Undef at bottom, concrete constant values in the middle, and NotAConst at top.

**Lattice Operations:**
- `Join(Const a, Const b)` = `if a = b then Const a else NotAConst`
- `Join(Undef, x)` = `x`
- `Join(NotAConst, x)` = `NotAConst`
- `Subsume(a, b)` = `(a = b) || (a = Undef)`

Sources: [src/MiddleEnd/DataFlow/ConstantDomain.fs](), [src/MiddleEnd/DataFlow/ConstantPropagation.fs:133-137]()

## Performance Considerations

### Sparse Dataflow Benefits

Both implementations use **sparse dataflow analysis**, which provides significant performance advantages:

1. **VarPoint-Based Tracking** - Only tracks defined variables at specific program points, not all variables at all points
2. **Incremental Updates** - Changes propagate only through the def-use chain, not the entire CFG
3. **Worklist Algorithm** - Processes only affected vertices, avoiding redundant computation
4. **Early Termination** - Analysis stops when a fixpoint is reached

Sources: [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs](), [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs]()

### SSA Advantages

The SSA form provides additional precision:

1. **Explicit Versioning** - Each variable definition gets a unique identifier, eliminating aliasing concerns
2. **Conditional Phi Evaluation** - Only joins values from feasible paths, avoiding spurious non-constants
3. **Simplified Def-Use Chains** - Each use has exactly one reaching definition
4. **Better Stack Analysis** - Stack promotion converts memory to variables, enabling more constant discovery

Sources: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:77-88](), [src/MiddleEnd/SSA/SSALifterFactory.fs:329-381]()

---

# Page: SSA Transformation

# SSA Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



## Purpose and Scope

The SSA (Static Single Assignment) transformation converts B2R2's LowUIR control flow graphs into SSA form, enabling more precise dataflow analysis. This page documents the SSA lifting pipeline, including Phi placement, variable renaming, and stack promotion optimizations. For information about dataflow analyses that operate on LowUIR, see [DataFlow Analysis Framework](#4.3). For SSA-specific analyses like constant propagation, see [Analysis Strategies](#4.3.3).

## Overview

SSA transformation is implemented by the `SSALifterFactory` class, which provides several factory methods to create SSA lifters with different configurations. The transformation takes a `LowUIRCFG` as input and produces an `SSACFG`, performing three main stages:

1. **Initial Conversion**: Lift LowUIR statements to SSA form and compute dominance information
2. **Phi Placement and Renaming**: Insert Phi functions and rename variables to satisfy SSA invariants
3. **Stack Promotion**: Convert memory operations on stack locations to register operations

The transformation is designed to be extensible through callback interfaces that allow custom processing during vertex creation.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:1-425]()

## SSA Transformation Pipeline

The following diagram illustrates the complete SSA transformation pipeline from LowUIR to optimized SSA form:

```mermaid
graph TB
    subgraph "Input"
        LowUIRCFG["LowUIRCFG<br/>(LowUIRBasicBlock vertices)"]
    end
    
    subgraph "Stage 1: Initial Conversion"
        ConvertToSSA["convertToSSA<br/>Lift statements to SSA"]
        LiftStmts["liftStmts<br/>Translate LowUIR.Stmt<br/>to SSA.Stmt"]
        CreateVertices["Create SSABasicBlock<br/>for each vertex"]
        ComputeDom["computeDominatorInfo<br/>Lengauer-Tarjan +<br/>Cooper DF"]
        
        LiftStmts --> CreateVertices
        CreateVertices --> ConvertToSSA
        ConvertToSSA --> ComputeDom
    end
    
    subgraph "Stage 2: Phi Placement & Renaming"
        FindDefVars["findDefVars<br/>Identify all defined<br/>variables"]
        PlacePhis["placePhis<br/>Insert Phi at<br/>dominance frontiers"]
        RenameVars["renameVars<br/>Rename to satisfy<br/>SSA property"]
        
        FindDefVars --> PlacePhis
        PlacePhis --> RenameVars
    end
    
    subgraph "Stage 3: Stack Promotion"
        SSAStackPtrProp["SSAStackPointerPropagation<br/>Analyze stack pointer<br/>values"]
        PromoteStacks["promote<br/>Convert Load/Store<br/>to StackVar"]
        StmtChooser["stmtChooser<br/>Replace memory ops<br/>with register ops"]
        
        SSAStackPtrProp --> StmtChooser
        StmtChooser --> PromoteStacks
    end
    
    subgraph "Output"
        SSACFG["SSACFG<br/>(SSABasicBlock vertices)<br/>with Phi functions"]
    end
    
    LowUIRCFG --> ConvertToSSA
    ComputeDom --> FindDefVars
    RenameVars --> SSAStackPtrProp
    PromoteStacks --> SSACFG
    
    SSAStackPtrProp -.->|"Callback"| ISSAVertexCallback["ISSAVertexCallback<br/>OnVertexCreation"]
```

**SSA Transformation Pipeline Stages**

The pipeline executes in three distinct stages, with an optional second pass after stack promotion to refine the SSA form.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:58-393]()

## Data Structures

SSA transformation relies on several key data structures to manage the conversion process:

| Type | Purpose | Location |
|------|---------|----------|
| `SSAVMap` | Maps LowUIR vertices to SSA vertices | [SSALifterFactory.fs:39]() |
| `AbstractVMap` | Maps abstract call edges to SSA vertices | [SSALifterFactory.fs:47]() |
| `DefSites` | Tracks defining blocks for each variable | [SSALifterFactory.fs:50]() |
| `VarCountMap` | Counters for variable identifiers | [SSALifterFactory.fs:53]() |
| `IDStack` | Stacks of identifiers for renaming | [SSALifterFactory.fs:56]() |
| `SSAVertex` | Vertex type for SSACFG | [SSALifterFactory.fs:36]() |

These structures are created and maintained internally during the transformation and are not exposed to external clients.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:35-56]()

## Initial Conversion to SSA

The `convertToSSA` function performs the initial lifting from LowUIR to SSA form:

```mermaid
graph LR
    subgraph "For each LowUIR edge"
        CheckAbstract{"Is destination<br/>abstract?"}
        HandleCall["Create abstract vertex<br/>getAbsVertex"]
        HandleRegular["Get/create regular vertex<br/>getVertex"]
        AddEdge["Add edge to SSACFG"]
        
        CheckAbstract -->|"Yes"| HandleCall
        CheckAbstract -->|"No"| HandleRegular
        HandleCall --> AddEdge
        HandleRegular --> AddEdge
    end
    
    subgraph "Vertex Creation"
        LiftedInstructions["LiftedInstruction[]<br/>from LowUIRBasicBlock"]
        TranslateStmts["AST.translateStmts<br/>Convert to SSA.Stmt"]
        CreateBlock["SSABasicBlock.CreateRegular<br/>or CreateAbstract"]
        
        LiftedInstructions --> TranslateStmts
        TranslateStmts --> CreateBlock
    end
```

**Initial Conversion Process**

The conversion iterates through all edges in the LowUIR CFG, creating corresponding SSA vertices and edges. Abstract vertices (representing external function calls) are handled specially to preserve call semantics.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:58-133]()

### Statement Translation

LowUIR statements are translated to SSA form through `AST.translateStmts`, which converts expressions and statements to use SSA variable types:

- **RegVar**: Register variables with register ID and name
- **TempVar**: Temporary variables used within instruction boundaries
- **StackVar**: Stack-local variables at specific offsets
- **MemVar**: Memory variable (singleton for memory state)
- **PCVar**: Program counter variable

Each statement is paired with a `ProgramPoint` to track its location in the original program.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:59-90]()

## Dominance Analysis

After initial conversion, dominance information is computed using the Lengauer-Tarjan algorithm with Cooper's dominance frontier computation:

```mermaid
graph TB
    ComputeDom["computeDominatorInfo"]
    
    subgraph "Dominance Computation"
        LT["Lengauer-Tarjan<br/>Compute dominators"]
        CooperDF["Cooper Dominance Frontier<br/>Compute DF sets"]
        
        LT --> CooperDF
    end
    
    subgraph "Store in Vertices"
        ImmDom["v.ImmDominator<br/>Immediate dominator"]
        DomFront["v.DomFrontier<br/>Dominance frontier set"]
    end
    
    ComputeDom --> LT
    CooperDF --> ImmDom
    CooperDF --> DomFront
```

**Dominance Information Storage**

Each `SSAVertex` stores its immediate dominator and dominance frontier, which are essential for Phi placement.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:135-142]()

## Phi Placement

Phi functions are placed at dominance frontiers using the standard SSA construction algorithm:

```mermaid
graph TB
    FindDef["findDefVars<br/>Find all variables with<br/>definitions"]
    
    subgraph "For each variable"
        InitWorkList["Initialize worklist<br/>with defining blocks"]
        ProcessBlock["Process block from<br/>worklist"]
        CheckDF{"Is DF in<br/>phiSites?"}
        CheckTempVar{"Is variable<br/>TempVar at<br/>Position 0?"}
        InsertPhi["PrependPhi<br/>Insert Phi function"]
        AddToWorkList["Add DF to worklist"]
        
        ProcessBlock --> CheckDF
        CheckDF -->|"No"| CheckTempVar
        CheckTempVar -->|"No"| InsertPhi
        InsertPhi --> AddToWorkList
        AddToWorkList --> ProcessBlock
        CheckDF -->|"Yes"| ProcessBlock
        CheckTempVar -->|"Yes"| ProcessBlock
    end
    
    FindDef --> InitWorkList
    InitWorkList --> ProcessBlock
```

**Phi Placement Algorithm**

The algorithm follows the standard dominance frontier-based approach, with a special case for temporary variables: TempVars are only meaningful within instruction boundaries, so Phi functions are not placed at the start of instructions (Position 0).

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:173-209]()

### Global Variable Detection

Before Phi placement, the algorithm identifies "global" variables—those that are used before being defined in a basic block:

```mermaid
graph LR
    subgraph "For each block"
        VarKill["varKill set<br/>(locally defined)"]
        Globals["globals set<br/>(used before def)"]
        
        ScanStmts["Scan statements<br/>in order"]
        UpdateGlobals["updateGlobals<br/>Record uses"]
        UpdateKill["Add definitions<br/>to varKill"]
        
        ScanStmts --> UpdateGlobals
        ScanStmts --> UpdateKill
        UpdateGlobals --> Globals
        UpdateKill --> VarKill
    end
```

**Global Variable Detection**

Variables used in expressions before they are defined locally are marked as global, requiring Phi functions at join points.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:144-186]()

## Variable Renaming

After Phi placement, variables are renamed to satisfy the SSA property (each variable has exactly one definition):

```mermaid
graph TB
    RenameVars["renameVars<br/>Entry point"]
    
    subgraph "Recursive Renaming"
        RenameStmt["renameStmt<br/>Process statement"]
        IntroduceDef["introduceDef<br/>Create new identifier<br/>and push on stack"]
        RenameExpr["renameExpr<br/>Replace var uses<br/>with current identifier"]
        RenamePhi["renamePhi<br/>Fill Phi arguments<br/>from predecessors"]
        PopStack["popStack<br/>Restore identifier<br/>after processing children"]
    end
    
    subgraph "Dominator Tree Walk"
        ProcessNode["Process current node"]
        VisitSuccs["Visit successors<br/>for Phi args"]
        VisitChildren["Visit dominated<br/>children"]
    end
    
    RenameVars --> ProcessNode
    ProcessNode --> RenameStmt
    RenameStmt --> RenameExpr
    RenameStmt --> IntroduceDef
    ProcessNode --> VisitSuccs
    VisitSuccs --> RenamePhi
    ProcessNode --> VisitChildren
    VisitChildren --> ProcessNode
    VisitChildren --> PopStack
```

**Variable Renaming Algorithm**

The algorithm walks the dominator tree, maintaining a stack of identifiers for each variable. When a definition is encountered, a new identifier is allocated and pushed. When a use is encountered, it is replaced with the top identifier on the stack.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:211-321]()

### Renaming Process Details

The renaming process handles different expression types:

| Expression Type | Renaming Action |
|-----------------|-----------------|
| `Var v` | Replace identifier with stack top |
| `Load(v, _, e)` | Rename both memory var and address expr |
| `Store(v, _, a, e)` | Rename memory var, address, and source expr |
| `BinOp/UnOp/RelOp` | Recursively rename operands |
| `Ite(c, _, t, f)` | Rename condition, true, and false branches |
| `Cast/Extract` | Rename inner expression |

For Phi functions, the renaming fills in the argument array using the identifier from the corresponding predecessor block.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:211-311]()

## Stack Promotion

Stack promotion converts memory operations on stack locations to register operations, enabling better optimization:

```mermaid
graph TB
    Promote["promote<br/>Entry point"]
    
    subgraph "Stack Pointer Analysis"
        SPProp["SSAStackPointerPropagation<br/>Compute stack pointer<br/>values"]
        ComputeState["dfa.Compute<br/>Run dataflow analysis"]
    end
    
    subgraph "For each vertex"
        Callback["callback.OnVertexCreation<br/>Custom processing"]
        StmtChooser["stmtChooser<br/>Transform statements"]
        UpdateStmts["UpdateStatements<br/>Replace with new stmts"]
    end
    
    subgraph "Statement Transformation"
        CheckStore{"Def(MemVar,<br/>Store(...))?"}
        EvalAddr["state.EvalExpr<br/>Evaluate address"]
        CheckConstSP{"ConstSP<br/>address?"}
        MemStore["memStore<br/>Convert to<br/>StackVar def"]
        CheckLoad{"Load in<br/>expression?"}
        ReplaceLoad["replaceLoad<br/>Replace with<br/>StackVar use"]
        
        CheckStore -->|"Yes"| EvalAddr
        EvalAddr --> CheckConstSP
        CheckConstSP -->|"Yes"| MemStore
        CheckLoad -->|"Yes"| ReplaceLoad
    end
    
    Promote --> SPProp
    SPProp --> ComputeState
    ComputeState --> Callback
    ComputeState --> StmtChooser
    StmtChooser --> CheckStore
    StmtChooser --> CheckLoad
    StmtChooser --> UpdateStmts
```

**Stack Promotion Transformation**

Stack promotion identifies memory operations with constant stack offsets and converts them to StackVar operations. This requires stack pointer analysis to determine which addresses are on the stack.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:329-393]()

### Stack Promotion Implementation

The transformation works by:

1. Running `SSAStackPointerPropagation` to compute stack pointer values at each program point
2. For each statement, evaluating addresses to determine if they are constant stack offsets
3. Converting `Store` operations to `StackVar` definitions when the address is a constant stack offset
4. Converting `Load` operations to `StackVar` uses when the address is a constant stack offset

The offset is computed relative to `Constants.InitialStackPointer`, and the resulting `StackVar` includes both the register type and the stack offset.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:329-381]()

## SSA Lifter Factory API

The `SSALifterFactory` provides multiple factory methods for creating SSA lifters:

```mermaid
graph TB
    subgraph "Factory Methods"
        Create1["Create(hdl)<br/>Basic lifter"]
        Create2["Create(hdl, stmtProcessor)<br/>With statement processor"]
        Create3["Create(hdl, callback)<br/>With vertex callback"]
        Create4["Create(hdl, stmtProcessor, callback)<br/>Full customization"]
    end
    
    subgraph "Components"
        BinHandle["BinHandle<br/>Binary file interface"]
        StmtProcessor["IStmtPostProcessor<br/>Custom stmt processing"]
        Callback["ISSAVertexCallback<br/>Vertex creation hook"]
    end
    
    subgraph "Implementation"
        CreateImpl["SSALifterFactory.create<br/>Internal implementation"]
        ISSALiftable["ISSALiftable<br/>Lift method"]
    end
    
    Create1 --> CreateImpl
    Create2 --> CreateImpl
    Create3 --> CreateImpl
    Create4 --> CreateImpl
    
    BinHandle --> CreateImpl
    StmtProcessor --> CreateImpl
    Callback --> CreateImpl
    
    CreateImpl --> ISSALiftable
```

**SSA Lifter Factory Methods**

The factory supports four configurations, allowing customization of statement processing and vertex creation through callback interfaces.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:395-425]()

### Callback Interface

The `ISSAVertexCallback` interface allows custom processing during vertex creation:

```fsharp
type ISSAVertexCallback =
  abstract OnVertexCreation:
      SSACFG
    * SSASparseDataFlow.State<StackPointerDomain.Lattice>
    * IVertex<SSABasicBlock>
    -> unit
```

This callback receives the current SSACFG, the stack pointer propagation state, and the newly created vertex. It is invoked during the stack promotion phase, allowing analyses to extract information about stack frames and local variables.

**Sources**: [src/MiddleEnd/SSA/ISSAVertexCallback.fs:1-42]()

## Integration with Dataflow Analysis

SSA transformation enables a suite of SSA-specific dataflow analyses that operate on the transformed CFG:

```mermaid
graph TB
    subgraph "SSA CFG"
        SSACFG["SSACFG<br/>(SSABasicBlock vertices)"]
    end
    
    subgraph "SSA Dataflow Analyses"
        SSAConst["SSAConstantPropagation<br/>Sparse conditional<br/>constant propagation"]
        SSAStackPtr["SSAStackPointerPropagation<br/>Track stack pointer<br/>through Phis"]
        SSAUntouched["SSAUntouchedValueAnalysis<br/>Identify untouched<br/>parameters"]
    end
    
    subgraph "Dataflow Framework"
        SSASparse["SSASparseDataFlow<br/>Sparse analysis framework"]
        State["State<L><br/>Analysis state with<br/>variable values"]
        IScheme["IScheme<L><br/>Transfer functions"]
        ILattice["ILattice<L><br/>Lattice operations"]
    end
    
    SSACFG --> SSAConst
    SSACFG --> SSAStackPtr
    SSACFG --> SSAUntouched
    
    SSAConst --> SSASparse
    SSAStackPtr --> SSASparse
    SSAUntouched --> SSASparse
    
    SSASparse --> State
    SSASparse --> IScheme
    SSASparse --> ILattice
```

**SSA Dataflow Analysis Architecture**

Each SSA analysis implements `IDataFlowComputable` and uses the `SSASparseDataFlow` framework, which provides sparse analysis with efficient handling of Phi functions.

**Sources**: 
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:1-128]()
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:1-119]()
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:1-121]()

### SSA Constant Propagation

`SSAConstantPropagation` performs sparse conditional constant propagation on SSA form:

| Feature | Description |
|---------|-------------|
| **Lattice** | `ConstantDomain.Lattice` (Undef < Const < NotAConst) |
| **Evaluation** | Evaluates expressions using SSA variable values |
| **Phi Handling** | Joins values from executed predecessors only |
| **Conditional** | Tracks executable edges based on branch conditions |

The analysis initializes the stack pointer to `Constants.InitialStackPointer` and propagates constant values through the SSA graph, handling Phi functions by joining only the values from executed predecessors.

**Sources**: [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:35-128]()

### SSA Stack Pointer Propagation

`SSAStackPointerPropagation` tracks stack pointer values through SSA form, enabling stack frame size calculation and stack variable identification:

- Initializes stack pointer to `InitialStackPointer`
- Propagates through arithmetic operations (ADD, SUB, AND)
- Handles frame pointers for architectures that use them
- Used during stack promotion to identify stack-relative addresses

The analysis is essential for the stack promotion optimization and for computing frame distances at call sites.

**Sources**: [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:35-119]()

## Usage in CFG Recovery

SSA transformation is integrated into the CFG recovery system through the `SSALifter` strategy:

```mermaid
graph LR
    subgraph "CFG Recovery Strategy"
        SSALifterStrat["SSALifter<br/>ICFGAnalysis"]
        Unwrap["Unwrap<br/>Return SSACFG factory"]
    end
    
    subgraph "SSA Lifter Creation"
        CreateCallback["createCallback<br/>Frame distance<br/>computation"]
        SSALifterFactory["SSALifterFactory.Create<br/>with callback"]
        Lift["ssaLifter.Lift<br/>Transform CFG"]
    end
    
    subgraph "Context"
        CFGBuildingContext["CFGBuildingContext<br/>Function context"]
        IntraCallTable["IntraCallTable<br/>Call site info"]
        LowUIRCFG["LowUIRCFG<br/>Input CFG"]
    end
    
    SSALifterStrat --> Unwrap
    Unwrap --> CreateCallback
    CreateCallback --> SSALifterFactory
    SSALifterFactory --> Lift
    
    CFGBuildingContext --> CreateCallback
    CFGBuildingContext --> LowUIRCFG
    IntraCallTable --> CreateCallback
```

**SSA Lifter Strategy Integration**

The `SSALifter` strategy creates a callback that computes frame distances at call sites by analyzing stack pointer values at abstract vertices.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:1-92]()

### Frame Distance Computation

The callback computes frame distances (stack frame sizes) at each call site:

1. For each abstract vertex (external function call), find the last SSA definition of the stack pointer
2. Evaluate the stack pointer value using the SSA stack pointer propagation state
3. If the value is a constant, compute the offset from `InitialStackPointer`
4. Record the frame distance in the `IntraCallTable` for the call site

This information is used for accurate analysis of stack-based parameters and local variables.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-76]()

## Usage in Other Analyses

Several analyses use SSA CFGs to improve precision:

### Condition-Aware NoRet Analysis

`CondAwareNoretAnalysis` can operate on either LowUIR or SSA CFGs to identify non-returning functions:

- Uses `collectConditionalNoRetCallsFromSSACFG` to find conditionally non-returning calls
- Evaluates function parameters using `SSAConstantPropagation` and `SSAUntouchedValueAnalysis`
- Determines if parameters passed to callees are non-zero or untouched
- More precise than LowUIR-based analysis due to SSA properties

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:178-261]()

### Jump Table Analysis

`JmpTableAnalysis` uses SSA form for more precise jump table detection:

- Creates an `SSACFG` using the optional `ssaLifter` parameter
- Performs symbolic expression expansion using SSA definitions
- Uses `SSAConstantPropagation` to evaluate jump table expressions
- Expands Phi functions by checking if all incoming values are the same constant

The SSA-based approach is more precise than LowUIR-based analysis because it can follow definition chains through Phi functions.

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:287-341]()

## Two-Pass Transformation

The SSA lifter performs the transformation in two passes:

1. **First Pass**: Initial conversion, Phi placement, renaming
2. **Stack Promotion**: Convert memory operations to register operations
3. **Second Pass**: Re-run Phi placement and renaming to handle new StackVars

The second pass is necessary because stack promotion introduces new variable kinds (`StackVar`) that may require additional Phi functions at join points. This ensures the final SSA form correctly handles stack variables.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:382-393]()

### UpdatePPoints

After each major transformation step, the lifter calls `UpdatePPoints()` to ensure program points are correctly maintained:

```fsharp
ssaCFG.IterVertex(fun v -> v.VData.Internals.UpdatePPoints())
```

This updates the program point information for all statements in each basic block, ensuring that subsequent analyses have accurate location information.

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:389-392]()

---

# Page: Analysis Strategies

# Analysis Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)

</details>



## Purpose and Scope

This page documents specialized analysis strategies that integrate with B2R2's CFG recovery system to support advanced program analysis scenarios. These analyses solve specific challenges in binary analysis such as:

- **Non-returning function detection** (conditionally and unconditionally)
- **Jump table recovery** for indirect control flow
- **Parameter tracking** through function calls
- **Stack frame analysis** for local variable identification

For general dataflow analysis concepts and the `LowUIRSparseDataFlow` framework, see [DataFlow Analysis Framework](#4.3). For constant propagation specifically, see [Constant Propagation](#4.3.1). For SSA transformation details, see [SSA Transformation](#4.3.2).

These analyses implement the `ICFGAnalysis<'T>` or `IDataFlowComputable<...>` interfaces and are invoked by the CFG recovery system (see [CFG Recovery Strategies](#4.1.3)) to resolve indirect jumps, detect function boundaries, and compute inter-procedural summaries.

---

## Analysis Strategy Architecture

**High-Level Analysis Integration Pattern**

```mermaid
graph TB
    subgraph "CFG Recovery Context"
        CFGBuilder["CFGBuilder<br/>Building Strategy"]
        CFG["LowUIRCFG<br/>Current CFG"]
        IntraCallTable["IntraCallTable<br/>Call site tracking"]
    end
    
    subgraph "Analysis Strategies"
        CondNoRet["CondAwareNoretAnalysis<br/>Non-return detection"]
        JmpTable["JmpTableAnalysis<br/>Indirect jump recovery"]
        UntouchedVal["UntouchedValueAnalysis<br/>Parameter tracking"]
        StackPtr["StackPointerPropagation<br/>Stack frame analysis"]
    end
    
    subgraph "Dataflow Infrastructure"
        LowUIRDF["LowUIRSparseDataFlow<br/>Sparse computation"]
        SSALifter["SSALifter<br/>SSA transformation"]
        ConstProp["ConstantPropagation<br/>Value propagation"]
    end
    
    subgraph "Results"
        NoRetStatus["NonReturningStatus<br/>NoRet | ConditionalNoRet | NotNoRet"]
        JumpTargets["Jump Table Info<br/>Base, entries, targets"]
        FrameDistance["Frame Distance<br/>Stack offset tracking"]
    end
    
    CFGBuilder --> CondNoRet
    CFGBuilder --> JmpTable
    
    CondNoRet --> UntouchedVal
    CondNoRet --> SSALifter
    
    JmpTable --> ConstProp
    JmpTable --> SSALifter
    
    UntouchedVal --> LowUIRDF
    StackPtr --> LowUIRDF
    
    CondNoRet --> NoRetStatus
    JmpTable --> JumpTargets
    StackPtr --> FrameDistance
    
    NoRetStatus --> IntraCallTable
    JumpTargets --> CFG
    FrameDistance --> IntraCallTable
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:1-291](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:1-342](), [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:1-100](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:1-110]()

---

## Conditional Non-Return Analysis

The `CondAwareNoretAnalysis` class detects functions that never return control to their callers, including functions that conditionally return based on parameter values. This analysis is critical for accurate CFG construction because non-returning calls do not have fall-through edges.

### Non-Return Status Types

B2R2 represents non-return status with the following lattice:

| Status | Meaning | Example |
|--------|---------|---------|
| `NoRet` | Function never returns | `exit()`, `abort()` |
| `ConditionalNoRet nth` | Returns only if `nth` parameter is non-zero | `error_exit(code)` |
| `NotNoRet` | Function always returns | Normal functions |
| `UnknownNoRet` | Status not yet determined | During analysis |

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:41-56]()

### Analysis Algorithm

**CondAwareNoretAnalysis Processing Flow**

```mermaid
graph TB
    Start["ICFGAnalysis.Unwrap<br/>Called by CFG builder"]
    
    subgraph "Call Site Analysis"
        CollectCalls["collectReturningAbsPPs<br/>Find call sites with fallthrough"]
        FilterCond["Filter ConditionalNoRet callees"]
        AnalyzeArgs["tryGetConnectedArgument<br/>Track parameter flow"]
    end
    
    subgraph "IR-Based Analysis"
        IRCFG["LowUIRCFG"]
        UVA_IR["UntouchedValueAnalysis<br/>Track parameter usage"]
        CheckArg_IR["untouchedArgIndexX86/X64<br/>Check if arg is untouched"]
    end
    
    subgraph "SSA-Based Analysis"
        SSACFG["SSACFG<br/>SSA form CFG"]
        UVA_SSA["SSAUntouchedValueAnalysis<br/>SSA parameter tracking"]
        CheckArg_SSA["untouchedArgIndexX86/X64FromSSACFG<br/>Check SSA variable"]
    end
    
    subgraph "Dominance Analysis"
        BuildDom["LengauerTarjanDominance.create<br/>Compute dominators"]
        CheckExits["For each exit vertex"]
        FindDomCall["tryFindCondNoRetDom<br/>Find dominating call"]
        MeetStatus["meet status from exits"]
    end
    
    Result["Update ctx.NonReturningStatus"]
    
    Start --> CollectCalls
    CollectCalls --> FilterCond
    
    FilterCond -->|"IR Analysis"| IRCFG
    FilterCond -->|"SSA Analysis"| SSACFG
    
    IRCFG --> UVA_IR
    UVA_IR --> AnalyzeArgs
    AnalyzeArgs --> CheckArg_IR
    
    SSACFG --> UVA_SSA
    UVA_SSA --> AnalyzeArgs
    AnalyzeArgs --> CheckArg_SSA
    
    CheckArg_IR --> BuildDom
    CheckArg_SSA --> BuildDom
    
    BuildDom --> CheckExits
    CheckExits --> FindDomCall
    FindDomCall --> MeetStatus
    
    MeetStatus --> Result
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:236-261](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:208-233]()

### Parameter Tracking Implementation

The analysis tracks whether function parameters remain untouched, indicating that a conditional non-return depends on that parameter:

**For x86 (stack-based calling convention):**
```
untouchedArgIndexX86FromIRCFG:
  1. Calculate argument offset: frameDist - 4 * nth
  2. Check if memory at SP+offset is untouched
  3. If untouched and tagged as StackLocal, return argument index
```

**For x64 (register-based calling convention):**
```
untouchedArgIndexX64FromIRCFG:
  1. Get nth argument register (RDI, RSI, RDX, RCX, R8, R9)
  2. Check if register value is untouched
  3. If untouched, return argument index
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:63-88](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:133-159]()

### Dominance-Based Exit Analysis

The analysis examines CFG exit vertices to determine the overall non-return status. For each exit:

1. **Return instruction exits**: Check if dominated by a conditional non-return call
2. **Indirect branch exits**: Conservatively mark as `NotNoRet`
3. **Abstract vertex exits**: Use the callee's returning status

The final status is computed by meeting all exit statuses, where the `meet` operation combines statuses conservatively.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:45-55](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:192-233]()

---

## Jump Table Analysis

The `JmpTableAnalysis<'FnCtx, 'GlCtx>` class detects and recovers jump tables used for switch statements and computed jumps. It uses symbolic expansion and constant propagation to identify the structure of jump tables.

### Jump Table Structure

**Jump Table Information Record**

```mermaid
graph LR
    subgraph "Jump Table Info"
        InsAddr["InsAddr<br/>Indirect jump instruction"]
        JumpBase["JumpBase<br/>Base address for targets"]
        TableAddr["TableAddress<br/>Location of table in memory"]
        EntrySize["EntrySize<br/>Bytes per entry (4 or 8)"]
        NumEntries["NumEntries<br/>Number of table entries"]
    end
    
    subgraph "Memory Layout"
        Table["Jump Table<br/>@TableAddress"]
        Entry1["offset₁"]
        Entry2["offset₂"]
        EntryN["offset_n"]
    end
    
    subgraph "Target Calculation"
        Target["target = JumpBase + table[index * EntrySize]"]
    end
    
    InsAddr -.->|"reads from"| TableAddr
    TableAddr --> Table
    Table --> Entry1
    Table --> Entry2
    Table --> EntryN
    
    Entry1 -.-> Target
    JumpBase -.-> Target
    EntrySize -.-> Target
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:169-174]()

### Detection Pattern Matching

Jump tables are detected by pattern matching on the indirect jump expression. The analysis looks for expressions of the form:

```
ADD(base_expr, LOAD(_, t, MUL/SHL(index_expr, entry_size)))
```

Where:
- `base_expr` evaluates to a constant (jump base address)
- `MUL` or `SHL` scales the index by entry size (4 or 8 bytes)
- `LOAD` reads from the jump table in memory

**Pattern Detection Function Hierarchy**

```mermaid
graph TB
    Identify["IJmpTableAnalyzable.Identify<br/>Entry point"]
    
    subgraph "Expression Retrieval"
        FindIR["findIndBranchExprFromIRCFG<br/>Find jump expr in LowUIRCFG"]
        FindSSA["findIndBranchExprFromSSACFG<br/>Find jump expr in SSACFG"]
        FindJmp["findJumpExpr<br/>Recursive search in CFG"]
    end
    
    subgraph "Analysis Path Selection"
        CheckSSA{"SSA Lifter<br/>available?"}
        IRPath["analyzeSymbolicallyWithIRCFG"]
        SSAPath["analyzeSymbolicallyWithSSACFG"]
    end
    
    subgraph "Symbolic Expansion"
        SymbPattern["findSymbPattern<br/>Max depth = 7"]
        SymbExpand["symbExpand<br/>Substitute definitions"]
        ConstFold["constantFold<br/>Fold constant subexpressions"]
        Simplify["simplify<br/>Algebraic simplification"]
    end
    
    subgraph "Pattern Detection"
        Detect["detect<br/>Match jump table patterns"]
        IsJmpTable["isJmpTable<br/>Check for MUL/SHL pattern"]
        ExtractBase["extractBaseAddr<br/>Get base address"]
        ExtractTable["extractTableAddr<br/>Get table address"]
    end
    
    Result["JumpTableInfo<br/>or Error"]
    
    Identify --> CheckSSA
    CheckSSA -->|"Yes"| SSAPath
    CheckSSA -->|"No"| IRPath
    
    SSAPath --> FindSSA
    IRPath --> FindIR
    
    FindSSA --> FindJmp
    FindIR --> FindJmp
    
    FindJmp --> SymbPattern
    SymbPattern --> SymbExpand
    SymbExpand --> ConstFold
    ConstFold --> Simplify
    
    Simplify --> Detect
    Detect --> IsJmpTable
    IsJmpTable --> ExtractBase
    IsJmpTable --> ExtractTable
    
    ExtractBase --> Result
    ExtractTable --> Result
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:326-341](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:250-266](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:176-202]()

### Symbolic Expansion Algorithm

The `symbExpand` function recursively substitutes variable definitions to expose jump table patterns:

**Expansion Rules:**
- **Constants and PC**: Keep as-is or resolve to constant value
- **Variables with identifier ≠ 0**: Substitute with definition if `doNext = true`
- **Phi nodes**: Call `expandPhi` to handle merge points
- **Operations**: Recursively expand subexpressions

The recursion is limited to 1 level (`doNext` parameter) to prevent infinite expansion while still revealing most patterns.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:207-245]()

### Constant Folding and Simplification

After expansion, the analysis performs aggressive constant folding and algebraic simplification:

**Simplification Examples:**
```
ADD(ADD(e, Num v1), Num v2) → ADD(e, Num(v1 + v2))
ADD(Num v1, Num v2) → Num(v1 + v2)
Extract(ZeroExt(e, rt), rt, 0) → e
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:68-94](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:96-126]()

### Integration with Constant Propagation

Jump table analysis requires accurate constant propagation to resolve base addresses and table addresses:

**For IR-based analysis:**
- Uses `ConstantPropagation` on `LowUIRCFG`
- Calls `findConstFromIRCFG` and `findDefFromIRCFG` to get values

**For SSA-based analysis:**
- Uses `SSAConstantPropagation` on `SSACFG`
- Calls `findConstFromSSACFG` and `findDefFromSSACFG` to get values
- Phi nodes are expanded by checking if all incoming values are equal

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:267-285](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:287-316]()

---

## Untouched Value Analysis

The `UntouchedValueAnalysis` class tracks which variables maintain their initial values (are "untouched") throughout execution. This is primarily used by `CondAwareNoretAnalysis` to determine if function parameters are passed through unchanged to callees.

### Untouched Value Domain

**Domain Lattice:**

```
        NotAConst (Top)
              ▲
              |
        Untouched(tag)
              |
              ▼
          Undef (Bottom)
```

Where `tag` can be:
- `RegisterTag(Regular rid)` - Original register
- `RegisterTag(StackLocal offset)` - Stack variable
- Other variant kinds

**Sources:** [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:34-48]()

### Analysis Scheme

The analysis evaluates expressions to determine if they represent untouched values:

**Expression Evaluation Rules:**

| Expression | Result |
|------------|--------|
| `Var(rid)` where `rid = SP` | `Touched` (stack pointer is modified) |
| `Var(rid)` (other registers) | `Untouched(RegisterTag(Regular rid))` |
| `Load(_, _, addr)` where `addr = SP + offset` | Look up `StackLocal(offset)` |
| `Extract(e)`, `ZeroExt(e)`, `SignExt(e)` | Propagate from `e` |
| Other expressions | `Touched` |

**Sources:** [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:50-69]()

### SSA Variant

The `SSAUntouchedValueAnalysis` performs the same analysis on `SSACFG`:

**Initialization:**
1. Mark all general-purpose registers as `Untouched(RegisterTag(Regular rid))`
2. Mark stack pointer as `Touched`
3. Variables with `Identifier = 0` are initialized as untouched on first access

**Phi Handling:**
- Join all executed incoming values
- Result is untouched only if all inputs are untouched with same tag

**Sources:** [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:35-54](), [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:78-89]()

---

## Stack Pointer Propagation

The `StackPointerPropagation` class tracks stack pointer values through the CFG to identify stack-based local variables and compute frame distances for function calls.

### Stack Pointer Domain

**Domain Lattice:**

```
      NotConstSP (Top)
           ▲
           |
      ConstSP(bv)
           |
           ▼
       Undef (Bottom)
```

Where `ConstSP(bv)` represents a known constant stack pointer value.

**Sources:** [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:42-59]()

### Binary Operation Evaluation

The analysis interprets arithmetic operations on the stack pointer:

**Supported Operations:**

| Operation | Semantics | Example |
|-----------|-----------|---------|
| `ADD` | `ConstSP(sp + offset)` | `SP = SP + 8` (allocate) |
| `SUB` | `ConstSP(sp - offset)` | `SP = SP - 16` (deallocate) |
| `AND` | `ConstSP(sp & mask)` | `SP = SP & ~15` (align) |
| Other ops | `NotConstSP` | Unknown modification |

**Sources:** [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:34-40](), [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:66-83]()

### Stack Variable Identification

When the stack pointer value is constant, memory loads/stores can be converted to stack variables:

**Conversion Process:**
1. Evaluate address expression to get constant stack pointer value
2. Convert to frame offset: `offset = InitialStackPointer - address`
3. Create `VarKind.StackLocal(offset)` or `SSA.StackVar(rt, offset)`

This enables the SSA lifter to promote memory operations to stack variable operations during SSA construction.

**Sources:** [src/MiddleEnd/SSA/SSALifterFactory.fs:329-346]()

### SSA Stack Pointer Propagation

The `SSAStackPointerPropagation` class performs the same analysis on SSA form:

**Special Handling:**
- Tracks both stack pointer (SP) and frame pointer (FP) registers
- Initializes SP to `ConstSP(InitialStackPointer)`
- Only propagates constants through stack-related registers
- Sets non-stack registers to `NotConstSP`

**Frame Distance Calculation:**

The `SSALifter` uses stack pointer propagation to compute frame distances at call sites:

```
updateIfStackValueIsConstant:
  1. Get stack pointer value at abstract vertex (call site)
  2. If ConstSP(bv), compute offset = InitialStackPointer - bv
  3. Update IntraCallTable.FrameDistance for the call site
```

**Sources:** [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:35-112](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:48-63]()

---

## Integration with CFG Recovery

These analysis strategies integrate with the CFG recovery system at multiple points:

### Analysis Invocation Points

**CFG Recovery Integration Flow**

```mermaid
graph TB
    subgraph "CFG Building Context"
        CFGContext["CFGBuildingContext<br/>Contains analyses"]
        CP["ctx.CP<br/>ConstantPropagation"]
        SP["StackPointerPropagation<br/>(implicit)"]
    end
    
    subgraph "CFG Actions"
        InitiateCFG["InitiateCFG<br/>Start function analysis"]
        ExpandCFG["ExpandCFG<br/>Discover basic blocks"]
        MakeCall["MakeCall<br/>Process call instruction"]
    end
    
    subgraph "Analysis Usage"
        ResolveJump["Resolve indirect jump"]
        DetectNoRet["Detect non-return status"]
        ComputeFrame["Compute frame distance"]
        CreateAbsVertex["Create abstract vertex"]
    end
    
    InitiateCFG --> DetectNoRet
    DetectNoRet -->|"Use"| UVA["UntouchedValueAnalysis"]
    DetectNoRet -->|"Use"| DomAnalysis["Dominance Analysis"]
    DetectNoRet -.->|"Update"| CFGContext
    
    ExpandCFG --> ResolveJump
    ResolveJump -->|"Use"| JTA["JmpTableAnalysis"]
    JTA -->|"Use"| CP
    ResolveJump -.->|"Add targets"| CFGContext
    
    MakeCall --> CreateAbsVertex
    CreateAbsVertex --> ComputeFrame
    ComputeFrame -->|"Use"| SSALift["SSALifter"]
    SSALift -->|"Use"| SP
    ComputeFrame -.->|"Update"| IntraCallTable["IntraCallTable"]
    
    style DetectNoRet fill:#f9f9f9
    style ResolveJump fill:#f9f9f9
    style ComputeFrame fill:#f9f9f9
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:236-261](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs:326-341](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:84-91]()

### Builder Context Access

The `CFGBuildingContext<'FnCtx, 'GlCtx>` provides access to shared analysis instances:

| Context Field | Type | Purpose |
|---------------|------|---------|
| `ctx.CP` | `ConstantPropagation` | Shared constant propagation analysis |
| `ctx.BinHandle` | `BinHandle` | Binary file and ISA information |
| `ctx.CFG` | `LowUIRCFG` | Current control flow graph |
| `ctx.IntraCallTable` | `IntraCallTable` | Call site and frame tracking |
| `ctx.NonReturningStatus` | Mutable field | Function's return status |

**Sources:** Referenced throughout strategy files

### Analysis Callback Interface

The `ISSAVertexCallback` interface allows analyses to hook into SSA vertex creation:

```
OnVertexCreation(ssaCFG, state, v):
  Called when SSA vertex is created during SSA lifting
  
  Parameters:
    - ssaCFG: The current SSACFG being constructed
    - state: Stack pointer propagation state
    - v: The newly created SSA vertex
  
  Use case: Computing frame distances at call sites
```

**Sources:** [src/MiddleEnd/SSA/ISSAVertexCallback.fs:31-41](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:77-82]()

---

## Summary

B2R2's analysis strategies provide sophisticated program analysis capabilities that enable accurate CFG recovery:

**Key Capabilities:**

| Analysis | Input | Output | Primary Use |
|----------|-------|--------|-------------|
| `CondAwareNoretAnalysis` | LowUIRCFG or SSACFG | `NoRet`/`ConditionalNoRet`/`NotNoRet` | Function boundary detection |
| `JmpTableAnalysis` | Indirect jump address | Jump table structure and targets | Switch statement recovery |
| `UntouchedValueAnalysis` | LowUIRCFG | Untouched variable tracking | Parameter flow analysis |
| `StackPointerPropagation` | LowUIRCFG or SSACFG | Stack pointer values | Local variable identification |

These analyses work together through the dataflow framework to provide a comprehensive understanding of binary program behavior, enabling accurate disassembly and CFG construction even in the presence of indirect control flow and complex calling conventions.

**Sources:** All files listed in this document

---

# Page: EVM-Specific Analysis

# EVM-Specific Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CFGRecoveryCommon.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/ICFGRecovery.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/ICFGRecovery.fs)
- [src/MiddleEnd/DataFlow/IDataFlowComputable.fs](src/MiddleEnd/DataFlow/IDataFlowComputable.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveConstantPropagation.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs)
- [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlowHelper.fs](src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlowHelper.fs)
- [src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs](src/MiddleEnd/DataFlow/LowUIRSparseDataFlow.fs)
- [src/MiddleEnd/DataFlow/SSAEdges.fs](src/MiddleEnd/DataFlow/SSAEdges.fs)
- [src/MiddleEnd/DataFlow/SSASparseDataFlow.fs](src/MiddleEnd/DataFlow/SSASparseDataFlow.fs)

</details>



This page documents B2R2's specialized control flow graph (CFG) recovery system for Ethereum Virtual Machine (EVM) bytecode. Unlike traditional architectures, EVM bytecode presents unique challenges that require path-sensitive dataflow analysis, sophisticated function boundary detection, and shared code region management.

**Scope**: This page covers the EVM-specific CFG recovery strategy (`EVMCFGRecovery`), execution context management (`EVMExeCtx`), path-sensitive dataflow analysis, and function summarization. For general CFG recovery concepts applicable to all architectures, see [CFG Recovery System](#4.1). For the underlying dataflow analysis framework, see [DataFlow Analysis Framework](#4.3).

## Overview

EVM bytecode recovery requires specialized analysis because:

1. **No explicit function boundaries**: EVM bytecode is a single contiguous stream with no native function calls
2. **Computed jumps everywhere**: Most control flow uses `JUMP` and `JUMPI` instructions with stack-based destinations
3. **Shared code regions**: Multiple entry points may converge to shared utility code
4. **Stack-based calling convention**: Return addresses are stored on the stack, requiring precise stack offset tracking

The EVM recovery system addresses these challenges through:

- **Path-sensitive constant propagation** to resolve jump targets
- **Function entry detection** via reaching definition analysis
- **Execution context tracking** with stack offsets and path conditions
- **Shared region identification** for code reachable from multiple functions

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:1-1046]()

## Architecture Overview

```mermaid
graph TB
    subgraph "CFG Recovery Strategy"
        EVMCFGRecovery["EVMCFGRecovery<br/>ICFGRecovery implementation"]
        onAction["onAction<br/>Action dispatcher"]
        handleInterJmp["handleInterJmp<br/>Indirect jump handler"]
        handleInterCJmp["handleInterCJmp<br/>Indirect cond jump handler"]
    end
    
    subgraph "User Context"
        EVMFuncUserContext["EVMFuncUserContext"]
        CP["LowUIRSensitiveConstantPropagation<br/>Path-sensitive CP"]
        StackDelta["PerVertexStackPointerDelta<br/>Stack offset tracking"]
        PostponedVertices["PostponedVertices<br/>Deferred analysis"]
        BackEdges["BackEdges<br/>Loop detection"]
    end
    
    subgraph "Execution Context"
        EVMExeCtx["EVMExeCtx"]
        StackOffset["StackOffset: int<br/>Current stack depth"]
        Conditions["Conditions: Map<ProgramPoint, bool><br/>Path condition tracking"]
    end
    
    subgraph "Function Detection"
        findFunctionEntry["findFunctionEntry<br/>Entry point heuristic"]
        tryDetectPubFunc["tryDetectPubFunc<br/>Function signature matching"]
        analyzeReturnInfo["analyzeReturnInfo<br/>Return target extraction"]
    end
    
    subgraph "Shared Region Management"
        introduceNewSharedRegion["introduceNewSharedRegion<br/>Mark shared code"]
        findAndIntroduceSharedRegion["findAndIntroduceSharedRegion<br/>Path intersection analysis"]
        hasPolyJumpTarget["hasPolyJumpTarget<br/>Multi-def site detection"]
    end
    
    EVMCFGRecovery --> onAction
    onAction --> handleInterJmp
    onAction --> handleInterCJmp
    
    EVMCFGRecovery --> EVMFuncUserContext
    EVMFuncUserContext --> CP
    EVMFuncUserContext --> StackDelta
    EVMFuncUserContext --> PostponedVertices
    EVMFuncUserContext --> BackEdges
    
    CP --> EVMExeCtx
    
    handleInterJmp --> findFunctionEntry
    handleInterJmp --> analyzeReturnInfo
    handleInterCJmp --> tryDetectPubFunc
    
    handleInterJmp --> findAndIntroduceSharedRegion
    findAndIntroduceSharedRegion --> hasPolyJumpTarget
    findAndIntroduceSharedRegion --> introduceNewSharedRegion
```

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:40-1046](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:79-200]()

## Execution Context Management

EVM analysis tracks multiple execution contexts per basic block vertex to enable path-sensitive analysis. Each context captures the stack state and path conditions leading to that vertex.

### EVMExeCtx Structure

The `EVMExeCtx` type represents an execution context with two key components:

| Field | Type | Purpose |
|-------|------|---------|
| `StackOffset` | `int` | Stack pointer offset from function entry (negative values = deeper stack) |
| `Conditions` | `Map<ProgramPoint, bool>` | Path conditions evaluated along this execution path |

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:192-199]()

### Execution Context Computation

```mermaid
graph LR
    subgraph "Context Propagation"
        SrcVertex["Source Vertex<br/>(v, exeCtx)"]
        GetSuccessorExecutionContext["getSuccessorExecutionContext<br/>Compute next context"]
        DstVertex["Successor Vertex<br/>(succ, exeCtx')"]
        
        SrcVertex --> GetSuccessorExecutionContext
        GetSuccessorExecutionContext --> DstVertex
    end
    
    subgraph "Context Construction"
        StackDelta["GetStackPointerDelta<br/>Compute SP change"]
        PathCond["computeCondition<br/>Extract edge condition"]
        ConsistencyCheck["Consistency Check<br/>Detect infeasible paths"]
        
        GetSuccessorExecutionContext --> StackDelta
        GetSuccessorExecutionContext --> PathCond
        PathCond --> ConsistencyCheck
    end
    
    subgraph "Edge Pruning"
        Infeasible["Infeasible Path<br/>Return None"]
        Feasible["Feasible Path<br/>Return Some exeCtx'"]
        
        ConsistencyCheck -->|"Contradiction"| Infeasible
        ConsistencyCheck -->|"Consistent"| Feasible
    end
```

The `getSuccessorExecutionContext` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:468-498]() computes the next execution context by:

1. **Stack pointer propagation**: Adding the stack delta from the current vertex to the incoming stack offset
2. **Path condition extraction**: For conditional edges, extracting the condition from the terminator SSA statement
3. **Consistency checking**: Detecting contradictions between existing and new path conditions
4. **Context pruning**: Returning `None` for infeasible paths (constant true condition on false edge, or contradictory conditions)

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:468-498](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:404-433]()

### Context Limiting

To prevent path explosion, the system limits the number of execution contexts per vertex to 8 (`maxExecutionContextsPerVertex`). When this limit is exceeded, the `tooManyContexts` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:436-445]() rejects new contexts.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:434-461]()

## Path-Sensitive Dataflow Analysis

The EVM recovery system uses `LowUIRSensitiveDataFlow` to perform path-sensitive constant propagation that distinguishes different execution contexts reaching the same basic block.

### State Structure

```mermaid
graph TB
    subgraph "State<ConstantDomain.Lattice, EVMExeCtx>"
        PerVertexPossibleExeCtxs["PerVertexPossibleExeCtxs<br/>Vertex → Set<EVMExeCtx>"]
        PerVertexOutgoingDefs["PerVertexOutgoingDefs<br/>(Vertex, EVMExeCtx) → ReachingDefs"]
        SSAStmtCache["SSAStmtCache<br/>(Vertex, EVMExeCtx) → SSA.Stmt[]"]
        DefUseMap["DefUseMap<br/>SensitiveVarPoint → Set<Uses>"]
        UseDefMap["UseDefMap<br/>SensitiveVarPoint → Set<Defs>"]
    end
    
    subgraph "SensitiveVarPoint"
        SensitiveProgramPoint["SensitiveProgramPoint<br/>(ProgramPoint, EVMExeCtx)"]
        VarKind["VarKind<br/>Regular/StackLocal/Temporary"]
    end
    
    subgraph "Evaluator"
        LowUIRSensitiveConstantPropagation["LowUIRSensitiveConstantPropagation<br/>evaluateExpr"]
        ConstantDomain["ConstantDomain.Lattice<br/>Const/NotAConst/Undef"]
    end
    
    PerVertexPossibleExeCtxs --> SSAStmtCache
    PerVertexOutgoingDefs --> DefUseMap
    DefUseMap --> UseDefMap
    
    SensitiveVarPoint --> SensitiveProgramPoint
    SensitiveVarPoint --> VarKind
    
    LowUIRSensitiveConstantPropagation --> ConstantDomain
```

Sources: [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs:42-125]()

### Sensitive Variable Points

A `SensitiveVarPoint` uniquely identifies a variable definition or use by combining:

- **SensitiveProgramPoint**: Program location + execution context
- **VarKind**: Variable type (register, stack local, or temporary)

This allows the analysis to distinguish the same variable location reached via different execution paths.

Sources: [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs:623-634]()

### SSA Statement Construction

The analysis computes pseudo-SSA statements per execution context:

```mermaid
graph LR
    subgraph "Statement Translation"
        LowUIRStmt["LowUIR Statement<br/>Put/Store/InterJmp"]
        computeSSAStmt["computeSSAStmt<br/>(stmt, pp, exeCtx)"]
        SSAStmt["SSA Statement<br/>Def/Jmp"]
    end
    
    subgraph "Expression Translation"
        LowUIRExpr["LowUIR Expression<br/>Var/Load/BinOp"]
        computeSSAExpr["computeSSAExpr<br/>(pp, exeCtx, expr)"]
        SSAExpr["SSA Expression<br/>Var/ExprList"]
    end
    
    subgraph "Reaching Definitions"
        UsePoint["Use SensitiveVarPoint"]
        UseDefMap["UseDefMap lookup"]
        DefPoints["Def SensitiveVarPoints"]
        SSAVarList["SSA.ExprList<br/>[var1; var2; ...]"]
        
        UsePoint --> UseDefMap
        UseDefMap --> DefPoints
        DefPoints --> SSAVarList
    end
    
    LowUIRStmt --> computeSSAStmt
    computeSSAStmt --> LowUIRExpr
    LowUIRExpr --> computeSSAExpr
    computeSSAExpr --> UsePoint
    UseDefMap --> SSAExpr
    SSAExpr --> SSAStmt
```

Sources: [src/MiddleEnd/DataFlow/LowUIRSensitiveDataFlow.fs:308-356]()

## Function Detection and Identification

EVM bytecode has no explicit function boundaries. The recovery system identifies functions through three mechanisms:

### 1. Public Function Detection

Public functions are detected by matching function signature patterns in conditional jumps at the entry point (address 0x0):

```mermaid
graph TB
    CondJump["Conditional Jump<br/>at entry point"]
    hasFuncSigExpr["hasFuncSigExpr<br/>Check for signature pattern"]
    Pattern1["Pattern: (msg.data DIV exp(2, 0xe0)) AND 0xffffffff"]
    Pattern2["Pattern: (msg.data SHR shift) AND 0xffffffff"]
    CompareHash["Compare with<br/>SSA.Num hashBv"]
    
    CondJump --> hasFuncSigExpr
    hasFuncSigExpr --> Pattern1
    hasFuncSigExpr --> Pattern2
    Pattern1 --> CompareHash
    Pattern2 --> CompareHash
```

The `tryDetectPubFunc` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:96-106]() checks if the conditional expression matches the pattern `EQ(hashBv, funcSigExpr)` where:
- `hashBv` is a 4-byte function selector
- `funcSigExpr` extracts the first 4 bytes from `msg.data`

When detected, the true branch target becomes a new public function entry point.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:64-106](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:672-710]()

### 2. Return-Based Function Detection

Functions are identified by analyzing jumps that use incoming variables (fake variables with identifier 0) as targets:

```mermaid
graph LR
    IndirectJump["Indirect Jump<br/>InterJmp(dstExpr)"]
    findRootVars["findRootVarsFromExpr<br/>Extract root variables"]
    CheckFakeVars["Check isFakeVar<br/>(identifier == 0)"]
    
    UsesIncoming{"Uses incoming<br/>variables?"}
    ReturnJump["Return Jump<br/>analyzeReturnInfo"]
    FunctionCandidate["Function Candidate<br/>findAndIntroduceFunction"]
    
    IndirectJump --> findRootVars
    findRootVars --> CheckFakeVars
    CheckFakeVars --> UsesIncoming
    UsesIncoming -->|"Yes"| ReturnJump
    UsesIncoming -->|"No"| FunctionCandidate
```

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:336-353](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:646-670]()

### 3. Function Entry Heuristic

The `findFunctionEntry` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:280-308]() uses heuristics to identify the most likely function entry point along a path from a definition site to a jump:

**Entry Point Exclusion Rules** (in order):

| Rule | Description | Code Reference |
|------|-------------|----------------|
| 1. Abstract nodes | Vertices that are already function abstractions | Line 291 |
| 2. Call-fallthrough nodes | Nodes following abstract vertices | Line 294-296 |
| 3. Fallthrough nodes | Nodes with non-branching predecessors | Line 298-299 |
| 4. Conditional targets | Targets of conditional branches (less likely) | Line 301-303 |

The algorithm traverses from the definition site toward the jump site, skipping vertices matching these exclusion rules.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:280-308](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:628-644]()

## Shared Region Handling

Shared regions are code sequences reachable from multiple function entry points. The system detects and manages these specially to avoid duplication.

### Polymorphic Jump Detection

A polymorphic jump is one whose target expression depends on variables defined at multiple locations:

```mermaid
graph TB
    JumpVertex["Jump Vertex v<br/>InterJmp(dstExpr)"]
    GetJumpDstExpr["getOverApproximatedJumpDstExprOfJmp<br/>Extract target expression"]
    FindRootVars["findRootVarsFromExpr<br/>Get defining variables"]
    HasMultipleDefs["hasMultipleDefSites<br/>Check for multiple ProgramPoints"]
    
    PolyJump{"Polymorphic<br/>Jump?"}
    SharedCandidate["Shared Region Candidate"]
    RegularJump["Regular Jump"]
    
    JumpVertex --> GetJumpDstExpr
    GetJumpDstExpr --> FindRootVars
    FindRootVars --> HasMultipleDefs
    HasMultipleDefs --> PolyJump
    PolyJump -->|"Yes"| SharedCandidate
    PolyJump -->|"No"| RegularJump
```

The `hasPolyJumpTarget` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:158-166]() identifies polymorphic jumps by checking if the root variables of the jump expression have multiple distinct definition sites (different `ProgramPoint` values).

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:137-179]()

### Shared Region Introduction

The `findAndIntroduceSharedRegion` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:226-240]() identifies shared regions by:

1. Finding feasible paths from each definition site to the polymorphic jump
2. Computing the intersection of all paths
3. Selecting the first vertex in the intersection as the region entry point
4. Starting a new function builder for that region

```mermaid
graph LR
    subgraph "Path Analysis"
        DefSite1["Def Site 1"]
        DefSite2["Def Site 2"]
        JumpSite["Jump Site v"]
        
        Path1["Path 1<br/>[d1, a, b, c, v]"]
        Path2["Path 2<br/>[d2, x, b, c, v]"]
        
        DefSite1 --> Path1
        DefSite2 --> Path2
        Path1 --> JumpSite
        Path2 --> JumpSite
    end
    
    subgraph "Intersection"
        intersectPathes["intersectPathes<br/>Find common vertices"]
        CommonPath["[b, c, v]"]
        RegionEntry["Entry: b"]
        
        Path1 --> intersectPathes
        Path2 --> intersectPathes
        intersectPathes --> CommonPath
        CommonPath --> RegionEntry
    end
```

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:226-240](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:181-186]()

## Stack Pointer Tracking

Accurate stack pointer tracking is essential for EVM analysis to:
- Distinguish stack local variables at different offsets
- Determine return target offsets
- Compute function unwinding amounts

### Stack Pointer Delta Computation

The `EVMFuncUserContext` maintains `PerVertexStackPointerDelta` which maps each vertex to its stack pointer change:

```mermaid
graph LR
    Vertex["Basic Block Vertex"]
    GetStmtInfos["GetStmtInfos<br/>Extract statements"]
    ComputeDelta["computeStackPointerDelta<br/>Fold over statements"]
    
    subgraph "Statement Processing"
        InitialSP["Initial SP<br/>BitVector(0x8000000000000000)"]
        PutStmt["Put(SP_reg, expr)"]
        EvalExpr["evalStackPointer<br/>Evaluate ADD/SUB"]
        FinalOffset["Stack Offset (int)"]
        
        InitialSP --> PutStmt
        PutStmt --> EvalExpr
        EvalExpr --> FinalOffset
    end
    
    Vertex --> GetStmtInfos
    GetStmtInfos --> ComputeDelta
    ComputeDelta --> InitialSP
```

The `computeStackPointerDelta` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:116-127]() folds over statements, tracking only assignments to the stack pointer register and evaluating simple arithmetic (ADD/SUB).

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:110-148]()

### Return Target Analysis

When a return jump is detected (jump using an incoming variable), `analyzeReturnInfo` [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:342-353]() extracts:

1. **Return target stack offset**: The offset of the StackVar containing the return address
2. **Stack pointer difference**: The total stack change from entry to return

This information is stored in `EVMFuncUserContext` and used by `EVMFunctionSummarizer` to generate the function's rundown (cleanup code).

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:327-353](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:45-71]()

## Integration with CFG Recovery

### Action Processing

The `onAction` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:839-946]() is the main entry point for processing CFG actions:

| Action Type | Handler | Description |
|-------------|---------|-------------|
| `InitiateCFG` | Inline | Scans entry point and initiates CFG building |
| `ExpandCFG` | `buildCFG` | Expands CFG from given program points |
| `MakeCall` | `handleCall` | Connects call edges to callees |
| `WaitForCallee` | Inline | Waits for callee analysis to complete |
| `UpdateCallEdges` | `updateCallEdges` | Updates call edges when callee NoRet status changes |
| `ResumeAnalysis` | `resumeAnalysis` | Resumes analysis of postponed vertices |

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:839-946]()

### Vertex Postponement and Resumption

When a vertex is not yet analyzed due to incomplete CFG traversal (path-sensitive analysis may skip infeasible paths initially), it is postponed:

```mermaid
graph TB
    VertexV["Vertex v"]
    isExecuted["isExecuted<br/>Check state.PerVertexPossibleExeCtxs"]
    
    Executed{"Executed in<br/>dataflow?"}
    ProcessNow["Process Immediately"]
    Postpone["postponeVertexAnalysis<br/>Add to PostponedVertices"]
    
    ResumeAction["ResumeAnalysis(pp, callback)"]
    ResumableCheck["ResumableVertices.Remove(v)"]
    Callback["Execute callback action"]
    
    VertexV --> isExecuted
    isExecuted --> Executed
    Executed -->|"Yes"| ProcessNow
    Executed -->|"No"| Postpone
    
    Postpone --> ResumeAction
    ResumeAction --> ResumableCheck
    ResumableCheck --> Callback
```

The `postponeVertexAnalysis` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:502-509]() adds the vertex to `PostponedVertices` and pushes a `ResumeAnalysis` action. When the dataflow analysis eventually reaches this vertex, it moves from `PostponedVertices` to `ResumableVertices`, allowing the CFG recovery to continue.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:502-509](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:806-831]()

### Vertex Removal and Reconnection

When new functions or shared regions are discovered, the system may need to remove and reconnect vertices:

```mermaid
graph LR
    RemoveAndReanalyze["removeAndReanalyze<br/>(ctx, cfgRec, srcV, newEP)"]
    CheckVertex["Check if vertex<br/>at newEP exists"]
    
    NotExists{"Exists?"}
    Reanalyze["reanalyzeVertex<br/>Push ExpandCFG action"]
    RemoveReachable["removeReachableVertices<br/>DFS removal"]
    ReanalyzeIncomings["Reanalyze<br/>incoming vertices"]
    
    RemoveAndReanalyze --> CheckVertex
    CheckVertex --> NotExists
    NotExists -->|"No"| Reanalyze
    NotExists -->|"Yes"| RemoveReachable
    RemoveReachable --> ReanalyzeIncomings
```

The `removeAndReanalyze` function [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:210-217]() is used with the `UsesOptimizedReload` flag to avoid full function reloading when introducing new functions or shared regions.

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMCFGRecovery.fs:187-224]()

## Function Summarization

`EVMFunctionSummarizer` creates function abstractions that model the function's behavior for inter-procedural analysis.

### Rundown Generation

The summarizer generates a rundown (function cleanup code) based on the function's return status:

**NoRet Functions**: Single `Terminate` side effect [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:60]()

**Returning Functions**: Three-statement sequence [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:45-56]():
1. Load return target from stack: `Put(jumpDstVar, Load(SP + retStackOff))`
2. Restore stack pointer: `Put(SP, SP + unwindingAmount)`
3. Jump to return target: `InterJmp(jumpDstVar)`

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:38-72]()

### Context Information

`EVMFuncUserContext` provides the summarizer with:

| Field | Type | Description |
|-------|------|-------------|
| `StackPointerDiff` | `Option<uint64>` | Total stack change from entry to return |
| `ReturnTargetStackOff` | `uint64` | Stack offset where return address is stored |
| `IsPublicFunction` | `bool` | Whether this is a public entry point |
| `IsSharedRegion` | `bool` | Whether this is shared code |

Sources: [src/MiddleEnd/ControlFlowAnalysis/Strategies/EVMFunctionSummarizer.fs:79-191]()

---

# Page: Dominance Analysis

# Dominance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs](src/MiddleEnd/BinGraph.Tests/DominanceTests.fs)
- [src/MiddleEnd/BinGraph.Tests/Program.fs](src/MiddleEnd/BinGraph.Tests/Program.fs)
- [src/MiddleEnd/BinGraph/B2R2.MiddleEnd.BinGraph.fsproj](src/MiddleEnd/BinGraph/B2R2.MiddleEnd.BinGraph.fsproj)
- [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs](src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs](src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs)
- [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs](src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs)
- [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs](src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs](src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs](src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs](src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs](src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs)
- [src/MiddleEnd/BinGraph/GraphUtils.fs](src/MiddleEnd/BinGraph/GraphUtils.fs)
- [src/MiddleEnd/BinGraph/IDiGraph.fs](src/MiddleEnd/BinGraph/IDiGraph.fs)
- [src/MiddleEnd/BinGraph/IDiGraphAccessible.fs](src/MiddleEnd/BinGraph/IDiGraphAccessible.fs)
- [src/MiddleEnd/BinGraph/IDominance.fs](src/MiddleEnd/BinGraph/IDominance.fs)

</details>



## Purpose and Scope

This document describes the dominance analysis subsystem in B2R2's `MiddleEnd.BinGraph` module. Dominance analysis computes dominance and post-dominance relationships between vertices in control flow graphs, which is essential for SSA transformation, optimization passes, and control dependence analysis.

For information about SSA transformation that consumes dominance analysis results, see [SSA Transformation](#4.3.2). For CFG construction that produces the graphs analyzed here, see [CFG Recovery System](#4.1).

## Overview

Dominance analysis identifies which basic blocks in a control flow graph "dominate" other blocks. A vertex `A` **dominates** vertex `B` if every path from the entry point to `B` must pass through `A`. The **immediate dominator** (idom) of a vertex is its closest strict dominator. These relationships form a **dominator tree** where each node's children are those it immediately dominates.

Post-dominance is the dual concept: vertex `A` **post-dominates** vertex `B` if every path from `B` to an exit must pass through `A`.

The **dominance frontier** of a vertex `v` is the set of vertices where `v`'s dominance "stops" - vertices that have a predecessor dominated by `v` but are not strictly dominated by `v` themselves.

Sources: [src/MiddleEnd/BinGraph/IDominance.fs:29-38]()

## Core Interface: IDominance

```mermaid
graph TB
    subgraph "IDominance Interface"
        IDom["IDominance&lt;'V, 'E&gt;"]
        
        IDom --> Doms["Dominators(v)<br/>Returns all dominators"]
        IDom --> Idom["ImmediateDominator(v)<br/>Returns closest dominator"]
        IDom --> DomTree["DominatorTree<br/>Tree representation"]
        IDom --> DF["DominanceFrontier(v)<br/>Frontier computation"]
        
        IDom --> PDoms["PostDominators(v)<br/>Returns all post-dominators"]
        IDom --> PIdom["ImmediatePostDominator(v)<br/>Returns closest post-dominator"]
        IDom --> PDomTree["PostDominatorTree<br/>Tree representation"]
        IDom --> PDF["PostDominanceFrontier(v)<br/>Frontier computation"]
    end
    
    subgraph "Supporting Types"
        DT["DominatorTree&lt;'V, 'E&gt;<br/>GetRoot()<br/>GetChildren(v)"]
        DFProv["IDominanceFrontierProvider<br/>Creates frontier instances"]
    end
    
    DomTree --> DT
    PDomTree --> DT
    DF --> DFProv
    PDF --> DFProv
```

**Core Interface: IDominance and Supporting Types**

The `IDominance<'V, 'E>` interface provides a unified API for querying both forward dominance and post-dominance relationships. All algorithm implementations expose this interface.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Dominators` | `IEnumerable<IVertex<'V>>` | Returns all vertices that dominate the given vertex |
| `ImmediateDominator` | `IVertex<'V> \| null` | Returns the immediate dominator, or null for roots |
| `DominatorTree` | `DominatorTree<'V, 'E>` | Returns the dominator tree structure |
| `DominanceFrontier` | `IEnumerable<IVertex<'V>>` | Returns the dominance frontier of a vertex |
| `PostDominators` | `IEnumerable<IVertex<'V>>` | Returns all vertices that post-dominate the given vertex |
| `ImmediatePostDominator` | `IVertex<'V> \| null` | Returns the immediate post-dominator, or null for exits |
| `PostDominatorTree` | `DominatorTree<'V, 'E>` | Returns the post-dominator tree structure |
| `PostDominanceFrontier` | `IEnumerable<IVertex<'V>>` | Returns the post-dominance frontier |

Sources: [src/MiddleEnd/BinGraph/IDominance.fs:30-38](), [src/MiddleEnd/BinGraph/IDominance.fs:60-84]()

## Dominance Algorithms

B2R2 provides five different algorithms for computing dominance relationships, each with different performance characteristics:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        Iter["IterativeDominance<br/>Simple fixed-point iteration"]
        SLT["SimpleLengauerTarjanDominance<br/>LT without balancing"]
        LT["LengauerTarjanDominance<br/>LT with tree balancing"]
        SNCA["SemiNCADominance<br/>Semi-NCA algorithm"]
        Cooper["CooperDominance<br/>Cooper et al. algorithm"]
        DBS["DepthBasedSearchDominance<br/>Dynamic updates"]
    end
    
    subgraph "All Implement"
        IFace["IDominance&lt;'V, 'E&gt;"]
    end
    
    Iter --> IFace
    SLT --> IFace
    LT --> IFace
    SNCA --> IFace
    Cooper --> IFace
    DBS --> IFace
    
    subgraph "Creation Pattern"
        Create["AlgorithmName.create<br/>graph -> dfProvider -> IDominance"]
    end
    
    IFace --> Create
```

**Dominance Algorithm Implementations**

### IterativeDominance

The simplest algorithm that computes dominators using fixed-point iteration. It repeatedly refines dominator sets until convergence.

**Algorithm**: For each vertex `v`, initialize `dom(v) = All Vertices` (except roots where `dom(root) = {root}`). Then iterate: `dom(v) = {v} ∪ (∩ dom(p) for all predecessors p)` until no changes occur.

**Time Complexity**: O(V²) in worst case, slower than other algorithms but simple to understand.

**Key Functions**:
- `computeDoms`: Main fixed-point iteration [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs:31-50]()
- `computeIDoms`: Extract immediate dominators from dominator sets [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs:52-70]()
- `create`: Entry point [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs:143-144]()

Sources: [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs:25-144]()

### LengauerTarjanDominance

The sophisticated implementation of Lengauer and Tarjan's 1979 algorithm with ancestor forest balancing for improved performance.

**Algorithm**: Uses depth-first search numbering, path compression, and semi-dominator computation. The key insight is that semi-dominators can be computed efficiently, then refined to immediate dominators.

**Key Data Structures** (`LTDomInfo`):
- `DFPre`: Depth-first pre-order numbering (Vertex ID → DFNum)
- `Vertex`: Mapping from DFNum to vertex
- `Label`: For path compression - points to vertex with minimal semi-dominator
- `Semi`: Semi-dominator numbers
- `Ancestor`, `Parent`, `Child`, `Size`: For balanced ancestor forest
- `Bucket`: Vertices sharing the same semi-dominator
- `IDom`: Immediate dominator mapping

**Key Functions**:
- `prepare`: DFS traversal and initialization [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:93-103]()
- `eval`: Path compression with label tracking [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:123-129]()
- `link`: Balanced forest insertion [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:139-159]()
- `computeIDom`: Main algorithm loop [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:194-216]()

**Time Complexity**: O(E·α(E,V)) where α is the inverse Ackermann function, nearly linear in practice.

Sources: [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:25-295]()

### SimpleLengauerTarjanDominance

Simplified version of Lengauer-Tarjan that omits the tree balancing optimization in `link`, making it easier to understand but slightly slower.

**Difference from LengauerTarjanDominance**: The `link` function is much simpler - just sets `Ancestor[w] <- v` instead of balancing [src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs:133-135]().

**Time Complexity**: O(E·log V) - still very efficient.

Sources: [src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs:25-271]()

### SemiNCADominance

The Semi-NCA algorithm by Georgiadis and Tarjan (2004), which simplifies the Lengauer-Tarjan algorithm while maintaining efficiency.

**Algorithm**: Similar to Lengauer-Tarjan but uses a simpler dominator computation based on Nearest Common Ancestor (NCA) queries in the spanning tree.

**Key Functions**:
- `computeDom`: Computes dominators using NCA-based queries [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs:141-143]()
- `create`: Entry point [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs:247-250]()
- `updateInfo`: Supports dynamic updates [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs:262-265]()

**Time Complexity**: O(E·α(E,V)), similar to Lengauer-Tarjan.

**Dynamic Updates**: Supports efficient re-computation after graph modifications via `updateInfo`.

Sources: [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs:25-265]()

### CooperDominance

Keith Cooper's simple iterative algorithm from 2001, which is easier to implement than Lengauer-Tarjan while remaining efficient on typical CFGs.

**Algorithm**: Uses reverse post-order traversal for quick convergence. For each vertex, intersects its predecessors' immediate dominators.

**Key Functions**:
- `intersect`: Finds common dominator by walking up idom chain [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs:90-98]()
- `computeIDom`: Iterative refinement using intersect [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs:120-132]()

**Time Complexity**: O(V·E) worst case, but very fast on real-world CFGs due to RPO ordering.

**Traversal Order**: Uses either DFS post-order or BFS reverse order based on compilation flag `COOPER_USE_DFS` [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs:59-63]().

Sources: [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs:25-199]()

### DepthBasedSearchDominance

A dynamic dominance algorithm based on Georgiadis et al. (2012) that efficiently updates dominance information when edges are inserted into the graph.

**Use Case**: When constructing CFGs incrementally or performing transformations that add edges, this algorithm can update dominance information without full recomputation.

**Algorithm**: Maintains depth information in the dominator tree and uses depth-based search to find affected vertices when edges are inserted.

**Key Data Structures** (`DBSDomInfo`):
- `Reachable`: Set of reachable vertex IDs
- `IDom`: Vertex ID to immediate dominator ID mapping
- `Children`: Dominator tree children sets
- `Depth`: Depth in dominator tree
- `StaticAlgo`: Which static algorithm to use for sub-graphs

**Key Functions**:
- `updateDomTree`: Updates tree when edge is added between reachable vertices [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:177-183]()
- `constructSubGraph`: Builds sub-graph for newly reachable vertices [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:207-214]()
- `insert`: Main insertion handler [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:241-262]()
- `updateInfo`: Public API for edge insertion [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:418-420]()

**Static Algorithm Selection**: Can use any of the five static algorithms (`Iterative`, `SLT`, `LT`, `SemiNCA`, `Cooper`) for computing dominance in newly reachable sub-graphs [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:33-43]().

Sources: [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs:25-420]()

## Dummy Root Handling

All algorithms handle graphs with multiple entry points by creating a dummy root vertex that dominates all actual roots.

```mermaid
graph TB
    subgraph "Original Graph"
        R1["Root 1"]
        R2["Root 2"]
        A["Vertex A"]
        B["Vertex B"]
        
        R1 --> A
        R2 --> B
        A --> B
    end
    
    subgraph "With Dummy Root"
        DR["DummyRoot<br/>(ID = -1)"]
        R1_["Root 1"]
        R2_["Root 2"]
        A_["Vertex A"]
        B_["Vertex B"]
        
        DR --> R1_
        DR --> R2_
        R1_ --> A_
        R2_ --> B_
        A_ --> B_
    end
```

**Dummy Root Pattern for Multiple Entry Points**

The dummy root ensures all vertices have a well-defined dominator, even the entry points. When querying `ImmediateDominator` for an actual root, the algorithm returns `null` instead of exposing the dummy root.

**Implementation**:
- Created via `GraphUtils.makeDummyVertex()` with ID = -1 [src/MiddleEnd/BinGraph/GraphUtils.fs:40-49]()
- Added to dominator info structures [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:88](), [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs:54]()
- Filtered in `idomAux` functions to return null for roots [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:229-233]()

Sources: [src/MiddleEnd/BinGraph/GraphUtils.fs:38-49](), [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:68-88]()

## Dominance Frontier Computation

Two algorithms are provided for computing dominance frontiers, both implementing `IDominanceFrontierProvider`:

```mermaid
graph LR
    subgraph "Frontier Providers"
        Cytron["CytronDominanceFrontier<br/>Bottom-up tree traversal"]
        CooperDF["CooperDominanceFrontier<br/>Top-down with runner"]
    end
    
    subgraph "Interface"
        Provider["IDominanceFrontierProvider"]
        CreateDF["CreateIDominanceFrontier<br/>(graph, dominance, isPostDom)"]
    end
    
    Cytron --> Provider
    CooperDF --> Provider
    Provider --> CreateDF
    
    subgraph "Returns"
        DF["IDominanceFrontier<br/>DominanceFrontier(v)"]
    end
    
    CreateDF --> DF
```

**Dominance Frontier Algorithm Providers**

### CytronDominanceFrontier

Based on Cytron et al.'s 1991 TOPLAS paper "Efficiently Computing Static Single Assignment Form". Computes frontiers using a bottom-up traversal of the dominator tree.

**Algorithm**:
1. Traverse dominator tree bottom-up
2. For each vertex `v`, frontier initially contains successors not immediately dominated by `v`
3. Add vertices from children's frontiers that aren't immediately dominated by `v`

**Key Functions**:
- `traverseBottomUp`: Creates bottom-up traversal order [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs:34-42]()
- `computeDF`: Main computation [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs:45-65]()

Sources: [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs:30-72]()

### CooperDominanceFrontier

Based on Cooper et al.'s 2001 SPE paper. Uses a simpler approach with a "runner" that walks up the dominator tree.

**Algorithm**: For each vertex with multiple predecessors, walk up from each predecessor's idom until reaching the vertex's idom, adding the vertex to each runner's frontier.

**Key Function**:
- `computeDF`: Single pass over all vertices with runner loop [src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs:33-51]()

**Performance**: Often faster in practice due to simpler logic and better cache locality.

Sources: [src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs:30-58]()

## Post-Dominance Computation

Post-dominance is computed by reversing the graph and applying the same algorithms. All implementations follow this pattern:

```mermaid
graph TB
    subgraph "Post-Dominance Pattern"
        FwG["Forward Graph<br/>(original)"]
        BwG["Backward Graph<br/>(reversed)"]
        
        Rev["GraphUtils.findExits<br/>+ g.Reverse"]
        
        FwG --> Rev
        Rev --> BwG
        
        FwDom["Forward Dominance<br/>(Dominators)"]
        BwDom["Backward Dominance<br/>(Post-Dominators)"]
        
        FwG --> FwDom
        BwG --> BwDom
    end
    
    subgraph "Lazy Evaluation"
        BwLazy["Lazy&lt;IDiGraphAccessible&gt;<br/>Computed on first access"]
        BwInfo["Lazy&lt;DomInfo&gt;<br/>Computed on demand"]
    end
    
    Rev --> BwLazy
    BwDom --> BwInfo
```

**Post-Dominance via Graph Reversal**

**Implementation Pattern**:
1. Find exit vertices using `GraphUtils.findExits` [src/MiddleEnd/BinGraph/GraphUtils.fs:104-108]()
2. Reverse graph using `g.Reverse` with exits as new roots
3. Compute dominance on reversed graph (lazily)
4. Expose as post-dominance through `IDominance` interface

**Lazy Evaluation**: Both the backward graph and its dominance info are wrapped in `Lazy<>` to avoid computation unless post-dominance is actually queried [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:287-290]().

Sources: [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs:284-291](), [src/MiddleEnd/BinGraph/GraphUtils.fs:100-108]()

## Usage Example

```fsharp
// Typical usage in SSA transformation
let graph: IDiGraph<BasicBlock, EdgeLabel> = (* ... build CFG ... *)

// Create dominance analysis with Cytron's DF algorithm
let dfProvider = CytronDominanceFrontier()
let dom = CooperDominance.create graph dfProvider

// Query immediate dominator
let idom = dom.ImmediateDominator someVertex

// Get dominance frontier for Phi placement
let df = dom.DominanceFrontier someVertex

// Iterate over dominator tree
let domTree = dom.DominatorTree
for child in domTree.GetChildren someVertex do
    // Process dominated vertices...
```

**Common Usage Pattern**: SSA transformation uses dominance frontiers to determine where to place Phi functions. The SSA lifter creates dominance analysis using `CooperDominance` or `SemiNCADominance` as they offer good performance characteristics [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:47-74]().

Sources: [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:47-74](), [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs:67-71]()

## Performance Characteristics

Based on the benchmark infrastructure in [src/MiddleEnd/BinGraph.Tests/Program.fs]():

| Algorithm | Static | Dynamic | Best For |
|-----------|--------|---------|----------|
| `IterativeDominance` | Baseline (slowest) | N/A | Educational purposes |
| `SimpleLengauerTarjanDominance` | Fast | N/A | Good balance of simplicity and speed |
| `LengauerTarjanDominance` | Very Fast | N/A | Large graphs, maximum performance |
| `SemiNCADominance` | Very Fast | Supported | Large graphs with updates |
| `CooperDominance` | Fast | N/A | Typical CFGs, simple implementation |
| `DepthBasedSearchDominance` | Fast | Very Fast | Incremental CFG construction |

**Dominance Frontier**:
- `CytronDominanceFrontier`: Standard, bottom-up traversal
- `CooperDominanceFrontier`: Often faster due to simpler logic

**Benchmark Categories**:
- Static: Computing dominance for a complete graph
- Dynamic: Updating dominance after edge insertions

The benchmark suite tests graphs ranging from 99-150 vertices to 9603-13419 vertices from real binaries [src/MiddleEnd/BinGraph.Tests/Program.fs:58-72]().

Sources: [src/MiddleEnd/BinGraph.Tests/Program.fs:52-231]()

## Integration with B2R2

Dominance analysis is primarily used by:

1. **SSA Transformation** (see [SSA Transformation](#4.3.2)): Uses dominance frontiers to place Phi functions correctly
2. **Control Dependence Analysis**: Uses post-dominance to identify control dependencies
3. **Loop Analysis**: Uses dominance to identify loop headers and natural loops
4. **Optimization Passes**: Many optimizations require dominance information

The analysis operates on `IDiGraph<'V, 'E>` instances, making it generic and reusable across different graph types (e.g., `LowUIRCFG`, `SSACFG`).

Sources: [src/MiddleEnd/BinGraph/B2R2.MiddleEnd.BinGraph.fsproj:25-33]()

---

# Page: Function Representation

# Function Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MiddleEnd/ControlFlowAnalysis/Function.fs](src/MiddleEnd/ControlFlowAnalysis/Function.fs)

</details>



## Purpose and Scope

This document describes the `Function` type, which represents an analyzed function in a binary program. The `Function` type is the primary output of B2R2's CFG recovery system and serves as the container for all function-level analysis results including control flow graphs, caller/callee relationships, jump table information, and non-returning status.

For information about how functions are discovered and built, see [CFG Recovery System](#4.1). For details on the control flow graph structure contained within functions, see [Basic Block Management](#4.2). For function summarization used during inter-procedural analysis, see [CFG Recovery Strategies](#4.1.3).

## Overview

The `Function` type is defined in [src/MiddleEnd/ControlFlowAnalysis/Function.fs]() and represents a continuous chunk of code in a binary. Each function is uniquely identified by its entry point address and contains:

- A `LowUIRCFG` representing the function's control flow
- Call graph information (callers and callees)
- Jump table metadata
- Non-returning status for optimizations
- External linkage information

Functions may overlap in rare cases, typically when an incoming edge targets the middle of an existing function, causing a new function to be created.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:31-43]()

## Function Type Structure

```mermaid
classDiagram
    class Function {
        -Addr entryPoint
        -string name
        -LowUIRCFG cfg
        -NonReturningStatus isNoRet
        -SortedList~CallSite, CalleeKind~ callees
        -HashSet~Addr~ callers
        -List~JmpTableInfo~ jmptbls
        -bool isExtern
        +EntryPoint Addr
        +ID string
        +Name string
        +CFG LowUIRCFG
        +NoRet NonReturningStatus
        +Callees SortedList~CallSite, CalleeKind~
        +Callers HashSet~Addr~
        +JumpTables List~JmpTableInfo~
        +IsExternal bool
    }
    
    class ILinkage {
        <<interface>>
        +IsExternal bool
    }
    
    class LowUIRCFG {
        +Vertices
        +Edges
    }
    
    class CallSite {
        +Address
        +Instruction
    }
    
    class CalleeKind {
        <<enumeration>>
        InternalCallee
        ExternalCallee
        UnknownCallee
    }
    
    class NonReturningStatus {
        <<enumeration>>
        Unknown
        Returning
        NonReturning
    }
    
    class JmpTableInfo {
        +JumpTableAddr
        +IndexVar
        +Targets
    }
    
    Function ..|> ILinkage
    Function --> LowUIRCFG : contains
    Function --> CallSite : maps to CalleeKind
    Function --> JmpTableInfo : contains list
    Function --> NonReturningStatus : has
```

**Diagram: Function Type Class Structure**

The `Function` type implements the `ILinkage` interface to indicate whether it represents an external library function or an internal binary function.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:35-75]()

## Core Properties

### Entry Point and Identity

| Property | Type | Description |
|----------|------|-------------|
| `EntryPoint` | `Addr` | The memory address where the function begins execution |
| `ID` | `string` | Unique identifier derived from entry point using `Addr.toFuncName` |
| `Name` | `string` | Human-readable function name from symbols or analysis |

The `ID` property provides a unique string representation of the entry point, ensuring functions can be distinguished even when they share the same symbolic name.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:48-56]()

### Control Flow Graph

The `CFG` property contains a `LowUIRCFG` representing the function's control flow structure. This includes:

- All basic blocks within the function
- Control flow edges between blocks
- Call sites and their targets
- Jump table dispatch logic

For internal functions, this CFG is fully populated during CFG recovery. For external library functions, a dummy empty CFG is used since their implementation is not available in the binary.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:58-59]()

### Call Graph Information

```mermaid
graph TB
    subgraph "Function A (0x1000)"
        A_CFG["CFG with call sites"]
        A_Callees["Callees: SortedList<CallSite, CalleeKind>"]
        A_Callers["Callers: HashSet<Addr>"]
    end
    
    subgraph "Function B (0x2000)"
        B_CFG["CFG"]
        B_Callers["Callers: {0x1000}"]
    end
    
    subgraph "Function C (0x3000)"
        C_CFG["CFG"]
        C_Callers["Callers: {0x1000}"]
    end
    
    A_CFG -->|"Call at 0x1050"| B_CFG
    A_CFG -->|"Call at 0x1080"| C_CFG
    
    A_Callees -->|"0x1050 -> InternalCallee(0x2000)"| B_CFG
    A_Callees -->|"0x1080 -> InternalCallee(0x3000)"| C_CFG
    
    B_Callers -->|"Contains 0x1000"| A_CFG
    C_Callers -->|"Contains 0x1000"| A_CFG
```

**Diagram: Bidirectional Call Graph Tracking**

| Property | Type | Purpose |
|----------|------|---------|
| `Callees` | `SortedList<CallSite, CalleeKind>` | Maps each call site in this function to the kind of callee (internal, external, unknown) |
| `Callers` | `HashSet<Addr>` | Set of entry point addresses that call this function |

The `Callees` collection is sorted by call site address for efficient lookup. The `Callers` set enables reverse traversal of the call graph, which is essential for inter-procedural analyses.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:64-68]()

### Non-Returning Status

The `NoRet` property indicates whether the function returns to its caller:

- `NonReturningStatus.Unknown`: Analysis has not determined the status
- `NonReturningStatus.Returning`: Function returns normally
- `NonReturningStatus.NonReturning`: Function does not return (e.g., `exit`, `abort`, `longjmp`)

This information is computed by the `CondAwareNoretAnalysis` and is used to optimize CFG construction by pruning unreachable code after calls to non-returning functions.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:62]()

### Jump Tables

The `JumpTables` property contains a list of `JmpTableInfo` structures identifying switch-case constructs within the function. Each entry includes:

- The address of the jump table data
- The index variable used for table lookup
- The set of possible target addresses

This information is populated by the `JmpTableAnalysis` during CFG recovery and is used to resolve indirect jumps to their possible targets.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:70-71]()

### External Linkage

The `IsExternal` property (from the `ILinkage` interface) distinguishes between:

- **Internal functions**: Functions whose code exists in the analyzed binary
- **External functions**: Library functions referenced but not defined in the binary

External functions have minimal CFG representation since their implementation is not available for analysis.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:73-74]()

## Construction Patterns

The `Function` type provides two constructor patterns to handle internal and external functions differently.

```mermaid
graph TD
    subgraph "Full Constructor"
        FC["Function(entryPoint, name, cfg,<br/>isNoRet, callees, callers,<br/>jmptbls, isExtern)"]
        FC_Usage["Used by InternalFnCFGBuilder<br/>after CFG recovery completes"]
    end
    
    subgraph "External Constructor"
        EC["Function(entryPoint, name,<br/>noret, callers,<br/>jmptbls, isExtern)"]
        EC_Dummy["Creates dummy LowUIRCFG()<br/>Sets callees = null"]
        EC_Usage["Used by ExternalFnCFGBuilder<br/>for library functions"]
    end
    
    FC --> FC_Usage
    EC --> EC_Dummy
    EC_Dummy --> EC_Usage
```

**Diagram: Two Function Construction Patterns**

### Full Constructor

The primary constructor [src/MiddleEnd/ControlFlowAnalysis/Function.fs:35-42]() accepts all properties and is used by `InternalFnCFGBuilder` when CFG recovery completes for a function defined in the binary. All fields are provided explicitly:

```
Function(entryPoint, name, cfg, isNoRet, callees, callers, jmptbls, isExtern)
```

### External Constructor

The simplified constructor [src/MiddleEnd/ControlFlowAnalysis/Function.fs:44-46]() is used for external library functions where no CFG is available:

```
Function(entryPoint, name, noret, callers, jmptbls, isExtern)
```

This constructor creates a dummy empty `LowUIRCFG` and sets `callees` to `null` since external functions have no internal call sites to track.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:35-46]()

## Integration with Analysis Pipeline

```mermaid
graph LR
    subgraph "CFG Recovery"
        Mission["RecoveryMission"]
        BuilderTable["CFGBuilderTable"]
        InternalBuilder["InternalFnCFGBuilder"]
        ExternalBuilder["ExternalFnCFGBuilder"]
    end
    
    subgraph "Analysis Passes"
        BBLFactory["BBLFactory<br/>(creates basic blocks)"]
        DataFlow["DataFlow Analyses<br/>(constant prop, etc)"]
        JmpAnalysis["JmpTableAnalysis"]
        NoRetAnalysis["CondAwareNoretAnalysis"]
    end
    
    subgraph "Function Output"
        Function["Function object<br/>(final result)"]
        CFG["LowUIRCFG"]
        CallGraph["Callees/Callers"]
        JmpInfo["JumpTables"]
    end
    
    Mission --> BuilderTable
    BuilderTable --> InternalBuilder
    BuilderTable --> ExternalBuilder
    
    InternalBuilder --> BBLFactory
    BBLFactory --> DataFlow
    DataFlow --> JmpAnalysis
    DataFlow --> NoRetAnalysis
    
    InternalBuilder --> Function
    ExternalBuilder --> Function
    
    Function --> CFG
    Function --> CallGraph
    Function --> JmpInfo
```

**Diagram: Function Creation in the Analysis Pipeline**

The `Function` type serves as the final output container after CFG recovery completes. The process involves:

1. **Discovery**: `RecoveryMission` initiates function discovery at entry points
2. **Building**: `InternalFnCFGBuilder` or `ExternalFnCFGBuilder` constructs the function
3. **Analysis**: Various analyses populate CFG, jump tables, and non-returning status
4. **Output**: Complete `Function` object with all metadata

Functions are stored in collections (typically dictionaries keyed by entry point address) and are accessed by subsequent analysis passes or tools like FileViewer and REPL.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:35-75]()

## Usage Patterns

### Querying Function Properties

```
let func: Function = (* obtained from analysis *)
let entryAddr = func.EntryPoint
let isExternal = (func :> ILinkage).IsExternal
let callSites = func.Callees
let doesNotReturn = func.NoRet = NonReturningStatus.NonReturning
```

### Traversing Call Graph

```
// Find all functions called by this function
for kvp in func.Callees do
    let callSite = kvp.Key
    let calleeKind = kvp.Value
    (* process callee *)

// Find all functions that call this function
for callerAddr in func.Callers do
    (* process caller *)
```

### Working with CFG

```
let cfg = func.CFG
let vertices = cfg.GetVertices()
let entryBlock = cfg.GetEntry()
(* perform CFG-based analysis *)
```

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:48-74]()

## Summary

The `Function` type provides a comprehensive representation of analyzed functions, serving as:

- A container for the function's control flow graph
- A node in the inter-procedural call graph
- A repository for analysis results (jump tables, non-returning status)
- A distinction between internal and external functions

This type is central to B2R2's analysis infrastructure, bridging the gap between low-level instruction lifting and high-level program understanding. All Middle-End analyses either populate or consume `Function` objects, making them the primary artifact of the CFG recovery process.

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/Function.fs:1-75]()

---

# Page: Concrete Evaluation

# Concrete Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.b2r2-ci.json](.b2r2-ci.json)
- [src/MiddleEnd/ConcEval/B2R2.MiddleEnd.ConcEval.fsproj](src/MiddleEnd/ConcEval/B2R2.MiddleEnd.ConcEval.fsproj)
- [src/MiddleEnd/ConcEval/ConcEvalValue.fs](src/MiddleEnd/ConcEval/ConcEvalValue.fs)
- [src/MiddleEnd/ConcEval/EvalState.fs](src/MiddleEnd/ConcEval/EvalState.fs)
- [src/MiddleEnd/ConcEval/EvalUtils.fs](src/MiddleEnd/ConcEval/EvalUtils.fs)
- [src/MiddleEnd/ConcEval/Evaluator.fs](src/MiddleEnd/ConcEval/Evaluator.fs)
- [src/MiddleEnd/ConcEval/IMemory.fs](src/MiddleEnd/ConcEval/IMemory.fs)
- [src/MiddleEnd/ConcEval/Labels.fs](src/MiddleEnd/ConcEval/Labels.fs)
- [src/MiddleEnd/ConcEval/NonsharableMemory.fs](src/MiddleEnd/ConcEval/NonsharableMemory.fs)
- [src/MiddleEnd/ConcEval/SafeEvaluator.fs](src/MiddleEnd/ConcEval/SafeEvaluator.fs)
- [src/MiddleEnd/ConcEval/SharableMemory.fs](src/MiddleEnd/ConcEval/SharableMemory.fs)
- [src/MiddleEnd/ConcEval/Variables.fs](src/MiddleEnd/ConcEval/Variables.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs](src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs)
- [src/RearEnd/Repl/ReplState.fs](src/RearEnd/Repl/ReplState.fs)

</details>



The Concrete Evaluation system provides concrete execution capabilities for LowUIR statements, enabling B2R2 to interpret and execute intermediate representation code as if running on a virtual CPU. This system is fundamental for testing, symbolic execution, interactive analysis via the REPL, and supporting CFG recovery through path-sensitive analysis.

For information about the LowUIR intermediate representation itself, see [BinIR: Intermediate Representation](#2.4). For details about how concrete evaluation supports CFG construction, see [CFG Recovery System](#4.1). For the interactive REPL tool that uses this evaluator, see [REPL](#5.4).

## Architecture Overview

The concrete evaluation system consists of several interconnected components that work together to execute LowUIR statements:

```mermaid
graph TB
    subgraph "Core State Management"
        EvalState["EvalState<br/>(EvalState.fs)"]
        Variables["Variables<br/>(Variables.fs)"]
        Labels["Labels<br/>(Labels.fs)"]
        IMemory["IMemory<br/>(IMemory.fs)"]
        
        EvalState --> Variables
        EvalState --> Labels
        EvalState --> IMemory
    end
    
    subgraph "Memory Implementations"
        NonShareMem["NonsharableMemory<br/>(NonsharableMemory.fs)<br/>Dictionary-based"]
        ShareMem["SharableMemory<br/>(SharableMemory.fs)<br/>ConcurrentDictionary-based"]
        
        NonShareMem -.implements.-> IMemory
        ShareMem -.implements.-> IMemory
    end
    
    subgraph "Evaluators"
        Evaluator["Evaluator<br/>(Evaluator.fs)<br/>Exception-based"]
        SafeEval["SafeEvaluator<br/>(SafeEvaluator.fs)<br/>Result-based"]
        
        Evaluator --> EvalState
        SafeEval --> EvalState
    end
    
    subgraph "Value Types"
        ConcEvalValue["ConcEvalValue<br/>(ConcEvalValue.fs)<br/>Undef | Def BitVector"]
        EvalUtils["EvalUtils<br/>(EvalUtils.fs)<br/>Exceptions, constants"]
        
        SafeEval --> ConcEvalValue
        Evaluator --> EvalUtils
    end
    
    subgraph "Consumers"
        REPL["REPL<br/>(ReplState.fs)"]
        CFGEval["CFGEvaluator<br/>(CFGEvaluator.fs)"]
        
        REPL --> Evaluator
        CFGEval --> SafeEval
    end
```

**Sources:** [src/MiddleEnd/ConcEval/B2R2.MiddleEnd.ConcEval.fsproj:10-20](), [src/MiddleEnd/ConcEval/EvalState.fs:34-60](), [src/MiddleEnd/ConcEval/Evaluator.fs:25-27](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:25-27]()

## EvalState: The Evaluation Context

`EvalState` represents a single-threaded CPU context that maintains all state during concrete execution. It tracks registers, temporary variables, memory, labels, and execution flow within instructions.

### State Components

| Component | Type | Purpose |
|-----------|------|---------|
| `PC` | `uint64` | Current program counter |
| `StmtIdx` | `int` | Index of current statement within instruction |
| `CurrentInsLen` | `uint32` | Length of current instruction in bytes |
| `Registers` | `Variables` | Named register values (RegisterID → BitVector) |
| `Temporaries` | `Variables` | Temporary variable values (int → BitVector) |
| `Memory` | `IMemory` | Memory state (Addr → byte) |
| `Labels` | `Labels` | Label-to-statement-index mapping |
| `IsInstrTerminated` | `bool` | Whether current instruction execution is complete |
| `NeedToEvaluateIEMark` | `bool` | Whether to evaluate IEMark for PC advancement |
| `IgnoreUndef` | `bool` | Whether to silently skip undefined expressions |

**Sources:** [src/MiddleEnd/ConcEval/EvalState.fs:34-71](), [src/MiddleEnd/ConcEval/EvalState.fs:72-111]()

### Execution Flow Control

The execution model operates at two levels: instruction-level and statement-level. Each machine instruction lifts to multiple LowUIR statements, and `EvalState` manages both levels:

```mermaid
graph LR
    subgraph "Instruction Lifecycle"
        PrepareInstr["PrepareInstrEval()<br/>Reset stmt index<br/>Update labels"]
        NextStmt["NextStmt()<br/>Increment StmtIdx"]
        AbortInstr["AbortInstr()<br/>Set IsInstrTerminated<br/>Optionally set NeedToEvaluateIEMark"]
        AdvancePC["AdvancePC(len)<br/>PC += len"]
        
        PrepareInstr --> NextStmt
        NextStmt --> NextStmt
        NextStmt --> AbortInstr
        AbortInstr --> AdvancePC
    end
    
    subgraph "Statement Types"
        ISMark["ISMark<br/>Instruction Start"]
        Put["Put<br/>Variable Assignment"]
        Store["Store<br/>Memory Write"]
        Jmp["Jmp/CJmp<br/>Intra-instruction Jump"]
        InterJmp["InterJmp/InterCJmp<br/>Inter-instruction Jump"]
        IEMark["IEMark<br/>Instruction End"]
        
        ISMark --> Put
        Put --> Store
        Store --> Jmp
        Jmp --> InterJmp
        InterJmp --> IEMark
    end
```

**Sources:** [src/MiddleEnd/ConcEval/EvalState.fs:114-123](), [src/MiddleEnd/ConcEval/EvalState.fs:175-180]()

### Event Handlers

`EvalState` provides three event handler callbacks to customize behavior during evaluation:

| Handler | Signature | Purpose |
|---------|-----------|---------|
| `LoadFailureEventHandler` | `Addr * Addr * RegType * ErrorCase → Result<BitVector, ErrorCase>` | Handle memory read failures; can return fallback values |
| `ExternalCallEventHandler` | `BitVector list * EvalState → unit` | Handle external function calls with arguments |
| `SideEffectEventHandler` | `SideEffect * EvalState → unit` | Handle side effects (system calls, interrupts) |

**Sources:** [src/MiddleEnd/ConcEval/EvalState.fs:182-201](), [src/MiddleEnd/ConcEval/EvalState.fs:221-233]()

## Evaluators: Two Execution Models

B2R2 provides two evaluator implementations with different error handling strategies:

### Evaluator: Exception-Based

The standard `Evaluator` module provides fast execution but uses exceptions for error handling:

```mermaid
graph TB
    evalStmt["evalStmt(st, stmt)"]
    
    ISMark["ISMark<br/>Set CurrentInsLen<br/>NextStmt()"]
    IEMark["IEMark<br/>AdvancePC<br/>AbortInstr()"]
    Put["Put<br/>evalPut"]
    Store["Store<br/>evalStore"]
    Jmp["Jmp<br/>evalJmp"]
    CJmp["CJmp<br/>evalCJmp"]
    InterJmp["InterJmp<br/>evalPCUpdate<br/>AbortInstr()"]
    InterCJmp["InterCJmp<br/>evalIntCJmp<br/>AbortInstr()"]
    ExtCall["ExternalCall<br/>OnExternalCall"]
    SideEff["SideEffect<br/>OnSideEffect"]
    
    evalStmt --> ISMark
    evalStmt --> IEMark
    evalStmt --> Put
    evalStmt --> Store
    evalStmt --> Jmp
    evalStmt --> CJmp
    evalStmt --> InterJmp
    evalStmt --> InterCJmp
    evalStmt --> ExtCall
    evalStmt --> SideEff
    
    Put --> evalExpr["evalExpr<br/>Recursive expression eval"]
    Store --> evalExpr
    Jmp --> evalExpr
    CJmp --> evalExpr
    
    evalExpr --> Num["Num → BitVector"]
    evalExpr --> Var["Var → GetReg"]
    evalExpr --> TempVar["TempVar → GetTmp"]
    evalExpr --> BinOp["BinOp → evalBinOp"]
    evalExpr --> UnOp["UnOp → evalUnOp"]
    evalExpr --> RelOp["RelOp → evalRelOp"]
    evalExpr --> Load["Load → evalLoad"]
    evalExpr --> Cast["Cast → evalCast"]
    evalExpr --> Ite["Ite → Conditional"]
    evalExpr --> Extract["Extract → BitVector.Extract"]
    evalExpr --> Undef["Undefined → UndefExpException"]
```

**Key exception types:**
- `UndefExpException` - Raised when encountering undefined expressions
- `InvalidMemException` - Raised when memory access fails
- `InvalidExprException` - Raised for invalid expression forms

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:35-52](), [src/MiddleEnd/ConcEval/Evaluator.fs:179-195](), [src/MiddleEnd/ConcEval/EvalUtils.fs:29-34]()

### SafeEvaluator: Result-Based

`SafeEvaluator` provides the same functionality but returns `Result<_, ErrorCase>` instead of throwing exceptions, making it safer but potentially slower:

```mermaid
graph TB
    evalStmt["evalStmt: Result<unit, ErrorCase>"]
    evalExpr["evalExpr: Result<ConcEvalValue, ErrorCase>"]
    
    evalStmt --> ResultOk["Ok() - Success"]
    evalStmt --> ResultErr["Error(ErrorCase) - Failure"]
    
    evalExpr --> ConcEvalValue
    
    ConcEvalValue --> Undef["Undef<br/>Undefined value"]
    ConcEvalValue --> Def["Def(BitVector)<br/>Concrete value"]
    
    ErrorCases["ErrorCase values:<br/>InvalidExprEvaluation<br/>InvalidMemoryRead<br/>InvalidRegister"]
    
    ResultErr --> ErrorCases
```

The `SafeEvaluator` also handles undefined values more gracefully by marking affected variables as undefined rather than failing immediately:

**Sources:** [src/MiddleEnd/ConcEval/SafeEvaluator.fs:48-62](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:216-233](), [src/MiddleEnd/ConcEval/ConcEvalValue.fs:40-44](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:152-156]()

## Expression Evaluation

Both evaluators implement recursive expression evaluation that handles all LowUIR expression types:

### Binary Operations

Binary operations are evaluated by recursively evaluating both operands and applying the operation:

| BinOpType | BitVector Operation | Description |
|-----------|---------------------|-------------|
| `ADD` | `BitVector.Add` | Addition |
| `SUB` | `BitVector.Sub` | Subtraction |
| `MUL` | `BitVector.Mul` | Unsigned multiplication |
| `DIV` | `BitVector.Div` | Unsigned division |
| `SDIV` | `BitVector.SDiv` | Signed division |
| `SHL`, `SAR`, `SHR` | `BitVector.Shl/Sar/Shr` | Bit shifts |
| `AND`, `OR`, `XOR` | `BitVector.And/Or/Xor` | Bitwise operations |
| `CONCAT` | `BitVector.Concat` | Bit concatenation |
| `FADD`, `FSUB`, `FMUL`, `FDIV` | `BitVector.FAdd/FSub/FMul/FDiv` | Floating-point arithmetic |

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:86-110](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:112-133]()

### Relational Operations

Relational operations return 1-bit BitVectors (true = 1, false = 0):

| RelOpType | BitVector Operation | Description |
|-----------|---------------------|-------------|
| `EQ`, `NEQ` | `BitVector.Eq/Neq` | Equality comparison |
| `GT`, `GE`, `LT`, `LE` | `BitVector.Gt/Ge/Lt/Le` | Unsigned comparison |
| `SGT`, `SGE`, `SLT`, `SLE` | `BitVector.SGt/SGe/SLt/SLe` | Signed comparison |
| `FLT`, `FLE`, `FGT`, `FGE` | `BitVector.FLt/FLe/FGt/FGe` | Floating-point comparison |

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:112-130](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:135-150]()

### Cast Operations

Cast operations convert between types and representations:

| CastKind | Implementation | Description |
|----------|----------------|-------------|
| `SignExt` | `BitVector.SExt` | Sign extension |
| `ZeroExt` | `BitVector.ZExt` | Zero extension |
| `FloatCast` | `BitVector.FCast` | Float-to-float conversion |
| `SIntToFloat` | `BitVector.Itof(_, _, true)` | Signed integer to float |
| `UIntToFloat` | `BitVector.Itof(_, _, false)` | Unsigned integer to float |
| `FtoICeil`, `FtoIFloor`, `FtoIRound`, `FtoITrunc` | `BitVector.Ftoi*` | Float to integer conversions |

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:62-72](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:90-100]()

## Memory Models

The evaluation system supports two memory implementations, both adhering to the `IMemory` interface:

```mermaid
graph TB
    subgraph "IMemory Interface"
        ByteRead["ByteRead(Addr)<br/>Result<byte, ErrorCase>"]
        ByteWrite["ByteWrite(Addr, byte)<br/>unit"]
        Read["Read(Addr, Endian, RegType)<br/>Result<BitVector, ErrorCase>"]
        Write["Write(Addr, BitVector, Endian)<br/>unit"]
        Clear["Clear()<br/>unit"]
    end
    
    subgraph "NonsharableMemory"
        NDict["Dictionary<Addr, byte>"]
        NRead["ByteRead checks<br/>ContainsKey"]
        NWrite["ByteWrite assigns<br/>mem[addr] = b"]
        
        NDict --> NRead
        NDict --> NWrite
    end
    
    subgraph "SharableMemory"
        SDict["ConcurrentDictionary<Addr, byte>"]
        SRead["Thread-safe ByteRead"]
        SWrite["Thread-safe ByteWrite"]
        
        SDict --> SRead
        SDict --> SWrite
    end
    
    subgraph "Helper Functions"
        MemRead["Memory.read<br/>Endian-aware multi-byte read"]
        MemWrite["Memory.write<br/>Endian-aware multi-byte write"]
    end
    
    ByteRead -.-> MemRead
    ByteWrite -.-> MemWrite
```

### Multi-Byte Operations

The `Memory` module in `IMemory.fs` provides endian-aware multi-byte read/write operations:

- **Little-endian read**: Recursively reads bytes from high to low address, building list in reverse
- **Big-endian read**: Recursively reads bytes from low to high address
- **Write**: Extracts bytes from BitVector and writes according to endianness

**Sources:** [src/MiddleEnd/ConcEval/IMemory.fs:29-44](), [src/MiddleEnd/ConcEval/IMemory.fs:46-85](), [src/MiddleEnd/ConcEval/NonsharableMemory.fs:30-49](), [src/MiddleEnd/ConcEval/SharableMemory.fs:31-50]()

## Statement Evaluation

Statement evaluation handles control flow and state updates:

### Intra-Instruction Jumps

`Jmp` and `CJmp` statements implement jumps within a single instruction's statement array:

```mermaid
graph LR
    Jmp["Jmp(JmpDest(label))"]
    CJmp["CJmp(cond, tgt, fls)"]
    
    Jmp --> GoToLabel["st.GoToLabel(label)<br/>Updates StmtIdx"]
    
    CJmp --> EvalCond["evalExpr(cond)"]
    EvalCond --> CheckCond{"cond == true?"}
    CheckCond -->|Yes| GoToTrue["GoToLabel(tgt)"]
    CheckCond -->|No| GoToFalse["GoToLabel(fls)"]
```

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:153-160](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:186-195]()

### Inter-Instruction Jumps

`InterJmp` and `InterCJmp` update the PC and terminate instruction evaluation:

```mermaid
graph LR
    InterJmp["InterJmp(target)"]
    InterCJmp["InterCJmp(cond, tgt, fls)"]
    
    InterJmp --> UpdatePC["evalPCUpdate<br/>st.PC = target"]
    UpdatePC --> Abort["AbortInstr()"]
    
    InterCJmp --> EvalCond["evalExpr(cond)"]
    EvalCond --> Select{"cond?"}
    Select -->|true| UpdateTgt["st.PC = tgt"]
    Select -->|false| UpdateFls["st.PC = fls"]
    UpdateTgt --> Abort2["AbortInstr()"]
    UpdateFls --> Abort2
```

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:189-191](), [src/MiddleEnd/ConcEval/SafeEvaluator.fs:225-228]()

## Usage in CFG Recovery

The concrete evaluator plays a critical role in CFG recovery by enabling path-sensitive constant propagation. The `CFGEvaluator` module provides specialized functionality for evaluating basic blocks:

```mermaid
graph TB
    subgraph "CFGEvaluator Integration"
        InitState["initState(hdl, pc)<br/>Create EvalState<br/>Set IgnoreUndef=true<br/>Configure LoadFailureEventHandler"]
        
        MemReader["memoryReader<br/>Read from BinHandle.File<br/>Return constants from binary"]
        
        StackDef["obtainStackDef<br/>Initialize SP register"]
        
        FPDef["obtainFramePointerDef<br/>Initialize FP register"]
        
        EvalBlock["evalBlockFromScratch<br/>Evaluate all statements<br/>in basic block"]
    end
    
    InitState --> MemReader
    InitState --> StackDef
    InitState --> FPDef
    
    EvalBlock --> InitState
    
    subgraph "Use Cases"
        ConstProp["Constant Propagation<br/>Resolve indirect jumps"]
        JmpTable["Jump Table Analysis<br/>Determine switch targets"]
    end
    
    EvalBlock --> ConstProp
    EvalBlock --> JmpTable
```

The `memoryReader` callback allows reading constant values directly from the binary file, which is essential for resolving computed jumps that depend on read-only data:

**Sources:** [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs:36-44](), [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs:59-65](), [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs:112-121]()

## Usage in REPL

The REPL uses the concrete evaluator to provide interactive execution of LowUIR statements:

```mermaid
graph TB
    subgraph "ReplState"
        State["rstate: EvalState"]
        Parser["parser: ParserState"]
        PrevReg["prevReg: (RegisterID * BitVector)[]"]
        PrevTmp["prevTmp: (int * BitVector)[]"]
    end
    
    subgraph "Evaluation Flow"
        Update["Update(stmts)<br/>Evaluate statements"]
        EvalStmts["evalStmts<br/>Recursive evaluation"]
        TryEval["tryEvaluate<br/>Evaluator.evalStmt"]
        
        Update --> EvalStmts
        EvalStmts --> TryEval
        TryEval --> State
    end
    
    subgraph "Delta Tracking"
        ComputeDelta["ComputeDelta<br/>Find changed values"]
        GetRegVal["GetAllRegValString<br/>Format register changes"]
        GetTmpVal["GetAllTempValString<br/>Format temp changes"]
        
        Update --> ComputeDelta
        ComputeDelta --> GetRegVal
        ComputeDelta --> GetTmpVal
    end
    
    SideEffectHandler["SideEffectEventHandler<br/>Print unhandled side-effects<br/>Terminate instruction"]
    
    State --> SideEffectHandler
```

The REPL tracks register and temporary variable changes between evaluations to display deltas to the user:

**Sources:** [src/RearEnd/Repl/ReplState.fs:36-61](), [src/RearEnd/Repl/ReplState.fs:64-77](), [src/RearEnd/Repl/ReplState.fs:89-99]()

## Variable and Label Management

### Variables Collection

The `Variables` type manages mappings from integer IDs to BitVectors:

| Operation | Method | Behavior |
|-----------|--------|----------|
| Get value | `Get(k)` | Returns `BitVector` or throws |
| Try get value | `TryGet(k)` | Returns `Ok BitVector` or `Error InvalidRegister` |
| Set value | `Set(k, v)` | Updates or adds mapping |
| Unset | `Unset(k)` | Removes mapping |
| Clone | `Clone()` | Deep copy of dictionary |

**Sources:** [src/MiddleEnd/ConcEval/Variables.fs:30-56]()

### Labels Collection

The `Labels` type maintains label-to-statement-index mappings for intra-instruction jumps:

```mermaid
graph LR
    Update["Update(stmts[])<br/>Scan statements"]
    
    Scan["For each statement<br/>at index i"]
    
    CheckLMark{"Is LMark?"}
    
    AddLabel["Add(label, i)"]
    
    Index["Index(label)<br/>Returns statement index"]
    
    Update --> Scan
    Scan --> CheckLMark
    CheckLMark -->|Yes| AddLabel
    CheckLMark -->|No| Scan
    
    AddLabel --> Index
```

Labels are updated at the start of each instruction evaluation via `PrepareInstrEval`.

**Sources:** [src/MiddleEnd/ConcEval/Labels.fs:32-48](), [src/MiddleEnd/ConcEval/EvalState.fs:175-180]()

## Error Handling Patterns

The concrete evaluation system supports two error handling patterns:

### Exception-Based (Evaluator)

```
Use when:
- Fast execution is critical
- Errors are exceptional cases
- Caller can handle exceptions

Examples:
- REPL interactive execution (wrapped in try-catch)
- Testing where undefined values are bugs
```

### Result-Based (SafeEvaluator)

```
Use when:
- Errors are expected (e.g., path exploration)
- Explicit error propagation is needed
- Composing with other Result-based code

Examples:
- CFG recovery with IgnoreUndef=true
- Static analysis where undef is normal
- Exploratory execution
```

The `IgnoreUndef` flag provides a middle ground, allowing the Result-based evaluator to silently skip undefined operations instead of returning errors.

**Sources:** [src/MiddleEnd/ConcEval/EvalState.fs:65-71](), [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs:67-72](), [src/RearEnd/Repl/ReplState.fs:56-61]()

## Testing Integration

The concrete evaluation system is tested through dedicated test suites:

| Test Suite | Configuration | Purpose |
|------------|---------------|---------|
| `evaltest` | [.b2r2-ci.json:2]() | Main evaluator test suite |
| `switchtest` | [.b2r2-ci.json:3]() | Switch/jump table evaluation tests |

These tests verify correct execution of lifted instructions across all supported architectures.

**Sources:** [.b2r2-ci.json:1-5]()

---

# Page: Rear-End: Tools and Utilities

# Rear-End: Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj](src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj)
- [src/RearEnd/BinDump/BinCodeDumper.fs](src/RearEnd/BinDump/BinCodeDumper.fs)
- [src/RearEnd/BinDump/DumpMode.fs](src/RearEnd/BinDump/DumpMode.fs)
- [src/RearEnd/BinDump/IBinDumper.fs](src/RearEnd/BinDump/IBinDumper.fs)
- [src/RearEnd/BinDump/Program.fs](src/RearEnd/BinDump/Program.fs)
- [src/RearEnd/FileViewer/DisplayItem.fs](src/RearEnd/FileViewer/DisplayItem.fs)
- [src/RearEnd/FileViewer/ELFViewer.fs](src/RearEnd/FileViewer/ELFViewer.fs)
- [src/RearEnd/FileViewer/Helper.fs](src/RearEnd/FileViewer/Helper.fs)
- [src/RearEnd/FileViewer/MachViewer.fs](src/RearEnd/FileViewer/MachViewer.fs)
- [src/RearEnd/FileViewer/PEViewer.fs](src/RearEnd/FileViewer/PEViewer.fs)
- [src/RearEnd/FileViewer/Program.fs](src/RearEnd/FileViewer/Program.fs)
- [src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj](src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj)
- [src/RearEnd/Transformer/DbscanAction.fs](src/RearEnd/Transformer/DbscanAction.fs)
- [src/RearEnd/Transformer/DetectAction.fs](src/RearEnd/Transformer/DetectAction.fs)
- [src/RearEnd/Transformer/DisasmAction.fs](src/RearEnd/Transformer/DisasmAction.fs)
- [src/RearEnd/Transformer/IAction.fs](src/RearEnd/Transformer/IAction.fs)
- [src/RearEnd/Transformer/JaccardAction.fs](src/RearEnd/Transformer/JaccardAction.fs)
- [src/RearEnd/Transformer/ListAction.fs](src/RearEnd/Transformer/ListAction.fs)
- [src/RearEnd/Transformer/LoadAction.fs](src/RearEnd/Transformer/LoadAction.fs)
- [src/RearEnd/Transformer/PrintAction.fs](src/RearEnd/Transformer/PrintAction.fs)
- [src/RearEnd/Transformer/Program.fs](src/RearEnd/Transformer/Program.fs)
- [src/RearEnd/Transformer/SliceAction.fs](src/RearEnd/Transformer/SliceAction.fs)
- [src/RearEnd/Transformer/Types.fs](src/RearEnd/Transformer/Types.fs)
- [src/RearEnd/Transformer/Utils.fs](src/RearEnd/Transformer/Utils.fs)
- [src/RearEnd/Transformer/WinnowingAction.fs](src/RearEnd/Transformer/WinnowingAction.fs)
- [src/RearEnd/Transformer/WriteAction.fs](src/RearEnd/Transformer/WriteAction.fs)
- [src/RearEnd/Utils/ColoredString.fs](src/RearEnd/Utils/ColoredString.fs)

</details>



The Rear-End layer provides user-facing command-line tools for binary inspection, disassembly, transformation, and interactive development. These tools expose B2R2's front-end and middle-end capabilities through practical interfaces for reverse engineering workflows.

**Scope:** This page covers the command-line tools built on B2R2's analysis infrastructure. For information about the front-end binary parsing and lifting, see [Front-End: Binary Parsing and Lifting](#3). For analysis components like CFG recovery and dataflow analysis, see [Middle-End: Analysis Components](#4).

---

## Tool Architecture Overview

```mermaid
graph TB
    subgraph "FileViewer Tool"
        FVProg["Program.fs<br/>Main entry & orchestration"]
        FVDisp["DisplayItem.fs<br/>Display mode types"]
        ELFView["ELFViewer.fs<br/>ELF format display"]
        PEView["PEViewer.fs<br/>PE format display"]
        MachView["MachViewer.fs<br/>Mach-O format display"]
        FVHelper["Helper.fs<br/>Formatting utilities"]
        
        FVProg --> FVDisp
        FVProg --> ELFView
        FVProg --> PEView
        FVProg --> MachView
        ELFView --> FVHelper
        PEView --> FVHelper
        MachView --> FVHelper
    end
    
    subgraph "BinDump Tool"
        BDProg["Program.fs<br/>Main entry & file handling"]
        BDDumper["BinCodeDumper.fs<br/>Core dumping logic"]
        BDMode["DumpMode.fs<br/>Disassembly | LowUIR"]
        BDInterface["IBinDumper.fs<br/>Dumper interface"]
        
        BDProg --> BDDumper
        BDDumper --> BDMode
        BDDumper -.implements.-> BDInterface
    end
    
    subgraph "Transformer Tool"
        TFProg["Program.fs<br/>Action pipeline executor"]
        TFTypes["Types.fs<br/>Binary, Fingerprint, CFG"]
        IAction["IAction.fs<br/>Action interface"]
        LoadAct["LoadAction.fs"]
        SliceAct["SliceAction.fs"]
        DisasmAct["DisasmAction.fs"]
        WinnowAct["WinnowingAction.fs"]
        JaccardAct["JaccardAction.fs"]
        DetectAct["DetectAction.fs"]
        DbscanAct["DbscanAction.fs"]
        PrintAct["PrintAction.fs"]
        
        TFProg --> IAction
        LoadAct -.implements.-> IAction
        SliceAct -.implements.-> IAction
        DisasmAct -.implements.-> IAction
        WinnowAct -.implements.-> IAction
        JaccardAct -.implements.-> IAction
        DetectAct -.implements.-> IAction
        DbscanAct -.implements.-> IAction
        PrintAct -.implements.-> IAction
        
        TFProg --> TFTypes
    end
    
    subgraph "Shared Infrastructure"
        BinHandle["BinHandle<br/>Unified binary interface"]
        Terminal["Terminal/ColoredString<br/>Output formatting"]
    end
    
    FVProg --> BinHandle
    BDProg --> BinHandle
    LoadAct --> BinHandle
    
    FVProg --> Terminal
    BDProg --> Terminal
    PrintAct --> Terminal
```

**Sources:** [src/RearEnd/FileViewer/Program.fs](), [src/RearEnd/BinDump/Program.fs](), [src/RearEnd/Transformer/Program.fs]()

---

## FileViewer Tool

The FileViewer tool (`fileview`) provides format-specific inspection of binary files, displaying structured information about headers, sections, symbols, relocations, and other metadata.

### Architecture and Dispatch System

```mermaid
graph TB
    CLI["Command Line<br/>fileview <options> <files>"]
    Main["Program.dumpFile<br/>FileViewerOpts → unit"]
    
    Dispatch["dumpSpecific<br/>Pattern matching on IBinFile"]
    
    ELFModule["ELFViewer module"]
    PEModule["PEViewer module"]
    MachModule["MachViewer module"]
    
    subgraph "Display Functions"
        DumpBasic["dumpBasic<br/>Format, ISA, Entry"]
        DumpSecurity["dumpSecurity<br/>Stripped, NX, PIE"]
        DumpFileHdr["dumpFileHeader<br/>Format-specific header"]
        DumpSecHdrs["dumpSectionHeaders<br/>Section list"]
        DumpSymbols["dumpSymbols<br/>Static & dynamic symbols"]
        DumpRelocs["dumpRelocs<br/>Relocation entries"]
        DumpFuncs["dumpFunctions<br/>Function addresses"]
    end
    
    subgraph "Format-Specific Implementations"
        ELFFileHdr["ELFViewer.dumpFileHeader"]
        ELFSecHdrs["ELFViewer.dumpSectionHeaders"]
        ELFSymbols["ELFViewer.dumpSymbols"]
        
        PEFileHdr["PEViewer.dumpFileHeader"]
        PESecHdrs["PEViewer.dumpSectionHeaders"]
        PESymbols["PEViewer.dumpSymbols"]
        
        MachFileHdr["MachViewer.dumpFileHeader"]
        MachSecHdrs["MachViewer.dumpSectionHeaders"]
        MachSymbols["MachViewer.dumpSymbols"]
    end
    
    CLI --> Main
    Main --> DumpBasic
    Main --> DumpSecurity
    Main --> DumpFileHdr
    Main --> DumpSecHdrs
    Main --> DumpSymbols
    Main --> DumpRelocs
    Main --> DumpFuncs
    
    DumpFileHdr --> Dispatch
    DumpSecHdrs --> Dispatch
    DumpSymbols --> Dispatch
    
    Dispatch --> ELFModule
    Dispatch --> PEModule
    Dispatch --> MachModule
    
    ELFModule --> ELFFileHdr
    ELFModule --> ELFSecHdrs
    ELFModule --> ELFSymbols
    
    PEModule --> PEFileHdr
    PEModule --> PESecHdrs
    PEModule --> PESymbols
    
    MachModule --> MachFileHdr
    MachModule --> MachSecHdrs
    MachModule --> MachSymbols
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:60-157](), [src/RearEnd/FileViewer/ELFViewer.fs](), [src/RearEnd/FileViewer/PEViewer.fs](), [src/RearEnd/FileViewer/MachViewer.fs]()

### Display Item Types

The tool defines display modes through discriminated unions:

| Display Item | Description | Format Support |
|--------------|-------------|----------------|
| `DisplayAll` | Show all available information | All |
| `DisplayFileHeader` | Binary file header details | All |
| `DisplaySectionHeaders` | Section/segment information | All |
| `DisplaySectionDetails` | Detailed section analysis | All |
| `DisplaySymbols` | Symbol tables (static/dynamic) | All |
| `DisplayRelocations` | Relocation entries | All |
| `DisplayFunctions` | Detected function addresses | All |
| `DisplayExceptionTable` | Exception handling information | ELF |
| `DisplayELFSpecific` | ELF-specific data (PHdr, PLT, .eh_frame) | ELF only |
| `DisplayPESpecific` | PE-specific data (Imports, Exports, CLR) | PE only |
| `DisplayMachSpecific` | Mach-specific data (Load commands, Fat headers) | Mach-O only |

**Sources:** [src/RearEnd/FileViewer/DisplayItem.fs:27-73]()

### Format-Specific Viewers

#### ELF Viewer

The ELF viewer handles Linux/Unix binary formats with comprehensive support for ELF structures:

**Key Functions:**
- `dumpFileHeader`: Displays ELF header (magic, class, data, machine type, entry point) [src/RearEnd/FileViewer/ELFViewer.fs:48-69]()
- `dumpSectionHeaders`: Shows section table with addresses, types, and flags [src/RearEnd/FileViewer/ELFViewer.fs:75-141]()
- `dumpSymbols`: Lists static and dynamic symbols with version information [src/RearEnd/FileViewer/ELFViewer.fs:244-245]()
- `dumpRelocs`: Displays relocation entries with symbol names [src/RearEnd/FileViewer/ELFViewer.fs:247-266]()
- `dumpDynamicSection`: Shows dynamic array entries (DT_NEEDED, DT_SONAME, etc.) [src/RearEnd/FileViewer/ELFViewer.fs:303-324]()
- `dumpSegments`: Program headers with permissions and memory layout [src/RearEnd/FileViewer/ELFViewer.fs:326-382]()
- `dumpLinkageTable`: PLT/GOT entries for dynamic linking [src/RearEnd/FileViewer/ELFViewer.fs:384-438]()
- `dumpEHFrame`: Exception handling frame information [src/RearEnd/FileViewer/ELFViewer.fs:452-480]()

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs]()

#### PE Viewer

The PE viewer handles Windows Portable Executable formats:

**Key Functions:**
- `dumpFileHeader`: COFF header with machine type and characteristics [src/RearEnd/FileViewer/PEViewer.fs:50-66]()
- `dumpSectionHeaders`: Section headers with virtual addresses and characteristics [src/RearEnd/FileViewer/PEViewer.fs:86-156]()
- `dumpSymbols`: Static symbols, imported symbols, exported symbols, and forwards [src/RearEnd/FileViewer/PEViewer.fs:236-237]()
- `dumpImports`: Import table with DLL dependencies and function names [src/RearEnd/FileViewer/PEViewer.fs:268-285]()
- `dumpExports`: Export table with exported functions and forwarded names [src/RearEnd/FileViewer/PEViewer.fs:287-307]()
- `dumpOptionalHeader`: PE optional header with image base, directories, and DLL characteristics [src/RearEnd/FileViewer/PEViewer.fs:327-463]()
- `dumpCLRHeader`: .NET CLR metadata for managed executables [src/RearEnd/FileViewer/PEViewer.fs:479-528]()

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs]()

#### Mach-O Viewer

The Mach-O viewer handles macOS/iOS binary formats:

**Key Functions:**
- `dumpFileHeader`: Mach header with CPU type, file type, and flags [src/RearEnd/FileViewer/MachViewer.fs:49-63]()
- `dumpSectionHeaders`: Sections with segment names, addresses, and attributes [src/RearEnd/FileViewer/MachViewer.fs:79-147]()
- `dumpSymbols`: Symbol table with static/dynamic symbols and library versions [src/RearEnd/FileViewer/MachViewer.fs:264-265]()
- `dumpLoadCommands`: All load commands with detailed segment, dylib, and symtab information [src/RearEnd/FileViewer/MachViewer.fs:421-440]()
- `dumpUniversalHeader`: Fat binary architecture information [src/RearEnd/FileViewer/MachViewer.fs:297-312]()
- `dumpSharedLibs`: Dynamically linked library dependencies with version numbers [src/RearEnd/FileViewer/MachViewer.fs:442-454]()

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs]()

### Output Formatting

FileViewer uses the `Terminal` API with table configuration for structured output:

```mermaid
graph LR
    Data["File Metadata"]
    TableConfig["TableConfig<br/>Columns, Alignment, Indentation"]
    Terminal["Terminal.Out<br/><== operator"]
    ColoredString["ColoredString<br/>Color-coded output"]
    Console["Console Output"]
    
    Data --> TableConfig
    TableConfig --> Terminal
    Terminal --> ColoredString
    ColoredString --> Console
```

**Column Alignment:** `LeftAligned`, `RightAligned` with specified widths  
**Helper Functions:** `columnWidthOfAddr`, `normalizeEmpty`, `toNBytes`, `toLibString`  
**Color Coding:** Green for addresses/brackets, Yellow for filenames, Red for values

**Sources:** [src/RearEnd/FileViewer/Helper.fs](), [src/RearEnd/Utils/ColoredString.fs]()

---

## BinDump Tool

The BinDump tool (`bindump`) disassembles binaries and outputs either machine disassembly or lifted LowUIR statements. It supports section-specific dumping, symbol resolution, and ARM mode switching.

### Core Architecture

```mermaid
graph TB
    CLI["Command Line<br/>bindump <options> <files>"]
    Program["Program.dumpFile<br/>BinDumpOpts → unit"]
    
    subgraph "Dumper Selection"
        GetConfig["getTableConfig<br/>ISA → TableConfig"]
        MakeCodeDumper["makeCodeDumper<br/>Creates BinCodeDumper"]
        MakeTableDumper["makeTableDumper<br/>For PLT/linkage tables"]
    end
    
    subgraph "BinCodeDumper Class"
        Constructor["BinCodeDumper<br/>(hdl, cfg, isTable, showSymbol, showColor, dumpMode)"]
        DumpMethod["Dump: BinFilePointer → unit"]
        BinDumpRecursive["binDump (recursive)<br/>Iterates through instructions"]
        ModeSwitch["modeSwitch<br/>ARM/Thumb switching"]
    end
    
    subgraph "Dump Modes"
        DisasmMode["Disassembly<br/>DisasmSyntax"]
        LowUIRMode["LowUIR<br/>optimizer function"]
    end
    
    subgraph "Printers"
        RegularDisPrinter["regularDisPrinter<br/>Plain disassembly"]
        ColorDisPrinter["colorDisPrinter<br/>Colored disassembly"]
        RegularIRPrinter["regularIRPrinter<br/>LowUIR statements"]
    end
    
    CLI --> Program
    Program --> GetConfig
    Program --> MakeCodeDumper
    Program --> MakeTableDumper
    
    MakeCodeDumper --> Constructor
    Constructor --> DumpMethod
    DumpMethod --> BinDumpRecursive
    
    BinDumpRecursive --> ModeSwitch
    BinDumpRecursive --> DisasmMode
    BinDumpRecursive --> LowUIRMode
    
    DisasmMode --> RegularDisPrinter
    DisasmMode --> ColorDisPrinter
    LowUIRMode --> RegularIRPrinter
```

**Sources:** [src/RearEnd/BinDump/Program.fs](), [src/RearEnd/BinDump/BinCodeDumper.fs]()

### BinCodeDumper Implementation

The `BinCodeDumper` class implements the `IBinDumper` interface and handles the core dumping logic:

**Constructor Parameters:**
- `hdl: BinHandle` - Binary handle for reading bytes
- `cfg: TableConfig` - Output table configuration
- `isTable: bool` - True for linkage table dumping
- `showSymbol: bool` - Display symbol names
- `showColor: bool` - Colored output
- `dumpMode: DumpMode` - Disassembly or LowUIR mode

**Key Members:**
- `liftingUnit: LiftingUnit` - Parses and lifts instructions [src/RearEnd/BinDump/BinCodeDumper.fs:95]()
- `symbols: Dictionary<Addr, string>` - Function/PLT symbol names [src/RearEnd/BinDump/BinCodeDumper.fs:142-144]()
- `archmodes: Dictionary<Addr, ARMLinkerSymbol>` - ARM/Thumb mode markers [src/RearEnd/BinDump/BinCodeDumper.fs:115-125]()
- `modeSwitch: IModeSwitchable` - ARM mode switching interface [src/RearEnd/BinDump/BinCodeDumper.fs:129-134]()

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:36-191]()

### Dump Modes

```mermaid
graph LR
    DumpMode["DumpMode"]
    
    DisasmMode["Disassembly<br/>DisasmSyntax"]
    LowUIRMode["LowUIR<br/>optimizer: Stmt[] → Stmt[]"]
    
    DumpMode --> DisasmMode
    DumpMode --> LowUIRMode
    
    DisasmMode --> Intel["Intel syntax"]
    DisasmMode --> ATT["AT&T syntax"]
    DisasmMode --> MASM["MASM syntax"]
    
    LowUIRMode --> NoOpt["Identity function<br/>(no optimization)"]
    LowUIRMode --> LocalOpt["LocalOptimizer.Optimize<br/>(with optimization)"]
```

**Disassembly Mode:** Outputs human-readable assembly with configurable syntax (Intel, AT&T, MASM). Can show colored output with mnemonic highlighting (green), variables (blue), and values (red).

**LowUIR Mode:** Outputs lifted intermediate representation statements. Supports optional local optimization via `LocalOptimizer.Optimize`.

**Sources:** [src/RearEnd/BinDump/DumpMode.fs](), [src/RearEnd/BinDump/Program.fs:59-61]()

### Section-Specific Dumping

BinDump can dump specific sections or the entire binary:

```mermaid
graph TB
    FileType{"Binary Format?"}
    
    FileType -->|Raw| DumpRaw["dumpRawBinary<br/>Entire file as code"]
    FileType -->|ELF/PE/Mach| DumpRegular["dumpRegularFile<br/>Section-by-section"]
    
    DumpRegular --> CheckSec{"Section specified?"}
    
    CheckSec -->|Yes| DumpOne["dumpOneSectionOfName<br/>Single section"]
    CheckSec -->|No| DumpAll["Iterate all sections"]
    
    DumpAll --> ELFSections["ELF: dumpELFSection<br/>per section header"]
    DumpAll --> PESections["PE: dumpPESection<br/>per section header"]
    DumpAll --> MachSections["MachSection: dumpMachSection<br/>per section"]
    
    ELFSections --> CheckPLT{"Is PLT?"}
    ELFSections --> CheckCode{"Has code?"}
    
    CheckPLT -->|Yes| TableDumper["Use table dumper"]
    CheckCode -->|Yes| CodeDumper["Use code dumper"]
    CheckCode -->|No| DataDumper["Use hex dumper"]
```

**ELF Sections:** Identifies PLT sections via `IsPLT`, code sections via `HasCode` [src/RearEnd/BinDump/Program.fs:119-127]()  
**PE Sections:** Identifies code sections via `HasCode` [src/RearEnd/BinDump/Program.fs:129-134]()  
**Mach-O Sections:** Identifies PLT and code sections similarly [src/RearEnd/BinDump/Program.fs:136-142]()

**Sources:** [src/RearEnd/BinDump/Program.fs:105-180]()

### ARM Mode Switching

For ARM32 binaries, BinDump handles ARM/Thumb mode switching:

1. **Mode Dictionary Construction:** Scans ELF static symbols for `ARMLinkerSymbol` markers [src/RearEnd/BinDump/BinCodeDumper.fs:115-125]()
2. **Mode Switch Interface:** Obtains `IModeSwitchable` from parser if ARM32 [src/RearEnd/BinDump/BinCodeDumper.fs:129-134]()
3. **Mode Updates:** Updates `modeSwitch.IsThumb` when encountering marked addresses [src/RearEnd/BinDump/BinCodeDumper.fs:136-140]()
4. **Instruction Parsing:** Parser automatically switches instruction sets based on mode

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:115-140](), [src/RearEnd/BinDump/IBinDumper.fs:31-37]()

---

## Transformer Tool

The Transformer tool implements an **action pipeline architecture** where composable actions transform collections of objects. Users can chain multiple actions together, enabling complex binary analysis workflows.

### Action Pipeline Architecture

```mermaid
graph TB
    CLI["Command Line<br/>transformer [actions]"]
    
    subgraph "Action Discovery"
        LoadUserDLL["loadUserDLL<br/>Load custom actions from DLL"]
        RetrieveActionMap["retrieveActionMap<br/>Built-in + custom actions"]
    end
    
    subgraph "Command Parsing"
        SplitSeparators["splitBySpecialSeparators<br/>Handle -- and ,"]
        ParseActionCommands["parseActionCommands<br/>Group by --"]
        BreakByComma["breakCommandByComma<br/>Parallel actions"]
    end
    
    subgraph "Pipeline Execution"
        InitialCollection["Initial ObjCollection<br/>Values = [| () |]"]
        FoldActions["Fold over action groups"]
        RunCommand["runCommand<br/>actionMap → input → actionID → output"]
        AutoPrint["autoPrint<br/>Print results if non-empty"]
    end
    
    CLI --> LoadUserDLL
    LoadUserDLL --> RetrieveActionMap
    
    CLI --> SplitSeparators
    SplitSeparators --> ParseActionCommands
    ParseActionCommands --> BreakByComma
    
    BreakByComma --> InitialCollection
    InitialCollection --> FoldActions
    FoldActions --> RunCommand
    RunCommand --> RunCommand
    FoldActions --> AutoPrint
```

**Command Syntax:**
- `--` separates sequential action chains
- `,` enables parallel execution within a group
- Arguments follow action names

**Example:** `load file.bin -- disasm -- winnowing 4 4 -- detect /path/to/search`

**Sources:** [src/RearEnd/Transformer/Program.fs:32-172]()

### IAction Interface

All transformer actions implement the `IAction` interface:

```fsharp
type IAction =
  abstract member ActionID: string
  abstract member Signature: string
  abstract member Description: string
  abstract member Transform: string list * ObjCollection -> ObjCollection
```

**ActionID:** Unique identifier (e.g., "load", "slice", "disasm")  
**Signature:** Type signature showing input/output types  
**Description:** User-facing documentation  
**Transform:** Core transformation function taking arguments and input collection, returning output collection

**Sources:** [src/RearEnd/Transformer/IAction.fs:27-39]()

### Core Data Types

```mermaid
graph TB
    subgraph "Transformer Types"
        Binary["Binary<br/>Lazy<BinHandle> * annotation"]
        Instruction["Instruction<br/>ValidInstruction | BadInstruction"]
        Fingerprint["Fingerprint<br/>Patterns, NGramSize, WindowSize"]
        CFG["CFG<br/>CFG(addr, LowUIRCFG) | NoCFG(err)"]
        ObjCollection["ObjCollection<br/>Values: obj array"]
        ClusterResult["ClusterResult<br/>Clusters: string array array"]
    end
    
    Binary -->|disasm| Instruction
    Binary -->|winnowing| Fingerprint
    Fingerprint -->|dbscan| ClusterResult
    Binary -->|cfg| CFG
```

**Binary:** Wraps `BinHandle` lazily with annotation string for tracking provenance [src/RearEnd/Transformer/Types.fs:35-77]()  
**Instruction:** Tagged union of valid instructions with bytes or bad instructions [src/RearEnd/Transformer/Types.fs:80-91]()  
**Fingerprint:** Hash-position pairs for binary similarity detection [src/RearEnd/Transformer/Types.fs:94-106]()  
**CFG:** Control flow graph or error message [src/RearEnd/Transformer/Types.fs:109-113]()  
**ObjCollection:** Generic container for passing objects between actions [src/RearEnd/Transformer/Types.fs:116]()

**Sources:** [src/RearEnd/Transformer/Types.fs]()

### Available Actions

#### Load Action

Loads binaries from file paths, directories, or hexstrings.

**Signature:** `unit * <str> * [isa] : string -> Binary`  
**Arguments:**
- `<str>`: File path, directory path, or hexstring
- `[isa]`: Optional ISA specification (default: Intel)
- `raw`: Optional flag to skip format detection

**Behavior:**
- File path → Single `Binary` object
- Directory path → Array of `Binary` objects (one per file)
- Hexstring → `Binary` from raw bytes

**Sources:** [src/RearEnd/Transformer/LoadAction.fs]()

#### Slice Action

Extracts byte ranges or sections from binaries.

**Signature:** `Binary * [optional arg(s)] -> Binary`  
**Arguments:**
- `<a1> <a2>`: Address range from a1 to a2
- `<a1> +<n>`: Address range from a1 to a1+n-1
- `<sec_name>`: Extract named section

**Implementation:** Uses `BinHandle.File.Slice` to extract byte arrays, creates new `BinHandle` with extracted bytes [src/RearEnd/Transformer/SliceAction.fs:32-64]()

**Sources:** [src/RearEnd/Transformer/SliceAction.fs]()

#### Disasm Action

Linearly disassembles binaries into instruction sequences.

**Signature:** `Binary -> Instruction array`  
**Output:** Array of `ValidInstruction` (with bytes) or `BadInstruction` (invalid bytes)

**Process:**
1. Create `LiftingUnit` from `BinHandle`
2. Parse instructions sequentially via `TryParseInstruction`
3. On success: Emit `ValidInstruction` with bytes and advance by instruction length
4. On failure: Emit `BadInstruction` with single byte and advance by 1

**Sources:** [src/RearEnd/Transformer/DisasmAction.fs]()

#### Winnowing Action

Generates fingerprints for binary similarity detection using the winnowing algorithm.

**Signature:** `Binary * [n] * [wsz] -> Fingerprint`  
**Arguments:**
- `[n]`: N-gram size (default: 4)
- `[wsz]`: Window size (default: 4)

**Algorithm:**
1. Build n-grams using `buildNgram` with XXH32 hashing [src/RearEnd/Transformer/Utils.fs:51-56]()
2. Slide window of size `wsz` over n-grams
3. Select minimum hash in each window position
4. Emit only when minimum changes position (deduplication)

**Output:** List of (hash, byte-position) tuples

**Sources:** [src/RearEnd/Transformer/WinnowingAction.fs](), [src/RearEnd/Transformer/Utils.fs:51-56]()

#### Jaccard Action

Computes Jaccard index between two fingerprints.

**Signature:** `Fingerprint collection -> int`  
**Formula:** `|A ∩ B| / |A ∪ B|`

**Implementation:** Converts fingerprint patterns to sets, computes intersection and union sizes [src/RearEnd/Transformer/JaccardAction.fs:29-35]()

**Sources:** [src/RearEnd/Transformer/JaccardAction.fs]()

#### Detect Action

Searches for fingerprint matches in files or directories.

**Signature:** `Fingerprint * <path> -> OutString`  
**Behavior:**
- File path → Single match score
- Directory path → Array of (path, score) pairs sorted by score

**Algorithm:**
1. Build n-gram set from target file
2. Count matches with fingerprint patterns
3. Compute match rate: `matches / total_patterns`

**Sources:** [src/RearEnd/Transformer/DetectAction.fs]()

#### Dbscan Action

Clusters fingerprints using DBSCAN algorithm.

**Signature:** `Fingerprint collection * [eps] * [minPts] -> Cluster array`  
**Arguments:**
- `[eps]`: Distance threshold (default: 0.2)
- `[minPts]`: Minimum cluster size (default: 3)

**Distance Metric:** Overlap coefficient: `|A ∩ B| / min(|A|, |B|)`  
**Output:** Array of clusters (each cluster is an array of fingerprint annotations)

**Algorithm:**
1. Build distance cache matrix (pairwise overlap coefficients)
2. Find neighbors within epsilon distance
3. Expand clusters from core points (points with ≥minPts neighbors)
4. Mark noise points (non-core, non-reachable)

**Sources:** [src/RearEnd/Transformer/DbscanAction.fs]()

#### Print Action

Displays results with appropriate formatting.

**Signature:** `'a -> unit`  
**Handles:**
- `ObjCollection`: Iterates and prints each value
- `ClusterResult`: Prints clusters with indices
- Arrays: Recursively prints elements
- `OutString`: Prints colored strings via `Terminal.Out`
- Default: Calls `ToString()`

**Sources:** [src/RearEnd/Transformer/PrintAction.fs]()

### Action Chaining Examples

**Example 1: Disassemble and print**
```
transformer load /bin/ls -- disasm -- print
```

**Example 2: Generate fingerprint**
```
transformer load malware.bin -- winnowing 5 3 -- print
```

**Example 3: Similarity detection**
```
transformer load sample.bin -- winnowing -- detect /malware/samples/
```

**Example 4: Binary clustering**
```
transformer load /samples/*.bin -- winnowing 4 4 -- dbscan 0.15 5 -- print
```

**Example 5: Parallel processing with comma**
```
transformer load a.bin , load b.bin -- winnowing -- jaccard
```

**Sources:** [src/RearEnd/Transformer/Program.fs:92-171]()

---

## Shared Utilities

All rear-end tools share common utility components:

### Terminal Output System

The `Terminal` class provides formatted table output with color support:

**Table Configuration:**
- `TableConfig`: Column widths, alignment (Left/Right), indentation, gap
- `<==` operator: Append row to table
- `<=/` operator: Append row and flush table

**Usage Pattern:**
```fsharp
Terminal.Out
<== TableConfig.DefaultTwoColumn
<== [ "Label:"; "Value" ]
<=/ [ "Next:"; "Value2" ]
```

**Sources:** [src/RearEnd/Utils/Terminal.fs]()

### ColoredString

`ColoredString` represents text with color segments for console output:

**Colors:** `NoColor`, `Green`, `Yellow`, `Blue`, `Red`, `Cyan`, `Magenta`  
**Methods:**
- `Add(color, str)`: Append colored segment
- `PadLeft(width)`: Left-pad with spaces
- `PadRight(width)`: Right-pad with spaces
- `Render(fn)`: Apply function to each segment

**Sources:** [src/RearEnd/Utils/ColoredString.fs]()

### Helper Functions

**FileViewer Helpers:**
- `normalizeEmpty`: Converts empty strings to "(n/a)" [src/RearEnd/FileViewer/Helper.fs:30-31]()
- `columnWidthOfAddr`: Computes address column width from word size [src/RearEnd/FileViewer/Helper.fs:36-37]()
- `toNBytes`: Formats byte counts [src/RearEnd/FileViewer/Helper.fs:33-34]()

**Transformer Helpers:**
- `makeByteArraySummary`: Summarizes byte arrays (first 14 bytes + "...") [src/RearEnd/Transformer/Utils.fs:48-49]()
- `buildNgram`: Constructs n-gram hash array with XXH32 [src/RearEnd/Transformer/Utils.fs:51-56]()

**Sources:** [src/RearEnd/FileViewer/Helper.fs](), [src/RearEnd/Transformer/Utils.fs]()

---

## Project Structure

### FileViewer

**Project:** `B2R2.RearEnd.FileViewer.fsproj`  
**Main Files:**
- `Program.fs`: Entry point and orchestration
- `DisplayItem.fs`: Display mode types
- `ELFViewer.fs`: ELF format viewer
- `PEViewer.fs`: PE format viewer
- `MachViewer.fs`: Mach-O format viewer
- `Helper.fs`: Formatting utilities

**Dependencies:** `B2R2.FrontEnd.BinFile`, `B2R2.FrontEnd.API`, `B2R2.RearEnd.Utils`

### BinDump

**Project:** `B2R2.RearEnd.BinDump.fsproj`  
**Main Files:**
- `Program.fs`: Entry point and file handling
- `BinCodeDumper.fs`: Core dumping implementation
- `DumpMode.fs`: Dump mode types
- `IBinDumper.fs`: Dumper interface
- `BinDumpOpts.fs`: Command-line options

**Dependencies:** `B2R2.FrontEnd.API`, `B2R2.RearEnd.Utils`

**Sources:** [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj]()

### Transformer

**Project:** `B2R2.RearEnd.Transformer.fsproj`  
**Main Files:**
- `Program.fs`: Action pipeline executor
- `Types.fs`: Data types (Binary, Fingerprint, etc.)
- `IAction.fs`: Action interface
- `Utils.fs`: Helper functions
- Individual action files (LoadAction, SliceAction, etc.)

**Dependencies:** `B2R2.FrontEnd.BinFile`, `B2R2.FrontEnd.API`, `B2R2.MiddleEnd.API`, `B2R2.MiddleEnd.LLVM`, `B2R2.RearEnd.Utils`, `System.IO.Hashing`

**Sources:** [src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj]()

---

## Integration with Front-End and Middle-End

```mermaid
graph TB
    subgraph "Rear-End Tools"
        FileViewer["FileViewer"]
        BinDump["BinDump"]
        Transformer["Transformer"]
    end
    
    subgraph "Front-End"
        BinHandle["BinHandle<br/>Binary access"]
        LiftingUnit["LiftingUnit<br/>Parse & lift"]
        BinFile["IBinFile<br/>ELF, PE, Mach-O"]
    end
    
    subgraph "Middle-End"
        CFGRecovery["CFG Recovery"]
        DataFlow["DataFlow Analysis"]
    end
    
    FileViewer --> BinHandle
    FileViewer --> BinFile
    
    BinDump --> BinHandle
    BinDump --> LiftingUnit
    BinDump --> BinFile
    
    Transformer --> BinHandle
    Transformer --> LiftingUnit
    Transformer --> BinFile
    Transformer -.optional.-> CFGRecovery
    
    BinHandle --> BinFile
    BinHandle --> LiftingUnit
```

**FileViewer** uses `BinHandle` to access binary files and calls format-specific APIs on `IBinFile` implementations (ELFBinFile, PEBinFile, MachBinFile).

**BinDump** uses `BinHandle` to create `LiftingUnit` for instruction parsing and lifting. It leverages file format information for section identification.

**Transformer** actions can use any part of B2R2's infrastructure. The `LoadAction` creates `BinHandle` objects, `DisasmAction` uses `LiftingUnit`, and advanced actions can invoke middle-end analysis components.

**Sources:** [src/RearEnd/FileViewer/Program.fs:225-231](), [src/RearEnd/BinDump/Program.fs:182-188](), [src/RearEnd/Transformer/LoadAction.fs]()

---

# Page: FileViewer

# FileViewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RearEnd/FileViewer/DisplayItem.fs](src/RearEnd/FileViewer/DisplayItem.fs)
- [src/RearEnd/FileViewer/ELFViewer.fs](src/RearEnd/FileViewer/ELFViewer.fs)
- [src/RearEnd/FileViewer/Helper.fs](src/RearEnd/FileViewer/Helper.fs)
- [src/RearEnd/FileViewer/MachViewer.fs](src/RearEnd/FileViewer/MachViewer.fs)
- [src/RearEnd/FileViewer/PEViewer.fs](src/RearEnd/FileViewer/PEViewer.fs)
- [src/RearEnd/FileViewer/Program.fs](src/RearEnd/FileViewer/Program.fs)

</details>



## Purpose and Scope

FileViewer is a command-line tool for inspecting binary file metadata across multiple executable formats. It provides uniform access to format-specific information for ELF, PE (Portable Executable), and Mach-O binaries, displaying headers, sections, symbols, relocations, and other structural metadata in human-readable tabular format.

This page documents the FileViewer tool's architecture, display modes, and format-specific viewers. For disassembly and instruction lifting, see [BinDump](#5.2). For binary transformation capabilities, see [Transformer](#5.3).

---

## Tool Architecture

FileViewer uses a **format-dispatch architecture** where a central orchestration layer delegates to format-specific viewer modules based on the binary file type. The tool reads binaries through the `BinHandle` abstraction and routes display requests to the appropriate viewer.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main (Program.fs:254-258)"]
        Dump["dump function<br/>Parse args, iterate files"]
    end
    
    subgraph "Orchestration Layer"
        DumpFile["dumpFile<br/>Create BinHandle, dispatch display"]
        PrintBasic["printBasic<br/>Basic info + security"]
        PrintAll["printAll<br/>All format data"]
        PrintSelectively["printSelectively<br/>Specific display items"]
    end
    
    subgraph "Common Display Functions"
        DumpBasic["dumpBasic<br/>Format, arch, entry point"]
        DumpSecurity["dumpSecurity<br/>Stripped, NX, PIE"]
        DumpSpecific["dumpSpecific<br/>Format dispatcher"]
    end
    
    subgraph "Format Dispatching"
        ELFMatch["Match :? ELFBinFile"]
        PEMatch["Match :? PEBinFile"]
        MachMatch["Match :? MachBinFile"]
    end
    
    subgraph "Format Viewers"
        ELFViewer["ELFViewer module<br/>22 functions"]
        PEViewer["PEViewer module<br/>15 functions"]
        MachViewer["MachViewer module<br/>18 functions"]
    end
    
    subgraph "Infrastructure"
        BinHandle["BinHandle<br/>Unified binary access"]
        Terminal["Terminal.Out<br/>Formatted output"]
        TableConfig["TableConfig<br/>Column alignment"]
    end
    
    Main --> Dump
    Dump --> DumpFile
    DumpFile --> BinHandle
    DumpFile --> PrintBasic
    DumpFile --> PrintAll
    DumpFile --> PrintSelectively
    
    PrintBasic --> DumpBasic
    PrintBasic --> DumpSecurity
    
    PrintAll --> DumpSpecific
    PrintSelectively --> DumpSpecific
    
    DumpSpecific --> ELFMatch
    DumpSpecific --> PEMatch
    DumpSpecific --> MachMatch
    
    ELFMatch --> ELFViewer
    PEMatch --> PEViewer
    MachMatch --> MachViewer
    
    ELFViewer --> Terminal
    PEViewer --> Terminal
    MachViewer --> Terminal
    
    Terminal --> TableConfig
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:1-259]()

The dispatch pattern is implemented through F# pattern matching on the `IBinFile` interface:

```fsharp
let dumpSpecific opts (file: IBinFile) title elf pe mach =
  Terminal.Out.PrintSectionTitle title
  match file with
  | :? ELFBinFile as file -> elf opts file
  | :? PEBinFile as file -> pe opts file
  | :? MachBinFile as file -> mach opts file
  | _ -> Terminator.futureFeature ()
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:51-58]()

---

## Display Item Types

FileViewer supports multiple display modes, represented by the `DisplayItem` discriminated union. Display items fall into three categories: **common items** (available for all formats), **format-specific items**, and the special **DisplayAll** mode.

```mermaid
graph TB
    subgraph "Common Display Items"
        DisplayAll["DisplayAll<br/>Complete dump"]
        DisplayFileHeader["DisplayFileHeader<br/>File header metadata"]
        DisplaySectionHeaders["DisplaySectionHeaders<br/>Section table"]
        DisplaySectionDetails["DisplaySectionDetails of string<br/>Individual section"]
        DisplaySymbols["DisplaySymbols<br/>Symbol table"]
        DisplayRelocations["DisplayRelocations<br/>Relocation entries"]
        DisplayFunctions["DisplayFunctions<br/>Function symbols"]
        DisplayExceptionTable["DisplayExceptionTable<br/>Exception handling info"]
    end
    
    subgraph "ELF-Specific Items"
        ELFProgramHeader["ELFDisplayProgramHeader<br/>Segments (phdrs)"]
        ELFPLT["ELFDisplayPLT<br/>Linkage table"]
        ELFEHFrame["ELFDisplayEHFrame<br/>.eh_frame section"]
        ELFGccExceptTable["ELFDisplayGccExceptTable<br/>.gcc_except_table"]
        ELFNotes["ELFDisplayNotes<br/>Note sections"]
    end
    
    subgraph "PE-Specific Items"
        PEImports["PEDisplayImports<br/>Import Address Table"]
        PEExports["PEDisplayExports<br/>Export table"]
        PEOptionalHeader["PEDisplayOptionalHeader<br/>Optional header"]
        PECLRHeader["PEDisplayCLRHeader<br/>.NET metadata"]
        PEDependencies["PEDisplayDependencies<br/>Linked libraries"]
    end
    
    subgraph "Mach-Specific Items"
        MachArchive["MachDisplayArchiveHeader<br/>Archive metadata"]
        MachUniversal["MachDisplayUniversalHeader<br/>FAT binary"]
        MachLoadCommands["MachDisplayLoadCommands<br/>Load commands"]
        MachSharedLibs["MachDisplaySharedLibs<br/>Linked dylibs"]
    end
    
    DisplayAll -.-> DisplayFileHeader
    DisplayAll -.-> DisplaySectionHeaders
    DisplayAll -.-> DisplaySymbols
    DisplayAll -.-> DisplayRelocations
    DisplayAll -.-> DisplayFunctions
    DisplayAll -.-> DisplayExceptionTable
```

**Sources:** [src/RearEnd/FileViewer/DisplayItem.fs:1-74]()

### Display Item Enumeration

| Display Item | Description | Formats |
|--------------|-------------|---------|
| `DisplayAll` | Complete dump of all available information | All |
| `DisplayFileHeader` | File format header (COFF, ELF header, Mach header) | All |
| `DisplaySectionHeaders` | Section/segment table with addresses and sizes | All |
| `DisplaySectionDetails of string` | Detailed metadata for a specific section by name | All |
| `DisplaySymbols` | Static and dynamic symbol tables | All |
| `DisplayRelocations` | Relocation entries for position-independent code | All |
| `DisplayFunctions` | Function entry points from symbol table | All |
| `DisplayExceptionTable` | Exception handling metadata | All |
| `DisplayELFSpecific` | ELF-only features (program headers, PLT, .eh_frame, etc.) | ELF |
| `DisplayPESpecific` | PE-only features (imports, exports, CLR header, etc.) | PE |
| `DisplayMachSpecific` | Mach-O-only features (load commands, FAT binaries, etc.) | Mach-O |

**Sources:** [src/RearEnd/FileViewer/DisplayItem.fs:51-74]()

---

## Command-Line Interface

FileViewer is invoked with the `fileview` command, accepting multiple binary files and optional display mode flags.

### Basic Usage

```bash
# Display basic information (default)
fileview binary.elf

# Display all information
fileview -a binary.elf

# Display specific items
fileview -H binary.elf          # File header
fileview -s binary.elf          # Sections
fileview -S .text binary.elf    # Specific section details
fileview -y binary.elf          # Symbols
fileview -r binary.elf          # Relocations
fileview -f binary.elf          # Functions

# Verbose mode (more columns)
fileview -v -s binary.elf

# Multiple files
fileview binary1.elf binary2.exe binary3.dylib
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:233-258]()

### Display Dispatch Flow

The main entry point orchestrates display based on the `FileViewerOpts.DisplayItems` set:

```mermaid
graph LR
    subgraph "Command Line"
        Args["args: string[]"]
    end
    
    subgraph "Option Parsing"
        CmdOpts["CmdOpts.parseAndRun"]
        Spec["FileViewerOpts.Spec"]
        Default["FileViewerOpts.Default"]
    end
    
    subgraph "Main Function"
        Main["main (entry point)"]
        Dump["dump function"]
    end
    
    subgraph "File Processing"
        DumpFile["dumpFile (per file)"]
        PrintFileName["printFileName"]
    end
    
    subgraph "Display Decision"
        EmptyCheck{"DisplayItems.Count = 0?"}
        AllCheck{"Contains DisplayAll?"}
        PrintBasic["printBasic<br/>Basic + security"]
        PrintAll["printAll<br/>Complete dump"]
        PrintSelectively["printSelectively<br/>Specific items"]
    end
    
    Args --> Main
    Main --> CmdOpts
    CmdOpts --> Spec
    CmdOpts --> Default
    CmdOpts --> Dump
    
    Dump --> DumpFile
    DumpFile --> PrintFileName
    DumpFile --> EmptyCheck
    
    EmptyCheck -->|Yes| PrintBasic
    EmptyCheck -->|No| AllCheck
    AllCheck -->|Yes| PrintAll
    AllCheck -->|No| PrintSelectively
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:225-231](), [src/RearEnd/FileViewer/Program.fs:254-258]()

---

## ELF Viewer Module

The `ELFViewer` module provides comprehensive inspection of ELF (Executable and Linkable Format) binaries, including Linux executables, shared libraries, and object files.

### ELF Display Functions

```mermaid
graph TB
    subgraph "Header Information"
        DumpFileHeader["dumpFileHeader<br/>ELF header fields"]
        ComputeMagicBytes["computeMagicBytes<br/>First 16 bytes"]
        ComputeEntryPoint["computeEntryPoint<br/>Entry address"]
    end
    
    subgraph "Section Information"
        DumpSectionHeaders["dumpSectionHeaders<br/>Section table"]
        DumpSectionDetails["dumpSectionDetails<br/>Individual section"]
        ComputeSectionEndAddr["computeSectionEndAddr<br/>End address calculation"]
    end
    
    subgraph "Symbol Information"
        DumpSymbols["dumpSymbols<br/>Static + dynamic symbols"]
        PrintSymbolInfo["printSymbolInfo<br/>Format selector"]
        PrintSymbolInfoVerbose["printSymbolInfoVerbose<br/>Full details"]
        PrintSymbolInfoNonVerbose["printSymbolInfoNonVerbose<br/>Compact view"]
        GetSectionSymbolName["getSectionSymbolName<br/>STT_SECTION handling"]
        VerInfoToString["verInfoToString<br/>Version string"]
    end
    
    subgraph "Relocation Information"
        DumpRelocs["dumpRelocs<br/>Relocation entries"]
    end
    
    subgraph "Dynamic Linking"
        DumpDynamicSection["dumpDynamicSection<br/>Dynamic array"]
        MakeStringTableReader["makeStringTableReader<br/>DT_STRTAB access"]
        DumpLinkageTable["dumpLinkageTable<br/>PLT/GOT entries"]
    end
    
    subgraph "Program Headers"
        DumpSegments["dumpSegments<br/>Loadable segments"]
    end
    
    subgraph "Exception Handling"
        DumpExceptionTable["dumpExceptionTable<br/>Exception map"]
        DumpEHFrame["dumpEHFrame<br/>.eh_frame CIE/FDE"]
        DumpGccExceptTable["dumpGccExceptTable<br/>.gcc_except_table LSDA"]
        CfaToString["cfaToString<br/>CFA representation"]
        RuleToString["ruleToString<br/>Unwinding rules"]
    end
    
    subgraph "Function Information"
        DumpFunctions["dumpFunctions<br/>Function addresses"]
    end
    
    DumpFileHeader --> ComputeMagicBytes
    DumpFileHeader --> ComputeEntryPoint
    
    DumpSectionHeaders --> ComputeSectionEndAddr
    
    DumpSymbols --> PrintSymbolInfo
    PrintSymbolInfo --> PrintSymbolInfoVerbose
    PrintSymbolInfo --> PrintSymbolInfoNonVerbose
    PrintSymbolInfoVerbose --> GetSectionSymbolName
    PrintSymbolInfoVerbose --> VerInfoToString
    
    DumpDynamicSection --> MakeStringTableReader
    
    DumpEHFrame --> CfaToString
    DumpEHFrame --> RuleToString
```

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:1-500]()

### Key ELF Functions

#### File Header Dump

The `dumpFileHeader` function displays the ELF header metadata including magic bytes, class (32/64-bit), endianness, ABI, machine type, and entry point:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:48-69]()

#### Section Headers

The `dumpSectionHeaders` function displays the section table. In verbose mode, it shows 12 columns including start address, end address, name, type, offset, size, entry size, link, info, alignment, and flags. In compact mode, it shows only number, start, end, and name:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:75-141]()

#### Symbol Table

The `dumpSymbols` function displays both static and dynamic symbol tables, with a verbose mode showing address, name, library version, size, type, binding, visibility, and section index. Symbols are categorized with "(s)" for static and "(d)" for dynamic:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:244-245](), [src/RearEnd/FileViewer/ELFViewer.fs:193-242]()

#### Dynamic Section

The `dumpDynamicSection` function parses the dynamic array entries (DT_* tags) and displays them with human-readable names. For DT_NEEDED, DT_SONAME, DT_RPATH, and DT_RUNPATH entries, it resolves string table offsets to display library names:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:303-324]()

#### PLT/GOT Linkage Table

The `dumpLinkageTable` function displays the Procedure Linkage Table (PLT) and Global Offset Table (GOT) entries, showing trampoline addresses, table addresses, function names, library names, and associated relocation information:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:384-438]()

#### Exception Handling Information

The `dumpEHFrame` function displays `.eh_frame` section data, including Common Information Entries (CIE) and Frame Description Entries (FDE). For each FDE, it shows PC ranges and unwinding information with Canonical Frame Address (CFA) calculations and register unwinding rules:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:452-480]()

The `dumpGccExceptTable` function displays `.gcc_except_table` (LSDA - Language Specific Data Area) entries, showing address ranges and exception landing pad information:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:482-496]()

---

## PE Viewer Module

The `PEViewer` module handles Portable Executable format inspection for Windows executables, DLLs, and .NET assemblies.

### PE Display Functions

```mermaid
graph TB
    subgraph "Header Information"
        DumpFileHeader["dumpFileHeader<br/>COFF header"]
        TranslateCharacteristics["translateCharacteristics<br/>COFF flags"]
    end
    
    subgraph "Section Information"
        DumpSectionHeaders["dumpSectionHeaders<br/>Section table"]
        DumpSectionDetails["dumpSectionDetails<br/>Individual section"]
        TranslateSectionChracteristics["translateSectionChracteristics<br/>Section flags"]
    end
    
    subgraph "Symbol Information"
        DumpSymbols["dumpSymbols<br/>All symbols"]
        PrintSymbolInfo["printSymbolInfo<br/>Static + imported + exported"]
        PrintSymbolRow["printSymbolRow<br/>Single symbol"]
    end
    
    subgraph "Relocation Information"
        DumpRelocs["dumpRelocs<br/>Relocation blocks"]
    end
    
    subgraph "Import/Export Tables"
        DumpImports["dumpImports<br/>Import Address Table"]
        DumpExports["dumpExports<br/>Export table + forwards"]
        AddrFromRVA["addrFromRVA<br/>RVA to address"]
    end
    
    subgraph "Optional Header"
        DumpOptionalHeader["dumpOptionalHeader<br/>PE optional header"]
        TranslateDllChracteristcs["translateDllChracteristcs<br/>DLL characteristics"]
    end
    
    subgraph "CLR Information"
        DumpCLRHeader["dumpCLRHeader<br/>.NET metadata"]
        TranslateCorFlags["translateCorFlags<br/>CLR flags"]
    end
    
    subgraph "Dependencies"
        DumpDependencies["dumpDependencies<br/>Linked libraries"]
    end
    
    subgraph "Function Information"
        DumpFunctions["dumpFunctions<br/>Function addresses"]
    end
    
    DumpFileHeader --> TranslateCharacteristics
    
    DumpSectionHeaders --> TranslateSectionChracteristics
    DumpSectionDetails --> TranslateSectionChracteristics
    
    DumpSymbols --> PrintSymbolInfo
    PrintSymbolInfo --> PrintSymbolRow
    
    DumpImports --> AddrFromRVA
    DumpExports --> AddrFromRVA
    
    DumpOptionalHeader --> TranslateDllChracteristcs
    
    DumpCLRHeader --> TranslateCorFlags
```

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:1-535]()

### Key PE Functions

#### File Header Dump

The `dumpFileHeader` function displays the COFF header including machine type, section count, timestamp, and characteristics flags. The `translateChracteristics` helper enumerates all set flags:

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:50-66](), [src/RearEnd/FileViewer/PEViewer.fs:36-48]()

#### Section Headers

The `dumpSectionHeaders` function displays section metadata. In verbose mode, it shows 13 columns including virtual size, virtual address, raw size, raw pointer, relocation pointer, line number pointer, counts, and characteristics. Section characteristics are decoded using `translateSectionChracteristics`:

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:86-156](), [src/RearEnd/FileViewer/PEViewer.fs:68-84]()

#### Import Table

The `dumpImports` function displays the Import Address Table (IAT), showing imported functions, their source DLL, and table addresses. Imports can be by ordinal (numeric) or by name (hint+name):

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:268-285]()

#### Export Table

The `dumpExports` function displays both regular exports (with function addresses) and forwarded exports (redirected to another DLL). Forwarded exports show the target DLL and function:

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:287-307]()

#### Optional Header

The `dumpOptionalHeader` function displays the PE Optional Header, which contains critical metadata including image base, entry point, section alignment, subsystem, stack/heap sizes, and data directory RVAs for all 16 directories (export, import, resource, exception, etc.):

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:327-463]()

#### CLR Header

The `dumpCLRHeader` function displays the Common Language Runtime header for .NET assemblies, including runtime version, metadata directory, flags, and various managed code directories. If no CLR header exists, it displays "Not found":

**Sources:** [src/RearEnd/FileViewer/PEViewer.fs:479-528]()

---

## Mach-O Viewer Module

The `MachViewer` module handles Mach-O (Mach Object) format inspection for macOS/iOS executables, dylibs, and bundles.

### Mach-O Display Functions

```mermaid
graph TB
    subgraph "Header Information"
        DumpFileHeader["dumpFileHeader<br/>Mach header"]
        TranslateFlags["translateFlags<br/>MachFlag enumeration"]
    end
    
    subgraph "Section Information"
        DumpSectionHeaders["dumpSectionHeaders<br/>Section table"]
        DumpSectionDetails["dumpSectionDetails<br/>Individual section"]
        TranslateAttribs["translateAttribs<br/>Section attributes"]
    end
    
    subgraph "Symbol Information"
        DumpSymbols["dumpSymbols<br/>Static + dynamic"]
        PrintSymbolInfo["printSymbolInfo<br/>Format selector"]
        PrintSymbolInfoVerbose["printSymbolInfoVerbose<br/>Full details"]
        PrintSymbolInfoNonVerbose["printSymbolInfoNonVerbose<br/>Compact view"]
        GetSymbolLibName["getSymbolLibName<br/>Library version"]
        GetLibName["getLibName<br/>Version string"]
        ToVersionString["toVersionString<br/>Version format"]
    end
    
    subgraph "Relocation Information"
        DumpRelocs["dumpRelocs<br/>Relocation entries"]
    end
    
    subgraph "Universal Binary"
        DumpUniversalHeader["dumpUniversalHeader<br/>FAT binary architectures"]
    end
    
    subgraph "Load Commands"
        DumpLoadCommands["dumpLoadCommands<br/>All load commands"]
        PrintSegCmd["printSegCmd<br/>LC_SEGMENT*"]
        PrintSymTabCmd["printSymTabCmd<br/>LC_SYMTAB"]
        PrintDySymTabCmd["printDySymTabCmd<br/>LC_DYSYMTAB"]
        PrintDyLibCmd["printDyLibCmd<br/>LC_LOAD_DYLIB"]
        PrintDyLdInfoCmd["printDyLdInfoCmd<br/>LC_DYLD_INFO"]
        PrintFuncStartsCmd["printFuncStartsCmd<br/>LC_FUNCTION_STARTS"]
        PrintMainCmd["printMainCmd<br/>LC_MAIN"]
        PrintUnhandledCmd["printUnhandledCmd<br/>Unknown commands"]
        ToTimeStampString["toTimeStampString<br/>Unix epoch to local"]
    end
    
    subgraph "Shared Libraries"
        DumpSharedLibs["dumpSharedLibs<br/>Linked dylibs"]
    end
    
    subgraph "Function Information"
        DumpFunctions["dumpFunctions<br/>Function addresses"]
    end
    
    DumpFileHeader --> TranslateFlags
    
    DumpSectionHeaders --> TranslateAttribs
    DumpSectionDetails --> TranslateAttribs
    
    DumpSymbols --> PrintSymbolInfo
    PrintSymbolInfo --> PrintSymbolInfoVerbose
    PrintSymbolInfo --> PrintSymbolInfoNonVerbose
    PrintSymbolInfoVerbose --> GetLibName
    PrintSymbolInfoNonVerbose --> GetLibName
    GetLibName --> ToVersionString
    GetSymbolLibName --> ToVersionString
    
    DumpLoadCommands --> PrintSegCmd
    DumpLoadCommands --> PrintSymTabCmd
    DumpLoadCommands --> PrintDySymTabCmd
    DumpLoadCommands --> PrintDyLibCmd
    DumpLoadCommands --> PrintDyLdInfoCmd
    DumpLoadCommands --> PrintFuncStartsCmd
    DumpLoadCommands --> PrintMainCmd
    DumpLoadCommands --> PrintUnhandledCmd
    
    PrintSegCmd --> DumpSectionDetails
    PrintDyLibCmd --> ToTimeStampString
```

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:1-455]()

### Key Mach-O Functions

#### File Header Dump

The `dumpFileHeader` function displays the Mach header including magic number, CPU type/subtype, file type, number of load commands, command sizes, and flags. The `translateFlags` helper decodes MachFlag enumeration values:

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:49-63](), [src/RearEnd/FileViewer/MachViewer.fs:36-47]()

#### Section Headers

The `dumpSectionHeaders` function displays section metadata. In verbose mode, it shows 14 columns including segment name, size, offset, alignment, relocation offset, number of relocations, type, reserved fields, and attributes. The `translateAttribs` helper decodes SectionAttribute flags:

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:79-147](), [src/RearEnd/FileViewer/MachViewer.fs:65-77]()

#### Universal Binary Header

The `dumpUniversalHeader` function checks if the binary is a FAT (universal) binary and, if so, parses and displays all contained architectures with their CPU type, CPU subtype, offset, and size:

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:297-312]()

#### Load Commands

The `dumpLoadCommands` function iterates through all Mach-O load commands and dispatches to specialized print functions based on command type. For `LC_SEGMENT` and `LC_SEGMENT_64` commands, it also displays all sections within that segment:

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:421-440]()

Load command types handled:
- `LC_SEGMENT` / `LC_SEGMENT_64` - Memory segments
- `LC_SYMTAB` - Symbol table location
- `LC_DYSYMTAB` - Dynamic symbol table
- `LC_LOAD_DYLIB` / `LC_LOAD_WEAK_DYLIB` - Linked libraries
- `LC_DYLD_INFO` / `LC_DYLD_INFO_ONLY` - Dynamic linker info
- `LC_FUNCTION_STARTS` - Function start addresses
- `LC_MAIN` - Entry point

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:314-412]()

#### Shared Libraries

The `dumpSharedLibs` function extracts and displays all dynamically linked libraries (dylibs) from `LC_LOAD_DYLIB` commands, showing library names, current versions, and compatibility versions:

**Sources:** [src/RearEnd/FileViewer/MachViewer.fs:442-454]()

---

## Output Formatting

FileViewer uses the `Terminal.Out` system from `B2R2.RearEnd.Utils` to produce aligned tabular output with configurable column widths and formatting.

### Table Configuration

The `TableConfig` type defines column layout with alignment specifications:

```mermaid
graph LR
    subgraph "TableConfig"
        DefaultTwoColumn["DefaultTwoColumn<br/>Label + Value"]
        Indentation["Indentation: int<br/>Left padding"]
        Columns["Columns: ColumnFormat list<br/>LeftAligned, RightAligned"]
    end
    
    subgraph "Terminal Output"
        TerminalOut["Terminal.Out"]
        PrintLine["PrintLine<br/>Single line"]
        PrintSectionTitle["PrintSectionTitle<br/>== Title =="]
        PrintSubsectionTitle["PrintSubsectionTitle<br/>- Title"]
        PrintSubsubsectionTitle["PrintSubsubsectionTitle<br/>* Title"]
    end
    
    subgraph "Output Operators"
        OpAdd["<== operator<br/>Add config"]
        OpAddRow["<== operator<br/>Add row"]
        OpFlush["<=/ operator<br/>Add row + flush"]
        OpPrint["<=? operator<br/>Error message"]
    end
    
    DefaultTwoColumn --> TerminalOut
    Indentation --> TerminalOut
    Columns --> TerminalOut
    
    TerminalOut --> OpAdd
    TerminalOut --> OpAddRow
    TerminalOut --> OpFlush
    TerminalOut --> OpPrint
    
    TerminalOut --> PrintLine
    TerminalOut --> PrintSectionTitle
    TerminalOut --> PrintSubsectionTitle
    TerminalOut --> PrintSubsubsectionTitle
```

**Sources:** [src/RearEnd/FileViewer/Helper.fs:1-41]()

### Column Alignment

The `columnWidthOfAddr` helper calculates appropriate column width for address fields based on word size (e.g., 16 characters for 64-bit addresses: "0x" + 16 hex digits):

**Sources:** [src/RearEnd/FileViewer/Helper.fs:36-37]()

### Colored Output

FileViewer uses `ColoredString` to highlight important values like entry points in green:

```fsharp
let computeEntryPoint (hdr: Header) =
  ColoredString(Green, HexString.ofUInt64 hdr.EntryPoint)
  |> OutputColored
```

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:44-46]()

### Example Output Pattern

A typical display function follows this pattern:

1. Configure table with `TableConfig.DefaultTwoColumn` or custom columns
2. Print section title with `Terminal.Out.PrintSectionTitle`
3. Add column headers with `<==` operator
4. Add separator with `<=/ "  ---"`
5. Iterate data and add rows with `<=/` operator
6. Print blank line with `Terminal.Out.PrintLine()`

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:48-69](), [src/RearEnd/FileViewer/Program.fs:32-49]()

---

## Helper Utilities

The `Helper` module provides common formatting utilities shared across format-specific viewers.

### Utility Functions

| Function | Purpose | Example Output |
|----------|---------|---------------|
| `normalizeEmpty` | Replace null/empty strings with "(n/a)" | `"" -> "(n/a)"` |
| `toNBytes` | Format byte count | `4096UL -> "4096 bytes"` |
| `columnWidthOfAddr` | Calculate address column width | `64-bit -> 18` |
| `toLibString` | Prefix library names with "@" | `"libc.so.6" -> "@libc.so.6"` |

**Sources:** [src/RearEnd/FileViewer/Helper.fs:30-40]()

### Hex String Formatting

The `HexString` module from `B2R2.RearEnd.Utils` provides hex formatting:

```fsharp
HexString.ofUInt64 addr       // "0x400000"
HexString.ofInt32 value       // "0x12345678"
```

### Address Formatting

The `Addr.toString` function formats addresses according to word size:

```fsharp
Addr.toString WordSize.Bit64 0x400000UL  // "0x0000000000400000"
Addr.toString WordSize.Bit32 0x400000UL  // "0x00400000"
```

---

## File Processing Flow

FileViewer processes binaries through a multi-stage pipeline:

```mermaid
graph TB
    subgraph "Stage 1: Initialization"
        Args["Command-line args"]
        ParseOpts["CmdOpts.parseAndRun<br/>Parse options"]
        Opts["FileViewerOpts<br/>ISA, BaseAddress,<br/>DisplayItems, Verbose"]
    end
    
    subgraph "Stage 2: Per-File Processing"
        FileList["File paths"]
        DumpFile["dumpFile<br/>Main orchestrator"]
        CreateHandle["BinHandle(filePath,<br/>opts.ISA,<br/>opts.BaseAddress)"]
        PrintFileName["printFileName<br/>Colored header"]
    end
    
    subgraph "Stage 3: Display Decision"
        CheckCount{"DisplayItems<br/>.Count = 0?"}
        CheckAll{"Contains<br/>DisplayAll?"}
        BasicInfo["printBasic<br/>Format + arch +<br/>entry + security"]
        AllInfo["printAll<br/>Complete dump"]
        SelectedInfo["printSelectively<br/>Specific items"]
    end
    
    subgraph "Stage 4: Format Dispatch"
        Match["Pattern match<br/>IBinFile type"]
        ELF["ELFViewer<br/>functions"]
        PE["PEViewer<br/>functions"]
        Mach["MachViewer<br/>functions"]
    end
    
    subgraph "Stage 5: Output"
        Terminal["Terminal.Out<br/>Formatted tables"]
        Flush["Flush output"]
    end
    
    Args --> ParseOpts
    ParseOpts --> Opts
    Opts --> FileList
    
    FileList --> DumpFile
    DumpFile --> CreateHandle
    DumpFile --> PrintFileName
    DumpFile --> CheckCount
    
    CheckCount -->|Yes| BasicInfo
    CheckCount -->|No| CheckAll
    CheckAll -->|Yes| AllInfo
    CheckAll -->|No| SelectedInfo
    
    BasicInfo --> Match
    AllInfo --> Match
    SelectedInfo --> Match
    
    Match --> ELF
    Match --> PE
    Match --> Mach
    
    ELF --> Terminal
    PE --> Terminal
    Mach --> Terminal
    
    Terminal --> Flush
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:225-252]()

### BinHandle Integration

FileViewer creates a `BinHandle` for each binary, which provides the unified `IBinFile` interface. The handle can be parameterized with ISA override and base address:

```fsharp
let hdl = BinHandle(filePath, opts.ISA, opts.BaseAddress)
let file = hdl.File
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:226-227]()

For functions that need access to the register factory or exception frame parsing, the handle is passed through:

```fsharp
dumpExceptionTable hdl opts file
dumpEHFrame hdl file
```

**Sources:** [src/RearEnd/FileViewer/Program.fs:182](), [src/RearEnd/FileViewer/Program.fs:188]()

---

## Error Handling

FileViewer implements defensive error handling at multiple levels:

### Invalid Format Access

When a format-specific feature is requested for the wrong binary type, the `badAccess` function raises `InvalidFileFormatException`:

```fsharp
let badAccess _ _ =
  raise InvalidFileFormatException
```

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:35-36](), [src/RearEnd/FileViewer/PEViewer.fs:33-34](), [src/RearEnd/FileViewer/MachViewer.fs:33-34]()

### Future Features

Unimplemented display modes call `Terminator.futureFeature()` to indicate planned functionality:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:498-499](), [src/RearEnd/FileViewer/MachViewer.fs:295]()

### Missing Data

When optional data is missing (e.g., section not found, symbol not found), viewers display "Not found" or "(n/a)" rather than throwing exceptions:

**Sources:** [src/RearEnd/FileViewer/ELFViewer.fs:159](), [src/RearEnd/FileViewer/PEViewer.fs:189-190](), [src/RearEnd/FileViewer/MachViewer.fs:169-170]()

---

# Page: BinDump

# BinDump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj](src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj)
- [src/RearEnd/BinDump/BinCodeDumper.fs](src/RearEnd/BinDump/BinCodeDumper.fs)
- [src/RearEnd/BinDump/DumpMode.fs](src/RearEnd/BinDump/DumpMode.fs)
- [src/RearEnd/BinDump/IBinDumper.fs](src/RearEnd/BinDump/IBinDumper.fs)
- [src/RearEnd/BinDump/Program.fs](src/RearEnd/BinDump/Program.fs)
- [src/RearEnd/Utils/ColoredString.fs](src/RearEnd/Utils/ColoredString.fs)

</details>



BinDump is a command-line disassembly tool that outputs either human-readable assembly code or lifted LowUIR statements from binary files. It supports multiple binary formats (ELF, PE, Mach-O, WebAssembly) and architectures, and can operate on complete binaries, specific sections, or raw hex strings.

For binary file format inspection (headers, sections, symbols), see [FileViewer](#5.1). For interactive analysis capabilities, see [REPL](#5.4).

## Overview

BinDump provides two primary output modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Disassembly** | Traditional assembly listing with addresses and opcodes | Human inspection, reverse engineering |
| **LowUIR** | Lifted intermediate representation statements | Programmatic analysis, IR verification |

The tool can process:
- Binary files (ELF, PE, Mach-O, WASM, raw binaries)
- Specific sections within structured binaries
- Raw hex strings provided via command-line
- Multiple files in a single invocation

**Sources:** [src/RearEnd/BinDump/Program.fs:1-241](), [src/RearEnd/BinDump/DumpMode.fs:1-37]()

## Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main<br/>(Program.fs:238)"]
        DumpMain["dumpMain<br/>(Program.fs:222)"]
    end
    
    subgraph "Processing Functions"
        DumpFiles["dumpFiles<br/>(Program.fs:190)"]
        DumpFile["dumpFile<br/>(Program.fs:182)"]
        DumpRegularFile["dumpRegularFile<br/>(Program.fs:163)"]
        DumpRawBinary["dumpRawBinary<br/>(Program.fs:77)"]
        DumpDataString["dumpDataString<br/>(Program.fs:207)"]
    end
    
    subgraph "Core Dumper"
        MakeCodeDumper["makeCodeDumper<br/>(Program.fs:63)"]
        MakeTableDumper["makeTableDumper<br/>(Program.fs:70)"]
        BinCodeDumper["BinCodeDumper<br/>(BinCodeDumper.fs:36)"]
        IBinDumper["IBinDumper<br/>(IBinDumper.fs:31)"]
    end
    
    subgraph "Configuration"
        BinDumpOpts["BinDumpOpts"]
        DumpMode["DumpMode<br/>Disassembly | LowUIR<br/>(DumpMode.fs:31)"]
        TableConfig["TableConfig<br/>getTableConfig<br/>(Program.fs:42)"]
    end
    
    subgraph "Front-End Dependencies"
        BinHandle["BinHandle"]
        LiftingUnit["LiftingUnit"]
    end
    
    Main --> DumpMain
    DumpMain --> DumpFiles
    DumpMain --> DumpDataString
    DumpFiles --> DumpFile
    DumpFile --> DumpRegularFile
    DumpFile --> DumpRawBinary
    
    DumpRegularFile --> MakeCodeDumper
    DumpRegularFile --> MakeTableDumper
    DumpRawBinary --> MakeCodeDumper
    DumpDataString --> MakeCodeDumper
    
    MakeCodeDumper --> BinCodeDumper
    MakeTableDumper --> BinCodeDumper
    BinCodeDumper -.implements.-> IBinDumper
    
    BinDumpOpts --> DumpMode
    BinDumpOpts --> TableConfig
    DumpMode --> BinCodeDumper
    TableConfig --> BinCodeDumper
    
    BinHandle --> BinCodeDumper
    LiftingUnit --> BinCodeDumper
```

**Sources:** [src/RearEnd/BinDump/Program.fs:1-241](), [src/RearEnd/BinDump/B2R2.RearEnd.BinDump.fsproj:1-22]()

## Command-Line Interface

### Usage Patterns

```
bindump [options] <binary file(s)>
bindump [options] -s <hexstring>
```

### Key Options

The tool accepts various command-line options via `BinDumpOpts`:

| Option Category | Options | Description |
|----------------|---------|-------------|
| **Output Mode** | `--lowuir` | Output LowUIR statements instead of disassembly |
| **Optimization** | `--optimize` | Apply local optimization to LowUIR output |
| **Syntax** | `--syntax` | Choose disassembly syntax (Intel, AT&T, etc.) |
| **Display** | `--symbols` | Show symbol names<br/>`--color` | Enable colored output<br/>`--wide` | Use 32-byte hex dump width |
| **Section** | `--section <name>` | Dump only specified section |
| **Architecture** | `--isa` | Override ISA detection<br/>`--thumb` | Enable ARM Thumb mode<br/>`--base` | Set base address |
| **Input** | `-s <hexstring>` | Disassemble raw hex string |

**Sources:** [src/RearEnd/BinDump/Program.fs:34-36](), [src/RearEnd/BinDump/BinDumpOpts.fs:1-10]()

### Processing Flow

```mermaid
graph TB
    Start["Command-line args"]
    ParseOpts["CmdOpts.parseAndRun<br/>(Program.fs:240)"]
    CheckInput{"Input type?"}
    
    ProcessFiles["dumpFiles<br/>(Program.fs:190)"]
    ProcessHex["dumpDataString<br/>(Program.fs:207)"]
    
    ValidateFiles{"Files exist?"}
    FileLoop["Iterate files<br/>dumpFile<br/>(Program.fs:182)"]
    
    CreateHandle["Create BinHandle<br/>(Program.fs:184)"]
    CheckFormat{"Binary format?"}
    
    RawBinary["dumpRawBinary<br/>(Program.fs:77)"]
    RegularFile["dumpRegularFile<br/>(Program.fs:163)"]
    
    ProcessSections["Iterate sections<br/>dumpELFSection/PE/Mach<br/>(Program.fs:119-179)"]
    
    DumpSection{"Section type?"}
    CodeSection["Dump as code<br/>dumpOneSection<br/>(Program.fs:114)"]
    DataSection["Dump as hex<br/>dumpData<br/>(Program.fs:97)"]
    
    Output["Terminal output"]
    
    Start --> ParseOpts
    ParseOpts --> CheckInput
    CheckInput -->|"Files"| ProcessFiles
    CheckInput -->|"Hex string"| ProcessHex
    
    ProcessFiles --> ValidateFiles
    ValidateFiles -->|"Valid"| FileLoop
    ValidateFiles -->|"Invalid"| Output
    
    FileLoop --> CreateHandle
    CreateHandle --> CheckFormat
    CheckFormat -->|"Raw"| RawBinary
    CheckFormat -->|"Structured"| RegularFile
    
    RegularFile --> ProcessSections
    ProcessSections --> DumpSection
    
    DumpSection -->|"Code/PLT"| CodeSection
    DumpSection -->|"Data/NOBITS"| DataSection
    
    RawBinary --> Output
    CodeSection --> Output
    DataSection --> Output
    ProcessHex --> Output
```

**Sources:** [src/RearEnd/BinDump/Program.fs:182-241]()

## Dump Modes

### DumpMode Type

The `DumpMode` discriminated union defines the output format:

```fsharp
type DumpMode =
  | Disassembly of DisasmSyntax
  | LowUIR of (LowUIR.Stmt[] -> LowUIR.Stmt[])
```

- **Disassembly**: Produces assembly listing with configurable syntax (Intel, AT&T, etc.)
- **LowUIR**: Outputs lifted intermediate representation with optional optimizer function

The optimizer parameter in `LowUIR` mode allows applying `LocalOptimizer.Optimize` when `--optimize` flag is used [src/RearEnd/BinDump/Program.fs:59-61]().

**Sources:** [src/RearEnd/BinDump/DumpMode.fs:30-36]()

### Mode Configuration

The mode is determined at dumper creation time:

```fsharp
let mode =
  if opts.ShowLowUIR then LowUIR(getOptimizer opts)
  else Disassembly(opts.DisassemblySyntax)
```

Two dumper variants are created:
- **Code dumper** [src/RearEnd/BinDump/Program.fs:63-68](): For code sections, without symbol table formatting
- **Table dumper** [src/RearEnd/BinDump/Program.fs:70-75](): For PLT sections, with fixed-width table formatting

**Sources:** [src/RearEnd/BinDump/Program.fs:63-75]()

## BinCodeDumper Implementation

### Constructor and State

The `BinCodeDumper` class maintains several key pieces of state:

| Field | Type | Purpose |
|-------|------|---------|
| `liftingUnit` | `LiftingUnit` | Parses and lifts instructions |
| `symbols` | `Dictionary<Addr, string>` | Function and linkage table symbols |
| `archmodes` | `Dictionary<Addr, ARMLinkerSymbol>` | ARM/Thumb mode markers |
| `modeSwitch` | `IModeSwitchable` | ARM/Thumb mode controller |
| `wordSize` | `WordSize` | Architecture word size |
| `printInstr` | Function | Mode-specific instruction printer |

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:36-162]()

### Instruction Processing Pipeline

```mermaid
graph TB
    Entry["Dump(ptr)<br/>(BinCodeDumper.fs:188)"]
    Loop["binDump(isFirst, ptr)<br/>(BinCodeDumper.fs:171)"]
    
    CheckValid{"ptr.IsValid?"}
    PrintSymbol["printFuncSymbol<br/>(BinCodeDumper.fs:146)"]
    UpdateMode["updateMode<br/>(BinCodeDumper.fs:136)"]
    
    Parse["liftingUnit.TryParseInstruction<br/>(BinCodeDumper.fs:175)"]
    ParseResult{"Success?"}
    
    PrintInstr["printInstr<br/>(BinCodeDumper.fs:177)"]
    HandleInvalid["handleInvalidIns<br/>(BinCodeDumper.fs:163)"]
    
    AdvancePtr["Advance pointer"]
    Recurse["binDump(false, ptr')"]
    Done["Done"]
    
    Entry --> Loop
    Loop --> CheckValid
    CheckValid -->|"false"| Done
    CheckValid -->|"true"| PrintSymbol
    PrintSymbol --> UpdateMode
    UpdateMode --> Parse
    
    Parse --> ParseResult
    ParseResult -->|"Ok"| PrintInstr
    ParseResult -->|"Error"| HandleInvalid
    
    PrintInstr --> AdvancePtr
    HandleInvalid --> AdvancePtr
    AdvancePtr --> Recurse
    Recurse --> Loop
```

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:171-190]()

### Output Printers

The `printInstr` function delegates to mode-specific implementations:

**Disassembly Mode:**
- **Regular printer** [src/RearEnd/BinDump/BinCodeDumper.fs:56-60](): Plain text output with address, hex bytes, disassembly
- **Color printer** [src/RearEnd/BinDump/BinCodeDumper.fs:89-93](): Colored output with syntax highlighting (mnemonics in green, variables in blue, values in red)

**LowUIR Mode:**
- **IR printer** [src/RearEnd/BinDump/BinCodeDumper.fs:62-66](): Outputs lifted statements using `PrettyPrinter.ToString`

```mermaid
graph LR
    PrintInstr["printInstr function"]
    
    subgraph "Disassembly Printers"
        RegularDis["regularDisPrinter<br/>(BinCodeDumper.fs:56)"]
        ColorDis["colorDisPrinter<br/>(BinCodeDumper.fs:89)"]
    end
    
    subgraph "LowUIR Printer"
        RegularIR["regularIRPrinter<br/>(BinCodeDumper.fs:62)"]
    end
    
    subgraph "Output Formatting"
        PrintRegularDisasm["printRegularDisasm<br/>(BinCodeDumper.fs:51)"]
        PrintColorDisasm["printColorDisasm<br/>(BinCodeDumper.fs:79)"]
        PrintLowUIR["printLowUIR<br/>(BinCodeDumper.fs:46)"]
    end
    
    PrintInstr -->|"Disassembly+color"| ColorDis
    PrintInstr -->|"Disassembly"| RegularDis
    PrintInstr -->|"LowUIR"| RegularIR
    
    RegularDis --> PrintRegularDisasm
    ColorDis --> PrintColorDisasm
    RegularIR --> PrintLowUIR
```

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:46-93](), [src/RearEnd/BinDump/BinCodeDumper.fs:155-161]()

## Symbol Resolution

### Symbol Dictionary Construction

BinCodeDumper builds two types of symbol dictionaries:

**Function symbols** [src/RearEnd/BinDump/BinCodeDumper.fs:97-106]():
```fsharp
let makeFunctionSymbolDictionary (hdl: BinHandle) =
  let funcs = Dictionary()
  for addr in hdl.File.GetFunctionAddresses() do
    match hdl.File.TryFindName addr with
    | Ok name -> funcs.TryAdd(addr, name)
    | Error _ -> funcs.TryAdd(addr, Addr.toFuncName addr)
  for entry in hdl.File.GetLinkageTableEntries() do
    if entry.TrampolineAddress <> 0UL then
      funcs.TryAdd(entry.TrampolineAddress, entry.FuncName)
```

**Linkage table symbols** [src/RearEnd/BinDump/BinCodeDumper.fs:108-113]():
- Used for PLT/GOT sections
- Only includes trampoline addresses from linkage table entries

### Symbol Display

When a new function address is encountered, the symbol is printed before the first instruction:

```fsharp
let printFuncSymbol isFirst addr =
  match symbols.TryGetValue(addr) with
  | true, name ->
    if not isFirst then Terminal.COut.PrintLine()
    Terminal.COut.PrintLine(String.wrapAngleBracket name)
  | false, _ -> ()
```

Output format:
```
<function_name>
00401000: 55               push rbp
```

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:97-151]()

## Architecture Mode Switching

### ARM/Thumb Mode Handling

For ARM32 binaries, BinCodeDumper manages mode switching between ARM and Thumb instruction sets:

**Mode dictionary construction** [src/RearEnd/BinDump/BinCodeDumper.fs:115-125]():
```fsharp
let makeArchModeDictionary (hdl: BinHandle) =
  let modes = Dictionary()
  match hdl.File.Format, hdl.File.ISA with
  | FileFormat.ELFBinary, ARM32 ->
    let elf = hdl.File :?> ELFBinFile
    for s in elf.Symbols.StaticSymbols do
      if s.ARMLinkerSymbol <> ELF.ARMLinkerSymbol.None then
        modes[s.Addr] <- s.ARMLinkerSymbol
```

**Mode switching interface** [src/RearEnd/BinDump/BinCodeDumper.fs:129-134]():
- For ARM32: Extracts `IModeSwitchable` from parser
- For other architectures: Provides no-op implementation

**Mode updates** [src/RearEnd/BinDump/BinCodeDumper.fs:136-140]():
```fsharp
let updateMode addr =
  match archmodes.TryGetValue addr with
  | true, ELF.ARMLinkerSymbol.ARM -> modeSwitch.IsThumb <- false
  | true, ELF.ARMLinkerSymbol.Thumb -> modeSwitch.IsThumb <- true
  | _ -> ()
```

This ensures correct decoding at function boundaries and mode transition points.

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:115-140](), [src/RearEnd/BinDump/IBinDumper.fs:32-34]()

## Output Formatting

### Table Configuration

Output column layout is determined by ISA and mode [src/RearEnd/BinDump/Program.fs:42-57]():

| Mode | Columns | Purpose |
|------|---------|---------|
| **LowUIR** | Single 10-char column | IR statements only |
| **Disassembly** | Address (word-size dependent)<br/>Binary (16 or 36 bytes)<br/>Disassembly (10 chars) | Traditional layout |

Intel architecture gets wider binary column (36 chars) to accommodate variable-length instructions.

### Color Highlighting

When color mode is enabled [src/RearEnd/BinDump/BinCodeDumper.fs:68-93]():

| Element | Color | Example |
|---------|-------|---------|
| Mnemonics | Green | `mov`, `add`, `call` |
| Variables | Blue | Registers, memory references |
| Values | Red | Immediate values, addresses |
| Other | Default | Punctuation, whitespace |

Color formatting uses the `ColoredString` type from `B2R2.RearEnd.Utils` [src/RearEnd/Utils/ColoredString.fs:33-104]().

### Hex Dump Mode

For data sections [src/RearEnd/BinDump/Program.fs:83-102]():
```fsharp
let dumpHex (opts: BinDumpOpts) (hdl: BinHandle) ptr =
  let bytes = hdl.ReadBytes(ptr = ptr, nBytes = ptr.MaxOffset - ptr.Offset + 1)
  let chunkSz = if opts.ShowWide then 32 else 16
  HexDump.render chunkSz hdl.File.ISA.WordSize opts.ShowColor ptr.Addr bytes
```

Output shows offset, hex bytes, and ASCII representation in traditional hex dump format.

**Sources:** [src/RearEnd/BinDump/Program.fs:42-103](), [src/RearEnd/BinDump/BinCodeDumper.fs:68-93]()

## Section-Specific Handling

### Format-Specific Dumping

Different binary formats have specialized section handlers:

**ELF Sections** [src/RearEnd/BinDump/Program.fs:119-127]():
- PLT sections → table dumper (with symbols)
- Code sections → code dumper
- Other sections → hex dump (unless `--disasm` flag forces code interpretation)
- NOBITS sections → special message (no data to dump)

**PE Sections** [src/RearEnd/BinDump/Program.fs:129-134]():
- Uses PE-specific `HasCode` check
- Similar logic to ELF but no PLT handling

**Mach-O Sections** [src/RearEnd/BinDump/Program.fs:136-142]():
- Includes PLT detection like ELF
- Uses Mach-specific section structures

### Section Selection

Two modes of operation:
1. **Full dump** [src/RearEnd/BinDump/Program.fs:169-180](): Iterates all sections in binary
2. **Single section** [src/RearEnd/BinDump/Program.fs:167-168](): Uses `--section` option to dump specific section by name

**Sources:** [src/RearEnd/BinDump/Program.fs:89-180]()

## Hex String Input

### Direct Disassembly

The `-s <hexstring>` option allows disassembling raw bytes without a file [src/RearEnd/BinDump/Program.fs:207-220]():

```fsharp
let private dumpDataString (opts: BinDumpOpts) =
  let hex, isa, isThumb = opts.InputHexStr, opts.ISA, opts.ThumbMode
  let hdl = BinHandle(hex, isa, opts.BaseAddress, detectFormat = false)
  let liftingUnit = hdl.NewLiftingUnit()
  validateHexStringLength liftingUnit opts.InputHexStr
  let opts = { opts with ShowColor = true }
  let dumper = makeCodeDumper hdl cfg opts
  dumper.ModeSwitch.IsThumb <- isThumb
```

**Validation** [src/RearEnd/BinDump/Program.fs:200-205]():
- Checks hex string length is multiple of instruction alignment
- Prevents partial instruction bytes

**Use case**: Quick instruction disassembly without creating binary files:
```bash
bindump -s "4889e5" --isa x64
bindump -s "00482de9" --isa armv7 --thumb
```

**Sources:** [src/RearEnd/BinDump/Program.fs:200-220]()

## Invalid Instruction Handling

When parsing fails [src/RearEnd/BinDump/BinCodeDumper.fs:163-169]():

```fsharp
let handleInvalidIns ptr =
  let wordSize = hdl.File.ISA.WordSize
  let align = liftingUnit.InstructionAlignment
  let bytes = hdl.ReadBytes(ptr = ptr, nBytes = align)
  if dumpMode.IsLowUIR then printLowUIR IllegalStr bytes
  else printRegularDisasm IllegalStr wordSize ptr.Addr bytes
  ptr.Advance align
```

Output shows:
- Disassembly mode: `<address>: <bytes>    (illegal)`
- LowUIR mode: `[<bytes>]` followed by `(illegal)`

The pointer advances by the instruction alignment to continue processing subsequent bytes.

**Sources:** [src/RearEnd/BinDump/BinCodeDumper.fs:163-182]()

---

# Page: Transformer

# Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj](src/RearEnd/Transformer/B2R2.RearEnd.Transformer.fsproj)
- [src/RearEnd/Transformer/DbscanAction.fs](src/RearEnd/Transformer/DbscanAction.fs)
- [src/RearEnd/Transformer/DetectAction.fs](src/RearEnd/Transformer/DetectAction.fs)
- [src/RearEnd/Transformer/DisasmAction.fs](src/RearEnd/Transformer/DisasmAction.fs)
- [src/RearEnd/Transformer/IAction.fs](src/RearEnd/Transformer/IAction.fs)
- [src/RearEnd/Transformer/JaccardAction.fs](src/RearEnd/Transformer/JaccardAction.fs)
- [src/RearEnd/Transformer/ListAction.fs](src/RearEnd/Transformer/ListAction.fs)
- [src/RearEnd/Transformer/LoadAction.fs](src/RearEnd/Transformer/LoadAction.fs)
- [src/RearEnd/Transformer/PrintAction.fs](src/RearEnd/Transformer/PrintAction.fs)
- [src/RearEnd/Transformer/Program.fs](src/RearEnd/Transformer/Program.fs)
- [src/RearEnd/Transformer/SliceAction.fs](src/RearEnd/Transformer/SliceAction.fs)
- [src/RearEnd/Transformer/Types.fs](src/RearEnd/Transformer/Types.fs)
- [src/RearEnd/Transformer/Utils.fs](src/RearEnd/Transformer/Utils.fs)
- [src/RearEnd/Transformer/WinnowingAction.fs](src/RearEnd/Transformer/WinnowingAction.fs)
- [src/RearEnd/Transformer/WriteAction.fs](src/RearEnd/Transformer/WriteAction.fs)

</details>



## Purpose and Scope

The Transformer is a command-line tool that implements a composable action pipeline for binary analysis and transformation tasks. It enables users to chain together multiple analysis operations (called "actions") where each action consumes an object collection and produces a new object collection. The tool is particularly well-suited for binary similarity detection, clustering, and batch processing of binaries.

For information about other rear-end tools, see [FileViewer](#5.1), [BinDump](#5.2), [REPL](#5.4), and [Assembler](#5.5). For information about the underlying binary parsing capabilities, see [Binary File Formats](#3.1) and [BinHandle](#3.4).

**Sources:** [src/RearEnd/Transformer/Program.fs:32-42]()

## Architecture Overview

The Transformer implements a pipeline architecture where actions are chained together, with each action transforming an `ObjCollection` into another `ObjCollection`. This design enables flexible composition of analysis tasks without tight coupling between components.

### Action Pipeline Flow

```mermaid
graph LR
    CLI["Command Line<br/>Arguments"] --> Parser["Command Parser<br/>splitBySpecialSeparators<br/>parseActionCommands"]
    Parser --> ActionMap["Action Map<br/>Map<string, IAction>"]
    
    ActionMap --> Load["LoadAction"]
    Load --> Input1["ObjCollection<br/>{Values: Binary[]}"]
    
    Input1 --> Slice["SliceAction"]
    Slice --> Input2["ObjCollection<br/>{Values: Binary[]}"]
    
    Input2 --> Disasm["DisasmAction"]
    Disasm --> Input3["ObjCollection<br/>{Values: Instruction[][]}"]
    
    Input3 --> Print["PrintAction<br/>(auto-invoked)"]
    Print --> Terminal["Terminal Output"]
    
    style Input1 fill:#f9f9f9
    style Input2 fill:#f9f9f9
    style Input3 fill:#f9f9f9
```

**Diagram: Action Pipeline Execution Flow**

The pipeline operates through the `runCommand` function, which retrieves an action from the `actionMap`, invokes its `Transform` method, and passes the result to the next action. The `--` separator allows parallel execution of the same action across multiple inputs.

**Sources:** [src/RearEnd/Transformer/Program.fs:125-153](), [src/RearEnd/Transformer/Program.fs:160-171]()

### Command Parsing and Grouping

```mermaid
graph TB
    subgraph "Command Line Syntax"
        Args["load file1 -- load file2 -- disasm"]
    end
    
    subgraph "Parsing Stages"
        Args --> Split["splitBySpecialSeparators<br/>Split by '--' and ','"]
        Split --> Groups["parseActionCommands<br/>Group by '--'"]
        Groups --> Commands["breakCommandByComma<br/>Split by ','"]
    end
    
    subgraph "Execution Groups"
        Commands --> Grp1["Group 1: [load file1]"]
        Commands --> Grp2["Group 2: [load file2]"]
        Commands --> Grp3["Group 3: [disasm]"]
        
        Grp1 --> Exec1["Execute load on file1"]
        Grp2 --> Exec2["Execute load on file2"]
        
        Exec1 --> Merge["Merge Results<br/>{Values: [result1, result2]}"]
        Exec2 --> Merge
        
        Merge --> Exec3["Execute disasm on merged"]
    end
```

**Diagram: Command Parsing and Group Execution**

The `--` separator creates parallel execution groups where the same action is applied to different inputs. The `,` separator allows multiple commands within the same group. The parser validates that all commands in a group have the same action ID.

**Sources:** [src/RearEnd/Transformer/Program.fs:92-123](), [src/RearEnd/Transformer/Program.fs:165-170]()

## Core Data Types

### Binary Type

The `Binary` type is the primary data object flowing through the pipeline, representing a byte sequence with optional annotations.

```mermaid
graph TB
    Binary["Binary<br/>Lazy&lt;BinHandle&gt; * annotation"]
    
    Binary --> Handle["Binary.Handle<br/>Extracts BinHandle"]
    Binary --> Annot["Binary.Annotation<br/>Retrieves annotation"]
    Binary --> MakeAnnot["Binary.MakeAnnotation<br/>Creates prefixed annotation"]
    
    Handle --> BinHandle["BinHandle<br/>Unified binary interface"]
    
    subgraph "Constructor Methods"
        Init["Binary.Init(annot, hdl)"]
        PlainInit["Binary.PlainInit(hdl)"]
    end
    
    subgraph "Display Format"
        ToString["ToString()<br/>Format: Binary(fmt) | addr | bytes | annot"]
    end
```

**Diagram: Binary Type Structure**

The `Binary` type uses lazy evaluation for the `BinHandle`, allowing efficient passing through pipeline stages without repeated initialization. The annotation field tracks provenance through transformations (e.g., "Sliced from path/to/file").

**Sources:** [src/RearEnd/Transformer/Types.fs:35-77]()

### Core Type Definitions

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Binary` | Represents binary data with metadata | `Lazy<BinHandle>`, `annotation` |
| `Instruction` | Parsed instruction or error | `ValidInstruction(IInstruction, byte[])` or `BadInstruction(Addr, byte[])` |
| `Fingerprint` | Binary similarity signature | `Patterns: (int * int) list`, `NGramSize`, `WindowSize`, `Annotation` |
| `CFG` | Control flow graph | `CFG(addr, LowUIRCFG)` or `NoCFG(err)` |
| `ObjCollection` | Pipeline data container | `Values: obj array` |
| `ClusterResult` | DBSCAN clustering output | `Clusters: string array array` |

**Sources:** [src/RearEnd/Transformer/Types.fs:35-120]()

## Action Interface

### IAction Contract

```mermaid
classDiagram
    class IAction {
        <<interface>>
        +ActionID: string
        +Signature: string
        +Description: string
        +Transform(args: string list, collection: ObjCollection): ObjCollection
    }
    
    class LoadAction {
        +ActionID = "load"
        +Signature = "unit * str * [isa] -> Binary"
        +Transform()
    }
    
    class SliceAction {
        +ActionID = "slice"
        +Signature = "Binary * [args] -> Binary"
        +Transform()
    }
    
    class DisasmAction {
        +ActionID = "disasm"
        +Signature = "Binary -> Instruction array"
        +Transform()
    }
    
    class WinnowingAction {
        +ActionID = "winnowing"
        +Signature = "Binary * [n] * [wsz] -> Fingerprint"
        +Transform()
    }
    
    class DbscanAction {
        +ActionID = "dbscan"
        +Signature = "Fingerprint collection -> Cluster array"
        +Transform()
    }
    
    class PrintAction {
        +ActionID = "print"
        +Signature = "'a -> unit"
        +Transform()
    }
    
    IAction <|.. LoadAction
    IAction <|.. SliceAction
    IAction <|.. DisasmAction
    IAction <|.. WinnowingAction
    IAction <|.. DbscanAction
    IAction <|.. PrintAction
```

**Diagram: IAction Interface and Implementations**

Each action implements the `IAction` interface with a unique `ActionID` used for command-line invocation. The `Signature` field documents expected input and output types, while `Transform` performs the actual transformation with optional string arguments.

**Sources:** [src/RearEnd/Transformer/IAction.fs:27-39]()

### Action Discovery and Registration

```mermaid
graph TB
    subgraph "Action Loading Process"
        Start["Program Entry Point"] --> CheckDLL{"User DLL<br/>Provided?"}
        
        CheckDLL -->|Yes| LoadUser["loadUserDLL<br/>Assembly.LoadFile"]
        CheckDLL -->|No| Skip["Skip Custom Loading"]
        
        LoadUser --> FilterUser["filterIActionType<br/>Find IAction implementations"]
        Skip --> FilterBuiltin["filterIActionType<br/>Load Built-in Actions"]
        
        FilterUser --> AccumUser["accumulateActions<br/>Build Map"]
        FilterBuiltin --> AccumBuiltin["accumulateActions<br/>Build Map"]
        
        AccumUser --> Merge["retrieveActionMap<br/>Merge Custom + Built-in"]
        AccumBuiltin --> Merge
        
        Merge --> AddHelp["Add HelpAction"]
        AddHelp --> ActionMap["Map<string, IAction>"]
    end
    
    ActionMap --> Parse["parseActions<br/>Command Execution"]
```

**Diagram: Action Discovery and Registration**

The system discovers actions through reflection, scanning assemblies for public types implementing `IAction`. Users can extend the tool by providing custom DLLs via the `-d` flag. The `accumulateActions` function validates unique action IDs to prevent collisions.

**Sources:** [src/RearEnd/Transformer/Program.fs:59-90](), [src/RearEnd/Transformer/Program.fs:173-189]()

## Built-in Actions

### Binary Loading and Manipulation

#### LoadAction

Loads binary data from files, directories, or hexstrings into the pipeline.

**Syntax:**
- `load <str>` - Load with default Intel ISA
- `load <str> <isa>` - Load with specified ISA
- `load <str> <isa> raw` - Load without parsing file format

**Behavior:**
- If `<str>` is a file path: loads single binary
- If `<str>` is a directory: loads all files in directory (bulk operation)
- If `<str>` is a hexstring: creates raw binary from hex bytes

**Implementation:** Creates `BinHandle` wrapped in lazy evaluation, allowing efficient deferred initialization.

**Sources:** [src/RearEnd/Transformer/LoadAction.fs:32-76]()

#### SliceAction

Extracts portions of binary data based on address ranges or section names.

**Syntax:**
- `slice <a1> <a2>` - Extract bytes from address `a1` to `a2` (inclusive)
- `slice <a1> +<n>` - Extract `n` bytes starting at address `a1`
- `slice <section_name>` - Extract specific section (not yet implemented)

**Implementation:** Uses `BinFile.Slice` to extract a byte span, then creates a new `BinHandle` with the sliced bytes. The annotation tracks the source binary.

**Sources:** [src/RearEnd/Transformer/SliceAction.fs:31-84]()

### Disassembly and Analysis

#### DisasmAction

Performs linear disassembly of binary data.

**Syntax:** `disasm`

**Output:** Array of `Instruction` objects, each containing either:
- `ValidInstruction(IInstruction, byte[])` - Successfully parsed instruction with bytes
- `BadInstruction(Addr, byte[])` - Failed parse with address and bad byte

**Implementation:** Uses `LiftingUnit.TryParseInstruction` with `BinFilePointer` to traverse the binary sequentially. On parse errors, advances by one byte and marks as bad instruction.

**Sources:** [src/RearEnd/Transformer/DisasmAction.fs:32-69]()

### Binary Similarity Detection

The Transformer provides a complete pipeline for binary similarity analysis through fingerprinting and clustering.

```mermaid
graph LR
    subgraph "Similarity Detection Pipeline"
        Binary1["Binary"] --> Winnow1["WinnowingAction<br/>n-gram + winnowing"]
        Binary2["Binary"] --> Winnow2["WinnowingAction<br/>n-gram + winnowing"]
        
        Winnow1 --> FP1["Fingerprint<br/>{Patterns: [(hash,pos)]}"]
        Winnow2 --> FP2["Fingerprint<br/>{Patterns: [(hash,pos)]}"]
        
        FP1 --> Jaccard["JaccardAction<br/>Set intersection/union"]
        FP2 --> Jaccard
        
        Jaccard --> Similarity["Similarity Score<br/>float (0.0-1.0)"]
        
        FP1 --> Detect["DetectAction<br/>Search filesystem"]
        FP2 --> Detect
        
        Detect --> Matches["Match Scores<br/>per file"]
        
        FP1 --> DBSCAN["DbscanAction<br/>Density clustering"]
        FP2 --> DBSCAN
        
        DBSCAN --> Clusters["ClusterResult<br/>{Clusters: string[][]}"]
    end
```

**Diagram: Binary Similarity Detection Pipeline**

**Sources:** [src/RearEnd/Transformer/WinnowingAction.fs:30-83](), [src/RearEnd/Transformer/JaccardAction.fs:28-48](), [src/RearEnd/Transformer/DetectAction.fs:32-79](), [src/RearEnd/Transformer/DbscanAction.fs:48-122]()

#### WinnowingAction

Generates fingerprints using the winnowing algorithm for robust document fingerprinting.

**Syntax:**
- `winnowing` - Default parameters (n=4, window=4)
- `winnowing <n>` - Custom n-gram size
- `winnowing <n> <w>` - Custom n-gram and window size

**Algorithm:**
1. Build n-grams: Slide n-byte window over binary, compute XxHash32 for each position
2. Apply winnowing: For each window of size w, select minimum hash (with position tiebreaker)
3. Store selected (hash, position) pairs as fingerprint

The winnowing algorithm guarantees: if two documents share a substring of length at least `n + w - 1`, they will share at least one fingerprint pattern.

**Sources:** [src/RearEnd/Transformer/WinnowingAction.fs:30-83](), [src/RearEnd/Transformer/Utils.fs:51-56]()

#### JaccardAction

Computes Jaccard similarity coefficient between two fingerprints.

**Syntax:** `jaccard`

**Formula:** `|FP1 ∩ FP2| / |FP1 ∪ FP2|`

Takes exactly two `Fingerprint` objects as input, extracts the hash values (ignoring positions), and computes the Jaccard index as the ratio of set intersection to set union.

**Sources:** [src/RearEnd/Transformer/JaccardAction.fs:28-48]()

#### DetectAction

Searches filesystem for files matching a given fingerprint.

**Syntax:** `detect <path>`

**Behavior:**
- If `<path>` is a file: analyzes single file, returns match rate
- If `<path>` is a directory: analyzes all files, returns sorted results

**Match Calculation:** For each file, generates n-grams (using same n as fingerprint), counts how many fingerprint patterns appear in the file, returns `matchCount / totalPatterns`.

**Sources:** [src/RearEnd/Transformer/DetectAction.fs:32-79]()

#### DbscanAction

Clusters fingerprints using Density-Based Spatial Clustering (DBSCAN).

**Syntax:**
- `dbscan` - Default parameters (eps=0.2, minPts=3)
- `dbscan <eps>` - Custom epsilon
- `dbscan <eps> <minPts>` - Custom epsilon and minimum points

**Algorithm:**
1. Build distance cache: Precompute pairwise distances using overlap coefficient: `1 - (|FP1 ∩ FP2| / min(|FP1|, |FP2|))`
2. For each unvisited point: Find neighbors within epsilon distance
3. If sufficient neighbors (≥ minPts): Expand cluster by recursively adding neighbors
4. Otherwise: Mark as noise

**Output:** `ClusterResult` with array of clusters, each containing annotation strings of clustered fingerprints.

**Sources:** [src/RearEnd/Transformer/DbscanAction.fs:48-122]()

### Output Actions

#### PrintAction

Automatically invoked at the end of pipelines (unless output is empty) to display results.

**Supported Types:**
- `ObjCollection` - Prints each element with index
- `ClusterResult` - Prints clusters with elements
- Arrays - Recursively prints each element
- `OutString` - Uses Terminal.Out for colored output
- Default - Uses `ToString()`

**Sources:** [src/RearEnd/Transformer/PrintAction.fs:31-72]()

#### WriteAction

Writes results to files.

**Syntax:**
- `write <file>` - Write all results to numbered files (`<file>.0`, `<file>.1`, etc.)
- `write <file1> <file2> ...` - Write each result to corresponding file

**Supported Types:**
- `Binary` - Writes raw bytes using `File.WriteAllBytes`
- `OutString` - Writes text representation
- Default - Writes `ToString()` output

**Sources:** [src/RearEnd/Transformer/WriteAction.fs:31-62]()

## Command-Line Interface

### Usage Syntax

```
b2r2 transformer [-d <dll>] [action] [args] (-- [action] [args] ...)
```

### Command Structure

| Element | Purpose | Example |
|---------|---------|---------|
| `-d <dll>` | Load custom actions from DLL | `-d MyActions.dll` |
| `[action]` | Action identifier | `load`, `slice`, `disasm` |
| `[args]` | Action-specific arguments | `file.bin`, `0x1000 0x2000` |
| `--` | Parallel execution separator | `load f1 -- load f2` |
| `,` | Command separator within group | `load f1, load f2` |

### Example Pipelines

**Binary Similarity Detection:**
```bash
# Generate fingerprints for all files in a directory
b2r2 transformer load /path/to/binaries -- winnowing 4 4

# Compare two binaries
b2r2 transformer load bin1 -- load bin2 -- winnowing -- jaccard

# Cluster similar binaries
b2r2 transformer load /path/to/binaries -- winnowing -- dbscan 0.2 3

# Detect fingerprint in filesystem
b2r2 transformer load target.bin -- winnowing -- detect /search/path
```

**Binary Slicing and Analysis:**
```bash
# Extract and disassemble a code section
b2r2 transformer load binary.exe -- slice 0x1000 0x2000 -- disasm

# Bulk disassembly with specific ISA
b2r2 transformer load shellcode.bin arm64 raw -- disasm
```

**Sources:** [src/RearEnd/Transformer/Program.fs:32-42]()

## Error Handling

The pipeline implements structured error handling with specific exceptions:

| Exception | Cause | Action |
|-----------|-------|--------|
| `InvalidCastException` | Type mismatch between actions | Reports action and exits |
| `NullReferenceException` | Action requires input but none provided | Reports missing predecessor |
| `ArgumentException` | Invalid action arguments | Reports error message |
| Generic exceptions | Other action failures | Reports action and exception |

The `runCommand` function catches these exceptions and provides diagnostic output before terminating with exit code 1.

**Sources:** [src/RearEnd/Transformer/Program.fs:138-152]()

## Extensibility

### Creating Custom Actions

Users can extend the Transformer by implementing `IAction` in a separate assembly:

```fsharp
type CustomAction() =
  interface IAction with
    member _.ActionID = "myaction"
    member _.Signature = "InputType -> OutputType"
    member _.Description = "Description of what this action does"
    member _.Transform(args, collection) =
      // Process collection.Values
      // Return new ObjCollection
```

**Requirements:**
1. Type must be `public`
2. Must implement `IAction` interface
3. `ActionID` must be unique (lowercase recommended)
4. `Transform` must return `ObjCollection`

**Loading Custom Actions:**
```bash
b2r2 transformer -d CustomActions.dll load input.bin -- myaction arg1 arg2
```

The system uses reflection to discover and register custom actions, validating unique IDs and merging with built-in actions.

**Sources:** [src/RearEnd/Transformer/Program.fs:74-90]()

### HelpAction

The built-in `help` action displays all available actions with their signatures and descriptions:

```bash
b2r2 transformer help
```

This dynamically generates documentation from the action map, making it self-documenting as actions are added.

**Sources:** [src/RearEnd/Transformer/Program.fs:44-57]()

---

# Page: REPL

# REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.b2r2-ci.json](.b2r2-ci.json)
- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/MiddleEnd/ConcEval/B2R2.MiddleEnd.ConcEval.fsproj](src/MiddleEnd/ConcEval/B2R2.MiddleEnd.ConcEval.fsproj)
- [src/MiddleEnd/ConcEval/ConcEvalValue.fs](src/MiddleEnd/ConcEval/ConcEvalValue.fs)
- [src/MiddleEnd/ConcEval/EvalState.fs](src/MiddleEnd/ConcEval/EvalState.fs)
- [src/MiddleEnd/ConcEval/EvalUtils.fs](src/MiddleEnd/ConcEval/EvalUtils.fs)
- [src/MiddleEnd/ConcEval/Evaluator.fs](src/MiddleEnd/ConcEval/Evaluator.fs)
- [src/MiddleEnd/ConcEval/IMemory.fs](src/MiddleEnd/ConcEval/IMemory.fs)
- [src/MiddleEnd/ConcEval/Labels.fs](src/MiddleEnd/ConcEval/Labels.fs)
- [src/MiddleEnd/ConcEval/NonsharableMemory.fs](src/MiddleEnd/ConcEval/NonsharableMemory.fs)
- [src/MiddleEnd/ConcEval/SafeEvaluator.fs](src/MiddleEnd/ConcEval/SafeEvaluator.fs)
- [src/MiddleEnd/ConcEval/SharableMemory.fs](src/MiddleEnd/ConcEval/SharableMemory.fs)
- [src/MiddleEnd/ConcEval/Variables.fs](src/MiddleEnd/ConcEval/Variables.fs)
- [src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs](src/MiddleEnd/ControlFlowAnalysis/CFGEvaluator.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)
- [src/RearEnd/Repl/ReplState.fs](src/RearEnd/Repl/ReplState.fs)

</details>



## Purpose and Scope

The REPL (Read-Eval-Print Loop) is an interactive command-line tool for evaluating LowUIR statements and machine instructions. It provides a live environment where users can input either assembly-like machine code or LowUIR statements directly, execute them, and observe register state changes in real-time. The REPL maintains an evaluation context that persists across inputs, allowing incremental analysis and experimentation with instruction semantics.

For non-interactive assembly of LowUIR, see [Assembler](#5.5). For programmatic concrete evaluation without the interactive interface, see the ConcEval module documentation in [Concrete Evaluation](#4.7).

## System Architecture

The REPL sits in the Rear-End layer of B2R2 and integrates multiple subsystems to provide interactive analysis capabilities:

```mermaid
graph TB
    subgraph "User Interface Layer"
        Console["FsReadLine.Console<br/>Interactive prompt"]
        Commands["Command Parser<br/>show, switch-parser, exit"]
    end
    
    subgraph "REPL Core"
        ReplState["ReplState<br/>State management<br/>Register deltas"]
        ParserState["ParserState<br/>BinParser | LowUIRParser"]
        Display["Display<br/>printRegisters"]
    end
    
    subgraph "Parsing Layer"
        BinParser["IInstructionParsable<br/>Parse machine code"]
        LowUIRParser["LowUIR.Parser<br/>Parse LowUIR syntax"]
        Assembler["Assembler<br/>Lower to bytes"]
        Builder["TranslationBuilder<br/>Lift to LowUIR"]
    end
    
    subgraph "Evaluation Layer"
        EvalState["EvalState<br/>PC, Registers,<br/>Temporaries, Memory"]
        Evaluator["Evaluator.evalStmt<br/>Concrete execution"]
        Variables["Variables<br/>Register/Temp storage"]
        Memory["IMemory<br/>NonsharableMemory"]
    end
    
    Console --> Commands
    Commands --> ReplState
    ReplState --> ParserState
    
    ParserState --> |"BinParser mode"| BinParser
    ParserState --> |"LowUIRParser mode"| LowUIRParser
    
    BinParser --> Assembler
    Assembler --> Builder
    Builder --> |"Stmt[]"| ReplState
    
    LowUIRParser --> |"Stmt[]"| ReplState
    
    ReplState --> EvalState
    EvalState --> Evaluator
    Evaluator --> Variables
    Evaluator --> Memory
    
    ReplState --> Display
    
    style ReplState fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EvalState fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/RearEnd/Repl/Program.fs:1-97](), [src/RearEnd/Repl/ReplState.fs:1-138](), [src/MiddleEnd/ConcEval/EvalState.fs:1-234]()

## Parser Modes

The REPL operates in one of two parser modes, controlled by the `ParserState` discriminated union. Users can switch between modes using the `switch-parser` command.

```mermaid
graph LR
    subgraph "Parser Mode State Machine"
        BinMode["BinParser(Architecture)<br/>Accepts machine instructions"]
        LowUIRMode["LowUIRParser<br/>Accepts LowUIR statements"]
    end
    
    BinMode -->|"switch-parser command"| LowUIRMode
    LowUIRMode -->|"switch-parser command"| BinMode
    
    subgraph "BinParser Input Processing"
        MachineInput["Input: mov eax, 1"]
        AsmLower["Assembler.Lower<br/>String -> byte[]"]
        InsParser["IInstructionParsable.Parse<br/>byte[] -> Instruction"]
        InsTranslate["Instruction.Translate<br/>Instruction -> Stmt[]"]
    end
    
    MachineInput --> AsmLower
    AsmLower --> InsParser
    InsParser --> InsTranslate
    
    subgraph "LowUIRParser Input Processing"
        LowUIRInput["Input: RAX := 0x1:I64"]
        LowUIRParse["LowUIR.Parser.Parse<br/>String -> Stmt[]"]
    end
    
    LowUIRInput --> LowUIRParse
    
    BinMode -.-> MachineInput
    LowUIRMode -.-> LowUIRInput
```

**Sources:** [src/RearEnd/Repl/ReplState.fs:32-34](), [src/RearEnd/Repl/ReplState.fs:127-137](), [src/RearEnd/Repl/Program.fs:50-58]()

### BinParser Mode

In `BinParser` mode, the REPL accepts architecture-specific machine instructions (like assembly syntax). The input processing pipeline:

| Step | Component | Function | Output |
|------|-----------|----------|--------|
| 1 | `Assembler` | Converts instruction string to byte array | `byte[]` |
| 2 | `IInstructionParsable` | Parses bytes into `Instruction` object | `Instruction` |
| 3 | `TranslationBuilder` | Lifts instruction to LowUIR | `Stmt[]` |
| 4 | `ReplState` | Evaluates statements | Register deltas |

**Sources:** [src/RearEnd/Repl/Program.fs:38-48](), [src/RearEnd/Repl/Program.fs:56]()

### LowUIRParser Mode

In `LowUIRParser` mode, the REPL accepts LowUIR statements directly using the LowUIR syntax defined in [src/BinIR/LowUIR/Parser.fs:1-423](). This mode allows direct manipulation of the intermediate representation without going through architecture-specific lifting.

**Example inputs:**
```
RAX := 0x42:I64
[RSP + 0x8:I64] := RAX
if RAX = 0x0:I64 then jmp label1 else jmp label2
```

**Sources:** [src/RearEnd/Repl/Program.fs:52-54](), [src/RearEnd/Repl/ReplState.fs:33](), [src/BinIR/LowUIR/Parser.fs:35-40]()

## Evaluation System

The REPL uses the `Evaluator` module from the ConcEval subsystem to perform concrete execution of LowUIR statements. Each statement modifies the evaluation state, which persists across REPL inputs.

```mermaid
graph TB
    subgraph "Statement Evaluation Flow"
        StmtArray["Stmt[]<br/>Array of LowUIR statements"]
        PrepareEval["EvalState.PrepareInstrEval<br/>Reset flags, update labels"]
        EvalLoop["evalStmts recursive loop"]
        SingleStmt["Evaluator.evalStmt"]
        
        StmtArray --> PrepareEval
        PrepareEval --> EvalLoop
        EvalLoop --> SingleStmt
        SingleStmt --> |"NextStmt() or AbortInstr()"| EvalLoop
    end
    
    subgraph "Statement Types"
        ISMark["ISMark<br/>Instruction start"]
        IEMark["IEMark<br/>Instruction end<br/>Advances PC"]
        Put["Put<br/>Register/temp assignment"]
        Store["Store<br/>Memory write"]
        Jmp["Jmp/CJmp<br/>Control flow"]
        InterJmp["InterJmp/InterCJmp<br/>Inter-procedural jumps"]
        SideEffect["SideEffect<br/>Special operations"]
    end
    
    SingleStmt --> ISMark
    SingleStmt --> IEMark
    SingleStmt --> Put
    SingleStmt --> Store
    SingleStmt --> Jmp
    SingleStmt --> InterJmp
    SingleStmt --> SideEffect
    
    subgraph "Expression Evaluation"
        EvalExpr["Evaluator.evalExpr"]
        Num["Num - Immediate value"]
        Var["Var - Register read"]
        TempVar["TempVar - Temporary read"]
        BinOp["BinOp - Binary operations"]
        Load["Load - Memory read"]
        Cast["Cast - Type conversions"]
    end
    
    Put --> EvalExpr
    Store --> EvalExpr
    EvalExpr --> Num
    EvalExpr --> Var
    EvalExpr --> TempVar
    EvalExpr --> BinOp
    EvalExpr --> Load
    EvalExpr --> Cast
```

**Sources:** [src/RearEnd/Repl/ReplState.fs:56-77](), [src/MiddleEnd/ConcEval/Evaluator.fs:35-195]()

### Statement Evaluation Details

The `evalStmt` function handles different statement types:

| Statement Type | Handler | Side Effects |
|----------------|---------|--------------|
| `ISMark(len)` | Sets `CurrentInsLen`, increments statement index | Updates instruction length tracking |
| `IEMark(len)` | Advances PC by `len`, aborts instruction | Moves to next instruction |
| `LMark(label)` | Increments statement index | Label marking (for jumps) |
| `Put(lhs, rhs)` | Evaluates `rhs`, assigns to `lhs` | Updates register or temporary |
| `Store(endian, addr, val)` | Evaluates `addr` and `val`, writes to memory | Updates memory at computed address |
| `Jmp(target)` | Sets statement index to label position | Intra-instruction control flow |
| `CJmp(cond, t, f)` | Evaluates `cond`, jumps conditionally | Conditional intra-instruction jump |
| `InterJmp(target)` | Evaluates `target`, updates PC, aborts | Inter-instruction jump |
| `InterCJmp(c, t, f)` | Evaluates condition and targets | Conditional inter-instruction jump |
| `ExternalCall(args)` | Invokes external call handler | Triggers `ExternalCallEventHandler` |
| `SideEffect(eff)` | Invokes side effect handler | Triggers `SideEffectEventHandler` |

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:178-195]()

### Expression Evaluation

The `evalExpr` function recursively evaluates expressions to `BitVector` values:

```mermaid
graph TD
    Expr["Expression"]
    
    Expr --> Num["Num(n)<br/>Return immediate value"]
    Expr --> Var["Var(regID)<br/>Read from EvalState.Registers"]
    Expr --> PCVar["PCVar<br/>Return current PC as BitVector"]
    Expr --> TempVar["TempVar(n)<br/>Read from EvalState.Temporaries"]
    Expr --> UnOp["UnOp(op, e)<br/>NEG, NOT, FSQRT, etc."]
    Expr --> BinOp["BinOp(op, e1, e2)<br/>ADD, SUB, MUL, AND, etc."]
    Expr --> RelOp["RelOp(op, e1, e2)<br/>EQ, GT, LT, etc."]
    Expr --> Load["Load(endian, typ, addr)<br/>Read from EvalState.Memory"]
    Expr --> Ite["Ite(cond, e1, e2)<br/>Conditional expression"]
    Expr --> Cast["Cast(kind, typ, e)<br/>SignExt, ZeroExt, etc."]
    Expr --> Extract["Extract(e, typ, pos)<br/>Bit extraction"]
    Expr --> Undefined["Undefined<br/>Raises UndefExpException"]
    
    UnOp --> RecursiveEval["Recursively evaluate<br/>sub-expressions"]
    BinOp --> RecursiveEval
    RelOp --> RecursiveEval
    Load --> RecursiveEval
    Ite --> RecursiveEval
    Cast --> RecursiveEval
    Extract --> RecursiveEval
    
    RecursiveEval --> BitVectorOps["BitVector operations<br/>Add, Sub, And, Shl, etc."]
```

**Sources:** [src/MiddleEnd/ConcEval/Evaluator.fs:35-73](), [src/MiddleEnd/ConcEval/Evaluator.fs:74-131]()

## State Management

The REPL maintains state through `ReplState`, which wraps an `EvalState` and tracks register changes for display purposes.

```mermaid
graph TB
    subgraph "ReplState Components"
        ReplState["ReplState<br/>High-level state manager"]
        ParserStateField["parser: ParserState<br/>Current parser mode"]
        PrevReg["prevReg: (RegisterID * BitVector)[]<br/>Previous register state"]
        PrevTmp["prevTmp: (int * BitVector)[]<br/>Previous temporary state"]
        GeneralRegs["generalRegs: Set&lt;RegisterID&gt;<br/>Filtered register set"]
    end
    
    subgraph "EvalState Components"
        EvalStateObj["EvalState<br/>Concrete evaluator state"]
        PC["pc: uint64<br/>Program counter"]
        StmtIdx["stmtIdx: int<br/>Statement index"]
        Registers["Registers: Variables<br/>Named register values"]
        Temporaries["Temporaries: Variables<br/>Temporary variable values"]
        Memory["Memory: IMemory<br/>Memory contents"]
        Labels["Labels<br/>Statement label positions"]
        IsInstrTerm["IsInstrTerminated: bool<br/>Early exit flag"]
    end
    
    ReplState --> EvalStateObj
    ReplState --> ParserStateField
    ReplState --> PrevReg
    ReplState --> PrevTmp
    ReplState --> GeneralRegs
    
    EvalStateObj --> PC
    EvalStateObj --> StmtIdx
    EvalStateObj --> Registers
    EvalStateObj --> Temporaries
    EvalStateObj --> Memory
    EvalStateObj --> Labels
    EvalStateObj --> IsInstrTerm
    
    subgraph "Variables Implementation"
        VarsDict["Dictionary&lt;int, BitVector&gt;<br/>Key-value storage"]
        VarsMethods["Get(k)<br/>Set(k, v)<br/>TryGet(k)<br/>Unset(k)"]
    end
    
    Registers --> VarsDict
    Temporaries --> VarsDict
    VarsDict --> VarsMethods
```

**Sources:** [src/RearEnd/Repl/ReplState.fs:36-55](), [src/MiddleEnd/ConcEval/EvalState.fs:34-112](), [src/MiddleEnd/ConcEval/Variables.fs:31-56]()

### ReplState Initialization

The `ReplState` constructor performs the following initialization:

1. Creates a fresh `EvalState` instance
2. Sets up side effect handler (prints unhandled side effects and terminates instruction)
3. Initializes all registers to zero using `IRegisterFactory.GetAllRegVars()`
4. Stores the initial register state in `prevReg`
5. Identifies general-purpose registers for optional filtering
6. Sets the initial parser mode to `BinParser(isa.Arch)`

**Sources:** [src/RearEnd/Repl/ReplState.fs:36-55]()

### Delta Computation

The `Update` method evaluates statements and computes register deltas:

```mermaid
graph LR
    Input["Stmt[]"]
    EvaluateStmts["EvaluateStmts<br/>Call evalStmts recursively"]
    CaptureState["Capture current state<br/>currReg, currTmp"]
    ComputeDelta["ComputeDelta<br/>Compare prev vs curr"]
    UpdatePrev["Update prevReg, prevTmp"]
    ReturnDelta["Return changed registers"]
    
    Input --> EvaluateStmts
    EvaluateStmts --> CaptureState
    CaptureState --> ComputeDelta
    ComputeDelta --> UpdatePrev
    UpdatePrev --> ReturnDelta
```

The `ComputeDelta` method uses `Array.fold2` to identify which registers or temporaries changed by comparing tuples element-wise. Changed register IDs are accumulated into a list.

**Sources:** [src/RearEnd/Repl/ReplState.fs:79-99]()

## Interactive Loop

The REPL's main execution loop is implemented in the `run` function, which uses `FsReadLine.Console` for readline-like functionality.

```mermaid
graph TD
    Start["run function<br/>Entry point"]
    ReadInput["console.ReadLine()<br/>Read user input"]
    ParseCommand["ReplCommand.fromString<br/>Parse command"]
    
    ReadInput --> ParseCommand
    
    ParseCommand --> Quit["Quit command<br/>Exit REPL"]
    ParseCommand --> NoInput["NoInput<br/>Empty line - recurse"]
    ParseCommand --> SwitchParser["SwitchParser command<br/>Toggle parser mode"]
    ParseCommand --> Show["Show command<br/>Display registers"]
    ParseCommand --> StmtInput["StmtInput(input)<br/>Process statement"]
    
    Quit --> Exit["Print 'Bye!' and exit"]
    
    NoInput --> Recurse1["Recurse to run"]
    
    SwitchParser --> SwitchMode["state.SwitchParser()"]
    SwitchMode --> UpdatePrompt["Update console prompt"]
    UpdatePrompt --> Recurse2["Recurse to run"]
    
    Show --> PrintRegs["Display.printRegisters"]
    PrintRegs --> Recurse3["Recurse to run"]
    
    StmtInput --> Assemble["assemble()<br/>Parse input to Stmt[]"]
    Assemble --> CheckResult{Result?}
    CheckResult --> |Error| PrintError["Print error message"]
    CheckResult --> |Ok| UpdateState["state.Update(stmts)"]
    
    PrintError --> Recurse4["Recurse to run"]
    UpdateState --> PrintDelta["Display.printRegisters<br/>with delta"]
    PrintDelta --> Recurse5["Recurse to run"]
```

**Sources:** [src/RearEnd/Repl/Program.fs:59-79]()

### Command Processing

The REPL recognizes the following commands:

| Command | Syntax | Action | Implementation |
|---------|--------|--------|----------------|
| Quit | `exit`, `quit`, or Ctrl+D | Exits the REPL | Returns from `run` function |
| No Input | Empty line | Prompts again | Tail-recursive call to `run` |
| Switch Parser | `switch-parser` | Toggles between BinParser and LowUIRParser | Calls `ReplState.SwitchParser()` |
| Show | `show` | Displays all register values | Calls `Display.printRegisters` with empty delta |
| Statement Input | Any other input | Parses and evaluates as statement | Calls `assemble` → `state.Update` → `Display.printRegisters` |

**Sources:** [src/RearEnd/Repl/Program.fs:59-79](), [src/RearEnd/Repl/ReplState.fs:127-137]()

### Console Prompt

The console prompt reflects the current parser mode:

- **BinParser mode**: `"<Architecture> > "` (e.g., `"Intel> "`, `"ARMv7> "`)
- **LowUIRParser mode**: `"LowUIR> "`

This is computed by the `ConsolePrompt` property, which pattern matches on the current `ParserState`.

**Sources:** [src/RearEnd/Repl/ReplState.fs:134-137]()

## Register Display System

The REPL provides visual feedback by displaying register changes after each statement evaluation. The display system highlights changed registers to help users track state modifications.

```mermaid
graph TB
    subgraph "Display Components"
        Delta["Register delta list<br/>RegisterID list"]
        GetAllRegValString["GetAllRegValString<br/>Format register display"]
        GetAllTempValString["GetAllTempValString<br/>Format temporary display"]
        Filter["Filter general regs<br/>Optional filtering"]
    end
    
    Delta --> GetAllRegValString
    Delta --> GetAllTempValString
    
    GetAllRegValString --> Filter
    
    subgraph "Formatting Logic"
        PrevState["prevReg / prevTmp<br/>Previous state arrays"]
        DeltaSet["Convert delta to Set<br/>For quick lookup"]
        MapRegisters["Map each register<br/>(id, value) tuples"]
        FormatString["Format: name: value<br/>Mark if changed"]
    end
    
    PrevState --> MapRegisters
    DeltaSet --> FormatString
    MapRegisters --> FormatString
    
    subgraph "Filter Behavior"
        DoFiltering{doFiltering?}
        ShowAll["Show all registers"]
        ShowGeneral["Show only general-purpose regs"]
    end
    
    Filter --> DoFiltering
    DoFiltering --> |true| ShowGeneral
    DoFiltering --> |false| ShowAll
```

**Sources:** [src/RearEnd/Repl/ReplState.fs:101-125]()

### Register Value Formatting

The `GetAllRegValString` method produces tuples of `(string * bool)` where:
- The string contains the formatted register name and value (e.g., `"RAX: 0x42"`)
- The boolean indicates whether the register changed (for highlighting)

The method:
1. Converts the delta list to a `Set<RegisterID>` for O(1) lookup
2. Filters registers based on the `doFiltering` flag
3. Maps each register to a formatted string using `regFactory.GetRegisterName` and `BitVector.ToString()`
4. Marks each entry with whether it's in the delta set

**Sources:** [src/RearEnd/Repl/ReplState.fs:107-115]()

### Temporary Variable Display

Similarly, `GetAllTempValString` formats temporary variables with the pattern `"T_<n>: <value>"`. Temporary variables are typically not filtered since they are compiler-generated and less numerous than architectural registers.

**Sources:** [src/RearEnd/Repl/ReplState.fs:118-125]()

### Filtering Behavior

The `doFiltering` parameter (passed to the `ReplState` constructor) controls whether to show all registers or only general-purpose registers. When filtering is enabled, the display excludes special-purpose registers like flags, segment registers, and control registers, focusing on the main data registers (e.g., RAX, RBX, R0-R15).

The filter uses `IRegisterFactory.GetGeneralRegVars()` to identify general-purpose registers at initialization time.

**Sources:** [src/RearEnd/Repl/ReplState.fs:36-37](), [src/RearEnd/Repl/ReplState.fs:51-54](), [src/RearEnd/Repl/ReplState.fs:101-105]()

## Entry Point and Initialization

The REPL tool's entry point initializes all necessary components:

```mermaid
graph TD
    Main["main function<br/>Entry point"]
    ParseOpts["CmdOpts.parseAndRun<br/>Parse command-line options"]
    RunRepl["runRepl function<br/>Initialize and start REPL"]
    
    Main --> ParseOpts
    ParseOpts --> RunRepl
    
    subgraph "Initialization Steps"
        CreateBinHandle["BinHandle(opts.ISA)<br/>Binary interface"]
        CreateReplState["ReplState(isa, regFactory, !verbose)<br/>State manager"]
        CreateAsm["Assembler(isa, 0UL)<br/>Machine code assembler"]
        CreateBuilder["CreateBuilder(isa, regFactory)<br/>TranslationBuilder"]
        CreateBinParser["CreateParser(reader, isa)<br/>IInstructionParsable"]
        CreateUIRParser["LowUIR.Parser(isa, regFactory, regFactory)<br/>LowUIR parser"]
    end
    
    RunRepl --> CreateBinHandle
    CreateBinHandle --> CreateReplState
    CreateReplState --> CreateAsm
    CreateAsm --> CreateBuilder
    CreateBuilder --> CreateBinParser
    CreateBinParser --> CreateUIRParser
    
    subgraph "Start REPL Loop"
        PrintWelcome["Print welcome message"]
        SetPrompt["Set initial console prompt"]
        StartLoop["Call run function<br/>Enter main loop"]
    end
    
    CreateUIRParser --> PrintWelcome
    PrintWelcome --> SetPrompt
    SetPrompt --> StartLoop
```

**Sources:** [src/RearEnd/Repl/Program.fs:81-96]()

### Command-Line Options

The REPL accepts the following command-line options (defined in `ReplOpts`):

| Option | Type | Purpose | Default |
|--------|------|---------|---------|
| `ISA` | `ISA` | Target instruction set architecture | `ISA(Architecture.Intel)` |
| `Verbose` | `bool` | Show all registers (not just general-purpose) | `false` |
| `ShowTemp` | `bool` | Display temporary variables | `false` |

These options control the initial behavior of the REPL, though the parser mode can be changed interactively via the `switch-parser` command.

**Sources:** [src/RearEnd/Repl/Program.fs:81-96]()

---

# Page: Assembler

# Assembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)

</details>



## Purpose and Scope

The Assembler is a command-line tool in B2R2's Rear-End layer that provides two distinct assembly capabilities: (1) parsing and assembling machine code instructions in **General Mode**, and (2) parsing and validating LowUIR intermediate representation statements in **LowUIR Mode**. The tool supports both interactive console operation and batch processing of files.

For interactive evaluation of LowUIR statements with concrete execution, see the [REPL](#5.4). For disassembly (the reverse operation), see [BinDump](#5.2).

**Sources:** [src/RearEnd/Assembler/Program.fs:1-114]()

---

## Tool Architecture

The Assembler tool is structured around mode selection, parser configuration, and output formatting. The main entry point orchestrates between interactive console input and file-based batch processing.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main<br/>(Program.fs)"]
        CmdOpts["CmdOpts.parseAndRun"]
        asmMain["asmMain"]
    end
    
    subgraph "Configuration"
        AssemblerOpts["AssemblerOpts<br/>Mode, BaseAddress"]
        GeneralMode["GeneralMode(ISA)"]
        LowUIRMode["LowUIRMode(ISA)"]
    end
    
    subgraph "Processing Modes"
        asmFromStdin["asmFromStdin<br/>(Interactive)"]
        asmFromFiles["asmFromFiles<br/>(Batch)"]
        FsReadLineConsole["FsReadLine.Console"]
    end
    
    subgraph "Printer Selection"
        getAssemblyPrinter["getAssemblyPrinter"]
        GeneralPrinter["General Mode Printer<br/>Assembler.Lower → bytes"]
        LowUIRPrinter["LowUIR Mode Printer<br/>Parser.Parse → stmts"]
    end
    
    Main --> CmdOpts
    CmdOpts --> asmMain
    asmMain --> AssemblerOpts
    AssemblerOpts --> GeneralMode
    AssemblerOpts --> LowUIRMode
    
    asmMain --> getAssemblyPrinter
    getAssemblyPrinter --> GeneralPrinter
    getAssemblyPrinter --> LowUIRPrinter
    
    asmMain --> asmFromStdin
    asmMain --> asmFromFiles
    asmFromStdin --> FsReadLineConsole
```

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `asmMain` | [src/RearEnd/Assembler/Program.fs:102-108]() | Entry point that selects interactive or batch mode |
| `getAssemblyPrinter` | [src/RearEnd/Assembler/Program.fs:47-65]() | Returns a printer function based on selected mode |
| `AssemblerOpts` | Configuration type | Stores mode (General/LowUIR), ISA, base address |
| `asmFromStdin` | [src/RearEnd/Assembler/Program.fs:67-83]() | Interactive console loop with multi-line support |
| `asmFromFiles` | [src/RearEnd/Assembler/Program.fs:98-100]() | Batch processing of input files |

**Sources:** [src/RearEnd/Assembler/Program.fs:47-108]()

---

## Assembly Modes

The Assembler supports two distinct modes of operation, each with different input syntax, processing pipelines, and output formats.

### General Mode

General Mode assembles machine instructions into byte arrays using architecture-specific assemblers. The tool creates a `BinHandle` and `Assembler` instance for the target ISA.

```mermaid
graph LR
    Input["Machine Code String<br/>'mov eax, 0x1'"]
    
    subgraph "General Mode Pipeline"
        AsmLower["Assembler.Lower"]
        ByteArray["byte[] list"]
        IParser["IInstructionParsable<br/>(for verification)"]
        Print["printIns<br/>Format: addr + bytes + disasm"]
    end
    
    Input --> AsmLower
    AsmLower --> ByteArray
    ByteArray --> IParser
    IParser --> Print
```

**Implementation Details:**

- **Assembler Creation:** [src/RearEnd/Assembler/Program.fs:53]() - `Assembler(isa, baseAddr)`
- **Lowering:** [src/RearEnd/Assembler/Program.fs:55]() - `asm.Lower str` produces `Result<byte[] list, string>`
- **Parser Creation:** [src/RearEnd/Assembler/Program.fs:52]() - `GroundWork.CreateParser(reader, isa)`
- **Output Format:** [src/RearEnd/Assembler/Program.fs:37-41]() - Displays address, hex bytes, and disassembly

**Output Example:**
```
00000000: 89C1                   mov ecx, eax
00000002: 83C001                 add eax, 0x1
```

**Sources:** [src/RearEnd/Assembler/Program.fs:47-58]()

### LowUIR Mode

LowUIR Mode parses and validates LowUIR intermediate representation statements without generating machine code. This mode is primarily used for testing, debugging, and understanding IR transformations.

```mermaid
graph LR
    Input["LowUIR String<br/>'RAX := 0x1:I64'"]
    
    subgraph "LowUIR Mode Pipeline"
        RegFactory["RegisterFactory"]
        Parser["LowUIR.Parser"]
        StmtArray["Stmt[]"]
        TypeCheck["Type Checking<br/>(built into parser)"]
        Pretty["PrettyPrinter.ToString"]
    end
    
    Input --> RegFactory
    RegFactory --> Parser
    Parser --> TypeCheck
    TypeCheck --> StmtArray
    StmtArray --> Pretty
```

**Implementation Details:**

- **Register Factory:** [src/RearEnd/Assembler/Program.fs:60]() - `GroundWork.CreateRegisterFactory isa`
- **Parser Creation:** [src/RearEnd/Assembler/Program.fs:61]() - `LowUIR.Parser(isa, regFactory, regFactory)`
- **Parsing:** [src/RearEnd/Assembler/Program.fs:63]() - `parser.Parse str` returns `Result<Stmt[], string>`
- **Pretty Printing:** [src/RearEnd/Assembler/Program.fs:65]() - Uses `PrettyPrinter.ToString`

**Sources:** [src/RearEnd/Assembler/Program.fs:59-65]()

---

## LowUIR Parser

The `LowUIR.Parser` class provides a complete parser for B2R2's LowUIR intermediate representation syntax, using the FParsec parser combinator library.

### Parser Architecture

```mermaid
graph TB
    subgraph "Parser Construction"
        ParserClass["Parser(isa, regNameAccessor,<br/>regVarAccessor)"]
        IRegisterNameAccessor["IRegisterNameAccessor<br/>GetAllRegisterNames()"]
        IRegisterVarAccessor["IRegisterVarAccessor<br/>GetRegVar()"]
    end
    
    subgraph "Expression Parsers"
        pExpr["pExpr<br/>(operator precedence)"]
        pPrimaryValue["pPrimaryValue"]
        pBitVector["pBitVector"]
        pVar["pVar (registers)"]
        pTempVar["pTempVar (T_n)"]
        pLoad["pLoad [addr]:type"]
        pCast["pCast cast:type(expr)"]
        pUnOp["pUnOp (unary ops)"]
    end
    
    subgraph "Statement Parsers"
        pStatement["pStatement"]
        pPut["pPut (assignment)"]
        pStore["pStore (memory write)"]
        pJmp["pJmp (unconditional)"]
        pCJmp["pCJmp (conditional)"]
        pInterJmp["pInterJmp"]
        pInterCJmp["pInterCJmp"]
        pExtCall["pExtCall"]
        pSideEffect["pSideEffect"]
        pISMark["pISMark"]
        pIEMark["pIEMark"]
        pLMark["pLMark (label)"]
    end
    
    subgraph "Type System"
        TypeCheck["TypeCheck.stmt"]
        UserState["RegType (user state)"]
    end
    
    ParserClass --> IRegisterNameAccessor
    ParserClass --> IRegisterVarAccessor
    
    pExpr --> pPrimaryValue
    pPrimaryValue --> pBitVector
    pPrimaryValue --> pVar
    pPrimaryValue --> pTempVar
    pPrimaryValue --> pLoad
    pPrimaryValue --> pCast
    pPrimaryValue --> pUnOp
    
    pStatement --> pPut
    pStatement --> pStore
    pStatement --> pJmp
    pStatement --> pCJmp
    pStatement --> pInterJmp
    pStatement --> pInterCJmp
    pStatement --> pExtCall
    pStatement --> pSideEffect
    pStatement --> pISMark
    pStatement --> pIEMark
    pStatement --> pLMark
    
    pStatement --> TypeCheck
    pExpr --> UserState
```

**Sources:** [src/BinIR/LowUIR/Parser.fs:38-402]()

### Syntax Elements

The parser supports a comprehensive syntax for LowUIR statements:

| Category | Syntax | Parser | Description |
|----------|--------|--------|-------------|
| **Literals** | `0x1:I64`, `42`, `0b1010` | `pBitVector` | Numbers with optional type annotation |
| **Registers** | `RAX`, `EAX`, `r0` | `pVar` | Architecture-specific register names |
| **Temporaries** | `T_0:I32`, `T_1:I64` | `pTempVar` | Temporary variables with type |
| **Assignment** | `RAX := expr` | `pPut` | Register/temporary assignment |
| **Memory Load** | `[addr]:I64` | `pLoad` | Memory read with type |
| **Memory Store** | `[addr] := expr` | `pStore` | Memory write |
| **Cast** | `sext:I64(expr)` | `pCast` | Type casting operations |
| **Extract** | `expr[7:0]` | `pExtract` | Bit extraction |
| **Binary Ops** | `+`, `-`, `*`, `/`, `<<`, `&` | `opp` (operator precedence) | Arithmetic and bitwise |
| **Relational** | `=`, `!=`, `>`, `<`, `>=`, `<=` | `opp` | Comparisons |
| **Conditional** | `cond ? t : f` | `TernaryOperator` | If-then-else expression |
| **Jump** | `jmp label` | `pJmp` | Unconditional jump |
| **Cond Jump** | `if c then jmp t else jmp f` | `pCJmp` | Conditional jump |
| **Indirect** | `ijmp expr` | `pInterJmp` | Indirect jump |
| **Side Effect** | `!! syscall`, `!! int 0x80` | `pSideEffect` | Special operations |
| **Labels** | `:label_name` | `pLMark` | Label definition |
| **Marks** | `(1) {`, `} // 1` | `pISMark`, `pIEMark` | Instruction boundaries |

**Sources:** [src/BinIR/LowUIR/Parser.fs:67-371]()

### Operator Precedence

The parser uses FParsec's `OperatorPrecedenceParser` to handle expression precedence correctly:

```mermaid
graph TB
    Level1["Level 1: Ternary<br/>? :"]
    Level2["Level 2: Relational<br/>=, !=, >, <, >=, <=<br/>=., !=., >., <., >=., <=."]
    Level3["Level 3: Additive<br/>+, -, +., -."]
    Level4["Level 4: Multiplicative<br/>*, /, /., ?/, %<br/><<, >>, ?>><br/>&, |, ^, ++"]
    Level5["Level 5: Application<br/>-| (right assoc)"]
    Primary["Primary: Literals,<br/>Variables, Unary, Cast,<br/>Load, Extract"]
    
    Level1 --> Level2
    Level2 --> Level3
    Level3 --> Level4
    Level4 --> Level5
    Level5 --> Primary
```

**Implementation:**

- **Infix Operators:** [src/BinIR/LowUIR/Parser.fs:205-244]() - Binary and relational operators
- **Ternary Operator:** [src/BinIR/LowUIR/Parser.fs:243-244]() - Conditional expression `? :`
- **Operator Precedence Parser:** [src/BinIR/LowUIR/Parser.fs:178-204]() - Configuration

**Sources:** [src/BinIR/LowUIR/Parser.fs:170-244]()

### Type Checking

The parser performs type checking on all statements after parsing to ensure type safety:

```mermaid
graph LR
    ParsedStmt["Parsed Statement"]
    TypeCheck["TypeCheck.stmt"]
    ValidStmt["Valid Stmt"]
    Error["Parse Error"]
    
    ParsedStmt --> TypeCheck
    TypeCheck -->|"Success"| ValidStmt
    TypeCheck -->|"Failure"| Error
```

**Implementation:**

- **Type Checking:** [src/BinIR/LowUIR/Parser.fs:355-357]() - `TypeCheck.stmt st`
- **Statement Parsing:** [src/BinIR/LowUIR/Parser.fs:359-371]() - All statements are type-checked
- **User State:** [src/BinIR/LowUIR/Parser.fs:264-266]() - Tracks expected types during parsing

**Sources:** [src/BinIR/LowUIR/Parser.fs:355-371]()

### Parse Method

The public `Parse` method processes multi-line input by separating lines and parsing each statement individually:

```mermaid
graph TB
    Input["Multi-line String"]
    SeparateLines["SeparateLines<br/>(split by newline)"]
    ParseLines["ParseLines<br/>(recursive)"]
    TryParseStmt["TryParseStmt<br/>(runParserOnString)"]
    Result["Result<Stmt[], string>"]
    
    Input --> SeparateLines
    SeparateLines --> ParseLines
    ParseLines --> TryParseStmt
    TryParseStmt --> ParseLines
    ParseLines --> Result
```

**Implementation:**

- **Public Interface:** [src/BinIR/LowUIR/Parser.fs:399-401]() - `Parse str`
- **Line Separation:** [src/BinIR/LowUIR/Parser.fs:376-379]() - `SeparateLines`
- **Line Parsing:** [src/BinIR/LowUIR/Parser.fs:389-397]() - `ParseLines` (recursive)
- **Statement Parsing:** [src/BinIR/LowUIR/Parser.fs:381-387]() - `TryParseStmt`

**Sources:** [src/BinIR/LowUIR/Parser.fs:376-401]()

---

## Interactive Mode

The Assembler provides an interactive console using the FsReadLine library for line editing and history.

### Console Features

```mermaid
graph TB
    subgraph "Console Interface"
        FsReadLine["FsReadLine.Console"]
        Prompt["Prompt Display<br/>'> ' or ' '"]
        ReadLine["ReadLine()<br/>User Input"]
        History["Command History"]
    end
    
    subgraph "Input Handling"
        InputParse["Parse Input"]
        MultiLine["Multi-line Support<br/>(';;' terminator)"]
        SingleLine["Single Statement"]
    end
    
    subgraph "Processing"
        Printer["Assembly Printer<br/>(mode-specific)"]
        Display["Output Display"]
    end
    
    FsReadLine --> Prompt
    FsReadLine --> ReadLine
    FsReadLine --> History
    
    ReadLine --> InputParse
    InputParse --> MultiLine
    InputParse --> SingleLine
    
    MultiLine --> Printer
    SingleLine --> Printer
    Printer --> Display
    Display --> FsReadLine
```

**Multi-line Input:**

Users can enter multi-line statements by omitting the `;;` terminator. The prompt changes from `>` to a space to indicate continuation mode:

```
> mov eax, 0x1
  mov ebx, 0x2;;
00000000: B801000000             mov eax, 0x1
00000005: BB02000000             mov ebx, 0x2
```

**Implementation:**

- **Console Creation:** [src/RearEnd/Assembler/Program.fs:105]() - `FsReadLine.Console(NormalPrompt, ["quit"])`
- **Interactive Loop:** [src/RearEnd/Assembler/Program.fs:67-83]() - `asmFromStdin`
- **Multi-line Detection:** [src/RearEnd/Assembler/Program.fs:76-82]() - Checks for `;;` terminator
- **Prompt Update:** [src/RearEnd/Assembler/Program.fs:77-82]() - Switches between `>` and space

**Exit Commands:** Type `q`, `quit`, or send EOF (Ctrl+D) to exit.

**Sources:** [src/RearEnd/Assembler/Program.fs:67-83](), [src/RearEnd/Assembler/Program.fs:105-107]()

---

## Command-Line Interface

### Usage

```bash
# Interactive mode (General)
b2r2 assembler --isa x86-64

# Interactive mode (LowUIR)
b2r2 assembler --isa x86-64 --lowuir

# File processing
b2r2 assembler --isa arm32 input.asm

# With base address
b2r2 assembler --isa x86-64 --addr 0x400000 input.asm
```

### Options

| Option | Type | Description |
|--------|------|-------------|
| `--isa` | String | Target ISA (e.g., `x86`, `x86-64`, `arm32`, `arm64`, `mips32`) |
| `--lowuir` | Flag | Enable LowUIR mode instead of General mode |
| `--addr` | Address | Base address for assembled code (default: 0x0) |
| Input Files | Paths | List of files to assemble (if none, enters interactive mode) |

**ISA Specifications:**

The `--isa` option accepts any ISA string defined in [src/Core/ISA.fs:157-234](). Common values include:

- **Intel:** `x86`, `x86-64`, `amd64`
- **ARM:** `armv7`, `aarch32`, `aarch64`, `armv8a64`
- **MIPS:** `mips32`, `mips32le`, `mips64`, `mips64le`
- **Other:** `riscv64`, `sparc64`, `ppc32`, `avr`, `evm`

**Sources:** [src/RearEnd/Assembler/Program.fs:102-113](), [src/Core/ISA.fs:157-234]()

---

## Integration with B2R2 Components

The Assembler integrates with several B2R2 subsystems to provide its functionality:

```mermaid
graph TB
    subgraph "Assembler Tool"
        AssemblerMain["Assembler Main"]
        ModeSel["Mode Selection"]
    end
    
    subgraph "B2R2.Assembly"
        AsmAPI["Assembler Class"]
        Lower["Lower Method"]
        BinLowerer["BinLowerer"]
    end
    
    subgraph "B2R2.BinIR"
        LowUIRParser["LowUIR.Parser"]
        StmtTypes["Stmt, Expr Types"]
        PrettyPrinter["PrettyPrinter"]
    end
    
    subgraph "B2R2.FrontEnd"
        BinHandle["BinHandle"]
        RegisterFactory["RegisterFactory"]
        GroundWork["GroundWork"]
        IInstructionParsable["IInstructionParsable"]
    end
    
    subgraph "B2R2.Core"
        ISA["ISA Type"]
        BitVector["BitVector"]
    end
    
    AssemblerMain --> ModeSel
    ModeSel -->|"General Mode"| AsmAPI
    ModeSel -->|"LowUIR Mode"| LowUIRParser
    
    AsmAPI --> Lower
    Lower --> BinLowerer
    
    LowUIRParser --> StmtTypes
    LowUIRParser --> RegisterFactory
    StmtTypes --> PrettyPrinter
    
    AsmAPI --> BinHandle
    BinHandle --> GroundWork
    GroundWork --> IInstructionParsable
    GroundWork --> RegisterFactory
    
    ISA --> BinHandle
    ISA --> LowUIRParser
    BitVector --> StmtTypes
```

**Component Dependencies:**

| Component | Purpose | Key Classes/Methods |
|-----------|---------|---------------------|
| **B2R2.Assembly.API** | Machine code assembly | `Assembler`, `Lower` |
| **B2R2.Assembly.BinLowerer** | IR to bytecode conversion | Architecture-specific lowerers |
| **B2R2.BinIR** | LowUIR parsing and types | `LowUIR.Parser`, `Stmt`, `Expr` |
| **B2R2.FrontEnd.API** | Binary handling | `BinHandle`, `GroundWork` |
| **B2R2.FrontEnd.BinLifter** | Instruction parsing | `IInstructionParsable` |
| **B2R2.FrontEnd.Registers** | Register management | `IRegisterVarAccessor`, `RegisterFactory` |
| **B2R2.Core** | Fundamental types | `ISA`, `BitVector` |

**Sources:** [B2R2.sln:101-113](), [src/RearEnd/Assembler/Program.fs:28-33]()

---

## Relationship to REPL

While both the Assembler and REPL tools support LowUIR, they serve different purposes:

| Feature | Assembler | REPL |
|---------|-----------|------|
| **Primary Purpose** | Parse and validate LowUIR/machine code | Execute LowUIR statements and track state |
| **Execution** | No execution (parsing only) | Concrete evaluation with register state |
| **State Management** | Stateless | Maintains `ReplState` with register values |
| **Output** | Pretty-printed statements or hex bytes | Register state changes (delta) |
| **Use Cases** | Testing IR syntax, generating bytecode | Interactive debugging, testing semantics |

**REPL's Use of Parser:**

The REPL uses the same `LowUIR.Parser` but additionally executes statements using the concrete evaluator:

```mermaid
graph LR
    Input["LowUIR Input"]
    
    subgraph "Assembler"
        AsmParse["Parse"]
        AsmPrint["Pretty Print"]
    end
    
    subgraph "REPL"
        ReplParse["Parse"]
        ReplEval["Concrete Eval"]
        ReplState["Register State Update"]
        ReplDisplay["Display Delta"]
    end
    
    Input --> AsmParse
    AsmParse --> AsmPrint
    
    Input --> ReplParse
    ReplParse --> ReplEval
    ReplEval --> ReplState
    ReplState --> ReplDisplay
```

**Sources:** [src/RearEnd/Repl/Program.fs:50-79](), [src/RearEnd/Assembler/Program.fs:59-65]()

---

## Testing

The Assembler's LowUIR parser is tested through the `B2R2.BinIR.Tests` project, which validates parsing correctness and type checking.

### Test Coverage

The parser tests verify:

1. **Register Assignment:** [src/BinIR.Tests/ParserTests.fs:51-54]() - `R := 0x1:I64`
2. **Instruction Marks:** [src/BinIR.Tests/ParserTests.fs:57-60]() - `} // 1`
3. **Temporary Variables:** [src/BinIR.Tests/ParserTests.fs:63-66]() - `T_2:I1 := 1`
4. **Expression Operations:** [src/BinIR.Tests/ParserTests.fs:69-75]() - `(0x1:I64 - 0x1:I64)`

### Test Fixtures

```mermaid
graph TB
    subgraph "Test Infrastructure"
        TestClass["ParserTests Class"]
        MockRegNameAccessor["IRegisterNameAccessor<br/>(mock)"]
        MockRegVarAccessor["IRegisterVarAccessor<br/>(mock)"]
    end
    
    subgraph "Parser Under Test"
        ParserInstance["Parser(ISA, mocks)"]
        ParseMethod["Parse Method"]
    end
    
    subgraph "Assertions"
        ExpectedStmt["Expected Stmt"]
        ActualStmt["Actual Stmt"]
        AreEqual["Assert.AreEqual"]
    end
    
    TestClass --> MockRegNameAccessor
    TestClass --> MockRegVarAccessor
    MockRegNameAccessor --> ParserInstance
    MockRegVarAccessor --> ParserInstance
    
    ParserInstance --> ParseMethod
    ParseMethod --> ActualStmt
    
    ActualStmt --> AreEqual
    ExpectedStmt --> AreEqual
```

**Mock Implementations:**

The tests use mock implementations of register accessors to provide a minimal testing environment:

- **Register Names:** [src/BinIR.Tests/ParserTests.fs:33-36]() - Returns single register `"R"`
- **Register Variables:** [src/BinIR.Tests/ParserTests.fs:38-44]() - Returns 64-bit variable

**Sources:** [src/BinIR.Tests/ParserTests.fs:32-76](), [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj:8-11]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/dotnet-tools.json](.config/dotnet-tools.json)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/Core/LEB128.fs](src/Core/LEB128.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)
- [src/RearEnd/Transformer/EditAction.fs](src/RearEnd/Transformer/EditAction.fs)

</details>



This section provides information for developers who want to build, test, or contribute to the B2R2 project. It covers the development environment setup, solution structure, contribution workflow, and quality assurance processes.

For detailed information about specific aspects of development:
- Build system and project dependencies: see [Build System](#6.1)
- Testing frameworks and test execution: see [Testing Infrastructure](#6.2)
- Continuous integration and deployment: see [CI/CD Pipeline](#6.3)

---

## Prerequisites and Setup

B2R2 requires the following development environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 9.0.x | Core development framework |
| F# | (included with SDK) | Primary implementation language |
| Git | Latest | Version control |

**Installation:**
```bash
# Clone the repository
git clone https://github.com/B2R2-org/B2R2.git
cd B2R2

# Restore dependencies
dotnet restore

# Restore .NET tools (FSLint, FSDocs)
dotnet tool restore
```

Sources: [.gitlab-ci.yml:6-11](), [.github/workflows/lint.yml:14-16](), [.config/dotnet-tools.json:1-20]()

---

## Solution Structure Overview

The B2R2 solution is organized into a three-tier architecture with supporting components:

```mermaid
graph TB
    subgraph "Core Foundation"
        Core["B2R2.Core<br/>ISA, BitVector, Endian, WordSize"]
        BinIR["B2R2.BinIR<br/>LowUIR & SSA AST"]
        Registers["B2R2.FrontEnd.Registers<br/>Register definitions"]
    end
    
    subgraph "FrontEnd Projects"
        API["B2R2.FrontEnd.API<br/>Unified interface"]
        BinFile["B2R2.FrontEnd.BinFile<br/>ELF, PE, Mach-O, WASM"]
        BinLifter["B2R2.FrontEnd.BinLifter<br/>Parsing & Lifting"]
        Intel["B2R2.FrontEnd.Intel"]
        ARM32["B2R2.FrontEnd.ARM32"]
        ARM64["B2R2.FrontEnd.ARM64"]
        MIPS["B2R2.FrontEnd.MIPS"]
        EVM["B2R2.FrontEnd.EVM"]
        Others["Other Architectures<br/>AVR, SPARC, RISCV, etc."]
    end
    
    subgraph "MiddleEnd Projects"
        MEAPI["B2R2.MiddleEnd.API"]
        BinGraph["B2R2.MiddleEnd.BinGraph"]
        CFA["B2R2.MiddleEnd.ControlFlowAnalysis"]
        CFG["B2R2.MiddleEnd.ControlFlowGraph"]
        DataFlow["B2R2.MiddleEnd.DataFlow"]
        SSA["B2R2.MiddleEnd.SSA"]
        ConcEval["B2R2.MiddleEnd.ConcEval"]
    end
    
    subgraph "RearEnd Projects"
        Assembler["B2R2.RearEnd.Assembler"]
        BinDump["B2R2.RearEnd.BinDump"]
        FileViewer["B2R2.RearEnd.FileViewer"]
        Repl["B2R2.RearEnd.Repl"]
        Transformer["B2R2.RearEnd.Transformer"]
        Utils["B2R2.RearEnd.Utils"]
    end
    
    subgraph "Assembly Projects"
        AsmAPI["B2R2.Assembly.API"]
        BinLowerer["B2R2.Assembly.BinLowerer"]
        AsmIntel["B2R2.Assembly.Intel"]
        AsmARM32["B2R2.Assembly.ARM32"]
        AsmMIPS["B2R2.Assembly.MIPS"]
    end
    
    subgraph "Test Projects"
        CoreTests["B2R2.Core.Tests"]
        BinIRTests["B2R2.BinIR.Tests"]
        FETests["FrontEnd *.Tests"]
        METests["MiddleEnd *.Tests"]
        AsmTests["Assembly *.Tests"]
    end
    
    Core --> BinIR
    Core --> Registers
    
    BinIR --> API
    Registers --> API
    API --> BinFile
    API --> BinLifter
    BinLifter --> Intel
    BinLifter --> ARM32
    BinLifter --> ARM64
    BinLifter --> MIPS
    BinLifter --> EVM
    BinLifter --> Others
    
    API --> MEAPI
    BinIR --> MEAPI
    MEAPI --> BinGraph
    MEAPI --> CFA
    MEAPI --> CFG
    MEAPI --> DataFlow
    MEAPI --> SSA
    BinIR --> ConcEval
    
    API --> Utils
    MEAPI --> Utils
    Utils --> Assembler
    Utils --> BinDump
    Utils --> FileViewer
    Utils --> Repl
    Utils --> Transformer
    
    Core --> BinLowerer
    BinLifter --> BinLowerer
    BinLowerer --> AsmAPI
    BinLowerer --> AsmIntel
    BinLowerer --> AsmARM32
    BinLowerer --> AsmMIPS
    AsmAPI --> Assembler
    
    Core -.-> CoreTests
    BinIR -.-> BinIRTests
    API -.-> FETests
    MEAPI -.-> METests
    AsmAPI -.-> AsmTests
```

**Project Count by Category:**

| Category | Project Count | Test Projects |
|----------|--------------|---------------|
| Core | 2 | 2 |
| FrontEnd | 22 | 10 |
| MiddleEnd | 7 | 2 |
| RearEnd | 10 | 1 |
| Assembly | 5 | 1 |

Sources: [B2R2.sln:1-1087]()

---

## Development Workflow

### Building the Project

```bash
# Debug build with tests
dotnet restore
dotnet build
dotnet test

# Release build with packaging
dotnet build -c Release
dotnet test -c Release
dotnet pack -p:PackageVersion=0.0.0-test -c Release -o ./build/
```

### Project File Structure

Each project follows the standard F# project structure:

```
B2R2.<Tier>.<Component>/
├── B2R2.<Tier>.<Component>.fsproj    # Project definition
├── *.fs                               # F# source files
└── README.md                          # Package documentation
```

Example from `B2R2.BinIR.fsproj`:

```xml
<PropertyGroup>
  <PackageLicenseFile>LICENSE.md</PackageLicenseFile>
  <PackageIcon>b2r2-240x240.png</PackageIcon>
  <Description>B2R2 intermediate representation library.</Description>
</PropertyGroup>

<ItemGroup>
  <Compile Include="Exceptions.fs" />
  <Compile Include="Label.fs" />
  <Compile Include="UnOpType.fs" />
  <!-- ... more source files ... -->
</ItemGroup>

<ItemGroup>
  <ProjectReference Include="..\Core\B2R2.Core.fsproj" />
</ItemGroup>
```

Sources: [src/BinIR/B2R2.BinIR.fsproj:1-48]()

---

## Code Quality and Linting

B2R2 uses **FSLint** for enforcing code quality standards across all F# source files.

```mermaid
graph LR
    subgraph "Local Development"
        Dev["Developer"]
        FSLintLocal["dotnet fslint src/"]
    end
    
    subgraph "CI: GitHub Actions"
        GHPush["git push"]
        GHCheckout["Checkout code"]
        GHSetup["Setup .NET 9.0"]
        GHClone["Clone FSLint"]
        GHBuild["Build FSLint"]
        GHLint["Run FSLint on src/"]
    end
    
    subgraph "CI: GitLab"
        GLPush["git push"]
        GLLint["Lint job<br/>FSLint validation"]
        GLDebug["Build-debug job<br/>dotnet test"]
        GLRelease["Build-release job<br/>dotnet pack"]
        GLExtra["Extra job<br/>CI-runner"]
    end
    
    Dev --> FSLintLocal
    Dev --> GHPush
    Dev --> GLPush
    
    GHPush --> GHCheckout
    GHCheckout --> GHSetup
    GHSetup --> GHClone
    GHClone --> GHBuild
    GHBuild --> GHLint
    
    GLPush --> GLLint
    GLPush --> GLDebug
    GLPush --> GLRelease
    GLLint --> GLExtra
    GLDebug --> GLExtra
    GLRelease --> GLExtra
```

**FSLint Configuration:**

The tool is registered in `.config/dotnet-tools.json`:

```json
{
  "version": 1,
  "isRoot": true,
  "tools": {
    "fsdocs-tool": {
      "version": "20.0.1",
      "commands": ["fsdocs"]
    },
    "b2r2.fslint": {
      "version": "0.1.0",
      "commands": ["fslint"]
    }
  }
}
```

**Running FSLint Locally:**

```bash
# Install tools
dotnet tool restore

# Run linting on entire src/ directory
dotnet fslint src/

# Or run the full CI lint process
git clone --depth 1 https://github.com/B2R2-org/FSLint.git
dotnet build FSLint
dotnet run --project FSLint/src/FSLint -- src/
```

Sources: [.config/dotnet-tools.json:1-20](), [.gitlab-ci.yml:5-13](), [.github/workflows/lint.yml:1-22]()

---

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Frontend (parsing/lifting), MiddleEnd (analysis), RearEnd (tools)
2. **ISA Abstraction**: Architecture-specific code isolated in FrontEnd projects
3. **Testability**: Each component has corresponding test projects
4. **Modularity**: Clear project boundaries with explicit dependencies

### Adding New Features

**For New Architecture Support:**

1. Create `B2R2.FrontEnd.<Arch>` project in `src/FrontEnd/`
2. Implement instruction parser and lifter
3. Create `B2R2.FrontEnd.<Arch>.Tests` for validation
4. Add architecture to `ISA` type in `src/Core/ISA.fs`
5. Update architecture active patterns

Example ISA definition structure:

```fsharp
type ISA(arch, endian, wordSize, flags) =
  member _.Arch with get(): Architecture = arch
  member _.Endian with get(): Endian = endian
  member _.WordSize with get(): WordSize = wordSize
  member _.Flags with get(): int = flags
  
  new(arch) =
    match arch with
    | Architecture.Intel -> ISA(arch, Endian.Little, WordSize.Bit64)
    | Architecture.ARMv7 -> ISA(arch, Endian.Little, WordSize.Bit32)
    // ... architecture defaults
```

Sources: [src/Core/ISA.fs:27-77]()

**For New Analysis Passes:**

1. Create module in `B2R2.MiddleEnd.DataFlow` or create new MiddleEnd project
2. Implement analysis using existing dataflow framework
3. Add tests in `B2R2.MiddleEnd.DataFlow.Tests` or create test project
4. Integrate with CFG recovery or other analysis components

**For New Tools:**

1. Create `B2R2.RearEnd.<Tool>` project in `src/RearEnd/`
2. Implement `Program.fs` with entry point
3. Use `B2R2.RearEnd.Utils` for common CLI patterns
4. Add command-line option parsing using `CmdOpts`

Example tool structure from Assembler:

```fsharp
module B2R2.RearEnd.Assembler.Program

let asmMain files opts =
  let printer = getAssemblyPrinter opts
  if List.isEmpty files then
    // Interactive mode
    let console = FsReadLine.Console(NormalPrompt, ["quit"])
    showBasicInfo opts
    asmFromStdin console printer ""
  else 
    // Batch mode
    asmFromFiles files printer

[<EntryPoint>]
let main args =
  let opts = AssemblerOpts.Default
  CmdOpts.parseAndRun asmMain "assembler" "" AssemblerOpts.Spec opts args
```

Sources: [src/RearEnd/Assembler/Program.fs:102-114](), [src/RearEnd/Repl/Program.fs:81-97]()

---

## Testing Strategy

### Test Organization

Tests follow a parallel structure to the main projects:

```mermaid
graph TB
    subgraph "Source Projects"
        CoreSrc["src/Core/"]
        BinIRSrc["src/BinIR/"]
        FESrc["src/FrontEnd/"]
        MESrc["src/MiddleEnd/"]
        AsmSrc["src/Assembly/"]
    end
    
    subgraph "Test Projects"
        CoreTest["src/Core.Tests/"]
        BinIRTest["src/BinIR.Tests/"]
        FETest["src/FrontEnd/*.Tests/"]
        METest["src/MiddleEnd/*.Tests/"]
        AsmTest["src/Assembly.Tests/"]
    end
    
    CoreSrc -.->|"validates"| CoreTest
    BinIRSrc -.->|"validates"| BinIRTest
    FESrc -.->|"validates"| FETest
    MESrc -.->|"validates"| METest
    AsmSrc -.->|"validates"| AsmTest
```

**Test Framework:**

All test projects use **MSTest**:

```xml
<ItemGroup>
  <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.14.1" />
  <PackageReference Include="MSTest" Version="3.10.2" />
</ItemGroup>
```

**Example Test Structure:**

From `BinIR.Tests/ParserTests.fs`:

```fsharp
[<TestClass>]
type ParserTests() =
  let regNameAccessor = { /* mock implementation */ }
  let regVarAccessor = { /* mock implementation */ }
  let p = Parser(ISA Architecture.Intel, regNameAccessor, regVarAccessor)

  [<TestMethod>]
  member _.``[LowUIRParser] Test Register Assignment``() =
    let result = p.Parse "R := 0x1:I64" |> get |> Array.head
    let answer = AST.put (AST.var 64<rt> regID "R") (AST.num size64Num)
    Assert.AreEqual<Stmt>(answer, result)
```

Sources: [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj:1-23](), [src/BinIR.Tests/ParserTests.fs:31-76]()

### Running Tests

```bash
# Run all tests in Debug mode
dotnet test

# Run all tests in Release mode  
dotnet test -c Release

# Run tests for specific project
dotnet test src/BinIR.Tests/B2R2.BinIR.Tests.fsproj

# Run with detailed output
dotnet test --logger "console;verbosity=detailed"
```

Sources: [.gitlab-ci.yml:15-34]()

---

## Continuous Integration Pipeline

The CI/CD pipeline runs on both GitLab and GitHub:

```mermaid
graph TB
    subgraph "GitLab CI Pipeline"
        GLTrigger["Push to GitLab"]
        
        subgraph "Build Stage"
            GLLint["lint job<br/>FSLint validation"]
            GLDebug["build-debug job<br/>restore, build, test"]
            GLRelease["build-release job<br/>test + pack"]
        end
        
        subgraph "Extra Stage"
            GLExtra["extra job<br/>CI-runner integration"]
        end
        
        GLTrigger --> GLLint
        GLTrigger --> GLDebug
        GLTrigger --> GLRelease
        
        GLLint --> GLExtra
        GLDebug --> GLExtra
        GLRelease --> GLExtra
    end
    
    subgraph "GitHub Actions"
        GHTrigger["Push to GitHub"]
        GHLint["Lint Workflow<br/>FSLint validation"]
        
        GHTrigger --> GHLint
    end
```

**GitLab CI Configuration:**

The pipeline has two stages defined in `.gitlab-ci.yml`:

| Job | Stage | Actions | Tags |
|-----|-------|---------|------|
| `lint` | build | Clone FSLint, build, run on `src/` | b2r2 |
| `build-debug` | build | Restore, restore tools, test | b2r2 |
| `build-release` | build | Restore, test in Release, pack | b2r2 |
| `extra` | extra | Run CI-runner integration | b2r2 |

**GitHub Actions Configuration:**

The linting workflow (`.github/workflows/lint.yml`) runs on every push:

```yaml
jobs:
  linting:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
    - uses: actions/checkout@v4
    - name: Setup .NET
      uses: actions/setup-dotnet@v4
      with:
        dotnet-version: 9.0.x
    - name: Lint files
      run: |
        git clone --depth 1 https://github.com/B2R2-org/FSLint.git
        dotnet build FSLint
        dotnet run --project FSLint/src/FSLint -- src/
```

**Container Image:**

All CI jobs use the official Microsoft .NET SDK container:
```
mcr.microsoft.com/dotnet/sdk:9.0
```

Sources: [.gitlab-ci.yml:1-44](), [.github/workflows/lint.yml:1-22]()

---

## Development Tools

### LowUIR Parser and REPL

For interactive development and testing of IR transformations, B2R2 provides:

**LowUIR Parser** (`B2R2.BinIR.LowUIR.Parser`):
- Parses textual LowUIR statements
- Supports all expression and statement types
- Type-checking during parsing
- Used by Assembler and REPL tools

**REPL Tool** (`B2R2.RearEnd.Repl`):
- Interactive evaluation of LowUIR statements
- Switch between binary instruction parser and LowUIR parser
- Register state tracking and delta display
- Integration with concrete evaluator

Example REPL usage:
```fsharp
let runRepl _args (opts: ReplOpts) =
  let hdl = BinHandle(opts.ISA)
  let state = ReplState(opts.ISA, hdl.RegisterFactory, not opts.Verbose)
  let asm = Assembler(opts.ISA, 0UL)
  let builder = GroundWork.CreateBuilder(opts.ISA, hdl.RegisterFactory)
  let binParser = GroundWork.CreateParser(hdl.File.Reader, opts.ISA)
  let uirParser = LowUIR.Parser(opts.ISA, regFactory, regFactory)
  run opts.ShowTemp state asm builder binParser uirParser
```

Sources: [src/BinIR/LowUIR/Parser.fs:35-402](), [src/RearEnd/Repl/Program.fs:81-92]()

### Assembler Tool

The Assembler provides two modes for development:

**General Mode**: Assembles architecture-specific instructions to bytes
**LowUIR Mode**: Parses and validates LowUIR statements

```fsharp
let getAssemblyPrinter (opts: AssemblerOpts) =
  match opts.Mode with
  | GeneralMode(isa) ->
    let asm = Assembler(isa, baseAddr)
    fun str ->
      asm.Lower str
      |> printResult (fun res ->
        List.fold (printIns parser asm) baseAddr res |> ignore)
  | LowUIRMode(isa) ->
    let parser = LowUIR.Parser(isa, regFactory, regFactory)
    fun str ->
      parser.Parse str
      |> printResult (fun stmts ->
        stmts |> Array.iter (PrettyPrinter.ToString >> Terminal.Out.PrintLine))
```

Sources: [src/RearEnd/Assembler/Program.fs:47-66]()

---

## Version Control and Git Workflow

### Ignored Files

The `.gitignore` configuration excludes build artifacts and IDE files:

```
# Build outputs
[Dd]ebug/
[Rr]elease/
[Bb]in/
[Oo]bj/
build/
.fsdocs/

# IDE files
.vs/
.vscode/
.idea/
.ionide/

# Generated files
**/AssemblyInfo.fs
```

### Common Development Tasks

**Adding a New Project:**

1. Create project in appropriate directory (`src/FrontEnd/`, `src/MiddleEnd/`, etc.)
2. Add to `B2R2.sln`:
   ```
   Project("{F2A71F9B-5D33-465A-A702-920D77279786}") = "B2R2.New.Project", 
     "src/Path/B2R2.New.Project.fsproj", "{GUID}"
   EndProject
   ```
3. Add project references as needed
4. Create corresponding test project if applicable
5. Update CI configuration if special build steps needed

**Modifying Existing Code:**

1. Ensure FSLint passes locally
2. Run relevant test suite
3. Update tests if behavior changes
4. Submit pull request for review

Sources: [.gitignore:1-28](), [B2R2.sln:1-1087]()

---

## Additional Resources

For more detailed information about specific development topics, see the sub-pages:
- **Build System** ([#6.1](#6.1)): Solution structure, project dependencies, .NET SDK requirements
- **Testing Infrastructure** ([#6.2](#6.2)): Test frameworks, test execution, test organization
- **CI/CD Pipeline** ([#6.3](#6.3)): GitLab CI workflows, GitHub Actions, build stages, package publishing

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/dotnet-tools.json](.config/dotnet-tools.json)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [B2R2.sln](B2R2.sln)
- [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj](src/BinIR.Tests/B2R2.BinIR.Tests.fsproj)
- [src/BinIR.Tests/ParserTests.fs](src/BinIR.Tests/ParserTests.fs)
- [src/BinIR/B2R2.BinIR.fsproj](src/BinIR/B2R2.BinIR.fsproj)
- [src/BinIR/LowUIR/Parser.fs](src/BinIR/LowUIR/Parser.fs)
- [src/Core/ISA.fs](src/Core/ISA.fs)
- [src/Core/LEB128.fs](src/Core/LEB128.fs)
- [src/RearEnd/Assembler/Program.fs](src/RearEnd/Assembler/Program.fs)
- [src/RearEnd/Repl/Program.fs](src/RearEnd/Repl/Program.fs)
- [src/RearEnd/Transformer/EditAction.fs](src/RearEnd/Transformer/EditAction.fs)

</details>



## Purpose and Scope

This page documents the B2R2 build system, including solution structure, project organization, dependency management, and build configuration. It explains how to build B2R2 from source using the .NET SDK and describes the project hierarchy that supports the three-tier architecture (Front-End, Middle-End, Rear-End).

For information about running tests, see [Testing Infrastructure](#6.2). For CI/CD pipeline details, see [CI/CD Pipeline](#6.3).

## Solution Structure

B2R2 uses a single Visual Studio solution file (`B2R2.sln`) that organizes all projects. The solution contains 60+ F# projects grouped by functionality. Projects follow a naming convention where the root namespace matches the project name (e.g., `B2R2.Core.fsproj` defines types in the `B2R2` namespace, `B2R2.FrontEnd.Intel.fsproj` defines types in `B2R2.FrontEnd.BinLifter.Intel`).

### Project Organization

```mermaid
graph TB
    subgraph "Core Foundation"
        Core["B2R2.Core<br/>(src/Core/)"]
        BinIR["B2R2.BinIR<br/>(src/BinIR/)"]
        Registers["B2R2.FrontEnd.Registers<br/>(src/FrontEnd/Registers/)"]
    end
    
    subgraph "Front-End Projects"
        BinFile["B2R2.FrontEnd.BinFile<br/>(src/FrontEnd/BinFile/)"]
        BinLifter["B2R2.FrontEnd.BinLifter<br/>(src/FrontEnd/BinLifter/)"]
        API["B2R2.FrontEnd.API<br/>(src/FrontEnd/API/)"]
        
        Intel["B2R2.FrontEnd.Intel"]
        ARM32["B2R2.FrontEnd.ARM32"]
        ARM64["B2R2.FrontEnd.ARM64"]
        MIPS["B2R2.FrontEnd.MIPS"]
        EVM["B2R2.FrontEnd.EVM"]
        AVR["B2R2.FrontEnd.AVR"]
        Others["Other Architectures<br/>(SPARC, RISCV64, S390, etc.)"]
    end
    
    subgraph "Middle-End Projects"
        MEAPI["B2R2.MiddleEnd.API<br/>(src/MiddleEnd/API/)"]
        CFG["B2R2.MiddleEnd.ControlFlowGraph"]
        CFA["B2R2.MiddleEnd.ControlFlowAnalysis"]
        DataFlow["B2R2.MiddleEnd.DataFlow"]
        SSA["B2R2.MiddleEnd.SSA"]
        BinGraph["B2R2.MiddleEnd.BinGraph"]
        ConcEval["B2R2.MiddleEnd.ConcEval"]
    end
    
    subgraph "Assembly Projects"
        AsmAPI["B2R2.Assembly.API"]
        BinLowerer["B2R2.Assembly.BinLowerer"]
        AsmIntel["B2R2.Assembly.Intel"]
        AsmARM32["B2R2.Assembly.ARM32"]
        AsmMIPS["B2R2.Assembly.MIPS"]
    end
    
    subgraph "Rear-End Projects"
        FileViewer["B2R2.RearEnd.FileViewer"]
        BinDump["B2R2.RearEnd.BinDump"]
        Transformer["B2R2.RearEnd.Transformer"]
        Repl["B2R2.RearEnd.Repl"]
        Assembler["B2R2.RearEnd.Assembler"]
        BinExplorer["B2R2.RearEnd.BinExplorer"]
        Launcher["B2R2.RearEnd.Launcher"]
        Utils["B2R2.RearEnd.Utils"]
    end
    
    Core --> BinIR
    Core --> Registers
    BinIR --> BinFile
    Registers --> BinLifter
    BinFile --> BinLifter
    BinLifter --> API
    BinLifter --> Intel
    BinLifter --> ARM32
    BinLifter --> ARM64
    BinLifter --> MIPS
    BinLifter --> EVM
    
    API --> MEAPI
    BinIR --> CFG
    CFG --> CFA
    CFG --> DataFlow
    CFG --> SSA
    API --> BinGraph
    BinIR --> ConcEval
    
    API --> AsmAPI
    BinIR --> BinLowerer
    BinLowerer --> AsmIntel
    BinLowerer --> AsmARM32
    
    API --> FileViewer
    API --> BinDump
    API --> Transformer
    AsmAPI --> Repl
    AsmAPI --> Assembler
```

**Sources:** [B2R2.sln:1-136]()

### Architecture-Specific Lifter Projects

The following Front-End projects implement instruction parsing and lifting for specific architectures:

| Project Name | Architecture | Test Project |
|-------------|-------------|--------------|
| `B2R2.FrontEnd.Intel` | x86/x86-64 | `B2R2.FrontEnd.Intel.Tests` |
| `B2R2.FrontEnd.ARM32` | ARMv7/Thumb | `B2R2.FrontEnd.ARM32.Tests` |
| `B2R2.FrontEnd.ARM64` | AArch64 | `B2R2.FrontEnd.ARM64.Tests` |
| `B2R2.FrontEnd.MIPS` | MIPS32/64 | `B2R2.FrontEnd.MIPS.Tests` |
| `B2R2.FrontEnd.EVM` | Ethereum VM | `B2R2.FrontEnd.EVM.Tests` |
| `B2R2.FrontEnd.AVR` | AVR | `B2R2.FrontEnd.AVR.Tests` |
| `B2R2.FrontEnd.SPARC` | SPARC | `B2R2.FrontEnd.SPARC.Tests` |
| `B2R2.FrontEnd.RISCV64` | RISC-V 64-bit | (none) |
| `B2R2.FrontEnd.S390` | IBM System/390 | `B2R2.FrontEnd.S390.Tests` |
| `B2R2.FrontEnd.PARISC` | PA-RISC | `B2R2.FrontEnd.PARISC.Tests` |
| `B2R2.FrontEnd.PPC32` | PowerPC 32-bit | (none) |
| `B2R2.FrontEnd.SH4` | SuperH SH-4 | (none) |
| `B2R2.FrontEnd.TMS320C6000` | TI DSP | `B2R2.FrontEnd.TMS320C6000.Tests` |
| `B2R2.FrontEnd.CIL` | .NET CIL | (none) |
| `B2R2.FrontEnd.Python` | Python bytecode | (none) |
| `B2R2.FrontEnd.WASM` | WebAssembly | (none) |

**Sources:** [B2R2.sln:15-78]()

## Project File Structure

Each B2R2 project uses the F# project format (`.fsproj`). Project files define:
- Target framework (typically .NET Standard or .NET)
- Package metadata (license, icon, description)
- Source file compilation order
- Dependencies (NuGet packages and project references)
- Build properties

### Example: B2R2.BinIR Project File

```mermaid
graph LR
    BinIRProj["B2R2.BinIR.fsproj"]
    
    subgraph "Source Files (Compile Order)"
        Exceptions["Exceptions.fs"]
        Label["Label.fs"]
        UnOp["UnOpType.fs"]
        BinOp["BinOpType.fs"]
        RelOp["RelOpType.fs"]
        Cast["CastKind.fs"]
        SideEffect["SideEffect.fs"]
        LowUIRExpr["LowUIR/Expr.fs"]
        LowUIRStmt["LowUIR/Stmt.fs"]
        LowUIRParser["LowUIR/Parser.fs"]
        SSAVar["SSA/Variable.fs"]
        SSAExpr["SSA/Expr.fs"]
        SSAStmt["SSA/Stmt.fs"]
    end
    
    subgraph "Dependencies"
        CoreProj["ProjectReference:<br/>B2R2.Core"]
        FParsec["PackageReference:<br/>FParsec 1.1.1"]
    end
    
    BinIRProj --> Exceptions
    Exceptions --> Label
    Label --> UnOp
    UnOp --> BinOp
    BinOp --> RelOp
    RelOp --> Cast
    Cast --> SideEffect
    SideEffect --> LowUIRExpr
    LowUIRExpr --> LowUIRStmt
    LowUIRStmt --> LowUIRParser
    LowUIRParser --> SSAVar
    SSAVar --> SSAExpr
    SSAExpr --> SSAStmt
    
    BinIRProj --> CoreProj
    BinIRProj --> FParsec
```

The order of `<Compile>` items in F# project files is critical because F# requires that dependencies be defined before they are used. For example, `UnOpType.fs` must appear before `LowUIR/Expr.fs` because expressions use unary operation types.

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:11-37]()

## Dependency Hierarchy

B2R2 projects form a directed acyclic graph (DAG) of dependencies. The Core and BinIR projects have no internal dependencies, while higher-level projects depend on lower-level abstractions.

```mermaid
graph TB
    subgraph "Layer 0: Foundation"
        L0Core["B2R2.Core"]
    end
    
    subgraph "Layer 1: IR and Registers"
        L1BinIR["B2R2.BinIR"]
        L1Reg["B2R2.FrontEnd.Registers"]
    end
    
    subgraph "Layer 2: Binary Parsing"
        L2BinFile["B2R2.FrontEnd.BinFile"]
        L2NameMangle["B2R2.FrontEnd.NameMangling"]
    end
    
    subgraph "Layer 3: Instruction Lifting"
        L3Lifter["B2R2.FrontEnd.BinLifter"]
        L3Arch["Architecture Lifters<br/>(Intel, ARM, MIPS, etc.)"]
    end
    
    subgraph "Layer 4: Front-End API"
        L4API["B2R2.FrontEnd.API"]
    end
    
    subgraph "Layer 5: Middle-End Components"
        L5CFG["B2R2.MiddleEnd.ControlFlowGraph"]
        L5DF["B2R2.MiddleEnd.DataFlow"]
        L5SSA["B2R2.MiddleEnd.SSA"]
        L5CFA["B2R2.MiddleEnd.ControlFlowAnalysis"]
    end
    
    subgraph "Layer 6: Middle-End API"
        L6API["B2R2.MiddleEnd.API"]
    end
    
    subgraph "Layer 7: Assembly/Tools"
        L7Asm["B2R2.Assembly.API"]
        L7Tools["Rear-End Tools"]
    end
    
    L0Core --> L1BinIR
    L0Core --> L1Reg
    
    L1BinIR --> L2BinFile
    L1Reg --> L3Lifter
    L2BinFile --> L3Lifter
    L3Lifter --> L3Arch
    
    L2BinFile --> L4API
    L3Arch --> L4API
    
    L1BinIR --> L5CFG
    L4API --> L5CFG
    L5CFG --> L5DF
    L5CFG --> L5SSA
    L5DF --> L5CFA
    
    L4API --> L6API
    L5CFA --> L6API
    
    L1BinIR --> L7Asm
    L4API --> L7Asm
    L6API --> L7Tools
    L7Asm --> L7Tools
```

**Key Dependency Principles:**
- **Core** has no dependencies (except .NET standard libraries)
- **BinIR** depends only on Core
- **Front-End** projects depend on Core, BinIR, and lower Front-End layers
- **Middle-End** projects depend on Front-End.API
- **Rear-End** tools depend on both Front-End and Middle-End APIs
- **Test projects** reference their corresponding implementation projects

**Sources:** [B2R2.sln:1-136]()

## .NET SDK Requirements

B2R2 requires the .NET SDK for building. The solution targets multiple .NET versions:

| Component | SDK Version | Notes |
|-----------|-------------|-------|
| CI/CD Build | .NET SDK 9.0 | Used in GitLab CI and GitHub Actions |
| Library Projects | .NET Standard 2.1+ | Maximum compatibility |
| Tool Projects | .NET 6.0+ | Executable projects |
| Test Projects | .NET SDK 9.0+ | Uses latest test frameworks |

### Required Development Tools

B2R2 uses local .NET tools defined in `.config/dotnet-tools.json`:

```mermaid
graph LR
    DotnetTools[".config/dotnet-tools.json"]
    
    subgraph "Local Tools"
        FSDocs["fsdocs-tool 20.0.1<br/>(Documentation generation)"]
        FSLint["b2r2.fslint 0.1.0<br/>(Code quality linting)"]
    end
    
    DotnetTools --> FSDocs
    DotnetTools --> FSLint
```

Install local tools using:
```bash
dotnet tool restore
```

**Sources:** [.config/dotnet-tools.json:1-20](), [.gitlab-ci.yml:6-11](), [.github/workflows/lint.yml:14-16]()

## Build Configurations

The solution defines three platform configurations and two build configurations:

### Platform Configurations

| Platform | Purpose |
|----------|---------|
| `Any CPU` | Default, platform-agnostic builds |
| `x64` | 64-bit specific builds |
| `x86` | 32-bit specific builds |

### Build Configurations

| Configuration | Purpose | Optimizations |
|--------------|---------|---------------|
| `Debug` | Development builds | Disabled, full debug info |
| `Release` | Production builds | Enabled, minimal debug info |

**Sources:** [B2R2.sln:138-145]()

## Building from Source

### Basic Build Commands

```bash
# Restore NuGet packages
dotnet restore

# Build all projects (Debug)
dotnet build

# Build all projects (Release)
dotnet build -c Release

# Clean build artifacts
dotnet clean
```

### Running Tests

```bash
# Run all tests (Debug)
dotnet test

# Run all tests (Release)
dotnet test -c Release

# Run tests for specific project
dotnet test src/BinIR.Tests/B2R2.BinIR.Tests.fsproj
```

**Sources:** [.gitlab-ci.yml:15-34]()

### Creating NuGet Packages

```bash
# Pack all libraries with version
dotnet pack -p:PackageVersion=1.0.0 -c Release -o ./build/

# Pack includes license, icon, and README
# Files included: LICENSE.md, assets/b2r2-240x240.png, README.md
```

Each packable project defines metadata in its `.fsproj` file:

```xml
<PropertyGroup>
  <PackageLicenseFile>LICENSE.md</PackageLicenseFile>
  <PackageIcon>b2r2-240x240.png</PackageIcon>
  <PackageReadmeFile>README.md</PackageReadmeFile>
  <Description>Project-specific description</Description>
</PropertyGroup>
```

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:4-9](), [.gitlab-ci.yml:32]()

## Build Artifacts

Build artifacts are generated in the following directories:

```mermaid
graph TB
    Root["Repository Root"]
    
    subgraph "Ignored by Git"
        Bin["bin/<br/>(Compiled binaries)"]
        Obj["obj/<br/>(Intermediate build files)"]
        Build["build/<br/>(NuGet packages)"]
        FSDocs[".fsdocs/<br/>(Generated documentation)"]
        VS[".vs/<br/>(Visual Studio metadata)"]
        AssemblyInfo["AssemblyInfo.fs<br/>(Auto-generated)"]
    end
    
    Root --> Bin
    Root --> Obj
    Root --> Build
    Root --> FSDocs
    Root --> VS
    Root --> AssemblyInfo
```

The `.gitignore` file excludes these artifacts from version control:
- `bin/` and `obj/` directories (per-project build outputs)
- `build/` directory (NuGet packages)
- `.fsdocs/` directory (documentation site)
- `.vs/`, `.vscode/`, `.idea/` (IDE metadata)
- `AssemblyInfo.fs` files (auto-generated assembly metadata)

**Sources:** [.gitignore:1-28]()

## Project References vs NuGet Dependencies

B2R2 projects primarily use `ProjectReference` to depend on other B2R2 projects within the solution. External dependencies use `PackageReference` for NuGet packages.

### Common External Dependencies

| Package | Version | Used By | Purpose |
|---------|---------|---------|---------|
| FParsec | 1.1.1 | B2R2.BinIR | Parsing LowUIR syntax |
| Microsoft.NET.Test.Sdk | 17.14.1 | Test projects | Test framework |
| MSTest | 3.10.2 | Test projects | Unit testing |

### Test Project Structure

Test projects follow the naming convention `<Project>.Tests` and reference:
1. The corresponding implementation project (via `ProjectReference`)
2. Test frameworks (via `PackageReference`)
3. Shared test dependencies

Example from `B2R2.BinIR.Tests.fsproj`:

```mermaid
graph LR
    TestProj["B2R2.BinIR.Tests.fsproj"]
    
    subgraph "Test Files"
        Tests1["BinIRTests.fs"]
        Tests2["PpTests.fs"]
        Tests3["ParserTests.fs"]
    end
    
    subgraph "Dependencies"
        ImplProj["ProjectReference:<br/>B2R2.BinIR"]
        TestSDK["PackageReference:<br/>Microsoft.NET.Test.Sdk"]
        MSTest["PackageReference:<br/>MSTest"]
    end
    
    TestProj --> Tests1
    TestProj --> Tests2
    TestProj --> Tests3
    TestProj --> ImplProj
    TestProj --> TestSDK
    TestProj --> MSTest
```

**Sources:** [src/BinIR.Tests/B2R2.BinIR.Tests.fsproj:1-23](), [src/BinIR/B2R2.BinIR.fsproj:39-45]()

## F# Compilation Order

F# requires strict compilation order because types must be defined before use. Each `.fsproj` file specifies source files in dependency order using `<Compile Include="..." />` elements.

### Example: Type Dependency Chain in B2R2.BinIR

The compilation order reflects type dependencies:

1. **Exceptions.fs** - Exception types (no dependencies)
2. **Label.fs** - Label type (depends on exceptions)
3. **UnOpType.fs, BinOpType.fs, RelOpType.fs, CastKind.fs** - Operation enumerations
4. **LowUIR/Expr.fs** - Expression AST (depends on operation types)
5. **LowUIR/Stmt.fs** - Statement AST (depends on expressions)
6. **LowUIR/Parser.fs** - Parser (depends on AST types)
7. **SSA/Variable.fs, SSA/Expr.fs, SSA/Stmt.fs** - SSA forms (depend on LowUIR)

Violating this order causes compilation errors like "The type 'UnOpType' is not defined."

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:12-33]()

## Build Warnings and Linting

B2R2 enables strict F# compiler warnings:

```xml
<OtherFlags>$(OtherFlags)--warnon:3390</OtherFlags>
```

This flag enables warning 3390 (XML documentation warnings), ensuring all public APIs are documented.

Additionally, the project uses FSLint for code quality checks:

```bash
# Clone and run FSLint
git clone --depth 1 https://github.com/B2R2-org/FSLint.git
dotnet build FSLint
dotnet run --project FSLint/src/FSLint -- src/
```

FSLint checks:
- Naming conventions
- Code formatting
- F# style guidelines
- Documentation completeness

**Sources:** [src/BinIR/B2R2.BinIR.fsproj:6](), [.gitlab-ci.yml:8-11](), [.github/workflows/lint.yml:18-21]()

## IDE Support

B2R2 can be built and developed using:

1. **Visual Studio 2022** (Windows) - Open `B2R2.sln`
2. **Visual Studio Code** (Cross-platform) - Install Ionide-fsharp extension
3. **JetBrains Rider** (Cross-platform) - Open `B2R2.sln`
4. **Command Line** (Cross-platform) - Use `dotnet` CLI

IDE-specific files are ignored by version control:
- `.vs/` (Visual Studio)
- `.vscode/` (VS Code)
- `.idea/` (Rider)
- `.ionide/` (Ionide extension)

**Sources:** [.gitignore:5-16]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/dotnet-tools.json](.config/dotnet-tools.json)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [src/Core/LEB128.fs](src/Core/LEB128.fs)
- [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs](src/MiddleEnd/BinGraph.Tests/DominanceTests.fs)
- [src/MiddleEnd/BinGraph.Tests/Program.fs](src/MiddleEnd/BinGraph.Tests/Program.fs)
- [src/MiddleEnd/BinGraph/B2R2.MiddleEnd.BinGraph.fsproj](src/MiddleEnd/BinGraph/B2R2.MiddleEnd.BinGraph.fsproj)
- [src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs](src/MiddleEnd/BinGraph/Dominance/CooperDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs](src/MiddleEnd/BinGraph/Dominance/CooperDominanceFrontier.fs)
- [src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs](src/MiddleEnd/BinGraph/Dominance/CytronDominanceFrontier.fs)
- [src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs](src/MiddleEnd/BinGraph/Dominance/DepthBasedSearchDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs](src/MiddleEnd/BinGraph/Dominance/IterativeDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs](src/MiddleEnd/BinGraph/Dominance/LengauerTarjanDominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs](src/MiddleEnd/BinGraph/Dominance/SemiNCADominance.fs)
- [src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs](src/MiddleEnd/BinGraph/Dominance/SimpleLengauerTarjanDominance.fs)
- [src/MiddleEnd/BinGraph/GraphUtils.fs](src/MiddleEnd/BinGraph/GraphUtils.fs)
- [src/MiddleEnd/BinGraph/IDiGraph.fs](src/MiddleEnd/BinGraph/IDiGraph.fs)
- [src/MiddleEnd/BinGraph/IDiGraphAccessible.fs](src/MiddleEnd/BinGraph/IDiGraphAccessible.fs)
- [src/MiddleEnd/BinGraph/IDominance.fs](src/MiddleEnd/BinGraph/IDominance.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/JmpTableAnalysis.fs)
- [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs](src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs)
- [src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj](src/MiddleEnd/DataFlow/B2R2.MiddleEnd.DataFlow.fsproj)
- [src/MiddleEnd/DataFlow/ConstantPropagation.fs](src/MiddleEnd/DataFlow/ConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs](src/MiddleEnd/DataFlow/SSAConstantPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs](src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/StackPointerPropagation.fs](src/MiddleEnd/DataFlow/StackPointerPropagation.fs)
- [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs](src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs)
- [src/MiddleEnd/DataFlow/VarPoint.fs](src/MiddleEnd/DataFlow/VarPoint.fs)
- [src/MiddleEnd/SSA/ISSAVertexCallback.fs](src/MiddleEnd/SSA/ISSAVertexCallback.fs)
- [src/MiddleEnd/SSA/SSALifterFactory.fs](src/MiddleEnd/SSA/SSALifterFactory.fs)
- [src/RearEnd/Transformer/EditAction.fs](src/RearEnd/Transformer/EditAction.fs)

</details>



This page documents B2R2's testing infrastructure, including the test projects, frameworks, execution methods, and specific test categories. The testing infrastructure validates the correctness of core analysis components through unit tests, integration tests, and performance benchmarks.

For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#6.3). For information about building the project before running tests, see [Build System](#6.1).

---

## Test Framework Stack

B2R2 employs multiple testing frameworks depending on the test type:

| Framework | Purpose | Usage |
|-----------|---------|-------|
| **MSTest** (`Microsoft.VisualStudio.TestTools.UnitTesting`) | Unit and integration testing | Dominance analysis tests, algorithm correctness validation |
| **BenchmarkDotNet** | Performance benchmarking | Dominance algorithm performance comparisons, graph algorithm benchmarks |
| **dotnet test** | Test execution | Command-line test runner invoked by CI/CD and local development |

The test infrastructure is integrated with .NET SDK 9.0 and can be executed through standard `dotnet test` commands.

**Sources**: [.gitlab-ci.yml:19-31](), [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:28](), [src/MiddleEnd/BinGraph.Tests/Program.fs:27-31]()

---

## Test Project Organization

```mermaid
graph TB
    subgraph "Test Projects"
        BGTests["BinGraph.Tests<br/>(src/MiddleEnd/BinGraph.Tests/)"]
        DFTests["DataFlow Tests<br/>(Implicit in B2R2.MiddleEnd.DataFlow)"]
    end
    
    subgraph "Test Categories"
        DomTests["Dominance Tests<br/>DominanceTests.fs"]
        BenchTests["Benchmark Tests<br/>Program.fs"]
        ExampleGraphs["Example Graphs<br/>Examples.fs"]
    end
    
    subgraph "Test Data"
        TestData["TestData/Benchmark/Vertex/"]
        JsonFiles["JSON CFG Files<br/>Various real-world binaries"]
    end
    
    BGTests --> DomTests
    BGTests --> BenchTests
    BGTests --> ExampleGraphs
    BenchTests --> TestData
    TestData --> JsonFiles
    
    DomTests -.->|"Tests"| DomAlgos["Dominance Algorithms<br/>LengauerTarjan, Cooper,<br/>SemiNCA, etc."]
    BenchTests -.->|"Benchmarks"| DomAlgos
```

### BinGraph.Tests Project

The primary test project is located at `src/MiddleEnd/BinGraph.Tests/` and contains:

- **DominanceTests.fs**: Comprehensive unit tests for dominance analysis algorithms
- **Program.fs**: Performance benchmarks using BenchmarkDotNet
- **Examples.fs**: Test graph definitions used across multiple test cases

**Sources**: [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:1-23](), [src/MiddleEnd/BinGraph.Tests/Program.fs:1-23]()

---

## Running Tests

### Local Execution

Tests can be executed locally using standard .NET CLI commands:

```bash
# Run all tests in debug configuration
dotnet restore
dotnet test

# Run tests in release configuration
dotnet test -c Release

# Run specific test project
dotnet test src/MiddleEnd/BinGraph.Tests/
```

**Sources**: [.gitlab-ci.yml:19-21](), [.gitlab-ci.yml:29-31]()

### CI/CD Execution

```mermaid
graph LR
    subgraph "GitLab CI Pipeline"
        Restore["dotnet restore"]
        ToolRestore["dotnet tool restore"]
        TestDebug["dotnet test<br/>(Debug)"]
        TestRelease["dotnet test -c Release"]
        Pack["dotnet pack"]
    end
    
    Restore --> ToolRestore
    ToolRestore --> TestDebug
    TestDebug --> TestRelease
    TestRelease --> Pack
    
    subgraph "Build Stages"
        BuildDebug["build-debug"]
        BuildRelease["build-release"]
    end
    
    BuildDebug --> TestDebug
    BuildRelease --> TestRelease
```

The CI/CD pipeline executes tests in two configurations:

1. **build-debug stage**: Runs tests in Debug configuration to validate basic correctness
2. **build-release stage**: Runs tests in Release configuration to ensure optimization flags don't break functionality

Both stages use the `b2r2` runner tag and run on the `mcr.microsoft.com/dotnet/sdk:9.0` Docker image.

**Sources**: [.gitlab-ci.yml:15-34]()

---

## Test Categories

### Dominance Analysis Tests

The dominance analysis test suite validates multiple dominance algorithms against known correct results using parameterized test cases.

#### Algorithm Coverage

```mermaid
graph TB
    subgraph "Dominance Algorithms Tested"
        Iterative["IterativeDominance"]
        LT["LengauerTarjanDominance"]
        SLT["SimpleLengauerTarjanDominance"]
        SNCA["SemiNCADominance"]
        Cooper["CooperDominance"]
        DBS["DepthBasedSearchDominance"]
    end
    
    subgraph "Dominance Frontier Algorithms"
        Cytron["CytronDominanceFrontier"]
        CooperDF["CooperDominanceFrontier"]
    end
    
    subgraph "Test Types"
        IDomTests["Immediate Dominator Tests"]
        DomSetTests["Dominator Set Tests"]
        DFTests["Dominance Frontier Tests"]
        PostDomTests["Post-Dominator Tests"]
    end
    
    Iterative --> IDomTests
    LT --> IDomTests
    SLT --> IDomTests
    SNCA --> IDomTests
    Cooper --> IDomTests
    DBS --> IDomTests
    
    Iterative --> DomSetTests
    LT --> DomSetTests
    
    Cytron --> DFTests
    CooperDF --> DFTests
    
    Iterative --> PostDomTests
```

Each dominance algorithm is tested against all combinations of:
- **Graph types**: `Persistent` and `Imperative` implementations
- **Dominance frontier algorithms**: `CytronDominanceFrontier` and `CooperDominanceFrontier`
- **Sub-algorithms** (for DBS): `SemiNCA`, `Iterative`, `LT`, `SLT`, `Cooper`

**Sources**: [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:33-40](), [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:41-44]()

#### Test Data Structure

The test infrastructure uses `DynamicData` attributes to parameterize tests:

```
TestData: [graph_type, dom_algo, df_algo, sub_algo]
Examples:
- [Persistent, DomLengauer, DFCytron, None]
- [Imperative, DomCooper, DFCooper, None]
- [Persistent, DBS, DFCytron, Some(SemiNCA)]
```

**Sources**: [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:96-132]()

#### Test Assertions

Each test validates:

1. **Immediate Dominators**: Verifies the single immediate dominator for each vertex
2. **Dominator Sets**: Confirms the complete set of dominators for each vertex
3. **Dominance Frontiers**: Validates the frontier computation
4. **Post-Dominance**: Tests post-dominator relationships and frontiers

Example test structure:
```fsharp
[<TestMethod>]
[<DynamicData(nameof DominanceTests.TestData)>]
member _.``Immediate Dominator Test 1``(t, domAlgo, dfAlgo, sAlgo) =
  let g, _ = digraph1 t
  let dom: IDominance<_, _> = instantiate g domAlgo dfAlgo sAlgo
  let v = dom.ImmediateDominator <| g.FindVertexByData 1
  Assert.IsTrue(isNull v)  // Root has no immediate dominator
```

**Sources**: [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:184-201](), [src/MiddleEnd/BinGraph.Tests/DominanceTests.fs:204-219]()

---

### Performance Benchmarks

BenchmarkDotNet tests measure the performance of dominance algorithms on real-world CFGs.

#### Benchmark Categories

```mermaid
graph TB
    subgraph "Benchmark Types"
        StaticBench["StaticDoms<br/>Static dominance computation"]
        DynamicBench["DynamicDoms<br/>Dynamic edge removal"]
        FrontierBench["DominanceFrontier<br/>Frontier computation"]
    end
    
    subgraph "Test Data Sources"
        TestFiles["TestData/Benchmark/Vertex/"]
        File1["99_objdump_clang_m32_O1_80b18d0.json<br/>99 vertices, 150 edges"]
        File2["854_binutils-2.31.1_x86_gcc_nopie_o3_as-new_808b4e0.json<br/>854 vertices"]
        File3["9603_wrf_base_gcc_O0_403364_2.json<br/>9603 vertices, 13419 edges"]
    end
    
    StaticBench --> TestFiles
    DynamicBench --> TestFiles
    FrontierBench --> TestFiles
    
    TestFiles --> File1
    TestFiles --> File2
    TestFiles --> File3
```

#### Static Dominance Benchmarks

Measures the time to compute dominators from scratch on various CFG sizes:

| Algorithm | Tested Implementation |
|-----------|----------------------|
| `IterativeAlgorithm` | Baseline iterative fixed-point computation |
| `LengauerTarjanAlgorithm` | Lengauer-Tarjan with tree balancing |
| `SimpleLengauerTarjanAlgorithm` | Lengauer-Tarjan without balancing |
| `SemiNCAAlgorithm` | Semi-NCA algorithm |
| `CooperAlgorithm` | Cooper's simple fast algorithm |

Test data ranges from 99-vertex graphs to 9603-vertex graphs extracted from real binaries (objdump, binutils, gcc, find, mysqld, date, wrf).

**Sources**: [src/MiddleEnd/BinGraph.Tests/Program.fs:52-111](), [src/MiddleEnd/BinGraph.Tests/Program.fs:58-72]()

#### Dynamic Dominance Benchmarks

Tests the efficiency of incrementally updating dominators after edge removal:

- **DepthBasedSearchAlgorithm**: Georgiadis et al.'s DBS algorithm for dynamic updates
- **SemiNCAAlgorithm**: Full recomputation using Semi-NCA

The benchmark removes 30 edges sequentially and measures update time.

**Sources**: [src/MiddleEnd/BinGraph.Tests/Program.fs:112-175]()

#### Running Benchmarks

```bash
# Run all benchmark categories
dotnet run --project src/MiddleEnd/BinGraph.Tests/ -c Release

# Benchmarks are configured with:
# - Manual config with JoinSummary enabled
# - DisableLogFile for cleaner output
# - Categories column for grouping
# - Logical grouping by category
```

**Sources**: [src/MiddleEnd/BinGraph.Tests/Program.fs:217-231]()

---

### DataFlow Analysis Tests

While not explicitly visible in a separate test project, dataflow analyses include built-in test support through:

#### Constant Propagation Tests

Tests validate the `ConstantPropagation` and `SSAConstantPropagation` analyses:

- **Expression evaluation**: Verifies arithmetic, bitwise, and relational operations
- **Cast operations**: Tests sign extension, zero extension
- **Load/Store analysis**: Validates memory access tracking with constant addresses

**Sources**: [src/MiddleEnd/DataFlow/ConstantPropagation.fs:33-77](), [src/MiddleEnd/DataFlow/SSAConstantPropagation.fs:34-70]()

#### Stack Pointer Propagation Tests

The `StackPointerPropagation` and `SSAStackPointerPropagation` analyses are tested for:

- **Initial value**: Stack pointer initialized to `Constants.InitialStackPointer`
- **Binary operations**: ADD, SUB, AND operations on stack pointer
- **Stack frame tracking**: Validates frame distance calculations

**Sources**: [src/MiddleEnd/DataFlow/StackPointerPropagation.fs:42-109](), [src/MiddleEnd/DataFlow/SSAStackPointerPropagation.fs:35-119]()

#### Untouched Value Analysis Tests

The `UntouchedValueAnalysis` and `SSAUntouchedValueAnalysis` track untouched registers:

- **Register initialization**: General-purpose registers start as untouched
- **Stack pointer handling**: Stack pointer marked as touched
- **Value flow**: Validates untouched tag propagation through expressions

**Sources**: [src/MiddleEnd/DataFlow/UntouchedValueAnalysis.fs:34-100](), [src/MiddleEnd/DataFlow/SSAUntouchedValueAnalysis.fs:35-100]()

---

### CFG and SSA Tests

Control Flow Graph and SSA transformation tests validate:

#### CFG Recovery Tests

Tests for the CFG recovery system are implicitly validated through:

- **CondAwareNoretAnalysis**: Validates conditional non-returning function detection
- **JmpTableAnalysis**: Tests jump table identification and recovery
- **SSALifter**: Validates SSA transformation correctness

The `CondAwareNoretAnalysis` includes a test helper function `hasNonZero`:

```fsharp
// Tests if the nth parameter is non-zero at a call site
let hasNonZero (hdl: BinHandle) caller nth =
  let st = CFGEvaluator.evalBlockFromScratch hdl caller
  match hdl.File.ISA with
  | X86 -> hasNonZeroOnX86 st nth
  | X64 -> hasNonZeroOnX64 hdl st nth
  | _ -> false
```

**Sources**: [src/MiddleEnd/ControlFlowAnalysis/Strategies/CondAwareNoretAnalysis.fs:263-291]()

#### SSA Transformation Tests

SSA lifting is tested through the `SSALifterFactory`:

- **Phi placement**: Tests Phi node insertion at dominance frontiers
- **Variable renaming**: Validates SSA variable identifier assignment
- **Stack promotion**: Tests memory-to-register promotion for stack variables

The transformation process is validated through the integration with dataflow analyses:

1. Convert LowUIR CFG to SSA CFG
2. Compute dominance information
3. Place Phi nodes using dominance frontiers
4. Rename variables using dominator tree traversal
5. Promote stack accesses to SSA variables

**Sources**: [src/MiddleEnd/SSA/SSALifterFactory.fs:173-321](), [src/MiddleEnd/ControlFlowAnalysis/Strategies/SSALifter.fs:38-92]()

---

## Test Data Management

### Graph Test Data

The test infrastructure uses predefined graph structures for deterministic testing:

```mermaid
graph LR
    subgraph "Test Graph Sources"
        Examples["Examples.fs"]
        JsonData["JSON CFG Files"]
        Serializer["Serializer.FromJson"]
    end
    
    subgraph "Graph Construction"
        DigGraph1["digraph1<br/>6-vertex test graph"]
        DigGraph2["digraph2<br/>6-vertex test graph"]
        DigGraph3["digraph3<br/>5-vertex test graph"]
        DigGraph4["digraph4<br/>13-vertex test graph"]
    end
    
    Examples --> DigGraph1
    Examples --> DigGraph2
    Examples --> DigGraph3
    Examples --> DigGraph4
    
    JsonData --> Serializer
    Serializer --> RealWorldGraphs["Real-world CFGs<br/>From binaries"]
```

### Real-World Binary CFGs

Benchmark tests use CFG data extracted from real binaries:

| Source Binary | Graph Size | File |
|--------------|------------|------|
| objdump (clang O1) | 99V, 150E | `99_objdump_clang_m32_O1_80b18d0.json` |
| gcc_base (clang Of) | 499V | `499_gcc_base.amd64-m32-ccr-Ofast_clang_m32_Of_81428e0.json` |
| binutils as-new (gcc O3) | 854V, 1367E | `854_binutils-2.31.1_x86_gcc_nopie_o3_as-new_808b4e0.json` |
| find (clang O0) | 4152V, 6667E | `4152_find_clang_O0_433cd0.json` |
| wrf_base (gcc O0) | 9603V, 13419E | `9603_wrf_base_gcc_O0_403364.json` |

These graphs are serialized using B2R2's `Serializer.FromJson` function and cover a range of optimization levels and compilers.

**Sources**: [src/MiddleEnd/BinGraph.Tests/Program.fs:58-72](), [src/MiddleEnd/BinGraph.Tests/Program.fs:123-137]()

---

## Integration with CI/CD

```mermaid
graph TB
    subgraph "GitLab CI Stages"
        LintStage["lint<br/>(FSLint check)"]
        BuildDebug["build-debug<br/>(dotnet test)"]
        BuildRelease["build-release<br/>(dotnet test -c Release)"]
        Extra["extra<br/>(Additional CI jobs)"]
    end
    
    subgraph "Test Execution Flow"
        Restore["dotnet restore"]
        ToolRestore["dotnet tool restore"]
        TestRun["Run all test projects"]
        Results["Test Results"]
    end
    
    LintStage --> BuildDebug
    LintStage --> BuildRelease
    BuildDebug --> Restore
    Restore --> ToolRestore
    ToolRestore --> TestRun
    TestRun --> Results
    BuildRelease --> TestRun
    
    subgraph "Test Types Executed"
        UnitTests["Unit Tests<br/>(MSTest)"]
        IntegrationTests["Integration Tests<br/>(Algorithm correctness)"]
    end
    
    TestRun --> UnitTests
    TestRun --> IntegrationTests
```

The CI/CD pipeline ensures all tests pass before allowing package creation:

1. **Parallel execution**: Debug and release configurations run in parallel
2. **Tool restoration**: FSLint and fsdocs tools are restored before testing
3. **Complete coverage**: All test projects are executed via `dotnet test`
4. **Failure prevention**: Failed tests block the package creation step

Performance benchmarks are not executed in CI due to their long runtime and are intended for local development profiling.

**Sources**: [.gitlab-ci.yml:1-44]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/dotnet-tools.json](.config/dotnet-tools.json)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [src/Core/LEB128.fs](src/Core/LEB128.fs)
- [src/RearEnd/Transformer/EditAction.fs](src/RearEnd/Transformer/EditAction.fs)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for B2R2, including the GitLab CI pipeline configuration, GitHub Actions workflows, and quality assurance tools. The CI/CD system ensures code quality through automated linting, builds binaries in both debug and release configurations, executes test suites, and packages releases.

For information about the test infrastructure and test execution, see [Testing Infrastructure](#6.2). For build system configuration, see [Build System](#6.1).

---

## Overview

B2R2 employs a dual CI/CD strategy utilizing both **GitLab CI** (primary) and **GitHub Actions** (supplementary). GitLab CI handles the complete build-test-package lifecycle, while GitHub Actions provides lightweight linting on every push to the GitHub mirror repository.

**CI/CD Architecture**

```mermaid
graph TB
    subgraph GitHub["GitHub Repository"]
        GHPush["Git Push"]
    end
    
    subgraph GitLab["GitLab Repository"]
        GLPush["Git Push"]
    end
    
    subgraph GitHub_Actions["GitHub Actions Workflow"]
        GALint["lint.yml<br/>Linting Job"]
    end
    
    subgraph GitLab_CI["GitLab CI Pipeline"]
        GLBuild["Build Stage"]
        GLExtra["Extra Stage"]
        
        GLBuild --> GLExtra
    end
    
    subgraph Build_Jobs["Build Stage Jobs"]
        LintJob["lint job"]
        DebugJob["build-debug job"]
        ReleaseJob["build-release job"]
    end
    
    subgraph Extra_Jobs["Extra Stage Jobs"]
        ExtraJob["extra job<br/>CI Runner Trigger"]
    end
    
    GHPush --> GALint
    GLPush --> GLBuild
    
    GLBuild --> LintJob
    GLBuild --> DebugJob
    GLBuild --> ReleaseJob
    
    GLExtra --> ExtraJob
    
    LintJob --> FSLint["FSLint Tool"]
    GALint --> FSLint
    
    DebugJob --> DotnetTest["dotnet test"]
    ReleaseJob --> DotnetTest
    ReleaseJob --> DotnetPack["dotnet pack"]
    
    ExtraJob --> CIRunner["ci-runner Project"]
```

Sources: [.gitlab-ci.yml:1-44](), [.github/workflows/lint.yml:1-22]()

---

## GitLab CI Pipeline

The GitLab CI configuration defines a two-stage pipeline: **build** and **extra**. All jobs use the `mcr.microsoft.com/dotnet/sdk:9.0` Docker image and run on runners tagged with `b2r2`.

### Pipeline Structure

**GitLab CI Stage Flow**

```mermaid
graph LR
    Start["Pipeline Triggered"] --> BuildStage["Build Stage"]
    BuildStage --> Lint["lint"]
    BuildStage --> Debug["build-debug"]
    BuildStage --> Release["build-release"]
    
    Lint --> ExtraStage["Extra Stage"]
    Debug --> ExtraStage
    Release --> ExtraStage
    
    ExtraStage --> Extra["extra"]
    Extra --> End["Pipeline Complete"]
```

| Stage | Jobs | Purpose |
|-------|------|---------|
| `build` | `lint`, `build-debug`, `build-release` | Code quality checks, compilation, testing, packaging |
| `extra` | `extra` | Trigger external CI runner for extended tests |

Sources: [.gitlab-ci.yml:1-3]()

### Lint Job

The `lint` job clones the FSLint tool and runs it against the `src/` directory to enforce code quality standards.

**Job Definition:**

```yaml
lint:
    image: mcr.microsoft.com/dotnet/sdk:9.0
    stage: build
    script:
        - git clone --depth 1 https://github.com/B2R2-org/FSLint.git
        - dotnet build FSLint
        - dotnet run --project FSLint/src/FSLint -- src/
    tags:
        - b2r2
```

**Workflow:**
1. Clone FSLint repository (shallow clone with depth 1)
2. Build FSLint from source
3. Execute FSLint against the `src/` directory

Sources: [.gitlab-ci.yml:5-13]()

### Build-Debug Job

The `build-debug` job performs debug configuration builds and executes the test suite.

**Job Definition:**

```yaml
build-debug:
    image: mcr.microsoft.com/dotnet/sdk:9.0
    stage: build
    script:
        - dotnet restore
        - dotnet tool restore
        - dotnet test
    tags:
        - b2r2
```

**Workflow:**
1. Restore NuGet package dependencies via `dotnet restore`
2. Restore .NET local tools via `dotnet tool restore` (loads tools from [.config/dotnet-tools.json:1-20]())
3. Execute all tests in debug configuration via `dotnet test`

Sources: [.gitlab-ci.yml:15-23]()

### Build-Release Job

The `build-release` job builds in release configuration, runs tests, and creates NuGet packages.

**Job Definition:**

```yaml
build-release:
    image: mcr.microsoft.com/dotnet/sdk:9.0
    stage: build
    script:
        - dotnet restore
        - dotnet tool restore
        - dotnet test -c Release
        - dotnet pack -p:PackageVersion=0.0.0-test -c Release -o `pwd`/build/
    tags:
        - b2r2
```

**Workflow:**
1. Restore dependencies and tools
2. Execute tests with release configuration (`-c Release`)
3. Package projects with test version `0.0.0-test`
4. Output packages to `build/` directory

**Package Output:** The `dotnet pack` command generates `.nupkg` files for distribution. The test version `0.0.0-test` is used for CI validation; production releases would use semantic versioning.

Sources: [.gitlab-ci.yml:25-34]()

### Extra Job

The `extra` job triggers an external CI runner hosted in a private GitLab repository for additional validation.

**Job Definition:**

```yaml
extra:
    image: mcr.microsoft.com/dotnet/sdk:9.0
    stage: extra
    script:
        - git clone https://gitlab-ci-token:${CI_JOB_TOKEN}@softsec.kaist.ac.kr:8000/B2R2/ci-runner
        - dotnet run --project ci-runner/CIStarter -- $CI_URL $CI_COMMIT_SHA $CI_COMMIT_REF_NAME "$GITLAB_USER_NAME"
    tags:
        - b2r2
```

**Workflow:**
1. Clone private `ci-runner` repository using GitLab CI job token authentication
2. Execute `CIStarter` project with CI context variables:
   - `CI_URL`: GitLab instance URL
   - `CI_COMMIT_SHA`: Commit hash
   - `CI_COMMIT_REF_NAME`: Branch or tag name
   - `GITLAB_USER_NAME`: Username of committer

This stage likely triggers extended integration tests, performance benchmarks, or other specialized validation not suitable for the main pipeline.

Sources: [.gitlab-ci.yml:36-43]()

---

## GitHub Actions

GitHub Actions provides a lightweight linting workflow that runs on every push to the GitHub repository.

### Lint Workflow

**Workflow Configuration**

```mermaid
graph TB
    Push["Push to GitHub"] --> Trigger["Trigger: on push"]
    Trigger --> Checkout["Checkout Code<br/>actions/checkout@v4"]
    Checkout --> Setup["Setup .NET 9.0.x<br/>actions/setup-dotnet@v4"]
    Setup --> Clone["Clone FSLint<br/>--depth 1"]
    Clone --> Build["Build FSLint<br/>dotnet build"]
    Build --> Lint["Run FSLint<br/>dotnet run -- src/"]
    Lint --> Complete["Workflow Complete"]
```

**Workflow Definition:**

```yaml
name: lint

on: push

jobs:
  linting:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
    - uses: actions/checkout@v4
    - name: Setup .NET
      uses: actions/setup-dotnet@v4
      with:
        dotnet-version: 9.0.x
    - name: Lint files
      run: |
        git clone --depth 1 https://github.com/B2R2-org/FSLint.git
        dotnet build FSLint
        dotnet run --project FSLint/src/FSLint -- src/
```

**Key Properties:**
- **Trigger**: Runs on every push
- **Runner**: `ubuntu-latest` with 60-minute timeout
- **Parallel Execution**: Executes independently of GitLab CI

The GitHub Actions workflow mirrors the GitLab `lint` job, ensuring code quality checks occur even for developers who interact primarily with the GitHub mirror.

Sources: [.github/workflows/lint.yml:1-22]()

---

## Code Quality Tools

### FSLint

FSLint is B2R2's F#-specific linting tool that enforces code style and quality standards. It is hosted at `https://github.com/B2R2-org/FSLint`.

**Integration Points:**
- GitLab CI `lint` job: [.gitlab-ci.yml:9-11]()
- GitHub Actions `linting` job: [.github/workflows/lint.yml:18-21]()

**Execution Pattern:**
```bash
git clone --depth 1 https://github.com/B2R2-org/FSLint.git
dotnet build FSLint
dotnet run --project FSLint/src/FSLint -- src/
```

The tool is built from source in each CI run to ensure the latest linting rules are applied.

### Local Tool Configuration

The `.config/dotnet-tools.json` file defines .NET local tools available to developers and CI pipelines.

**Tool Manifest:**

| Tool | Version | Commands | Purpose |
|------|---------|----------|---------|
| `fsdocs-tool` | 20.0.1 | `fsdocs` | Documentation generation for F# projects |
| `b2r2.fslint` | 0.1.0 | `fslint` | Local installation of FSLint for development |

**Configuration:**
```json
{
  "version": 1,
  "isRoot": true,
  "tools": {
    "fsdocs-tool": {
      "version": "20.0.1",
      "commands": ["fsdocs"],
      "rollForward": false
    },
    "b2r2.fslint": {
      "version": "0.1.0",
      "commands": ["fslint"],
      "rollForward": false
    }
  }
}
```

These tools are restored via `dotnet tool restore` in both `build-debug` and `build-release` jobs.

Sources: [.config/dotnet-tools.json:1-20]()

---

## Build Artifacts

### Package Generation

The `build-release` job generates NuGet packages for distribution:

**Command:**
```bash
dotnet pack -p:PackageVersion=0.0.0-test -c Release -o `pwd`/build/
```

**Parameters:**
- `-p:PackageVersion=0.0.0-test`: Sets package version (test version for CI)
- `-c Release`: Release configuration with optimizations
- `-o \`pwd\`/build/`: Output directory for `.nupkg` files

The generated packages are stored in the `build/` directory, which is excluded from version control via [.gitignore:24]().

Sources: [.gitlab-ci.yml:32](), [.gitignore:24]()

---

## CI Environment Variables

GitLab CI provides several environment variables used by the pipeline:

| Variable | Usage | Job |
|----------|-------|-----|
| `CI_JOB_TOKEN` | Authenticate to private GitLab repository | `extra` |
| `CI_URL` | Pass GitLab instance URL to CI runner | `extra` |
| `CI_COMMIT_SHA` | Pass commit hash to CI runner | `extra` |
| `CI_COMMIT_REF_NAME` | Pass branch/tag name to CI runner | `extra` |
| `GITLAB_USER_NAME` | Pass committer username to CI runner | `extra` |

These variables enable the external CI runner to track and report on specific commits and branches.

Sources: [.gitlab-ci.yml:40-41]()

---

## Summary

The B2R2 CI/CD pipeline provides comprehensive automation:

1. **Code Quality**: FSLint enforced on both GitLab CI and GitHub Actions
2. **Testing**: Debug and release configuration tests via `dotnet test`
3. **Packaging**: NuGet package generation for distribution
4. **Extended Validation**: External CI runner for specialized tests

All jobs use .NET SDK 9.0 and run in isolated Docker containers, ensuring consistent build environments across all pipeline executions.