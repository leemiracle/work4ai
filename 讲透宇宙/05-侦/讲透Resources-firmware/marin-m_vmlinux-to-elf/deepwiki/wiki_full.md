# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vmlinux_to_elf/main.py](vmlinux_to_elf/main.py)

</details>



This document provides a high-level technical overview of the vmlinux-to-elf system architecture, describing how the major processing components work together to convert Linux kernel images into fully analyzable ELF files with recovered symbols. For detailed implementation specifics of individual components, see [Core Components](#2). For usage information, see [User Guide](#3).

## Processing Pipeline Overview

The vmlinux-to-elf system implements a four-stage processing pipeline that transforms various kernel image formats into symbolized ELF files suitable for reverse engineering analysis.

```mermaid
graph TD
    subgraph "Input Formats"
        A["vmlinuz/bzImage/zImage"]
        B["Raw kernel binaries"]
        C["Android boot.img"]
        D["Stripped ELF files"]
    end
    
    subgraph "Stage 1: Decompression"
        E["obtain_raw_kernel_from_file()"]
        F["Format detection"]
        G["Decompression engines"]
    end
    
    subgraph "Stage 2: Architecture Detection"
        H["ArchitectureDetector"]
        I["Prologue scanning"]
        J["Endianness detection"]
    end
    
    subgraph "Stage 3: Symbol Extraction"
        K["KallsymsFinder"]
        L["kallsyms_token_table scanning"]
        M["Symbol reconstruction"]
    end
    
    subgraph "Stage 4: ELF Generation"
        N["ElfSymbolizer"]
        O["ELF structure creation"]
        P["Symbol table population"]
    end
    
    subgraph "Output"
        Q["Analyzable ELF file"]
        R["kallsyms text output"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    I --> J
    J --> K
    
    K --> L
    L --> M
    M --> N
    
    N --> O
    O --> P
    P --> Q
    
    K --> R
```

Sources: [README.md:1-157](), [vmlinux_to_elf/main.py:1-76]()

## Core Component Architecture

The system consists of four primary processing modules, each responsible for a distinct phase of the conversion process. The main orchestration occurs in the `ElfSymbolizer` class constructor.

```mermaid
graph TB
    subgraph "vmlinux_to_elf.main"
        A["main()"]
        B["ArgumentParser"]
    end
    
    subgraph "vmlinux_to_elf.vmlinuz_decompressor"
        C["obtain_raw_kernel_from_file()"]
        D["Compression format detection"]
        E["GZIP/XZ/LZMA/BZ2/LZ4/LZO/ZSTD handlers"]
    end
    
    subgraph "vmlinux_to_elf.architecture_detecter"
        F["guess_architecture()"]
        G["ArchitectureGuessError"]
        H["Function prologue patterns"]
    end
    
    subgraph "vmlinux_to_elf.kallsyms_finder"
        I["KallsymsFinder.__init__()"]
        J["find_kallsyms_token_table()"]
        K["parse_symbol_table()"]
        L["KallsymsSymbol objects"]
    end
    
    subgraph "vmlinux_to_elf.elf_symbolizer"
        M["ElfSymbolizer.__init__()"]
        N["ELF64 structure creation"]
        O["Symbol table generation"]
    end
    
    A --> B
    A --> C
    C --> D
    D --> E
    C --> F
    F --> G
    F --> H
    C --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
```

Sources: [vmlinux_to_elf/main.py:18-76](), [README.md:38-96]()

## Data Flow and Component Interaction

The following sequence diagram illustrates the precise method calls and data transformations that occur during kernel processing:

```mermaid
sequenceDiagram
    participant CLI as "main.py"
    participant Decomp as "vmlinuz_decompressor"
    participant Arch as "architecture_detecter"
    participant Kallsyms as "kallsyms_finder"
    participant ELF as "elf_symbolizer"
    
    CLI->>CLI: "parse_args()"
    CLI->>Decomp: "obtain_raw_kernel_from_file(kernel_data)"
    Decomp->>Decomp: "detect compression format"
    Decomp->>Decomp: "decompress if needed"
    Decomp-->>CLI: "raw_kernel_bytes"
    
    CLI->>ELF: "ElfSymbolizer(raw_data, output_file, ...)"
    ELF->>Arch: "guess_architecture(kernel_img)"
    Arch->>Arch: "scan for function prologues"
    Arch-->>ELF: "architecture_info"
    
    ELF->>Kallsyms: "KallsymsFinder(kernel_img)"
    Kallsyms->>Kallsyms: "find_kallsyms_token_table()"
    Kallsyms->>Kallsyms: "find_kallsyms_addresses()"
    Kallsyms->>Kallsyms: "parse_symbol_table()"
    Kallsyms-->>ELF: "List[KallsymsSymbol]"
    
    ELF->>ELF: "create ELF64 structure"
    ELF->>ELF: "populate symbol table"
    ELF->>ELF: "write to output_file"
```

Sources: [vmlinux_to_elf/main.py:59-68](), [README.md:82-90]()

## Kallsyms Data Structure Discovery

The most critical aspect of the architecture is the kallsyms symbol table extraction process. The system locates embedded kernel symbol data through pattern-based scanning of specific data structures.

```mermaid
graph TD
    subgraph "Kallsyms Data Structures in Kernel Memory"
        A["kallsyms_token_table"]
        B["kallsyms_token_index"]
        C["kallsyms_addresses"]
        D["kallsyms_num_syms"]
        E["kallsyms_names"]
        F["kallsyms_markers"]
        G["kallsyms_relative_base"]
        H["kallsyms_seqs_of_names"]
    end
    
    subgraph "Discovery Algorithm"
        I["Pattern scan for '0123456789' sequence"]
        J["find_kallsyms_token_table()"]
        K["Architecture detection"]
        L["Endianness validation"]
        M["Symbol count verification"]
    end
    
    subgraph "Symbol Reconstruction"
        N["Token decompression"]
        O["Address calculation"]
        P["Symbol type determination"]
        Q["KallsymsSymbol objects"]
    end
    
    I --> J
    J --> A
    A --> B
    B --> K
    K --> L
    L --> M
    M --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    A --> N
    B --> N
    C --> O
    E --> N
    N --> P
    O --> P
    P --> Q
```

Sources: [README.md:44-90]()

## Architecture-Specific Adaptations

The system handles multiple CPU architectures and kernel versions through configurable detection patterns and data structure layouts:

| Component | Architecture Support | Version Adaptations |
|-----------|---------------------|-------------------|
| `architecture_detecter` | x86/x86_64, ARM/AArch64, MIPS BE/LE, PowerPC, SPARC, SuperH, ARC | Function prologue patterns |
| `kallsyms_finder` | Endianness detection, 32/64-bit addressing | Linux 4.6+ relative addressing, 6.2+ alphanumeric ordering, 6.4+ reordered layout |
| `elf_symbolizer` | ELF64 RELA relocations | Kernel base address inference |

The processing pipeline automatically adapts to different kernel configurations:

```mermaid
graph LR
    subgraph "Kernel Variants"
        A["Standard Linux"]
        B["OpenWRT uncompressed"]
        C["Android boot.img"]
        D["Relative addressing (4.6+)"]
        E["Reordered layout (6.4+)"]
    end
    
    subgraph "Adaptive Processing"
        F["Compression detection"]
        G["kallsyms_relative_base handling"]
        H["kallsyms_seqs_of_names parsing"]
        I["Uncompressed token table support"]
        J["ANDROID!/UNCOMPRESSED_IMG magic"]
    end
    
    A --> F
    B --> I
    C --> J
    D --> G
    E --> H
```

Sources: [README.md:58-96]()

---

# Page: Core Components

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

# Page: Kallsyms Symbol Extraction

# Kallsyms Symbol Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/kallsyms_finder.py](vmlinux_to_elf/kallsyms_finder.py)

</details>



This document covers the kallsyms symbol extraction system, which is responsible for locating and parsing kernel symbol tables embedded within raw Linux kernel images. This is the most critical component of vmlinux-to-elf, handling the complex task of reconstructing compressed symbol information from binary kernel data.

For information about kernel decompression that precedes symbol extraction, see [Kernel Decompression](#2.2). For details about how extracted symbols are used to generate ELF files, see [ELF File Generation](#2.3).

## Core Classes and Processing Flow

The kallsyms extraction system is implemented primarily through the `KallsymsFinder` class, which orchestrates the discovery and parsing of multiple interdependent data structures embedded in the kernel image.

### KallsymsFinder Class Architecture

```mermaid
graph TB
    subgraph "KallsymsFinder Class"
        init["__init__()"]
        version["find_linux_kernel_version()"]
        arch["guess_architecture()"]
        rela["find_elf64_rela()"]
        apply["apply_elf64_rela()"]
        token_table["find_kallsyms_token_table()"]
        token_index["find_kallsyms_token_index()"]
        markers["find_kallsyms_markers()"]
        names["find_kallsyms_names()"]
        num_syms["find_kallsyms_num_syms()"]
        addresses["find_kallsyms_addresses_or_symbols()"]
        parse["parse_symbol_table()"]
    end
    
    subgraph "Data Structures"
        token_table_offset["kallsyms_token_table__offset"]
        token_index_offset["kallsyms_token_index__offset"]
        markers_offset["kallsyms_markers__offset"]
        names_offset["kallsyms_names__offset"]
        num_syms_offset["kallsyms_num_syms__offset"]
        addresses_offset["kallsyms_addresses_or_offsets__offset"]
    end
    
    subgraph "Output"
        symbols["symbols: List[KallsymsSymbol]"]
        name_to_symbol["name_to_symbol: Dict[str, KallsymsSymbol]"]
        kernel_addresses["kernel_addresses: list"]
        symbol_names["symbol_names: list"]
    end
    
    init --> version
    version --> arch
    arch --> rela
    rela --> apply
    apply --> token_table
    token_table --> token_index
    token_index --> markers
    markers --> names
    names --> num_syms
    num_syms --> addresses
    addresses --> parse
    
    token_table --> token_table_offset
    token_index --> token_index_offset
    markers --> markers_offset
    names --> names_offset
    num_syms --> num_syms_offset
    addresses --> addresses_offset
    
    parse --> symbols
    parse --> name_to_symbol
    parse --> kernel_addresses
    parse --> symbol_names
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:172-220]()

### Kallsyms Data Structure Layout

The kallsyms system uses a sophisticated compression scheme to store symbol information compactly within the kernel image. These structures must be discovered in a specific order due to their interdependencies.

```mermaid
graph TB
    subgraph "Kallsyms Data Structures in Memory"
        token_table["kallsyms_token_table<br/>256 variable-length strings<br/>Compression fragments"]
        token_index["kallsyms_token_index<br/>256 x 2-byte offsets<br/>Into token table"]
        markers["kallsyms_markers<br/>Lookup table entries<br/>Every 256th symbol offset"]
        names["kallsyms_names<br/>Compressed symbol names<br/>Length + token indices"]
        num_syms["kallsyms_num_syms<br/>Total symbol count<br/>Single integer"]
        addresses["kallsyms_addresses<br/>Symbol addresses<br/>Or kallsyms_offsets + base"]
    end
    
    subgraph "Discovery Process"
        pattern_scan["Pattern Scanning<br/>Search for '0123456789' sequence"]
        endian_detect["Endianness Detection<br/>Compare LE vs BE token indices"]
        size_inference["Size Inference<br/>Guess offset table element size"]
        symbol_count["Symbol Counting<br/>Parse names until null terminator"]
    end
    
    subgraph "Version Adaptations"
        v46_relative["Linux 4.6+<br/>kallsyms_relative_base"]
        v64_layout["Linux 6.4+<br/>Reordered layout"]
        v420_shrink["Linux 4.20<br/>Shrunk field sizes"]
    end
    
    pattern_scan --> token_table
    token_table --> token_index
    token_index --> endian_detect
    endian_detect --> markers
    markers --> size_inference
    size_inference --> names
    names --> symbol_count
    symbol_count --> num_syms
    num_syms --> addresses
    
    v46_relative --> addresses
    v64_layout --> addresses
    v420_shrink --> markers
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:157-170](), [vmlinux_to_elf/kallsyms_finder.py:22-80]()

## Token Table Discovery and Compression

The kallsyms compression system uses a token table containing 256 variable-length string fragments. The discovery process begins by searching for the characteristic "0123456789" sequence that appears at the start of the ASCII character mappings.

### Token Table Structure

The `find_kallsyms_token_table()` method implements a sophisticated pattern matching algorithm:

| Component | Description | Location in Code |
|-----------|-------------|------------------|
| Pattern Search | Locate "0123456789" sequence | [vmlinux_to_elf/kallsyms_finder.py:396-410]() |
| Validation | Avoid false positives like "ASCII\0" | [vmlinux_to_elf/kallsyms_finder.py:398-420]() |
| Backtracking | Find table start by walking backwards | [vmlinux_to_elf/kallsyms_finder.py:434-457]() |
| Alignment | Align to 4-byte boundary | [vmlinux_to_elf/kallsyms_finder.py:458-461]() |

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:375-463]()

### Endianness Detection

The `find_kallsyms_token_index()` method determines byte order by reconstructing the token index in both little-endian and big-endian formats, then searching for matches in the kernel image:

```mermaid
graph LR
    subgraph "Token Index Discovery"
        reconstruct["Reconstruct Token Offsets<br/>all_token_offsets"]
        pack_le["Pack Little Endian<br/>pack('<%dH', *offsets)"]
        pack_be["Pack Big Endian<br/>pack('>%dH', *offsets)"]
        search["Search in Memory<br/>memory_to_search.find()"]
        determine["Determine Endianness<br/>self.is_big_endian"]
    end
    
    reconstruct --> pack_le
    reconstruct --> pack_be
    pack_le --> search
    pack_be --> search
    search --> determine
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:466-530]()

## Symbol Address Resolution

The address resolution system handles multiple kernel versions and configuration options that affect how symbol addresses are stored and calculated.

### Address Format Detection

Different kernel versions use different address storage formats:

| Kernel Version | Address Format | Configuration |
|----------------|----------------|---------------|
| < 4.6 | Absolute addresses | Traditional format |
| 4.6+ | Relative offsets + base | `CONFIG_KALLSYMS_BASE_RELATIVE` |
| 6.4+ | Reordered layout | Post-token index placement |

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:37-50](), [vmlinux_to_elf/kallsyms_finder.py:850-878]()

### Address Calculation Flow

```mermaid
graph TD
    subgraph "Version Detection"
        version_check["Parse Kernel Version<br/>version_string"]
        base_relative_check["has_base_relative<br/>Linux 4.6+ && !ia64"]
        layout_check["Layout Detection<br/>Linux 6.4+ reordering"]
    end
    
    subgraph "Address Parsing"
        position_calc["Calculate Position<br/>Based on version/layout"]
        base_parse["Parse relative_base_address<br/>if has_base_relative"]
        offset_parse["Parse Offsets/Addresses<br/>tentative_addresses_or_offsets"]
        percpu_check["Check CONFIG_KALLSYMS_ABSOLUTE_PERCPU<br/>Negative offset heuristic"]
    end
    
    subgraph "Address Resolution"
        absolute_calc["Absolute Calculation<br/>address = offset + base"]
        percpu_calc["Per-CPU Calculation<br/>address = base - 1 - offset"]
        final_addresses["kernel_addresses"]
    end
    
    version_check --> base_relative_check
    base_relative_check --> layout_check
    layout_check --> position_calc
    position_calc --> base_parse
    base_parse --> offset_parse
    offset_parse --> percpu_check
    percpu_check --> absolute_calc
    percpu_check --> percpu_calc
    absolute_calc --> final_addresses
    percpu_calc --> final_addresses
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:843-1032]()

## Symbol Name Decompression

The symbol name decompression process reconstructs human-readable symbol names from compressed token indices stored in the kallsyms_names structure.

### Decompression Algorithm

The `parse_symbol_table()` method implements the decompression:

```mermaid
graph TB
    subgraph "Token Processing"
        get_tokens["get_token_table()<br/>Extract 256 token strings"]
        position_init["position = kallsyms_names__offset"]
    end
    
    subgraph "Symbol Iteration"
        read_length["Read symbol length byte<br/>kernel_img[position]"]
        read_tokens["Read token indices<br/>For each byte in length"]
        build_name["Concatenate tokens<br/>symbol_name += token"]
        next_symbol["Move to next symbol<br/>position += length + 1"]
    end
    
    subgraph "Symbol Object Creation"
        create_symbol["Create KallsymsSymbol()"]
        extract_type["Extract symbol type<br/>symbol_name[0]"]
        extract_name["Extract symbol name<br/>symbol_name[1:]"]
        set_global["Determine is_global<br/>Based on case"]
    end
    
    get_tokens --> position_init
    position_init --> read_length
    read_length --> read_tokens
    read_tokens --> build_name
    build_name --> next_symbol
    next_symbol --> read_length
    build_name --> create_symbol
    create_symbol --> extract_type
    extract_type --> extract_name
    extract_name --> set_global
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:1061-1116]()

## Special Kernel Variants

### OpenWRT Uncompressed Kallsyms

Some OpenWRT kernels since 2013 include uncompressed symbol tables. The system detects and handles these through alternative parsing methods:

```mermaid
graph LR
    subgraph "Fallback Detection"
        compressed_fail["KallsymsNotFoundException<br/>from find_kallsyms_token_table()"]
        pattern_match["Regex Pattern Match<br/>[\x05-\x23][TWtbBrRAdD][a-z0-9_.]{4,34}"]
        uncompressed_parse["find_kallsyms_names_uncompressed()"]
        markers_guess["find_kallsyms_markers_uncompressed()"]
    end
    
    compressed_fail --> pattern_match
    pattern_match --> uncompressed_parse
    uncompressed_parse --> markers_guess
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:200-208](), [vmlinux_to_elf/kallsyms_finder.py:533-581]()

### ARM64 ELF Relocations

For ARM64 kernels, the system can apply ELF64 RELA relocations to resolve dynamic addresses:

```mermaid
graph TB
    subgraph "ELF64 RELA Processing"
        find_rela["find_elf64_rela()<br/>Reverse search from end"]
        validate_rela["Validate R_AARCH64_RELATIVE<br/>Type 0x403"]
        find_base["Find kernel_text_candidate<br/>Minimum valid address"]
        apply_rela["apply_elf64_rela()<br/>Patch kernel image"]
    end
    
    find_rela --> validate_rela
    validate_rela --> find_base
    find_base --> apply_rela
```

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:243-324](), [vmlinux_to_elf/kallsyms_finder.py:326-372]()

## Symbol Types and Classification

The `KallsymsSymbolType` enum defines the standard symbol types based on the `nm` utility classification:

| Symbol Type | Code | Description | Scope |
|-------------|------|-------------|-------|
| TEXT | 'T'/'t' | Code symbols | Global/Local |
| DATA | 'D'/'d' | Initialized data | Global/Local |
| BSS | 'B'/'b' | Uninitialized data | Global/Local |
| RODATA | 'R'/'r' | Read-only data | Global/Local |
| ABSOLUTE | 'A'/'a' | Absolute symbols | Global/Local |

