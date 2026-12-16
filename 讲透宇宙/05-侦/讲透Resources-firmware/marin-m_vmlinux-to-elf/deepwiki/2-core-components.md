<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/vmlinux-to-elf · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/elf_symbolizer.py](vmlinux_to_elf/elf_symbolizer.py)
- [vmlinux_to_elf/kallsyms_finder.py](vmlinux_to_elf/kallsyms_finder.py)
- [vmlinux_to_elf/vmlinuz_decompressor.py](vmlinux_to_elf/vmlinuz_decompressor.py)

</details>



This document provides detailed documentation of the main processing modules that form the heart of the vmlinux-to-elf system. These components work together to transform compressed kernel images into fully analyzable ELF files with recovered symbols.

For practical usage instructions, see [User Guide](#3). For low-level implementation details of specific subsystems, see the individual component pages: [Kallsyms Symbol Extraction](#2.1), [Kernel Decompression](#2.2), [ELF File Generation](#2.3), and [Architecture Detection](#2.4).

## Component Architecture Overview

The vmlinux-to-elf system consists of four primary processing modules that handle the complete transformation pipeline from compressed kernel images to analyzable ELF files.

**Component Architecture**
```mermaid
graph TB
    subgraph "Input Processing Layer"
        A[vmlinuz_decompressor] --> A1["obtain_raw_kernel_from_file()"]
        A1 --> A2["try_decompress_at()"] 
        A2 --> A3["Signature detection"]
    end
    
    subgraph "Analysis Layer"  
        B[architecture_detecter] --> B1["guess_architecture()"]
        B1 --> B2["Pattern matching"]
        
        C[kallsyms_finder] --> C1["KallsymsFinder.__init__()"]
        C1 --> C2["find_kallsyms_token_table()"]
        C2 --> C3["parse_symbol_table()"]
    end
    
    subgraph "Output Layer"
        D[elf_symbolizer] --> D1["ElfSymbolizer.__init__()"]
        D1 --> D2["ElfFile creation"]
        D2 --> D3["Symbol table generation"]
    end
    
    A1 --> B1
    A1 --> C1
    B1 --> C1
    C3 --> D1
    
    subgraph "Key Data Structures"
        E["KallsymsSymbol"]
        F["ElfSymtab"]
        G["Raw kernel bytes"]
    end
    
    C3 --> E
    D2 --> F
    A1 --> G
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:1-194](), [vmlinux_to_elf/vmlinuz_decompressor.py:1-299](), [vmlinux_to_elf/elf_symbolizer.py:1-222]()

## Processing Pipeline

The core processing pipeline follows a sequential flow where each component builds upon the output of the previous stage, with some parallel processing for architecture detection.

**Core Processing Pipeline**
```mermaid
sequenceDiagram
    participant Input as "Compressed Kernel"
    participant Decomp as "vmlinuz_decompressor"
    participant Arch as "architecture_detecter"
    participant Kallsyms as "kallsyms_finder"
    participant ELF as "elf_symbolizer"
    participant Output as "Analyzable ELF"
    
    Input->>Decomp: Compressed kernel bytes
    Decomp->>Decomp: "Signature.check()"
    Decomp->>Decomp: "Format-specific decompression"
    Decomp->>Arch: Raw kernel bytes
    Decomp->>Kallsyms: Raw kernel bytes
    
    Arch->>Arch: "Function prologue scanning"
    Arch->>Kallsyms: "ArchitectureName, endianness"
    
    Kallsyms->>Kallsyms: "find_kallsyms_token_table()"
    Kallsyms->>Kallsyms: "find_kallsyms_addresses_or_symbols()"
    Kallsyms->>Kallsyms: "parse_symbol_table()"
    Kallsyms->>ELF: "List[KallsymsSymbol]"
    
    ELF->>ELF: "ElfFile construction"
    ELF->>ELF: "Symbol table population"
    ELF->>Output: "Complete ELF file"
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:172-220](), [vmlinux_to_elf/elf_symbolizer.py:44-219]()

## Component Responsibilities

### vmlinuz_decompressor Module

The decompression module handles the initial processing of kernel images, supporting multiple compression formats and special container formats.

| Function | Purpose | Key Methods |
|----------|---------|-------------|
| `obtain_raw_kernel_from_file()` | Main entry point for decompression | [vmlinux_to_elf/vmlinuz_decompressor.py:256-294]() |
| `try_decompress_at()` | Format-specific decompression | [vmlinux_to_elf/vmlinuz_decompressor.py:121-254]() |
| `Signature` class | Compression format detection | [vmlinux_to_elf/vmlinuz_decompressor.py:54-86]() |

