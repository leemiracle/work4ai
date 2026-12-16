<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 1 Overview · fetched 2026-11-16 -->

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