**Sources:** [vmlinux_to_elf/kallsyms_finder.py:82-108](), [vmlinux_to_elf/kallsyms_finder.py:1102-1111]()

---

# Page: Kernel Decompression

# Kernel Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/vmlinuz_decompressor.py](vmlinux_to_elf/vmlinuz_decompressor.py)

</details>



The kernel decompression system handles the extraction of raw kernel binaries from various compressed formats and specialized containers. This module serves as the first stage in the processing pipeline, converting compressed kernel images (vmlinuz, bzImage, etc.) into uncompressed kernel data that can be analyzed by subsequent components.

For information about what happens after decompression, see [Kallsyms Symbol Extraction](#2.1). For the overall processing pipeline architecture, see [System Architecture](#1.1).

## Supported Compression Formats

The decompression system supports eight different compression formats plus specialized container formats through the `Signature` class:

| Format | Magic Signature | Description |
|--------|----------------|-------------|
| GZIP | `\x1f\x8b\x08` | Standard GNU zip compression |
| XZ | `\xfd7zXZ\x00` | LZMA2 compression with XZ container |
| LZMA | `]\x00\x00` | Raw LZMA compression |
| BZ2 | `BZh` | Bzip2 compression |
| LZ4 | `\x04"M\x18` | LZ4 frame format |
| LZ4 Legacy | `\x02!L\x18` | Legacy LZ4 format |
| ZSTD | `(\xb5/\xfd` | Facebook's Zstandard compression |
| LZO | `\x89LZ` | Lempel-Ziv-Oberhumer compression |

### Signature Detection Flow

```mermaid
graph TD
    A["input_file: bytes"] --> B["obtain_raw_kernel_from_file()"]
    B --> C["Check fixed offsets<br/>(0, last 20 words)"]
    C --> D["try_decompress_at()"]
    D --> E{"Signature.check()"}
    E -->|"GZIP \x1f\x8b\x08"| F["SingleGzipReader"]
    E -->|"XZ \xfd7zXZ\x00"| G["LZMADecompressor"]
    E -->|"LZMA ]\x00\x00"| G
    E -->|"BZ2 BZh"| H["BZ2Decompressor"]
    E -->|"LZ4 \x04\"M\x18"| I["lz4.frame.decompress_chunk()"]
    E -->|"LZ4_Legacy \x02!L\x18"| J["decompress_lz4_buffer()"]
    E -->|"ZSTD (\xb5/\xfd"| K["zstd.ZstdDecompressor"]
    E -->|"LZO \x89LZ"| L["lzo.LzoFile"]
    E -->|"No match"| M["Scan entire file<br/>for signatures"]
    F --> N["Raw kernel bytes"]
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> D
```

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:54-86](), [vmlinux_to_elf/vmlinuz_decompressor.py:256-294]()

## Special Container Formats

Beyond standard compression, the system handles specialized kernel containers:

### Qualcomm DTB Appended Images

```mermaid
graph LR
    A["UNCOMPRESSED_IMG magic"] --> B["Read DTB offset<br/>(bytes 16-20)"]
    B --> C["Extract kernel<br/>(offset 20 to DTB)"]
    C --> D["Raw kernel data"]
```

### Android Boot Images

```mermaid
graph TD
    A["ANDROID! magic"] --> B["Parse header version<br/>(offset 40)"]
    B --> C{"Version 3?"}
    C -->|"Yes"| D["Fixed 4096 page size"]
    C -->|"No"| E["Read page_size<br/>(offset 36)"]
    D --> F["Read kernel_size<br/>(offset 8)"]
    E --> F
    F --> G["Extract from<br/>page_size to page_size+kernel_size"]
    G --> H["try_decompress_at()<br/>recursively"]
    H --> I["Raw kernel data"]
```

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:126-173]()

## Core Decompression Components

### SingleGzipReader Class

The `SingleGzipReader` extends Python's `_GzipReader` to handle single GZIP files rather than concatenated streams:

```mermaid
graph TD
    A["SingleGzipReader"] --> B["Inherits _GzipReader"]
    B --> C["Override _new_member property"]
    C --> D["read_one_gzip_header: bool"]
    D --> E{"Second header?"}
    E -->|"Yes"| F["Simulate EOF<br/>seek(0, SEEK_END)"]
    E -->|"No"| G["Continue reading"]
    F --> H["Single file extracted"]
    G --> H
```

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:97-113]()

### Format-Specific Decompression

Each compression format has dedicated handling logic:

| Format | Implementation | Error Handling |
|--------|----------------|----------------|
| GZIP | `SingleGzipReader(BytesIO())` | Built-in exception handling |
| XZ/LZMA | `LZMADecompressor().decompress()` | Fallback to pylzma format |
| BZ2 | `BZ2Decompressor().decompress()` | Standard library handling |
| LZ4 | `lz4.frame.decompress_chunk()` | Optional dependency check |
| ZSTD | `zstd.ZstdDecompressor()` | Optional dependency check |
| LZO | `lzo.LzoFile()` | Optional dependency check |

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:176-246]()

## Decompression Strategy

The decompression process follows a multi-stage strategy:

```mermaid
graph TD
    A["Input kernel file"] --> B["Try fixed offsets<br/>(0, last 20 integers)"]
    B --> C["try_decompress_at() each offset"]
    C --> D{"Decompression successful?"}
    D -->|"Yes"| E["Return decompressed data"]
    D -->|"No"| F{"Linux version string found?"}
    F -->|"Yes"| G["Return original file<br/>(likely uncompressed)"]
    F -->|"No"| H["Scan entire file<br/>for compression signatures"]
    H --> I["try_decompress_at() each match"]
    I --> J{"Any successful?"}
    J -->|"Yes"| E
    J -->|"No"| G
```

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:256-294]()

## Optional Dependencies and Error Handling

The system gracefully handles missing optional compression libraries:

```mermaid
graph TD
    A["Compression format detected"] --> B{"Required library available?"}
    B -->|"LZ4: lz4 package"| C["Import lz4.frame"]
    B -->|"ZSTD: zstandard package"| D["Import zstandard as zstd"]
    B -->|"LZO: python-lzo package"| E["Import lzo"]
    C --> F{"Import successful?"}
    D --> F
    E --> F
    F -->|"Yes"| G["Proceed with decompression"]
    F -->|"No"| H["Log error with installation instructions"]
    H --> I["Return None"]
```

The error messages provide specific installation commands:
- LZ4: `sudo pip3 install lz4`
- ZSTD: `sudo pip3 install zstandard`  
- LZO: `sudo pip3 install git+https://github.com/clubby789/python-lzo@b4e39df`

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:191-244]()

## Integration with Processing Pipeline

The decompression module integrates with the overall system through the `obtain_raw_kernel_from_file()` function:

```mermaid
graph LR
    A["vmlinux-to-elf CLI"] --> B["obtain_raw_kernel_from_file()"]
    B --> C["Raw kernel bytes"]
    C --> D["architecture_detecter"]
    C --> E["kallsyms_finder"]
    D --> F["Architecture info"]
    E --> G["Symbol data"]
    F --> H["elf_symbolizer"]
    G --> H
    H --> I["Final ELF file"]
```

This function serves as the entry point for the decompression system and ensures that downstream components receive uncompressed kernel data regardless of the input format.

**Sources:** [vmlinux_to_elf/vmlinuz_decompressor.py:256-294]()

---

# Page: ELF File Generation

# ELF File Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/elf_symbolizer.py](vmlinux_to_elf/elf_symbolizer.py)

</details>



This page documents the ELF file generation system, which transforms raw kernel data and extracted symbols into a properly structured ELF file that can be analyzed by reverse engineering tools like IDA Pro and Ghidra. The `ElfSymbolizer` class orchestrates this process by creating ELF headers, sections, and symbol tables from the outputs of the kallsyms extraction system.

