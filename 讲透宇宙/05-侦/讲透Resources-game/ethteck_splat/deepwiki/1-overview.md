<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [pyproject.toml](pyproject.toml)

</details>



Splat is a binary splitting tool designed to assist with decompilation and modding projects. It specializes in splitting and disassembling binary files (ROMs) into manageable components such as code, data, and various assets. Currently, splat supports Nintendo 64, PlayStation (PSX), PlayStation 2, and PlayStation Portable platforms.

For installation instructions, see [Installation](#1.1). For getting started with your first project, see [Getting Started](#1.2).

## Core Architecture

Splat follows a consistent workflow that transforms binary files into structured source components that can be rebuilt back into a matching binary.

```mermaid
flowchart TD
    User["User"] -->|"provides"| Config["YAML Configuration"]
    User -->|"provides"| Binary["ROM/Binary File"]
    User -->|"executes"| CLI["splat CLI"]
    
    CLI -->|"calls"| SM["Split Module"]
    Config -->|"defines"| SM
    Binary -->|"input to"| SM
    
    SM -->|"creates"| SEG["Segments"]
    SM -->|"scans"| SYM["Symbols"]
    
    SEG -->|"processes"| AS["Assembly Code"]
    SEG -->|"processes"| CD["C Code"]
    SEG -->|"processes"| DAT["Data"]
    SEG -->|"processes"| ASSETS["Assets"]
    
    SM -->|"generates"| LS["Linker Script"]
    
    AS --> OUT["Output Files"]
    CD --> OUT
    DAT --> OUT
    ASSETS --> OUT
    LS --> OUT
    
    OUT -->|"used for"| RB["Rebuilding Binary"]
```

Sources: `README.md`, `docs/Home.md`

## Key Components

Splat is organized into several key components that work together to analyze and split binary files:

```mermaid
classDiagram
    class SplatSystem {
        +CLI
        +Configuration
        +SplitModule
        +Platforms
        +SegmentTypes
        +Disassembler
        +Utilities
    }
    
    SplatSystem -- CLI
    SplatSystem -- Configuration
    SplatSystem -- SplitModule
    SplatSystem -- Platforms
    SplatSystem -- SegmentTypes
    SplatSystem -- Disassembler
    SplatSystem -- Utilities
    
    class CLI {
        +split command
        +create_config command
    }
    
    class Configuration {
        +YAML parsing
        +Segment definitions
        +Global options
    }
    
    class SplitModule {
        +scan phase
        +split phase
    }
    
    class Platforms {
        +N64
        +PSX
        +PS2
        +PSP
    }
    
    class SegmentTypes {
        +code
        +data
        +rodata
        +bss
        +assets
        +others
    }
    
    class Disassembler {
        +spimdisasm integration
        +code analysis
    }
    
    class Utilities {
        +Symbol management
        +Helper functions
    }
    
    class ExternalDependencies {
        +spimdisasm
        +rabbitizer
        +n64img
        +crunch64
    }
    
    Disassembler -- ExternalDependencies
    SegmentTypes -- ExternalDependencies
```

Sources: `pyproject.toml`, `README.md`

## Workflow

Splat operates in two main phases: scan and split. This two-phase approach allows for thorough analysis before any files are generated.

```mermaid
flowchart TD
    subgraph "Scan Phase"
        A["Initialize"] --> B["Scan Segments"]
        B --> C["Detect Symbols"]
        C --> D["Analyze Functions"]
        D --> E["Build Symbol Tables"]
    end
    
    subgraph "Split Phase"
        E --> F["Split Segments"]
        F --> G["Generate Assembly"]
        G --> H["Generate C Code"]
        H --> I["Process Data/Assets"]
        I --> J["Generate Linker Script"]
    end
    
    J --> K["Output Files"]
    
    subgraph "Output Structure"
        K --> L["asm/ - Assembly files"]
        K --> M["src/ - C source files"]
        K --> N["assets/ - Extracted assets"]
        K --> O["linker_scripts/ - Linker files"]
    end
```

Sources: `docs/Home.md`, `docs/General-Workflow.md`

## Segment Types

Splat organizes binary content into different segment types, which determine how each part of the binary is processed and outputted.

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
        +process functions
        +analyze code
    }
    
    class CommonSegData {
        +process data variables
        +disassemble data as assembly
    }
    
    class CommonSegRodata {
        +process read-only data
        +handle jump tables, strings
    }
    
    class CommonSegBss {
        +handle uninitialized data
    }
    
    class CommonSegC {
        +generate C files
        +manage nonmatching functions
    }
