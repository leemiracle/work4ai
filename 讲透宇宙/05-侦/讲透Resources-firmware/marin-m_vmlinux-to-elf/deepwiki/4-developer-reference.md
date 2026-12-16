<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/vmlinux-to-elf · page 4 Developer Reference · fetched 2026-11-16 -->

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