For information about extracting symbols from kernel images, see [Kallsyms Symbol Extraction](#2.1). For details about the underlying ELF utilities, see [ELF Utilities](#4.1).

## ElfSymbolizer Overview

The `ElfSymbolizer` class serves as the final stage in the vmlinux-to-elf pipeline, taking raw kernel bytes and symbol information to produce a complete ELF file. It handles both cases where the input is already an ELF file (which needs symbol enhancement) and raw kernel binaries (which need complete ELF structure creation).

**Core Responsibilities:**
- File format detection and preprocessing
- ELF structure creation or enhancement  
- Section layout and addressing
- Entry point determination
- Symbol table population
- Final ELF serialization

Sources: [vmlinux_to_elf/elf_symbolizer.py:26-30]()

## Input File Handling

### ElfSymbolizer Input Processing Flow

```mermaid
flowchart TD
    A["Raw file_contents bytes"] --> B{"Check uImage header"}
    B -->|"Magic: 0x27051956"| C["Extract base_address from header"]
    B -->|"No uImage header"| D["Skip header processing"]
    
    C --> E["Apply file_offset (default 64 bytes)"]
    D --> E
    E --> F["Extract kernel data"]
    
    F --> G["Initialize KallsymsFinder"]
    G --> H{"Check ELF signature"}
    H -->|"Starts with 0x7fELF"| I["Parse existing ELF file"]
    H -->|"Raw kernel binary"| J["Create new ELF structure"]
    
    I --> K["ElfSymbolizer processing"]
    J --> K
```

The `ElfSymbolizer` constructor handles multiple input formats:

**uImage Format**: Detects U-Boot uImage headers and extracts the base address and payload offset. The base address is read from the header at offset 16 (big-endian format).

**ELF Files**: When the input already contains ELF structure, the existing file is parsed and enhanced with symbol information.

**Raw Kernel Binaries**: For non-ELF inputs, a complete ELF structure is created from scratch using architecture information detected by the kallsyms finder.

Sources: [vmlinux_to_elf/elf_symbolizer.py:32-43](), [vmlinux_to_elf/elf_symbolizer.py:47-61]()

## ELF Structure Creation

### ELF Section Layout

```mermaid
graph TB
    subgraph "ELF File Structure"
        A["ELF Header"] --> B["Section Headers"]
        B --> C["Section Contents"]
    end
    
    subgraph "Section Types Created"
        D["ElfNullSection"] --> E[".kernel (ElfProgbits)"]
        E --> F[".bss (ElfNoBits)"]
        F --> G[".symtab (ElfSymtab)"]
        G --> H[".strtab (ElfStrtab)"]
        H --> I[".shstrtab (ElfStrtab)"]
    end
    
    subgraph "Section Properties"
        J["sh_addr: Virtual address"]
        K["sh_size: Section size"]
        L["sh_flags: Permission flags"]
        M["sh_type: Section type"]
    end
    
    D --> J
    E --> J
    F --> J
    
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

For raw kernel binaries, the `ElfSymbolizer` creates a complete ELF structure:

**File Header**: Sets `e_type` to `ET_EXEC` (executable), `e_machine` from architecture detection, and configures endianness and bit size from the kallsyms finder.

**Required Sections**:
- **Null Section**: Standard empty first section
- **`.kernel` Section**: Contains the entire kernel binary with `SHF_ALLOC | SHF_EXECINSTR | SHF_WRITE` flags
- **`.bss` Section**: Uninitialized data section with 1MB default size
- **`.symtab`**: Symbol table section  
- **`.strtab`**: String table for symbol names
- **`.shstrtab`**: Section header string table

Sources: [vmlinux_to_elf/elf_symbolizer.py:62-98]()

## Base Address Calculation

The system uses a priority-based approach to determine the kernel's base address:

1. **Explicit base_address parameter**: Highest priority, user-provided value
2. **`kernel_text_candidate`**: From kallsyms finder's heuristic analysis  
3. **First symbol fallback**: Uses the first TEXT symbol address, aligned to 4KB boundary

```python
# Address calculation logic
if base_address is not None:
    progbits.section_header.sh_addr = base_address
elif kallsyms_finder.kernel_text_candidate:
    progbits.section_header.sh_addr = kallsyms_finder.kernel_text_candidate  
else:
    progbits.section_header.sh_addr = first_symbol_virtual_address & 0xfffffffffffff000
```

The `.bss` section is positioned immediately after the kernel section to maintain proper memory layout.

Sources: [vmlinux_to_elf/elf_symbolizer.py:78-86](), [vmlinux_to_elf/elf_symbolizer.py:94-96]()

## Entry Point Detection

### Entry Point Symbol Priority

```mermaid
graph LR
    A["Entry Point Search"] --> B["POSSIBLE_ENTRY_POINT_SYMBOLS"]
    B --> C["kernel_entry"]
    B --> D["microblaze_start"]  
    B --> E["startup_32/64"]
    B --> F["_start"]
    B --> G["stext/_stext"]
    
    C --> H{"Symbol exists?"}
    D --> H
    E --> H  
    F --> H
    G --> H
    
    H -->|"Yes"| I["Set e_entry address"]
    H -->|"No"| J["Continue search"]
    J --> K["Next symbol"]
    K --> H
    
    style I fill:#f9f9f9
```

The entry point detection uses a prioritized list derived from Linux kernel linker scripts. The search proceeds from most specific to most general symbols:

**Architecture-Specific**: `kernel_entry`, `microblaze_start`, `parisc_kernel_start`
**Boot-Specific**: `phys_startup_32`, `phys_startup_64`, `startup_32`, `startup_64`  
**Generic**: `__start`, `_start`, `start_kernel`, `stext`, `_stext`, `_text`

The first found symbol from this list sets the ELF header's `e_entry` field. If no entry point is found, the system raises a `ValueError`.

Sources: [vmlinux_to_elf/elf_symbolizer.py:114-138]()

## Symbol Processing

### Symbol-to-ELF Mapping

```mermaid
flowchart TB
    A["KallsymsSymbol"] --> B{"Determine ELF symbol class"}
    B --> C["Elf32LittleEndianSymbolTableEntry"]
    B --> D["Elf32BigEndianSymbolTableEntry"]  
    B --> E["Elf64LittleEndianSymbolTableEntry"]
    B --> F["Elf64BigEndianSymbolTableEntry"]
    
    C --> G["Set symbol properties"]
    D --> G
    E --> G  
    F --> G
    
    G --> H["st_value = virtual_address"]
    G --> I{"symbol_type check"}
    
    I -->|"TEXT or WEAK_SYMBOL"| J["st_info_type = STT_FUNC"]
    I -->|"Other types"| K["st_info_type = STT_OBJECT"]
    
    G --> L{"Binding determination"}
    L -->|"WEAK types"| M["st_info_binding = STB_WEAK"] 
    L -->|"is_global = True"| N["st_info_binding = STB_GLOBAL"]
    L -->|"Local symbol"| O["st_info_binding = STB_LOCAL"]
    
    G --> P{"Section assignment"}
    P -->|"ABSOLUTE type"| Q["st_shndx = SHN_ABS"]
    P -->|"Normal symbol"| R["Find section via _find_section()"]
    
    style J fill:#f9f9f9
    style N fill:#f9f9f9
```

Each kallsyms symbol is converted to the appropriate ELF symbol table entry class based on architecture properties. The conversion process maps kallsyms symbol types to ELF symbol properties:

**Symbol Type Mapping**:
- `TEXT` and `WEAK_SYMBOL_WITH_DEFAULT` → `STT_FUNC` (function symbols)
- All other types → `STT_OBJECT` (data symbols)

**Binding Classification**:
- Weak symbols → `STB_WEAK`
- Global symbols → `STB_GLOBAL`  
- Local symbols → `STB_LOCAL`

**Section Assignment**: Uses binary search via `_find_section()` to locate the appropriate section for each symbol's virtual address.

Sources: [vmlinux_to_elf/elf_symbolizer.py:182-213]()

## Section Address Resolution

The `_find_section()` function implements efficient binary search to map symbol addresses to their containing sections:

```python
def _find_section(address):
    lower_range, upper_range = 0, len(sections) - 1
    while lower_range < upper_range:
        middle = (lower_range + upper_range + 1) // 2
        if sections[middle].section_header.sh_addr <= address:
            lower_range = middle
        else:
            upper_range = middle - 1
    # Validate the section contains the address
    if (sections[lower_range].section_header.sh_addr <= address <= 
        sections[lower_range].section_header.sh_addr + sections[lower_range].section_header.sh_size):
        return sections[lower_range]
    return None
```

This approach provides O(log n) performance for symbol-to-section mapping during large symbol table processing.

Sources: [vmlinux_to_elf/elf_symbolizer.py:158-180]()

## Output Generation

The final step serializes the complete ELF structure to the output file using the ELF utilities framework. The `kernel.serialize(fd)` method handles all the low-level ELF format details including:

- Section header table construction
- String table encoding
- Symbol table entry serialization  
- Proper offset and size calculations

The output ELF file contains all recovered symbols with correct virtual addresses, making it suitable for analysis in tools like IDA Pro, Ghidra, and other reverse engineering platforms.

Sources: [vmlinux_to_elf/elf_symbolizer.py:217-221]()

---

# Page: Architecture Detection

# Architecture Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/architecture_detecter.py](vmlinux_to_elf/architecture_detecter.py)

</details>



This page documents the architecture detection system that automatically identifies the CPU architecture, endianness, and bit size of kernel binaries. The detection process enables the system to correctly parse and symbolize kernel images across different hardware platforms.

For information about the complete kernel processing pipeline, see [System Architecture](#1.1). For details on how architecture information is used during ELF generation, see [ELF File Generation](#2.3).

## Purpose and Detection Strategy

The architecture detection module analyzes raw kernel binaries to determine their target architecture by scanning for characteristic function prologue patterns. This approach leverages the fact that different CPU architectures use distinct instruction sequences when entering functions, creating detectable signatures within the compiled code.

The detection process serves two primary functions:
- Identifying the target architecture to enable proper symbol table parsing
- Determining endianness and bit size for correct ELF file generation

Sources: [vmlinux_to_elf/architecture_detecter.py:12-23]()

## Detection Flow

#### Architecture Detection Process Flow

```mermaid
flowchart TD
    A["guess_architecture()"] --> B["guess_architecture_special()"]
    B --> C{"Special patterns\nfound?"}
    C -->|Yes| D["Return architecture"]
    C -->|No| E["guess_architecture_common()"]
    E --> F["Scan for function\nprologues"]
    F --> G["Count matches per\narchitecture"]
    G --> H{"≥100 matches\nfound?"}
    H -->|Yes| I["Return best match"]
    H -->|No| J["ArchitectureGuessError"]
    
    style A fill:#e1f5fe
    style D fill:#c8e6c9
    style I fill:#c8e6c9
    style J fill:#ffcdd2
```

Sources: [vmlinux_to_elf/architecture_detecter.py:181-194]()

## Supported Architecture Types

The system supports detection of 15 different architecture variants through the `ArchitectureName` enum. Each architecture is associated with specific ELF machine types, bit sizes, and endianness properties.

#### Architecture Classification Matrix

```mermaid
graph TB
    subgraph "MIPS Family"
        A1["mipsle"] --> A2["EM_MIPS, 32-bit, Little-endian"]
        A3["mipsbe"] --> A4["EM_MIPS, 32-bit, Big-endian"]
        A5["mips64le"] --> A6["EM_MIPS, 64-bit, Little-endian"]
        A7["mips64be"] --> A8["EM_MIPS, 64-bit, Big-endian"]
        A9["mips16e"] --> A10["EM_MIPS, 32-bit, Big-endian"]
    end
    
    subgraph "x86 Family"
        B1["x86"] --> B2["EM_386, 32-bit, Little-endian"]
        B3["x86_64"] --> B4["EM_X86_64, 64-bit, Little-endian"]
    end
    
    subgraph "ARM Family"
        C1["armle"] --> C2["EM_ARM, 32-bit, Little-endian"]
        C3["armbe"] --> C4["EM_ARM, 32-bit, Big-endian"]
        C5["aarch64"] --> C6["EM_AARCH64, 64-bit, Little-endian"]
    end
    
    subgraph "Other Architectures"
        D1["powerpcbe"] --> D2["EM_PPC, 32-bit, Big-endian"]
        D3["powerpcle"] --> D4["EM_PPC, 32-bit, Little-endian"]
        D5["superhle"] --> D6["EM_SH, 32-bit, Little-endian"]
        D7["superhbe"] --> D8["EM_SH, 32-bit, Big-endian"]
        D9["sparc"] --> D10["EM_SPARC, 32-bit, Big-endian"]
        D11["arcompact"] --> D12["EM_ARCOMPACT, 32-bit, Little-endian"]
    end
```

Sources: [vmlinux_to_elf/architecture_detecter.py:28-45](), [vmlinux_to_elf/architecture_detecter.py:131-148]()

## Detection Algorithms

### Special Pattern Detection

The `guess_architecture_special()` function handles specific binary formats with known signatures. Currently, it detects UEFI boot stubs by checking for the MZ header and ARM-specific signatures.

| Pattern | Offset | Signature | Detected Architecture |
|---------|---------|-----------|----------------------|
| UEFI Boot Stub | 0x00-0x01 | `MZ` | Check for ARM signature |
| ARM UEFI | 0x38-0x3B | `ARMd` | `aarch64` |

Sources: [vmlinux_to_elf/architecture_detecter.py:153-161]()

### Function Prologue Detection

The `guess_architecture_common()` function uses regex patterns to identify characteristic function entry sequences. Each architecture has distinct prologue patterns that occur frequently in compiled kernel code.

#### Function Prologue Pattern Analysis

```mermaid
flowchart LR
    A["Raw kernel binary"] --> B["architecture_to_prologue_regex"]
    B --> C["Pattern matching\nwith findall()"]
    C --> D["Count matches per\narchitecture"]
    D --> E["Counter.most_common(1)"]
    E --> F{"Count ≥ 100?"}
    F -->|Yes| G["Return architecture"]
    F -->|No| H["Return None"]
    
    style A fill:#e3f2fd
    style G fill:#c8e6c9
    style H fill:#ffcdd2
```

Sources: [vmlinux_to_elf/architecture_detecter.py:166-176]()

## Function Prologue Patterns

The system uses regular expressions to detect architecture-specific function entry sequences. These patterns target the most common instruction sequences used when functions establish their stack frames.

### Key Prologue Signatures

| Architecture | Pattern | Description |
|-------------|---------|-------------|
| `x86` | `\x55\x89\xE5(?:\x83\xEC\|\x57\x56)` | `push ebp; mov esp, ebp` + stack allocation |
| `x86_64` | `\x55\x48\x89\xE5` | `push rbp; mov rbp, rsp` |
| `mipsle` | `.\xFF\xBD\x27..[\xA0-\xBF]\xAF` | Stack pointer adjustment (little-endian) |
| `mipsbe` | `\x27\xBD\xFF.\xAF[\xA0-\xBF]..` | Stack pointer adjustment (big-endian) |
| `powerpcbe` | `\x7C\x08\x02\xA6` | `mflr r0` (move from link register) |
| `armle` | `\x2D\xE9(?:...[\xE0-\xEF]){2}` | Register push sequence (little-endian) |
| `aarch64` | `\xc0\x03\x5f\xd6` | Function epilogue pattern (ret instruction) |

**Note**: Some patterns detect epilogues rather than prologues for architectures where epilogue patterns are more distinctive or reliable.

Sources: [vmlinux_to_elf/architecture_detecter.py:47-64]()

## ELF Machine Type Mapping

The detected architecture information is converted to ELF format specifications using the `architecture_name_to_elf_machine_and_is64bits_and_isbigendian` mapping. This enables proper ELF file generation with correct machine type, class, and data encoding fields.

### ELF Constants

The module defines ELF machine type constants based on the Linux kernel's ELF specification:

| Constant | Value | Architecture |
|----------|--------|-------------|
| `EM_386` | 3 | Intel 80386 |
| `EM_MIPS` | 8 | MIPS R3000 |
| `EM_PPC` | 20 | PowerPC |
| `EM_ARM` | 40 | ARM 32-bit |
| `EM_X86_64` | 62 | AMD x86-64 |
| `EM_AARCH64` | 183 | ARM 64-bit |
| `EM_ARCOMPACT` | 93 | ARCompact processor |

Sources: [vmlinux_to_elf/architecture_detecter.py:67-128]()

## Error Handling

The system raises `ArchitectureGuessError` when:
- No architecture patterns are detected with sufficient confidence (< 100 matches)
- Special pattern detection fails to identify known signatures

This ensures that downstream processing only occurs with reliable architecture detection results.

Sources: [vmlinux_to_elf/architecture_detecter.py:25-26](), [vmlinux_to_elf/architecture_detecter.py:189-190]()

---

# Page: User Guide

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)

</details>



This page covers how to install the vmlinux-to-elf package and its dependencies on your system. It includes both the core package components and optional compression format libraries required for full functionality.

For information about using the installed tools, see [Command Line Usage](#3.2). For development setup and contributing to the project, see [Development Setup](#6.2).

## Package Overview

The vmlinux-to-elf system installs as a Python package with two main components: the core library modules and command-line interface scripts. The installation process handles both required and optional dependencies for different compression format support.

Installation Dependencies and Components:
```mermaid
graph TB
    subgraph "Core Dependencies"
        A["lz4"]
        B["zstandard"] 
        C["python-lzo"]
    end
    
    subgraph "Installed Packages"
        D["vmlinux_to_elf"]
        E["vmlinux_to_elf.utils"]
    end
    
    subgraph "Command Line Scripts"
        F["vmlinux-to-elf"]
        G["kallsyms-finder"]
    end
    
    subgraph "Installation Methods"
        H["pip install"]
        I["setup.py install"]
        J["pip install -e ."]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> F
    D --> G
    E --> F
    E --> G
    
    H --> D
    I --> D
    J --> D
    
    H --> F
    I --> F
    J --> F
```

Sources: [setup.py:5-15]()

## Installation Methods

### Standard Installation

Install directly from the repository using pip:

```bash
pip install git+https://github.com/marin-m/vmlinux-to-elf
```

### Development Installation

For development or to install from a local clone:

```bash
git clone https://github.com/marin-m/vmlinux-to-elf
cd vmlinux-to-elf
pip install -e .
```

### Manual Installation

Using the setup script directly:

```bash
python setup.py install
```

Sources: [setup.py:3-15]()

## Dependencies

The package requires several compression libraries to handle different kernel image formats. The setup configuration automatically installs these dependencies.

Package Dependencies:
```mermaid
graph LR
    subgraph "Required Dependencies"
        A["lz4<br/>LZ4 compression support"]
        B["zstandard<br/>ZSTD compression support"]
        C["python-lzo<br/>LZO compression support"]
    end
    
    subgraph "Compression Format Coverage"
        D["LZ4 Legacy<br/>Magic: 02214c18"]
        E["LZ4<br/>Magic: 04224d18"]
        F["ZSTD<br/>Magic: 28b52ffd"]
        G["LZO<br/>Magic: 894c5a"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
```

Sources: [setup.py:11-12]()

### Dependency Details

| Package | Purpose | Source |
|---------|---------|---------|
| `lz4` | Handles LZ4 and LZ4 Legacy compressed kernels | PyPI |
| `zstandard` | Processes ZSTD compressed kernel images | PyPI |
| `python-lzo` | Supports LZO compressed kernels | Custom fork at clubby789/python-lzo |

The `python-lzo` dependency uses a specific fork to ensure compatibility with the kernel decompression requirements.

Sources: [setup.py:11-12]()

## Installed Components

After successful installation, the following components become available on your system:

### Python Packages

- `vmlinux_to_elf`: Main package containing core processing modules
- `vmlinux_to_elf.utils`: Utility functions and helper modules

### Command Line Scripts

- `vmlinux-to-elf`: Primary tool for converting kernel images to ELF files
- `kallsyms-finder`: Standalone utility for extracting kallsyms data

Sources: [setup.py:13-14]()

## Installation Verification

Verify the installation by checking that both command-line tools are available:

```bash
vmlinux-to-elf --help
kallsyms-finder --help
```

You can also verify the Python package import:

```python
import vmlinux_to_elf
import vmlinux_to_elf.utils
```

## Troubleshooting

### Missing Compression Support

If you encounter errors related to specific compression formats, ensure all dependencies installed correctly:

```bash
python -c "import lz4; import zstandard; import lzo"
```

### python-lzo Installation Issues

The `python-lzo` package requires compilation from source. Ensure you have:
- A C compiler (gcc, clang)
- Python development headers
- Git (for fetching the repository)

On Ubuntu/Debian:
```bash
sudo apt-get install build-essential python3-dev git
```

On Red Hat/CentOS:
```bash
sudo yum install gcc python3-devel git
```

Sources: [setup.py:12]()

---

# Page: Command Line Usage

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kallsyms-finder](kallsyms-finder)
- [vmlinux-to-elf](vmlinux-to-elf)
- [vmlinux_to_elf/main.py](vmlinux_to_elf/main.py)

</details>



This page provides comprehensive documentation for the command line interfaces of the vmlinux-to-elf toolset. It covers both the main `vmlinux-to-elf` tool for creating analyzable ELF files and the `kallsyms-finder` utility for symbol extraction only.

For information about the underlying processing components, see [Core Components](#2). For installation instructions, see [Installation](#3.1).

## Available Command Line Tools

The vmlinux-to-elf package provides two primary command line utilities:

| Tool | Primary Function | Output Format |
|------|------------------|---------------|
| `vmlinux-to-elf` | Convert kernel images to fully analyzable ELF files | Complete ELF file with symbols |
| `kallsyms-finder` | Extract and display kernel symbol tables | Text output similar to `/proc/kallsyms` |

### Tool Selection Decision Flow

```mermaid
flowchart TD
    A["Input: Kernel Image"] --> B{"What do you need?"}
    B --> C["Full ELF analysis<br/>(IDA Pro, Ghidra)"]
    B --> D["Symbol list only<br/>(scripting, grep)"]
    C --> E["vmlinux-to-elf"]
    D --> F["kallsyms-finder"]
    E --> G["Output: .elf file"]
    F --> H["Output: text symbols"]
```

Sources: [README.md:13-17](), [README.md:98-101]()

## vmlinux-to-elf Command Line Interface

The main `vmlinux-to-elf` tool converts kernel images into fully analyzable ELF files with recovered symbols.

### Basic Syntax

```bash
vmlinux-to-elf <input_file> <output_file> [options]
```

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `input_file` | Path to kernel image file | `vmlinux`, `vmlinuz`, `bzImage`, `zImage`, `kernel.bin` |
| `output_file` | Path for output ELF file | `kernel_with_symbols.elf` |

### Optional Arguments

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `--e-machine` | `DECIMAL_NUMBER` | Override ELF machine type | `--e-machine 62` (x86_64) |
| `--bit-size` | `32\|64` | Override architecture bit size | `--bit-size 64` |
| `--file-offset` | `HEX_NUMBER` | Override kernel start offset | `--file-offset 0x1000` |
| `--base-address` | `HEX_NUMBER` | Override base address | `--base-address 0xffffffff81000000` |

### Argument Processing Flow

```mermaid
flowchart TD
    A["CLI Arguments"] --> B["ArgumentParser"]
    B --> C{"Architecture<br/>Override?"}
    C -->|Yes| D["Validate e-machine<br/>and bit-size both set"]
    C -->|No| E["Auto-detection mode"]
    D --> F{"Valid pair?"}
    F -->|No| G["Error: Specify both<br/>or neither"]
    F -->|Yes| H["obtain_raw_kernel_from_file()"]
    E --> H
    H --> I["ElfSymbolizer()"]
    I --> J["Output ELF file"]
    G --> K["Exit with error"]
```

Sources: [vmlinux_to_elf/main.py:22-47](), [vmlinux_to_elf/main.py:49-56]()

### Usage Examples

#### Basic Conversion
```bash
vmlinux-to-elf vmlinuz kernel_analyzed.elf
```

#### With Architecture Override
```bash
vmlinux-to-elf --e-machine 62 --bit-size 64 kernel.bin kernel_x86_64.elf
```

#### With Custom Base Address
```bash
vmlinux-to-elf --base-address 0xffffffff81000000 vmlinux kernel_custom.elf
```

Sources: [README.md:15-17](), [README.md:105-135]()

## kallsyms-finder Command Line Interface

The `kallsyms-finder` tool extracts kernel symbol tables and outputs them in text format similar to `/proc/kallsyms`.

### Basic Syntax

```bash
kallsyms-finder <input_file> [options]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `input_file` | Path to kernel file for symbol extraction |

### Optional Arguments

| Option | Type | Description |
|--------|------|-------------|
| `--output` | `OUTPUT_FILE` | Save symbols to file instead of stdout |
| `--override-relative` | flag | Assume kallsyms offsets are absolute addresses |
| `--bit-size` | `32\|64` | Override input kernel bit size |

### Symbol Output Format

The tool outputs symbols in the format:
```
<address> <type> <symbol_name>
```

Where:
- `<address>` is hexadecimal (8 digits for 32-bit, 16 for 64-bit)
- `<type>` is a single character indicating symbol type (T, D, B, R, etc.)
- `<symbol_name>` is the recovered symbol name

### kallsyms-finder Processing Pipeline

```mermaid
flowchart TD
    A["input_file"] --> B["obtain_raw_kernel_from_file()"]
    B --> C["KallsymsFinder()"]
    C --> D["find_kallsyms_token_table()"]
    D --> E["parse_symbol_table()"]
    E --> F{"--output specified?"}
    F -->|Yes| G["Write to file"]
    F -->|No| H["Print to stdout"]
    G --> I["Symbol file created"]
    H --> J["Symbols displayed"]
```

Sources: [kallsyms-finder:1143-1183](), [kallsyms-finder:147-156]()

### Usage Examples

#### Extract to Console
```bash
kallsyms-finder vmlinux
```

#### Save to File
```bash
kallsyms-finder --output kernel_symbols.kallsyms vmlinux
```

#### Override Architecture Detection
```bash
kallsyms-finder --bit-size 64 --override-relative kernel.bin
```

Sources: [README.md:136-153]()

## Common Usage Patterns

### Compressed Kernel Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "vmlinux-to-elf"
    participant Decomp as "vmlinuz_decompressor"
    participant Finder as "KallsymsFinder"
    participant Symbolizer as "ElfSymbolizer"

    User->>CLI: "vmlinux-to-elf vmlinuz.gz output.elf"
    CLI->>Decomp: "obtain_raw_kernel_from_file()"
    Note over Decomp: "Detect and decompress<br/>GZIP/XZ/LZMA/etc"
    Decomp-->>CLI: "Raw kernel bytes"
    CLI->>Finder: "Extract kallsyms symbols"
    Finder-->>CLI: "Symbol data"
    CLI->>Symbolizer: "Create ELF with symbols"
    Symbolizer-->>User: "Analyzable ELF file"
```

### Quick Symbol Inspection Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "kallsyms-finder"
    participant Finder as "KallsymsFinder"

    User->>CLI: "kallsyms-finder kernel.bin"
    CLI->>Finder: "Extract symbols only"
    Finder-->>CLI: "Symbol addresses and names"
    CLI-->>User: "Text output to stdout"
    
    Note over User: "Pipe to grep, awk, etc.<br/>for analysis"
```

Sources: [vmlinux_to_elf/main.py:59-68](), [kallsyms-finder:160-170]()

## Troubleshooting Options

### Architecture Detection Issues

When automatic architecture detection fails, both tools provide override options:

| Problem | Solution | Example |
|---------|----------|---------|
| Unknown architecture | Use `--e-machine` + `--bit-size` | `--e-machine 40 --bit-size 32` (ARM) |
| Wrong bit size detected | Use `--bit-size` only | `--bit-size 64` |
| KASLR/PIE kernels | Use `--base-address` | `--base-address 0xffffffff81000000` |

### Symbol Extraction Issues

| Problem | Tool | Solution |
|---------|------|----------|
| Relative address errors | `kallsyms-finder` | Add `--override-relative` |
| No symbols found | Both | Check if `CONFIG_KALLSYMS` was enabled |
| Compressed symbol issues | Both | Verify decompression worked correctly |

### Error Messages and Solutions

```mermaid
flowchart TD
    A["Error Encountered"] --> B{"Error Type?"}
    B --> C["Architecture could not<br/>be guessed"]
    B --> D["No embedded symbol<br/>table found"]
    B --> E["Invalid argument<br/>combination"]
    
    C --> F["Add --e-machine and<br/>--bit-size arguments"]
    D --> G["Check CONFIG_KALLSYMS<br/>in kernel build"]
    E --> H["Specify both architecture<br/>args or neither"]
```

Sources: [vmlinux_to_elf/main.py:70-74](), [kallsyms-finder:165-168](), [kallsyms-finder:122-123]()

## Advanced Usage Scenarios

### Cross-Architecture Analysis

For analyzing kernels from different architectures:

```bash
# ARM64 kernel
vmlinux-to-elf --e-machine 183 --bit-size 64 Image.gz arm64_kernel.elf

# MIPS big-endian kernel  
vmlinux-to-elf --e-machine 8 --bit-size 32 vmlinux.mips mips_kernel.elf
```

### Android Boot Image Processing

```bash
# Extract from Android boot.img
vmlinux-to-elf boot.img android_kernel.elf

# Just get symbols from boot.img
kallsyms-finder boot.img --output android_symbols.txt
```

### Embedded Systems Workflow

```bash
# Step 1: Quick symbol check
kallsyms-finder firmware.bin | grep -E "(init|main|setup)"

# Step 2: Full analysis if symbols look good
vmlinux-to-elf firmware.bin --base-address 0x80000000 analyzed_firmware.elf
```

Sources: [README.md:34](), [README.md:94-96]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/tests.py](vmlinux_to_elf/tests.py)

</details>



This page covers the testing infrastructure and provides practical examples of using the vmlinux-to-elf tools. It demonstrates how to validate the system's functionality and shows typical usage patterns for processing different types of kernel images.

For installation instructions, see [Installation](#3.1). For complete command-line reference, see [Command Line Usage](#3.2).

## Test Infrastructure

The vmlinux-to-elf project includes a comprehensive testing system that validates the ability to process real kernel images. The test infrastructure is designed to work with a collection of actual kernel files from various distributions and architectures.

### Test Script Architecture

```mermaid
graph TB
    subgraph "Test Input"
        A[test_kernels.txt] --> B["File paths list<br/>(one per line)"]
    end
    
    subgraph "Test Execution"
        C[tests.py] --> D[obtain_raw_kernel_from_file]
        C --> E[ElfSymbolizer]
        B --> C
    end
    
    subgraph "Test Output"
        F[tests_output/] --> G["Reconstructed ELF files<br/>(*.elf)"]
        E --> F
        C --> H["Console logging<br/>(SUCCESS/ERROR)"]
    end
    
    subgraph "Core Components Tested"
        D --> I[vmlinuz_decompressor]
        E --> J[elf_symbolizer]
        I --> K[kallsyms_finder]
        J --> K
    end
```

**Test Workflow Components**

Sources: [vmlinux_to_elf/tests.py:19-26](), [vmlinux_to_elf/tests.py:62-67]()

### Test Configuration

The test system requires a configuration file that specifies which kernel images to test:

| File | Purpose | Format |
|------|---------|---------|
| `test_kernels.txt` | List of kernel file paths | One absolute path per line |
| `tests_output/` | Output directory | Auto-created directory for ELF files |

The test script expects `test_kernels.txt` to contain absolute paths to kernel files, such as:
```
/boot/vmlinuz-5.4.0-42-generic
/path/to/custom/kernel.bin
/home/user/android-kernel/boot.img
```

Sources: [vmlinux_to_elf/tests.py:35-36](), [vmlinux_to_elf/tests.py:46-50]()

## Running Tests

### Basic Test Execution

To run the test suite, first create your test configuration file and then execute the test script:

```bash
# Create test configuration
echo "/boot/vmlinuz-$(uname -r)" > vmlinux_to_elf/test_kernels.txt

# Run tests
python3 vmlinux_to_elf/tests.py
```

### Test Process Flow

```mermaid
sequenceDiagram
    participant User
    participant TestScript as "tests.py"
    participant Decompressor as "obtain_raw_kernel_from_file"
    participant Symbolizer as "ElfSymbolizer"
    participant FileSystem as "File System"
    
    User->>TestScript: "python3 tests.py"
    TestScript->>FileSystem: "Read test_kernels.txt"
    FileSystem-->>TestScript: "List of kernel paths"
    
    loop "For each kernel file"
        TestScript->>FileSystem: "Read kernel file"
        FileSystem-->>TestScript: "Raw file contents"
        TestScript->>Decompressor: "obtain_raw_kernel_from_file(contents)"
        Decompressor-->>TestScript: "Decompressed kernel data"
        TestScript->>Symbolizer: "ElfSymbolizer(raw_data, output_path)"
        
        alt "Success"
            Symbolizer-->>TestScript: "ELF file created"
            TestScript->>User: "Log: SUCCESS"
        else "Failure"
            Symbolizer-->>TestScript: "Exception"
            TestScript->>User: "Log: ERROR + traceback"
        end
    end
```

Sources: [vmlinux_to_elf/tests.py:55-67]()

### Test Output Interpretation

The test script provides detailed logging output that shows the processing status for each kernel:

| Log Level | Message Type | Meaning |
|-----------|--------------|---------|
| `INFO` | `Testing <filename>` | Starting to process a kernel file |
| `ERROR` | `=> No symbols!` | Symbol extraction failed |
| Exception traceback | Detailed error information | Specific failure cause |

Sources: [vmlinux_to_elf/tests.py:44](), [vmlinux_to_elf/tests.py:66-67]()

## Example Usage Patterns

### Command Line Examples

Here are common usage patterns for the vmlinux-to-elf tools:

```bash
# Convert a compressed kernel to ELF
vmlinux-to-elf /boot/vmlinuz-5.4.0-42-generic ./kernel.elf

# Extract kallsyms only (no ELF generation)
kallsyms-finder /boot/vmlinuz-5.4.0-42-generic

# Process Android boot image
vmlinux-to-elf boot.img ./android-kernel.elf

# Handle custom kernel format
vmlinux-to-elf ./custom-kernel.bin ./output.elf
```

### Processing Different Kernel Types

```mermaid
graph TB
    subgraph "Input Kernel Types"
        A["vmlinuz<br/>(GZIP compressed)"]
        B["bzImage<br/>(Multi-format compressed)"]
        C["boot.img<br/>(Android format)"]
        D["kernel.bin<br/>(Raw kernel)"]
        E["vmlinux<br/>(Stripped ELF)"]
    end
    
    subgraph "Processing Pipeline"
        F[obtain_raw_kernel_from_file] --> G[Architecture Detection]
        G --> H[kallsyms_finder.find_kallsyms_token_table]
        H --> I[kallsyms_finder.find_kallsyms_addresses]
        I --> J[ElfSymbolizer.create_elf_file]
    end
    
    subgraph "Output Results"
        K["Symbolized ELF<br/>(Ready for analysis)"]
        L["kallsyms Text<br/>(Symbol list)"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    J --> K
    I --> L
```

Sources: [vmlinux_to_elf/tests.py:20-25](), [vmlinux_to_elf/tests.py:62-64]()

### Test File Naming Convention

The test system automatically generates output filenames using a slugification process:

| Input Path | Slugified Output |
|------------|------------------|
| `/boot/vmlinuz-5.4.0-42-generic` | `boot-vmlinuz-5-4-0-42-generic.elf` |
| `/home/user/android-kernel/boot.img` | `home-user-android-kernel-boot-img.elf` |
| `/path/to/custom.kernel.bin` | `path-to-custom-kernel-bin.elf` |

The `slugify` function converts file paths to safe filenames by replacing non-alphanumeric characters with hyphens.

Sources: [vmlinux_to_elf/tests.py:38-40](), [vmlinux_to_elf/tests.py:64]()

## Test Results and Validation

### Success Indicators

A successful test run produces:

1. **Console Output**: INFO messages showing progress through each kernel file
2. **ELF Files**: Generated `.elf` files in the `tests_output/` directory
3. **No Exceptions**: Clean completion without error tracebacks

### Failure Analysis

When tests fail, the system provides diagnostic information:

```mermaid
graph TB
    subgraph "Failure Types"
        A["Decompression Failure<br/>(Unsupported format)"]
        B["Architecture Detection Failure<br/>(Unknown architecture)"]
        C["kallsyms Not Found<br/>(Stripped or missing)"]
        D["Symbol Parsing Error<br/>(Corrupted data)"]
    end
    
    subgraph "Diagnostic Output"
        E["Exception Traceback<br/>(Detailed error location)"]
        F["Error Message<br/>('=> No symbols!')"]
        G["Log Context<br/>(Which file failed)"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> E
    
    E --> G
    F --> G
```

Common failure scenarios include:
- **Unsupported compression**: Kernel uses compression format not supported
- **Missing kallsyms**: Kernel was compiled without `CONFIG_KALLSYMS`
- **Architecture mismatch**: Unknown or unsupported CPU architecture
- **Corrupted data**: File truncation or modification

Sources: [vmlinux_to_elf/tests.py:65-67]()

### Validation Steps

To validate test results:

1. Check that ELF files are created in `tests_output/`
2. Verify ELF files can be opened in analysis tools (IDA Pro, Ghidra, readelf)
3. Confirm symbol tables contain reasonable kernel symbols
4. Test with `file` command to verify ELF format correctness

The test system serves both as a validation tool for development and as practical examples for users learning to use the vmlinux-to-elf tools with their own kernel images.

Sources: [vmlinux_to_elf/tests.py:52](), [vmlinux_to_elf/tests.py:64]()

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/utils/elf.py](vmlinux_to_elf/utils/elf.py)
- [vmlinux_to_elf/utils/lz4_legacy.py](vmlinux_to_elf/utils/lz4_legacy.py)
- [vmlinux_to_elf/utils/pretty_print.py](vmlinux_to_elf/utils/pretty_print.py)

</details>



This section provides technical documentation for developers working on the vmlinux-to-elf codebase or integrating with its components. It covers the internal APIs, data structures, and utility modules that form the foundation of the kernel symbol extraction and ELF generation system.

For information about the high-level system architecture and component interactions, see [System Architecture](#1.1). For practical usage of the command-line tools, see [Command Line Usage](#3.2). For details on the kallsyms format and kernel-specific data structures, see [Kallsyms Data Structures](#5.1).

## Core Development Architecture

The vmlinux-to-elf system is built around a modular architecture with clear separation between ELF file handling, compression format support, and utility functions. The codebase follows a structured approach where low-level ELF operations are abstracted through dedicated utility classes.

```mermaid
graph TB
    subgraph "Utility Layer"
        A["ElfFile"] --> B["ElfSection"]
        B --> C["ElfSymtab"]
        B --> D["ElfStrtab"] 
        B --> E["ElfProgbits"]
        B --> F["ElfNoBits"]
        G["VariableEndiannessAndWordsizeStructure"] --> H["ElfFileHeader"]
        G --> I["ElfSectionHeader"]
        G --> J["SymbolTableEntry variants"]
    end
    
    subgraph "Compression Support"
        K["decompress_lz4_buffer()"] --> L["lz4.block.decompress"]
        M["Format Detection"] --> N["Legacy LZ4 Handler"]
    end
    
    subgraph "Pretty Printing"
        O["pretty_print_structure()"] --> P["structure_to_key_values_strings()"]
        O --> Q["pretty_print_table()"]
        R["pretty_print_header()"] --> S["ASCII Table Generation"]
    end
    
    A --> G
    C --> J
    D --> P
```

Sources: [vmlinux_to_elf/utils/elf.py:129-193](), [vmlinux_to_elf/utils/lz4_legacy.py:16-41](), [vmlinux_to_elf/utils/pretty_print.py:78-82]()

## ELF File Handling Framework

The ELF utilities provide a comprehensive framework for parsing, manipulating, and generating ELF files with proper handling of different architectures and endianness configurations.

### Core ELF Classes

```mermaid
classDiagram
    class ElfFile {
        +is_big_endian: bool
        +is_64_bits: bool
        +sections: List[ElfSection]
        +section_string_table: ElfStrtab
        +file_header: ElfFileHeader
        +segments: List[ProgramHeaderEntry]
        +from_bytes(data) ElfFile
        +unserialize(data)
        +serialize(data)
    }
    
    class ElfSection {
        +section_name: str
        +section_header: ElfSectionHeader
        +section_contents: bytes
        +elf_file: ElfFile
        +from_bytes(data, elf_file) ElfSection
        +unserialize(data)
        +serialize(data)
        +post_unserialize()
        +pre_serialize()
    }
    
    class ElfSymtab {
        +string_table: ElfSection
        +symbol_table: List[SymbolTableEntry]
        +_unserialize_contents(data)
        +_serialize_contents(data)
    }
    
    class ElfStrtab {
        +_cache: Dict
        +_raw_string_table: bytes
        +return_string_from_offset(offset) str
        +add_string_and_return_offset(string) int
    }
    
    class VariableEndiannessAndWordsizeStructure {
        +is_big_endian: bool
        +is_64_bits: bool
        +unserialize(data)
        +serialize(data)
        +pretty_print()
    }
    
    ElfFile *-- ElfSection
    ElfSection <|-- ElfSymtab
    ElfSection <|-- ElfStrtab
    ElfSection <|-- ElfProgbits
    ElfSection <|-- ElfNoBits
    VariableEndiannessAndWordsizeStructure <|-- ElfFileHeader
    VariableEndiannessAndWordsizeStructure <|-- ElfSectionHeader
```

Sources: [vmlinux_to_elf/utils/elf.py:129-193](), [vmlinux_to_elf/utils/elf.py:387-433](), [vmlinux_to_elf/utils/elf.py:646-748](), [vmlinux_to_elf/utils/elf.py:750-785]()

### Architecture-Aware Structure Handling

The `VariableEndiannessAndWordsizeStructure` class provides dynamic structure generation that adapts to different target architectures at runtime.

```mermaid
graph LR
    subgraph "Runtime Structure Generation"
        A["VariableEndiannessAndWordsizeStructure.__new__()"] --> B["BigEndianStructure or LittleEndianStructure"]
        B --> C["Dynamic _fields_ adaptation"]
        C --> D["c_uint64 -> c_uint32 for 32-bit"]
        C --> E["Preserve c_uint64 for 64-bit"]
    end
    
    subgraph "Symbol Table Variants"
        F["Elf32LittleEndianSymbolTableEntry"] --> G["st_name, st_value, st_size, st_info"]
        H["Elf32BigEndianSymbolTableEntry"] --> I["Different st_info field order"]
        J["Elf64LittleEndianSymbolTableEntry"] --> K["64-bit st_value, st_size"]
        L["Elf64BigEndianSymbolTableEntry"] --> M["64-bit + big-endian field order"]
    end
    
    A --> F
    A --> H
    A --> J
    A --> L
```

Sources: [vmlinux_to_elf/utils/elf.py:76-126](), [vmlinux_to_elf/utils/elf.py:587-642](), [vmlinux_to_elf/utils/elf.py:666-677]()

### Section Type Mapping

The ELF framework uses a bidirectional mapping system to automatically instantiate the correct section class based on the `sh_type` field in section headers.

| Section Type | Class | Purpose |
|--------------|-------|---------|
| `SHT_NULL` | `ElfNullSection` | Inactive section placeholder |
| `SHT_PROGBITS` | `ElfProgbits` | Program-defined data with virtual address |
| `SHT_NOBITS` | `ElfNoBits` | Zero-filled section (BSS) |
| `SHT_SYMTAB` | `ElfSymtab` | Static symbol table |
| `SHT_DYNSYM` | `ElfDynsym` | Dynamic symbol table |
| `SHT_STRTAB` | `ElfStrtab` | String table with caching |
| `SHT_RELA` | `ElfRela` | Relocation entries with addend |
| `SHT_REL` | `ElfRel` | Relocation entries without addend |

Sources: [vmlinux_to_elf/utils/elf.py:994-1007](), [vmlinux_to_elf/utils/elf.py:324-354](), [vmlinux_to_elf/utils/elf.py:422-432]()

## Compression Format Support

The system includes specialized handling for legacy compression formats commonly found in older kernel images.

### LZ4 Legacy Format Handler

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "decompress_lz4_buffer()"
    participant Validator as "Magic Check"
    participant Decompressor as "lz4.block.decompress"
    
    Client->>Handler: BytesIO with LZ4 data
    Handler->>Validator: Check magic 0x184C2102
    Validator-->>Handler: Validate legacy format
    
    loop For each compressed block
        Handler->>Handler: Read 4-byte block size
        Handler->>Handler: Read compressed block data
        Handler->>Decompressor: decompress(block, MAX_SIZE)
        Decompressor-->>Handler: Uncompressed block
        Handler->>Handler: Append to output stream
    end
    
    Handler-->>Client: Complete uncompressed data
```

The legacy LZ4 decompressor handles the older format (magic `0x184C2102`) by reading variable-sized blocks and decompressing each one individually with a maximum block size of 8MB.

Sources: [vmlinux_to_elf/utils/lz4_legacy.py:16-41](), [vmlinux_to_elf/utils/lz4_legacy.py:18-20]()

## Pretty Printing and Debugging

The pretty printing utilities provide structured output for debugging ELF structures and displaying parsed data in human-readable formats.

### Structure Display Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        A["ctypes_structure"] --> B["structure_to_key_values_strings()"]
        B --> C["Field name transformation"]
        C --> D["Value type detection"]
        D --> E["Enum resolution"]
    end
    
    subgraph "Output Formatting"
        E --> F["pretty_print_structure()"]
        F --> G["pretty_print_table()"]
        G --> H["ASCII table generation"]
        H --> I["Column width calculation"]
        I --> J["Formatted output"]
    end
    
    subgraph "Special Handlers"
        K["bytes values"] --> L["ASCII decode"]
        M["int values"] --> N["Hex format (0x%08x)"]
        O["enum values"] --> P["Enum name lookup"]
    end
    
    D --> K
    D --> M
    D --> O
```

The pretty printing system automatically transforms ctypes structure fields into human-readable format by:
- Converting `field_name` to `Field name`
- Displaying integers as hexadecimal values
- Resolving enum values to their symbolic names
- Handling byte arrays as ASCII strings

Sources: [vmlinux_to_elf/utils/pretty_print.py:36-70](), [vmlinux_to_elf/utils/pretty_print.py:78-82](), [vmlinux_to_elf/utils/pretty_print.py:111-140]()

### Enum Field Resolution

The pretty printing system includes automatic enum resolution for ELF structure fields through a mapping table that connects field names to their corresponding enum types.

```python
field_name_to_structure = {
    key.lower(): value for key, value in vars(elf).items()
    if 'FLAGS' not in key
}
```

This allows fields like `e_type`, `sh_type`, and `st_info_type` to be displayed with their symbolic names instead of raw integer values.

Sources: [vmlinux_to_elf/utils/pretty_print.py:150-153](), [vmlinux_to_elf/utils/pretty_print.py:55-64]()

---

# Page: ELF Utilities

# ELF Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/utils/elf.py](vmlinux_to_elf/utils/elf.py)

</details>



This document covers the low-level ELF file parsing and serialization utilities that form the foundation of the vmlinux-to-elf system. These utilities provide comprehensive support for reading, manipulating, and writing ELF files with proper handling of different architectures, endianness, and word sizes.

For information about how these utilities are used in the high-level symbol extraction process, see [ELF File Generation](#2.3). For details on supported architectures, see [Supported Architectures](#5.2).

## Core Architecture

The ELF utilities are built around a flexible class hierarchy that can adapt to different ELF file formats while maintaining a consistent interface. The system centers on the `ElfFile` class which orchestrates the parsing and serialization of all ELF components.

```mermaid
graph TB
    subgraph "Core Classes"
        ElfFile["ElfFile<br/>Main container"]
        ElfFileHeader["ElfFileHeader<br/>ELF header structure"]
        ElfSection["ElfSection<br/>Base section class"]
        VariableStructure["VariableEndiannessAndWordsizeStructure<br/>Architecture adaptation base"]
    end
    
    subgraph "Section Types"
        ElfProgbits["ElfProgbits<br/>Code/data sections"]
        ElfNoBits["ElfNoBits<br/>BSS sections"]
        ElfSymtab["ElfSymtab<br/>Symbol tables"]
        ElfStrtab["ElfStrtab<br/>String tables"]
        ElfRel["ElfRel<br/>Relocations"]
        ElfRela["ElfRela<br/>Relocations with addend"]
        ElfDynsym["ElfDynsym<br/>Dynamic symbols"]
    end
    
    subgraph "Support Structures"
        SymbolEntries["Symbol Table Entries<br/>32/64-bit, LE/BE variants"]
        RelocationEntries["Relocation Entries<br/>32/64-bit, LE/BE variants"]
        ProgramHeaders["Program Header Entries<br/>Segment definitions"]
    end
    
    ElfFile --> ElfFileHeader
    ElfFile --> ElfSection
    ElfSection --> VariableStructure
    
    ElfSection --> ElfProgbits
    ElfSection --> ElfNoBits
    ElfSection --> ElfSymtab
    ElfSection --> ElfStrtab
    ElfSection --> ElfRel
    ElfSection --> ElfRela
    ElfSymtab --> ElfDynsym
    
    ElfSymtab --> SymbolEntries
    ElfRel --> RelocationEntries
    ElfFile --> ProgramHeaders
```

Sources: [vmlinux_to_elf/utils/elf.py:129-207](), [vmlinux_to_elf/utils/elf.py:994-1007]()

## Variable Architecture Support

The system handles different CPU architectures through the `VariableEndiannessAndWordsizeStructure` metaclass, which dynamically generates structure classes with appropriate field sizes and byte ordering.

```mermaid
graph LR
    subgraph "Architecture Parameters"
        is_big_endian["is_big_endian<br/>Boolean flag"]
        is_64_bits["is_64_bits<br/>Word size flag"]
    end
    
    subgraph "Dynamic Class Generation"
        metaclass["VariableEndiannessAndWordsizeStructure<br/>__new__ method"]
        BigEndianStructure["BigEndianStructure<br/>ctypes base"]
        LittleEndianStructure["LittleEndianStructure<br/>ctypes base"]
    end
    
    subgraph "Generated Classes"
        Elf32LE["32-bit Little Endian<br/>Structure"]
        Elf32BE["32-bit Big Endian<br/>Structure"]
        Elf64LE["64-bit Little Endian<br/>Structure"]
        Elf64BE["64-bit Big Endian<br/>Structure"]
    end
    
    is_big_endian --> metaclass
    is_64_bits --> metaclass
    
    metaclass --> BigEndianStructure
    metaclass --> LittleEndianStructure
    
    metaclass --> Elf32LE
    metaclass --> Elf32BE
    metaclass --> Elf64LE
    metaclass --> Elf64BE
```

The field size adaptation automatically converts 64-bit types to 32-bit equivalents when `is_64_bits` is False:

| Original Type | 32-bit Equivalent |
|---------------|-------------------|
| `c_int64` | `c_int32` |
| `c_uint64` | `c_uint32` |

Sources: [vmlinux_to_elf/utils/elf.py:76-127](), [vmlinux_to_elf/utils/elf.py:98-107]()

## Section Type System

The ELF utilities provide specialized section classes for different ELF section types, with automatic type detection during parsing and proper serialization support.

### Section Type Mapping

The system maintains bidirectional mappings between section types and handler classes:

| Section Type | Handler Class | Purpose |
|--------------|---------------|---------|
| `SHT_NULL` | `ElfNullSection` | Empty sections |
| `SHT_PROGBITS` | `ElfProgbits` | Code and data |
| `SHT_NOBITS` | `ElfNoBits` | Uninitialized data (BSS) |
| `SHT_SYMTAB` | `ElfSymtab` | Symbol tables |
| `SHT_STRTAB` | `ElfStrtab` | String tables |
| `SHT_RELA` | `ElfRela` | Relocations with addend |
| `SHT_REL` | `ElfRel` | Relocations without addend |
| `SHT_DYNSYM` | `ElfDynsym` | Dynamic symbol tables |

Sources: [vmlinux_to_elf/utils/elf.py:994-1007](), [vmlinux_to_elf/utils/elf.py:324-355]()

### Section Processing Pipeline

```mermaid
graph TB
    subgraph "Section Discovery"
        from_bytes["ElfSection.from_bytes()"]
        header_parse["Parse section header"]
        type_detection["Detect SH_TYPE"]
        class_selection["Select handler class"]
    end
    
    subgraph "Content Processing"
        unserialize["unserialize()"]
        unserialize_contents["_unserialize_contents()"]
        post_unserialize["post_unserialize()"]
    end
    
    subgraph "Linking Phase"
        string_linking["Link to string tables"]
        symbol_linking["Link to symbol tables"]
        section_naming["Resolve section names"]
    end
    
    from_bytes --> header_parse
    header_parse --> type_detection
    type_detection --> class_selection
    class_selection --> unserialize
    unserialize --> unserialize_contents
    unserialize_contents --> post_unserialize
    post_unserialize --> string_linking
    post_unserialize --> symbol_linking
    post_unserialize --> section_naming
```

Sources: [vmlinux_to_elf/utils/elf.py:411-432](), [vmlinux_to_elf/utils/elf.py:434-460]()

## Symbol Table Management

The `ElfSymtab` class provides comprehensive symbol table handling with support for different symbol entry formats and automatic string table linking.

### Symbol Entry Variants

The system defines four symbol entry classes to handle all architecture combinations:

```mermaid
graph TB
    subgraph "Symbol Entry Classes"
        Elf32LE["Elf32LittleEndianSymbolTableEntry"]
        Elf32BE["Elf32BigEndianSymbolTableEntry"]
        Elf64LE["Elf64LittleEndianSymbolTableEntry"]
        Elf64BE["Elf64BigEndianSymbolTableEntry"]
    end
    
    subgraph "Field Ordering Differences"
        LE_Order["Little Endian:<br/>st_info_type (4 bits)<br/>st_info_binding (4 bits)"]
        BE_Order["Big Endian:<br/>st_info_binding (4 bits)<br/>st_info_type (4 bits)"]
    end
    
    subgraph "Word Size Differences"
        Bits32["32-bit: st_value before st_info"]
        Bits64["64-bit: st_info before st_value"]
    end
    
    Elf32LE --> LE_Order
    Elf64LE --> LE_Order
    Elf32BE --> BE_Order
    Elf64BE --> BE_Order
    
    Elf32LE --> Bits32
    Elf32BE --> Bits32
    Elf64LE --> Bits64
    Elf64BE --> Bits64
```

### Symbol Processing Flow

The symbol table processing involves multiple phases to resolve all references:

```mermaid
sequenceDiagram
    participant Parser as "ElfSymtab"
    participant StringTable as "ElfStrtab"
    participant Sections as "Section List"
    
    Parser->>Parser: "_unserialize_contents()"
    Note over Parser: Parse raw symbol entries
    
    Parser->>Parser: "post_unserialize()"
    Parser->>StringTable: "return_string_from_offset()"
    Note over StringTable: Resolve symbol names
    
    Parser->>Sections: "sections[st_shndx]"
    Note over Sections: Link to associated sections
    
    Parser->>Parser: "pre_serialize()"
    Parser->>StringTable: "add_string_and_return_offset()"
    Note over StringTable: Update string table
    
    Parser->>Sections: "sections.index()"
    Note over Sections: Update section indices
```

Sources: [vmlinux_to_elf/utils/elf.py:646-743](), [vmlinux_to_elf/utils/elf.py:587-642]()

## String Table Operations

The `ElfStrtab` class manages null-terminated string storage with caching for efficient lookups and deduplication.

### String Table Structure

| Operation | Method | Purpose |
|-----------|--------|---------|
| String Lookup | `return_string_from_offset()` | Get string at byte offset |
| String Addition | `add_string_and_return_offset()` | Add string, return offset |
| Cache Management | `_cache` dictionary | Optimize duplicate detection |

### Caching Strategy

```mermaid
graph LR
    subgraph "String Operations"
        add_string["add_string_and_return_offset()"]
        check_cache["Check _cache dict"]
        append_string["Append to _raw_string_table"]
        update_cache["Update _cache mapping"]
    end
    
    subgraph "Cache Structure"
        cache_dict["_cache: Dict[str, int]<br/>string -> offset mapping"]
        raw_table["_raw_string_table: bytes<br/>null-terminated strings"]
    end
    
    add_string --> check_cache
    check_cache -->|"Hit"| cache_dict
    check_cache -->|"Miss"| append_string
    append_string --> update_cache
    update_cache --> cache_dict
    append_string --> raw_table
```

Sources: [vmlinux_to_elf/utils/elf.py:750-786]()

## Serialization Pipeline

The ELF utilities implement a multi-phase serialization process that ensures proper file layout and cross-references.

### Serialization Phases

```mermaid
graph TB
    subgraph "Phase 1: Pre-serialization"
        pre_serialize["pre_serialize() for all sections"]
        update_strings["Update string table references"]
        update_indices["Update section/symbol indices"]
    end
    
    subgraph "Phase 2: Layout Calculation"
        calc_offsets["Calculate section offsets"]
        calc_alignment["Apply section alignment"]
        calc_segments["Generate program headers"]
    end
    
    subgraph "Phase 3: Content Writing"
        write_sections["Write section contents"]
        write_headers["Write section headers"]
        write_segments["Write program headers"]
        write_file_header["Write ELF file header"]
    end
    
    pre_serialize --> update_strings
    update_strings --> update_indices
    update_indices --> calc_offsets
    calc_offsets --> calc_alignment
    calc_alignment --> calc_segments
    calc_segments --> write_sections
    write_sections --> write_headers
    write_headers --> write_segments
    write_segments --> write_file_header
```

### File Layout Strategy

The serializer arranges file components in this order:
1. ELF file header
2. Section headers
3. Section contents (with alignment)
4. Program headers

Sources: [vmlinux_to_elf/utils/elf.py:209-308](), [vmlinux_to_elf/utils/elf.py:471-515]()

## Type Definitions and Constants

The module provides comprehensive ELF constants and type definitions:

### ELF Header Constants

| Category | Examples | Usage |
|----------|----------|-------|
| File Class | `ELFCLASS32`, `ELFCLASS64` | Word size detection |
| Data Encoding | `ELFDATA2LSB`, `ELFDATA2MSB` | Endianness detection |
| File Type | `ET_EXEC`, `ET_DYN`, `ET_REL` | Executable type |
| Section Flags | `SHF_ALLOC`, `SHF_EXECINSTR` | Section properties |

### Symbol Constants

| Type | Binding | Usage |
|------|---------|-------|
| `STT_FUNC` | `STB_GLOBAL` | Global function symbols |
| `STT_OBJECT` | `STB_LOCAL` | Local data symbols |
| `STT_SECTION` | `STB_LOCAL` | Section reference symbols |

Sources: [vmlinux_to_elf/utils/elf.py:1011-1051](), [vmlinux_to_elf/utils/elf.py:562-585]()

---

# Page: Compression Format Support

# Compression Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/utils/lz4_legacy.py](vmlinux_to_elf/utils/lz4_legacy.py)
- [vmlinux_to_elf/vmlinuz_decompressor.py](vmlinux_to_elf/vmlinuz_decompressor.py)

</details>



This document covers the compression format detection and decompression system used by vmlinux-to-elf to handle various compressed kernel image formats. The system automatically identifies and decompresses kernel images compressed with standard Linux kernel compression algorithms, as well as special container formats like Android boot images.

For information about the overall kernel decompression process, see [Kernel Decompression](#2.2). For details on ELF file generation from decompressed kernels, see [ELF File Generation](#2.3).

## Format Detection and Decompression Pipeline

The compression format support is implemented primarily in the `vmlinuz_decompressor` module, which provides a two-stage process: format detection using magic byte signatures, followed by format-specific decompression.

### Decompression Flow

```mermaid
flowchart TD
    A["obtain_raw_kernel_from_file()"] --> B["Check fixed offsets (0, file end)"]
    B --> C["try_decompress_at() for each offset"]
    C --> D{"Signature match?"}
    D -->|Yes| E["Format-specific decompression"]
    D -->|No| F["Scan entire file for signatures"]
    F --> G["try_decompress_at() for each found signature"]
    G --> H{"Decompression successful?"}
    H -->|Yes| I["Return decompressed kernel"]
    H -->|No| J["Return original file"]
    E --> K{"Decompression successful?"}
    K -->|Yes| I
    K -->|No| F
```

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:256-294]()

### Signature Detection System

The `Signature` class defines magic byte patterns for all supported formats and provides detection utilities:

```mermaid
classDiagram
    class Signature {
        +bytes Compressed_GZIP
        +bytes Compressed_XZ  
        +bytes Compressed_LZMA
        +bytes Compressed_BZ2
        +bytes Compressed_LZ4
        +bytes Compressed_LZ4_Legacy
        +bytes Compressed_ZSTD
        +bytes Compressed_LZO
        +bytes DTB_Appended_Qualcomm
        +bytes Android_Bootimg
        +List[bytes] Compressed
        +check(data, offset, sign) bool
        +is_compressed(data, offset) bool
    }
```

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:54-86]()

## Supported Compression Formats

| Format | Magic Bytes | Python Module | Optional Dependency |
|--------|-------------|---------------|-------------------|
| GZIP | `1f8b08` | Built-in `gzip` | No |
| XZ | `fd377a585a00` | Built-in `lzma` | No |
| LZMA | `5d0000` | Built-in `lzma` | No |
| BZ2 | `BZh` | Built-in `bz2` | No |
| LZ4 | `04224d18` | `lz4.frame` | Yes (`lz4`) |
| LZ4 Legacy | `02214c18` | Custom implementation | Yes (`lz4`) |
| ZSTD | `28b52ffd` | `zstandard` | Yes (`zstandard`) |
| LZO | `894c5a` | `lzo` | Yes (`python-lzo`) |

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:55-75]()

## Format-Specific Decompression Handlers

Each compression format has a dedicated handler within the `try_decompress_at()` function:

### Built-in Format Handlers

**GZIP Decompression**: Uses a custom `SingleGzipReader` class that extends `_GzipReader` to prevent reading multiple concatenated GZIP streams, which would occur with standard GZIP libraries.

```mermaid
classDiagram
    class SingleGzipReader {
        +bool read_one_gzip_header
        -bool __new_member
        +_new_member property
        +_new_member setter
    }
    _GzipReader <|-- SingleGzipReader
```

**LZMA/XZ Decompression**: Handles both XZ and LZMA formats using the built-in `LZMADecompressor`, with fallback compatibility for `pylzma` format.

**BZ2 Decompression**: Direct decompression using `BZ2Decompressor` from the standard library.

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:97-113](), [vmlinux_to_elf/vmlinuz_decompressor.py:176-188]()

