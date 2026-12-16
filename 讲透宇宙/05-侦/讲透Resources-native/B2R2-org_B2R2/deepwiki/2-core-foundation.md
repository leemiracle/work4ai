<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 2 Core Foundation · fetched 2026-11-16 -->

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

