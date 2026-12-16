<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/vmlinux-to-elf · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [vmlinux_to_elf/main.py](vmlinux_to_elf/main.py)

</details>



This page provides practical guidance for installing and using the vmlinux-to-elf tools to convert Linux kernel images into fully analyzable ELF files with recovered symbols. 

The vmlinux-to-elf system transforms kernel binaries (compressed or uncompressed) into ELF files that can be analyzed with reverse engineering tools like IDA Pro and Ghidra. For technical details about the underlying kallsyms format and data structures, see [Kallsyms Data Structures](#5.1). For information about the core processing components, see [Core Components](#2).

## Overview

The vmlinux-to-elf toolkit consists of two main command-line utilities:

- `vmlinux-to-elf` - The primary tool that converts kernel images to analyzable ELF files
- `kallsyms-finder` - A utility that extracts and displays kernel symbol tables in text format

### User Workflow

```mermaid
flowchart TD
    A["User has kernel image<br/>(vmlinuz, bzImage, etc.)"] --> B["Run vmlinux-to-elf CLI"]
    B --> C["obtain_raw_kernel_from_file()"]
    C --> D["ElfSymbolizer class"]
    D --> E["Analyzable ELF output"]
    
    A --> F["Alternative: kallsyms-finder CLI"]
    F --> G["KallsymsFinder class"]
    G --> H["Text symbol output<br/>(similar to /proc/kallsyms)"]
    
    subgraph "Input Formats"
        I["Compressed: vmlinuz, bzImage, zImage"]
        J["Raw: vmlinux, kernel.bin"]
        K["Android: boot.img"]
        L["Stripped ELF files"]
    end
    
    I --> A
    J --> A  
    K --> A
    L --> A
```

Sources: [README.md:13-17](), [README.md:100-101](), [main.py:22-29]()

### Supported Input Formats

The tool accepts various kernel image formats through its decompression system:

| Format Type | File Extensions | Detection Method |
|-------------|-----------------|------------------|
| Compressed kernels | `vmlinuz`, `bzImage`, `zImage` | Magic byte signatures |
| Raw kernels | `vmlinux`, `kernel.bin` | Architecture detection |
| Android images | `boot.img` | `ANDROID!` or `UNCOMPRESSED_IMG` magic |
| Stripped ELF | `.elf` files | ELF header parsing |

The system supports these compression formats: XZ, LZMA, GZip, BZ2, LZ4, LZO, and Zstd.

Sources: [README.md:28-35](), [README.md:96]()

### Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant CLI as "vmlinux-to-elf script"
    participant Decomp as "obtain_raw_kernel_from_file()"
    participant ElfSym as "ElfSymbolizer"
    participant Arch as "architecture_detecter"
    participant Kallsyms as "KallsymsFinder"
    
    User->>CLI: "vmlinux-to-elf input.bin output.elf"
    CLI->>Decomp: "kernel_bin.read()"
    Decomp-->>CLI: "Raw kernel bytes"
    CLI->>ElfSym: "ElfSymbolizer(raw_data, output_file, ...)"
    ElfSym->>Arch: "guess_architecture()"
    ElfSym->>Kallsyms: "KallsymsFinder(kernel_img)"
    Kallsyms-->>ElfSym: "Symbol table data"
    ElfSym-->>User: "Analyzable ELF file"
```

Sources: [main.py:59-68](), [README.md:38-44]()

## Quick Start

### Basic Usage

The most common usage pattern involves a single command:

```bash
vmlinux-to-elf <input_kernel> <output_kernel.elf>
```

For example:
```bash
vmlinux-to-elf vmlinuz-5.4.0 analyzed_kernel.elf
```

The tool automatically detects the input format, decompresses if needed, extracts the kallsyms symbol table, determines the architecture, and produces a fully analyzable ELF file.

Sources: [README.md:15-17]()

### Symbol Extraction Only

To extract symbols in text format without creating an ELF file:

```bash
kallsyms-finder <input_kernel>
```

This outputs symbol information similar to `/proc/kallsyms`, showing addresses, types, and names for all kernel symbols.

Sources: [README.md:100-101]()

## Command Line Options

### vmlinux-to-elf Arguments

The main tool accepts several optional parameters for override scenarios:

| Argument | Type | Purpose |
|----------|------|---------|
| `--e-machine` | Decimal number | Override ELF machine type (instead of auto-detect) |
| `--bit-size` | 32 or 64 | Force kernel bit size |
| `--file-offset` | Hex number | Raw kernel start offset in input file |
| `--base-address` | Hex number | Override ELF base address |

Both `--e-machine` and `--bit-size` must be specified together when overriding architecture detection.

Sources: [README.md:105-135](), [main.py:31-45]()

### kallsyms-finder Arguments

The symbol extraction utility supports these options:

| Argument | Type | Purpose |
|----------|------|---------|
| `--bit-size` | 32 or 64 | Force kernel bit size |
| `--output` | File path | Save symbols to file instead of stdout |

Sources: [README.md:136-153]()

## Architecture Support

### Automatic Detection

The system automatically detects these architectures using function prologue signatures from [architecture_detecter.py]():

- x86/x86-64
- ARM/AArch64 (ARM64)
- MIPS (both big and little endian)
- MIPS64
- PowerPC
- SPARC
- SuperH
- ARC

Sources: [README.md:94]()

### Manual Override

When automatic detection fails, you can manually specify the architecture:

```bash
vmlinux-to-elf --e-machine 62 --bit-size 64 input.bin output.elf
```

The `--e-machine` values correspond to standard ELF machine type constants (e.g., 62 for x86-64).

Sources: [main.py:49-56](), [main.py:70-74]()

## Error Handling

### Common Error Scenarios

```mermaid
flowchart TD
    A["vmlinux-to-elf execution"] --> B{"Architecture detection"}
    B -->|Success| C["Continue processing"]
    B -->|Failure| D["ArchitectureGuessError"]
    D --> E["Manual override required<br/>--e-machine + --bit-size"]
    
    A --> F{"Kallsyms table search"}
    F -->|Found| C
    F -->|Not found| G["KallsymsNotFoundException"]
    G --> H["Check CONFIG_KALLSYMS<br/>kernel configuration"]
    
    A --> I{"Decompression"}
    I -->|Success| C
    I -->|Failure| J["Unsupported format<br/>or corrupted file"]
```

Sources: [main.py:70-74](), [README.md:92]()

### Missing Dependencies

If compression format support is missing, install the required packages:

```bash
sudo apt install liblzo2-dev
pip3 install lz4 zstandard
pip3 install git+https://github.com/clubby789/python-lzo@b4e39df
```

Sources: [README.md:22-24](), [setup.py:11-12]()

## Next Steps

For detailed installation instructions including dependency management, see [Installation](#3.1).

For comprehensive command-line reference and advanced usage scenarios, see [Command Line Usage](#3.2).

For practical examples and testing procedures, see [Testing and Examples](#3.3).

---

