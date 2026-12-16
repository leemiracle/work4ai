<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 3 ELF Format Support · fetched 2026-11-16 -->

# ELF Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/ELF/enums.cpp](api/python/src/ELF/enums.cpp)
- [api/python/src/ELF/objects/pyBuilder.cpp](api/python/src/ELF/objects/pyBuilder.cpp)
- [include/LIEF/ELF/Binary.hpp](include/LIEF/ELF/Binary.hpp)
- [include/LIEF/ELF/Builder.hpp](include/LIEF/ELF/Builder.hpp)
- [include/LIEF/ELF/EnumToString.hpp](include/LIEF/ELF/EnumToString.hpp)
- [include/LIEF/ELF/Parser.hpp](include/LIEF/ELF/Parser.hpp)
- [include/LIEF/ELF/Relocation.hpp](include/LIEF/ELF/Relocation.hpp)
- [include/LIEF/ELF/enums.hpp](include/LIEF/ELF/enums.hpp)
- [include/LIEF/ELF/enums.inc](include/LIEF/ELF/enums.inc)
- [src/ELF/Binary.cpp](src/ELF/Binary.cpp)
- [src/ELF/Binary.tcc](src/ELF/Binary.tcc)
- [src/ELF/Builder.cpp](src/ELF/Builder.cpp)
- [src/ELF/Builder.tcc](src/ELF/Builder.tcc)
- [src/ELF/EnumToString.cpp](src/ELF/EnumToString.cpp)
- [src/ELF/ExeLayout.hpp](src/ELF/ExeLayout.hpp)
- [src/ELF/Parser.cpp](src/ELF/Parser.cpp)
- [src/ELF/Parser.tcc](src/ELF/Parser.tcc)
- [src/ELF/Relocation.cpp](src/ELF/Relocation.cpp)
- [tests/elf/test_builder.py](tests/elf/test_builder.py)
- [tests/elf/test_dynamic.py](tests/elf/test_dynamic.py)
- [tests/elf/test_parser.py](tests/elf/test_parser.py)

</details>



This document covers LIEF's comprehensive support for the ELF (Executable and Linkable Format) binary format, including parsing, in-memory representation, modification capabilities, and binary reconstruction. ELF support in LIEF handles executables, shared libraries, object files, and core dumps across multiple architectures.