### Optional Format Handlers

**LZ4 Decompression**: 
- Modern LZ4 format uses `lz4.frame.create_decompression_context()`
- Legacy LZ4 format handled by custom implementation in `utils.lz4_legacy`

**ZSTD Decompression**: Uses `zstandard.ZstdDecompressor()` with streaming decompression

**LZO Decompression**: Uses `lzo.LzoFile()` for decompression

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:190-246](), [vmlinux_to_elf/utils/lz4_legacy.py:16-40]()

## Special Container Format Support

### Qualcomm DTB Format

Handles Qualcomm kernel images with the `UNCOMPRESSED_IMG` magic. The format includes:
- 16-byte header with magic
- 4-byte DTB offset (little/big endian detection)  
- Raw kernel data followed by DTB

```mermaid
graph LR
    A["UNCOMPRESSED_IMG magic"] --> B["16-byte header"]
    B --> C["DTB offset (4 bytes)"]
    C --> D["Raw kernel data"]
    D --> E["DTB data"]
```

### Android Boot Image Format

Supports Android boot image format versions 0-3 with automatic endianness detection:
- Parses `ANDROID!` magic header
- Extracts kernel size and page size from header
- Handles both little and big endian variants
- Supports recursive decompression for nested formats

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:126-173]()

## Dependency Management