```

Sources: `CHANGELOG.md`

## Configuration

Splat is highly configurable through YAML files, allowing users to define precisely how their binary should be split.

```mermaid
graph TD
    A["YAML Configuration"] --> B["Global Options"]
    A --> C["Segment Definitions"]
    
    B --> D["Platform Options"]
    D --> D1["platform: n64, psx, ps2, psp"]
    D --> D2["compiler: GCC, IDO, PSYQ, etc."]
    D --> D3["endianness: big, little"]
    
    B --> E["Path Options"]
    E --> E1["src_path"]
    E --> E2["asm_path"]
    E --> E3["asset_path"]
    
    B --> F["Disassembly Options"]
    F --> F1["disassemble_all"]
    F --> F2["find_file_boundaries"]
    F --> F3["migrate_rodata_to_functions"]
    
    C --> G["Segment"]
    G --> G1["type: code, data, rodata, bss, etc."]
    G --> G2["start: ROM address"]
    G --> G3["vram: Virtual memory address"]
    G --> G4["subsegments: Nested segments"]
```

Sources: `CHANGELOG.md`

## Binary Splitting Process

The main function of splat is to split a binary ROM file into segments according to the configuration provided.

### Example Configuration Structure

A typical splat configuration might look like this:

```yaml
# Global options
options:
  platform: n64
  compiler: ido
  base_path: .
  src_path: src
  asm_path: asm
  
# ROM segments
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: main
    type: code
    start: 0x1000
    vram: 0x80240000
    subsegments:
      - [0x1000, c, boot]
      - [0x2500, data, boot]
      - [0x3000, rodata, boot]
      - [0x4000, c, game]
      # More subsegments...
```

Sources: `docs/General-Workflow.md`

## Command-Line Interface

Splat provides a command-line interface for its main functions:

```mermaid
graph LR
    A["splat CLI"] --> B["split"]
    A --> C["create_config"]
    
    B -->|"Splits binary according to config"| D["split.py"]
    C -->|"Generates initial config from binary"| E["create_config.py"]
    
    D --> F["Output Files"]
    E --> G["YAML Configuration"]
```

Sources: `CHANGELOG.md`, `pyproject.toml`

## Key Features

Splat offers numerous features designed to facilitate the decompilation process:

1. **Platform Support**: Native support for N64, PSX, PS2, and PSP binaries
2. **Segment Types**: Various segment types for different data (code, data, rodata, bss, assets)
3. **Symbol Management**: Ability to define and manage symbols for better decompilation
4. **Linker Script Generation**: Automatic generation of linker scripts for rebuilding
5. **File Boundary Detection**: Automatic detection of file boundaries in code segments
6. **Rodata Migration**: Can migrate read-only data into functions for better organization
7. **Caching**: Improved performance through caching during repeated runs
8. **Extensibility**: Support for custom segment types and platforms

Sources: `CHANGELOG.md`, `README.md`

## Supported Platforms

Splat currently supports the following platforms:

| Platform | Description | Added in Version |
|----------|-------------|------------------|
| N64      | Nintendo 64 | Initial release  |
| PSX      | PlayStation 1 | Early version  |
| PS2      | PlayStation 2 | 0.22.0         |
| PSP      | PlayStation Portable | 0.24.0  |

For platform-specific features, see [Platform Support](#6).

Sources: `README.md`, `CHANGELOG.md`

## Project Examples

Splat is used by numerous decompilation projects, including:

- Paper Mario (N64)
- Pokemon Snap (N64)
- Dr. Mario 64 (N64)
- Final Fantasy 7 (PSX)
- Kingdom Hearts (PS2)

For a more comprehensive list of projects using splat, see [Examples](#5.2).

Sources: `docs/Examples.md`

---

