<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [pyproject.toml](pyproject.toml)
- [src/splat/__init__.py](src/splat/__init__.py)

</details>



This page explains the fundamental architecture and operational model of splat, a binary splitting tool designed primarily for reverse engineering retro video game binaries. It covers how splat approaches binary splitting, the core components, segment types, and the operational workflow. For detailed installation instructions, see [Installation](#1.1), and for getting started with your first project, see [Getting Started](#1.2).

## Binary Splitting Overview

Binary splitting is the process of dividing a compiled executable (like a Nintendo 64 ROM) into its component parts: code, data, graphics, and other segments. Splat enables this process by systematically analyzing a binary and producing separate files for each component based on configuration settings.

```mermaid
flowchart TD
    subgraph "Input"
        Binary["Game ROM/Binary"]
        Config["YAML Configuration"]
        SymbolAddrs["symbol_addrs.txt"]
    end

    subgraph "splat Process"
        ScanPhase["Scan Phase"]
        SplitPhase["Split Phase"]
    end

    subgraph "Output"
        AsmFiles["Assembly Files (.s)"]
        CFiles["C Files (.c)"]
        DataFiles["Data Files (.data.s)"]
        LinkerScript["Linker Script (.ld)"]
    end

    Binary --> ScanPhase
    Config --> ScanPhase
    SymbolAddrs --> ScanPhase
    
    ScanPhase --> SplitPhase
    
    SplitPhase --> AsmFiles
    SplitPhase --> CFiles
    SplitPhase --> DataFiles
    SplitPhase --> LinkerScript
```

Splat's ultimate goal is to produce files that can be recompiled to create a binary identical to the original, enabling full decompilation of retro video games.

Sources: [docs/Home.md:1-22](), [docs/General-Workflow.md:1-4]()

## Core Architecture

The core architecture of splat consists of several key components that work together to analyze and split binaries.

```mermaid
classDiagram
    class SplitModule {
        +initialize_config()
        +scan_segments()
        +split_segments()
        +generate_linker_script()
    }

    class Segment {
        +type: str
        +rom_start: int
        +rom_end: int
        +vram_start: int
        +scan()
        +split()
        +get_linker_entries()
    }

    class SegmentTypes {
        +CommonSegCode
        +CommonSegData
        +CommonSegRodata
        +CommonSegBss
        +CommonSegC
        +CommonSegGroup
    }

    class Disassembler {
        +disassemble_code()
        +disassemble_data()
        +get_symbols()
    }

    class SymbolManager {
        +add_symbol()
        +get_symbol()
        +migrate_rodata_symbols()
    }

    class LinkerWriter {
        +write_linker_script()
        +write_section_entries()
    }

    SplitModule --> Segment : uses
    SplitModule --> SymbolManager : manages
    SplitModule --> LinkerWriter : generates
    Segment <|-- SegmentTypes : inherits
    Segment --> Disassembler : uses
```

### Key Components

1. **Split Module**: The central component that manages the splitting process, coordinates the analysis of segments, and handles the generation of output files.

2. **Segment Types**: Various types of segments that know how to process different parts of the binary (code, data, etc.).

3. **Disassembler**: Handles the disassembly of code and data sections, leveraging external disassembly libraries like `spimdisasm`.

4. **Symbol Manager**: Manages symbol information, mapping memory addresses to meaningful names.

5. **Linker Writer**: Generates the linker script needed to rebuild the binary.

Sources: [src/splat/__init__.py:1-12](), [CHANGELOG.md:11-12]()

## Two-Phase Processing Model

Splat operates in two distinct phases: scan and split. This two-phase approach allows splat to first analyze the binary to gather information, then use that information to actually split the binary into separate files.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Config as "Configuration"
    participant SplitModule as "Split Module"
    participant Segments as "Segments"
    participant Disassembler as "Disassembler"
    participant SymbolManager as "Symbol Manager"
    participant LinkerWriter as "Linker Writer"
    participant Files as "Output Files"

    User->>CLI: Run splat with config
    CLI->>Config: Load configuration
    Config->>SplitModule: Initialize
    
    Note over SplitModule,Files: Scan Phase
    
    SplitModule->>Segments: Initialize segments
    SplitModule->>SymbolManager: Initialize symbols
    SplitModule->>Segments: Scan segments
    Segments->>Disassembler: Analyze code/data
    Disassembler->>SymbolManager: Register symbols
    
    Note over SplitModule,Files: Split Phase
    
    SplitModule->>Segments: Split segments
    Segments->>Files: Generate .s/.c files
    SplitModule->>LinkerWriter: Generate linker script
    LinkerWriter->>Files: Write linker script
    
    CLI->>User: Report completion
```

### Scan Phase

During the scan phase, splat:

1. Initializes configuration options from the YAML file
2. Sets up platform-specific settings
3. Creates segment objects based on configuration
4. Analyzes the binary to detect functions, data structures, and symbols
5. Builds a comprehensive understanding of the binary's structure

### Split Phase

During the split phase, splat:

1. Processes each segment according to its type
2. Generates assembly files for code segments
3. Creates C stubs for segments marked as C code
4. Extracts data segments and formats them appropriately
5. Generates a linker script that defines how the components should be linked back together

This two-phase approach ensures that splat has a complete understanding of the binary before attempting to split it, resulting in more accurate disassembly and better symbol detection.

Sources: [docs/Home.md:12-20](), [docs/General-Workflow.md:95-108]()

## Segment Types

Segments are the fundamental units that splat works with. Each segment represents a contiguous region of the binary with a specific purpose.

```mermaid
classDiagram
    Segment <|-- CommonSegment
    CommonSegment <|-- CommonSegGroup
    CommonSegGroup <|-- CommonSegCode
    CommonSegment <|-- CommonSegCodeSubsegment
    CommonSegCodeSubsegment <|-- CommonSegData
    CommonSegData <|-- CommonSegRodata
    CommonSegData <|-- CommonSegBss
    CommonSegCodeSubsegment <|-- CommonSegC
    CommonSegC <|-- CommonSegAsmtu
    
    class Segment {
        +type: str
        +rom_start: int
        +rom_end: int
        +vram_start: int
        +scan()
        +split()
        +get_linker_entries()
    }
    
    class CommonSegCode {
        +subsegments: List
        +parse_subsegments()
        +_insert_all_auto_sections()
    }
    
    class CommonSegData {
        +disassemble_data()
        +get_linker_section()
    }
    
    class CommonSegRodata {
        +get_linker_section()
        +get_section_flags()
    }
    
    class CommonSegC {
        +scan()
        +split()
        +create_c_file()
    }
```

### Basic Segment Types

| Segment Type | Description | Generated Files |
|--------------|-------------|-----------------|
| **code** | Executable code | Assembly (.s) files |
| **data** | Initialized data | Data (.data.s) files |
| **rodata** | Read-only data | Rodata (.rodata.s) files |
| **bss** | Uninitialized data | BSS (.bss.s) files |
| **c** | Code to be reimplemented in C | C (.c) files and assembly nonmatchings |
| **group** | Container for other segments | None (organizational only) |

### Special Segment Types

- **asm**: Pure assembly code that is not intended to be converted to C
- **hasm**: Handwritten assembly code that should be preserved
- **bin**: Raw binary data that should be included as-is
- **linker_offset**: Advances the ROM position without producing output

### Platform-Specific Segment Types

- **N64**: gfx, vtx, img, palette, ipl3, rsp
- **PSX**: psx_seq
- **PS2**: lit4, lit8, ctor, vtables
- **PSP**: psp_specific_segments

Segments can contain subsegments, allowing for hierarchical organization of the binary. This is especially useful for code segments that contain multiple functions or data segments with different types of data.

Sources: [CHANGELOG.md:600-607](), [CHANGELOG.md:675-677](), [CHANGELOG.md:235-238]()

## Symbol Management

Symbols are names assigned to memory addresses, representing functions, variables, or other meaningful locations in the binary. Splat manages symbols to create more readable disassembly and facilitate decompilation.

```mermaid
flowchart TD
    SymbolAddrsFile["symbol_addrs.txt"] --> SymbolManager["SymbolManager"]
    BinaryAnalysis["Binary Analysis"] --> SymbolManager
    
    SymbolManager --> FunctionSymbols["Function Symbols"]
    SymbolManager --> DataSymbols["Data Symbols"]
    SymbolManager --> RodataSymbols["Rodata Symbols"]
    
    FunctionSymbols --> Disassembler["Disassembler"]
    DataSymbols --> Disassembler
    RodataSymbols --> Disassembler
    
    Disassembler --> AssemblyFiles["Assembly Files"]
    
    RodataSymbols --> SymbolMigration["Symbol Migration"]
    SymbolMigration --> CFunctions["C Functions"]
```

### Symbol Sources

- **symbol_addrs.txt**: User-provided file mapping addresses to symbol names and types
- **Auto-detection**: During the scan phase, splat can automatically detect some symbols based on patterns and references

### Symbol Types

- **Functions**: Executable code with a specific purpose
- **Labels**: Locations in the code used as branch targets
- **Variables**: Data stored in memory (various types: s8, u8, s16, u16, s32, u32, etc.)
- **Jump Tables**: Arrays of addresses used for switch statements
- **Strings**: Text data in various encodings
- **Custom Types**: User-defined data structures

### Symbol Migration

One important concept in splat is "symbol migration," particularly for read-only data (rodata). When decompiling a function that references rodata, the rodata symbols can be "migrated" to be included with the function rather than in a separate file. This makes the C code more natural by including constants and string literals directly with the functions that use them.

Sources: [CHANGELOG.md:670-673](), [docs/General-Workflow.md:217-231](), [CHANGELOG.md:100-104]()

## Configuration System

Splat is driven by a YAML configuration file that defines how the binary should be split and processed.

```mermaid
flowchart TD
    subgraph "YAML Configuration"
        GlobalOptions["Global Options"]
        SegmentDefinitions["Segment Definitions"]
        PlatformOptions["Platform Options"]
        PathOptions["Path Options"]
    end
    
    GlobalOptions --> SplitModule["Split Module"]
    SegmentDefinitions --> SegmentFactory["Segment Factory"]
    PlatformOptions --> PlatformInitializer["Platform Initializer"]
    PathOptions --> FileManager["File Manager"]
    
    SegmentFactory --> Segments["Segments"]
    PlatformInitializer --> Disassembler["Disassembler Settings"]
    FileManager --> OutputPaths["Output Paths"]
    
    Segments --> SplitModule
    Disassembler --> SplitModule
    OutputPaths --> SplitModule
```

### Configuration Structure

A typical configuration file has these main components:

1. **Global Options**: Settings that apply to the entire splitting process
   - `platform`: Target platform (n64, psx, ps2, psp)
   - `compiler`: Compiler used (IDO, GCC, MWCC, etc.)
   - `endianness`: Big or little endian
   - Path settings for various outputs

2. **Segment Definitions**: Detailed descriptions of each segment in the binary
   - Type, start address, VRAM address, name
   - Subsegments and their properties
   - Special handling instructions

Here's a simplified example of a segment definition:

```yaml
- name: main
  type: code
  start: 0x1000
  vram: 0x80001000
  subsegments:
    - [0x1000, c, main]
    - [0x2000, data, main]
    - [0x3000, rodata, main]
```

### Configuration Changes

The configuration can be modified iteratively as the decompilation progresses. For example, as code is decompiled from assembly to C, the segment type can be changed from `asm` to `c`, and when data is moved into the C file, the segment type can be changed from `data` to `.data` to indicate that the data should be taken from the compiled C file rather than directly from the binary.

Sources: [docs/General-Workflow.md:9-27](), [docs/General-Workflow.md:232-256]()

## Workflow Integration

Splat is designed to integrate with the broader decompilation workflow, which typically involves:

```mermaid
flowchart LR
    ROM["Game ROM"] --> Splat["splat"]
    Splat --> AssemblyFiles["Assembly Files"]
    Splat --> CStubs["C Stubs"]
    Splat --> LinkerScript["Linker Script"]
    
    AssemblyFiles --> Assembler["Assembler"]
    CStubs --> Decompiler["Manual Decompilation"]
    Decompiler --> CFiles["C Files"]
    
    CFiles --> Compiler["Compiler"]
    Assembler --> ObjectFiles["Object Files"]
    Compiler --> ObjectFiles
    
    ObjectFiles --> Linker["Linker"]
    LinkerScript --> Linker
    
    Linker --> RebuiltROM["Rebuilt ROM"]
    
    RebuiltROM -- "Compare" --> ROM
```

### Typical Workflow

1. **Initial Configuration**: Create a basic splat configuration to split the binary
2. **Iterative Refinement**: Adjust the configuration based on analysis and decompilation progress
3. **Function Decompilation**: Convert assembly functions to C code
4. **Data Migration**: Move data from assembly to C files
5. **Rebuilding**: Compile and link everything to ensure it matches the original binary

As decompilation progresses, the configuration evolves to reflect the changing nature of the project, with more segments being migrated from assembly to C.

Sources: [docs/General-Workflow.md:1-266]()

## Platform Support

Splat supports multiple platforms, each with their own unique requirements and features.

| Platform | Description | Notable Features |
|----------|-------------|-----------------|
| **N64**  | Nintendo 64 | Image extraction, GFX/VTX parsing, IPL3 support |
| **PSX**  | PlayStation | PS-X EXE format, GTE instructions |
| **PS2**  | PlayStation 2 | R5900 instruction set, special sections |
| **PSP**  | PlayStation Portable | MIPS allegrex instruction set |

Each platform has specific segment types and processing rules to handle the unique aspects of that platform's architecture and file formats.

```mermaid
flowchart TD
    Platform["Platform Selection"] --> N64["N64"]
    Platform --> PSX["PSX"]
    Platform --> PS2["PS2"]
    Platform --> PSP["PSP"]
    
    N64 --> N64Segments["N64-specific Segments"]
    N64 --> BigEndian["Big Endian"]
    N64 --> N64Compilers["IDO, GCC, KMC, EGCS"]
    
    PSX --> PSXSegments["PSX-specific Segments"]
    PSX --> LittleEndian["Little Endian"]
    PSX --> PSXCompilers["PSYQ, GCC"]
    
    PS2 --> PS2Segments["PS2-specific Segments"]
    PS2 --> LittleEndian
    PS2 --> PS2Compilers["EEGCC, MWCCPS2"]
    
    PSP --> PSPSegments["PSP-specific Segments"]
    PSP --> LittleEndian
    PSP --> PSPCompilers["PSP-specific Compilers"]
```

The platform setting affects many aspects of splat's operation, including:

- Instruction set used for disassembly
- Endianness of the binary
- Default compiler assumptions
- Available segment types
- Special handling for platform-specific formats

Sources: [CHANGELOG.md:719-723](), [CHANGELOG.md:738-740](), [docs/Examples.md:1-35]()

## Summary

Splat provides a powerful, flexible framework for splitting binary files into their component parts, enabling the decompilation of retro video games. Its core concepts—segments, symbols, configuration, and two-phase processing—form the foundation for successful decompilation projects.

Understanding these core concepts is essential for effectively using splat in a decompilation project. For more details on specific aspects, refer to the other sections of this documentation.

---