The system gracefully handles missing optional dependencies by:

1. **Runtime Import**: Optional packages imported only when needed
2. **Error Messages**: Clear installation instructions for missing packages
3. **Graceful Degradation**: Returns `None` when required packages unavailable

```python
# Example error handling pattern
try:
    import zstandard as zstd
except ModuleNotFoundError:
    logging.error('Error: This kernel may require ZSTD decompression.')
    logging.error('       But "zstandard" python package was not found.')
    logging.error('       Example installation command: "sudo pip3 install zstandard"')
    return
```

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:194-198](), [vmlinux_to_elf/vmlinuz_decompressor.py:221-228](), [vmlinux_to_elf/vmlinuz_decompressor.py:237-244]()

## Extending Format Support

To add support for a new compression format:

### 1. Add Format Signature

Add the magic bytes to the `Signature` class and include in the `Compressed` list:

```python
class Signature:
    Compressed_NEWFORMAT = b'\x12\x34\x56'
    
    Compressed = [
        # ... existing formats
        Compressed_NEWFORMAT,
    ]
```

### 2. Implement Decompression Handler

Add a new condition in `try_decompress_at()`:

```python
elif Signature.check(input_file, offset, Signature.Compressed_NEWFORMAT):
    try:
        import newformat_module
    except ModuleNotFoundError:
        logging.error('Error: This kernel may require NEWFORMAT decompression.')
        logging.error('       But "newformat" python package was not found.')
        return
    
    decoded = newformat_module.decompress(input_file[offset:])
```

### 3. Handle Dependencies

Follow the established pattern for optional dependencies with proper error handling and user guidance.

Sources: [vmlinux_to_elf/vmlinuz_decompressor.py:54-86](), [vmlinux_to_elf/vmlinuz_decompressor.py:121-248]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/utils/pretty_print.py](vmlinux_to_elf/utils/pretty_print.py)

</details>



## Purpose and Scope

This document covers the utility functions provided by the vmlinux-to-elf system for formatting and displaying structured data in human-readable formats. The primary functionality consists of ASCII table and header generation functions used throughout the system for presenting kernel analysis results and debugging information.

