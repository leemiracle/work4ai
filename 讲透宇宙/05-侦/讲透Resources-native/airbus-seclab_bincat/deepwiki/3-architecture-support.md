<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 3 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocaml/src/disassembly/armv7.ml](ocaml/src/disassembly/armv7.ml)
- [ocaml/src/disassembly/armv8A.ml](ocaml/src/disassembly/armv8A.ml)
- [ocaml/src/disassembly/core_x86.ml](ocaml/src/disassembly/core_x86.ml)
- [ocaml/src/disassembly/decodeutils.ml](ocaml/src/disassembly/decodeutils.ml)
- [ocaml/src/disassembly/powerpcImports.ml](ocaml/src/disassembly/powerpcImports.ml)
- [ocaml/src/disassembly/riscVImports.ml](ocaml/src/disassembly/riscVImports.ml)
- [ocaml/src/disassembly/risc_v.ml](ocaml/src/disassembly/risc_v.ml)
- [ocaml/src/disassembly/x64Imports.ml](ocaml/src/disassembly/x64Imports.ml)

</details>



## Purpose and Scope

This page describes BinCAT's multi-architecture support system, which enables binary analysis across different processor architectures including x86/x64, ARM (ARMv7/ARMv8), PowerPC, and RISC-V. The architecture support framework provides a unified interface for instruction decoding, register modeling, and calling convention handling while maintaining architecture-specific semantics.

