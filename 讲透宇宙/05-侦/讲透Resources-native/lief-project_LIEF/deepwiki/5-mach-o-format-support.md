<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 5 Mach-O Format Support · fetched 2026-11-16 -->

# Mach-O Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/MachO/objects/pyBinary.cpp](api/python/src/MachO/objects/pyBinary.cpp)
- [api/python/src/MachO/objects/pyParserConfig.cpp](api/python/src/MachO/objects/pyParserConfig.cpp)
- [include/LIEF/COFF/Parser.hpp](include/LIEF/COFF/Parser.hpp)
- [include/LIEF/MachO/Binary.hpp](include/LIEF/MachO/Binary.hpp)
- [include/LIEF/MachO/BinaryParser.hpp](include/LIEF/MachO/BinaryParser.hpp)
- [include/LIEF/MachO/Builder.hpp](include/LIEF/MachO/Builder.hpp)
- [include/LIEF/MachO/DyldInfo.hpp](include/LIEF/MachO/DyldInfo.hpp)
- [include/LIEF/MachO/Parser.hpp](include/LIEF/MachO/Parser.hpp)
- [include/LIEF/MachO/ParserConfig.hpp](include/LIEF/MachO/ParserConfig.hpp)
- [include/LIEF/MachO/ThreadCommand.hpp](include/LIEF/MachO/ThreadCommand.hpp)
- [include/LIEF/endianness_support.hpp](include/LIEF/endianness_support.hpp)
- [src/COFF/Parser.cpp](src/COFF/Parser.cpp)
- [src/MachO/Binary.cpp](src/MachO/Binary.cpp)
- [src/MachO/BinaryParser.cpp](src/MachO/BinaryParser.cpp)
- [src/MachO/BinaryParser.tcc](src/MachO/BinaryParser.tcc)
- [src/MachO/Builder.cpp](src/MachO/Builder.cpp)
- [src/MachO/Builder.tcc](src/MachO/Builder.tcc)
- [src/MachO/CMakeLists.txt](src/MachO/CMakeLists.txt)
- [src/MachO/DyldInfo.cpp](src/MachO/DyldInfo.cpp)
- [src/MachO/Parser.cpp](src/MachO/Parser.cpp)
- [src/MachO/ParserConfig.cpp](src/MachO/ParserConfig.cpp)
- [src/MachO/Structures.hpp](src/MachO/Structures.hpp)
- [src/MachO/ThreadCommand.cpp](src/MachO/ThreadCommand.cpp)
- [src/MachO/dyld_opcodes.hpp](src/MachO/dyld_opcodes.hpp)
- [src/MachO/endianness_support.cpp](src/MachO/endianness_support.cpp)
- [src/MachO/layout_check.cpp](src/MachO/layout_check.cpp)
- [src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp](src/PE/LoadConfigurations/DynamicRelocation/DynamicFixupARM64X.cpp)
- [tests/coff/test_coff_strings.py](tests/coff/test_coff_strings.py)
- [tests/macho/test_builder.py](tests/macho/test_builder.py)
- [tests/macho/test_generic.py](tests/macho/test_generic.py)
- [tests/macho/test_issues.py](tests/macho/test_issues.py)

</details>



LIEF provides comprehensive support for parsing, analyzing, and modifying Mach-O binaries—the native executable format for Apple operating systems including macOS, iOS, tvOS, and watchOS. The implementation centers around the `MachO::Binary` class and uses template-based parsing and building systems to handle both 32-bit and 64-bit architectures across single and fat (universal) binaries.

## Core Architecture

LIEF's Mach-O support is built around several key classes that handle different aspects of the format. The system is designed to handle the complexities of the Mach-O layout, including the load command table and the `__LINKEDIT` segment.