For information about ELF file manipulation utilities, see [ELF Utilities](#4.1). For package organization and module structure, see [Package Structure](#4.4).

## Pretty Printing System Overview

The utility functions are centered around converting complex data structures into formatted ASCII output suitable for terminal display. The system handles ctypes structures, tables, and headers with automatic column sizing and formatting.

```mermaid
graph TB
    subgraph "Input_Data_Types"
        A["ctypes_structure"]
        B["array_of_structures"]
        C["header_text"]
        D["rows_and_columns"]
    end
    
    subgraph "Core_Functions"
        E["structure_to_key_values_strings()"]
        F["pretty_print_structure()"]
        G["pretty_print_array_of_structures()"]
        H["pretty_print_header()"]
        I["pretty_print_table()"]
    end
    
    subgraph "Output_Formats"
        J["ASCII_Tables"]
        K["Formatted_Headers"]
        L["Key_Value_Displays"]
    end
    
    A --> E
    A --> F
    B --> G
    C --> H
    D --> I
    
    E --> L
    F --> J
    G --> J
    H --> K
    I --> J
    
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [vmlinux_to_elf/utils/pretty_print.py:1-155]()

## Core Pretty Printing Functions

### Header Formatting

The `pretty_print_header()` function creates bordered text displays for section headers and file names.

| Function | Parameters | Purpose |
|----------|------------|---------|
| `pretty_print_header()` | `header_text` | Display text in ASCII rectangle border |

The function automatically adjusts the border width to accommodate the text, with a minimum width of 72 characters.

Sources: [vmlinux_to_elf/utils/pretty_print.py:13-24]()

### Structure Conversion

The `structure_to_key_values_strings()` function transforms ctypes structures into human-readable dictionaries.

```mermaid
graph LR
    subgraph "Ctypes_Structure_Processing"
        A["ctypes_structure._fields_"]
        B["field_key_extraction"]
        C["field_value_extraction"]
        D["key_prettification"]
        E["value_stringification"]
    end
    
    subgraph "Data_Type_Handling"
        F["bytes_to_ascii"]
        G["int_to_hex"]
        H["enum_value_lookup"]
        I["field_name_to_structure"]
    end
    
    subgraph "Output"
        J["OrderedDict"]
        K["pretty_key_value_pairs"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    
    E --> F
    E --> G
    E --> H
    H --> I
    
    F --> J
    G --> J
    H --> J
    J --> K
    
    style I fill:#f9f9f9
    style J fill:#f9f9f9
```

The conversion process handles multiple data types:
- **Bytes**: Decoded to ASCII strings
- **Integers**: Formatted as hexadecimal with `0x` prefix
- **Enums**: Looked up in `field_name_to_structure` mapping
- **Unknown values**: Marked with `?` suffix

Sources: [vmlinux_to_elf/utils/pretty_print.py:36-70](), [vmlinux_to_elf/utils/pretty_print.py:150-153]()

### Table Generation

The table printing functions create formatted ASCII tables with automatic column sizing.

| Function | Input Type | Output Format |
|----------|------------|---------------|
| `pretty_print_structure()` | Single ctypes structure | Two-column table (field, value) |
| `pretty_print_array_of_structures()` | Array of structures | Multi-row table with headers |
| `pretty_print_table()` | Rows/columns of strings | Generic ASCII table |

Sources: [vmlinux_to_elf/utils/pretty_print.py:78-82](), [vmlinux_to_elf/utils/pretty_print.py:90-104](), [vmlinux_to_elf/utils/pretty_print.py:111-140]()

## Data Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client_Code"
    participant Utils as "pretty_print_utils"
    participant Conversion as "structure_to_key_values_strings"
    participant Table as "pretty_print_table"
    participant Output as "Terminal_Display"
    
    Client->>Utils: "pretty_print_structure(ctypes_obj)"
    Utils->>Conversion: "structure_to_key_values_strings(ctypes_obj)"
    
    loop "For_each_field"
        Conversion->>Conversion: "extract_field_name_and_value"
        Conversion->>Conversion: "prettify_field_name"
        Conversion->>Conversion: "stringify_value_by_type"
    end
    
    Conversion-->>Utils: "OrderedDict_key_values"
    Utils->>Table: "pretty_print_table(items_list)"
    
    Table->>Table: "calculate_column_widths"
    Table->>Table: "generate_table_borders"
    Table->>Table: "format_rows_with_padding"
    
    Table->>Output: "ASCII_formatted_table"
```

Sources: [vmlinux_to_elf/utils/pretty_print.py:36-140]()

## ELF Integration

The utility module integrates with ELF processing by importing the `elf` module and creating enum mappings for field interpretation.

```python
# Enum mapping for structure field interpretation
field_name_to_structure = {
    key.lower(): value for key, value in vars(elf).items()
    if 'FLAGS' not in key
}
```

This mapping enables automatic translation of integer enum values to their symbolic names when displaying ELF structure fields.

Sources: [vmlinux_to_elf/utils/pretty_print.py:143-153]()

## Usage Patterns

The pretty printing utilities are typically used in the following scenarios:

1. **Debug Output**: Displaying kernel structure contents during analysis
2. **CLI Results**: Formatting command-line tool output for user consumption  
3. **Testing**: Presenting test results and validation data
4. **Documentation**: Generating formatted examples and demonstrations

The functions handle edge cases such as empty arrays, missing enum values, and variable-width content automatically.

Sources: [vmlinux_to_elf/utils/pretty_print.py:1-155]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/__init__.py](vmlinux_to_elf/__init__.py)
- [vmlinux_to_elf/utils/__init__.py](vmlinux_to_elf/utils/__init__.py)

</details>



This page documents the Python package organization and module initialization for the vmlinux-to-elf project. It covers how the package is structured, how modules are organized, and the initialization process.

For detailed information about specific components within the package, see [Core Components](#2). For utility functions and helper modules, see [Utility Functions](#4.3).

## Package Organization

The vmlinux-to-elf project is organized as a Python package with a clear hierarchical structure that reflects the system's functional organization. The package follows standard Python packaging conventions with `__init__.py` files for proper module initialization.

### Main Package Structure

```mermaid
graph TB
    subgraph "vmlinux_to_elf Package"
        A["__init__.py"]
        B["kallsyms_finder"]
        C["vmlinuz_decompressor"] 
        D["elf_symbolizer"]
        E["architecture_detecter"]
        F["cli_main"]
        G["utils/"]
    end
    
    subgraph "utils Subpackage"
        H["utils/__init__.py"]
        I["utils/pretty_print"]
        J["utils/elf_structs"]
        K["utils/other_utilities"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    G --> H
    H --> I
    H --> J
    H --> K
    
    subgraph "Entry Points"
        L["vmlinux-to-elf CLI"]
        M["kallsyms-finder CLI"]
    end
    
    F --> L
    F --> M
```

**Sources:** [vmlinux_to_elf/__init__.py:1-1](), [vmlinux_to_elf/utils/__init__.py:1-1]()

### Module Import Structure

The package initialization follows a minimal approach where the main `__init__.py` files are kept empty, allowing for explicit imports of specific components when needed. This design prevents unnecessary loading of heavy components during package import.

```mermaid
graph LR
    subgraph "Import Patterns"
        A["from vmlinux_to_elf import kallsyms_finder"]
        B["from vmlinux_to_elf import vmlinuz_decompressor"]
        C["from vmlinux_to_elf import elf_symbolizer"]
        D["from vmlinux_to_elf.utils import pretty_print"]
    end
    
    subgraph "Core Modules"
        E["KallsymsFinder"]
        F["obtain_raw_kernel_from_file"]
        G["ElfSymbolizer"]
        H["guess_architecture"]
    end
    
    subgraph "Utility Modules"
        I["print_kallsyms_banner"]
        J["ElfStructs"]
        K["Helper Functions"]
    end
    
    A --> E
    B --> F
    C --> G
    A --> H
    D --> I
    D --> J
    D --> K
```

**Sources:** [vmlinux_to_elf/__init__.py:1-1](), [vmlinux_to_elf/utils/__init__.py:1-1]()

## Package Initialization

### Main Package Init

The main package `__init__.py` file is intentionally minimal, containing only basic package setup. This approach allows users to import specific components without loading the entire system, which is particularly important given that some components may have heavy dependencies or perform expensive operations during initialization.

| Component | Location | Purpose |
|-----------|----------|---------|
| `__init__.py` | Root package | Minimal package initialization |
| Core modules | Package root | Main functionality components |
| CLI entry points | Package root | Command-line interface modules |
| Utilities | `utils/` subpackage | Helper functions and shared code |

**Sources:** [vmlinux_to_elf/__init__.py:1-1]()

### Utils Subpackage Init

The utils subpackage follows the same minimal initialization pattern, allowing for selective import of utility functions without loading unnecessary dependencies.

```mermaid
graph TB
    subgraph "Package Loading Sequence"
        A["Package Import"]
        B["Check __init__.py"]
        C["Empty Init - No Auto Loading"]
        D["Explicit Module Import"]
        E["Component Initialization"]
    end
    
    subgraph "Module Dependencies"
        F["kallsyms_finder"]
        G["vmlinuz_decompressor"]
        H["elf_symbolizer"]
        I["architecture_detecter"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    D --> F
    D --> G
    D --> H
    D --> I
    
    subgraph "Lazy Loading Benefits"
        J["Faster Import Times"]
        K["Reduced Memory Usage"]
        L["Optional Dependencies"]
        M["Modular Usage"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
```

**Sources:** [vmlinux_to_elf/utils/__init__.py:1-1]()

## Design Principles

### Minimal Initialization

The package structure follows a minimal initialization approach where:

- `__init__.py` files are kept empty to avoid automatic loading of heavy components
- Components are imported explicitly when needed
- Dependencies are loaded on-demand rather than at package import time
- This design supports both CLI usage and library integration scenarios

### Modular Organization

The package is organized to support different usage patterns:

- **CLI Usage**: Direct access to command-line tools without loading unnecessary components
- **Library Usage**: Selective import of specific functionality for integration into other projects
- **Development**: Clear separation of concerns for easier maintenance and testing

**Sources:** [vmlinux_to_elf/__init__.py:1-1](), [vmlinux_to_elf/utils/__init__.py:1-1]()

---

# Page: Kernel Format Reference

# Kernel Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vmlinux_to_elf/kallsyms_finder.py](vmlinux_to_elf/kallsyms_finder.py)

</details>



This document provides a comprehensive technical reference for the various kernel image formats, data structures, and compression schemes handled by vmlinux-to-elf. It covers the internal layout of kernel symbol tables (kallsyms), supported compression formats, and architecture-specific considerations.

For information about using the tools to extract symbols, see [Command Line Usage](#3.2). For details on the kallsyms extraction implementation, see [Kallsyms Symbol Extraction](#2.1).

## Kallsyms Symbol Table Format

The kallsyms symbol table is a compressed data structure embedded in Linux kernels since version 2.6.10 (2004). It contains symbol names, addresses, and types in a space-efficient format optimized for kernel debugging and profiling.

### Core Data Structures

The kallsyms table consists of several interrelated arrays that work together to provide compressed symbol storage:

```mermaid
graph TD
    subgraph "Kallsyms Data Layout"
        A["kallsyms_addresses<br/>or kallsyms_offsets"] --> B["kallsyms_num_syms"]
        B --> C["kallsyms_names<br/>(compressed)"]
        C --> D["kallsyms_markers<br/>(lookup table)"]
        D --> E["kallsyms_token_table<br/>(256 string fragments)"]
        E --> F["kallsyms_token_index<br/>(256 offsets)"]
        
        G["kallsyms_relative_base<br/>(v4.6+ kernels)"] -.-> A
        H["kallsyms_seqs_of_names<br/>(v6.2+ kernels)"] -.-> C
    end
    
    subgraph "Symbol Reconstruction"
        I["Raw Token Indices"] --> J["Token Table Lookup"]
        J --> K["String Fragment Assembly"]
        K --> L["Decompressed Symbol Name"]
    end
    
    C --> I
    E --> J
```

**Diagram: Kallsyms Data Structure Relationships**

Sources: [vmlinux_to_elf/kallsyms_finder.py:157-170](), [README.md:46-55]()

### Data Structure Details

| Structure | Description | Size | Alignment |
|-----------|-------------|------|-----------|
| `kallsyms_addresses` | Symbol virtual addresses (absolute) | 4/8 bytes per symbol | Pointer-aligned |
| `kallsyms_offsets` | Symbol offsets relative to base (v4.6+) | 4 bytes per symbol | 4-byte aligned |
| `kallsyms_relative_base` | Base address for relative offsets (v4.6+) | 4/8 bytes | Pointer-aligned |
| `kallsyms_num_syms` | Total number of symbols | 4/8 bytes | Pointer-aligned |
| `kallsyms_names` | Compressed symbol names | Variable | 4-byte aligned |
| `kallsyms_markers` | Lookup table (every 256 symbols) | 4/8 bytes per entry | Pointer-aligned |
| `kallsyms_token_table` | 256 null-terminated string fragments | Variable | 4-byte aligned |
| `kallsyms_token_index` | Offsets into token table | 2 bytes × 256 | 2-byte aligned |

Sources: [vmlinux_to_elf/kallsyms_finder.py:128-138](), [vmlinux_to_elf/kallsyms_finder.py:675-683]()

### Symbol Name Compression

The kallsyms compression algorithm uses a token-based approach to reduce storage requirements:

```mermaid
flowchart LR
    subgraph "Compression Process"
        A["Symbol Name<br/>_do_fork"] --> B["Token Indices<br/>[95, 100, 111, 114, 107]"]
        B --> C["Token Lookup"]
        
        D["Token Table"] --> C
        E["Token Index"] --> C
        
        C --> F["Reconstructed Name<br/>_do_fork"]
    end
    
    subgraph "Token Table Structure"
        G["Index 0-9: '0'-'9'"] 
        H["Index 97-122: 'a'-'z'"]
        I["Index 65-90: 'A'-'Z'"]
        J["Other: Common fragments<br/>'_', 'do_', 'sys_'"]
    end
    
    D -.-> G
    D -.-> H  
    D -.-> I
    D -.-> J
```

**Diagram: Kallsyms Symbol Name Compression Mechanism**

Sources: [vmlinux_to_elf/kallsyms_finder.py:377-389](), [vmlinux_to_elf/kallsyms_finder.py:1061-1087]()

## Kernel Version Evolution

The kallsyms format has evolved significantly across kernel versions, with major changes affecting both layout and addressing schemes:

### Layout Changes by Version

```mermaid
timeline
    title Kallsyms Format Evolution
    
    section Early Format
        2004 : Linux 2.6.10
             : Basic kallsyms introduced
             : Absolute addresses only
             
    section Relative Addressing  
        2016 : Linux 4.6
             : CONFIG_KALLSYMS_BASE_RELATIVE
             : kallsyms_relative_base added
             : 32-bit offsets on 64-bit systems
             
    section Field Optimization
        2018 : Linux 4.20
             : Marker field size optimization
             : .long vs native long distinction
             
    section Ordering Changes
        2022 : Linux 6.2
             : kallsyms_seqs_of_names added
             : Alphanumeric symbol ordering
             
    section Layout Reorder
        2023 : Linux 6.4
             : Complete layout reorganization
             : Addresses moved after token_index
```

**Diagram: Kallsyms Format Timeline**

Sources: [vmlinux_to_elf/kallsyms_finder.py:37-50](), [vmlinux_to_elf/kallsyms_finder.py:885-905]()

### Version-Specific Handling

The `KallsymsFinder` class detects kernel version and adapts its parsing strategy accordingly:

| Version Range | Key Changes | Code Reference |
|---------------|-------------|----------------|
| 2.6.10 - 4.5 | Absolute addresses, basic layout | [kallsyms_finder.py:854-858]() |
| 4.6 - 4.19 | Relative addressing with `kallsyms_relative_base` | [kallsyms_finder.py:851-859]() |
| 4.20+ | Optimized marker field sizes (`.long` vs `long`) | [kallsyms_finder.py:685-706]() |
| 6.2+ | Alphanumeric ordering with `kallsyms_seqs_of_names` | [README.md:52]() |
| 6.4+ | Reordered layout (addresses after token_index) | [kallsyms_finder.py:885-904]() |

Sources: [vmlinux_to_elf/kallsyms_finder.py:847-876](), [vmlinux_to_elf/kallsyms_finder.py:221-234]()

## Compression and Container Formats

The tool supports multiple kernel packaging and compression formats, each requiring different decompression strategies:

### Supported Compression Formats

```mermaid
graph TB
    subgraph "Input Formats"
        A["Raw Kernel Image<br/>vmlinux, kernel.bin"]
        B["Compressed Kernels<br/>vmlinuz, bzImage, zImage"]
        C["Android Images<br/>boot.img"]
        D["Stripped ELF<br/>vmlinux (no symbols)"]
    end
    
    subgraph "Compression Types"
        E["GZIP<br/>Magic: 1f8b08"]
        F["XZ<br/>Magic: fd377a58"]
        G["LZMA<br/>Magic: 5d0000"]
        H["BZ2<br/>Magic: 425a68"]
        I["LZ4<br/>Magic: 04224d18"]
        J["LZO<br/>Magic: 894c5a"]
        K["ZSTD<br/>Magic: 28b52ffd"]
    end
    
    subgraph "Special Containers"
        L["Android Boot<br/>ANDROID!"]
        M["Qualcomm DTB<br/>UNCOMPRESSED_IMG"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    C --> L
    C --> M
```

**Diagram: Supported Kernel Container and Compression Formats**

Sources: [README.md:96](), [vmlinux_to_elf/vmlinuz_decompressor.py]()

### Special Format Handling

#### OpenWRT Uncompressed Kallsyms

OpenWRT kernels since 2013 may contain uncompressed kallsyms tables where symbol names are stored as plain ASCII instead of using the token compression system:

```mermaid
flowchart TD
    A["Standard Kallsyms<br/>Token-compressed names"] 
    B["OpenWRT Kallsyms<br/>Plain ASCII names"]
    
    C["find_kallsyms_token_table()"] --> D{"Token table found?"}
    D -->|Yes| E["Standard compressed parsing"]
    D -->|No| F["find_kallsyms_names_uncompressed()"]
    
    F --> G["Plain ASCII symbol parsing"]
    
    A --> C
    B --> C
```

**Diagram: OpenWRT Uncompressed Kallsyms Detection**

Sources: [vmlinux_to_elf/kallsyms_finder.py:200-208](), [vmlinux_to_elf/kallsyms_finder.py:533-582]()

## Architecture Detection and Handling

The tool automatically detects target architecture through pattern matching and data structure analysis:

### Architecture Detection Process

```mermaid
flowchart TD
    A["Raw Kernel Data"] --> B["guess_architecture()"]
    B --> C["Function Prologue Scanning"]
    C --> D["Pattern Matching"]
    
    D --> E{"x86/x86_64<br/>55 89 E5"}
    D --> F{"ARM/AArch64<br/>ELF patterns"}  
    D --> G{"MIPS BE/LE<br/>Endian detection"}
    D --> H{"PowerPC<br/>Big-endian"}
    
    E --> I["Set architecture flags"]
    F --> I
    G --> I  
    H --> I
    
    I --> J["is_64_bits"]
    I --> K["is_big_endian"]
    I --> L["elf_machine"]
```

**Diagram: Architecture Detection Flow**

Sources: [vmlinux_to_elf/architecture_detecter.py](), [vmlinux_to_elf/kallsyms_finder.py:236-242]()

### Endianness Detection

The tool determines byte order by analyzing the `kallsyms_token_index` structure:

```mermaid
graph LR
    A["Token Index Array<br/>(256 × 2 bytes)"] --> B["Pack as Little Endian"]
    A --> C["Pack as Big Endian"]
    
    B --> D["Search in kernel image"]
    C --> E["Search in kernel image"]
    
    D --> F{"LE pattern found?"}
    E --> G{"BE pattern found?"}
    
    F -->|Yes| H["is_big_endian = False"]
    G -->|Yes| I["is_big_endian = True"]
    
    F -->|No| J["Try other patterns"]
    G -->|No| J
```

**Diagram: Endianness Detection via Token Index Pattern Matching**

Sources: [vmlinux_to_elf/kallsyms_finder.py:506-528](), [vmlinux_to_elf/kallsyms_finder.py:653-656]()

### Symbol Type Classification

Symbol types follow the same conventions as the `nm` utility, with case indicating global vs local scope:

| Type | Description | Global (uppercase) | Local (lowercase) |
|------|-------------|-------------------|-------------------|
| `T` | Text (code) section | Global function | Local function |
| `D` | Initialized data | Global variable | Local variable |
| `B` | Uninitialized data (BSS) | Global BSS | Local BSS |
| `R` | Read-only data | Global const | Local const |
| `A` | Absolute symbol | Global absolute | Local absolute |
| `W` | Weak symbol | Global weak | Local weak |
| `V` | Weak object | Global weak object | Local weak object |

Sources: [vmlinux_to_elf/kallsyms_finder.py:84-107](), [vmlinux_to_elf/kallsyms_finder.py:1102-1110]()

## Discovery Algorithm

The kallsyms discovery process uses a reverse-engineering approach, starting with the most distinctive structure:

```mermaid
flowchart TD
    A["Kernel Image"] --> B["find_kallsyms_token_table()"]
    B --> C["Search for '0123456789' pattern"]
    C --> D["Validate token table structure"]
    
    D --> E["find_kallsyms_token_index()"]
    E --> F["Reconstruct expected index values"]
    F --> G["Search for index pattern"]
    G --> H["Determine endianness"]
    
    H --> I["find_kallsyms_markers()"]
    I --> J["Search backwards for sorted markers"]
    
    J --> K["find_kallsyms_names()"]
    K --> L["Calculate names offset from markers"]
    
    L --> M["find_kallsyms_num_syms()"]
    M --> N["Count symbols and find encoded count"]
    
    N --> O["find_kallsyms_addresses_or_symbols()"]
    O --> P["Parse addresses/offsets based on version"]
```

**Diagram: Kallsyms Discovery Algorithm Flow**

Sources: [vmlinux_to_elf/kallsyms_finder.py:195-219](), [vmlinux_to_elf/kallsyms_finder.py:375-463]()

The discovery process handles multiple kernel format variations and employs heuristics to validate discovered structures, ensuring robust parsing across different kernel versions and build configurations.

Sources: [vmlinux_to_elf/kallsyms_finder.py:22-79](), [README.md:38-90]()

---

# Page: Kallsyms Data Structures

# Kallsyms Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vmlinux_to_elf/kallsyms_finder.py](vmlinux_to_elf/kallsyms_finder.py)

</details>



This document provides a comprehensive technical reference for the kallsyms data structures used in Linux kernels. Kallsyms is a compressed symbol table format that stores kernel function and variable names along with their addresses, enabling runtime symbol resolution and kernel debugging capabilities.

For information about the symbol extraction process and algorithms, see [Kallsyms Symbol Extraction](#2.1). For details on how these structures are converted into ELF format, see [ELF File Generation](#2.3).

## Overview

The kallsyms format was introduced in Linux kernel 2.6.10 (December 2004) and has evolved through several iterations to optimize storage and support new kernel features. The format uses a sophisticated compression scheme to minimize the storage footprint of symbol information while maintaining fast lookup capabilities.

**Kallsyms Data Structure Layout (Linux < 6.4)**
```mermaid
graph TD
    subgraph "Kallsyms Data Structures (Memory Layout)"
        A["kallsyms_addresses"] --> B["kallsyms_num_syms"]
        B --> C["kallsyms_names"]
        C --> D["kallsyms_markers"]
        D --> E["kallsyms_seqs_of_names<br/>(6.2+ only)"]
        E --> F["kallsyms_token_table"]
        F --> G["kallsyms_token_index"]
    end
    
    subgraph "Alternative Layout (6.4+)"
        H["kallsyms_num_syms"] --> I["kallsyms_names"]
        I --> J["kallsyms_markers"]
        J --> K["kallsyms_token_table"]
        K --> L["kallsyms_token_index"]
        L --> M["kallsyms_addresses"]
        M --> N["kallsyms_seqs_of_names"]
    end
    
    subgraph "Relative Addressing (4.6+)"
        O["kallsyms_offsets"] --> P["kallsyms_relative_base"]
    end
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:46-90](), [README.md:62-81]()

## Core Data Structures

### Symbol Address Storage

The address storage mechanism varies based on kernel version and configuration:

**Address Storage Evolution**
```mermaid
graph LR
    subgraph "Absolute Addressing (< 4.6)"
        A["kallsyms_addresses<br/>Array of absolute addresses"]
    end
    
    subgraph "Relative Addressing (4.6+)"
        B["kallsyms_offsets<br/>Array of relative offsets"] --> C["kallsyms_relative_base<br/>Base address for calculations"]
    end
    
    subgraph "Address Calculation"
        D["final_address = offset + relative_base"]
        E["CONFIG_KALLSYMS_ABSOLUTE_PERCPU<br/>Modifies calculation for negative offsets"]
    end
    
    B --> D
    C --> D
    E --> D
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:37-45](), [vmlinux_to_elf/kallsyms_finder.py:843-1032]()

| Structure | Description | Size | Content Example |
|-----------|-------------|------|-----------------|
| `kallsyms_addresses` | Absolute symbol addresses (pre-4.6) | 4/8 bytes per symbol | `80 82 00 C0 80 82 00 C0` |
| `kallsyms_offsets` | Relative offsets (4.6+) | 4 bytes per symbol | `00 10 00 00 20 10 00 00` |
| `kallsyms_relative_base` | Base address for offset calculation | 4/8 bytes | `00 00 80 C0 00 00 00 00` |

### Symbol Name Compression

The kallsyms format uses a sophisticated token-based compression scheme:

**Token Compression Mechanism**
```mermaid
graph TD
    subgraph "Token Storage"
        A["kallsyms_token_table<br/>256 null-terminated strings"] --> B["kallsyms_token_index<br/>256 word offsets"]
    end
    
    subgraph "Compressed Names"
        C["kallsyms_names<br/>Length-prefixed compressed names"]
    end
    
    subgraph "Decompression Process"
        D["Read length byte"] --> E["Read token indices"]
        E --> F["Lookup tokens in table"]
        F --> G["Concatenate to form symbol name"]
    end
    
    A --> F
    C --> D
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:375-457](), [vmlinux_to_elf/kallsyms_finder.py:1033-1059]()

The `kallsyms_token_table` contains 256 variable-length null-terminated string fragments. Positions corresponding to ASCII characters used in symbols contain the character itself, while other positions contain statistically chosen string fragments for optimal compression.

### Lookup Acceleration Structures

**Marker-Based Lookup System**
```mermaid
graph LR
    subgraph "kallsyms_markers"
        A["Entry 0: offset 0x0000"] --> B["Entry 1: offset 0x0C03"]
        B --> C["Entry 2: offset 0x180C"]
        C --> D["Entry N: offset 0xXXXX"]
    end
    
    subgraph "kallsyms_names"
        E["Symbol 0-255"] --> F["Symbol 256-511"]
        F --> G["Symbol 512-767"]
        G --> H["Symbol N"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:673-707](), [vmlinux_to_elf/kallsyms_finder.py:709-744]()

The `kallsyms_markers` array provides quick lookup by storing offsets into `kallsyms_names` for every 256th symbol, enabling efficient binary search operations.

## Symbol Type Classification

**KallsymsSymbolType Enumeration**
```mermaid
graph TD
    subgraph "Global Symbols (Uppercase)"
        A["TEXT: 'T'<br/>Executable code"] --> B["DATA: 'D'<br/>Initialized data"]
        B --> C["BSS: 'B'<br/>Uninitialized data"]
        C --> D["RODATA: 'R'<br/>Read-only data"]
    end
    
    subgraph "Local Symbols (Lowercase)"
        E["text: 't'"] --> F["data: 'd'"]
        F --> G["bss: 'b'"]
        G --> H["rodata: 'r'"]
    end
    
    subgraph "Special Types"
        I["ABSOLUTE: 'A'<br/>Absolute addresses"] --> J["WEAK_OBJECT: 'V/v'<br/>Weak object symbols"]
        J --> K["WEAK_SYMBOL: 'W/w'<br/>Weak function symbols"]
    end
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:84-108](), [vmlinux_to_elf/kallsyms_finder.py:1102-1115]()

## Discovery and Parsing Process

The `KallsymsFinder` class implements a sophisticated discovery algorithm:

**Kallsyms Discovery Algorithm**
```mermaid
flowchart TD
    A["find_kallsyms_token_table()"] --> B["Search for '0123456789' pattern"]
    B --> C["find_kallsyms_token_index()"]
    C --> D["Determine endianness"]
    D --> E["find_kallsyms_markers()"]
    E --> F["find_kallsyms_names()"]
    F --> G["find_kallsyms_num_syms()"]
    G --> H["find_kallsyms_addresses_or_symbols()"]
    H --> I["parse_symbol_table()"]
    
    J["Exception: KallsymsNotFoundException"] --> K["Try uncompressed format (OpenWRT)"]
    K --> L["find_kallsyms_names_uncompressed()"]
    L --> M["find_kallsyms_markers_uncompressed()"]
    
    C --> J
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:195-219](), [vmlinux_to_elf/kallsyms_finder.py:533-582]()

### Pattern Recognition

The discovery process begins by searching for the characteristic `'0123456789'` sequence that appears in the `kallsyms_token_table`:

| Pattern | Purpose | Location |
|---------|---------|----------|
| `b'0\x001\x002\x00...'` | Token table identification | `kallsyms_token_table[48:68]` |
| Null-terminated strings | Token boundaries | Throughout token table |
| Aligned structures | Architecture detection | Various offsets |

Sources: [vmlinux_to_elf/kallsyms_finder.py:396-431]()

## Version Evolution and Compatibility

**Kallsyms Format Timeline**
```mermaid
timeline
    title Kallsyms Format Evolution
    
    section Early Era
        2004 : Linux 2.6.10 : Current format introduced
        2016 : Linux 4.6 : kallsyms_relative_base added
    
    section Modern Era  
        2018 : Linux 4.20 : Field size optimizations
        2022 : Linux 6.2 : kallsyms_seqs_of_names added
        2023 : Linux 6.4 : Layout reordering
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:29-51](), [vmlinux_to_elf/kallsyms_finder.py:885-904]()

### Linux 4.6+ Relative Addressing

The introduction of `CONFIG_KALLSYMS_BASE_RELATIVE` changed address storage from absolute to relative:

```c
// Pre-4.6: absolute addresses
uint64_t symbol_address = kallsyms_addresses[i];

// 4.6+: relative addressing  
uint64_t symbol_address = kallsyms_relative_base + kallsyms_offsets[i];
```

### Linux 6.4+ Layout Changes

Starting with Linux 6.4, the memory layout was reorganized to place addresses after the token structures, requiring version-specific parsing logic in `find_kallsyms_addresses_or_symbols()`.

Sources: [vmlinux_to_elf/kallsyms_finder.py:885-904]()

## OpenWRT Uncompressed Format

OpenWRT kernels (since 2013) may use an uncompressed variant that eliminates the token compression system:

**OpenWRT Format Differences**
```mermaid
graph LR
    subgraph "Standard Format"
        A["kallsyms_names<br/>(compressed)"] --> B["kallsyms_token_table"]
        B --> C["kallsyms_token_index"]
    end
    
    subgraph "OpenWRT Format"
        D["kallsyms_names<br/>(uncompressed ASCII)"] --> E["No token structures"]
    end
    
    F["Detection Pattern:<br/>Length + Type + Name"] --> D
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:533-582](), [README.md:58-61]()

The uncompressed format uses length-prefixed ASCII strings with embedded type characters, detected via regex pattern `[\x05-\x23][TWtbBrRAdD][a-z0-9_.]{4,34}`.

## Data Structure Relationships

**KallsymsFinder Class Structure**
```mermaid
classDiagram
    class KallsymsFinder {
        +kallsyms_addresses_or_offsets__offset: int
        +kallsyms_num_syms__offset: int
        +kallsyms_names__offset: int
        +kallsyms_markers__offset: int
        +kallsyms_token_table__offset: int
        +kallsyms_token_index__offset: int
        +symbols: List[KallsymsSymbol]
        +name_to_symbol: Dict[str, KallsymsSymbol]
        +find_kallsyms_token_table()
        +parse_symbol_table()
    }
    
    class KallsymsSymbol {
        +name: str
        +virtual_address: int
        +symbol_type: KallsymsSymbolType
        +is_global: bool
    }
    
    class KallsymsSymbolType {
        <<enumeration>>
        TEXT
        DATA
        BSS
        RODATA
        ABSOLUTE
    }
    
    KallsymsFinder --> KallsymsSymbol
    KallsymsSymbol --> KallsymsSymbolType
```

Sources: [vmlinux_to_elf/kallsyms_finder.py:125-155](), [vmlinux_to_elf/kallsyms_finder.py:111-121](), [vmlinux_to_elf/kallsyms_finder.py:84-108]()

---

# Page: Supported Architectures

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmlinux_to_elf/architecture_detecter.py](vmlinux_to_elf/architecture_detecter.py)

