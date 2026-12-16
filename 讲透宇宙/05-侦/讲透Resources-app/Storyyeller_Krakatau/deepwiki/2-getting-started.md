<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This document provides a practical guide to installing and using Krakatau v2 for Java bytecode manipulation. It covers installation procedures, basic command-line usage, and common workflows for disassembling and assembling Java class files.

For detailed information about the assembly language syntax, see [Assembly Language Specification](#5). For advanced parsing and internal architecture details, see [Internal Architecture](#6).

## Purpose and Installation

Krakatau v2 is a Java bytecode manipulation toolkit that converts between binary `.class` files and human-readable `.j` assembly files. The primary tool is the `krak2` binary which provides disassembly and assembly operations through a command-line interface.

### Installation Requirements

Krakatau requires Rust and Cargo to build from source. The installation process involves:

```bash
# Install Rust and Cargo from https://www.rust-lang.org/tools/install
git clone <repository>
cargo build --release
```

The build process produces the `krak2` binary in `target/release/krak2`, which serves as the main entry point for all operations.

Sources: [README.md:7-9](), [Cargo.toml:19-21]()

## Command Line Interface Structure

The `krak2` binary uses a subcommand-based interface implemented with the clap argument parser. The main command structure follows this pattern:

```mermaid
graph TD
    KRAK2["krak2 (main binary)"]
    ASM_CMD["asm (assembler subcommand)"]
    DIS_CMD["dis (disassembler subcommand)"]
    
    KRAK2 --> ASM_CMD
    KRAK2 --> DIS_CMD
    
    ASM_CMD --> ASM_OPTS["AssemblerCli options<br/>--out, input files"]
    DIS_CMD --> DIS_OPTS["DisassemblerCli options<br/>--out, --roundtrip, input files"]
```

**CLI Command Structure Implementation**

The command parsing is handled by the `Cli` struct and `Command` enum, which route to either `assembler_main` or `disassembler_main` functions based on the subcommand.

Sources: [src/main.rs:20-31](), [src/main.rs:33-46]()

## Basic Usage Patterns

### File Format Support

Krakatau handles multiple input and output formats automatically based on file extensions:

| Input Format | Extension | Processing |
|--------------|-----------|------------|
| Java Class File | `.class` | Direct binary parsing |
| JAR Archive | `.jar` | Extract and process all `.class` files |
| ZIP Archive | `.zip` | Extract and process all `.class` files |
| Assembly File | `.j` | Text-based assembly parsing |

| Output Format | Extension | Behavior |
|---------------|-----------|----------|
| Directory | (directory path) | Individual files in directory structure |
| JAR Archive | `.jar` | Single archive containing all output |
| ZIP Archive | `.zip` | Single archive containing all output |
| Assembly File | `.j` | Single text file (multiple classes concatenated) |
| Class File | `.class` | Single binary file (single class only) |

Sources: [README.md:22-25](), [README.md:34-36]()

## Disassembly Workflow

The disassembly process converts binary Java class files to human-readable assembly format using the `dis` subcommand.

```mermaid
flowchart LR
    INPUT_CLASS[".class files<br/>.jar archives"]
    DISASSEMBLER["disassembler_main()<br/>DisassemblerCli"]
    FILE_INPUT["file_input_util<br/>read_files()"]
    DISASM_LIB["lib/disassemble/<br/>disassemble()"]
    FILE_OUTPUT["file_output_util<br/>Writer enum"]
    OUTPUT_J[".j assembly files<br/>archives or directories"]
    
    INPUT_CLASS --> FILE_INPUT
    FILE_INPUT --> DISASSEMBLER
    DISASSEMBLER --> DISASM_LIB
    DISASM_LIB --> FILE_OUTPUT
    FILE_OUTPUT --> OUTPUT_J
```

**Disassembly Command Examples**

Basic single file disassembly:
```bash
krak2 dis --out temp RecordTest.class
```

JAR file disassembly with roundtrip mode:
```bash
krak2 dis --out disassembled.zip --roundtrip r0lling-challenge.jar
```

### Roundtrip Mode

The disassembler supports two modes controlled by the `--roundtrip` flag:

- **Default mode**: Optimized for readability and modification. Output reassembles to functionally equivalent but not bit-identical class files.
- **Roundtrip mode**: Preserves exact binary structure. Output reassembles to bit-identical class files. Required for non-standard attributes and CLDC/Scala code.

Sources: [README.md:12-26]()

## Assembly Workflow

The assembly process converts `.j` assembly files back to binary Java class files using the `asm` subcommand.

```mermaid
flowchart LR
    INPUT_J[".j assembly files<br/>.jar/.zip archives"]
    ASSEMBLER["assembler_main()<br/>AssemblerCli"]
    FILE_INPUT["file_input_util<br/>read_files()"]
    ASM_LIB["lib/assemble/<br/>tokenize, BaseParser<br/>ClassParser"]
    POOL_SYSTEM["Pool, PoolResolver<br/>PoolBuilder"]
    FILE_OUTPUT["file_output_util<br/>Writer enum"]
    OUTPUT_CLASS[".class files<br/>archives or directories"]
    
    INPUT_J --> FILE_INPUT
    FILE_INPUT --> ASSEMBLER
    ASSEMBLER --> ASM_LIB
    ASM_LIB --> POOL_SYSTEM
    POOL_SYSTEM --> FILE_OUTPUT
    FILE_OUTPUT --> OUTPUT_CLASS
```

**Assembly Command Examples**

Basic single file assembly:
```bash
krak2 asm --out temp Krakatau/tests/assembler/good/strictfp.j
```

Archive assembly:
```bash
krak2 asm --out output.jar input_assembly.zip
```

Sources: [README.md:28-36]()

## Common Workflow Patterns

### Round-trip Processing

A common workflow involves disassembling a class file, modifying the assembly, and reassembling:

```mermaid
graph TD
    ORIGINAL[".class file<br/>(original binary)"]
    DISASM["krak2 dis --roundtrip<br/>--out assembly.j"]
    ASSEMBLY["assembly.j<br/>(human-readable)"]
    MODIFY["Manual editing<br/>or automated processing"]
    MODIFIED["assembly.j<br/>(modified)"]
    ASM["krak2 asm<br/>--out modified.class"]
    FINAL[".class file<br/>(modified binary)"]
    
    ORIGINAL --> DISASM
    DISASM --> ASSEMBLY
    ASSEMBLY --> MODIFY
    MODIFY --> MODIFIED
    MODIFIED --> ASM
    ASM --> FINAL
```

### Batch Processing

For processing multiple files or entire JAR archives:

```bash
# Disassemble entire JAR
krak2 dis --out disassembled/ application.jar

# Process individual assembly files as needed
# ... manual editing ...

# Reassemble entire directory
krak2 asm --out modified.jar disassembled/
```

### Error Handling

The `krak2` binary implements error handling through the `real_main` function, which returns exit code 1 on errors and 0 on success. Error messages are printed to stdout with the format `"Error: {:?}"`.

Sources: [src/main.rs:39-45]()

## Memory Management

The application uses a custom thread spawning approach to work around Rust's default stack size limitations, spawning the main processing thread with 256MB stack space to handle large class files and deep recursion during parsing.

Sources: [src/main.rs:47-52]()

---

