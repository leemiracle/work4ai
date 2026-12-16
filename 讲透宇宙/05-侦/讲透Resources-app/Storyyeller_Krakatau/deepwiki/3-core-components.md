<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/classfile/attrs.rs](src/lib/classfile/attrs.rs)
- [src/lib/disassemble/disassembler.rs](src/lib/disassemble/disassembler.rs)
- [src/lib/disassemble/flags.rs](src/lib/disassemble/flags.rs)
- [src/main.rs](src/main.rs)

</details>



This document provides an overview of the main functional components that make up Krakatau's bytecode manipulation capabilities. It covers the primary subsystems responsible for disassembly, assembly, command-line interface, and file I/O operations.

For detailed information about the assembly language syntax, see [Assembly Language Specification](#5). For internal architecture details including class file parsing and constant pool management, see [Internal Architecture](#6).

## Component Overview

Krakatau's core architecture consists of four primary components that work together to provide Java bytecode manipulation capabilities:

```mermaid
graph TB
    subgraph "Core Components"
        CLI["Command Line Interface<br/>main.rs"]
        DIS["Disassembler<br/>dis_main.rs<br/>disassemble/"]
        ASM["Assembler<br/>ass_main.rs<br/>assemble/"]
        IO["File I/O Layer<br/>file_input_util.rs<br/>file_output_util.rs"]
    end
    
    subgraph "Data Processing"
        CF["Class File Parsing<br/>classfile/"]
        ATTRS["Attribute Handling<br/>attrs.rs"]
        FLAGS["Access Flags<br/>flags.rs"]
    end
    
    CLI --> DIS
    CLI --> ASM
    DIS --> IO
    ASM --> IO
    DIS --> CF
    ASM --> CF
    CF --> ATTRS
    DIS --> FLAGS
    
    subgraph "External Formats"
        CLASS[".class files"]
        JASM[".j assembly files"]
        ARCH[".jar/.zip archives"]
    end
    
    IO --> CLASS
    IO --> JASM
    IO --> ARCH
```

**Sources:** [src/main.rs:1-53](), [src/lib/disassemble/disassembler.rs:1-922](), [src/lib/disassemble/flags.rs:1-148](), [src/lib/classfile/attrs.rs:1-467]()

## Disassembler Component

The disassembler converts Java bytecode (`.class` files) into human-readable assembly syntax (`.j` files). The core implementation is built around the `Disassembler` struct and supporting modules.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `disassemble()` | Main entry point function | [src/lib/disassemble/disassembler.rs:875-921]() |
| `DisassemblerOptions` | Configuration for disassembly behavior | [src/lib/disassemble/disassembler.rs:28-31]() |
| `Disassembler` struct | Core disassembly logic and output formatting | [src/lib/disassemble/disassembler.rs:33-873]() |
| `Flags` module | Access flag formatting | [src/lib/disassemble/flags.rs:119-147]() |

### Processing Pipeline

```mermaid
flowchart TD
    INPUT["Class File Input"]
    PARSE["RefPrinter Setup<br/>Constant Pool Resolution"]
    CONFIG["DisassemblerOptions<br/>roundtrip mode"]
    
    subgraph "Disassembler Processing"
        HEADER["Class Header<br/>.version, .class, .super"]
        FIELDS["Field Processing<br/>field() method"]
        METHODS["Method Processing<br/>method() method"]
        ATTRS["Attribute Processing<br/>attr() method"]
        CODE["Code Attribute<br/>code() method"]
        CONSTS["Constant Definitions<br/>print_const_defs()"]
    end
    
    OUTPUT[".j Assembly Output"]
    
    INPUT --> PARSE
    INPUT --> CONFIG
    PARSE --> HEADER
    CONFIG --> HEADER
    HEADER --> FIELDS
    FIELDS --> METHODS
    METHODS --> ATTRS
    ATTRS --> CODE
    CODE --> CONSTS
    CONSTS --> OUTPUT
```

The disassembler handles complex structures including:
- **Bytecode instructions** with proper formatting in `instr()` method [src/lib/disassemble/disassembler.rs:360-602]()
- **Stack map frames** for verification info [src/lib/disassemble/disassembler.rs:305-353]()
- **Exception handlers** and control flow [src/lib/disassemble/disassembler.rs:291-303]()
- **Annotations** and metadata [src/lib/disassemble/disassembler.rs:651-734]()

**Sources:** [src/lib/disassemble/disassembler.rs:1-922](), [src/lib/disassemble/flags.rs:1-148]()

## Assembler Component

The assembler performs the reverse operation, converting `.j` assembly files back into Java bytecode (`.class` files). While the assembler implementation files are not shown in the provided content, the architecture indicates it follows a similar modular design.

### Key Responsibilities

- **Parsing** assembly syntax from `.j` files
- **Constant pool building** and reference resolution
- **Bytecode generation** with proper instruction encoding
- **Binary output** in Java class file format

**Sources:** [src/main.rs:4,15-16,29,36]()

## Command Line Interface

The CLI provides the main entry point for Krakatau operations through the `krak2` binary. It uses the `clap` crate for argument parsing and supports multiple subcommands.

### CLI Structure

```mermaid
graph TD
    MAIN["main()<br/>Thread with 256MB stack"]
    REAL["real_main()<br/>CLI parsing and dispatch"]
    
    subgraph "Command Parsing"
        CLI_STRUCT["Cli struct<br/>clap::Parser"]
        COMMAND["Command enum<br/>Asm | Dis"]
    end
    
    subgraph "Command Execution"
        ASM_MAIN["assembler_main()<br/>AssemblerCli"]
        DIS_MAIN["disassembler_main()<br/>DisassemblerCli"]
    end
    
    MAIN --> REAL
    REAL --> CLI_STRUCT
    CLI_STRUCT --> COMMAND
    COMMAND -->|"Command::Asm"| ASM_MAIN
    COMMAND -->|"Command::Dis"| DIS_MAIN
```

### Implementation Details

The CLI implementation includes:
- **Stack size management** with 256MB thread stack [src/main.rs:48-50]()
- **Error handling** with exit code propagation [src/main.rs:39-45]()
- **Subcommand dispatch** to appropriate main functions [src/main.rs:35-37]()

**Sources:** [src/main.rs:1-53]()

## File I/O Layer

The file I/O layer handles reading and writing various file formats including individual files, archives, and directory structures. It provides format detection and appropriate handling for each file type.

### Supported Formats

| Format | Extension | Purpose |
|--------|-----------|---------|
| Java Class Files | `.class` | Compiled Java bytecode |
| Assembly Files | `.j` | Krakatau assembly syntax |
| JAR Archives | `.jar` | Java archive format |
| ZIP Archives | `.zip` | Generic archive format |

### I/O Architecture

```mermaid
flowchart LR
    subgraph "Input Processing"
        READ["read_files()"]
        DETECT["Extension Detection<br/>.class, .jar, .zip, .j"]
        ARCHIVE["Archive Handling<br/>ZIP extraction"]
        DIRECT["Direct FileRead<br/>UTF-8 conversion"]
    end
    
    subgraph "Output Processing"
        WRITER["Writer enum"]
        DIR["Directory Output"]
        SINGLE["Single File"]
        MERGED["Merged Output"]
        ARCH_OUT["Archive Creation"]
    end
    
    READ --> DETECT
    DETECT --> ARCHIVE
    DETECT --> DIRECT
    WRITER --> DIR
    WRITER --> SINGLE
    WRITER --> MERGED
    WRITER --> ARCH_OUT
```

**Sources:** [src/main.rs:6-7]() (file module references)

## Component Interactions

The core components work together through well-defined interfaces to provide the complete bytecode manipulation pipeline:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant IO as "File I/O Layer"
    participant DIS as "Disassembler"
    participant ASM as "Assembler"
    participant CF as "Class File Parser"
    
    CLI->>IO: read_files()
    IO->>CF: Parse .class files
    CF->>DIS: Parsed class data
    DIS->>DIS: disassemble()
    DIS->>IO: Write .j files
    
    Note over CLI,CF: Assembly Direction
    CLI->>IO: read_files()
    IO->>ASM: Parse .j files
    ASM->>CF: Generate class data
    CF->>IO: Write .class files
```

### Key Integration Points

- **Configuration flow** from CLI options to component-specific settings
- **Error propagation** through Result types and error handling
- **Data transformation** between binary and text formats
- **Resource management** for file handles and memory allocation

**Sources:** [src/main.rs:33-46](), [src/lib/disassemble/disassembler.rs:875-921]()

---

