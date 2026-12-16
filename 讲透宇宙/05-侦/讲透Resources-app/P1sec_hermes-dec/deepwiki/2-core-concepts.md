<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/opcodes_table.html](docs/opcodes_table.html)

</details>



## Purpose and Scope

This page explains the fundamental concepts required to understand `hermes-dec` and the Hermes bytecode format it processes. It covers what Hermes bytecode is, why it exists, its basic structure, and the versioning challenges that `hermes-dec` addresses. 

For detailed information about specific topics, see:
- [Hermes Bytecode Format](#2.1) for in-depth file structure details.
- [Bytecode Versions and Evolution](#2.2) for version-specific changes.
- [Instruction Set Overview](#2.3) for instruction categories and operand types.

## What is Hermes Bytecode?

Hermes is a JavaScript virtual machine optimized for React Native applications. Instead of executing JavaScript source code directly, Hermes compiles JavaScript into a binary bytecode format (HBC) that can be executed more efficiently on mobile devices [README.md:1-7]().

```mermaid
graph LR
    JS["JavaScript Source<br/>.js files"]
    HERMESC["hermesc<br/>Compiler"]
    HBC["Hermes Bytecode<br/>index.android.bundle<br/>.hbc file"]
    HERMESVM["Hermes VM<br/>Runtime"]
    
    JS -->|"Compile"| HERMESC
    HERMESC -->|"Generates"| HBC
    HBC -->|"Execute"| HERMESVM
```

**Key characteristics:**
- **Binary format**: Not human-readable, unlike minified JavaScript [README.md:24-25]().
- **Magic header**: `0x1F1903C103BC1FC6` (encoded form of "Ἑρμῆ", Greek for Hermes).
- **Versioned**: The bytecode format evolves with Hermes VM releases [README.md:7-11]().
- **Embedded in APKs**: Typically located at `assets/index.android.bundle` in React Native Android apps [README.md:17-22]().

Sources: [README.md:1-25]()

## HBC File Structure Overview

An HBC file consists of multiple sections laid out sequentially. The `HBCReader` class in `hermes-dec` parses these sections in order.

```mermaid
graph TB
    subgraph "HBC File Layout"
        MAGIC["Magic Number<br/>0x1F1903C103BC1FC6"]
        HEADER["BytecodeFileHeader<br/>version, functionCount,<br/>stringCount, etc."]
        FUNCTBL["Function Headers<br/>SmallFunctionHeader[]<br/>or LargeFunctionHeader[]"]
        STRKIND["String Kind Entries<br/>Run-length encoded"]
        IDHASH["Identifier Hashes<br/>uint32[]"]
        STRTBL["String Tables<br/>small_string_table<br/>overflow_string_table<br/>string_storage"]
        ARRAYS["Literal Arrays<br/>SLP format"]
        BIGINT["BigInt Table<br/>(version >= 87)"]
        REGEXP["RegExp Table<br/>& Storage"]
        CJS["CJS Modules"]
        DEBUG["Debug Information<br/>Optional"]
        FOOTER["SHA-1 Footer<br/>(version >= 75)"]
    end
    
    MAGIC --> HEADER
    HEADER --> FUNCTBL
    FUNCTBL --> STRKIND
    STRKIND --> IDHASH
    IDHASH --> STRTBL
    STRTBL --> ARRAYS
    ARRAYS --> BIGINT
    BIGINT --> REGEXP
    REGEXP --> CJS
    CJS --> DEBUG
    DEBUG --> FOOTER
```

The `HBCReader` processes these sections sequentially. For details on the internal implementation of these parsing steps, see [Hermes Bytecode Format](#2.1).

Sources: [README.md:17-22](), [docs/opcodes_table.html:23-38]()

## Bytecode Versioning

One of the most critical aspects of Hermes bytecode is that **the format changes between versions**. The bytecode version number is stored in the file header and determines which fields exist in structures and how instructions are encoded [README.md:7-11]().

### Version Timeline

```mermaid
graph LR
    V51["v0.0.1<br/>HBC 51<br/>Pre-release"]
    V58["v0.0.2<br/>HBC 58<br/>Pre-release"]
    V59["v0.1.0<br/>HBC 59<br/>Public release<br/>July 2019"]
    V84["v0.8.1<br/>HBC 84<br/>Function sources"]
    V87["v0.11.0<br/>HBC 87<br/>BigInt support"]
    V95["v0.12.0<br/>HBC 95<br/>Latest"]
    
    V51 --> V58 --> V59 --> V84 --> V87 --> V95
```

### Version-Dependent Opcodes

The instruction set is highly volatile. For example, the `Add` instruction's opcode value shifts as the VM evolves:

| Instruction | Version 51-76 | Version 83-92 | Version 95-99 |
|-------------|---------------|---------------|---------------|
| `Add`       | `21`          | `22`          | `30`          |

For a comprehensive history of these changes, see [Bytecode Versions and Evolution](#2.2).

Sources: [README.md:7-11](), [docs/opcodes_table.html:40-75]()

## Instructions and Operands

Hermes bytecode consists of instructions that operate on registers (not a stack-based VM). Each instruction has an opcode and zero or more operands.

### Instruction Format

```mermaid
graph LR
    INSTR["Instruction"]
    OPCODE["Opcode<br/>1 byte<br/>e.g., 0x21 = Add"]
    OP1["Operand 1<br/>e.g., Reg8<br/>Destination"]
    OP2["Operand 2<br/>e.g., Reg8<br/>Source 1"]
    OP3["Operand 3<br/>e.g., Reg8<br/>Source 2"]
    
    INSTR --> OPCODE
    INSTR --> OP1
    INSTR --> OP2
    INSTR --> OP3
```

### Instruction Categories

```mermaid
graph TB
    INSTRUCTIONS["Hermes Instructions"]
    
    ARITHMETIC["Arithmetic<br/>Add, Sub, Mul, Div"]
    CONTROL["Control Flow<br/>Jmp, Ret, Throw"]
    FUNCTION["Function Operations<br/>Call, CreateClosure"]
    OBJECT["Object Operations<br/>GetById, PutById"]
    SPECIAL["Special<br/>LoadConstString, CreateRegExp"]
    
    INSTRUCTIONS --> ARITHMETIC
    INSTRUCTIONS --> CONTROL
    INSTRUCTIONS --> FUNCTION
    INSTRUCTIONS --> OBJECT
    INSTRUCTIONS --> SPECIAL
```

For a detailed breakdown of operand types (like `Reg8`, `UInt32`, `Addr8`) and the full instruction set, see [Instruction Set Overview](#2.3).

Sources: [docs/opcodes_table.html:40-88]()

## The Role of hermes-dec

`hermes-dec` provides three levels of analysis for HBC files [README.md:74-91]():

1.  **File inspection** (`hbc-file-parser`): Displays headers, counts, and metadata.
2.  **Disassembly** (`hbc-disassembler`): Converts bytecode to assembly-like text (`.hasm`).
3.  **Decompilation** (`hbc-decompiler`): Reconstructs JavaScript-like pseudo-code.

```mermaid
graph LR
    HBC["HBC File<br/>index.android.bundle"]
    
    INSPECT["hbc-file-parser"]
    META["Metadata Output"]
    
    DISASM["hbc-disassembler"]
    ASM[".hasm File"]
    
    DECOMPILE["hbc-decompiler"]
    PSEUDO[".js Pseudo-code"]
    
    HBC --> INSPECT
    INSPECT --> META
    
    HBC --> DISASM
    DISASM --> ASM
    
    HBC --> DECOMPILE
    DECOMPILE --> PSEUDO
```

Sources: [README.md:74-91]()

---