**Supported Formats:**
- GZIP (`b'\x1f\x8b\x08'`)
- XZ (`b'\xfd7zXZ\x00'`) 
- LZMA (`b']\x00\x00'`)
- BZ2 (`b'BZh'`)
- LZ4 (`b'\x04"M\x18'`)
- ZSTD (`b'(\xb5/\xfd'`)
- LZO (`b'\x89LZ'`)
- Android boot.img (`b'ANDROID!'`)
- Qualcomm DTB (`b'UNCOMPRESSED_IMG'`)

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:54-75](), [vmlinux_to_elf/vmlinuz_decompressor.py:126-246]()

### kallsyms_finder Module

The symbol extraction module is the most complex component, responsible for locating and parsing the kernel's embedded symbol table (kallsyms).

| Class/Method | Purpose | Line Reference |
|--------------|---------|----------------|
| `KallsymsFinder` | Main symbol finder class | [vmlinux_to_elf/kallsyms_finder.py:125-220]() |
| `find_kallsyms_token_table()` | Locates token compression table | [vmlinux_to_elf/kallsyms_finder.py:375-463]() |
| `find_kallsyms_addresses_or_symbols()` | Extracts symbol addresses | [vmlinux_to_elf/kallsyms_finder.py:843-1031]() |
| `parse_symbol_table()` | Builds final symbol objects | [vmlinux_to_elf/kallsyms_finder.py:1061-1115]() |
| `KallsymsSymbol` | Symbol data structure | [vmlinux_to_elf/kallsyms_finder.py:111-120]() |

**Key Features:**
- Supports kernel versions from 2.6.10+ with relative base addressing (v4.6+)
- Handles both compressed and uncompressed symbol tables (OpenWRT)
- Processes ELF64 RELA relocations for ARM64
- Detects endianness through token index analysis

Sources: [vmlinux_to_elf/kallsyms_finder.py:125-220](), [vmlinux_to_elf/kallsyms_finder.py:375-463]()

### elf_symbolizer Module  

The ELF generation module transforms raw kernel data and extracted symbols into a properly formatted ELF file suitable for analysis tools.

| Class/Method | Purpose | Key Functionality |
|--------------|---------|-------------------|
| `ElfSymbolizer.__init__()` | Main ELF construction | Creates complete ELF structure |
| Entry point detection | Kernel entry identification | Searches predefined symbol list |
| Symbol table generation | ELF symbol creation | Maps `KallsymsSymbol` to ELF format |

**ELF Structure Created:**
- `.kernel` section (SHF_ALLOC \| SHF_EXECINSTR \| SHF_WRITE)
- `.bss` section for uninitialized data
- `.symtab` symbol table
- `.strtab` string table
- `.shstrtab` section header string table

Sources: [vmlinux_to_elf/elf_symbolizer.py:26-221](), [vmlinux_to_elf/elf_symbolizer.py:114-121]()

### architecture_detecter Module

The architecture detection module automatically identifies CPU architecture, endianness, and bit size from kernel binaries through pattern matching of function prologues.

**Detection Patterns:**
- x86/x86_64: Standard prologue (`55 89 E5`)
- ARM/AArch64: ELF64 relocations
- MIPS BE/LE: Endianness detection  
- PowerPC: Big-endian handling

Sources: Referenced in [vmlinux_to_elf/kallsyms_finder.py:15-20](), [vmlinux_to_elf/kallsyms_finder.py:236-241]()

## Data Flow and Integration

**Component Data Flow**
```mermaid
graph LR
    subgraph "Data Types"
        A["bytes (compressed)"] --> B["bytes (raw kernel)"]
        B --> C["ArchitectureName"]
        B --> D["List[KallsymsSymbol]"]
        D --> E["ElfFile"]
    end
    
    subgraph "Processing Functions"
        F["obtain_raw_kernel_from_file()"] --> B
        G["guess_architecture()"] --> C
        H["KallsymsFinder.parse_symbol_table()"] --> D
        I["ElfSymbolizer.__init__()"] --> E
    end
    
    subgraph "Key Algorithms"
        J["Compression signature scanning"]
        K["Token table pattern matching"]
        L["Address calculation (relative/absolute)"]
        M["ELF structure generation"]
    end
    
    A --> F
    B --> G
    B --> H
    C --> H
    D --> I
    
    F --> J
    H --> K
    H --> L
    I --> M
```

The integration between components is primarily handled through:

1. **Data passing**: Raw bytes flow from decompressor to symbol finder to ELF generator
2. **Architecture sharing**: Architecture detection results inform both symbol parsing and ELF generation
3. **Error handling**: Each component can throw specific exceptions that propagate up the pipeline
4. **Configuration**: Options like `override_relative_base` and `bit_size` flow through the entire pipeline

Sources: [vmlinux_to_elf/kallsyms_finder.py:172-188](), [vmlinux_to_elf/elf_symbolizer.py:44-60]()

---

