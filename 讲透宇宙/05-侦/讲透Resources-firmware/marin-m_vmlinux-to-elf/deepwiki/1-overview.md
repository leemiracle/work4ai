<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/vmlinux-to-elf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the vmlinux-to-elf project, a tool that converts Linux kernel images into fully analyzable ELF files with recovered function and variable symbols. The tool extracts compressed symbol tables (`kallsyms`) embedded within kernel binaries and reconstructs them into a format suitable for reverse engineering analysis with tools like IDA Pro and Ghidra.

For detailed information about specific components, see [Core Components](#2). For practical usage instructions, see [User Guide](#3). For kernel format specifications, see [Kernel Format Reference](#5).

## What vmlinux-to-elf Does

The tool accepts various forms of Linux kernel images as input and produces a symbolized ELF file as output. It handles the complexity of different compression formats, architecture variations, and kernel versions automatically.

### Input Formats Supported

| Input Type | Description | Examples |
|------------|-------------|----------|
| Compressed kernels | Standard Linux kernel images | `vmlinuz`, `bzImage`, `zImage` |
| Raw kernels | Uncompressed kernel binaries | `vmlinux`, `kernel.bin` |
| Stripped ELF files | ELF kernels without symbols | `kernel.elf` |
| Android boot images | Android kernel containers | `boot.img` with `ANDROID!` magic |

### Output

The tool generates a fully analyzable ELF file containing:
- Recovered function and variable symbols with names and addresses
- Proper ELF structure with section headers
- Symbol table compatible with disassemblers
- Inferred architecture, endianness, and entry point information

Sources: [README.md:3-11](), [README.md:28-36]()

## Core Processing Architecture

The vmlinux-to-elf system consists of four main processing components that work in sequence:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph inputs ["Input Layer"]
        compressed["Compressed Kernels<br/>(vmlinuz, bzImage, zImage)"]
        raw["Raw Kernels<br/>(vmlinux, kernel.bin)"]
        android["Android Images<br/>(boot.img)"]
        stripped["Stripped ELF Files"]
    end
    
    subgraph core ["Core Processing Pipeline"]
        decompressor["vmlinuz_decompressor<br/>Extract raw kernel data"]
        detector["architecture_detecter<br/>Infer CPU architecture"]
        finder["kallsyms_finder<br/>Extract symbol table"]
        symbolizer["elf_symbolizer<br/>Generate ELF output"]
    end
    
    subgraph outputs ["Output Layer"]
        elf["Symbolized ELF File<br/>Analyzable by IDA/Ghidra"]
        text["kallsyms Text Output<br/>Similar to /proc/kallsyms"]
    end
    
    subgraph interfaces ["User Interfaces"]
        cli1["vmlinux-to-elf CLI"]
        cli2["kallsyms-finder CLI"]
    end
    
    compressed --> decompressor
    raw --> decompressor
    android --> decompressor
    stripped --> decompressor
    
    decompressor --> detector
    detector --> finder
    finder --> symbolizer
    
    symbolizer --> elf
    finder --> text
    
    cli1 --> decompressor
    cli2 --> finder
```

Sources: [README.md:13-17](), [README.md:99-101](), [setup.py:14]()

## Processing Pipeline Flow

The following diagram shows how data flows through the system and maps to actual code entities:

### Data Flow with Code Entities

```mermaid
sequenceDiagram
    participant user as "User"
    participant main as "vmlinux-to-elf script"
    participant decomp as "vmlinuz_decompressor.obtain_raw_kernel_from_file()"
    participant arch as "architecture_detecter.guess_architecture()"
    participant kallsyms as "kallsyms_finder.KallsymsFinder"
    participant elf as "elf_symbolizer.ElfSymbolizer"
    
    user->>main: "Input kernel file"
    main->>decomp: "Detect and decompress kernel"
    decomp-->>main: "Raw kernel bytes"
    
    main->>arch: "Analyze function prologues"
    arch-->>main: "Architecture metadata"
    
    main->>kallsyms: "KallsymsFinder(kernel_img)"
    kallsyms->>kallsyms: "find_kallsyms_token_table()"
    kallsyms->>kallsyms: "find_kallsyms_addresses()"
    kallsyms->>kallsyms: "parse_symbol_table()"
    kallsyms-->>main: "Symbol data (KallsymsSymbol objects)"
    
    main->>elf: "ElfSymbolizer(raw_data, symbols)"
    elf->>elf: "Create ELF headers and sections"
    elf->>elf: "Populate symbol table"
    elf-->>user: "Analyzable ELF file"
```

Sources: [README.md:40-44](), [README.md:82-90]()

## Key Concepts

### Kallsyms Symbol Table

The core of the tool's functionality revolves around the `kallsyms` symbol table, a compressed data structure embedded in Linux kernels since version 2.6.10. This table contains:

- **Symbol addresses**: Memory locations of functions and variables
- **Symbol names**: Compressed using a token-based compression scheme  
- **Symbol types**: Single character designations (similar to `nm` utility)

The `kallsyms` data is stored as multiple arrays with specific layouts that vary by kernel version.

### Architecture Detection

The system automatically detects:
- **CPU architecture**: x86, ARM, MIPS, PowerPC, etc.
- **Bit size**: 32-bit or 64-bit
- **Endianness**: Little-endian or big-endian
- **Entry point**: Kernel start address

Detection relies on pattern matching of function prologues and analysis of data structures.

### Compression Format Support

The decompression engine handles multiple formats automatically:

| Format | Magic Signature | Description |
|--------|----------------|-------------|
| GZIP | `1f8b08` | Most common Linux kernel compression |
| XZ | `fd377a58` | High compression ratio format |
| LZMA | `5d0000` | Legacy compression format |
| LZ4 | `04224d18` | Fast decompression format |
| ZSTD | `28b52ffd` | Modern compression algorithm |

Sources: [README.md:96](), [README.md:94](), [README.md:91-93]()

## Supported Kernel Versions and Variants

The tool supports Linux kernels from version 2.6.10 (December 2004) through current versions (6.4+ as of 2023). Key variations handled include:

- **Standard Linux**: Full `kallsyms` compression
- **OpenWRT**: Uncompressed `kallsyms` variant (since 2013)
- **Android**: Special boot image containers
- **Architecture variants**: 12+ CPU architectures supported

Only kernels built without `CONFIG_KALLSYMS` are unsupported.

Sources: [README.md:57-61](), [README.md:91-95]()

---