For information about the core abstract interpretation engine that processes the decoded instructions, see [Core Analysis Engine](#2). For details about configuration of architecture-specific analysis parameters, see [Configuration System](#5).

## Architecture Support Framework

BinCAT implements architecture support through a modular decoder framework where each architecture provides a standardized interface while maintaining its specific instruction semantics and register models.

### Decoder Module Structure

```mermaid
graph TB
    subgraph "Architecture Interface"
        Make["Make(Domain)(Stubs)"]
        CtxType["ctx_t type"]
        State["state record"]
        Decode["decode function"]
    end
    
    subgraph "x86/x64 Implementation"
        X86Make["core_x86.Make"]
        X86Ctx["ictx_t (segmentation)"]
        X86State["x86 state"]
        X86Decode["x86 instruction decode"]
    end
    
    subgraph "ARM Implementation" 
        ARMv7Make["armv7.Make"]
        ARMv8Make["armv8A.Make"]
        ARMCtx["unit ctx_t"]
        ARMState["ARM state"]
        ARMDecode["ARM instruction decode"]
    end
    
    subgraph "RISC-V Implementation"
        RVMake["risc_v.Make(Isa)"]
        RVCtx["unit ctx_t"]
        RVState["RISC-V state"]
        RVDecode["RISC-V instruction decode"]
    end
    
    subgraph "PowerPC Implementation"
        PPCMake["powerpc.Make"]
        PPCCtx["unit ctx_t"]
        PPCState["PowerPC state"]
        PPCDecode["PowerPC instruction decode"]
    end
    
    Make --> X86Make
    Make --> ARMv7Make
    Make --> ARMv8Make
    Make --> RVMake
    Make --> PPCMake
    
    CtxType --> X86Ctx
    CtxType --> ARMCtx
    CtxType --> RVCtx
    CtxType --> PPCCtx
    
    State --> X86State
    State --> ARMState
    State --> RVState
    State --> PPCState
    
    Decode --> X86Decode
    Decode --> ARMDecode
    Decode --> RVDecode
    Decode --> PPCDecode
```

Each architecture decoder implements the same functor signature `Make(Domain: Domain.T)(Stubs: Stubs.T)` but provides architecture-specific implementations of instruction parsing, register modeling, and semantic translation to the intermediate language.

Sources: [ocaml/src/disassembly/armv7.ml:24-25](), [ocaml/src/disassembly/armv8A.ml:25-26](), [ocaml/src/disassembly/core_x86.ml:148-149](), [ocaml/src/disassembly/risc_v.ml:31-32]()

### Common Decoder Infrastructure

```mermaid
graph LR
    subgraph "Shared Utilities"
        DecodeUtils["decodeutils.ml"]
        Constants["const, const1, const0"]
        SignExt["sign_extension"]
        Carry["carry_stmts"]
        Overflow["overflow_stmts"]
        MSB["msb_expr, msb_reg"]
    end
    
    subgraph "Architecture Decoders"
        X86["core_x86.ml"]
        ARM7["armv7.ml"] 
        ARM8["armv8A.ml"]
        RISCV["risc_v.ml"]
        PPC["powerpc.ml"]
    end
    
    DecodeUtils --> X86
    DecodeUtils --> ARM7
    DecodeUtils --> ARM8
    DecodeUtils --> RISCV
    DecodeUtils --> PPC
    
    Constants --> X86
    Constants --> ARM7
    Constants --> ARM8
    Constants --> RISCV
    
    SignExt --> ARM7
    SignExt --> ARM8
    SignExt --> RISCV
    
    Carry --> X86
    Carry --> ARM7
    Carry --> ARM8
    
    Overflow --> X86
    Overflow --> ARM7
    Overflow --> ARM8
```

The `decodeutils.ml` module provides common functionality used across all architecture decoders, including constant generation, sign extension, and flag computation utilities.

Sources: [ocaml/src/disassembly/decodeutils.ml:8-16](), [ocaml/src/disassembly/decodeutils.ml:41-52](), [ocaml/src/disassembly/decodeutils.ml:66-91]()

## Instruction Processing Pipeline

### Decode to Intermediate Language

```mermaid
graph TD
    subgraph "Input"
        Binary["Binary Instructions"]
        Buffer["Instruction Buffer"]
        Address["Current Address"]
    end
    
    subgraph "Architecture Decoder"
        Parse["Instruction Parsing"]
        Fields["Field Extraction"]
        Semantics["Semantic Translation"]
    end
    
    subgraph "Intermediate Language"
        Stmts["Asm.stmt list"]
        Set["Set operations"]
        BinOp["Binary operations"]
        Jmp["Control flow"]
        Call["Function calls"]
    end
    
    subgraph "Analysis Engine"
        CFA["Control Flow Automaton"]
        Domain["Abstract Domains"]
        Fixpoint["Fixpoint Iteration"]
    end
    
    Binary --> Buffer
    Buffer --> Parse
    Address --> Parse
    
    Parse --> Fields
    Fields --> Semantics
    
    Semantics --> Stmts
    Stmts --> Set
    Stmts --> BinOp
    Stmts --> Jmp
    Stmts --> Call
    
    Set --> CFA
    BinOp --> CFA
    Jmp --> CFA
    Call --> CFA
    
    CFA --> Domain
    Domain --> Fixpoint
```

Each architecture decoder transforms native instructions into a common intermediate language (`Asm.stmt`) that the analysis engine can process uniformly across architectures.

Sources: [ocaml/src/disassembly/armv7.ml:316-333](), [ocaml/src/disassembly/armv8A.ml:187-190](), [ocaml/src/disassembly/risc_v.ml:235-238]()

### Register and Flag Modeling

| Architecture | Register Model | Flag Handling | Special Features |
|--------------|----------------|---------------|------------------|
| x86/x64 | `register_tbl` hash table | Individual flag registers (`fcf`, `fzf`, `fsf`, etc.) | Segment registers, REX prefixes |
| ARMv7 | Named registers (`r0`-`r15`, `sp`, `lr`, `pc`) | Condition flags (`nflag`, `zflag`, `cflag`, `vflag`) | Thumb mode support, IT state |
| ARMv8-A | 64-bit registers (`x0`-`x30`, `sp`, `xzr`) | NZCV flags | Zero register handling, 32/64-bit operations |
| RISC-V | `x0`-`x31` with ABI names | No architectural flags | Hardware zero register (`x0`) |
| PowerPC | `r0`-`r31`, condition register | Condition register fields | Link register, count register |

Sources: [ocaml/src/disassembly/core_x86.ml:158-177](), [ocaml/src/disassembly/armv7.ml:38-63](), [ocaml/src/disassembly/armv8A.ml:38-77](), [ocaml/src/disassembly/risc_v.ml:70-108]()

## Architecture-Specific Implementation

### x86/x64 Architecture Support

```mermaid
graph TB
    subgraph "x86 Core Module"
        CoreX86["core_x86.Make"]
        X86Arch["X86(Domain)(Stubs)"]
        X64Arch["X64(Domain)(Stubs)"]
    end
    
    subgraph "x86 Features"
        Segmentation["Segment Management"]
        GDT["GDT/LDT Tables"]
        REXPrefix["REX Prefix Handling"]
        Operands["Operand Size Control"]
    end
    
    subgraph "x86 Registers"
        GPR["General Purpose (eax-edi)"]
        Flags["EFLAGS Components"]
        Segment["Segment Registers (cs,ds,ss,es,fs,gs)"]
        XMM["XMM Registers (xmm0-xmm7)"]
    end
    
    subgraph "x64 Extensions"
        ExtRegs["Extended Registers (r8-r15)"]
        ExtXMM["Extended XMM (xmm8-xmm15)"]
        WideOps["64-bit Operations"]
        FSGSBase["FS/GS Base Registers"]
    end
    
    CoreX86 --> X86Arch
    CoreX86 --> X64Arch
    
    X86Arch --> Segmentation
    X86Arch --> GPR
    X86Arch --> Flags
    X86Arch --> Segment
    X86Arch --> XMM
    
    X64Arch --> REXPrefix
    X64Arch --> ExtRegs
    X64Arch --> ExtXMM
    X64Arch --> WideOps
    X64Arch --> FSGSBase
```

The x86/x64 implementation in `core_x86.ml` provides the most complex architecture support due to legacy compatibility requirements and segmentation features.

Sources: [ocaml/src/disassembly/core_x86.ml:148-226](), [ocaml/src/disassembly/core_x86.ml:229-335]()

### ARM Architecture Variants

```mermaid
graph LR
    subgraph "ARMv7 (32-bit)"
        ARMv7["armv7.ml"]
        ARM32Regs["r0-r15 (32-bit)"]
        ThumbMode["Thumb Support"]
        ITState["IT State Tracking"]
        ARMFlags["NZCV Flags"]
    end
    
    subgraph "ARMv8-A (64-bit)"
        ARMv8["armv8A.ml"]
        ARM64Regs["x0-x30 (64-bit)"]
        WReg["w0-w30 (32-bit views)"]
        ZeroReg["XZR/WZR Zero Register"]
        SIMD["Q0-Q31 SIMD Registers"]
    end
    
    subgraph "Common ARM Features"
        CondExec["Conditional Execution"]
        LoadStore["Load/Store Architecture"]
        Barrel["Barrel Shifter"]
        AAPCS["AAPCS Calling Convention"]
    end
    
    ARMv7 --> CondExec
    ARMv7 --> LoadStore
    ARMv7 --> Barrel
    ARMv7 --> AAPCS
    
    ARMv8 --> LoadStore
    ARMv8 --> AAPCS
```

ARM support is split between ARMv7 (32-bit) and ARMv8-A (64-bit) implementations, each handling their respective instruction sets and register models.

Sources: [ocaml/src/disassembly/armv7.ml:35-84](), [ocaml/src/disassembly/armv8A.ml:35-163]()

### RISC-V Implementation

```mermaid
graph TB
    subgraph "RISC-V Module Structure"
        RVMake["risc_v.Make(Isa)"]
        I32["I32 (32-bit ISA)"]
        I64["I64 (64-bit ISA)"]
    end
    
    subgraph "Instruction Types"
        RType["R-type (Register-Register)"]
        IType["I-type (Immediate)"]
        SType["S-type (Store)"]
        BType["B-type (Branch)"]
        UType["U-type (Upper Immediate)"]
        JType["J-type (Jump)"]
    end
    
    subgraph "RISC-V Features"
        RegFile["x0-x31 Register File"]
        ZeroReg["x0 Hardware Zero"]
        ABI["Standard ABI Names"]
        SimpleFlags["No Architectural Flags"]
    end
    
    RVMake --> I32
    RVMake --> I64
    
    I32 --> RType
    I32 --> IType
    I32 --> SType
    I32 --> BType
    I32 --> UType
    I32 --> JType
    
    I64 --> RType
    I64 --> IType
    I64 --> SType
    I64 --> BType
    I64 --> UType
    I64 --> JType
    
    RType --> RegFile
    IType --> RegFile
    SType --> RegFile
    BType --> RegFile
    UType --> RegFile
    JType --> RegFile
    
    RegFile --> ZeroReg
    RegFile --> ABI
    RegFile --> SimpleFlags
```

RISC-V implementation follows the ISA specification closely with parameterized support for both RV32I and RV64I base integer instruction sets.

Sources: [ocaml/src/disassembly/risc_v.ml:25-32](), [ocaml/src/disassembly/risc_v.ml:114-174]()

## Calling Conventions and Import Management

### Import Module Architecture

```mermaid
graph TD
    subgraph "Import Modules"
        X86Imports["x86Imports.ml"]
        X64Imports["x64Imports.ml"] 
        ARMv7Imports["armv7Imports.ml"]
        ARMv8Imports["armv8aImports.ml"]
        RVImports["riscVImports.ml"]
        PPCImports["powerpcImports.ml"]
    end
    
    subgraph "Calling Convention Support"
        STDCALL["STDCALL (x86)"]
        SYSV["System V ABI (x64)"]
        MS["Microsoft x64"]
        AAPCS["AAPCS (ARM)"]
        RISCVI["RISC-V Integer ABI"]
        SVR["SVR4 (PowerPC)"]
    end
    
    subgraph "Import Management"
        ImportTbl["Config.import_tbl"]
        Rules["Tainting/Typing Rules"]
        Stubs["Function Stubs"]
        Prologue["Function Prologue"]
        Epilogue["Function Epilogue"]
    end
    
    X86Imports --> STDCALL
    X64Imports --> SYSV
    X64Imports --> MS
    ARMv7Imports --> AAPCS
    ARMv8Imports --> AAPCS
    RVImports --> RISCVI
    PPCImports --> SVR
    
    STDCALL --> ImportTbl
    SYSV --> ImportTbl
    MS --> ImportTbl
    AAPCS --> ImportTbl
    RISCVI --> ImportTbl
    SVR --> ImportTbl
    
    ImportTbl --> Rules
    ImportTbl --> Stubs
    ImportTbl --> Prologue
    ImportTbl --> Epilogue
```

Each architecture provides import management modules that handle calling conventions, function stubs, and library interface modeling specific to that architecture's ABI.

Sources: [ocaml/src/disassembly/x64Imports.ml:30-82](), [ocaml/src/disassembly/riscVImports.ml:28-53](), [ocaml/src/disassembly/powerpcImports.ml:72-96]()

### Calling Convention Implementations

| Architecture | Module | Convention | Argument Registers | Return Register | Stack Management |
|--------------|--------|------------|-------------------|-----------------|------------------|
| x86 | `x86Imports.ml` | STDCALL | Stack-based | `eax` | Callee cleanup |
| x64 | `x64Imports.ml` | System V | `rdi`, `rsi`, `rdx`, `rcx`, `r8`, `r9` | `rax` | Caller cleanup |
| x64 | `x64Imports.ml` | Microsoft | `rcx`, `rdx`, `r8`, `r9` | `rax` | Caller cleanup |
| ARM | `armv7Imports.ml` | AAPCS | `r0`-`r3` | `r0` | Mixed |
| RISC-V | `riscVImports.ml` | Integer ABI | `x10`-`x17` | `x1` | Caller cleanup |
| PowerPC | `powerpcImports.ml` | SVR4 | `r3`-`r10` | `r3` | Caller cleanup |

Sources: [ocaml/src/disassembly/x64Imports.ml:33-64](), [ocaml/src/disassembly/riscVImports.ml:31-47](), [ocaml/src/disassembly/powerpcImports.ml:74-88]()

---