</details>



This document provides a comprehensive reference for all CPU architectures supported by the vmlinux-to-elf tool. It covers the detection mechanisms, architecture-specific properties, and ELF format mappings used during kernel image processing.

For information about the kallsyms data structure variations across kernel versions, see [Kallsyms Data Structures](#5.1). For details about the architecture detection implementation, see [Architecture Detection](#2.4).

## Architecture Support Overview

The vmlinux-to-elf tool supports 15 different CPU architectures through pattern-based detection and special case handling. Each architecture is identified by scanning for characteristic function prologue patterns in the kernel binary.

### Complete Architecture Matrix

The following table shows all supported architectures with their key properties:

| Architecture | Enum Value | Bit Width | Endianness | ELF Machine Type | Detection Method |
|--------------|------------|-----------|------------|------------------|------------------|
| MIPS LE | `mipsle` | 32-bit | Little | `EM_MIPS` | Prologue pattern |
| MIPS BE | `mipsbe` | 32-bit | Big | `EM_MIPS` | Prologue pattern |
| MIPS64 LE | `mips64le` | 64-bit | Little | `EM_MIPS` | Prologue pattern |
| MIPS64 BE | `mips64be` | 64-bit | Big | `EM_MIPS` | Prologue pattern |
| MIPS16e | `mips16e` | 32-bit | Big | `EM_MIPS` | Prologue pattern |
| x86 | `x86` | 32-bit | Little | `EM_386` | Prologue pattern |
| x86-64 | `x86_64` | 64-bit | Little | `EM_X86_64` | Prologue pattern |
| PowerPC BE | `powerpcbe` | 32-bit | Big | `EM_PPC` | Prologue pattern |
| PowerPC LE | `powerpcle` | 32-bit | Little | `EM_PPC` | Prologue pattern |
| ARM BE | `armbe` | 32-bit | Big | `EM_ARM` | Prologue pattern |
| ARM LE | `armle` | 32-bit | Little | `EM_ARM` | Prologue pattern |
| AArch64 | `aarch64` | 64-bit | Little | `EM_AARCH64` | Special + epilogue |
| SuperH LE | `superhle` | 32-bit | Little | `EM_SH` | Epilogue pattern |
| SuperH BE | `superhbe` | 32-bit | Big | `EM_SH` | Epilogue pattern |
| SPARC | `sparc` | 32-bit | Big | `EM_SPARC` | Epilogue pattern |
| ARCompact | `arcompact` | 32-bit | Little | `EM_ARCOMPACT` | Prologue pattern |

Sources: [vmlinux_to_elf/architecture_detecter.py:28-44](), [vmlinux_to_elf/architecture_detecter.py:131-148]()

## Architecture Detection Process

### Detection Flow Diagram

```mermaid
flowchart TD
    A["guess_architecture()"] --> B["guess_architecture_special()"]
    B --> C{"Special patterns found?"}
    C -->|Yes| D["Return detected architecture"]
    C -->|No| E["guess_architecture_common()"]
    E --> F["Scan for function prologues"]
    F --> G["Count prologue matches per architecture"]
    G --> H{"Best match >= 100 prologues?"}
    H -->|Yes| I["Return best architecture guess"]
    H -->|No| J["Raise ArchitectureGuessError"]
    
    B --> K["Check for UEFI stub (MZ header)"]
    K --> L["Check for ARMd signature at 0x38"]
    L --> M["Return aarch64 if found"]
    
    F --> N["architecture_to_prologue_regex"]
    N --> O["findall() for each pattern"]
    O --> P["Counter.most_common()"]
```

Sources: [vmlinux_to_elf/architecture_detecter.py:181-194](), [vmlinux_to_elf/architecture_detecter.py:153-161](), [vmlinux_to_elf/architecture_detecter.py:166-176]()

### Detection Pattern Categories

The detection system uses three categories of patterns:

#### Function Prologues
Most architectures are detected by scanning for common function entry sequences:

```mermaid
graph LR
    A["x86"] --> B["\x55\x89\xE5"]
    C["x86_64"] --> D["\x55\x48\x89\xE5"]
    E["mipsle"] --> F[".\xFF\xBD\x27..[\xA0-\xBF]\xAF"]
    G["armle"] --> H["\x2D\xE9"]
    I["powerpcbe"] --> J["\x7C\x08\x02\xA6"]
    K["arcompact"] --> L["\xF1\xC0.\x1C\x48[\xB0-\xBF]"]
```

#### Function Epilogues
Some architectures use return sequences instead of entry patterns:

```mermaid
graph LR
    A["aarch64"] --> B["\xc0\x03\x5f\xd6"]
    C["superhle"] --> D["\xF6\x69\x0B\x00\xF6\x68"]
    E["sparc"] --> F["\x81\xC7\xE0\x08\x81\xE8"]
```

#### Special Signatures
UEFI and other special formats use header-based detection:

```mermaid
graph TD
    A["Binary starts with MZ"] --> B["Check offset 0x38"]
    B --> C["ARMd signature found?"]
    C -->|Yes| D["Return aarch64"]
    C -->|No| E["Continue to prologue detection"]
```

Sources: [vmlinux_to_elf/architecture_detecter.py:47-64](), [vmlinux_to_elf/architecture_detecter.py:153-161]()

## Architecture-Specific Details

### MIPS Family
The MIPS architecture family includes multiple variants with different endianness and bit width:

- **MIPS LE/BE**: 32-bit variants with stack frame setup patterns
- **MIPS64 LE/BE**: 64-bit variants with extended addressing
- **MIPS16e**: Compressed instruction set variant

### x86 Family
- **x86**: Classic 32-bit with `push %ebp; mov %esp,%ebp` prologue
- **x86-64**: 64-bit with REX prefix in prologue pattern

### ARM Family
- **ARM LE/BE**: 32-bit ARM with stack push patterns
- **AArch64**: 64-bit ARM detected via special UEFI signatures and `ret` epilogue

### PowerPC
- **PowerPC BE/LE**: Both endianness variants supported with `mflr` instruction patterns

### Specialized Architectures
- **SuperH**: Embedded processor with epilogue-based detection
- **SPARC**: RISC architecture using return instruction patterns
- **ARCompact**: Synopsys ARC processor with stack operation patterns

Sources: [vmlinux_to_elf/architecture_detecter.py:47-64]()

## ELF Format Mapping

### Architecture to ELF Properties

The detected architecture is mapped to ELF file properties using the `architecture_name_to_elf_machine_and_is64bits_and_isbigendian` dictionary:

```mermaid
graph TD
    A["ArchitectureName"] --> B["ELF Machine Type"]
    A --> C["64-bit Flag"]
    A --> D["Big Endian Flag"]
    
    B --> E["EM_MIPS, EM_386, EM_X86_64, etc."]
    C --> F["True/False"]
    D --> G["True/False"]
    
    H["x86_64"] --> I["(EM_X86_64, True, False)"]
    J["mipsbe"] --> K["(EM_MIPS, False, True)"]
    L["aarch64"] --> M["(EM_AARCH64, True, False)"]
```

### ELF Machine Constants

The system uses standard ELF machine type constants defined in the Linux kernel:

| Constant | Value | Description |
|----------|-------|-------------|
| `EM_386` | 3 | Intel 80386 |
| `EM_MIPS` | 8 | MIPS R3000 |
| `EM_PPC` | 20 | PowerPC |
| `EM_ARM` | 40 | ARM 32-bit |
| `EM_X86_64` | 62 | AMD x86-64 |
| `EM_AARCH64` | 183 | ARM 64-bit |
| `EM_ARCOMPACT` | 93 | ARCompact processor |

Sources: [vmlinux_to_elf/architecture_detecter.py:67-129](), [vmlinux_to_elf/architecture_detecter.py:131-148]()

## Detection Accuracy Requirements

The `guess_architecture_common()` function requires a minimum of 100 prologue pattern matches to consider an architecture detection valid. This threshold prevents false positives from random byte sequences that might accidentally match short patterns.

If no architecture achieves this threshold, the system raises an `ArchitectureGuessError` indicating that automatic detection failed.

Sources: [vmlinux_to_elf/architecture_detecter.py:176](), [vmlinux_to_elf/architecture_detecter.py:25-26](), [vmlinux_to_elf/architecture_detecter.py:189-190]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides information about the vmlinux-to-elf project's licensing, development setup, and organizational structure. It covers the essential project metadata and contribution guidelines for developers working on the codebase.

For technical documentation about the system components, see [Core Components](#2). For usage instructions, see [User Guide](#3). For detailed technical reference material, see [Developer Reference](#4).

## Project Overview

The vmlinux-to-elf project is an open-source tool for converting Linux kernel images into fully analyzable ELF files with recovered symbols. The project is structured as a Python package with comprehensive testing infrastructure and support for multiple development environments.

### Project Structure

```mermaid
graph TB
    subgraph "Repository Root"
        A["LICENSE"]
        B[".gitignore"]
        C["setup.py / pyproject.toml"]
    end
    
    subgraph "Source Code"
        D["vmlinux_to_elf/"]
        E["vmlinux_to_elf/__init__.py"]
        F["vmlinux_to_elf/kallsyms_finder.py"]
        G["vmlinux_to_elf/vmlinuz_decompressor.py"]
        H["vmlinux_to_elf/elf_symbolizer.py"]
        I["vmlinux_to_elf/architecture_detecter.py"]
    end
    
    subgraph "Development Infrastructure"
        J["tests/"]
        K["test_kernels.txt"]
        L["tests_output/"]
        M["build/"]
    end
    
    subgraph "Generated Files (Ignored)"
        N["*.pyc"]
        O["__pycache__/"]
        P["*.egg-info/"]
        Q[".idea/"]
    end
    
    A --> D
    B --> M
    B --> N
    B --> O
    B --> P
    B --> Q
    K --> J
    L --> J
```

Sources: [.gitignore:1-11](), [LICENSE:1-675]()

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "Repository"
    participant Tests as "Test Suite"
    participant Build as "Build System"
    
    Dev->>Repo: "Clone repository"
    Dev->>Dev: "Set up development environment"
    Dev->>Repo: "Make code changes"
    Dev->>Tests: "Run test suite"
    Tests->>Tests: "Execute against test_kernels.txt"
    Tests->>Tests: "Generate tests_output/"
    Dev->>Build: "Build package"
    Build->>Build: "Generate build/ artifacts"
    Build->>Build: "Create *.egg-info/"
    Dev->>Repo: "Commit changes (excluding ignored files)"
```

Sources: [.gitignore:1-11]()

## Licensing

The vmlinux-to-elf project is licensed under the GNU General Public License version 3 (GPL v3). This copyleft license ensures that the software remains free and open source, and that any derivative works must also be distributed under the same license terms.

Key licensing requirements:
- Source code must be made available with any distribution
- Modified versions must be clearly marked as changed
- The same GPL v3 license must apply to derivative works
- No warranty is provided with the software

For complete license terms and conditions, see [License](#6.1).

Sources: [LICENSE:1-675]()

## Development Environment Setup

The project uses standard Python development practices with specific provisions for kernel analysis workflows.

### Ignored Files and Directories

The project excludes several categories of files from version control:

| Category | Files/Directories | Purpose |
|----------|------------------|---------|
| Test Data | `test_kernels.txt`, `tests_output/` | Kernel samples and test results |
| Build Artifacts | `build/`, `**/*.egg-info/` | Package build outputs |
| Python Runtime | `*.pyc`, `__pycache__/` | Compiled Python bytecode |
| Editor Files | `**/.idea/`, `.~lock.*` | IDE configurations and temporary files |

### Testing Infrastructure

The project includes comprehensive testing capabilities:

```mermaid
graph LR
    subgraph "Test Management"
        A["test_kernels.txt"]
        B["tests_output/"]
    end
    
    subgraph "Test Execution"
        C["Test Runner"]
        D["Kernel Sample Processing"]
        E["Output Validation"]
    end
    
    subgraph "Ignored Artifacts"
        F["Generated Test Files"]
        G["Temporary Results"]
    end
    
    A --> C
    C --> D
    D --> E
    E --> B
    B --> F
    B --> G
```

Sources: [.gitignore:1-3]()

The `test_kernels.txt` file likely contains a list of kernel images used for testing the various components of the system, while `tests_output/` stores the results of test runs.

### Package Structure

The project follows Python packaging standards:

- **Source Distribution**: The main code resides in the `vmlinux_to_elf/` package directory
- **Build Process**: Uses standard Python build tools that generate artifacts in `build/`
- **Package Metadata**: Automatically generated `*.egg-info/` directories contain package metadata
- **Bytecode**: Python automatically generates `*.pyc` files and `__pycache__/` directories

For detailed development setup instructions, see [Development Setup](#6.2).

Sources: [.gitignore:5-11]()

## Project Integration

This project information infrastructure supports the broader vmlinux-to-elf system by providing:

1. **Legal Framework**: GPL v3 licensing ensures open source compatibility
2. **Development Standards**: Consistent development environment setup
3. **Quality Assurance**: Testing infrastructure for validating kernel processing
4. **Build Management**: Standardized packaging and distribution

The development setup directly supports the core system components documented in [Core Components](#2), enabling contributors to work effectively on the [Kallsyms Symbol Extraction](#2.1), [Kernel Decompression](#2.2), [ELF File Generation](#2.3), and [Architecture Detection](#2.4) modules.

Sources: [.gitignore:1-11](), [LICENSE:1-675]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms and conditions that govern the use, modification, and distribution of the vmlinux-to-elf project. The information covers your rights and obligations when using this kernel analysis tool.

## License Overview

The vmlinux-to-elf project is licensed under the **GNU General Public License version 3 (GPL v3)**, as specified in [LICENSE:1-675](). This is a copyleft license that ensures the software remains free and open source while requiring derivative works to maintain the same licensing terms.

### Key License Properties

| Aspect | Details |
|--------|---------|
| **License Type** | GNU General Public License v3.0 |
| **License Family** | Copyleft / Strong Copyleft |
| **Commercial Use** | Permitted |
| **Modification** | Permitted with conditions |
| **Distribution** | Permitted with conditions |
| **Patent Grant** | Yes, with contributor protection |
| **Warranty** | None (software provided "as is") |

## GPL v3 Core Provisions

### Rights Granted

The GPL v3 grants you several fundamental freedoms when using vmlinux-to-elf:

```mermaid
graph TD
    A["GPL v3 License"] --> B["Run the Program"]
    A --> C["Study Source Code"]
    A --> D["Modify the Program"]
    A --> E["Distribute Copies"]
    A --> F["Distribute Modified Versions"]
    
    B --> B1["No restrictions on execution"]
    C --> C1["Access to complete source code"]
    D --> D1["Create derivative works"]
    E --> E1["Share original software"]
    F --> F1["Share improvements"]
    
    D1 --> G["Must preserve GPL v3 terms"]
    E1 --> G
    F1 --> G
    
    G --> H["Recipients get same rights"]
```

**Sources:** [LICENSE:154-177]()

### Core Obligations

When you distribute vmlinux-to-elf or derivative works, you must comply with specific requirements:

```mermaid
graph LR
    A["Distribution Trigger"] --> B["Source Code Requirement"]
    A --> C["License Notice Requirement"] 
    A --> D["Modification Notice Requirement"]
    
    B --> B1["Provide complete source"]
    B --> B2["Include build instructions"]
    B --> B3["Make available under GPL v3"]
    
    C --> C1["Include copyright notice"]
    C --> C2["Include GPL v3 text"]
    C --> C3["Preserve existing notices"]
    
    D --> D1["Mark modified files"]
    D --> D2["Include modification date"]
    D --> D3["License entire work under GPL v3"]
```

**Sources:** [LICENSE:195-243]()

## Practical Implications

### For End Users

If you use vmlinux-to-elf to analyze kernel images:

- **Permitted**: Run the software for any purpose, including commercial kernel analysis
- **No Obligations**: Using the tool to analyze kernels does not impose licensing requirements on your analysis results
- **Tool Output**: The ELF files and symbol tables generated by vmlinux-to-elf are not covered by the GPL v3

### For Developers and Integrators

If you modify vmlinux-to-elf or integrate it into other software:

```mermaid
flowchart TD
    A["Modify vmlinux-to-elf Code"] --> B{"Distribute Modified Version?"}
    B -->|Yes| C["Must License Under GPL v3"]
    B -->|No| D["No Additional Obligations"]
    
    C --> E["Provide Complete Source Code"]
    C --> F["Include License Notice"]
    C --> G["Mark Modifications"]
    
    E --> H["Include All Dependencies"]
    E --> I["Include Build Instructions"]
    
    J["Link with vmlinux-to-elf"] --> K{"Static or Dynamic Linking?"}
    K -->|"Static Linking"| L["Combined Work Under GPL v3"]
    K -->|"Dynamic Linking"| M["Separate License Possible"]
    
    L --> N["Entire Application Must Be GPL v3"]
    M --> O["Your Code Can Use Different License"]
```

**Sources:** [LICENSE:208-243](), [LICENSE:222-228]()

## Source Code Requirements

The GPL v3 defines "Corresponding Source" as all source code needed to generate, install, and run the object code, including:

- All source files for the program
- Interface definition files
- Scripts used to control compilation and installation
- Source code for shared libraries and dynamically linked subprograms

For vmlinux-to-elf, this includes:
- All Python source files in the package
- Setup and build scripts
- Documentation and examples
- Dependencies source code (if statically linked)

**Sources:** [LICENSE:134-152]()

## Patent Protection

GPL v3 includes explicit patent protection provisions:

- **Contributor Patent Grant**: Contributors grant patent licenses for their contributions
- **Patent Retaliation**: If you sue for patent infringement, your GPL v3 license terminates
- **Anti-Tivoization**: Prevents hardware lockdown that would prevent running modified versions

**Sources:** [LICENSE:471-539]()

## No Warranty Disclaimer

The vmlinux-to-elf software is provided "as is" without warranty:

> THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW... THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM IS WITH YOU.

This means:
- No guarantees about functionality or reliability
- Users assume all risks from using the software
- Contributors are not liable for damages

**Sources:** [LICENSE:590-619]()

## Compliance Checklist

### For Distribution

When distributing vmlinux-to-elf or derivative works:

| Requirement | Status | Action |
|-------------|--------|--------|
| Include source code | ☐ | Provide complete source or written offer |
| Include GPL v3 license text | ☐ | Copy [LICENSE:1-675]() file |
| Preserve copyright notices | ☐ | Keep all existing headers intact |
| Mark modifications | ☐ | Document changes with dates |
| License derivative work under GPL v3 | ☐ | Apply GPL v3 to entire combined work |

### For Integration Projects

When incorporating vmlinux-to-elf into larger systems:

```mermaid
graph TD
    A["Integration Scenario"] --> B{"How is vmlinux-to-elf used?"}
    
    B -->|"Subprocess/External Tool"| C["Separate Process"]
    B -->|"Python Import"| D["Same Process"]
    B -->|"Modified Source"| E["Derivative Work"]
    
    C --> C1["No GPL v3 obligations on calling code"]
    D --> D1["Consider GPL v3 obligations"]
    E --> E1["Must license under GPL v3"]
    
    D1 --> F{"Dynamic or Static Coupling?"}
    F -->|"Dynamic"| G["Separate licensing possible"]
    F -->|"Static"| H["GPL v3 required for combined work"]
```

**Sources:** [LICENSE:222-243](), [LICENSE:388-406]()

## Additional Resources

For more information about GPL v3 compliance and the Free Software Foundation's guidance:

- Official GPL v3 text: Referenced in [LICENSE:1-675]()
- FSF GPL FAQ: Mentioned in [LICENSE:666-667]()
- Why not LGPL: Referenced in [LICENSE:673-674]()

**Sources:** [LICENSE:1-675]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document provides information for developers contributing to the vmlinux-to-elf project, including project structure, development environment configuration, and build artifacts management. For information about installing and using the tools, see [Installation](#3.1). For package organization details, see [Package Structure](#4.4).

## Project Structure Overview

The vmlinux-to-elf project follows a standard Python package structure with clear separation between core functionality, command-line interfaces, and testing infrastructure.

### Development Environment Layout

```mermaid
graph TB
    subgraph "Project Root"
        A[".gitignore"]
        B["setup.py"]
        C["README.md"]
        D["LICENSE"]
    end
    
    subgraph "Source Code"
        E["vmlinux_to_elf/"]
        F["vmlinux_to_elf/__init__.py"]
        G["vmlinux_to_elf/kallsyms_finder.py"]
        H["vmlinux_to_elf/vmlinuz_decompressor.py"]
        I["vmlinux_to_elf/elf_symbolizer.py"]
        J["vmlinux_to_elf/architecture_detecter.py"]
    end
    
    subgraph "Command Line Tools"
        K["vmlinux_to_elf/vmlinux-to-elf"]
        L["vmlinux_to_elf/kallsyms-finder"]
    end
    
    subgraph "Development Artifacts (Ignored)"
        M["build/"]
        N["tests_output/"]
        O["__pycache__/"]
        P["*.pyc"]
        Q["**/*.egg-info/"]
    end
    
    subgraph "Test Infrastructure"
        R["tests/"]
        S["test_kernels.txt"]
    end
    
    A --> M
    A --> N
    A --> O
    A --> P
    A --> Q
    A --> S
    
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
```

Sources: [.gitignore:1-11]()

## Ignored Files and Build Artifacts

The project uses `.gitignore` to exclude development artifacts and temporary files from version control. Understanding these exclusions is important for maintaining a clean development environment.

### Build and Runtime Artifacts

| File Pattern | Purpose | Description |
|--------------|---------|-------------|
| `build/` | Build artifacts | Python package build output |
| `**/*.egg-info/` | Package metadata | Auto-generated package information |
| `*.pyc` | Bytecode cache | Compiled Python bytecode files |
| `__pycache__/` | Bytecode directories | Python 3 cache directories |

### Testing Infrastructure

| File Pattern | Purpose | Description |
|--------------|---------|-------------|
| `test_kernels.txt` | Test data | List of kernel images for testing |
| `tests_output/` | Test artifacts | Output files generated during testing |

### Development Environment Files

| File Pattern | Purpose | Description |
|--------------|---------|-------------|
| `**/.idea/` | IDE configuration | IntelliJ IDEA/PyCharm project files |
| `.~lock.*` | Document locks | LibreOffice temporary lock files |

Sources: [.gitignore:1-11]()

## Development Workflow

### File Organization Principles

```mermaid
graph LR
    subgraph "Version Controlled"
        A["Source Code"]
        B["Tests"]
        C["Documentation"]
        D["Configuration"]
    end
    
    subgraph "Generated/Ignored"
        E["Build Artifacts"]
        F["Test Output"]
        G["IDE Files"]
        H["Python Cache"]
    end
    
    subgraph "Test Data"
        I["test_kernels.txt"]
        J["tests_output/"]
    end
    
    A --> E
    B --> F
    B --> J
    D --> G
    A --> H
    
    I -.-> J
```

The development workflow separates source code from generated artifacts:

- **Source code** lives in `vmlinux_to_elf/` and is version controlled
- **Build artifacts** in `build/` and `*.egg-info/` are regenerated during package building
- **Test outputs** in `tests_output/` are created during test execution
- **Python cache files** (`*.pyc`, `__pycache__/`) are runtime optimizations

Sources: [.gitignore:1-11]()

## Setting Up Development Environment

### Prerequisites

The project requires Python 3.x with setuptools for package management. The build system generates artifacts in predictable locations that are excluded from version control.

### Ignored Development Files

When working on the project, several types of files are automatically generated and should not be committed:

1. **Python Runtime Files**: Bytecode cache files (`*.pyc`) and cache directories (`__pycache__/`)
2. **Package Build Files**: Build directory (`build/`) and distribution metadata (`**/*.egg-info/`)
3. **IDE Configuration**: Project-specific IDE settings (`**/.idea/`)
4. **Test Data**: Test kernel lists (`test_kernels.txt`) and test outputs (`tests_output/`)
5. **Document Locks**: Temporary LibreOffice files (`.~lock.*`)

### Clean Development Environment

To maintain a clean working directory, the `.gitignore` configuration ensures that:

- Build artifacts are excluded from commits
- Test outputs don't clutter the repository
- IDE-specific files remain local to each developer
- Python cache files don't interfere with cross-platform development

Sources: [.gitignore:1-11]()

## Testing Infrastructure

### Test Data Management

The project manages test data through excluded files:

- `test_kernels.txt` contains references to kernel images used for testing
- `tests_output/` directory stores temporary files generated during test execution

This approach keeps test artifacts separate from source code while ensuring reproducible test environments.

### Build System Integration

The ignored file patterns support standard Python development workflows:

- `build/` directory for setuptools build artifacts
- `**/*.egg-info/` for package metadata during development installs
- Python cache files for runtime optimization without repository pollution

Sources: [.gitignore:1-11]()