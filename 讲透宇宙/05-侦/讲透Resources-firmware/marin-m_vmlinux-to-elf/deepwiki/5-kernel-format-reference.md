<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/vmlinux-to-elf · page 5 Kernel Format Reference · fetched 2026-11-16 -->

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