### Mach-O Binary Structure in LIEF
```mermaid
graph TD
    subgraph "Binary Class Structure [src/MachO/Binary.cpp]"
        Binary["MachO::Binary"]
        Header["Header [header_]"]
        Commands["commands_ [vector<unique_ptr<LoadCommand>>]"]
        Segments["segments_cache_ [vector<SegmentCommand*>]"]
        Sections["sections_cache_ [vector<Section*>]"]
        Symbols["symbols_ [vector<unique_ptr<Symbol>>]"]
        Libraries["libraries_cache_ [vector<DylibCommand*>]"]
        
        Binary --> Header
        Binary --> Commands
        Binary --> Segments
        Binary --> Sections
        Binary --> Symbols
        Binary --> Libraries
    end
```
Sources: [include/LIEF/MachO/Binary.hpp:117-212](), [src/MachO/Binary.cpp:82-83]()

### Key Classes and Responsibilities
```mermaid
classDiagram
    class "MachO::Binary" {
        +header_ : Header
        +commands_ : commands_t
        +segments_ : segments_cache_t
        +sections_ : sections_cache_t
        +symbols_ : symbols_t
        +write(filename) : void
        +patch_address() : void
        +add(LoadCommand) : LoadCommand*
        +remove(LoadCommand) : bool
    }
    
    class "BinaryParser" {
        +parse~MACHO_T~() : ok_error_t
        +parse_header~MACHO_T~() : ok_error_t
        +parse_load_commands~MACHO_T~() : ok_error_t
        +init_and_parse() : ok_error_t
    }
    
    class "Builder" {
        +build~T~() : ok_error_t
        +build_linkedit~T~() : ok_error_t
        +build_segments~T~() : ok_error_t
        +build_fat() : ok_error_t
    }
    
    class "SegmentCommand" {
        +sections_ : vector~unique_ptr~Section~~
        +content() : span~const uint8_t~
        +virtual_address() : uint64_t
        +file_offset() : uint64_t
    }
    
    BinaryParser --> Binary : creates
    Binary --> Builder : uses
    Binary *-- SegmentCommand : contains
```
Sources: [include/LIEF/MachO/Binary.hpp:102-212](), [include/LIEF/MachO/BinaryParser.hpp:112-143](), [include/LIEF/MachO/Builder.hpp:51-85](), [src/MachO/Binary.cpp:174-196]()

## Template-Based Processing System

LIEF uses a template-based architecture to handle both 32-bit and 64-bit Mach-O files efficiently. The system distinguishes between `details::MachO32` and `details::MachO64` types throughout the parsing and building pipeline, ensuring that word-size differences are handled at compile-time.