For information about the universal binary parsing interface, see [Binary Parsing System](#2.1). For details about binary modification and reconstruction, see [Binary Modification & Writing](#2.2).

## ELF Architecture Overview

LIEF's ELF support is built around a layered architecture that separates parsing, in-memory representation, and binary reconstruction into distinct but coordinated components.

```mermaid
graph TB
    subgraph "ELF Input Processing"
        ElfFiles["ELF Files<br/>Executables, Libraries<br/>Object Files, Core Dumps"]
        ParserConfig["ParserConfig<br/>DYNSYM_COUNT options<br/>Parse control flags"]
        ParseFunc["lief::ELF::Parser::parse()"]
    end
    
    subgraph "Core ELF Representation"
        Binary["ELF::Binary<br/>Main container class<br/>Header, sections, segments"]
        Header["ELF::Header<br/>FILE_TYPE, CLASS<br/>Architecture metadata"]
        Sections["ELF::Section<br/>Code, data, symbols<br/>String tables"]
        Segments["ELF::Segment<br/>PT_LOAD, PT_DYNAMIC<br/>Memory layout"]
    end
    
    subgraph "ELF Components"
        Symbols["ELF::Symbol<br/>Dynamic symbols<br/>Static symbols"]
        Relocations["ELF::Relocation<br/>Dynamic, PLT/GOT<br/>Object relocations"]
        DynamicEntries["ELF::DynamicEntry<br/>DT_NEEDED, DT_RPATH<br/>Runtime linking info"]
        Notes["ELF::Note<br/>Build info, properties<br/>GNU extensions"]
    end
    
    subgraph "ELF Building System"
        Builder["ELF::Builder<br/>Binary reconstruction<br/>Layout management"]
        ExeLayout["ExeLayout<br/>Executable/library layout<br/>Dynamic symbol sorting"]
        ObjectLayout["ObjectFileLayout<br/>Object file layout<br/>Section relocations"]
        BuilderConfig["Builder::config_t<br/>Feature toggles<br/>Relocation strategy"]
    end
    
    ElfFiles --> ParseFunc
    ParserConfig --> ParseFunc
    ParseFunc --> Binary
    
    Binary --> Header
    Binary --> Sections
    Binary --> Segments
    Binary --> Symbols
    Binary --> Relocations
    Binary --> DynamicEntries
    Binary --> Notes
    
    Binary --> Builder
    BuilderConfig --> Builder
    Builder --> ExeLayout
    Builder --> ObjectLayout
    
    Builder --> ElfFiles
```

Sources: [src/ELF/Binary.cpp:77-80](), [include/LIEF/ELF/Binary.hpp:59-64](), [include/LIEF/ELF/Parser.hpp:70-93](), [include/LIEF/ELF/Builder.hpp:48-81]()

## ELF Binary Class Architecture

The `ELF::Binary` class serves as the central representation for all ELF file types, providing unified access to ELF structures while maintaining format-specific details. It inherits from the abstract `LIEF::Binary` base class.

```mermaid
graph LR
    subgraph "Binary Class Hierarchy"
        LiefBinary["LIEF::Binary<br/>Abstract base class"]
        ElfBinary["ELF::Binary<br/>ELF-specific implementation"]
    end
    
    subgraph "Core Data Members"
        Header_["header_<br/>ELF::Header<br/>File metadata"]
        Type_["type_<br/>Header::CLASS<br/>ELF32/ELF64"]
        Sections_["sections_<br/>vector&lt;unique_ptr&lt;Section&gt;&gt;<br/>Section table"]
        Segments_["segments_<br/>vector&lt;unique_ptr&lt;Segment&gt;&gt;<br/>Program header table"]
    end
    
    subgraph "Symbol Management"
        DynSymbols["dynamic_symbols_<br/>Dynamic symbol table<br/>.dynsym section"]
        SymtabSymbols["symtab_symbols_<br/>Static symbol table<br/>.symtab section"]
        SymbolVersioning["Symbol versioning<br/>SymbolVersion tables<br/>GNU extensions"]
    end
    
    subgraph "Dynamic Linking"
        DynamicEntries_["dynamic_entries_<br/>vector&lt;unique_ptr&lt;DynamicEntry&gt;&gt;<br/>PT_DYNAMIC content"]
        Relocations_["relocations_<br/>vector&lt;unique_ptr&lt;Relocation&gt;&gt;<br/>All relocation types"]
        Hashing["Hash tables<br/>GnuHash, SysvHash<br/>Symbol lookup optimization"]
    end
    
    LiefBinary --> ElfBinary
    ElfBinary --> Header_
    ElfBinary --> Type_
    ElfBinary --> Sections_
    ElfBinary --> Segments_
    ElfBinary --> DynSymbols
    ElfBinary --> SymtabSymbols
    ElfBinary --> SymbolVersioning
    ElfBinary --> DynamicEntries_
    ElfBinary --> Relocations_
    ElfBinary --> Hashing
```

Sources: [include/LIEF/ELF/Binary.hpp:59-181](), [src/ELF/Binary.cpp:77-130](), [src/ELF/Binary.cpp:154-173]()

## Parser Configuration and Processing

The ELF parser handles the complexity of 32-bit vs 64-bit formats and different endianness. It provides configurable strategies to handle symbol counting, which is critical for parsing malformed or "sectionless" binaries.

The `Parser` uses a template-based approach (`Parser.tcc`) to process `Elf32` and `Elf64` structures generically. It also includes logic to determine endianness by peeking at the `e_machine` field if the identity header is ambiguous.

| Configuration Option | Purpose |
|---------------------|---------|
| `parse_relocations` | Parse relocation entries |
| `parse_dyn_symbols` | Parse dynamic symbol table |
| `parse_symtab_symbols` | Parse static symbol table |
| `parse_symbol_versions` | Parse GNU symbol versioning |
| `parse_notes` | Parse note sections/segments |
| `count_mtd` | `DYNSYM_COUNT` strategy (HASH, SECTION, RELOCATIONS) |

Sources: [src/ELF/Parser.cpp:203-214](), [src/ELF/Parser.tcc:57-185](), [include/LIEF/ELF/Parser.hpp:135-158](), [tests/elf/test_parser.py:6-17]()

## ELF Building and Reconstruction

The `ELF::Builder` class takes an `ELF::Binary` object and reconstructs a valid file. This process is complex as it requires recalculating offsets, updating headers, and potentially relocating sections if their size has changed.

### Builder Configuration Matrix

| Component | Configuration Flag | Purpose |
|-----------|-------------------|---------|
| Hash Tables | `dt_hash`, `gnu_hash` | Rebuild DT_HASH and DT_GNU_HASH |
| Dynamic Section | `dynamic_section` | Rebuild PT_DYNAMIC segment |
| Symbol Tables | `symtab`, `static_symtab` | Rebuild symbol tables |
| Relocations | `rela`, `jmprel`, `relr` | Rebuild relocation sections |
| Special | `force_relocate` | Force relocation of all structures |

### Layout Management System

The builder delegates specific layout logic to specialized classes:
- **ExeLayout**: Handles executables and shared libraries, focusing on segment alignment and dynamic symbol sorting.
- **ObjectFileLayout**: Handles relocatable (`.o`) files where section order and section-relative relocations are primary.

```mermaid
graph TB
    subgraph "Builder Core"
        BuilderClass["ELF::Builder<br/>Template dispatch<br/>Layout coordination"]
        ConfigT["Builder::config_t<br/>Feature flags<br/>Build options"]
    end
    
    subgraph "Layout Types"
        ExeLayoutClass["ExeLayout<br/>Executables/libraries<br/>Dynamic symbol sorting"]
        ObjLayoutClass["ObjectFileLayout<br/>Object files<br/>Section-based layout"]
        BaseLayout["Layout<br/>Common functionality"]
    end
    
    BuilderClass --> ConfigT
    BuilderClass --> ExeLayoutClass
    BuilderClass --> ObjLayoutClass
    ExeLayoutClass --> BaseLayout
    ObjLayoutClass --> BaseLayout
```

Sources: [include/LIEF/ELF/Builder.hpp:55-81](), [src/ELF/Builder.tcc:62-130](), [src/ELF/Builder.tcc:135-160]()

## Architecture and File Type Support

LIEF supports a wide range of architectures (x86, ARM, MIPS, PowerPC, RISC-V, etc.) and handles the specific flags and relocations for each.

| File Type | Header Constant | Build Path |
|-----------|----------------|------------|
| Executables | `Header::FILE_TYPE::EXEC` | `build_exe_lib<ELF_T>()` |
| Shared Libraries | `Header::FILE_TYPE::DYN` | `build_exe_lib<ELF_T>()` |
| Object Files | `Header::FILE_TYPE::REL` | `build_relocatable<ELF_T>()` |
| Core Dumps | `Header::FILE_TYPE::CORE` | `build_exe_lib<ELF_T>()` |

Sources: [src/ELF/EnumToString.cpp:22-122](), [src/ELF/Builder.tcc:99-130](), [src/ELF/Binary.tcc:73-233]()

## Child Pages

For more detailed technical information, see the following child pages:

- [ELF Binary Representation](#3.1) — Detailed view of the `ELF::Binary` class, the three-stage lifecycle (parse/modify/build), and the difference between `ExeLayout` and `ObjectFileLayout`.
- [ELF Parser Implementation](#3.2) — Deep dive into `Parser.tcc`, symbol counting strategies, and how LIEF handles malformed binaries.
- [ELF Structures & Components](#3.3) — Technical details on Segments, Sections, Relocations, Symbol Versioning (VERNEED/VERDEF), and ELF Notes (including core dump analysis).

---