### Parser and Builder Pipeline
The `BinaryParser` initiates the process by detecting the magic number and dispatching to the appropriate template specialization. For details on the internal representation and the `fat_offset` handling, see [Mach-O Binary Representation](#5.1).

```mermaid
graph TD
    subgraph "Entry Points [src/MachO/Parser.cpp]"
        ParseFunc["MachO::Parser::parse()"]
        ParseMem["MachO::Parser::parse_from_memory()"]
    end
    
    subgraph "Internal Dispatch [src/MachO/BinaryParser.cpp]"
        BinaryParser["BinaryParser::init_and_parse()"]
        Is64{"is64_?"}
        M32["parse<details::MachO32>()"]
        M64["parse<details::MachO64>()"]
    end
    
    subgraph "Builder Output [src/MachO/Builder.cpp]"
        Builder["Builder::build()"]
        B32["build<details::MachO32>()"]
        B64["build<details::MachO64>()"]
        Raw["Raw Binary / FatBinary"]
    end
    
    ParseFunc --> BinaryParser
    ParseMem --> BinaryParser
    BinaryParser --> Is64
    Is64 -->|No| M32
    Is64 -->|Yes| M64
    
    M32 --> Builder
    M64 --> Builder
    Builder --> B32
    Builder --> B64
    B32 --> Raw
    B64 --> Raw
```
Sources: [src/MachO/BinaryParser.cpp:124-143](), [src/MachO/Builder.cpp:50-52](), [src/MachO/Parser.cpp:58-68](), [src/MachO/Parser.cpp:112-142]()

## Binary Container System

The `MachO::Binary` class uses several container types to organize different components. These are often backed by caches to provide $O(1)$ or $O(\log N)$ access to specific elements like segments or symbols.

| Container | Type | Purpose |
|-----------|------|---------|
| `commands_` | `vector<unique_ptr<LoadCommand>>` | Primary storage for all load commands in file order. |
| `segments_cache_` | `vector<SegmentCommand*>` | Cached pointers to segment commands for fast iteration. |
| `sections_cache_` | `vector<Section*>` | Cached pointers to all sections across all segments. |
| `symbols_` | `vector<unique_ptr<Symbol>>` | Owned collection of symbol table entries. |
| `libraries_cache_` | `vector<DylibCommand*>` | Cached pointers to external library dependencies. |
| `relocations_` | `set<Relocation*, KeyCmp>` | Global set of relocations found in sections and segments. |

Sources: [include/LIEF/MachO/Binary.hpp:117-202](), [src/MachO/Binary.cpp:77-83]()

## Binary Modification System

LIEF provides extensive methods for modifying Mach-O files. This includes patching content, adding/removing load commands, and extending sections. For a deep dive into how segments and load commands are managed during modification, see [Mach-O Load Commands & Segments](#5.2).

### Key Modification Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add(LoadCommand)` | Appends a new load command and ensures space in the header. | [src/MachO/Binary.cpp:928-981]() |
| `remove(LoadCommand)` | Removes a command and updates the header counts. | [src/MachO/Binary.cpp:1016-1064]() |
| `patch_address()` | Overwrites data at a specific virtual address. | [src/MachO/Binary.cpp:96-172]() |
| `shift(size_t)` | Low-level mechanism to shift binary content for extra space. | [src/MachO/Binary.cpp:846-926]() |
| `ensure_command_space()` | Checks if there is enough padding for new load commands. | [src/MachO/Binary.cpp:783-844]() |

Sources: [src/MachO/Binary.cpp:96-172](), [src/MachO/Binary.cpp:783-1064]()

## LINKEDIT and Dynamic Linking

The `__LINKEDIT` segment is a critical part of the Mach-O format, containing the export trie, binding info, and chained fixups. LIEF provides specialized parsers for these structures.

*   **Dyld Info**: Handles classic binding, rebasing, and export opcodes via `DyldInfo`.
*   **Chained Fixups**: Supports the modern `LC_DYLD_CHAINED_FIXUPS` format via `DyldChainedFixups`.
*   **Export Trie**: Parses the trie structure to extract exported symbols via `DyldExportsTrie`.

For details on these features, see [Mach-O Load Commands & Segments](#5.2).

### Parsing Flow for LinkEdit Data
```mermaid
sequenceDiagram
    participant BP as BinaryParser
    participant B as Binary
    participant LE as LinkEdit Segment
    
    BP->>BP: parse_dyldinfo_export()
    BP->>BP: parse_dyldinfo_binds<MACHO_T>()
    BP->>BP: parse_dyld_exports()
    Note over BP: Parsing LC_DYLD_CHAINED_FIXUPS
    BP->>BP: parse_chained_payload<MACHO_T>()
    BP->>B: get_segment("__LINKEDIT")
    B-->>LE: LinkEdit instance
    BP->>LE: Set dyld_ and chained_fixups_ pointers
```
Sources: [src/MachO/BinaryParser.tcc:124-166](), [src/MachO/BinaryParser.tcc:143-154]()

## Fat Binary Support

LIEF supports Apple's "Universal" or "Fat" binary format, which encapsulates multiple Mach-O architectures in a single file. The `MachO::Parser` handles the `fat_header` and `fat_arch` structures to extract individual `MachO::Binary` slices.

*   **Parsing**: `MachO::Parser::parse_fat()` iterates through architectures and invokes `BinaryParser::parse` for each slice using the calculated `offset` and `size`.
*   **Building**: `MachO::Builder::build_fat()` assembles multiple binaries back into a universal file, handling alignment and offsets.

Sources: [src/MachO/Parser.cpp:177-220](), [src/MachO/Builder.cpp:212-238]()

## Related Pages
- [Mach-O Binary Representation](#5.1) — Details on the `Binary` class, symbol management, and the `Builder` architecture.
- [Mach-O Load Commands & Segments](#5.2) — Details on segment memory layout, `DyldInfo`, and modern chained fixups.

---

