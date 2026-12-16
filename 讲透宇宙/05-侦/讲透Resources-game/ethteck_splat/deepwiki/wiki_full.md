# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/splat/disassembler/spimdisasm_disassembler.py](src/splat/disassembler/spimdisasm_disassembler.py)
- [src/splat/util/compiler.py](src/splat/util/compiler.py)

</details>



This document explains how to install `splat` (also known as `splat64`), a binary splitting tool designed for decompiling retro video game ROMs. `splat` supports Nintendo 64, PlayStation (PSX), PlayStation 2, and PlayStation Portable platforms. For information on how to configure and use `splat` after installation, see [Getting Started](#1.2).

## System Requirements

Before installing `splat`, ensure your system meets these requirements:

- Python 3.9 or higher
- Appropriate dependencies for your target platform

## Installation Methods

### Via pip (Recommended)

The recommended way to install `splat` is via pip:

```bash
# For N64, PSX, PS2, or PSP projects
python3 -m pip install -U splat64[mips]

# For development purposes (includes all dependencies)
python3 -m pip install -U splat64[dev]
```

### Via requirements.txt

If your project uses a `requirements.txt` file for dependency management, add the following line:

```
splat64[mips]>=0.33.2,<1.0.0
```

Then install using:

```bash
python3 -m pip install -r requirements.txt
```

### Verifying Installation

To verify that `splat` is correctly installed, run:

```bash
splat --version
```

This should display the installed version of `splat` and its dependency `spimdisasm`.

## Dependency Structure

`splat` uses a modular dependency approach to minimize installation size based on your needs.

### Installation Architecture

```mermaid
graph TD
    User["User"] -->|"pip install"| InstallOptions["Installation Options"]
    InstallOptions --> CorePackage["splat64 (Core Package)"]
    InstallOptions -->|"[mips]"| MipsDependencies["MIPS Platform Support"]
    InstallOptions -->|"[dev]"| DevDependencies["Development Tools"]
    
    CorePackage --> CoreDeps["Core Dependencies"]
    CoreDeps --> PyYAML["PyYAML & pylibyaml\nConfiguration Parsing"]
    CoreDeps --> Tqdm["tqdm\nProgress Bars"]
    CoreDeps --> IntervalTree["intervaltree\nAddress Range Management"]
    CoreDeps --> Colorama["colorama\nTerminal Colors"]
    
    MipsDependencies --> Spimdisasm["spimdisasm ≥1.33.0\nMIPS Disassembler"]
    MipsDependencies --> Rabbitizer["rabbitizer ≥1.12.0\nInstruction Processing"]
    MipsDependencies --> Pygfxd["pygfxd\nGraphics Data Formats"]
    MipsDependencies --> N64img["n64img ≥0.3.3\nTexture Processing"]
    MipsDependencies --> Crunch64["crunch64 ≥0.5.1\nCompression Support"]
    
    DevDependencies --> Mypy["mypy\nType Checking"]
    DevDependencies --> Black["black\nCode Formatting"]
    DevDependencies --> TypeStubs["Type Stubs\n(PyYAML, colorama)"]
    DevDependencies --> MipsDeps["All [mips] Dependencies"]
    
    MipsDeps -.-> MipsDependencies
```

Sources: [pyproject.toml:13-35](), [requirements.txt:1-11]()

### Core Dependencies

These are always installed regardless of options:
- **PyYAML & pylibyaml**: For parsing YAML configuration files
- **tqdm**: For displaying progress bars during processing
- **intervaltree**: For managing address ranges within binary files
- **colorama**: For colored terminal output

### Platform Dependencies

The `[mips]` option installs dependencies required for N64, PSX, PS2, and PSP platforms:
- **spimdisasm** (≥1.33.0): Handles disassembly of MIPS binaries
- **rabbitizer** (≥1.12.0): Processes MIPS instructions
- **pygfxd**: Manages graphics data structures
- **n64img** (≥0.3.3): Processes N64 textures
- **crunch64** (≥0.5.1): Supports various compression formats

Sources: [pyproject.toml:22-28](), [requirements.txt:6-11](), [src/splat/disassembler/spimdisasm_disassembler.py:10]()

## Platform and Compiler Support

`splat` supports multiple platforms and compiler configurations:

```mermaid
graph TD
    SplatInstall["splat64[mips]"] --> PlatformSupport["Platform Support"]
    
    PlatformSupport --> N64["Nintendo 64"]
    PlatformSupport --> PSX["PlayStation (PSX)"]
    PlatformSupport --> PS2["PlayStation 2"]
    PlatformSupport --> PSP["PlayStation Portable"]
    
    SplatInstall --> Disassembler["SpimdisasmDisassembler"]
    Disassembler --> CompilerConfigs["Compiler Configurations"]
    
    CompilerConfigs --> GCC["GCC\nGeneral Compiler"]
    CompilerConfigs --> IDO["IDO\nN64 Official Compiler"]
    CompilerConfigs --> SN64["SN64\nSpecial Nintendo 64 Compiler"]
    CompilerConfigs --> KMC["KMC\nN64 Compiler"]
    CompilerConfigs --> EGCS["EGCS\niQue Compiler"]
    CompilerConfigs --> PSYQ["PSYQ\nPS1 Compiler"]
    CompilerConfigs --> MWCCPS2["MWCCPS2\nPS2 Compiler"]
    CompilerConfigs --> EEGCC["EEGCC\nPS2 GCC Variant"]
    
    NotSupported["Not Supported by splat"] --> GCWii["GameCube / Wii\n(Use decomp-toolkit instead)"]
```

Sources: [src/splat/util/compiler.py:20-73](), [src/splat/disassembler/spimdisasm_disassembler.py:59-79](), [README.md:32-34]()

## Troubleshooting

### Common Issues

1. **Missing Dependencies**: If you encounter errors about missing modules, ensure you've installed with the correct optional dependency group:
   ```bash
   python3 -m pip install -U splat64[mips]
   ```

2. **Version Incompatibility**: Verify you have the required minimum versions:
   - Python 3.9+ is required
   - spimdisasm 1.33.0+ is required

3. **Command Not Found**: If the `splat` command is not found:
   - Check if Python's script directory is in your PATH
   - Try running as a module: `python3 -m splat --version`

### Platform-Specific Notes

- **GameCube/Wii**: `splat` does not support these platforms. Use [decomp-toolkit](https://github.com/encounter/decomp-toolkit) instead as mentioned in the README.

Sources: [README.md:32-34](), [CHANGELOG.md:62-63](), [src/splat/disassembler/spimdisasm_disassembler.py:123-126]()

## Next Steps

After installing `splat`, proceed to [Getting Started](#1.2) to learn how to configure and use it for your decompilation project.

Sources: [README.md:9](), [pyproject.toml:1-54]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [README.md](README.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [split.py](split.py)

</details>



This guide will walk you through setting up your first project with splat, a binary splitting tool designed to assist with decompilation and modding projects. By the end of this guide, you'll have a basic understanding of how to configure and use splat to begin splitting a ROM or executable into manageable parts. For information about configuration options and advanced usage, see [Configuration](#3).

## Prerequisites

Before starting with splat, ensure you have:

- Python 3.6 or higher installed on your system
- A binary file (ROM/executable) that you want to split (currently supported platforms are N64, PSX, PS2, and PSP)
- Basic understanding of assembly language and the target platform

Sources: [README.md:1-9]()

## Installation

The recommended way to install splat is using pip:

```bash
python3 -m pip install -U splat64[mips]
```

The `[mips]` bracket specifies optional dependencies for MIPS platform support, which is required for N64, PSX, PS2, or PSP binaries. 

If you use a `requirements.txt` file in your repository, you can add:

```txt
splat64[mips]>=0.33.2,<1.0.0
```

Sources: [README.md:12-25]()

## Project Structure

A typical splat project has the following directory structure:

```
my_project/
├── config/
│   └── split.yaml        # Configuration file
├── build/                # Output directory for object files
├── src/                  # Output directory for C source files
├── asm/                  # Output directory for assembly files
├── assets/               # Output directory for assets
├── symbol_addrs.txt      # Optional: known symbol addresses
├── my_rom.z64            # The binary file to split
└── my_rom.ld             # Generated linker script
```

Sources: [docs/General-Workflow.md:5-27]()

## Initial Configuration

The core of any splat project is the YAML configuration file. This file tells splat how to split your binary.

### Creating a Basic Configuration

Let's create a basic configuration file (`split.yaml`):

```yaml
options:
  basename: my_rom
  platform: n64            # Change to psx, ps2, or psp as needed
  base_path: .
  compiler: gcc            # Or ido, mwcc, etc.
  build_path: build
  src_path: src
  asm_path: asm
  asset_path: assets
  symbol_addrs_path: symbol_addrs.txt
  ld_script_path: my_rom.ld

segments:
  - name: main
    type: code
    start: 0x1060          # ROM address where code starts
    vram: 0x80070C60       # Virtual memory address
    bss_size: 0x3AE70      # Size of BSS section
    subsegments:
      - [0x1060, asm]      # Initial disassembly
      # More subsegments will be added as needed
      
  - name: data
    type: data
    start: 0x2E450
    follows_vram: main
    
  - name: rodata
    type: rodata
    start: 0x3E330
    follows_vram: data
```

This is just a starting point. Your actual configuration will depend on the structure of your binary.

Sources: [docs/General-Workflow.md:7-29](), [docs/Home.md:13-15]()

### Symbol Addresses File (Optional)

If you have known symbol addresses (from debugging symbols or prior analysis), you can create a `symbol_addrs.txt` file:

```
func_80070C60 = 0x80070C60; // Example function
data_80090000 = 0x80090000; // Example data variable
```

Sources: [docs/General-Workflow.md:106-109]()

## Basic Workflow

The diagram below illustrates the basic workflow when using splat:

```mermaid
flowchart TD
    A["Binary File\n(ROM/Executable)"] --> B["YAML Configuration"]
    B --> C["split.py"]
    A --> C
    C --> D["Scan Phase"]
    D --> E["Split Phase"]
    E --> F1["Assembly Files (.s)"]
    E --> F2["C Files (.c)"]
    E --> F3["Data Files (.data.s)"]
    E --> F4["Rodata Files (.rodata.s)"]
    E --> F5["Linker Script (.ld)"]
    F1 --> G["Compilation\n& Linking"]
    F2 --> G
    F3 --> G
    F4 --> G
    F5 --> G
    G --> H["Rebuilt Binary"]
    H --> I["Compare with Original"]
    I --> |"Refine Configuration"| B
```

Sources: [docs/Home.md:16-20](), [split.py:5-15]()

## Running splat

To run splat with your configuration:

```bash
python3 -m splat.split config/split.yaml
```

Or if you installed via pip:

```bash
python -m split config/split.yaml
```

splat will process your binary in two phases:

1. **Scan Phase**: Analyzes the binary to detect functions, data, and other segments
2. **Split Phase**: Generates output files based on the analysis

Sources: [split.py:5-15](), [docs/Home.md:16-20]()

## Understanding the Output

After running splat, you'll see several output directories:

```mermaid
graph TD
    A["split.py Output"] --> B["src/"]
    A --> C["asm/"]
    A --> D["build/"]
    A --> E["my_rom.ld"]
    
    B --> B1["C files (.c)\nTemplate files with INCLUDE_ASM macros"]
    
    C --> C1["Assembly files (.s)\nDisassembled functions"]
    C --> C2["Data files (.data.s)\nBinary data as assembly directives"]
    C --> C3["Rodata files (.rodata.s)\nRead-only data as assembly directives"]
    
    E --> E1["Linker script\nUsed to rebuild the ROM"]
```

### Assembly Files

For each code segment, splat generates assembly files (`.s`) containing disassembled functions. These are placed in the `asm/` directory.

### C Files

For segments marked as `c` type, splat generates C files (`.c`) with placeholder macros like `INCLUDE_ASM` or `GLOBAL_ASM` that reference the assembly files. These are placed in the `src/` directory.

### Data and Rodata Files

splat generates `.data.s` and `.rodata.s` files for data and read-only data segments, respectively. These are placed in the `asm/` directory.

### Linker Script

splat generates a linker script (`.ld`) that defines how to link the compiled files back into a binary matching the original.

Sources: [docs/General-Workflow.md:96-124]()

## Iterative Refinement

The decompilation process with splat is iterative. After your initial split, you'll:

1. **Pair rodata with asm sections**: Match read-only data to the code that uses it
2. **Convert asm to c segments**: As you decompile functions, change segment types from `asm` to `c`
3. **Migrate data to C files**: Move data definitions into C files as arrays, structs, etc.
4. **Adjust the configuration**: Update your YAML as you make progress

```mermaid
graph LR
    A["Initial Split"] --> B["Pair rodata with asm"]
    B --> C["Convert asm to c segments"]
    C --> D["Migrate data to C files"]
    D --> E["Update Configuration"]
    E --> F["Re-run splat"]
    F --> G["Rebuild Binary"]
    G --> H["Compare with Original"]
    H --> |"Iterate"| B
```

Sources: [docs/General-Workflow.md:30-268]()

## Next Steps

After setting up your basic project with splat, you can:

- Learn about different [Segment Types](#2.2) and their purposes
- Understand how to manage [Symbols](#2.3) effectively
- Explore detailed [Configuration Options](#3.3)
- Study the [Binary Splitting Process](#2.1) in depth
- Check out [Examples](#5.2) of real projects using splat

Sources: [docs/Examples.md:1-35](), [docs/Home.md:23-25]()

---

# Page: Core Concepts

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

# Page: Binary Splitting Process

# Binary Splitting Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [split.py](split.py)
- [src/splat/scripts/split.py](src/splat/scripts/split.py)
- [src/splat/segtypes/common/bss.py](src/splat/segtypes/common/bss.py)
- [src/splat/segtypes/common/code.py](src/splat/segtypes/common/code.py)
- [src/splat/segtypes/common/group.py](src/splat/segtypes/common/group.py)
- [src/splat/segtypes/segment.py](src/splat/segtypes/segment.py)
- [src/splat/util/conf.py](src/splat/util/conf.py)

</details>



## Purpose and Scope

This document explains how splat splits binary files (such as game ROMs) into manageable segments that can be processed individually. This process is fundamental to splat's operation, transforming a monolithic binary into organized code, data, and asset segments that can be disassembled, recompiled, and modified.

For information about the specific segment types that can be defined, see [Segment Types](#2.2). For details on how symbols are managed during this process, see [Symbol Management](#2.3).

## Overview of the Binary Splitting Process

The binary splitting process involves several distinct phases:

1. Configuration loading
2. Binary file reading
3. Platform initialization
4. Segment initialization
5. Symbol initialization
6. Scanning phase (analysis)
7. Splitting phase (output generation)
8. Linker script generation

```mermaid
flowchart TD
    A["Binary File Input"] --> B["Configuration Loading"]
    B --> C["Read Binary"]
    C --> D["Initialize Platform"]
    D --> E["Initialize Segments"]
    E --> F["Initialize Symbols"]
    F --> G["Scan Phase (Analysis)"]
    G --> H["Split Phase (Output Generation)"]
    H --> I["Generate Linker Script"]
    I --> J["Output Files"]
    
    J --> K["Assembly (.s)"]
    J --> L["C Code (.c)"]
    J --> M["Data Files (.data.s)"]
    J --> N["Asset Files"]
    J --> O["Linker Script (.ld)"]
```

Sources: [src/splat/scripts/split.py:444-520](), [split.py:5-15]()

## Configuration Loading

The process begins by loading one or more YAML configuration files that define how the binary should be split. Multiple configuration files can be merged, allowing for modular configurations.

```mermaid
flowchart LR
    A["YAML Config Files"] --> B["conf.load()"]
    B --> C["Merged Configuration"]
    C --> D["Initialize Options"]
    C --> E["Initialize VRAM Classes"]
```

Sources: [src/splat/util/conf.py:51-96]()

## Binary File Reading

After loading the configuration, splat reads the target binary file. If a SHA1 hash is specified in the configuration, it will verify that the binary matches the expected hash.

```mermaid
flowchart LR
    A["Target Binary Path"] --> B["read_target_binary()"]
    B --> C["Binary Data"]
    
    D["SHA1 from Config"] --> E{"SHA1 Match?"}
    C --> E
    E -->|"Yes"| F["Proceed"]
    E -->|"No"| G["Error"]
```

Sources: [src/splat/scripts/split.py:174-185]()

## Segment Initialization

One of the most critical steps is initializing the segments based on the configuration. Segments represent different parts of the binary with specific types and purposes.

```mermaid
flowchart TD
    A["Configuration Segments"] --> B["initialize_segments()"]
    B --> C["Create Segment Instances"]
    C --> D["Determine ROM and VRAM Addresses"]
    D --> E["Build Segment Hierarchy"]
    E --> F["Initialized Segments"]
    
    G["Segment Types"] --- C
    G --> G1["code"]
    G --> G2["data"]
    G --> G3["rodata"]
    G --> G4["bss"]
    G --> G5["group"]
    G --> G6["...other types"]
```

The `initialize_segments` function processes each segment definition from the configuration, creates the appropriate segment object, and sets up the segment hierarchy.

Sources: [src/splat/scripts/split.py:31-115](), [src/splat/segtypes/segment.py:365-445]()

## Symbol Initialization

After initializing segments, splat initializes symbols from files like `symbol_addrs.txt`. These symbols are then assigned to their corresponding segments based on their addresses.

```mermaid
flowchart LR
    A["Symbol Files"] --> B["symbols.initialize()"]
    B --> C["Processed Symbols"]
    C --> D["assign_symbols_to_segments()"]
    D --> E["Segments with Assigned Symbols"]
```

Sources: [src/splat/scripts/split.py:198-209](), [src/splat/scripts/split.py:118-139]()

## Segment Class Hierarchy

The segment system in splat uses a class hierarchy to manage different types of segments:

```mermaid
classDiagram
    Segment <|-- CommonSegment
    CommonSegment <|-- CommonSegGroup
    CommonSegGroup <|-- CommonSegCode
    CommonSegment <|-- CommonSegData
    CommonSegData <|-- CommonSegRodata
    CommonSegData <|-- CommonSegBss
    
    class Segment {
        +rom_start: Optional[int]
        +rom_end: Optional[int]
        +vram_start: Optional[int]
        +type: str
        +name: str
        +scan(rom_bytes)
        +split(rom_bytes)
        +get_linker_entries()
    }
    
    class CommonSegGroup {
        +subsegments: List[Segment]
        +parse_subsegments(yaml)
        +get_next_seg_start(i, subsegment_yamls)
    }
    
    class CommonSegCode {
        +_insert_all_auto_sections(ret, base_segments, readonly_before)
        +parse_subsegments(yaml)
    }
    
    class CommonSegData {
        +disassemble_data(rom_bytes)
        +get_linker_section()
    }
    
    class CommonSegBss {
        +get_linker_section()
        +get_section_flags()
        +is_noload()
    }
```

Sources: [src/splat/segtypes/segment.py:93-879](), [src/splat/segtypes/common/group.py:9-189](), [src/splat/segtypes/common/code.py:15-287](), [src/splat/segtypes/common/bss.py:12-97]()

## Scan Phase

In the scan phase, splat analyzes each segment to identify symbols, functions, and other structures.

```mermaid
flowchart TD
    A["All Segments"] --> B["do_scan()"]
    B --> C["Process Each Segment"]
    C --> D{"Should Scan?"}
    D -->|"Yes"| E["Check Cache"]
    E -->|"Cache Miss"| F["segment.scan()"]
    D -->|"No"| G["Skip"]
    E -->|"Cache Hit"| G
    F --> H["Update Statistics"]
    G --> I["Next Segment"]
    
    J["rom_bytes"] --> F
```

For code segments, the scan phase involves:
1. Scanning text (code) segments first
2. Then scanning other subsegments (data, rodata, etc.)

Source: [src/splat/scripts/split.py:211-241](), [src/splat/segtypes/common/code.py:278-287]()

## Split Phase

The split phase is where splat actually processes the segments and generates output files.

```mermaid
flowchart TD
    A["All Segments"] --> B["do_split()"]
    B --> C["Process Each Segment"]
    C --> D{"Should Split?"}
    D -->|"Yes"| E["Check Cache"]
    E -->|"Cache Miss"| F["segment.split()"]
    D -->|"No"| G["Skip"]
    E -->|"Cache Hit"| G
    F --> H["Generate Output Files"]
    G --> I["Next Segment"]
    
    J["rom_bytes/segment_bytes"] --> F
```

Sources: [src/splat/scripts/split.py:244-265]()

## Caching Mechanism

To improve performance, splat uses a caching system that allows it to skip segments that haven't changed since the last run.

```mermaid
flowchart LR
    A["Segment"] --> B["cache.check_cache_hit()"]
    B -->|"Cache Hit"| C["Skip Processing"]
    B -->|"Cache Miss"| D["Process Segment"]
    D --> E["Update Cache"]
    E --> F["cache.save()"]
```

The cache is used in both the scan and split phases, and it's written back to disk at the end of the process.

Sources: [src/splat/scripts/split.py:229-231](), [src/splat/scripts/split.py:255-258](), [src/splat/scripts/split.py:516]()

## Linker Script Generation

After splitting, splat generates a linker script that can be used to rebuild the binary.

```mermaid
flowchart TD
    A["All Segments"] --> B["write_linker_script()"]
    B --> C["Process Segments"]
    C --> D{"Partial Linking?"}
    D -->|"Yes"| E["Create Segment Scripts"]
    D -->|"No"| F["Add to Main Script"]
    E --> G["Save Segment Script"]
    F --> H["Continue Processing"]
    G --> H
    H --> I["Save Main Script"]
    I --> J["Save Symbol Header"]
    I --> K["Save Dependencies"]
```

Sources: [src/splat/scripts/split.py:268-344]()

## Segment Relationships

Understanding how segments relate to each other is crucial:

```mermaid
flowchart TD
    A["Parent Segment"] --> B["Child Segment 1"]
    A --> C["Child Segment 2"]
    A --> D["Child Segment 3"]
    
    B --> E["ROM Address Range"]
    B --> F["VRAM Address Range"]
    B --> G["Segment Type"]
    B --> H["Name"]
    
    C --> I["Subsegments"]
    
    J["Group Segment"] --> K["Code Subsegment"]
    J --> L["Data Subsegment"]
    J --> M["Rodata Subsegment"]
    J --> N["BSS Subsegment"]
```

Sources: [src/splat/segtypes/common/group.py:43-123](), [src/splat/segtypes/common/code.py:148-276]()

## Sub-segment Creation Process

For group segments like code segments, the process of creating subsegments is particularly important:

```mermaid
flowchart TD
    A["YAML Subsegments"] --> B["parse_subsegments()"]
    B --> C["Process Each Subsegment"]
    C --> D["Determine Start Address"]
    D --> E["Determine End Address"]
    E --> F["Calculate VRAM Address"]
    F --> G["Create Segment Object"]
    G --> H["Add to Subsegments List"]
    H --> I["Process Next Subsegment"]
    
    J["Auto Sections"] --> K["_insert_all_auto_sections()"]
    K --> L["Add Required Section Types"]
```

The code segment's `parse_subsegments` method handles this process, determining the start and end addresses for each subsegment and creating the appropriate segment objects.

Sources: [src/splat/segtypes/common/code.py:148-276](), [src/splat/segtypes/common/code.py:91-146]()

## Common Workflow Examples

Here are some common workflows in the binary splitting process:

**Example 1: Splitting a ROM with Code and Data**

```mermaid
flowchart LR
    A["N64 ROM"] --> B["Splat with code.yaml"]
    B --> C["Code Segments (.s, .c)"]
    B --> D["Data Segments (.data.s)"]
    B --> E["Rodata Segments (.rodata.s)"]
    B --> F["Linker Script (.ld)"]
```

**Example 2: Image Extraction**

```mermaid
flowchart LR
    A["ROM with Graphics"] --> B["Splat with img.yaml"]
    B --> C["Extracted Images (.png)"]
    B --> D["Image Data (.data.s)"]
```

## Conclusion

The binary splitting process is the core functionality of splat, transforming monolithic binaries into organized, modifiable components. The process involves carefully parsing the configuration, initializing segments, scanning for symbols and structures, and generating output files and linker scripts.

---

# Page: Segment Types

# Segment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [src/splat/scripts/split.py](src/splat/scripts/split.py)
- [src/splat/segtypes/common/asmtu.py](src/splat/segtypes/common/asmtu.py)
- [src/splat/segtypes/common/bss.py](src/splat/segtypes/common/bss.py)
- [src/splat/segtypes/common/c.py](src/splat/segtypes/common/c.py)
- [src/splat/segtypes/common/code.py](src/splat/segtypes/common/code.py)
- [src/splat/segtypes/common/codesubsegment.py](src/splat/segtypes/common/codesubsegment.py)
- [src/splat/segtypes/common/data.py](src/splat/segtypes/common/data.py)
- [src/splat/segtypes/common/group.py](src/splat/segtypes/common/group.py)
- [src/splat/segtypes/common/rodata.py](src/splat/segtypes/common/rodata.py)
- [src/splat/segtypes/common/textbin.py](src/splat/segtypes/common/textbin.py)
- [src/splat/segtypes/segment.py](src/splat/segtypes/segment.py)
- [src/splat/util/conf.py](src/splat/util/conf.py)
- [src/splat/util/options.py](src/splat/util/options.py)

</details>



Segment types are a fundamental concept in splat that define how different parts of a binary file are processed during the splitting and disassembly process. Each segment type has specific behavior for handling binary data, generating output files, and contributing to the linker script generation.

This document explains the various segment types available in splat, their relationships, and how they function during the binary splitting process. For information about the binary splitting process itself, see [Binary Splitting Process](#2.1).

## Segment Type Hierarchy

Segment types in splat are organized in a class hierarchy, with each type providing specialized behavior for different kinds of binary data.

**Segment Type Class Hierarchy**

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
    
    class CommonSegGroup {
        +subsegments: List
        +parse_subsegments()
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

Sources: [src/splat/segtypes/segment.py](), [src/splat/segtypes/common/code.py](), [src/splat/segtypes/common/data.py](), [src/splat/segtypes/common/rodata.py](), [src/splat/segtypes/common/c.py](), [src/splat/segtypes/common/group.py]()

## Core Segment Types

Splat supports a variety of segment types, each designed to handle specific kinds of content found in binary files.

### Code-Related Segments

| Segment Type | Description | Output Files |
|------------|-------------|--------------|
| `asm` | Assembly code that is disassembled | `.s` files |
| `c` | C code with supporting assembly for non-matching functions | `.c` files and `.s` files for non-matching functions |
| `code` | Group segment that contains subsegments (organizational) | No direct output |
| `asmtu` | Assembly translation unit (combines multiple sections) | Single `.s` file containing multiple sections |

### Data-Related Segments

| Segment Type | Description | Output Files |
|------------|-------------|--------------|
| `data` | Data that is disassembled | `.data.s` files |
| `.data` | Data linked from a C file | No direct output |
| `rodata` | Read-only data that is disassembled | `.rodata.s` files |
| `.rodata` | Read-only data linked from a C file | No direct output |
| `bss` | Uninitialized data (zero-filled) | Usually no ROM data |
| `.bss` | Uninitialized data linked from a C file | No direct output |

### Binary and Other Segments

| Segment Type | Description | Output Files |
|------------|-------------|--------------|
| `bin` | Raw binary data | `.bin` files |
| `textbin` | Binary data included in `.text` sections | Binary and assembly files |
| `pad` | Zero-filled padding area | No output (just advances ROM position) |
| `header` | ROM header (platform-specific) | Platform-dependent output |

Sources: [docs/Segments.md](), [src/splat/segtypes/common/c.py](), [src/splat/segtypes/common/textbin.py]()

## Segment Role in Binary Splitting

Segment types play specific roles during the binary splitting process, particularly in the scan and split phases:

**Binary Splitting Flow with Segment Types**

```mermaid
flowchart TD
    ROM["ROM/Binary File"] --> Config["YAML Configuration"]
    Config --> Initialize["Initialize Segments"]
    Initialize --> Scan["Scan Phase"]
    Scan --> Split["Split Phase"]
    Split --> OutputFiles["Output Files"]
    Split --> LinkerScript["Linker Script"]
    
    subgraph "Segment Processing"
        direction LR
        Scan --> |"Code segments"| FindFunc["Find Functions"]
        Scan --> |"Data segments"| AnalyzeData["Analyze Data Types"]
        Scan --> |"C segments"| DetectMatching["Detect Matching Functions"]
        
        Split --> |"Code segments"| GenAsm["Generate Assembly"]
        Split --> |"C segments"| GenC["Generate C and Non-Matching Assembly"]
        Split --> |"Data segments"| GenDataAsm["Generate Data Assembly"]
    end
    
    FindFunc --> Symbols["Symbol Management"]
    AnalyzeData --> Symbols
    DetectMatching --> Symbols
    
    Symbols --> GenAsm
    Symbols --> GenC
    Symbols --> GenDataAsm
    
    GenAsm --> OutputFiles
    GenC --> OutputFiles
    GenDataAsm --> OutputFiles
```

Sources: [src/splat/scripts/split.py](), [src/splat/segtypes/common/code.py](), [src/splat/segtypes/common/codesubsegment.py]()

### Scan Phase

During the scan phase, segments analyze the binary data to discover information:

1. **Code segments** (`asm`, `c`) identify function boundaries, jumptables, and cross-references
2. **Data segments** (`data`, `rodata`) attempt to identify data types like integers, floats, and strings
3. **C segments** examine existing C files to determine which functions are already implemented
4. **Group segments** organize and manage their subsegments

This discovered information is stored in the form of symbols that are used in the split phase.

### Split Phase

During the split phase, segments generate their output files:

1. **Code segments** produce assembly files containing disassembled code
2. **C segments** create C files with functions and assembly files for non-matching functions
3. **Data segments** generate assembly files containing data in a readable form
4. **Binary segments** extract raw data as binary files

### Linker Script Generation

Segments also contribute to generating the linker script:

1. Each segment defines its section in the linker script
2. Segments can specify properties like alignment, fill values, and section flags
3. The linker script maintains the ordering of segments based on their VRAM addresses

## Segment Configuration

Segments are configured in the YAML configuration file. They can be defined using either list or dictionary syntax:

### List Syntax (Simple)

```yaml
- [0x1000, asm, function_file]         # [start_addr, type, name]
- [0x1500, c, main_file]
- [0x2000, data, game_data]
```

### Dictionary Syntax (Advanced)

```yaml
- name: function_file
  type: asm
  start: 0x1000
  vram: 0x80001000
  
- name: main_file
  type: c
  start: 0x1500
  vram: 0x80001500
  
- name: main_code
  type: code
  start: 0x3000
  vram: 0x80003000
  subsegments:
    - [0x3000, asm, init]
    - [0x3100, c, gameplay]
    - [0x3500, data, gameplay_data]
```

Sources: [docs/Segments.md](), [docs/Configuration.md](), [src/splat/segtypes/segment.py]()

## Common Segment Options

Segments support various configuration options:

| Option | Description |
|--------|-------------|
| `name` | Name of the segment (used for output filenames) |
| `type` | Segment type (asm, c, data, etc.) |
| `start` | ROM start address |
| `vram` | Virtual memory start address |
| `align` | Alignment requirement (in bytes) |
| `extract` | Whether to extract the segment (default: true) |
| `linker_section` | Custom linker section name |
| `str_encoding` | String encoding for data/rodata segments |
| `follows_vram` | Specifies a segment that this one follows in memory |

## Platform-Specific Segment Types

### N64-Specific Segments

| Segment Type | Description |
|--------------|-------------|
| `i4`, `i8`, etc. | Image formats of different bit depths |
| `ia4`, `ia8`, `ia16` | Image formats with alpha |
| `rgba16`, `rgba32` | RGBA image formats |
| `ci4`, `ci8` | Color-indexed image formats |
| `gfx` | N64 display lists |
| `vtx` | Vertex data |
| `mio0`, `yay0` | Compressed data formats |

### PlayStation-Specific Segments

| Segment Type | Description |
|--------------|-------------|
| `lit4` | Single-precision float arrays |
| `lit8` | Double-precision float arrays |
| `ctor` | C++ constructor tables |
| `vtables` | C++ virtual function tables |

Sources: [docs/Segments.md]()

## Segment Mapping to Binary Sections

Different segment types correspond to specific sections in the final binary:

**Segment to Binary Section Mapping**

```mermaid
flowchart TD
    subgraph "Segment Types"
        ASM["asm"]
        C["c"]
        DATA["data"]
        RODATA["rodata"]
        BSS["bss"]
    end
    
    subgraph "Linker Sections"
        TEXT[".text"]
        DATA_SECTION[".data"]
        RODATA_SECTION[".rodata"]
        BSS_SECTION[".bss"]
    end
    
    ASM --> TEXT
    C --> |"code"| TEXT
    C --> |"data"| DATA_SECTION
    C --> |"rodata"| RODATA_SECTION
    C --> |"bss"| BSS_SECTION
    DATA --> DATA_SECTION
    RODATA --> RODATA_SECTION
    BSS --> BSS_SECTION
```

Sources: [src/splat/segtypes/common/code.py](), [src/splat/segtypes/common/data.py](), [src/splat/segtypes/common/rodata.py](), [src/splat/segtypes/common/bss.py]()

## Example: Segment Processing Flow

To illustrate how segments are processed, here's the typical flow for a C segment:

1. **Initialization**: Segment is created with ROM boundaries and VRAM address
2. **Scan Phase**:
   - If a C file exists, it's scanned to find already-implemented functions
   - The binary is analyzed to identify functions, data, and references
   - Symbols are created for each identified element
3. **Split Phase**:
   - If no C file exists, a new one is created with INCLUDE_ASM macros
   - Assembly files are generated for functions not yet implemented in C
   - These assembly files are placed in the "nonmatchings" directory
4. **Linker Script**:
   - Entries are added to the linker script for the segment's sections (.text, .data, .rodata, .bss)

## Advanced Segment Interactions

Segments can interact with each other in several ways:

1. **Parent-Child Relationships**: Group segments like `code` contain subsegments
2. **Sibling Relationships**: C segments may have data, rodata, and bss siblings
3. **Auto-Generated Sections**: Code segments can automatically create data, rodata, and bss sections
4. **Section Pairing**: Rodata segments can be paired with text segments for better analysis

Sources: [src/splat/segtypes/common/code.py](), [src/splat/segtypes/common/c.py](), [src/splat/segtypes/common/rodata.py]()

## Conclusion

Segment types are the core mechanism in splat for handling different types of content in binary files. By understanding the various segment types and their behavior, you can effectively configure your splitting process to produce the desired output.

For more information about symbol management, which is closely related to segment processing, see [Symbol Management](#2.3). For detailed configuration options, see the [Configuration](#3) section.

---

# Page: Symbol Management

# Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Adding-Symbols.md](docs/Adding-Symbols.md)
- [src/splat/scripts/split.py](src/splat/scripts/split.py)
- [src/splat/segtypes/common/bss.py](src/splat/segtypes/common/bss.py)
- [src/splat/segtypes/common/code.py](src/splat/segtypes/common/code.py)
- [src/splat/segtypes/common/group.py](src/splat/segtypes/common/group.py)
- [src/splat/segtypes/segment.py](src/splat/segtypes/segment.py)
- [src/splat/util/conf.py](src/splat/util/conf.py)
- [src/splat/util/symbols.py](src/splat/util/symbols.py)

</details>



## Purpose and Scope

This page documents how splat manages symbols during the binary splitting process. Symbols are named memory addresses that represent functions, data, or other entities within a ROM. Symbol management includes loading symbol definitions, tracking references, assigning symbols to segments, and generating appropriate output files.

For information about the broader binary splitting process, see [Binary Splitting Process](#2.1). For details about segment types that reference symbols, see [Segment Types](#2.2).

## Symbol Overview

Symbols in splat represent memory addresses within a ROM or executable that have been given meaningful names. These are essential for:

1. Creating human-readable code during disassembly
2. Preserving function and variable names during the decompilation process
3. Mapping between the ROM's physical addresses and the virtual memory addresses
4. Generating linker scripts that accurately reconstruct the original binary

```mermaid
flowchart TD
    A["Symbol Definition Files"] -->|"parsed by"| B["Symbol Parser"]
    B -->|"creates"| C["Symbol Objects"]
    C -->|"assigned to"| D["Segments"]
    D -->|"used in"| E["Disassembly"]
    D -->|"outputs"| F["Linker Script"]
    D -->|"outputs"| G["Assembly/C Files"]
    
    H["ROM Scanning"] -->|"discovers"| I["Auto-detected Symbols"]
    I -->|"added to"| C
```

Sources: [src/splat/util/symbols.py:1-92](), [src/splat/scripts/split.py:118-155]()

## Symbol Data Structure

Symbols are represented by the `Symbol` class in `symbols.py`. Each symbol contains essential information about its location, type, and relationships.

### Core Symbol Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `vram_start` | int | Virtual RAM address of the symbol |
| `given_name` | str | User-specified name (if any) |
| `rom` | int | ROM address (if known) |
| `type` | str | Symbol type (func, data, jtbl, etc.) |
| `given_size` | int | Size in bytes (if specified) |
| `segment` | Segment | Parent segment containing this symbol |
| `defined` | bool | Whether this symbol is defined in the disassembly |
| `referenced` | bool | Whether this symbol is referenced by other code |

Sources: [src/splat/util/symbols.py:637-758]()

### Symbol Type System

splat supports various symbol types that determine how they are processed during disassembly:

```mermaid
graph TD
    A["Symbol Types"]
    A --> B["Code Types"]
    B --> B1["func - Function"]
    B --> B2["jtbl - Jump Table"]
    B --> B3["jtbl_label - Jump Table Label"]
    B --> B4["label - Branch Label"]
    
    A --> C["Data Types"]
    C --> C1["s8/u8 - Signed/Unsigned Byte"]
    C --> C2["s16/u16 - Signed/Unsigned Short"]
    C --> C3["s32/u32 - Signed/Unsigned Word"]
    C --> C4["s64/u64 - Signed/Unsigned Long"]
    
    A --> D["Special Types"]
    D --> D1["f32 - Float"]
    D --> D2["f64 - Double"]
    D --> D3["asciz - C String"]
    D --> D4["custom - User-defined (capital letter)"]
```

Sources: [docs/Adding-Symbols.md:30-46](), [src/splat/util/symbols.py:29-44]()

## Symbol Storage

Symbols are stored in several global data structures to facilitate quick lookup by different criteria:

```mermaid
classDiagram
    class GlobalSymbolStorage {
        +all_symbols: List[Symbol]
        +all_symbols_dict: Dict[int, List[Symbol]]
        +all_symbols_ranges: IntervalTree
        +ignored_addresses: Set[int]
        +to_mark_as_defined: Set[str]
        +spim_context: spimdisasm.Context
    }
    
    class Symbol {
        +vram_start: int
        +given_name: str
        +rom: int
        +type: str
        +segment: Segment
        +defined: bool
        +referenced: bool
        +size: int
        +default_name(): str
        +contains_vram(offset): bool
        +contains_rom(offset): bool
    }
    
    class Segment {
        +given_seg_symbols: Dict[int, List[Symbol]]
        +symbol_ranges_ram: IntervalTree
        +symbol_ranges_rom: IntervalTree
        +add_symbol(symbol)
        +get_symbol(addr, options)
        +create_symbol(addr, options)
    }
    
    GlobalSymbolStorage "1" -- "*" Symbol: contains
    Segment "1" -- "*" Symbol: contains
```

Sources: [src/splat/util/symbols.py:17-24](), [src/splat/segtypes/segment.py:294-298]()

## Symbol Loading Process

Symbols are loaded from text files specified in the configuration. The process follows these steps:

1. `initialize` is called during splat startup
2. All symbol address files are parsed
3. For each line in the symbol file:
   - Parse the symbol name and address
   - Process any additional attributes
   - Create a Symbol object
   - Add it to the global symbol list and relevant segment

```mermaid
sequenceDiagram
    participant Config as "YAML Config"
    participant Loader as "Symbol Loader"
    participant Parser as "Symbol Parser"
    participant Symbol as "Symbol Object"
    participant Segment as "Segment"
    participant Global as "Global Symbol Storage"
    
    Config->>Loader: symbol_addrs_paths
    Loader->>Parser: Parse each file
    loop For each line
        Parser->>Symbol: Create new Symbol
        Parser->>Symbol: Set attributes
        Symbol->>Global: Add to global list
        
        alt Has segment information
            Symbol->>Segment: Add to segment
        else No explicit segment
            Note right of Symbol: Will be assigned during scanning
        end
    end
    
    Loader->>Global: Initialize spimdisasm context
```

Sources: [src/splat/util/symbols.py:309-323](), [src/splat/util/symbols.py:76-306]()

## Symbol Definition Format

Symbols are defined in text files using a specific format:

```
symbol_name = address; // attribute1:value1 attribute2:value2
```

Example:
```
osInitialize = 0x801378C0; // type:func
```

### Key Attributes

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `type` | Specifies symbol type | `type:func` |
| `size` | Sets symbol size in bytes | `size:0x10` |
| `rom` | Specifies ROM address | `rom:0x6E75FC` |
| `segment` | Assigns to specific segment | `segment:menu_assets` |
| `defined` | Forces symbol to be defined | `defined:true` |
| `ignore` | Prevents symbolization | `ignore:true` |
| `allow_duplicated` | Allows duplicate symbols | `allow_duplicated:true` |

Sources: [docs/Adding-Symbols.md:1-212]()

## Symbol-Segment Relationship

Symbols have a bidirectional relationship with segments. Segments contain symbols, and symbols reference their parent segment.

```mermaid
flowchart TD
    subgraph "Segment Management"
        A["Segment"] -->|"contains"| B1["Symbol Dict (by vram)"]
        A -->|"contains"| B2["Symbol Ranges (RAM)"]
        A -->|"contains"| B3["Symbol Ranges (ROM)"]
        
        A -->|"provides"| C1["get_symbol()"]
        A -->|"provides"| C2["create_symbol()"]
        A -->|"provides"| C3["retrieve_symbol()"]
        A -->|"provides"| C4["add_symbol()"]
    end
    
    subgraph "Symbol Management"
        D["Symbol"] -->|"references"| E["Parent Segment"]
        D -->|"has"| F1["VRAM Address"]
        D -->|"has"| F2["ROM Address"]
        D -->|"has"| F3["Name"]
        D -->|"has"| F4["Type"]
    end
    
    C1 -->|"returns"| D
    C2 -->|"creates"| D
    C3 -->|"finds"| D
    D -->|"added via"| C4
```

Sources: [src/splat/segtypes/segment.py:522-587](), [src/splat/segtypes/segment.py:787-875]()

### Symbol Assignment

During the scanning phase, symbols are assigned to segments through the following process:

1. Segments are initialized from the configuration
2. Symbol address files are parsed
3. Symbols are tentatively assigned to segments
4. During scanning, the `assign_symbols_to_segments` function determines the final segment for each symbol
5. The segment's `add_symbol` method stores the symbol in the segment's dictionary

```mermaid
sequenceDiagram
    participant Split as "split.py"
    participant Segments as "Segments"
    participant Symbols as "Symbol System"
    participant SymbolObj as "Symbol Objects"
    
    Split->>Segments: initialize_segments()
    Split->>Symbols: initialize()
    Split->>Symbols: assign_symbols_to_segments()
    
    loop For each symbol
        Symbols->>SymbolObj: Check symbol.rom
        
        alt Has ROM address
            SymbolObj->>Segments: Find segment containing ROM address
        else No ROM address
            SymbolObj->>Segments: Find segment containing VRAM address
        end
        
        Segments->>SymbolObj: Set as symbol.segment
        SymbolObj->>Segments: segment.add_symbol(symbol)
    end
```

Sources: [src/splat/scripts/split.py:118-140](), [src/splat/segtypes/segment.py:522-532]()

## Symbol Access and Retrieval

Splat provides methods to find and access symbols in various ways:

### Symbol Lookup by Address

Symbols can be looked up by their VRAM or ROM address using the following methods:

1. `get_symbol()` - Retrieves an existing symbol or creates one
2. `retrieve_symbol()` - Finds an existing symbol without creating one
3. `create_symbol()` - Always creates a new symbol

```mermaid
flowchart TD
    A1["get_symbol()"] -->|"calls"| B["retrieve_symbol()"]
    A1 -->|"may call"| C["create_symbol()"]
    
    subgraph "Symbol Lookup Layers"
        D["Global Symbol Dict"] -->|"contains"| E1["Symbol by VRAM"]
        D -->|"contains"| E2["Symbol by ROM"]
        
        F["Segment Symbol Dict"] -->|"contains"| G1["Symbol by VRAM"]
        F -->|"contains"| G2["Symbol by ROM"]
        
        H["IntervalTree"] -->|"contains"| I1["Symbol Ranges (RAM)"]
        H -->|"contains"| I2["Symbol Ranges (ROM)"]
    end
    
    B -->|"searches"| D
    B -->|"searches"| F
    B -->|"may search"| H
```

Sources: [src/splat/segtypes/segment.py:787-851](), [src/splat/segtypes/segment.py:744-764]()

### Symbol Naming System

Symbols have both a user-given name and a default generated name:

1. User-given name from `symbol_addrs.txt`
2. Default generated name based on type and address:
   - Format controlled by `symbol_name_format` in config
   - Type-specific prefixes (func_, D_, jtbl_, etc.)

```mermaid
flowchart LR
    A["Symbol Name Request"] -->|"prioritizes"| B["given_name"]
    B -->|"if missing"| C["default_name"]
    
    C -->|"applies"| D1["Type Prefix"]
    C -->|"applies"| D2["Address Format"]
    
    D1 -->|"examples"| E1["func_"]
    D1 -->|"examples"| E2["D_"]
    D1 -->|"examples"| E3[".L"]
    D1 -->|"examples"| E4["jtbl_"]
    
    D2 -->|"using"| F1["segment.symbol_name_format"]
    D2 -->|"or global"| F2["options.symbol_name_format"]
```

Sources: [src/splat/util/symbols.py:673-758]()

## Integration with Disassembler

Symbols are passed to the disassembler (spimdisasm) which uses them during code analysis:

### Passing Symbols to spimdisasm

The process involves:
1. Initialize the disassembler context via `initialize_spim_context`
2. Add all global symbols and segment-specific symbols to the context
3. Define the global VRAM ranges and overlay segments

### Creating Symbols from Disassembly Results

During disassembly:
1. The disassembler identifies new symbols (functions, data references)
2. These are converted back to splat's Symbol objects via `create_symbol_from_spim_symbol`
3. The disassembler maintains its own symbol table, synchronized with splat's

```mermaid
sequenceDiagram
    participant Splat as "Splat Symbol System"
    participant Spim as "spimdisasm Context"
    participant Segments as "Segments"
    participant Code as "Disassembled Code"
    
    Splat->>Spim: initialize_spim_context()
    
    loop For each segment
        Segments->>Spim: Add segment symbols
    end
    
    loop For each global symbol
        Splat->>Spim: Add global symbols
    end
    
    Spim->>Code: Analyze code
    Code->>Spim: Discover new symbols
    
    loop For each new symbol
        Spim->>Splat: create_symbol_from_spim_symbol()
        Splat->>Segments: Assign to segment
    end
```

Sources: [src/splat/util/symbols.py:326-469](), [src/splat/util/symbols.py:471-524](), [src/splat/util/symbols.py:575-637]()

## Output and Usage

Symbols are used in several key outputs during the splitting process:

1. Labels in disassembled code
2. Symbol declarations in the linker script
3. C function prototypes
4. Undefined symbols lists

Symbols that are referenced but not defined in the binary are collected into:
- `undefined_funcs_auto.txt` - For function symbols
- `undefined_syms_auto.txt` - For data symbols

```mermaid
flowchart TD
    A["Symbol System"] -->|"used by"| B1["Disassembler"]
    A -->|"used by"| B2["Linker Script Generator"]
    A -->|"used by"| B3["C Code Generator"]
    
    B1 -->|"produces"| C1["Assembly Files"]
    B2 -->|"produces"| C2["Linker Script"]
    B3 -->|"produces"| C3["C Files"]
    
    A -->|"outputs"| D1["undefined_funcs_auto.txt"]
    A -->|"outputs"| D2["undefined_syms_auto.txt"]
    A -->|"outputs debug info"| D3["splat_symbols.csv"]
```

Sources: [src/splat/scripts/split.py:377-401](), [src/splat/scripts/split.py:424-441]()

## Common Symbol Operations

### Adding a Symbol

```python
# Creating a new symbol
symbol = symbols.Symbol(vram_address, rom=rom_address, type="func")
symbols.add_symbol(symbol)

# A segment adding a symbol
segment.add_symbol(symbol)
```

### Looking up a Symbol by Address

```python
# From a segment
symbol = segment.get_symbol(vram_address, in_segment=True, type="func")

# Globally
symbol = segment.get_symbol(vram_address, in_segment=False)
```

### Symbol Name Formatting

```python
# Getting a symbol's name
name = symbol.name  # Uses given_name if available, otherwise default_name

# Default name based on format string
default_name = symbol.format_name(segment.symbol_name_format)
```

Sources: [src/splat/util/symbols.py:55-66](), [src/splat/segtypes/segment.py:787-875](), [src/splat/util/symbols.py:685-747]()

## Conclusion

The symbol management system in splat is a core component that bridges between raw binary data and meaningful code representations. It provides the foundation for accurate disassembly, proper segmentation, and successful rebuilding of the original binary. By maintaining relationships between memory addresses, code structures, and human-readable names, it makes the decompilation process both possible and manageable.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [pyproject.toml](pyproject.toml)
- [src/splat/util/options.py](src/splat/util/options.py)

</details>



Configuration is a core part of splat, enabling you to specify how the binary splitting tool processes and analyzes your target binary. This document covers the configuration system, explaining the available options and how they affect splat's behavior.

For information on configuring individual segment types, see [Segment Types](2.2). For creating configuration files, see [Creating Configuration Files](3.2).

## Configuration System Overview

Splat uses YAML files to define all aspects of the splitting process, from basic project information to detailed disassembly settings. The configuration is parsed into a central `SplatOpts` object that controls the tool's behavior.

```mermaid
graph TD
    User["User"] -->|writes| YAMLConfig["YAML Configuration File"]
    YAMLConfig -->|loaded by| ConfigLoader["Configuration Loader\n(util/conf.py)"]
    ConfigLoader -->|parsed by| OptParser["Options Parser\n(util/options.py)"]
    OptParser -->|creates| SplatOpts["SplatOpts Object"]
    SplatOpts -->|configures| SplitProcess["Split Process"]
    
    SplitProcess -->|outputs| Files["Output Files\n(ASM, C, Assets)"]
    SplitProcess -->|generates| Linker["Linker Script"]
```

Sources: [src/splat/util/options.py:10-577]()

## Configuration File Structure

A splat configuration file contains two main sections:

```mermaid
graph LR
    ConfigFile["YAML Configuration"] --> Options["options:"]
    ConfigFile --> Segments["segments:"]
    ConfigFile --> VRAMClasses["vram_classes: (optional)"]
    
    Options --> ProjectSettings["Project settings"]
    Options --> Paths["File paths"]
    Options --> LinkerOptions["Linker options"]
    Options --> DisassemblyOptions["Disassembly options"]
    Options --> PlatformSpecific["Platform-specific options"]
    
    Segments --> SegmentList["List of segment definitions"]
```

Sources: [docs/Configuration.md:1-826](), [src/splat/util/options.py:346-576]()

### The `options` Section

The `options` section contains global settings that affect how splat operates, organized into several categories:

1. **Project configuration** - Basic settings like target platform and compiler
2. **Paths** - Locations for input and output files
3. **Linker script configuration** - Controls how linker scripts are generated
4. **C file options** - Settings for C file generation and analysis
5. **Disassembly options** - Controls how code is disassembled
6. **Platform-specific options** - Settings for particular platforms like N64

### The `segments` Section

The `segments` section defines how the binary should be split into different parts. Each segment has a type, start address, and other properties that control how it's processed.

### The `vram_classes` Section (Optional)

This optional section allows defining common VRAM location definitions that can be applied to multiple segments.

## Configuration Loading Process

When you run splat, it processes your configuration like this:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "splat CLI"
    participant ConfLoader as "util.conf.load()"
    participant Options as "util.options"
    participant SplitModule as "Split Module"
    
    User->>CLI: Run splat with config path
    CLI->>ConfLoader: Load YAML file
    ConfLoader->>ConfLoader: Parse YAML into dict
    ConfLoader->>Options: initialize(config)
    Options->>Options: Parse options into SplatOpts
    Options->>SplitModule: Configure with SplatOpts
    SplitModule->>User: Process binary with configuration
```

Sources: [src/splat/util/options.py:580-600]()

## Common Configuration Options

### Project Configuration

These options define the basic properties of your project:

| Option | Description | Default |
|--------|-------------|---------|
| `base_path` | Base directory for all other paths | `.` (current directory) |
| `target_path` | Path to the binary to split | (required) |
| `platform` | Target platform (`n64`, `psx`, `ps2`, `psp`) | (required) |
| `compiler` | Compiler used (`IDO`, `GCC`, etc.) | `IDO` |
| `endianness` | Binary endianness (`big`, `little`) | Based on platform |
| `section_order` | Default order of sections | `[".text", ".data", ".rodata", ".bss"]` |

Sources: [docs/Configuration.md:3-152](), [src/splat/util/options.py:394-415]()

### Path Configuration

These options control where splat looks for files and where it outputs the results:

| Option | Description | Default |
|--------|-------------|---------|
| `src_path` | Path for C source files | `src` |
| `asm_path` | Path for assembly files | `asm` |
| `asset_path` | Path for extracted assets | `assets` |
| `build_path` | Path for built files | `build` |
| `symbol_addrs_path` | Path to symbol address file(s) | `symbol_addrs.txt` |
| `cache_path` | Path for splat cache | `.splache` |

Sources: [docs/Configuration.md:157-345](), [src/splat/util/options.py:416-446]()

### Linker Script Configuration

These options control how the linker script is generated:

| Option | Description | Default |
|--------|-------------|---------|
| `ld_script_path` | Path for output linker script | `{basename}.ld` |
| `subalign` | Sub-alignment of sections (bytes) | `16` |
| `ld_bss_is_noload` | Whether BSS sections are NOLOAD | `True` |
| `ld_fill_value` | Value for FILL statements | `0` |
| `ld_align_segment_start` | Alignment for segment starts | `null` |

Sources: [docs/Configuration.md:347-581](), [src/splat/util/options.py:447-486]()

### Disassembly Configuration

These options control the disassembly process:

| Option | Description | Default |
|--------|-------------|---------|
| `find_file_boundaries` | Detect and suggest file splits | `True` |
| `migrate_rodata_to_functions` | Move rodata into functions | `True` |
| `disassemble_all` | Disassemble already matched functions | `False` |
| `symbol_name_format` | Format for symbol names | `$VRAM` |
| `asm_function_macro` | Macro for function declarations | Compiler-dependent |

Sources: [docs/Configuration.md:582-773](), [src/splat/util/options.py:493-574]()

## Configuration Object Structure

Internally, the configuration is represented by a `SplatOpts` dataclass. This diagram shows the main categories of options:

```mermaid
classDiagram
    class SplatOpts {
        +verbose: bool
        +modes: List[str]
        
        +base_path: Path
        +target_path: Path
        +platform: str
        +compiler: Compiler
        
        +src_path: Path
        +asm_path: Path
        +asset_path: Path
        
        +ld_script_path: Path
        +subalign: Optional[int]
        
        +create_c_files: bool
        +do_c_func_detection: bool
        
        +find_file_boundaries: bool
        +migrate_rodata_to_functions: bool
        
        +is_mode_active(mode: str)
    }
```

Sources: [src/splat/util/options.py:11-266]()

## Setting Up Your Configuration

### Basic Configuration Example

Here's a minimal configuration for an N64 project:

```yaml
options:
  base_path: .
  target_path: game.z64
  platform: n64
  compiler: IDO
  
  # Paths
  src_path: src
  asm_path: asm
  
  # Linker options
  ld_script_path: game.ld
  
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: boot
    type: code
    start: 0x1000
    vram: 0x80000400
    subsegments:
      - [0x1000, asm, entrypoint]
      - [0x1200, c, main]
```

### Platform-Specific Configuration

Different platforms require specific configurations:

#### N64-Specific Options

```yaml
options:
  # General N64 settings
  platform: n64
  gfx_ucode: f3dex2
  
  # Optional features
  libultra_symbols: true
  hardware_regs: true
  image_type_in_extension: true
```

Sources: [docs/Configuration.md:774-811](), [src/splat/util/options.py:544-554]()

#### PlayStation Options

```yaml
options:
  platform: psx  # or ps2, psp
  endianness: little
  # PS-specific settings will vary by platform
```

## Differences Between Configuration Modes

### Creating vs. Running Configuration

When first setting up splat, you might use the `create_config` command to generate an initial configuration:

```
python3 -m splat create_config path/to/binary
```

This generates a basic configuration you can then customize for your project. When running the main split process, splat uses this configuration to control the entire splitting process.

## Common Configuration Patterns

### Configuring for Accurate Disassembly

To get the most accurate disassembly:

```yaml
options:
  find_file_boundaries: true
  pair_rodata_to_text: true
  migrate_rodata_to_functions: true
  disasm_unknown: false
  detect_redundant_function_end: true
```

### Build System Integration

When integrating with a build system:

```yaml
options:
  create_asm_dependencies: true
  ld_dependencies: true
  elf_path: build/game.elf
```

## Configuration Best Practices

1. **Start small**: Begin with a minimal configuration and add options as needed
2. **Use consistent paths**: Keep path settings consistent to avoid confusion
3. **Platform-specific settings**: Ensure you've set the correct platform-specific options
4. **Review defaults**: Check if the default values are appropriate for your project
5. **Version control**: Keep your configuration under version control alongside your project

## Conclusion

The configuration system is the central control point for splat's behavior. By understanding and properly configuring the available options, you can customize how splat analyzes and splits your binary, leading to more effective reverse engineering projects.

For detailed information about all available configuration options, see the [Configuration Options Reference](3.3).

Sources: [docs/Configuration.md:1-826](), [src/splat/util/options.py:1-600]()

---

# Page: YAML Configuration File

# YAML Configuration File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [src/splat/util/options.py](src/splat/util/options.py)
- [test.py](test.py)
- [test/basic_app/expected/.splache](test/basic_app/expected/.splache)
- [test/basic_app/expected/basic_app.ld](test/basic_app/expected/basic_app.ld)
- [test/basic_app/splat.yaml](test/basic_app/splat.yaml)

</details>



The YAML configuration file is the heart of the splat tool, defining how binary files are split, processed, and reconstructed. This document explains the structure and options of this configuration file. For information about creating configuration files automatically, see [Creating Configuration Files](#3.2).

## Structure Overview

The YAML configuration file consists of two primary sections:
1. `options`: Contains global configuration options for the tool
2. `segments`: Defines how the binary is split into segments

```mermaid
graph TD
    Config["YAML Configuration File"] --> Options["options section"]
    Config --> Segments["segments section"]
    
    Options --> ProjectConfig["Project Configuration<br>platform, compiler, etc."]
    Options --> Paths["Path Configuration<br>src_path, asm_path, etc."]
    Options --> LinkerOpts["Linker Options<br>ld_script_path, subalign, etc."]
    Options --> CFileOpts["C File Options<br>create_c_files, etc."]
    Options --> AsmOpts["Assembly Options<br>asm_function_macro, etc."]
    
    Segments --> SegmentList["List of Segments"]
    SegmentList --> Segment1["Segment 1"]
    SegmentList --> Segment2["Segment 2"]
    SegmentList --> SegmentN["Segment N..."]
    
    Segment1 --> SegType["type: asm, c, data, etc."]
    Segment1 --> SegName["name: segment name"]
    Segment1 --> SegStart["start: ROM address"]
    Segment1 --> SegVRAM["vram: Virtual address"]
```

Sources: [docs/Configuration.md:1-773](), [src/splat/util/options.py:1-600]()

## Basic Example

Here's a basic example of a YAML configuration file:

```yaml
options:
  base_path: split
  platform: n64
  compiler: IDO
  basename: game
  target_path: baserom.z64
  asm_path: asm
  src_path: src
  
segments:
  - name: header
    type: header
    start: 0x0
  - name: boot
    type: code
    start: 0x1000
    vram: 0x80000400
    subsegments:
      - [0x1000, c, main]
      - [0x1200, data, main]
```

Sources: [test/basic_app/splat.yaml:1-44]()

## Options Section

The `options` section contains global configuration settings that control how splat processes the binary file. These options are organized into several categories.

### Project Configuration

These options define the core project settings:

| Option | Description | Default |
|--------|-------------|---------|
| `base_path` | Path that all other configured paths are relative to | `.` (current directory) |
| `target_path` | Path to target binary | Required |
| `elf_path` | Path to the final ELF target | None |
| `platform` | Target platform (`n64`, `psx`, `ps2`, `psp`) | Required |
| `compiler` | Compiler used to build the binary | `IDO` |
| `endianness` | Binary endianness (`big` or `little`) | Platform dependent |
| `section_order` | Default order of sections | `[".text", ".data", ".rodata", ".bss"]` |
| `basename` | Base name used for various outputs | Required |

Sources: [docs/Configuration.md:3-47](), [src/splat/util/options.py:18-43]()

### Path Configuration

These options define the directory structure for input and output files:

| Option | Description | Default |
|--------|-------------|---------|
| `asm_path` | Path to output split assembly files | `asm` |
| `src_path` | Path to split `.c` files | `src` |
| `asset_path` | Path to output split asset files | `assets` |
| `build_path` | Path that built files will be found | `build` |
| `symbol_addrs_path` | Path to symbol addresses file(s) | `symbol_addrs.txt` |
| `cache_path` | Path to splat cache | `.splache` |
| `data_path` | Path to the asm data directory | `asm/data` |
| `nonmatchings_path` | Path to the asm nonmatchings directory | `asm/nonmatchings` |
| `matchings_path` | Path to the asm matchings directory | `asm/matchings` |
| `extensions_path` | Path for splat extensions | `tools/splat_ext` |

```mermaid
graph TD
    RootDir["Project Root"] --> BaseDir["base_path"]
    BaseDir --> Target["target_path<br>(Binary File)"]
    BaseDir --> SymbolAddrs["symbol_addrs_path<br>(Symbol Definitions)"]
    BaseDir --> Cache["cache_path<br>(.splache)"]
    
    BaseDir --> OutputDirs["Output Directories"]
    OutputDirs --> AsmPath["asm_path<br>(Assembly Files)"]
    OutputDirs --> SrcPath["src_path<br>(C Files)"]
    OutputDirs --> AssetPath["asset_path<br>(Asset Files)"]
    OutputDirs --> BuildPath["build_path<br>(Build Artifacts)"]
    
    AsmPath --> DataPath["data_path<br>(Data Assembly)"]
    AsmPath --> NonmatchPath["nonmatchings_path<br>(Nonmatching Functions)"]
    AsmPath --> MatchPath["matchings_path<br>(Matching Functions)"]
```

Sources: [docs/Configuration.md:157-268](), [src/splat/util/options.py:45-90]()

### Linker Script Options

These options control how the linker script is generated:

| Option | Description | Default |
|--------|-------------|---------|
| `ld_script_path` | Path to output linker script | `{basename}.ld` |
| `subalign` | Sub-alignment (in bytes) of sections | `16` |
| `emit_subalign` | Whether to emit the `SUBALIGN` directive | `True` |
| `auto_link_sections` | Sections for automatic linker entry generation | `[".data", ".rodata", ".bss"]` |
| `ld_discard_section` | Whether to add wildcard discard section | `True` |
| `ld_sections_allowlist` | Sections to preserve during link time | `[]` |
| `ld_sections_denylist` | Sections to discard during link time | `[]` |
| `ld_fill_value` | Value for `FILL` statements | `0` |
| `ld_bss_is_noload` | Whether bss sections use `NOLOAD` | `True` (except PSX) |

Sources: [docs/Configuration.md:347-552](), [src/splat/util/options.py:92-145]()

### C File Options

These options affect how C files are generated and processed:

| Option | Description | Default |
|--------|-------------|---------|
| `create_c_files` | Whether to create new C files if they don't exist | `True` |
| `auto_decompile_empty_functions` | Whether to "auto-decompile" empty functions | `True` |
| `do_c_func_detection` | Whether to detect matched/unmatched functions in existing C files | `True` |
| `c_newline` | Newline character(s) to use in C files | Compiler dependent |
| `generated_c_preamble` | Code inserted at the top of new C files | `#include "common.h"` |

Sources: [docs/Configuration.md:582-599](), [src/splat/util/options.py:147-158]()

### Assembly-related Options

These options control how assembly code is generated and formatted:

| Option | Description | Default |
|--------|-------------|---------|
| `symbol_name_format` | Format for symbol names | `$VRAM` |
| `find_file_boundaries` | Whether to detect likely file boundaries | `True` |
| `pair_rodata_to_text` | Whether to detect possible rodata sections | `True` |
| `migrate_rodata_to_functions` | Whether to migrate rodata into functions | `True` |
| `asm_function_macro` | Macro for declaring functions | Compiler dependent |
| `asm_data_macro` | Macro for declaring data symbols | Compiler dependent |
| `asm_end_label` | Macro used at the end of a function | Compiler dependent |
| `disassemble_all` | Whether to disassemble already matched functions | `False` |
| `generated_s_preamble` | Code inserted at the top of new assembly files | `""` |

Sources: [docs/Configuration.md:601-750](), [src/splat/util/options.py:160-238]()

### N64-specific Options

These options are specific to N64 ROMs:

| Option | Description | Default |
|--------|-------------|---------|
| `header_encoding` | Encoding used for parsing the N64 ROM header | `ASCII` |
| `gfx_ucode` | Type of graphics microcode | `f3dex2` |
| `libultra_symbols` | Use named libultra symbols | `False` |
| `hardware_regs` | Use named hardware register symbols | `False` |
| `image_type_in_extension` | Append image type to file extension | `False` |

Sources: [docs/Configuration.md:774-811](), [src/splat/util/options.py:240-255]()

### Compiler-specific Options

| Option | Description | Default |
|--------|-------------|---------|
| `use_legacy_include_asm` | Whether to use legacy `INCLUDE_ASM` macro format | `False` |

Sources: [docs/Configuration.md:812-826](), [src/splat/util/options.py:257-262]()

## Segments Section

The `segments` section defines how the binary is split into different parts. Each segment specifies a portion of the ROM to extract and how to process it.

### Segment Definition Formats

Segments can be defined in two formats:

1. **List format** (simple): `[rom_start, type, name]`
   ```yaml
   - [0x1000, asm, boot]
   ```

2. **Dictionary format** (advanced): Allows specifying additional options
   ```yaml
   - name: boot
     type: code
     start: 0x1000
     vram: 0x80000400
   ```

```mermaid
graph TD
    Segments["segments:"] --> Format1["List Format<br>[start, type, name]"]
    Segments --> Format2["Dictionary Format<br>name: name<br>type: type<br>start: addr<br>vram: addr"]
    
    Format2 --> CodeSeg["Code Segment<br>type: code"]
    CodeSeg --> Subsegments["subsegments:"]
    Subsegments --> Sub1["Subsegment 1"]
    Subsegments --> Sub2["Subsegment 2"]
    Subsegments --> SubN["Subsegment N"]
    
    Format1 --> SimpleTypes["Simple Segment Types"]
    SimpleTypes --> AsmSeg["asm: Assembly code"]
    SimpleTypes --> CSeg["c: C code"]
    SimpleTypes --> DataSeg["data: Data section"]
    SimpleTypes --> RodataSeg["rodata: Read-only data"]
```

Sources: [docs/Segments.md:1-96]()

### Common Segment Types

Splat supports many segment types, each with different processing behaviors:

| Type | Description | Extraction | Linking |
|------|-------------|------------|---------|
| `asm` | Disassembled assembly code | ✓ | ✓ |
| `hasm` | Hand-written assembly code | | ✓ |
| `bin` | Raw binary data | ✓ | ✓ |
| `code` | Group segment that contains subsegments | | ✓ |
| `c` | C code with assembly for nonmatching functions | ✓ | ✓ |
| `cpp` | C++ code (same as `c` but with .cpp extension) | ✓ | ✓ |
| `data` | Data section | ✓ | ✓ |
| `.data` | Data section linked from C file | | ✓ |
| `rodata` | Read-only data | ✓ | ✓ |
| `.rodata` | Read-only data linked from C file | | ✓ |
| `bss` | Uninitialized data | ✓ | ✓ |
| `.bss` | Uninitialized data linked from C file | | ✓ |
| `pad` | Zero-filled padding | | ✓ |

Note that segment types starting with a dot (e.g., `.data`) only handle linking and do not extract content.

Sources: [docs/Segments.md:9-310]()

### Platform-specific Segment Types

#### N64 Segment Types

| Type | Description |
|------|-------------|
| `i4`, `i8` | Intensity format images |
| `ia4`, `ia8`, `ia16` | Intensity-Alpha format images |
| `ci4`, `ci8` | Color-Indexed format images |
| `rgba16`, `rgba32` | RGBA format images |
| `gfx` | N64 display lists |
| `vtx` | Vertex data |
| `rsp` | RSP microcode |
| `ipl3` | IPL3 code |
| `mio0`, `yay0` | Compressed data |

#### PS2 Segment Types

| Type | Description |
|------|-------------|
| `lit4` | Single-precision float section |
| `lit8` | Double-precision float section |
| `ctor` | C++ constructor functions |
| `vtables` | C++ virtual tables |

Sources: [docs/Segments.md:358-483]()

### Common Segment Options

All segments can accept these additional options in dictionary format:

| Option | Description | Default |
|--------|-------------|---------|
| `linker_section_order` | Override section order for linker script | Global setting |
| `linker_section` | Override section directive | Based on type |
| `ld_fill_value` | Override fill value for segment | Global setting |
| `ld_align_segment_start` | Override segment alignment | Global setting |
| `subalign` | Sub-alignment of sections | Global setting |
| `suggestion_rodata_section_start` | Whether to suggest rodata section start | `True` |

Sources: [docs/Segments.md:487-577]()

## Configuration Processing

When splat runs, it processes the YAML configuration file as follows:

```mermaid
flowchart TD
    YAML["YAML Configuration File"] --> |"initialize()"| OptsParser["Options Parser<br>src/splat/util/options.py"]
    OptsParser --> |"creates"| SplatOpts["SplatOpts Object<br>Global Configuration State"]
    YAML --> |"parses"| SegmentList["List of Segment Objects"]
    
    SplatOpts --> Split["Split Process"]
    SegmentList --> Split
    
    Split --> |"Scan Phase"| Scan["Symbol Detection<br>Function Analysis"]
    Scan --> |"Split Phase"| Generate["Generate Files<br>Generate Linker Script"]
    
    Generate --> OutputFiles["Output Files<br>.s, .c, .bin, .ld, etc."]
```

Sources: [src/splat/util/options.py:347-577](), [test.py:101-132]()

## Tips and Best Practices

1. **Start Simple**: Begin with a basic configuration and gradually refine it as you understand your binary better.

2. **Use Dictionary Format** for complex segments: While the list format is concise, the dictionary format allows for more detailed configuration.

3. **Group Related Content**: Use `code` segments with subsegments to logically group related code and data.

4. **Check Console Output**: Splat provides useful suggestions about file boundaries and possible rodata sections.

5. **Iterate Incrementally**: Make small changes to your configuration and test frequently.

6. **Use Caching**: The `cache_path` option enables caching to speed up subsequent runs.

---

# Page: Creating Configuration Files

# Creating Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [create_config.py](create_config.py)
- [docs/Quickstart.md](docs/Quickstart.md)
- [src/splat/scripts/create_config.py](src/splat/scripts/create_config.py)
- [src/splat/util/n64/rominfo.py](src/splat/util/n64/rominfo.py)

</details>



## Purpose and Scope

This document explains how to use the `create_config` module in splat to automatically generate configuration files for binary splitting. The `create_config` tool analyzes a binary file (currently supporting Nintendo 64 ROMs and PlayStation executables) and generates a YAML configuration file that can be used with the `split` command to disassemble the binary.

For details about the structure and options of YAML configuration files, see [YAML Configuration File](#3.1). For information about using the generated configuration file with the split command, see [split Command](#4.1).

## Overview of Configuration Generation

The configuration generation process involves analyzing a binary file to determine its format, extracting metadata, and creating a baseline YAML configuration file that defines segments and other properties needed for the splat tool to split the binary.

```mermaid
flowchart TD
    A["Input Binary File"] --> B["create_config Command"]
    B --> C{"Detect Binary Type"}
    C -->|"N64 ROM (.z64/.n64)"| D["N64 ROM Analysis"]
    C -->|"PlayStation Executable"| E["PSX Executable Analysis"]
    C -->|"Unsupported"| F["Error Message"]
    
    D --> G["Extract ROM Information"]
    G --> H["Analyze Entry Point"]
    H --> I["Detect Code Boundaries"]
    I --> J["Generate N64 Config"]
    
    E --> K["Extract PSX Information"]
    K --> L["Analyze Text/Data Sections"]
    L --> M["Generate PSX Config"]
    
    J --> N["Output YAML Configuration File"]
    M --> N
```

Sources: [src/splat/scripts/create_config.py:12-31](), [create_config.py:1-10]()

## Using the create_config Command

The `create_config` command can be executed in two ways:

1. As a standalone script:
   ```bash
   python3 create_config.py path/to/rom.z64
   ```

2. As a module within splat:
   ```bash
   python3 -m splat create_config path/to/rom.z64
   ```

The command accepts a single argument, which is the path to the binary file to analyze.

Sources: [create_config.py:1-10](), [src/splat/scripts/create_config.py:278-305]()

## Configuration File Generation Process

### File Type Detection

The `create_config` module first checks the file extension and header to determine the type of binary file:

- Files with `.n64` or `.z64` extensions are treated as Nintendo 64 ROMs
- Files that begin with the bytes `PS-X EXE` are treated as PlayStation executables
- Other file types are currently unsupported

```mermaid
flowchart LR
    A["input file"] --> B{"Check file type"}
    B -->|".z64/.n64"| C["N64 ROM"]
    B -->|"PS-X EXE header"| D["PSX Executable"]
    B -->|"Other"| E["Unsupported Format"]
    
    C --> F["create_n64_config()"]
    D --> G["create_psx_config()"]
    E --> H["Error message"]
```

Sources: [src/splat/scripts/create_config.py:12-31]()

### N64 ROM Configuration

For N64 ROMs, the tool:

1. Reads the ROM header to extract metadata:
   - Game name
   - Country code
   - Compiler information
   - Entry point address
   - SHA1 hash

2. Analyzes the entry point code to determine:
   - Entry point size
   - BSS size and location
   - Code boundaries

3. Generates a configuration file with:
   - Basic project options
   - Platform-specific settings
   - Default segment definitions (header, boot, entry, main)

```mermaid
classDiagram
    class "N64Config" {
        +header section
        +options section
        +segments section
    }
    
    class "HeaderSection" {
        +name: GameName
        +sha1: Hash
    }
    
    class "OptionsSection" {
        +basename: string
        +target_path: string
        +platform: "n64"
        +compiler: IDO/GCC
        +many other settings...
    }
    
    class "SegmentsSection" {
        +header segment
        +boot segment
        +entry segment
        +main segment
    }
    
    "N64Config" --> "HeaderSection"
    "N64Config" --> "OptionsSection"
    "N64Config" --> "SegmentsSection"
```

Sources: [src/splat/scripts/create_config.py:40-181](), [src/splat/util/n64/rominfo.py:6-467]()

### PSX Executable Configuration

For PlayStation executables, the tool:

1. Extracts executable metadata:
   - SHA1 hash
   - Initial GP value
   - Text and data sections

2. Generates a configuration file with:
   - Basic project options with PlayStation-specific settings
   - Default segment definitions (header, main)

Sources: [src/splat/scripts/create_config.py:184-276]()

## Generated Configuration Structure

The generated configuration file has three main sections:

1. **Header Section**: Contains basic metadata about the binary
2. **Options Section**: Contains configuration options for splat
3. **Segments Section**: Defines the segments to be split

### Example N64 Configuration

```yaml
name: Super Mario 64 (North America)
sha1: 9bef1128717f958171a4afac3ed78ee2bb4e86ce
options:
  basename: supermario64
  target_path: baserom.z64
  elf_path: build/supermario64.elf
  base_path: .
  platform: n64
  compiler: IDO
  
  # Many other options with default values...
  
  ld_script_path: supermario64.ld
  ld_dependencies: True
  
  find_file_boundaries: True
  header_encoding: ASCII
  
segments:
  - name: header
    type: header
    start: 0x0
  
  - name: boot
    type: bin
    start: 0x40
  
  - name: entry
    type: code
    start: 0x1000
    vram: 0x80246000
    subsegments:
      - [0x1000, hasm]
  
  - name: main
    type: code
    start: 0x1050
    vram: 0x80246050
    follows_vram: entry
    bss_size: 0x2CEE0
    subsegments:
      - [0x1050, asm]
      - [0xE6430, data]
      - { start: 0xF5580, type: bss, vram: 0x8033A580 }
```

Sources: [src/splat/scripts/create_config.py:47-97](), [src/splat/scripts/create_config.py:108-175](), [docs/Quickstart.md:51-132]()

### Segment Configuration Details

The segments section contains definitions for each segment in the binary. The typical N64 ROM configuration includes:

| Segment Name | Type | Description |
|--------------|------|-------------|
| header | header | The ROM header at offset 0x0 |
| boot | bin | The boot code at offset 0x40 |
| entry | code | The entry point code that initializes the system |
| main | code | The main game code and data |

Each segment can have subsegments with specific types:

| Subsegment Type | Description |
|-----------------|-------------|
| hasm | Handwritten assembly (for boot code) |
| asm | General assembly code |
| data | Data segment |
| rodata | Read-only data segment |
| bss | Uninitialized data segment |

Sources: [src/splat/scripts/create_config.py:108-175]()

## Customizing the Generated Configuration

The generated configuration is a starting point and typically requires customization:

1. **Uncomment and modify options**: Many options are commented out with default values
2. **Refine segments**: Adjust segment boundaries based on knowledge of the binary
3. **Add file splits**: Use splat's suggested file splits to break the code into logical files
4. **Add symbols**: Create a symbol_addrs.txt file with known function and data addresses

When running the `split` command with this configuration, splat will provide suggestions for improving the configuration, including:

- Potential file boundaries
- Possible rodata section locations
- Jump table locations

```mermaid
flowchart TD
    A["Generated Config"] --> B["Run Initial Split"]
    B --> C["Review Split Suggestions"]
    C --> D["Update Configuration"]
    D --> E["Re-run Split"]
    E -->|"Needs Refinement"| D
    E -->|"Satisfactory"| F["Final Configuration"]
    
    G["External Knowledge"] --> D
    H["Symbol Information"] --> D
```

Sources: [docs/Quickstart.md:136-181]()

## Platform Support

Currently, the `create_config` tool supports:

1. **Nintendo 64 ROMs**:
   - Both `.z64` (big-endian) and `.n64` (byte-swapped) formats
   - Automatically detects the compiler (IDO vs GCC)
   - Analyzes the entry point to find code boundaries

2. **PlayStation Executables**:
   - Files with PS-X EXE header
   - Sets appropriate PlayStation-specific options

Support for other platforms may be added in the future.

Sources: [src/splat/scripts/create_config.py:18-30]()

## Implementation Details

The configuration generation relies on platform-specific analysis techniques:

### N64 ROM Analysis

1. ROM header parsing extracts basic metadata
2. CIC detection determines the correct memory mapping
3. Entry point analysis examines MIPS instructions to determine:
   - BSS location and size
   - Traditional vs. non-traditional entry points
   - Main function address

```mermaid
flowchart TD
    A["read_rom()"] --> B["get_info()"]
    B --> C["get_cic()"]
    B --> D["guess_header_encoding()"]
    B --> E["get_compiler_info()"]
    B --> F["N64EntrypointInfo.parse_rom_bytes()"]
    
    F --> G["Analyze Instructions"]
    G --> H["Detect BSS Address/Size"]
    G --> I["Detect Main Address"]
    G --> J["Determine Entry Type"]
    
    K["find_code_length.run()"] --> L["Detect Code Boundaries"]
    
    M["create_n64_config()"] --> N["Generate YAML File"]
```

Sources: [src/splat/scripts/create_config.py:40-181](), [src/splat/util/n64/rominfo.py:82-250]()

## Troubleshooting

Common issues when using the `create_config` tool:

1. **Unknown header encoding**: If the ROM uses an unsupported text encoding, you can specify it manually with `--header-encoding`.

2. **Non-traditional entry points**: Some games use non-standard initialization code. The tool will add a comment to the configuration when it detects this.

3. **Missing BSS size**: For some executables, the BSS size cannot be automatically determined. You'll need to fill this in manually when you know the correct value.

Sources: [src/splat/scripts/create_config.py:105-106](), [src/splat/scripts/create_config.py:249-250]()

---

# Page: Configuration Options Reference

# Configuration Options Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [split.py](split.py)
- [src/splat/util/options.py](src/splat/util/options.py)

</details>



This page provides a comprehensive reference of all configuration options available in splat. These options control various aspects of how splat processes and splits binary files, including path configuration, linker script generation, disassembly behavior, and platform-specific features. For information about creating configuration files, see [Creating Configuration Files](#3.2).

## Configuration File Structure

A splat configuration file is a YAML document containing two main sections:
- `options`: Global settings that apply to the entire project
- `segments`: Definitions of individual segments within the binary

```mermaid
graph TD
    CF["Configuration YAML"] --> OPT["options: {}"]
    CF --> SEG["segments: []"]
    
    OPT --> PROJ["Project Configuration
    - base_path
    - target_path
    - platform
    - compiler
    - etc."]
    
    OPT --> PATHS["Path Configuration
    - src_path
    - asm_path
    - asset_path
    - etc."]
    
    OPT --> LD["Linker Configuration
    - ld_script_path
    - ld_sections_allowlist
    - subalign
    - etc."]
    
    OPT --> ASM["Assembly Configuration
    - asm_function_macro
    - disassemble_all
    - etc."]
    
    OPT --> C["C File Configuration
    - create_c_files
    - generated_c_preamble
    - etc."]
    
    OPT --> PLAT["Platform Configuration
    - gfx_ucode (N64)
    - header_encoding
    - etc."]
    
    SEG --> SEG1["Segment 1
    - type
    - start
    - vram
    - etc."]
    
    SEG --> SEG2["Segment 2
    - type
    - start
    - vram
    - etc."]
    
    SEG --> SEGN["Segment N
    - ..."]
```

Sources: [docs/Configuration.md:1-18]()

## Global Options

The options defined at the top level of the configuration file apply to the entire project. They control various aspects of how splat processes the binary, from paths to disassembly behavior.

### Project Configuration

These options define basic information about the project, such as the target binary and platform.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `base_path` | string | `.` | Path that all other configured paths are relative to |
| `target_path` | string | (required) | Path to target binary |
| `elf_path` | string | (default target path) | Path to the final elf target |
| `platform` | string | (required) | Target platform: `n64`, `psx`, `ps2`, `psp` |
| `compiler` | string | `IDO` | Compiler used to build the binary (options: `GCC`, `SN64`, `IDO`, `KMC`, `EGCS`, `PSYQ`, `MWCCPS2`, `EEGCC`) |
| `endianness` | string | (platform-dependent) | `big` or `little` |
| `section_order` | list | `[".text", ".data", ".rodata", ".bss"]` | Default section order of the target binary |
| `generated_c_preamble` | string | `#include "common.h"` | String placed before contents of newly-generated `.c` files |
| `generated_s_preamble` | string | `""` | String placed before contents of newly-generated assembly (`.s`) files |
| `o_as_suffix` | boolean | `false` | Controls file extension of built files in linker script |
| `gp_value` | integer | (optional) | Value of `$gp` register to calculate offset to `%gp_rel` relocs |
| `check_consecutive_segment_types` | boolean | `true` | Error if there are any non-consecutive segment types |

Sources: [docs/Configuration.md:3-157](), [src/splat/util/options.py:18-43]()

### Path Configuration

These options define paths for various input and output files.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `asset_path` | string | `assets` | Path to output split asset files |
| `symbol_addrs_path` | string/list | `symbol_addrs.txt` | Path(s) to symbol addresses file(s) |
| `reloc_addrs_paths` | string/list | `reloc_addrs.txt` | Path(s) to relocation addresses file(s) |
| `build_path` | string | `build` | Path that built files will be found |
| `src_path` | string | `src` | Path to split `.c` files |
| `asm_path` | string | `asm` | Path to output split assembly files |
| `data_path` | string | `asm/data` | Path to asm data directory |
| `nonmatchings_path` | string | `asm/nonmatchings` | Path to asm nonmatchings directory |
| `matchings_path` | string | `asm/matchings` | Path used with `disassemble_all` to organize matching functions |
| `cache_path` | string | `.splache` | Path to splat cache |
| `hasm_in_src_path` | boolean | `false` | Consider `hasm` files relative to `src_path` instead of `asm_path` |
| `extensions_path` | string | `tools/splat_ext` | Path to load splat extensions from |
| `lib_path` | string | `lib` | Path to library files for `lib` segment type |
| `elf_section_list_path` | string | `elf_sections.txt` | Path to file containing elf section list |

Sources: [docs/Configuration.md:157-243](), [src/splat/util/options.py:46-91]()

### Auto-generated Files

These options control the generation of auto-detected symbols files.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `create_undefined_funcs_auto` | boolean | `true` | Generate `undefined_funcs_auto.txt` file |
| `undefined_funcs_auto_path` | string | `undefined_funcs_auto.txt` | Path to file for auto-defined functions |
| `create_undefined_syms_auto` | boolean | `true` | Generate `undefined_syms_auto.txt` file |
| `undefined_syms_auto_path` | string | `undefined_syms_auto.txt` | Path to file for auto-defined symbols |

Sources: [docs/Configuration.md:269-316](), [src/splat/util/options.py:72-82]()

### Linker Script Configuration

These options control how the linker script is generated.

```mermaid
flowchart LR
    CONFIG["Configuration Options"] --- LD_OPTS["Linker Options"]
    LD_OPTS --- LD_SCRIPT["Generated Linker Script"]
    LD_OPTS --> ALIGN["Alignment
    - subalign
    - ld_align_segment_start
    - ld_align_segment_vram_end"]
    LD_OPTS --> SECTIONS["Section Control
    - ld_sections_allowlist
    - ld_sections_denylist
    - ld_wildcard_sections
    - auto_link_sections"]
    LD_OPTS --> STYLE["Symbol Style
    - segment_symbols_style
    - ld_generate_symbol_per_data_segment"]
    LD_OPTS --> DISCARD["Discard Control
    - ld_discard_section
    - ld_bss_is_noload"]
    
    LD_SCRIPT -.- |"Used by"| COMPILER["Compiler/Linker"]
    COMPILER -.- |"Produces"| ELF["Final ELF"]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `subalign` | integer/null | `16` | Sub-alignment (in bytes) of sections |
| `emit_subalign` | boolean | `true` | Controls whether `SUBALIGN` directive is emitted in linker scripts |
| `auto_link_sections` | list | `[".data", ".rodata", ".bss"]` | Linker sections for which entries will be automatically added |
| `ld_script_path` | string | `{basename}.ld` | Path to output ld script |
| `ld_symbol_header_path` | string | (optional) | Path to output a header containing linker symbols |
| `ld_discard_section` | boolean | `true` | Add wildcard discard section to linker script |
| `ld_sections_allowlist` | list | `[]` | Sections to preserve during link time |
| `ld_sections_denylist` | list | `[]` | Sections to discard during link time |
| `ld_wildcard_sections` | boolean | `false` | Add wildcards for section linking in linker script |
| `ld_use_symbolic_vram_addresses` | boolean | `true` | Use symbolic VRAM address references in linker script |
| `ld_partial_linking` | boolean | `false` | Allow partially linking segments |
| `ld_partial_scripts_path` | string | (required if partial linking) | Path for intermediary linker scripts |
| `ld_partial_build_segments_path` | string | (required if partial linking) | Path for built partially linked segments |
| `ld_dependencies` | boolean | `false` | Generate dependency file for every linker script generated |
| `ld_legacy_generation` | boolean | `false` | Don't impose `section_order` when generating linker script |
| `segment_end_before_align` | boolean | `false` | Place segment end symbol before alignment directive |
| `segment_symbols_style` | string | `splat` | Style of auto-generated segment symbols (`splat` or `makerom`) |
| `ld_rom_start` | integer | `0` | Starting offset for ROM address symbols |
| `ld_fill_value` | integer/null | `0` | Value for `FILL` statement or `null` to disable |
| `ld_bss_is_noload` | boolean | `true` (`false` on PSX) | Put BSS sections in `NOLOAD` segments |
| `ld_align_segment_start` | integer/null | `null` | Alignment for segment starts |
| `ld_align_segment_vram_end` | boolean | `true` | Align the `*_VRAM_END` linker symbol of each segment |
| `ld_align_section_vram_end` | boolean | `true` | Align the `*_END` linker symbol of each section |
| `ld_generate_symbol_per_data_segment` | boolean | `false` | Generate linker symbol for each data file |
| `ld_bss_contains_common` | boolean | `false` | Sets default for `bss_contains_common` attribute |

Sources: [docs/Configuration.md:347-587](), [src/splat/util/options.py:93-145]()

### C File Options

These options control how C files are generated and processed.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `create_c_files` | boolean | `true` | Create new C files if they don't exist |
| `auto_decompile_empty_functions` | boolean | `true` | Auto-decompile empty functions |
| `do_c_func_detection` | boolean | `true` | Detect matched/unmatched functions in existing C files |
| `c_newline` | string | (compiler-dependent) | Newline character(s) to use in C files |

Sources: [docs/Configuration.md:583-599](), [src/splat/util/options.py:149-158]()

### Assembly-related Options

These options control how assembly is generated and formatted.

```mermaid
flowchart TD
    CONFIG["Assembly Options"] --> NAMING["Symbol Naming
    - symbol_name_format
    - symbol_name_format_no_rom"]
    
    CONFIG --> FORMAT["Format Control
    - asm_inc_header
    - asm_function_macro
    - asm_data_macro
    - asm_end_label
    - mnemonic_ljust"]
    
    CONFIG --> DETECTION["Function Detection
    - find_file_boundaries
    - pair_rodata_to_text
    - migrate_rodata_to_functions"]
    
    CONFIG --> REG["Register Options
    - mips_abi_gpr
    - mips_abi_float_regs
    - named_regs_for_c_funcs"]
    
    CONFIG --> BEHAVIOR["Disassembly Behavior
    - disassemble_all
    - disasm_unknown
    - make_full_disasm_for_code"]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `symbol_name_format` | string | `$VRAM` | Format for naming symbols |
| `symbol_name_format_no_rom` | string | `$VRAM_$SEG` | Format for symbols with no ROM address |
| `find_file_boundaries` | boolean | `true` | Detect and hint about likely file splits |
| `pair_rodata_to_text` | boolean | `true` | Detect and hint about possible rodata sections |
| `migrate_rodata_to_functions` | boolean | `true` | Attempt to automatically migrate rodata into functions |
| `asm_inc_header` | string | (compiler-dependent) | Header for asm files included from C files |
| `asm_function_macro` | string | (compiler-dependent) | Macro for function declarations in asm files |
| `asm_function_alt_macro` | string | (compiler-dependent) | Macro for alternative entry symbols in functions |
| `asm_jtbl_label_macro` | string | (compiler-dependent) | Macro for jumptable labels |
| `asm_data_macro` | string | (compiler-dependent) | Macro for data symbols |
| `asm_end_label` | string | (compiler-dependent) | Macro used at the end of a function |
| `asm_ehtable_label_macro` | string | `ehlabel` | Macro for exception handler table labels |
| `asm_emit_size_directive` | boolean | (compiler-dependent) | Toggle .size directive in disassembler |
| `mnemonic_ljust` | integer | `11` | Left alignment for mnemonics |
| `rom_address_padding` | boolean | `false` | Whether to pad ROM addresses |
| `mips_abi_gpr` | string | `o32` | ABI names for general purpose registers |
| `mips_abi_float_regs` | string | `numeric` | ABI names for floating point registers |
| `named_regs_for_c_funcs` | boolean | `true` | Use named registers for functions in C files |
| `add_set_gp_64` | boolean | `true` (`false` on PSX/PS2) | Add ".set gp=64" to asm/hasm files |
| `create_asm_dependencies` | boolean | `false` | Generate dependency files for asm references |
| `string_encoding` | string | (optional) | Global encoding for rodata strings |
| `data_string_encoding` | string | (optional) | Global encoding for data strings |
| `rodata_string_guesser_level` | integer | (optional) | Level for rodata string guesser (0 to disable) |
| `data_string_guesser_level` | integer | (optional) | Level for data string guesser (0 to disable) |
| `allow_data_addends` | boolean | `true` | Allow data symbols using addends on symbol references |
| `disasm_unknown` | boolean | `false` | Try disassembling functions with unknown instructions |
| `detect_redundant_function_end` | boolean | `true` | Detect and merge redundant function ends (IDO only) |
| `disassemble_all` | boolean | `false` | Don't skip already matched functions |
| `make_full_disasm_for_code` | boolean | `false` | Create full disassembly for code segments |
| `global_vram_start` | integer | (optional) | Override detected global VRAM start address |
| `global_vram_end` | integer | (optional) | Override detected global VRAM end address |
| `use_gp_rel_macro_nonmatching` | boolean | `true` | Use `%gp_rel` in nonmatching functions |
| `use_gp_rel_macro` | boolean | `true` | Use `%gp_rel` in asm/hasm segments |
| `suggestion_rodata_section_start` | boolean | `true` | Enable suggestions for rodata section start |

Sources: [docs/Configuration.md:601-774](), [src/splat/util/options.py:162-238]()

### N64-specific Options

These options are specific to Nintendo 64 ROM processing.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `header_encoding` | string | `ASCII` | Encoding for parsing the N64 ROM header |
| `gfx_ucode` | string | `f3dex2` | Type of graphics microcode (options: `f3d`, `f3db`, `f3dex`, `f3dexb`, `f3dex2`) |
| `libultra_symbols` | boolean | `false` | Use named libultra symbols |
| `ique_symbols` | boolean | `false` | Use named iQue symbols |
| `hardware_regs` | boolean | `false` | Use named hardware register symbols |
| `image_type_in_extension` | boolean | `false` | Append image type to output file extension |

Sources: [docs/Configuration.md:774-812](), [src/splat/util/options.py:242-255]()

### Compiler-specific Options

These options control behavior specific to certain compilers.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `use_legacy_include_asm` | boolean | `false` | Use the longer old `INCLUDE_ASM` macro format |

Sources: [docs/Configuration.md:812-826](), [src/splat/util/options.py:259-262]()

## Segment-specific Options

Each segment in the `segments` array can have its own configuration options. Some options are shared across all segment types, while others are specific to particular segment types.

```mermaid
classDiagram
    class "Segment Base Options" {
        +type: string
        +start: int
        +vram: int (optional)
        +name: string
        +subalign: int (optional)
        +linker_section: string (optional)
        +linker_section_order: string (optional)
        +ld_fill_value: int/null (optional)
        +ld_align_segment_start: int/null (optional)
        +suggestion_rodata_section_start: bool (optional)
    }
    
    "Segment Base Options" <|-- "Code Segment"
    class "Code Segment" {
        +type: "code"
        +subsegments: list
    }
    
    "Segment Base Options" <|-- "ASM Segment"
    class "ASM Segment" {
        +type: "asm" or "hasm"
    }
    
    "Segment Base Options" <|-- "C Segment"
    class "C Segment" {
        +type: "c" or "cpp"
    }
    
    "Segment Base Options" <|-- "Data Segment"
    class "Data Segment" {
        +type: "data" or "rodata"
    }
    
    "Segment Base Options" <|-- "BSS Segment"
    class "BSS Segment" {
        +type: "bss"
        +bss_size: int
    }
    
    "Segment Base Options" <|-- "Image Segment"
    class "Image Segment" {
        +type: "i4", "i8", "ia4", etc.
        +width: int
        +height: int
        +flip_x: bool (optional)
        +flip_y: bool (optional)
    }
```

### Common Segment Options

These options can be applied to any segment type:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `linker_section_order` | string | (derived from type) | Override section order for linker script |
| `linker_section` | string | (derived from type) | Override the `.section` directive in disassembly |
| `ld_fill_value` | integer/null | (global value) | Override FILL value for this segment |
| `ld_align_segment_start` | integer/null | (global value) | Alignment for segment start |
| `subalign` | integer/null | (global value) | Sub-alignment of sections |
| `suggestion_rodata_section_start` | boolean | (global value) | Enable suggestions for rodata section start |

Sources: [docs/Segments.md:487-577]()

### Segment Type-specific Options

Different segment types have their own specific options:

#### Code Segment Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `subsegments` | list | (required) | List of subsegments within this code segment |

#### Image Segment Options (N64)

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `width` | integer | (required) | Width of the image |
| `height` | integer | (required) | Height of the image |
| `flip_x` | boolean | `false` | Flip image horizontally |
| `flip_y` | boolean | `false` | Flip image vertically |
| `palettes` | list | (segment name) | For CI images, list of palettes to link |

#### BSS Segment Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `bss_size` | integer | (required) | Size of the BSS segment |

#### Compressed Segment Options (N64)

| Segment Type | Description |
|--------------|-------------|
| `mio0` | MIO0 compressed data |
| `yay0` | Yay0 compressed data |

Sources: [docs/Segments.md:93-105](), [docs/Segments.md:375-387](), [docs/Segments.md:245-252](), [docs/Segments.md:452-460]()

## Command-line Option Overrides

Some configuration options can be overridden via command-line arguments when running splat:

| CLI Argument | Description | Related Configuration Option |
|--------------|-------------|-----------------------------|
| `--verbose` | Enable verbose output | `verbose` |
| `--use-cache` | Use cached symbol detection results | Uses `cache_path` |
| `--disassemble-all` | Don't skip already matched functions | `disassemble_all` |
| `--modes` | Specify active modes | Populates `modes` list |

Sources: [split.py:5-15]()

## Configuration Processing

When splat runs, it processes the configuration file and initializes all options with their default values, then overrides them with values from the configuration file and command-line arguments.

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "CLI (split.py)"
    participant Opts as "options.py"
    participant SplitMod as "split module"
    
    U->>CLI: Run with config file and args
    CLI->>Opts: parse_args() and initialize()
    Opts->>Opts: _parse_yaml()
    Opts->>Opts: Create SplatOpts object
    Opts->>SplitMod: Pass initialized options
    SplitMod->>SplitMod: Process binary according to options
```

Sources: [src/splat/util/options.py:580-601](), [split.py:5-15]()

## Tips for Configuration

1. **Start simple**: Begin with essential options and add more as needed
2. **Use platform defaults**: The tool sets reasonable defaults for each platform
3. **Segment organization**: Use code segments to group related subsegments
4. **Override selectively**: Segment-specific options override global options only for that segment
5. **Check linker script**: After configuration, verify the generated linker script matches your expectations

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [create_config.py](create_config.py)
- [pyproject.toml](pyproject.toml)
- [split.py](split.py)

</details>



This page documents the command-line interface of splat, providing details on available commands and their usage. For information about configuration options within YAML files, see [Configuration](#3).

## Overview

The splat command-line interface provides two main commands:
1. `split` - The main command for splitting binary files into segments
2. `create_config` - A utility command for generating YAML configuration files

These commands can be invoked either through standalone scripts or through the installed package.

```mermaid
flowchart TD
    A["User"] -->|"executes"| B["splat CLI"]
    B --> C["split command"]
    B --> D["create_config command"]
    
    C -->|"requires"| E["YAML Config"]
    C -->|"requires"| F["Binary ROM/File"]
    C -->|"produces"| G["Output Files"]
    
    D -->|"analyzes"| F
    D -->|"produces"| E
    
    G -->|"includes"| H["Assembly (.s)"]
    G -->|"includes"| I["C Files (.c)"]
    G -->|"includes"| J["Assets (.png, etc)"]
    G -->|"includes"| K["Linker Script (.ld)"]
```

Sources: [split.py:1-16](), [create_config.py:1-10](), [pyproject.toml:1-54]()

## Installation and Command Execution

There are two ways to use splat's commands:

1. **As an installed package**:
   ```
   # Install the package
   python -m pip install -U splat64[mips]
   
   # Execute commands
   splat split [options]
   splat create_config [options]
   ```

2. **From source**:
   ```
   # Clone the repository
   git clone https://github.com/ethteck/splat
   cd splat
   
   # Execute commands
   ./split.py [options]
   ./create_config.py [options]
   ```

The `mips` parameter in the installation command is an architecture specifier. It installs dependencies specific to MIPS architecture support, which is required for N64, PlayStation, PS2, and PSP platforms.

Sources: [pyproject.toml:21-36]()

## Command Structure

```mermaid
classDiagram
    class "splat CLI" {
        +split()
        +create_config()
        +capy()
    }
    
    class "split command" {
        +config: Path
        +modes: List[str]
        +verbose: bool
        +use_cache: bool
        +skip_version_check: bool
        +stdout_only: bool
        +disassemble_all: bool
        +make_full_disasm_for_code: bool
    }
    
    class "create_config command" {
        +file: Path
    }
    
    "splat CLI" --> "split command"
    "splat CLI" --> "create_config command"
```

Sources: [split.py:1-16](), [create_config.py:1-10](), [CHANGELOG.md:12-19]()

## Main Commands

### split Command

The `split` command is the primary function of splat, which splits a binary file according to a YAML configuration.

#### Usage

```
splat split [options] <config_path>
```

or

```
./split.py [options] <config_path>
```

#### Arguments

| Argument | Description |
|----------|-------------|
| `config_path` | Path to the YAML configuration file that defines how to split the binary |

#### Options

| Option | Description |
|--------|-------------|
| `--modes <mode1,mode2,...>` | Comma-separated list of modes to run |
| `--verbose` | Enable verbose logging |
| `--use-cache` | Use cached data to speed up processing |
| `--skip-version-check` | Skip checking the version of dependencies |
| `--stdout-only` | Redirect progress bar output to stdout instead of stderr |
| `--disassemble-all` | Disassemble already matched functions and migrated data |
| `--make-full-disasm-for-code` | Emit a full `.s` file for each `c`/`cpp` segment besides the generated `nonmatchings` individual functions |

Sources: [split.py:1-16](), [CHANGELOG.md:12-19](), [CHANGELOG.md:23-25](), [CHANGELOG.md:558-561]()

### create_config Command

The `create_config` command analyzes a binary file and generates a basic YAML configuration that can be used as a starting point for the split command.

#### Usage

```
splat create_config <binary_path>
```

or

```
./create_config.py <binary_path>
```

#### Arguments

| Argument | Description |
|----------|-------------|
| `binary_path` | Path to the binary file to analyze |

Sources: [create_config.py:1-10](), [CHANGELOG.md:49-50](), [CHANGELOG.md:267-269]()

## Workflow Examples

### Basic Usage

1. Generate an initial configuration file:
   ```
   splat create_config game.z64
   ```

2. Edit the generated `splat.yaml` file to refine the configuration:
   - Adjust segment definitions
   - Set platform-specific options
   - Configure output paths

3. Run the split command with the configuration:
   ```
   splat split splat.yaml
   ```

### Advanced Usage

1. Use cache to speed up subsequent runs:
   ```
   splat split splat.yaml --use-cache
   ```

2. Generate full disassembly for code segments:
   ```
   splat split splat.yaml --make-full-disasm-for-code
   ```

3. Disassemble all code, including already matched functions:
   ```
   splat split splat.yaml --disassemble-all
   ```

Sources: [CHANGELOG.md:12-19](), [CHANGELOG.md:558-561]()

## Error Handling

The CLI provides error messages for common issues:

1. **Configuration errors**: Provides detailed information about YAML syntax or semantic errors
2. **Binary file issues**: Reports problems with the input ROM or binary file
3. **Segment overlaps**: Warns about overlapping segments that could cause problems
4. **Symbol errors**: Reports issues with symbol definitions or duplicates

If you encounter errors during execution, the `--verbose` flag can provide additional debugging information.

Sources: [CHANGELOG.md:40-42](), [CHANGELOG.md:131-133](), [CHANGELOG.md:221-226]()

## Integration with Build Systems

Splat can be integrated into your build system using its dependency generation features:

1. **Assembly dependencies**: When enabled with the `create_asm_dependencies` option, splat generates `.asmproc.d` files that inform the build system which assembly files a C file depends on.

2. **Linker script dependencies**: When the `ld_dependencies` option is enabled, splat generates dependency files for linker scripts.

These features allow build systems to correctly determine when to rebuild files after changes, improving build efficiency.

Sources: [CHANGELOG.md:775-779](), [CHANGELOG.md:499-500]()

## Additional Commands

### capy

A simple easter egg command that prints a capybara ASCII art:

```
splat capy
```

This command was mainly added as a fun feature and has no practical use in the splitting process.

Sources: [CHANGELOG.md:376-377]()

---

# Page: split Command

# split Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [split.py](split.py)

</details>



## Purpose and Scope

The `split` command is the primary function of splat, responsible for splitting binary files (ROM images) into segments according to a YAML configuration file. It analyzes the binary, extracts code and data segments, and generates assembly, C code, and other output files that can be used in a decompilation project. For information on creating configuration files, see [create_config Command](#4.2).

## Command Syntax and Usage

The `split` command can be executed in two ways:

1. Through the standalone script in the repository root:
```
./split.py [options] <config_path>
```

2. When installed as a Python package:
```
splat split [options] <config_path>
```

### Command-line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `config` | Path to the YAML configuration file | Required |
| `--modes` | Processing modes to run (e.g., `code`, `img`, `all`) | `all` |
| `--verbose` | Enable verbose output | `False` |
| `--use-cache` | Use cached results from previous runs | `False` |
| `--skip-version-check` | Skip checking the version of splat | `False` |
| `--stdout-only` | Redirect progress output to stdout instead of stderr | `False` |
| `--disassemble-all` | Disassemble all code, including already matched functions | `False` |

Sources: [split.py:1-15](), [CHANGELOG.md:24-30]()

## Command Flow

The `split` command follows a well-defined flow from initialization to producing final output files:

```mermaid
flowchart TD
    start["Entry Point (split.py)"] --> parseArgs["Parse Command Line Arguments"]
    parseArgs --> loadConfig["Load YAML Configuration"]
    loadConfig --> initOptions["Initialize Options"]
    initOptions --> initPlatform["Initialize Platform"]
    initPlatform --> initSegments["Initialize Segments"]
    
    initSegments --> scanPhase["Scan Phase"]
    scanPhase --> splitPhase["Split Phase"]
    splitPhase --> genLinker["Generate Linker Script"]
    genLinker --> end["End"]
    
    subgraph "Scan Phase Details"
        scanSegments["Scan All Segments"]
        detectSymbols["Detect Symbols"]
        cacheManagement["Manage Cache"]
    end
    
    subgraph "Split Phase Details"
        splitSegments["Process Each Segment"]
        generateFiles["Generate Output Files"]
    end
    
    scanPhase --> scanSegments
    scanSegments --> detectSymbols
    detectSymbols --> cacheManagement
    
    splitPhase --> splitSegments
    splitSegments --> generateFiles
```

Sources: [split.py:5-15](), [CHANGELOG.md:62-76]()

## Processing Phases

The command operates in two main phases:

### 1. Scan Phase

During the scan phase, the command:
- Analyzes the binary to identify segments
- Detects symbols and their locations
- Performs function analysis
- Processes metadata for each segment
- Manages caching for improved performance

### 2. Split Phase

In the split phase, the command:
- Processes each segment according to its type
- Disassembles code segments into assembly
- Generates C files for identified functions
- Extracts data and assets (images, sounds, etc.)
- Creates output files for each segment
- Generates a linker script

Sources: [CHANGELOG.md:575-593]()

## Input/Output Relationship

The split command processes various inputs and produces multiple output file types:

```mermaid
flowchart LR
    subgraph "Inputs"
        configFile["YAML Configuration File"]
        binaryFile["ROM/Binary File"]
        symbolAddrs["symbol_addrs.txt"]
        relocAddrs["reloc_addrs.txt (optional)"]
    end
    
    splitCommand["splat split command"]
    
    subgraph "Outputs"
        asmFiles["Assembly Files (.s)"]
        cFiles["C Code Files (.c)"]
        dataFiles["Data Files (.data.s)"]
        assetFiles["Asset Files (.png, etc.)"]
        linkerScript["Linker Script (.ld)"]
        depFiles["Dependency Files (.d)"]
        cacheFiles["Cache Files (.splat)"]
    end
    
    configFile --> splitCommand
    binaryFile --> splitCommand
    symbolAddrs --> splitCommand
    relocAddrs --> splitCommand
    
    splitCommand --> asmFiles
    splitCommand --> cFiles
    splitCommand --> dataFiles
    splitCommand --> assetFiles
    splitCommand --> linkerScript
    splitCommand --> depFiles
    splitCommand --> cacheFiles
```

Sources: [CHANGELOG.md:575-601]()

## Key Components and Their Relationships

The split command integrates several key subsystems to perform binary splitting:

```mermaid
classDiagram
    class SplitCommand {
        +main(config, modes, verbose, use_cache, skip_version_check, stdout_only, disassemble_all)
        +parse_args()
    }
    
    class Configuration {
        +load(config_path)
        +merge_configs()
    }
    
    class SegmentManager {
        +segments
        +initialize_segments()
        +scan_segments()
        +split_segments()
    }
    
    class Segment {
        +type
        +start
        +vram
        +scan()
        +split()
        +get_linker_entries()
    }
    
    class SymbolManager {
        +initialize_symbols()
        +get_symbol()
        +add_symbol()
    }
    
    class Disassembler {
        +disassemble_function()
        +disassemble_data()
    }
    
    class LinkerScriptGenerator {
        +generate_linker_script()
        +write_linker_entries()
    }
    
    SplitCommand --> Configuration : loads
    SplitCommand --> SegmentManager : manages
    SegmentManager *-- Segment : contains
    SegmentManager --> SymbolManager : uses
    Segment --> Disassembler : uses
    SegmentManager --> LinkerScriptGenerator : generates
```

Sources: [CHANGELOG.md:10-13](), [CHANGELOG.md:329-367]()

## Common Use Cases

### Basic Binary Splitting

To split a ROM according to a configuration file:

```
splat split path/to/config.yaml
```

### Accelerating Subsequent Runs

Use caching to speed up the process when re-running after small changes:

```
splat split path/to/config.yaml --use-cache
```

### Complete Disassembly

Force disassembly of all code, including previously matched functions:

```
splat split path/to/config.yaml --disassemble-all
```

Sources: [CHANGELOG.md:23-30](), [CHANGELOG.md:557-560]()

## Platform Support

The split command supports multiple platforms with platform-specific processing:

| Platform | Description |
|----------|-------------|
| N64 | Nintendo 64 ROM processing with MIPS R4300i instruction set |
| PSX | PlayStation processing with MIPS R3000 instruction set |
| PS2 | PlayStation 2 processing with MIPS R5900 instruction set |
| PSP | PlayStation Portable processing with MIPS Allegrex instruction set |

Platform-specific behavior is configured via the `platform` option in the YAML file.

Sources: [CHANGELOG.md:722-725](), [CHANGELOG.md:790-823]()

## Key Options in YAML Configuration

The YAML configuration controls how the split command processes the binary:

| Option | Description |
|--------|-------------|
| `target_path` | Path to the ROM/binary file to split |
| `base_path` | Base directory for output |
| `platform` | Target platform (n64, psx, ps2, psp) |
| `compiler` | Compiler used (IDO, GCC, EGCS, etc.) |
| `segments` | List of segments to extract |
| `section_order` | Order of sections in the binary |
| `symbol_addrs_path` | Path to symbol addresses file |
| `disassemble_all` | Whether to disassemble already matched functions |
| `use_cache` | Whether to use cache to speed up processing |

Sources: [CHANGELOG.md:10-20](), [CHANGELOG.md:854-870]()

## Versioning and Compatibility

The split command evolves with splat versions. Use `--skip-version-check` to bypass compatibility checks if needed, though this may lead to unexpected behavior with mismatched versions of dependencies.

Sources: [pyproject.toml:3-4](), [CHANGELOG.md:57-62]()

---

# Page: create_config Command

# create_config Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [create_config.py](create_config.py)
- [docs/Quickstart.md](docs/Quickstart.md)
- [src/splat/scripts/create_config.py](src/splat/scripts/create_config.py)
- [src/splat/util/n64/rominfo.py](src/splat/util/n64/rominfo.py)

</details>



## Purpose and Scope

The `create_config` command is a utility provided by splat that automatically generates a baseline YAML configuration file for N64 ROMs and PlayStation executables. This configuration file can then be used with the [split command](#4.1) to begin the binary splitting process.

The command analyzes your ROM or executable file, extracts key information such as entry points, segment boundaries, and system metadata, then generates a suitable starting configuration with appropriate platform settings.

Sources: [create_config.py:1-10](), [src/splat/scripts/create_config.py:1-10]()

## Command Usage

The `create_config` command can be invoked in two ways:

```bash
# Using the module approach
python3 -m splat create_config path/to/rom.z64

# Using the standalone script
python3 create_config.py path/to/rom.z64
```

The command accepts a single argument: the path to the ROM or executable file you want to analyze.

Sources: [create_config.py:7-9](), [src/splat/scripts/create_config.py:278-286](), [src/splat/scripts/create_config.py:299-301]()

## Workflow Integration

The following diagram illustrates how the `create_config` command fits into the overall splat workflow:

```mermaid
flowchart LR
    ROM["Binary ROM/Executable"]
    CFG["YAML Configuration"]
    SPLIT["split Command"]
    OUTPUT["Split Binary Output"]
    
    ROM -->|"create_config"| CFG
    CFG -->|"User Edits"| CFG
    CFG -->|"split"| SPLIT
    ROM -->|"Input"| SPLIT
    SPLIT --> OUTPUT
```

`create_config` is typically the first step in a new decompilation project, generating the initial configuration that can then be refined and extended as the project develops.

Sources: [docs/Quickstart.md:42-51](), [src/splat/scripts/create_config.py:12-31]()

## Internal Architecture

The command follows this processing flow:

```mermaid
flowchart TD
    START["File Input"] --> CHECK{"Check File Format"}
    CHECK -->|"N64 ROM"| N64["Process N64 ROM"]
    CHECK -->|"PSX Executable"| PSX["Process PSX Executable"]
    CHECK -->|"Unsupported"| ERROR["Error: Unsupported Format"]
    
    N64 --> ROM_INFO["Extract ROM Info\n- Name\n- Country code\n- Checksum\n- Entry point\n- Compiler"]
    ROM_INFO --> ANALYZE["Analyze Entry Point\n- Code section\n- Data section\n- BSS section"]
    ANALYZE --> GEN_N64["Generate N64 Config"]
    
    PSX --> PSX_INFO["Extract PSX Info\n- Destination VRAM\n- Initial GP\n- Text/Data offsets"]
    PSX_INFO --> GEN_PSX["Generate PSX Config"]
    
    GEN_N64 --> OUTPUT["Write YAML File"]
    GEN_PSX --> OUTPUT
```

The command determines the file type based on file extension for N64 ROMs (.z64, .n64) or by checking for the "PS-X EXE" signature in the file bytes for PlayStation executables.

Sources: [src/splat/scripts/create_config.py:12-31](), [src/splat/scripts/create_config.py:40-182](), [src/splat/scripts/create_config.py:184-275]()

## N64 ROM Processing

When processing an N64 ROM, the command:

1. Reads the ROM bytes and extracts information using `rominfo.py`
2. Determines game name, country code, compiler (IDO or KMC), and entry point
3. Analyzes the entry point code to detect code segments, data segments, and BSS sections
4. Generates segments for the header, boot, entry point, and main code
5. Creates a configuration with appropriate settings for N64 platform

```mermaid
classDiagram
    class "N64Rom" {
        +name: str
        +country_code: int
        +libultra_version: str
        +checksum: str
        +cic: CIC
        +entry_point: int
        +size: int
        +compiler: str
        +sha1: str
        +entrypoint_info: N64EntrypointInfo
        +get_country_name()
    }
    
    class "N64EntrypointInfo" {
        +entry_size: int
        +data_size: int
        +bss_start_address: int
        +bss_size: int
        +main_address: int
        +stack_top: int
        +traditional_entrypoint: bool
        +segment_size()
    }
    
    "create_config" --> "N64Rom" : creates
    "N64Rom" *-- "N64EntrypointInfo" : contains
```

Sources: [src/splat/scripts/create_config.py:40-182](), [src/splat/util/n64/rominfo.py:306-321](), [src/splat/util/n64/rominfo.py:53-81]()

## PSX Executable Processing

When processing a PlayStation executable, the command:

1. Detects the "PS-X EXE" signature in the file header
2. Extracts information about the executable's destination VRAM address, initial GP register value, and text/data sections
3. Generates a configuration with appropriate settings for the PSX platform
4. Creates segments for the header, main code (with text and data subsegments)

Sources: [src/splat/scripts/create_config.py:184-275]()

## Generated Configuration Structure

The generated YAML configuration includes:

| Section | Purpose | Contents |
|---------|---------|----------|
| Metadata | Basic identification | Game name, SHA1 hash |
| Options | Global configuration | Basename, target paths, platform, compiler |
| Segments | Binary structure | Segments with type, address, and subsegments |

Here's an overview of the key options included in the configuration:

```mermaid
graph TD
    CONFIG["YAML Configuration"]
    OPTIONS["Options Section"]
    SEGMENTS["Segments Section"]
    
    CONFIG --> OPTIONS
    CONFIG --> SEGMENTS
    
    OPTIONS --> BASENAME["basename: Project name"]
    OPTIONS --> PATHS["target_path: ROM path\nelf_path: Output ELF path\nbase_path: Project root"]
    OPTIONS --> PLATFORM["platform: n64/psx\ncompiler: IDO/PSYQ"]
    OPTIONS --> LINKER["ld_script_path: Linker script\nld_dependencies: true"]
    OPTIONS --> ANALYSIS["find_file_boundaries: true\nheader_encoding: ASCII"]
    OPTIONS --> SYMBOLS["symbol_addrs_path: Symbols file\nreloc_addrs_path: Relocation file"]
    
    SEGMENTS --> HEADER["header: ROM header data"]
    SEGMENTS --> BOOT["boot: Boot code"]
    SEGMENTS --> ENTRY["entry: Entry point code"]
    SEGMENTS --> MAIN["main: Main code and data"]
    SEGMENTS --> REMAINING["remaining: Binary data"]
```

Sources: [src/splat/scripts/create_config.py:47-97](), [src/splat/scripts/create_config.py:189-236](), [src/splat/scripts/create_config.py:108-175](), [src/splat/scripts/create_config.py:239-275]()

## N64 Configuration Example

Here's a simplified example of a generated configuration for a Super Mario 64 ROM:

```yaml
name: Super Mario 64 (North America)
sha1: 9bef1128717f958171a4afac3ed78ee2bb4e86ce
options:
  basename: supermario64
  target_path: baserom.z64
  elf_path: build/supermario64.elf
  base_path: .
  platform: n64
  compiler: IDO
  
  ld_script_path: supermario64.ld
  ld_dependencies: True
  
  find_file_boundaries: True
  header_encoding: ASCII
  
  # Additional options...
  
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: boot
    type: bin
    start: 0x40
    
  - name: entry
    type: code
    start: 0x1000
    vram: 0x80246000
    subsegments:
      - [0x1000, hasm]
      
  - name: main
    type: code
    start: 0x1050
    vram: 0x80246050
    follows_vram: entry
    bss_size: 0x2CEE0
    subsegments:
      - [0x1050, asm]
      - [0xE6430, data]
      - { start: 0xF5580, type: bss, vram: 0x8033A580 }
      
  - type: bin
    start: 0xF5580
    follows_vram: main
    
  - [0x800000]
```

Sources: [docs/Quickstart.md:52-132]()

## PSX Configuration Example

For PlayStation executables, the generated configuration has similar structure but with PSX-specific settings:

```yaml
name: mygame.exe
sha1: 123456789abcdef0123456789abcdef012345678
options:
  basename: mygame
  target_path: mygame.exe
  elf_path: build/mygame.elf
  base_path: .
  platform: psx
  compiler: PSYQ
  
  ld_script_path: mygame.ld
  ld_dependencies: True
  
  find_file_boundaries: False
  gp_value: 0x800C5CF0
  
  # Additional options...
  
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: main
    type: code
    start: 0x800
    vram: 0x80010000
    # bss_size needs to be filled in manually
    subsegments:
      - [0x800, rodata, 800]
      - [0x1000, asm, 1000]
      - [0x50000, data, 50000]
      
  - [0x100000]
```

Sources: [src/splat/scripts/create_config.py:189-275]()

## Next Steps After Configuration Generation

After generating the configuration file with `create_config`, you should:

1. Review the generated file and make necessary adjustments
2. Add any known symbols to `symbol_addrs.txt`
3. Uncomment and configure commented options as needed
4. Run the [split command](#4.1) to begin the binary splitting process
5. Iteratively refine the configuration as you learn more about the binary structure

Note that the generated configuration provides a starting point, but significant customization is typically needed for a complete decompilation project.

Sources: [docs/Quickstart.md:136-180]()

## Limitations

The `create_config` command has some limitations to be aware of:

1. It currently only supports N64 ROMs and PSX executables
2. The generated configuration includes estimates of section boundaries that may need adjustment
3. For non-traditional entry points, the analysis may be incomplete or incorrect
4. BSS section size for PSX executables must be determined manually

When working with unsupported file formats or complex ROMs, you may need to create the configuration file manually following the format shown in the examples.

Sources: [src/splat/scripts/create_config.py:30](), [src/splat/scripts/create_config.py:105-106](), [src/splat/scripts/create_config.py:249]()

---

# Page: Workflow

# Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [README.md](README.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)

</details>



This page describes the typical workflow when using splat for decompilation projects. It outlines the iterative process of configuring, splitting, and decompiling binary files to produce maintainable source code. For information about the specific phases of splat's operation, see [Scan and Split Phases](#5.1).

Sources: [docs/General-Workflow.md:1-2](), [docs/Home.md:16-20]()

## Splat Operation Overview

Splat operates in two distinct phases:

1. **Scan Phase**: Makes a first pass over the data, performing initial disassembly of code and data
2. **Split Phase**: Uses information gathered during the scan phase to write files and data to disk

After these phases complete, splat outputs a linker script that can be used to rebuild the input file.

```mermaid
flowchart TD
    subgraph "Input"
        ROM["ROM/Binary File"]
        CONFIG["YAML Configuration"]
        SYMBOLS["Symbol Addresses (Optional)"]
    end

    subgraph "Splat Process"
        SCAN["Scan Phase"]
        SPLIT["Split Phase"]
        LS["Linker Script Generation"]
    end

    subgraph "Output"
        ASM["Assembly Files (.s)"]
        C["C Files (.c)"]
        DATA["Data Files (.data.s)"]
        RODATA["Rodata Files (.rodata.s)"]
        BSS["BSS Files (.bss.s)"]
        LDSCRIPT["Linker Script (.ld)"]
        ASSETS["Asset Files (.png, etc.)"]
    end

    ROM --> SCAN
    CONFIG --> SCAN
    SYMBOLS --> SCAN
    
    SCAN --> SPLIT
    SPLIT --> LS
    
    SPLIT --> ASM
    SPLIT --> C
    SPLIT --> DATA
    SPLIT --> RODATA
    SPLIT --> BSS
    SPLIT --> ASSETS
    
    LS --> LDSCRIPT
```

Sources: [docs/Home.md:16-20]()

## General Workflow Steps

The workflow with splat typically follows an iterative process as you gradually migrate code from binary to source:

```mermaid
flowchart LR
    subgraph "Initial Setup"
        INITIAL["Create Initial Configuration"]
    end
    
    subgraph "Segment Analysis"
        PAIR["Pair Rodata with ASM Sections"]
    end
    
    subgraph "Disassembly"
        DISASM["Disassemble Text, Data, Rodata"]
    end
    
    subgraph "Decompilation"
        DECOMP_TEXT["Decompile Text (Functions)"]
        DECOMP_DATA["Decompile Data/Rodata"]
        DECOMP_BSS["Decompile BSS"]
    end
    
    INITIAL --> PAIR
    PAIR --> DISASM
    DISASM --> DECOMP_TEXT
    DECOMP_TEXT --> DECOMP_DATA
    DECOMP_DATA --> DECOMP_BSS
    
    DECOMP_BSS -->|"Iterate for next segment"| PAIR
```

Sources: [docs/General-Workflow.md:5-267]()

## 1. Initial Configuration

After installing splat and setting up your project, you'll start with an initial configuration file in YAML format. This specifies how to split your binary into code, data, rodata, and bss segments.

```yaml
- name: main
  type: code
  start: 0x1060
  vram: 0x80070C60
  follows_vram: entry
  bss_size: 0x3AE70
  subsegments:
      - [0x1060, asm]
      # ... additional `asm` sections
      - [0x25C20, asm, energy_orb_wave]
      # ... additional `asm` sections
      - [0x2E450, data]
      - [0x3E330, rodata]
      # ... additional `rodata` sections
      - { start: 0x3F1B0, type: bss, vram: 0x800E9C20 }

- [0x3F1B0, bin]
```

The initial configuration typically contains:
- Code segments broken down into `asm` subsegments
- `data` segments for initialized data
- `rodata` segments for read-only data
- `bss` segments for uninitialized data

Sources: [docs/General-Workflow.md:5-29]()

## 2. Matching Rodata to ASM Sections

Before converting `asm` sections to `c` files, it's recommended to pair `rodata` sections with their corresponding `asm` sections. Splat provides hints about which `rodata` segments are referenced by which `asm` segments:

```
Rodata segment '3EE10' may belong to the text segment 'energy_orb_wave'
    Based on the usage from the function func_0xXXXXXXXX to the symbol D_800AEA10
```

To pair these sections, add the name of the text segment to the `rodata` segment:

```yaml
- [0x3EE10, rodata, energy_orb_wave] # paired with text segment named "energy_orb_wave"
```

This process can involve troubleshooting multiple rodata segments for a single text segment or multiple text segments referring to the same rodata segment.

```mermaid
flowchart TD
    subgraph "Before Pairing"
        TEXT1["Text Segment (energy_orb_wave)"]
        RODATA1["Rodata Segment (3EE10)"]
        TEXT1 -.->|"references"| RODATA1
    end
    
    subgraph "After Pairing"
        TEXT2["Text Segment (energy_orb_wave)"]
        RODATA2["Rodata Segment (3EE10, energy_orb_wave)"]
        TEXT2 -->|"paired with"| RODATA2
    end
```

Sources: [docs/General-Workflow.md:31-92]()

## 3. Disassembly of Text, Data, and Rodata

Once segments are properly paired, you can begin the disassembly process by changing `asm` segments to `c` segments:

```yaml
- [0x25C20, c, energy_orb_wave]
# ...
- [0x3EE10, rodata, energy_orb_wave]
```

This will:
1. Disassemble the ROM at the specified address as code
2. Create individual `.s` files for each function found in `{asm_path}/nonmatchings/energy_orb_wave/<function_name>.s`
3. Generate data and rodata files at `{asm_path}/energy_orb_wave.data.s` and `{asm_path}/energy_orb_wave.rodata.s`
4. Generate a C file at `{src_path}/energy_orb_wave.c` containing macros to include the disassembled function assembly

```mermaid
flowchart TD
    subgraph "Configuration Change"
        CONFIG["Change 'asm' to 'c' in YAML"]
    end
    
    subgraph "Splat Processing"
        DISASM["Run Splat"]
    end
    
    subgraph "Output Files"
        FUNC_ASM["Function Assembly Files
        {asm_path}/nonmatchings/energy_orb_wave/*.s"]
        
        DATA_ASM["Data Assembly File
        {asm_path}/energy_orb_wave.data.s"]
        
        RODATA_ASM["Rodata Assembly File
        {asm_path}/energy_orb_wave.rodata.s"]
        
        C_FILE["C File with Assembly Macros
        {src_path}/energy_orb_wave.c"]
    end
    
    CONFIG --> DISASM
    DISASM --> FUNC_ASM
    DISASM --> DATA_ASM
    DISASM --> RODATA_ASM
    DISASM --> C_FILE
```

The generated C file includes macros to incorporate the assembly code. Different compilers require different macros:
- **GCC**: `INCLUDE_ASM` & `INCLUDE_RODATA` (for text/rodata respectively)
- **IDO**: `GLOBAL_ASM`
- **MWCC**: Requires special tools like [mwccgap](https://github.com/mkst/mwccgap)

Additionally, the disassembly process relies on assembly macros like `glabel`, `dlabel`, and `jlabel` typically defined in an `include/macro.inc` file.

Sources: [docs/General-Workflow.md:94-208]()

## 4. Decompiling Text (Functions)

The decompilation process involves an iterative back-and-forth between `.c` and `.s` files:

1. Edit the `data.s` and `rodata.s` files to add/fix symbols at the proper locations
2. Decompile functions one by one in the C file
3. Declare necessary external symbols (`extern`s) in the C file

During this process, the linker script links:
- `.text` (only) from the `.o` built from your C file
- `.data` (only) from the `.o` built from your data assembly file
- `.rodata` (only) from the `.o` built from your rodata assembly file

```mermaid
flowchart TD
    subgraph "Manual Work"
        EDIT_ASM["Edit Assembly Files
        - Add/Fix Symbols
        - Adjust Labels"]
        
        DECOMP["Decompile Functions in C File
        - Convert Assembly to C
        - Declare External Symbols"]
        
        TEST["Test Compilation
        - Fix Errors
        - Verify Binary Match"]
    end
    
    subgraph "Linking Process"
        COMPILE["Compile Source Files"]
        LINK["Link Object Files"]
    end
    
    EDIT_ASM --> DECOMP
    DECOMP --> TEST
    TEST -->|"Errors"| EDIT_ASM
    TEST -->|"Success"| NEXT["Move to Next Function"]
    
    TEST --> COMPILE
    COMPILE --> LINK
```

Sources: [docs/General-Workflow.md:214-225]()

## 5. Decompiling Data and Rodata

Once functions are decompiled, you can migrate data to the C file using raw values, arrays, or structs as appropriate. To link the data/rodata from the compiled C file (instead of from assembly), change the subsegments in your YAML from:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200, data, energy_orb_wave]     # extract data as energy_orb_wave.data.s
- [0x42300, rodata, energy_orb_wave]   # extract rodata as energy_orb_wave.rodata.s
```

to:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200, .data, energy_orb_wave]    # take .data from compiled energy_orb_wave.c
- [0x42300, .rodata, energy_orb_wave]  # take .rodata from compiled energy_orb_wave.c
```

If you've enabled `auto_link_sections` and data is fully migrated, you can simplify further:

```yaml
- [0x42100, c, energy_orb_wave]
- [0x42200]  # Splat will add appropriate linker script entries
```

Sources: [docs/General-Workflow.md:226-256]()

## 6. Decompiling BSS

BSS (Block Started by Symbol) segments contain uninitialized data and work similarly to data/rodata segments. However, since BSS is usually discarded from the final binary, it can be trickier to migrate.

The BSS segment initially creates assembly files containing `space` directives. To use the BSS section from your C file, use the `.bss` segment type in your YAML configuration.

Sources: [docs/General-Workflow.md:258-265]()

## Completion

When the process is complete:
- `.text`, `.data`, `.rodata`, and `.bss` are linked from the object file built from your C file
- The original assembly files (function .s files, data.s, and rodata.s files) can be deleted

This process is repeated for each segment in your binary until the entire file is decompiled.

```mermaid
flowchart LR
    subgraph "Initial State"
        BINARY["Binary ROM/Executable"]
    end
    
    subgraph "Intermediate State"
        C_ASM["Mix of C and Assembly"]
    end
    
    subgraph "Final State"
        C_ONLY["Pure C Implementation"]
    end
    
    BINARY -->|"Disassembly"| C_ASM
    C_ASM -->|"Decompilation"| C_ONLY
    C_ONLY -->|"Compiles to"| REBUILD["Binary that matches original"]
```

Sources: [docs/General-Workflow.md:267]()

## Segment Type Transformation During Workflow

As you progress through the workflow, segment types evolve:

```mermaid
flowchart LR
    subgraph "Initial Configuration"
        ASM["asm"]
        DATA1["data"]
        RODATA1["rodata"]
        BSS1["bss"]
    end
    
    subgraph "Disassembly Phase"
        C1["c"]
        DATA2["data"]
        RODATA2["rodata"]
        BSS2["bss"]
    end
    
    subgraph "Decompilation Phase"
        C2["c"]
        DATA3[".data"]
        RODATA3[".rodata"]
        BSS3[".bss"]
    end
    
    subgraph "Complete Decompilation"
        C3["c"]
        AUTO["auto_link_sections"]
    end
    
    ASM --> C1
    DATA1 --> DATA2
    RODATA1 --> RODATA2
    BSS1 --> BSS2
    
    C1 --> C2
    DATA2 --> DATA3
    RODATA2 --> RODATA3
    BSS2 --> BSS3
    
    C2 --> C3
    DATA3 --> AUTO
    RODATA3 --> AUTO
    BSS3 --> AUTO
```

This diagram shows how segment types transform from the initial configuration through complete decompilation, with the dot-prefixed types (`.data`, `.rodata`, `.bss`) indicating that those sections come from the compiled C file rather than from assembly.

Sources: [docs/General-Workflow.md]()

---

# Page: Scan and Split Phases

# Scan and Split Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [split.py](split.py)

</details>



## Purpose and Overview

This page explains the two fundamental phases of splat's operation: the scan phase and the split phase. These phases form the core processing pipeline through which splat analyzes and disassembles binary files. Understanding these phases is crucial for effectively using splat for decompilation projects.

For information about the overall workflow of using splat in decompilation projects, see [Workflow](#5) and [Examples](#5.2).

## The Two-Phase Process

Splat processes binary files in two distinct phases:

1. **Scan Phase**: Analyzes the binary to identify segments, detect symbols, and analyze functions
2. **Split Phase**: Generates output files based on the information collected during the scan phase

This two-phase approach allows splat to gather all necessary information about the binary before producing any output, ensuring that the generated files are coherent and complete.

```mermaid
flowchart TB
    subgraph "Input"
        binary["Binary File"]
        config["YAML Configuration"]
        symbols["Symbol Addresses"]
    end

    subgraph "Processing"
        direction TB
        scan["Scan Phase"]
        split["Split Phase"]
        
        scan --> split
    end

    subgraph "Output"
        asm["Assembly Files"]
        c["C Files"]
        data["Data Files"]
        ld["Linker Script"]
    end

    binary --> scan
    config --> scan
    symbols --> scan
    
    split --> asm
    split --> c
    split --> data
    split --> ld
```

Sources: [docs/Home.md:16-18](), [docs/General-Workflow.md:4-265]()

## Scan Phase

The scan phase performs the initial analysis of the binary file according to the configuration. During this phase, splat:

1. Reads the configuration and initializes the platform, segments, and symbols
2. Analyzes segments sequentially according to their definition in the configuration
3. Detects symbols and their types
4. Analyzes functions and their relationships to data
5. Identifies potential relationships between code and data segments

The scan phase doesn't produce any output files but builds an in-memory representation of the binary's structure.

```mermaid
flowchart TB
    subgraph "Scan Phase"
        direction TB
        initOptions["Initialize Options"]
        initPlatform["Initialize Platform"]
        initSegments["Initialize Segments"]
        initSymbols["Initialize Symbols"]
        
        scanSegments["Scan Segments"]
        detectSymbols["Detect Symbols"]
        analyzeFunc["Analyze Functions"]
        buildRelations["Build Segment Relations"]
        
        initOptions --> initPlatform
        initPlatform --> initSegments
        initSegments --> initSymbols
        initSymbols --> scanSegments
        scanSegments --> detectSymbols
        detectSymbols --> analyzeFunc
        analyzeFunc --> buildRelations
    end
    
    config["YAML Configuration"] --> initOptions
    symbolAddrs["symbol_addrs.txt"] --> initSymbols
    binary["Binary File"] --> scanSegments
    
    buildRelations --> scanResults["Scan Results"]
```

Sources: [docs/Home.md:16-18](), [docs/General-Workflow.md:31-54]()

### Key Features of the Scan Phase

#### Symbol Detection

During the scan phase, splat identifies symbols in the binary based on:
- Predefined symbols in the symbol_addrs.txt file
- Patterns recognized in the code
- References between code and data segments

This process helps identify functions, variables, and other important elements in the binary.

#### Segment Relations

One of the most important tasks during the scan phase is to identify relationships between segments, especially between code segments and data/rodata segments. This is crucial for proper pairing of related segments.

For example, splat will output messages like:
```
Rodata segment '3EE10' may belong to the text segment 'energy_orb_wave'
Based on the usage from the function func_0xXXXXXXXX to the symbol D_800AEA10
```

These relationships will be used in the split phase to correctly organize and output files.

Sources: [docs/General-Workflow.md:31-93]()

## Split Phase

The split phase takes the results of the scan phase and generates output files according to the configuration. During this phase, splat:

1. Creates the directory structure for output files
2. Generates assembly files for code segments
3. Generates data files for data segments
4. Creates C files for segments marked as C
5. Generates the linker script

```mermaid
flowchart TB
    subgraph "Split Phase"
        direction TB
        prepDirs["Prepare Directories"]
        genCode["Generate Code Files"]
        genData["Generate Data Files"]
        genC["Generate C Files"]
        genLinker["Generate Linker Script"]
        
        prepDirs --> genCode
        genCode --> genData
        genData --> genC
        genC --> genLinker
    end
    
    scanResults["Scan Results"] --> prepDirs
    config["YAML Configuration"] --> prepDirs
    
    genLinker --> outputFiles["Output Files"]
```

Sources: [docs/Home.md:16-18](), [docs/General-Workflow.md:94-268]()

### Key Features of the Split Phase

#### File Generation

The split phase generates different types of files based on segment types:
- Assembly (`.s`) files for code segments
- Data (`.data.s`) files for data segments
- Rodata (`.rodata.s`) files for read-only data segments
- C (`.c`) files for segments marked as C
- BSS (`.bss`) for uninitialized data segments
- Asset files (e.g., `.png`) for asset segments

#### Linker Script Generation

The split phase also generates a linker script that defines how the segments should be arranged in memory when rebuilding the binary. This ensures that the rebuilt binary matches the original in terms of memory layout.

Sources: [docs/General-Workflow.md:94-268]()

## Complete Workflow of Scan and Split

The following diagram shows how the scan and split phases fit into the overall workflow of splat:

```mermaid
sequenceDiagram
    participant User
    participant Config as "YAML Configuration"
    participant Binary as "Binary File"
    participant ScanPhase as "Scan Phase"
    participant SplitPhase as "Split Phase"
    participant Output as "Output Files"
    
    User ->> Config: Creates/edits
    User ->> Binary: Provides
    
    User ->> ScanPhase: Triggers splat
    
    ScanPhase ->> Config: Reads
    ScanPhase ->> Binary: Analyzes
    Note over ScanPhase: Detects symbols, functions,<br/>and segment relationships
    
    ScanPhase ->> SplitPhase: Passes scan results
    
    SplitPhase ->> Config: Reads
    Note over SplitPhase: Generates files based on<br/>scan results and configuration
    
    SplitPhase ->> Output: Produces assembly, data,<br/>C files, and linker script
    
    User ->> Output: Reviews and iteratively<br/>improves configuration
```

Sources: [docs/Home.md:16-18](), [docs/General-Workflow.md:4-268]()

## Cache Management

Both the scan and split phases include cache management mechanisms to improve performance for repeated runs. This is particularly useful during iterative development when you're making small changes to the configuration and don't want to rescan the entire binary each time.

The caching behavior can be controlled with the `--use-cache` command-line option when running splat.

```mermaid
flowchart LR
    subgraph "Cache Management"
        direction TB
        checkCache["Check Cache"]
        useCache["Use Cached Results"]
        runScan["Run Full Scan"]
        updateCache["Update Cache"]
        
        checkCache -->|"Cache valid"| useCache
        checkCache -->|"Cache invalid<br/>or missing"| runScan
        runScan --> updateCache
    end
    
    config["Configuration Change"] -->|"Invalidates cache"| checkCache
```

Sources: [split.py:7-13]()

## Code Implementation

The scan and split phases are implemented in the splat codebase as methods on segment objects. Each segment type implements its own `scan()` and `split()` methods that define how that segment type should be processed in each phase.

When splat is executed, it:
1. Parses the configuration
2. Creates segment objects based on the configuration
3. Calls the `scan()` method on each segment
4. Calls the `split()` method on each segment

This object-oriented approach allows for different segment types to be processed differently while maintaining a consistent overall workflow.

Sources: [split.py:5-15]()

## Best Practices

### Pairing Code and Data Segments

During the scan phase, splat identifies potential relationships between code and data segments. It's good practice to use these hints to properly pair segments in your configuration. For example:

```yaml
- [0x25C20, c, energy_orb_wave]      # Code segment
- [0x3EE10, rodata, energy_orb_wave] # Rodata segment paired with the code segment
```

### Iterative Refinement

Because the scan phase identifies relationships between segments, it's often useful to run splat multiple times, refining your configuration each time based on the output from the previous run. This iterative approach helps achieve better segmentation and more accurate decompilation.

### Cache Usage

Use the `--use-cache` option when making small changes to avoid rescanning the entire binary. However, when making significant changes to the configuration or when updating splat itself, you may want to run without caching to ensure a fresh analysis.

Sources: [docs/General-Workflow.md:31-93](), [split.py:11]()

## Summary

The scan and split phases form the core of splat's binary processing pipeline:

1. The **scan phase** analyzes the binary to identify segments, detect symbols, and discover relationships between code and data.
2. The **split phase** generates output files based on the results of the scan phase, including assembly files, data files, C files, and the linker script.

Understanding these phases is crucial for effectively using splat for decompilation projects, as they determine how the binary is analyzed and how the output files are structured.

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [test.py](test.py)
- [test/basic_app/expected/.splache](test/basic_app/expected/.splache)
- [test/basic_app/expected/asm/data/main.bss.s](test/basic_app/expected/asm/data/main.bss.s)
- [test/basic_app/expected/asm/data/main.data.s](test/basic_app/expected/asm/data/main.data.s)
- [test/basic_app/expected/asm/handwritten.s](test/basic_app/expected/asm/handwritten.s)
- [test/basic_app/expected/asm/nonmatchings/main/D_80000510.s](test/basic_app/expected/asm/nonmatchings/main/D_80000510.s)
- [test/basic_app/expected/asm/nonmatchings/main/func_80000400.s](test/basic_app/expected/asm/nonmatchings/main/func_80000400.s)
- [test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s](test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s)
- [test/basic_app/expected/basic_app.ld](test/basic_app/expected/basic_app.ld)
- [test/basic_app/splat.yaml](test/basic_app/splat.yaml)

</details>



This page provides concrete examples of using splat with different types of binaries. These examples demonstrate how to configure and use splat for various projects, from simple test cases to complex real-world applications. For information on the general workflow and concepts of splat, see [Binary Splitting Process](#2.1) and [Core Concepts](#2).

## Basic Example: N64 ROM Splitting

Let's examine a simple example of splitting an N64 ROM using the test case in the splat repository.

### Configuration

Here's the YAML configuration for a basic N64 ROM split:

```yaml
options:
  base_path:    split
  platform:     n64
  compiler:     KMC
  basename:     basic_app
  build_path:   build
  target_path:  ../build/basic_app.bin
  asm_path:     asm
  src_path:     src
  ld_script_path: basic_app.ld
  cache_path:     .splache
  symbol_addrs_path:    generated.symbols.txt
  undefined_funcs_auto_path: undefined_funcs_auto.txt
  undefined_syms_auto_path:  undefined_syms_auto.txt
  asset_path: assets
  disassemble_all: True

segments:
  - name: header
    type: header
    start: 0x00
  - name: dummy_ipl3
    type: code
    start: 0x40
    vram: 0xA4000040
    subsegments:
      - [0x0040, bin, dummy_ipl3]
  - name: boot
    type: code
    start: 0x1000
    vram:  0x80000400
    bss_size: 0x80
    subsegments:
      - [0x1000, c, main]
      - [0x10F0, hasm, handwritten]
      - [0x1100, data, main]
      - [0x1110, .rodata, main]
      - { start: 0x1140, type: bss, vram: 0x80000540, name: main }
  - [0x1140]
```

Sources: [test/basic_app/splat.yaml:1-43]()

### Split Process

When splat is run with this configuration, it:

1. Processes the header segment at ROM offset 0x00
2. Extracts the dummy IPL3 binary data at offset 0x40
3. Disassembles code starting at offset 0x1000 as C code for "main"
4. Preserves handwritten assembly at offset 0x10F0
5. Extracts data and rodata for "main" at their respective offsets
6. Allocates BSS space for "main"

### Output Files

The split process generates these output files:

1. Disassembled functions:
   - `asm/nonmatchings/main/func_80000400.s`
   - `asm/nonmatchings/main/func_800004A0.s`

2. Data and rodata files:
   - `asm/data/main.data.s`
   - `asm/nonmatchings/main/D_80000510.s`

3. BSS segments:
   - `asm/data/main.bss.s`

4. Preserved handwritten assembly:
   - `asm/handwritten.s`

5. A linker script:
   - `basic_app.ld`

Sources: [test/basic_app/expected/asm/nonmatchings/main/func_80000400.s:1-69](), [test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s:1-24](), [test/basic_app/expected/asm/data/main.data.s:1-14](), [test/basic_app/expected/asm/nonmatchings/main/D_80000510.s:1-7](), [test/basic_app/expected/asm/data/main.bss.s:1-7](), [test/basic_app/expected/asm/handwritten.s:1-16](), [test/basic_app/expected/basic_app.ld:1-80]()

### Visualization of the Split Process

Here's a diagram showing how the configuration maps to the output files:

```mermaid
flowchart TD
    config["YAML Configuration"]
    rom["ROM File"]
    splat["splat CLI"]
    
    config --> splat
    rom --> splat
    
    splat --> header["header (0x00-0x40)"]
    splat --> ipl3["dummy_ipl3 (0x40-0x1000)"]
    splat --> boot["boot segment (0x1000-0x1140)"]
    
    boot --> c_code["C Code (0x1000-0x10F0)"]
    boot --> hasm["Handwritten ASM (0x10F0-0x1100)"]
    boot --> data["Data (0x1100-0x1110)"]
    boot --> rodata["Rodata (0x1110-0x1140)"]
    boot --> bss["BSS (0x1140+)"]
    
    c_code --> func1["func_80000400.s"]
    c_code --> func2["func_800004A0.s"]
    data --> data_file["main.data.s"]
    rodata --> rodata_file["D_80000510.s"]
    bss --> bss_file["main.bss.s"]
    hasm --> hasm_file["handwritten.s"]
    
    splat --> ld["basic_app.ld (Linker Script)"]
```

Sources: [test/basic_app/splat.yaml:1-43]()

## Typical Workflow Example

Here's a diagram illustrating a typical workflow when using splat for decompilation projects:

```mermaid
flowchart TD
    A["Input ROM/Binary"] --> B["Initial Configuration"]
    B --> C["Run splat"]
    C --> D["Examine Output"]
    
    D --> E["Identify rodata References"]
    E --> F["Update Config to Pair rodata with Code"]
    F --> G["Run splat Again"]
    
    G --> H["Convert asm Segments to c"]
    H --> I["Decompile Functions"]
    I --> J["Migrate Data to .c File"]
    
    J --> K["Update Config to Use .data/.rodata"]
    K --> L["Run splat Again"]
    L --> M["Final C Files with Matched Data"]
    
    subgraph "Phase 1: Initial Split"
        A
        B
        C
        D
    end
    
    subgraph "Phase 2: Segment Pairing"
        E
        F
        G
    end
    
    subgraph "Phase 3: Decompilation"
        H
        I
        J
    end
    
    subgraph "Phase 4: Final Integration"
        K
        L
        M
    end
```

Sources: [docs/General-Workflow.md:1-266]()

## Platform-Specific Examples

### N64 Example

This example shows a configuration for a more complex N64 game with multiple segments:

```yaml
options:
  platform: n64
  compiler: ido7.1
  basename: game
  create_asm_dependencies: True
  migrate_rodata_to_functions: True

segments:
  - name: header
    type: header
    start: 0x0
  
  - name: boot
    type: code
    start: 0x1000
    vram: 0x80000400
    subsegments:
      - [0x1000, c, main]
      - [0x2000, data, main]
      - [0x3000, rodata, main]
      - { start: 0x4000, type: bss, vram: 0x80010000, name: main }
  
  - name: gameplay
    type: code
    start: 0x10000
    vram: 0x80020000
    subsegments:
      - [0x10000, c, player]
      - [0x15000, c, enemy]
      - [0x20000, data]
      - [0x30000, rodata]
  
  - name: assets
    type: code
    start: 0x40000
    vram: 0x80100000
    subsegments:
      - [0x40000, bin, textures]
      - [0x60000, bin, models]
```

### PlayStation Example

This example shows a configuration for a PlayStation game with overlays:

```yaml
options:
  platform: psx
  compiler: gcc2.8.1
  basename: game
  find_file_boundaries: True

segments:
  - name: header
    type: psx_header
    start: 0x0
  
  - name: main
    type: code
    start: 0x800
    vram: 0x80010000
    subsegments:
      - [0x800, c, kernel]
      - [0x2800, data, kernel]
      - [0x3800, rodata, kernel]
  
  - name: level1
    type: code
    start: 0x10000
    vram: 0x80030000
    exclusive_ram_id: level_overlay
    subsegments:
      - [0x10000, c, level1_code]
      - [0x15000, data, level1_data]
  
  - name: level2
    type: code
    start: 0x20000
    vram: 0x80030000  # Same VRAM as level1 (overlay)
    exclusive_ram_id: level_overlay
    subsegments:
      - [0x20000, c, level2_code]
      - [0x25000, data, level2_data]
```

## Mapping Between Configuration and Code Entities

This diagram shows how splat's configuration maps to actual code entities:

```mermaid
classDiagram
    class "YAML Configuration" {
        options
        segments
    }
    
    class "Segment" {
        name
        type
        start
        vram
        subsegments
    }
    
    class "Subsegment" {
        type
        name
        files
    }
    
    class "CommonSegCode" {
        scan()
        split()
        disassemble_code()
    }
    
    class "CommonSegData" {
        scan()
        split()
        disassemble_data()
    }
    
    class "CommonSegRodata" {
        scan()
        split()
        disassemble_data()
    }
    
    class "CommonSegBss" {
        scan()
        split()
    }
    
    "YAML Configuration" --> "Segment"
    "Segment" --> "Subsegment"
    "Subsegment" --|> "CommonSegCode"
    "Subsegment" --|> "CommonSegData"
    "Subsegment" --|> "CommonSegRodata"
    "Subsegment" --|> "CommonSegBss"
    
    "CommonSegCode" --> "func_80000400.s"
    "CommonSegCode" --> "func_800004A0.s"
    "CommonSegData" --> "main.data.s"
    "CommonSegRodata" --> "D_80000510.s"
    "CommonSegBss" --> "main.bss.s"
```

Sources: [test/basic_app/expected/asm/nonmatchings/main/func_80000400.s:1-69](), [test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s:1-24](), [test/basic_app/expected/asm/data/main.data.s:1-14](), [test/basic_app/expected/asm/nonmatchings/main/D_80000510.s:1-7](), [test/basic_app/expected/asm/data/main.bss.s:1-7]()

## Real-World Examples

Below is a table of real-world projects using splat, organized by platform and compiler:

| Project | Platform | Compiler |
|---------|----------|----------|
| Animal Forest | N64 | ido7.1 |
| Banjo Kazooie | N64 | ido5.3 |
| Conker's Bad Fur Day | N64 | ido5.3 |
| Dr. Mario 64 | N64 | kmc gcc2.7.2 & egcs gcc2.91.66 |
| Paper Mario | N64 | gcc2.8.1 |
| Pokemon Snap | N64 | ido7.1 |
| Yoshi's Story | N64 | ido7.1 |
| Final Fantasy 7 | PSX | psyq ≤ 4.1 (gcc2.7.2) |
| Legacy of Kain: Soul Reaver | PSX | psyq 4.3 (gcc2.8.1) |
| PaRappa the Rapper 2 | PS2 | ee-gcc2.9-991111-01 |

Sources: [docs/Examples.md:1-34]()

## Advanced Examples

### Custom Segment Handlers

For specialized data formats, you can create custom segment handlers. Here are some examples:

1. RNC (Rob Northen Compression): Used in projects like Space Station Silicon Valley
2. Vertex data: Custom handlers for game-specific 3D model formats
3. Multiple custom handlers: Paper Mario uses several custom segment types

To create a custom segment handler:

```python
from splat.segtypes.segment import Segment

class SegMyCustom(Segment):
    def __init__(self, rom_start, rom_end, type, name, vram_start, args, yaml):
        super().__init__(rom_start, rom_end, type, name, vram_start, args, yaml)
        # Initialize with custom parameters
        
    def scan(self, rom_bytes):
        # Analyze data during scan phase
        pass
        
    def split(self, rom_bytes):
        # Process and output data during split phase
        processed_data = self.process_custom_data(rom_bytes[self.rom_start:self.rom_end])
        self.write_output(processed_data)
        return True
```

Use the custom segment in your configuration:

```yaml
options:
  # Standard options
  extensions_path: tools/splat_ext

segments:
  # Other segments
  - name: custom_data
    type: mycustom
    start: 0x50000
    vram: 0x80080000
```

Sources: [docs/Advanced.md:1-7]()

### Testing Custom Segments

Splat includes a test framework to verify your custom segments work correctly:

```mermaid
flowchart LR
    config["Test Configuration"] --> splat["splat CLI"]
    splat --> output["Output Files"]
    output --> test["Test Comparison"]
    reference["Reference Files"] --> test
    test --> result{"Pass/Fail"}
```

This testing process:
1. Uses a known configuration 
2. Runs splat on test binaries
3. Compares the output with reference files
4. Reports any differences

Sources: [test.py:56-98]()

## Conclusion

These examples demonstrate splat's flexibility in handling various binary formats across different platforms. By studying these examples, you can configure splat to work with your specific binary files and decompilation needs.

The workflow generally follows these phases:
1. Initial configuration and splitting
2. Pairing related segments (like code and rodata)
3. Converting assembly to C
4. Decompiling and integrating data into C files

For more information on specific aspects of splat, refer to other sections of this documentation.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of platform support in splat, a binary splitting tool designed for retro video game platforms. It covers the currently supported platforms, configuration options, and architecture of platform-specific implementations. For detailed information on specific platform features, see [N64 Support](#6.1) and [PlayStation Support](#6.2).

## Supported Platforms

splat currently supports the following platforms:

| Platform | Description | Added in Version | Endianness |
|----------|-------------|------------------|------------|
| N64      | Nintendo 64 | Initial release  | Big        |
| PSX      | PlayStation | 0.7.10           | Little     |
| PS2      | PlayStation 2 | Multiple incremental updates | Little |
| PSP      | PlayStation Portable | 0.24.0  | Little     |

There are also references to iQue (Chinese N64 variant) support through compiler options.

Sources: [CHANGELOG.md:879-880](), [CHANGELOG.md:201-207](), [README.md:7-8]()

## Platform Architecture

The platform support in splat is implemented through a modular architecture that allows for platform-specific handling of binaries while sharing common functionality.

### Platform Implementation Diagram

```mermaid
classDiagram
    class Platform {
        +name: str
        +endianness: str
        +default_compiler: str
        +initialize_segments()
        +process_binary()
        +get_segment_classes()
    }
    
    Platform <|-- "N64Platform"
    Platform <|-- "PSXPlatform"
    Platform <|-- "PS2Platform" 
    Platform <|-- "PSPPlatform"
    
    class SegmentTypes {
        +common: dict
        +platform_specific: dict
    }
    
    Platform -- SegmentTypes : "registers segments with"
    
    class Configuration {
        +platform: str
        +compiler: str
        +endianness: str
        +platform_specific_options: dict
    }
    
    Configuration --> Platform : "initializes"
```

Sources: [CHANGELOG.md:719-723](), [CHANGELOG.md:201-207]()

### Platform Selection Process

```mermaid
sequenceDiagram
    participant "User" as User
    participant "YAML Config" as Config
    participant "Platform Factory" as Factory
    participant "Concrete Platform" as PlatformImpl
    participant "Segment Registry" as Registry
    
    User->>Config: Specifies platform: "n64"
    Config->>Factory: Create platform
    Factory->>PlatformImpl: Instantiate specific platform
    PlatformImpl->>PlatformImpl: Set default options (endianness, compiler)
    PlatformImpl->>Registry: Register platform-specific segment types
    PlatformImpl->>Config: Apply platform-specific configurations
```

Sources: [CHANGELOG.md:109-112]()

## Platform Configuration

### Basic Platform Configuration

To select a platform in your configuration YAML file, you need to specify the `platform` option:

```yaml
platform: n64  # Options: n64, psx, ps2, psp
```

Each platform has default values for other configuration options like `endianness` and `compiler`, but these can be overridden as needed.

### Platform-Specific Options

There are several options that have platform-specific effects:

| Option | Description | Platform-Specific Behavior |
|--------|-------------|----------------------------|
| `compiler` | Specifies the compiler used by the original game | Different platforms support different compilers |
| `endianness` | Byte order of the binary data (big/little) | N64 default: big, PlayStation platforms default: little |
| `add_set_gp_64` | Adds `.set gp=64` to assembly files | Defaults to `false` on psx and ps2 platforms |
| `ique_symbols` | Includes iQue-specific libultra symbols | Only applicable to N64 platform |

Sources: [CHANGELOG.md:502-503](), [CHANGELOG.md:57-62](), [CHANGELOG.md:804-805]()

### Supported Compilers by Platform

Different platforms support different compiler options:

| Platform | Supported Compilers |
|----------|---------------------|
| N64      | IDO, GCC, SN64, KMC, EGCS |
| PSX      | GCC, PSYQ |
| PS2      | GCC, MWCCPS2, EEGCC |
| PSP      | GCC |

Sources: [CHANGELOG.md:57-62](), [CHANGELOG.md:211-214]()

## Platform-Specific Segments

Each platform has unique segment types available, extending the common segment base classes:

```mermaid
graph TD
    CommonSegment["Common Segment Types"]
    N64Segs["N64-specific Segments"]
    PSXSegs["PSX-specific Segments"]
    PS2Segs["PS2-specific Segments"]
    PSPSegs["PSP-specific Segments"]
    
    CommonSegment --> Code["code"]
    CommonSegment --> Data["data"]
    CommonSegment --> Rodata["rodata"]
    CommonSegment --> Bss["bss"]
    CommonSegment --> LinkerOffset["linker_offset"]
    
    CommonSegment --> N64Segs
    CommonSegment --> PSXSegs
    CommonSegment --> PS2Segs
    CommonSegment --> PSPSegs
    
    N64Segs --> IPL3["ipl3"]
    N64Segs --> RSP["rsp"]
    N64Segs --> GFX["gfx"]
    N64Segs --> VTX["vtx"]
    N64Segs --> CI["ci4, ci8, etc."]
    N64Segs --> Palette["palette"]
    
    PS2Segs --> LIT4["lit4"]
    PS2Segs --> LIT8["lit8"]
    PS2Segs --> CTOR["ctor"]
    PS2Segs --> VTABLES["vtables"]
```

Sources: [CHANGELOG.md:234-238](), [CHANGELOG.md:724-731](), [CHANGELOG.md:817-821]()

## N64 Platform Support

The N64 platform was the first supported by splat and includes:

- Big-endian binary processing
- Support for N64-specific compression formats (Yay0, MIO0)
- Special handling for N64 graphics formats (display lists, vertices)
- N64-specific segment types for graphics and audio data

For more details, see [N64 Support](#6.1).

Sources: [README.md:7](), [CHANGELOG.md:382-385]()

## PlayStation Platform Support

Support for PlayStation family consoles was added incrementally:

- PSX (PlayStation) support was added in version 0.7.10
- PS2 support was enhanced over multiple releases
- PSP support was added in version 0.24.0

All PlayStation platforms share:
- Little-endian binary processing
- Support for PS-X EXE headers
- Platform-specific instruction set disassembly

For more details, see [PlayStation Support](#6.2).

Sources: [CHANGELOG.md:879-880](), [CHANGELOG.md:201-207](), [CHANGELOG.md:432-437]()

## Platform Extension

splat is designed to be extensible with support for adding new platforms. The platform implementation was refactored in version 0.12.0 to make this easier:

```mermaid
graph TD
    ExtendPlatform["Extend Platform Class"]
    RegisterSegments["Register Platform-Specific Segments"]
    SetDefaults["Set Platform Defaults"]
    ImplementDisasm["Implement Platform-Specific Disassembly"]
    
    ExtendPlatform --> RegisterSegments
    ExtendPlatform --> SetDefaults
    ExtendPlatform --> ImplementDisasm
    
    RegisterSegments --> CommonBase["Use Common Segment Base Classes"]
    RegisterSegments --> SpecificSeg["Implement Platform-Specific Segments"]
    
    SetDefaults --> Endianness["Set Default Endianness"]
    SetDefaults --> Compiler["Set Default Compiler"]
    SetDefaults --> Options["Set Platform-Specific Options"]
```

In version 0.11.0, the `splat.platforms` package was reorganized to use a more modular architecture, removing redundant platform-specific segment classes and making platform extension clearer.

Sources: [CHANGELOG.md:107-113](), [CHANGELOG.md:779-780]()

## Installation Requirements for Platform Support

When installing splat, you need to specify which platforms you want to support. The MIPS platforms (N64, PSX, PS2, PSP) share dependencies:

```bash
python3 -m pip install -U splat64[mips]
```

Sources: [README.md:16](), [pyproject.toml:21-28]()

## Conclusion

Platform support in splat is implemented through a modular architecture that allows for platform-specific handling of binaries while sharing common functionality. Each supported platform has its own implementation of the Platform class and specific segment types.

The configuration allows selecting the target platform and setting platform-specific options such as the compiler and endianness. The system is designed to be extensible, allowing for the addition of new platforms in the future.

---

# Page: N64 Support

# N64 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/Quickstart.md](docs/Quickstart.md)
- [pyproject.toml](pyproject.toml)
- [src/splat/scripts/create_config.py](src/splat/scripts/create_config.py)
- [src/splat/util/n64/rominfo.py](src/splat/util/n64/rominfo.py)

</details>



This page documents the specific features and functionality available in splat for working with Nintendo 64 ROMs. It covers how splat analyzes N64 binaries, the platform-specific configuration options, supported segment types, and specialized tools for N64 asset extraction.

For information about PlayStation platform support, see [PlayStation Support](#6.2).

## N64 ROM Analysis

Splat provides robust analysis capabilities for N64 ROMs, automatically extracting critical information to assist with ROM splitting and disassembly.

### ROM Header Analysis

When analyzing an N64 ROM, splat automatically extracts and interprets the header information, including:

- Game name
- Country code
- Checksum
- IPL3/CIC chip type
- Entry point
- Libultra version

The tool handles both `.z64` (big-endian) and `.n64` (byte-swapped) ROM formats, automatically converting the latter to the standard `.z64` format when needed.

```mermaid
flowchart TD
    A["N64 ROM (.z64/.n64)"] --> B["Read ROM bytes"]
    B --> C{"Check file extension"}
    C -->|".n64"| D["Byte-swap data"]
    C -->|".z64"| E["Use data as-is"]
    D --> F["Extract header information"]
    E --> F
    F --> G["Game name (0x20-0x34)"]
    F --> H["Country code (0x3E)"]
    F --> I["Libultra version (0xF)"]
    F --> J["Checksum (0x10-0x18)"]
    F --> K["Entry point (0x8-0xC)"]
    F --> L["CIC detection\n(IPL3 CRC32)"]
```

Sources: [src/splat/util/n64/rominfo.py:331-347](), [src/splat/util/n64/rominfo.py:380-406]()

### Entrypoint Analysis

Splat analyzes the entrypoint code of N64 ROMs to determine:

- Entry code size
- BSS location and size
- Stack pointer value
- Main function address

This analysis helps identify the initial memory layout and code boundaries, which is crucial for proper segmentation of the ROM.

```mermaid
flowchart TD
    A["ROM entrypoint (typically at 0x1000)"] --> B["Disassemble instructions"]
    B --> C["Analyze register values"]
    C --> D["Detect memory initialization patterns"]
    D --> E["Identify BSS clearing code"]
    D --> F["Find main function jump"]
    E --> G["Determine BSS address and size"]
    F --> H["Extract main entry point"]
    G --> I["Generate segment configuration"]
    H --> I
```

Sources: [src/splat/util/n64/rominfo.py:86-250](), [src/splat/scripts/create_config.py:99-163]()

### Compiler Detection

Splat can automatically detect which compiler was likely used to build the original ROM by analyzing code patterns:

- IDO compiler: Typically uses more branch instructions
- KMC compiler: Typically uses more jump instructions
- Other supported N64 compilers: EGCS (iQue)

This information helps splat generate more accurate disassembly that matches the original code patterns.

Sources: [src/splat/util/n64/rominfo.py:422-443](), [CHANGELOG.md:58-61]()

## N64-Specific Configuration

### Platform Configuration

To enable N64 support in your splat configuration, set the following in your YAML file:

```yaml
options:
  platform: n64
  compiler: IDO  # Or KMC, EGCS for iQue games
  endianness: big  # N64 is big-endian
```

Key N64-specific configuration options include:

| Option | Description | Default |
|--------|-------------|---------|
| `libultra_symbols` | Include standard libultra symbols | `True` |
| `ique_symbols` | Include iQue-specific libultra symbols | `False` |
| `hardware_regs` | Include N64 hardware register definitions | `True` |
| `add_set_gp_64` | Add `.set gp=64` directive to assembly files | `True` |
| `gfx_ucode` | Specify graphics microcode for display list analysis | None |

Sources: [src/splat/scripts/create_config.py:47-97](), [CHANGELOG.md:58-61]()

### Graphics Microcode Support

Splat supports analyzing and extracting N64 graphics display lists based on the microcode used by the game:

| Microcode | Description |
|-----------|-------------|
| `f3d` | Original Fast3D microcode |
| `f3db` | Fast3D with background capability |
| `f3dex` | Fast3D Extended |
| `f3dexb` | Fast3D Extended with background capability |
| `f3dex2` | Fast3D Extended 2 |

This allows proper extraction and conversion of display lists, vertices, and other graphics data.

Sources: [src/splat/scripts/create_config.py:96]()

## N64-Specific Segment Types

Splat supports several segment types designed specifically for N64 ROM components:

```mermaid
classDiagram
    Segment <|-- N64Segments
    N64Segments <|-- "IPL3 Segment"
    N64Segments <|-- "RSP Segment"
    N64Segments <|-- "N64 Image Segments"
    N64Segments <|-- "N64 Graphics Segments"
    
    N64 Image Segments <|-- "CI Image"
    N64 Image Segments <|-- "Palette"
    N64 Image Segments <|-- "RGBA Image"
    N64 Image Segments <|-- "IA Image"
    N64 Image Segments <|-- "I Image"
    
    N64 Graphics Segments <|-- "GFX Segment"
    N64 Graphics Segments <|-- "VTX Segment"
    
    class "IPL3 Segment"{
        +CIC chip bootcode
        +ROM copy protection
    }
    
    class "RSP Segment"{
        +RSP microcode
        +Uses RSP instruction set
    }
    
    class "CI Image"{
        +Color indexed format
        +Requires palette
    }
    
    class "GFX Segment"{
        +Display lists
        +Graphics commands
    }
    
    class "VTX Segment"{
        +3D model vertices
        +Vertex data
    }
```

Sources: [CHANGELOG.md:718-720](), [CHANGELOG.md:284-286](), [CHANGELOG.md:255-259]()

### IPL3 Segment

The IPL3 segment type allows proper handling of the boot code at the beginning of an N64 ROM:

```yaml
segments:
  - name: header
    type: header
    start: 0x0
  
  - name: boot
    type: ipl3  # IPL3 segment type for boot code
    start: 0x40
    vram: 0xA4000040  # Correct VRAM address for N64 boot code
```

This segment type ensures the correct VRAM address is used without interfering with the global segment detection.

Sources: [CHANGELOG.md:718-720]()

### RSP Segment

The RSP (Reality Signal Processor) segment type enables disassembly of RSP microcode using the RSP instruction set instead of the main CPU instruction set:

```yaml
segments:
  - name: rsp_microcode
    type: rsp  # Use RSP instruction set for disassembly
    start: 0x12340
    vram: 0x80123400
```

Sources: [CHANGELOG.md:719-720]()

### Image and Graphics Segments

Splat provides extensive support for N64-specific image and graphics formats:

| Segment Type | Description |
|--------------|-------------|
| `ci` | Color-indexed images (requires palette) |
| `palette` | Color palettes for CI images |
| `rgba` | RGBA format images |
| `ia` | Intensity-Alpha format images |
| `i` | Intensity format images |
| `gfx` | Graphics display lists |
| `vtx` | Vertex data |

The image segment types support various bit depths (e.g., `ci4`, `ci8`, `rgba16`, `rgba32`, `ia8`, `i4`).

CI images can be linked to palettes using the `palettes:` property, allowing for proper extraction to PNG format:

```yaml
segments:
  - name: some_texture
    type: ci4
    width: 32
    height: 32
    start: 0x12340
    palettes:
      - some_palette  # Link to a palette segment
  
  - name: some_palette
    type: palette
    start: 0x12540
    colors: 16  # Number of colors in the palette
```

Sources: [CHANGELOG.md:255-259](), [CHANGELOG.md:703-704]()

## Compression Format Support

Splat supports decompression of common N64 compression formats through the crunch64 library:

| Format | Description |
|--------|-------------|
| `Yay0` | Common Nintendo compression format used in many N64 games |
| `MIO0` | Another Nintendo compression format (mainly in Mario games) |

To use this functionality, specify the compression type in the segment definition:

```yaml
segments:
  - name: compressed_data
    type: MIO0  # Compression format
    start: 0x12340
    subtype: bin  # The type of data after decompression
```

Sources: [CHANGELOG.md:383-385]()

## Creating N64 Configuration Files

The `create_config` command automatically analyzes an N64 ROM and generates a starter YAML configuration file:

```bash
python -m splat create_config game.z64
```

This analyzes the ROM header, entrypoint code, and other structures to create a configuration with:

1. Basic ROM information (name, SHA1, etc.)
2. Platform-specific options (N64, compiler detection)
3. Initial segment layout based on entrypoint analysis
4. Detected code and data boundaries

The generated configuration provides a starting point that you can refine for more accurate splitting.

```mermaid
flowchart TD
    A["N64 ROM"] --> B["create_config command"]
    B --> C["Extract ROM header"]
    B --> D["Detect compiler"]
    B --> E["Analyze entry point"]
    C --> F["Generate base configuration"]
    D --> F
    E --> F
    F --> G["Calculate code/data boundaries"]
    G --> H["Generate segment layout"]
    H --> I["Write YAML configuration file"]
```

Sources: [src/splat/scripts/create_config.py:40-182]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Byte-swapped ROMs | Splat automatically detects `.n64` ROMs and performs byte-swapping |
| Unknown header encoding | Try specifying `header_encoding` in the configuration |
| Incorrect segment boundaries | Use `find_file_boundaries: True` to detect file splits |
| Missing libultra symbols | Enable `libultra_symbols: True` in configuration |
| iQue-specific code | Enable `ique_symbols: True` for iQue ROM variants |

---

# Page: PlayStation Support

# PlayStation Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/Quickstart.md](docs/Quickstart.md)
- [pyproject.toml](pyproject.toml)
- [src/splat/scripts/create_config.py](src/splat/scripts/create_config.py)
- [src/splat/util/n64/rominfo.py](src/splat/util/n64/rominfo.py)

</details>



This page details how splat supports the PlayStation family of console platforms, including PlayStation 1 (PSX), PlayStation 2 (PS2), and PlayStation Portable (PSP). The document covers platform detection, executable format handling, and PlayStation-specific features implemented in splat.

## Overview of PlayStation Support

Splat provides support for splitting and disassembling PlayStation executable formats, with platform-specific features tailored to each PlayStation console's architecture. Unlike N64 support (covered in [N64 Support](#6.1)), PlayStation support requires handling different executable formats and instruction sets.

The following PlayStation platforms are supported:

| Platform | Architecture | Supported Since | Compiler Options |
|----------|--------------|-----------------|------------------|
| PSX (PS1) | MIPS R3000A | Early versions | PSYQ |
| PS2 | MIPS R5900 (Emotion Engine) | v0.12.6 | MWCCPS2, EEGCC |
| PSP | MIPS R4000 | v0.24.0 | - |

Sources: [CHANGELOG.md:58-62](), [CHANGELOG.md:218-219]()

## PlayStation Executable Format

### PS-X EXE Format

PlayStation executables (PS-X EXE) have a different format compared to N64 ROMs. Splat detects PlayStation executables by checking for the "PS-X EXE" signature in the first 8 bytes of the file.

```mermaid
graph TD
    subgraph "PSX EXE Format"
        A["Header (0x800 bytes)"] -->|Contains| B["PS-X EXE Signature"]
        A -->|Contains| C["Text/Data VRAM Address"]
        A -->|Contains| D["Initial GP Value"]
        A -->|Contains| E["Entry Point"]
        A -->|Contains| F["Memory Size Requirements"]
        
        G["Code (.text)"] --> H["Data (.data)"]
        H --> I["Read-only Data (.rodata)"]
    end
```

Sources: [src/splat/scripts/create_config.py:24-28](), [src/splat/scripts/create_config.py:184-265]()

### Auto-Detection and Configuration

When using `create_config.py` or the `splat create_config` command, splat will automatically detect PlayStation executables and generate an appropriate configuration file:

```mermaid
flowchart LR
    A["Input File"] --> B{"Check Format"}
    B -->|"PS-X EXE Signature"| C["Generate PSX Config"]
    B -->|".z64/.n64 Extension"| D["Generate N64 Config"]
    B -->|"Unknown Format"| E["Error"]
    
    C --> F["PSX YAML Configuration"]
    C --> G["Set Platform: psx"]
    C --> H["Set Compiler: PSYQ"]
    C --> I["Configure Section Order"]
    C --> J["Set GP Value"]
```

Sources: [src/splat/scripts/create_config.py:9-30](), [src/splat/scripts/create_config.py:184-276]()

## Platform-Specific Features

### PlayStation 1 (PSX) Features

PSX support includes:
- Support for the MIPS R3000A instruction set
- PSX GTE (Geometry Transformation Engine) instruction set
- PSYQ compiler optimization detection
- Proper handling of GP-relative addressing

The PSYQ compiler is tagged as one that uses `j` instructions as branches, which affects function detection:

```
# PSYQ compiler flag in the YAML configuration
compiler: PSYQ
```

Sources: [CHANGELOG.md:38-40](), [CHANGELOG.md:614-616]()

### PlayStation 2 (PS2) Features

PS2 support includes:
- Support for the MIPS R5900 (Emotion Engine) instruction set
- Special handlers for PS2-specific segments
- Support for MWCCPS2 and EEGCC compilers

PS2-specific segment types:
- `lit4`: "Literal" sections containing only `float` values
- `lit8`: "Literal" sections containing only `double` values
- `ctor`: Data pointing to C++ global data initialization functions
- `vtables`: C++ virtual method tables

Sources: [CHANGELOG.md:234-238](), [CHANGELOG.md:722-723]()

### PlayStation Portable (PSP) Features

PSP support includes:
- Support for the MIPS R4000 instruction set
- Tweaked disassembler configuration to improve assembly analysis
- Better function start/end detection for the PSP architecture

Sources: [CHANGELOG.md:202-203](), [CHANGELOG.md:196-199]()

## Configuration for PlayStation Projects

### Required YAML Settings

When working with PlayStation executables, your splat configuration should include specific settings:

```yaml
options:
  platform: psx  # or ps2, psp
  compiler: PSYQ  # or MWCCPS2, EEGCC for PS2
  section_order: [".rodata", ".text", ".data", ".bss"]  # Different order from N64
  gp_value: 0x12345678  # Set to the correct GP value from your executable
  ld_bss_is_noload: False  # Recommended for PSX
```

For PS2 projects, you might want to use compiler-specific optimizations:

```yaml
options:
  platform: ps2
  compiler: EEGCC  # or MWCCPS2
```

Sources: [src/splat/scripts/create_config.py:192-236](), [CHANGELOG.md:212-213]()

### Default Section Order

PlayStation executables typically have a different section order compared to N64:

| Platform | Default Section Order |
|----------|----------------------|
| N64      | `.text`, `.data`, `.rodata`, `.bss` |
| PlayStation | `.rodata`, `.text`, `.data`, `.bss` |

This is reflected in the generated YAML configuration for PlayStation projects.

Sources: [src/splat/scripts/create_config.py:218-219]()

### GP Value Configuration

PlayStation executables use the Global Pointer (GP) register for faster access to global variables. Splat automatically detects the initial GP value from the executable header and sets it in the configuration.

```yaml
options:
  gp_value: 0x12345678  # Automatically detected from the PS-X EXE header
```

There are two settings to control GP-relative addressing in disassembly:
- `use_gp_rel_macro`: Toggles the use of `%gp_rel` for all functions
- `use_gp_rel_macro_nonmatching`: Toggles the use of `%gp_rel` for non-matching functions

Sources: [src/splat/scripts/create_config.py:209](), [CHANGELOG.md:145-148]()

## Example Configuration

Here's an example of a basic configuration for a PSX project:

```yaml
name: MyPSXGame
sha1: 0123456789abcdef0123456789abcdef01234567
options:
  basename: mypsx
  target_path: mypsx.exe
  elf_path: build/mypsx.elf
  base_path: .
  platform: psx
  compiler: PSYQ
  
  asm_path: asm
  src_path: src
  build_path: build
  
  ld_script_path: mypsx.ld
  ld_dependencies: True
  
  find_file_boundaries: False
  gp_value: 0x80123456
  
  section_order: [".rodata", ".text", ".data", ".bss"]
  
segments:
  - name: header
    type: header
    start: 0x0
    
  - name: main
    type: code
    start: 0x800
    vram: 0x80010000
    subsegments:
      - [0x800, rodata, rodata_file]
      - [0x1200, asm, text_file]
      - [0x2000, data, data_file]
```

Sources: [src/splat/scripts/create_config.py:189-269]()

## Working with PlayStation Projects

### Detection Process

When starting a new PlayStation project with splat, the process typically follows these steps:

```mermaid
flowchart TD
    A["PlayStation Executable"] --> B["splat create_config"]
    B --> C["Basic YAML Configuration"]
    C --> D["Manual Configuration Refinement"]
    D --> E["splat split"]
    E --> F["Disassembly Files"]
    E --> G["Linker Script"]
    
    H["symbol_addrs.txt"] --> E
    I["Manual Section Mapping"] --> D
```

Sources: [src/splat/scripts/create_config.py:11-30]()

### Platform-Specific Best Practices

When working with PlayStation executables:

1. **Section Order**: Use the correct section order (`.rodata`, `.text`, `.data`, `.bss`) in your configuration
2. **GP Value**: Ensure the GP value is correctly set for proper disassembly of GP-relative instructions
3. **BSS Handling**: For PSX projects, it's recommended to set `ld_bss_is_noload: False`
4. **Compiler Selection**: Choose the appropriate compiler for your platform:
   - `PSYQ` for PSX
   - `MWCCPS2` or `EEGCC` for PS2

### PSX-Specific EXE Handling

When splat processes a PS-X EXE file, it extracts key information:

```mermaid
graph TD
    A["PS-X EXE"] --> B["Header Analysis"]
    B --> C["Extract Text/Data VRAM Address"]
    B --> D["Extract Initial GP Value"]
    B --> E["Determine Text Offset"]
    B --> F["Determine Data Offset"]
    
    C --> G["Set VRAM Address in Config"]
    D --> H["Set GP Value in Config"]
    E --> I["Create Text Subsegment"]
    F --> J["Create Data Subsegment"]
```

Sources: [src/splat/scripts/create_config.py:184-265]()

## Conclusion

Splat provides comprehensive support for PlayStation platforms with features tailored to the specific needs of PSX, PS2, and PSP executables. By correctly configuring your splat project for PlayStation targets, you can effectively split and disassemble PlayStation executables for reverse engineering and decompilation projects.

When working with PlayStation executables, pay special attention to the section order, GP value configuration, and platform-specific segments to achieve optimal results. The platform-specific compiler options also play an important role in proper disassembly and analysis.

---

# Page: Advanced Features

# Advanced Features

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

</details>



This page documents advanced features and customization options available in splat that go beyond basic functionality. These features provide more control over the disassembly process, memory management, symbol handling, and linker script generation. This document assumes you're already familiar with the basic operation of splat as described in [Core Concepts](#2) and have at least a basic configuration working.

## Disassembly Configuration

Splat provides several advanced options to control how disassembly is performed, allowing you to fine-tune the output for specific needs.

### Advanced Disassembly Options

```yaml
# Example of advanced disassembly options
disassemble_all: true
make_full_disasm_for_code: true
allow_data_addends: false
detect_redundant_function_end: true
disasm_unknown: false
named_regs_for_c_funcs: true
```

- `disassemble_all`: When enabled, already matched functions and migrated data will still be disassembled to files. This can be useful for debugging or when you need assembly versions of matched functions.
- `make_full_disasm_for_code`: Generates a full `.s` file for each `c`/`cpp` segment besides the individual function files in `nonmatchings`. This is useful for generating "target" or "expected" objects for assembly diffing.
- `allow_data_addends`: Controls whether to use addends on `.data` symbols. Can be overridden on a per-symbol basis with `allow_addend` and `dont_allow_addend`.
- `detect_redundant_function_end`: Tries to detect redundant and unreferenced function endings and merges them. Only applies to IDO compiler.
- `disasm_unknown`: Attempts to disassemble functions with unknown instructions rather than falling back to data disassembly.
- `named_regs_for_c_funcs`: Controls whether C functions' disassembled functions contain named registers or numeric registers.

Sources: [CHANGELOG.md:10-19](), [CHANGELOG.md:430-440](), [CHANGELOG.md:557-607](), [CHANGELOG.md:567-571](), [CHANGELOG.md:617-621](), [CHANGELOG.md:428-431]()

### String Handling Configuration

```yaml
# String handling configuration
data_string_encoding: "ASCII"
rodata_string_guesser_level: 1
data_string_guesser_level: 2
```

- `data_string_encoding`: Specifies the encoding to use when guessing and disassembling strings in the data section.
- `rodata_string_guesser_level`: Controls how aggressively splat guesses strings in rodata (0-4, higher is more aggressive).
- `data_string_guesser_level`: Similar to `rodata_string_guesser_level` but for the data section.

The string guesser levels determine how aggressively splat tries to identify strings:

| Level | Behavior |
|-------|----------|
| 0 | Disables string guessing completely |
| 1 | Conservative: respect user-provided types, require single reference, no empty strings |
| 2 | Level 1 + allow multiple references (for deduplicated strings) |
| 3 | Level 2 + allow empty strings |
| 4 | Level 3 + guess strings for symbols with autodetected type info |

Sources: [CHANGELOG.md:595-607]()

## Symbol Management and Migration

### RODATA Migration

Splat can automatically migrate read-only data to the functions that reference them, which helps with organizing code during the decompilation process.

```mermaid
flowchart TD
    A["Function Analysis"] --> B["RODATA Reference Detection"]
    B --> C["Migration Decision"]
    C -->|"Can migrate"| D["Migrate to Function"]
    C -->|"Cannot migrate"| E["Keep in RODATA Section"]
    D --> F["Include in Function Assembly"]
    E --> G["Generate Separate RODATA File"]
    
    subgraph "Migration Factors"
    H["Symbol Type"]
    I["Reference Count"]
    J["User Configuration"]
    end
    
    H --> C
    I --> C
    J --> C
```

To enable RODATA migration, use the `migrate_rodata_to_functions` option in your configuration. You can also control migration on a per-symbol basis with the `force_migration` and `force_not_migration` symbol attributes.

```yaml
# Enable RODATA migration globally
migrate_rodata_to_functions: true

# In symbol_addrs.txt
# Force migration for a specific symbol
D_800AE500 = 0x800AE500; .rodata; force_migration

# Prevent migration for a specific symbol
D_800AE600 = 0x800AE600; .rodata; force_not_migration
```

For symbols that should be migrated to a specific function regardless of the automatic detection, you can use the `function_owner` attribute:

```
# In symbol_addrs.txt
D_800AE700 = 0x800AE700; .rodata; function_owner:func_80070C60
```

Sources: [CHANGELOG.md:31-33](), [CHANGELOG.md:100-104](), [CHANGELOG.md:431-432](), [CHANGELOG.md:666-670](), [docs/General-Workflow.md:229-231]()

### Symbol Attributes and References

Advanced symbol attributes allow fine-grained control over how symbols interact with each other:

```
# In symbol_addrs.txt
# Control reference behavior
D_800AE800 = 0x800AE800; .data; can_reference:false
D_800AE900 = 0x800AE900; .data; can_be_referenced:false

# Allow duplicated symbols
D_800AEA00 = 0x800AEA00; .data; allow_duplicated
```

- `can_reference`: Controls whether a symbol is allowed to reference other symbols
- `can_be_referenced`: Controls whether a symbol can be referenced by other symbols
- `allow_duplicated`: Lifts the restriction on duplicate symbols, allowing specific symbols to have shared VRAM or names

Sources: [CHANGELOG.md:100-104](), [CHANGELOG.md:287-289]()

## Linker Script Generation

Splat generates linker scripts that define how segments are organized in memory. This process can be customized in several ways.

### Linker Script Options

```mermaid
flowchart TD
    A["Segment Definitions"] --> B["LinkerScript Generator"]
    C["Global Options"] --> B
    D["Per-Segment Options"] --> B
    
    B --> E["Main Linker Script"]
    B -->|"If partial linking enabled"| F["Partial Linker Scripts"]
    
    E --> G["Final Binary"]
    F --> H["Segment Objects"]
    H --> G
    
    subgraph "Linker Script Options"
    I["ld_section_order"]
    J["ld_section_labels"]
    K["ld_fill_value"]
    L["ld_align_*"]
    M["ld_discard_section"]
    end
    
    I --> B
    J --> B
    K --> B
    L --> B
    M --> B
```

Key linker script options include:

- `ld_script_path`: Path where the linker script will be generated
- `ld_sections_allowlist`/`ld_sections_denylist`: Control which sections are preserved during linking
- `ld_fill_value`: Specifies the value for FILL statements in the linker script (or null to disable)
- `ld_align_segment_vram_end`: Aligns the *_VRAM_END symbols to configured alignment
- `ld_align_section_vram_end`: Aligns section end symbols to configured alignment
- `ld_wildcard_sections`: Adds wildcards for section linking (helpful for modern GCC)
- `ld_legacy_generation`: Falls back to older linker script generation method
- `ld_partial_linking`: Enables incremental/partial linking for faster build times

Sources: [CHANGELOG.md:492-504](), [CHANGELOG.md:446-451](), [CHANGELOG.md:406-414](), [CHANGELOG.md:660-662]()

### Section Alignment and Memory Control

You can control memory alignment at both the global and segment level:

```yaml
# Global alignment options
subalign: 16
ld_align_segment_start: 16
segment_end_before_align: false

# Per-segment options
- name: main
  type: code
  start: 0x1000
  vram: 0x80070000
  subalign: 32  # Override global subalign
  ld_fill_value: 0xFF  # Override global fill value
```

The `subalign` option affects both the assembly output and the linker script, ensuring that sections are properly aligned in memory.

Sources: [CHANGELOG.md:96-98](), [CHANGELOG.md:114-122](), [CHANGELOG.md:124-130](), [CHANGELOG.md:446-451]()

## Advanced Segment Features

### Full Disassembly for Code Segments

The `make_full_disasm_for_code` option, introduced in version 0.33.0, allows you to generate a complete assembly file for each `c`/`cpp` segment:

```yaml
make_full_disasm_for_code: true
```

This feature outputs a full `.s` file containing all sections for the translation unit, not just the `.text` section. It's useful for:

1. Generating "target" or "expected" objects for assembly diffing
2. Debugging compilation issues by examining the complete assembly output
3. Creating references for understanding compiler behavior

This can also be enabled via the command line with `--make-full-disasm-for-code`.

Sources: [CHANGELOG.md:10-19]()

### Assembly Translation Units (ASMTU)

The `asmtu` segment type writes the disassembly of every section for a given object into the same assembly file:

```yaml
- [0x1000, asmtu, my_file]
```

This is particularly useful for dealing with symbols that have local visibility, as it keeps all related assembly in a single file.

Sources: [CHANGELOG.md:52-56]()

### Custom Section Names and Order

For segments with special naming requirements or unusual section ordering:

```yaml
- name: custom_segment
  type: code
  start: 0x2000
  vram: 0x80072000
  linker_section: .start  # Custom section name
  linker_section_order: [.text, .data, .rodata]  # Custom order
```

- `linker_section`: Overrides the `.section` directive used in disassembly
- `linker_section_order`: Overrides the section order used for linker script generation

Sources: [CHANGELOG.md:466-468]()

## VRAM Management

### VRAM Classes

The `vram_classes` feature allows defining common VRAM locations that can be applied to multiple segments:

```yaml
vram_classes:
  - name: main
    vram: 0x80070000
  - name: overlay
    vram: 0x80090000
    follows_classes: [main]

segments:
  - name: segment1
    type: code
    vram_class: main
  - name: segment2
    type: code
    vram_class: overlay
```

This feature helps manage complex memory layouts, especially for projects with multiple overlays or shared memory regions.

Sources: [CHANGELOG.md:436-443]()

### RAM Exclusivity

The `exclusive_ram_id` attribute prevents segments with the same ID from overlapping in RAM with segments that don't share that ID. This is useful for ensuring that certain segments don't interfere with others in memory:

```yaml
- name: special_segment
  type: code
  start: 0x3000
  vram: 0x80073000
  exclusive_ram_id: overlay1
```

Sources: [CHANGELOG.md:727-728]()

## Platform-Specific Advanced Features

Different platforms supported by splat have specialized features:

### N64-Specific Features

```mermaid
flowchart TD
    A["N64 ROM"] --> B["splat"]
    
    B --> C["Platform Detection"]
    C --> D["N64 Platform Handler"]
    
    D --> E["IPL3 Segment"]
    D --> F["RSP Segment"]
    D --> G["Image Segments"]
    
    G --> H["CI/Palette Linking"]
    G --> I["Image Extraction"]
    
    subgraph "N64 Specific Options"
    J["image_type_in_extension"]
    K["add_set_gp_64"]
    L["ique_symbols"]
    end
    
    J --> G
    K --> D
    L --> D
```

- **IPL3 Segment**: Sets the correct VRAM address for the IPL3 bootloader without affecting global segment detection
- **RSP Segment**: Disassembles using the RSP instruction set instead of the default MIPS
- **Image Handling**: Advanced palette and CI image linking with `global_id` for cross-segment references
- **iQue Support**: The `ique_symbols` option automatically fills libultra symbols exclusive to iQue

Sources: [CHANGELOG.md:718-722](), [CHANGELOG.md:255-260](), [CHANGELOG.md:501-503]()

### PlayStation-Specific Features

- **PS2 Specific Segments**: Special segment types like `lit4`, `lit8` (for floats/doubles), `ctor` (C++ initialization), and `vtables` (C++ vtables)
- **PSP Support**: Specialized instruction set handling for PSP binaries
- **PS1 EXE Header**: Support for PS-X EXE headers with .text/.data VRAM addresses

Sources: [CHANGELOG.md:235-239](), [CHANGELOG.md:201-203](), [CHANGELOG.md:167-169]()

## Extension Mechanisms

Splat is designed to be extended with custom segment types for specific project needs.

### Creating Custom Segment Types

You can create custom segment types by writing Python modules that extend splat's built-in segment classes:

```python
# Example of a custom segment (simplified)
from splat.segtypes.common.segment import Segment
from splat.segtypes.common.data import CommonSegData

class N64SegMyCustomType(CommonSegData):
    def __init__(self, rom_start, rom_end, type, name, vram_start, args, yaml_args):
        super().__init__(rom_start, rom_end, type, name, vram_start, args, yaml_args)
        # Custom initialization

    def split(self, rom_bytes):
        # Custom split implementation
        pass
```

Custom segment types can be stored in a project's `tools/splat_ext` directory and referenced in the splat configuration.

Sources: [docs/Advanced.md:1-7]()

### Segment Inheritance Hierarchy

When creating custom segments, it's important to understand the inheritance hierarchy:

```mermaid
classDiagram
    Segment <|-- CommonSegment
    CommonSegment <|-- CommonSegGroup
    CommonSegment <|-- CommonSegCodeSubsegment
    CommonSegGroup <|-- CommonSegCode
    CommonSegCodeSubsegment <|-- CommonSegData
    CommonSegData <|-- CommonSegRodata
    CommonSegData <|-- CommonSegBss
    CommonSegCodeSubsegment <|-- CommonSegC
    CommonSegC <|-- CommonSegAsmtu
    
    class Segment {
        +split(rom_bytes)
        +get_linker_entries()
        +get_section_flags()
    }
    
    class CommonSegData {
        +disassemble_data()
        +get_linker_section()
    }
    
    class CommonSegRodata {
        +get_section_flags()
    }
```

This hierarchy determines the behavior of different segment types and how they process binary data.

Sources: [CHANGELOG.md:332-368]()

## Performance Optimization

### Caching

Splat uses caching to improve performance during repeated runs. The cache is stored in a `.splat` directory relative to the base path. You can control caching behavior with command-line flags and configuration options.

### Partial Linking

The `ld_partial_linking` option enables incremental linking of segments, which can significantly improve build times when making changes to files:

```yaml
ld_partial_linking: true
ld_partial_scripts_path: "linker_scripts/partial"
ld_partial_build_segments_path: "build/segments"
```

This approach links each segment separately, then combines them in the final linking step. While this speeds up incremental builds, it has two drawbacks:
1. Slower initial (clean) builds
2. Loss of file path information in the mapfile

Sources: [CHANGELOG.md:492-500]()

## Compiler-Specific Options

Splat supports various compiler-specific optimizations and adjustments:

```yaml
compiler: "IDO"  # Other options: GCC, EGCS, KMC, PSYQ, MWCCPS2, EEGCC
use_legacy_include_asm: false
include_macro_inc: false
asm_emit_size_directive: false
```

Different compiler options enable specialized handling of the disassembly process to match the quirks and behaviors of specific compilers. This improves the accuracy of the generated assembly and makes it more likely to reassemble correctly.

Sources: [CHANGELOG.md:57-62](), [CHANGELOG.md:157-160](), [CHANGELOG.md:580-582]()

## Conclusion

The advanced features in splat provide powerful tools for customizing and extending the binary splitting process. By leveraging these features, you can adapt splat to handle complex binaries, optimize performance, and integrate with various build systems and toolchains.

For platform-specific information, see [Platform Support](#6), and for development information on extending splat with custom segments, see [Development](#8).

---

# Page: Disassembly Configuration

# Disassembly Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/splat/disassembler/spimdisasm_disassembler.py](src/splat/disassembler/spimdisasm_disassembler.py)
- [src/splat/util/compiler.py](src/splat/util/compiler.py)

</details>



This page documents the advanced disassembly configuration options available in splat. It covers how to customize the disassembly process through YAML configuration and explains the various options that control how binary code is disassembled and presented in the output.

For information about the general binary splitting process, see [Binary Splitting Process](#2.1). For details about handling symbols in disassembly, see [Symbol Management](#2.3).

## Overview

Splat leverages a disassembler component to convert binary machine code into readable assembly code. The primary disassembler used is `spimdisasm`, which provides detailed control over the disassembly process through numerous configuration options.

```mermaid
flowchart TD
    subgraph "Disassembly Configuration System"
        YAMLConfig["YAML Configuration"]
        CLIOptions["CLI Options"]
        SplatOpts["splat.util.options"]
        DisasmConfigure["Disassembler.configure()"]
        SpimdisasmGlobalConfig["spimdisasm.common.GlobalConfig"]
        
        YAMLConfig --> SplatOpts
        CLIOptions --> SplatOpts
        SplatOpts --> DisasmConfigure
        DisasmConfigure --> SpimdisasmGlobalConfig
    end
    
    subgraph "Code Processing"
        BinaryData["Binary Data"]
        DisassemblyProcess["Disassembly Process"]
        AssemblyCode["Assembly Code Output"]
        
        BinaryData --> DisassemblyProcess
        SpimdisasmGlobalConfig --> DisassemblyProcess
        DisassemblyProcess --> AssemblyCode
    end
```

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:1-133]()

## Core Disassembler Configuration

The `SpimdisasmDisassembler` class is responsible for configuring the disassembly process based on user-provided options:

```mermaid
classDiagram
    class SpimdisasmDisassembler {
        +configure()
        +check_version()
        +known_types()
    }
    
    class DisassemblerOptions {
        +compiler
        +rodata_string_guesser_level
        +data_string_guesser_level
        +mips_abi_gpr
        +mips_abi_float_regs
        +endianness
        +asm_emit_size_directive
        +detect_redundant_function_end
        +gp
        +asm_function_macro
        +asm_function_alt_macro
        +asm_jtbl_label_macro
        +asm_data_macro
        +asm_end_label
        +asm_ehtable_label_macro
        +c_newline
        +allow_data_addends
        +disasm_unknown
    }
    
    SpimdisasmDisassembler --> DisassemblerOptions: uses
```

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:8-133]()

## Compiler Support

Splat supports multiple compilers with different assembly styles and behaviors:

| Compiler | Platform | Description | J as Branch | Default Macro |
|----------|----------|-------------|-------------|---------------|
| GCC      | Various  | GNU Compiler Collection | Yes | `glabel` |
| SN64     | N64      | SN Systems N64 Compiler | Yes | `.globl` |
| IDO      | N64      | SGI IDO Compiler | No | `glabel` |
| KMC      | N64      | Custom N64 Compiler | Yes | `glabel` |
| EGCS     | iQue     | Embedded GCC | Yes | `glabel` |
| PSYQ     | PS1      | PlayStation SDK Compiler | Yes | `glabel` |
| MWCCPS2  | PS2      | Metrowerks PS2 Compiler | No | `glabel` |
| EEGCC    | PS2      | GCC for PS2 EE | No | `glabel` |

Sources: [src/splat/util/compiler.py:1-79]()

## Configuration Options

The following sections describe the main configuration options that can be specified in the YAML configuration file or via command-line arguments.

### String Detection and Handling

```mermaid
flowchart LR
    subgraph "String Detection Configuration"
        direction TB
        BinaryData["Binary Data"]
        StringGuesser["String Guesser"]
        Strings["Detected Strings"]
        
        BinaryData --> StringGuesser
        StringGuesser --> Strings
        
        subgraph "Configuration Options"
            direction TB
            RodataLevel["rodata_string_guesser_level"]
            DataLevel["data_string_guesser_level"]
            Encoding["data_string_encoding"]
            
            RodataLevel --> StringGuesser
            DataLevel --> StringGuesser
            Encoding --> StringGuesser
        end
    end
```

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:30-38](), [CHANGELOG.md:594-606]()

#### String Guesser Levels

The string guesser determines whether to interpret binary data as strings:

- `rodata_string_guesser_level`: Controls string detection in the rodata section
  - Level 0: Disables string guessing
  - Level 1: Conservative guessing with strict requirements
  - Level 2: Allows strings referenced multiple times
  - Level 3: Allows empty strings
  - Level 4: Considers symbols with autodetected type information

- `data_string_guesser_level`: Controls string detection in the data section
  - Similar levels to rodata, but applied to the data section

- `data_string_encoding`: Specifies the encoding used for string detection and disassembly (ASCII by default)

### Assembly Output Style

These options control how assembly code is formatted in the output:

- `asm_function_macro`: Macro used for function labels (default: `glabel`)
- `asm_function_alt_macro`: Macro used for alternative entry points (default: `glabel`)
- `asm_jtbl_label_macro`: Macro used for jump table labels (default: `glabel`)
- `asm_data_macro`: Macro used for data labels (default: `glabel`)
- `asm_end_label`: Label added at the end of functions (default: empty string)
- `asm_ehtable_label_macro`: Macro used for exception handling tables (default: `ehlabel`)
- `asm_emit_size_directive`: Whether to emit size directives in assembly (default depends on compiler)
- `mnemonic_ljust`: How many spaces to left-justify mnemonics

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:87-103](), [CHANGELOG.md:187-195]()

### Function Detection and Analysis

Options that affect how functions are detected and analyzed:

- `detect_redundant_function_end`: Tries to detect redundant function ends (IDO compiler only)
- `disasm_unknown`: Attempt to disassemble functions with unknown instructions
- `use_gp_rel_macro`: Controls use of `%gp_rel` in assembly
- `use_gp_rel_macro_nonmatching`: Controls use of `%gp_rel` in nonmatching functions
- `named_regs_for_c_funcs`: When true, uses named registers in C functions instead of numeric ones

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:81-83](), [CHANGELOG.md:144-148](), [CHANGELOG.md:429-431]()

### Command-Line Options

Some disassembly options can be specified via command-line arguments, overriding YAML settings:

- `--disassemble-all`: Disassemble already matched functions as well as migrated data
- `--make-full-disasm-for-code`: Generate full disassembly files for each C/C++ segment

Sources: [CHANGELOG.md:517-519](), [CHANGELOG.md:16-19]()

## Platform-Specific Configuration

Different platforms require specific disassembly settings:

### MIPS Platforms (N64, PSX, PSP)

- `mips_abi_gpr`: ABI naming convention for general-purpose registers
- `mips_abi_float_regs`: ABI naming convention for floating-point registers
- `gp`: Global pointer value (important for MIPS platforms)

### N64-Specific

- `ipl3` segment type: Special handling for IPL3 code
- `rsp` segment type: Uses RSP instruction set instead of MIPS

### PlayStation-Specific

- PS2 uses the R5900 instruction set
- PSP has specific instruction set adaptations
- PS1 (PSX) supports the GTE instruction set

Sources: [CHANGELOG.md:617-726]()

## Advanced Configuration Options

These options provide more granular control over the disassembly process:

### Rodata Migration

- `migrate_rodata_to_functions`: Determines whether rodata symbols should be migrated to their referencing functions
- `pair_rodata_to_text`: Tries to determine which text segment an unpaired rodata segment belongs to

### Data and Relocation Handling

- `allow_data_addends`: Enables/disables using addends on all `.data` symbols
- Relocation address files can be specified via `reloc_addrs_path` to provide user-created relocs to the disassembler

### Linker Section Control

- `linker_section`: Overrides the `.section` directive for generated assembly
- `linker_section_order`: Allows overriding the section order for linker script generation

Sources: [CHANGELOG.md:466-470](), [CHANGELOG.md:673-691]()

## Example Configuration

Here's an example of disassembly configuration in a YAML file:

```yaml
# Disassembly configuration
disassemble_all: false
find_file_boundaries: true
data_string_encoding: "ASCII"
rodata_string_guesser_level: 2
data_string_guesser_level: 2

# Assembly style
asm_function_macro: "glabel"
asm_jtbl_label_macro: "jlabel"
asm_emit_size_directive: false
mnemonic_ljust: 8

# Compiler and platform settings
compiler: "IDO"
gp: 0x0

# Advanced options
detect_redundant_function_end: true
migrate_rodata_to_functions: true
use_gp_rel_macro: true
```

## Related Features

The disassembly configuration works closely with other splat features:

- **Symbol Management**: Controls how symbols are named and handled during disassembly
- **Platform Support**: Platform-specific settings that affect disassembly
- **Segment Types**: Different segment types may use different disassembly settings
- **Linker Script Generation**: Outputs from disassembly feed into linker script generation

For more information about these related systems, see [Symbol Management](#2.3), [Platform Support](#6), and [Linker Script Generation](#7.2).

---

# Page: Linker Script Generation

# Linker Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Configuration.md](docs/Configuration.md)
- [docs/Segments.md](docs/Segments.md)
- [src/splat/util/options.py](src/splat/util/options.py)
- [test.py](test.py)
- [test/basic_app/expected/.splache](test/basic_app/expected/.splache)
- [test/basic_app/expected/basic_app.ld](test/basic_app/expected/basic_app.ld)
- [test/basic_app/splat.yaml](test/basic_app/splat.yaml)

</details>



This page documents how splat generates linker scripts for decompilation projects. Linker scripts are configuration files used by the GNU linker (ld) to control how sections from object files are combined and placed in the output file.

For information about the format and content of linker scripts, see the [GNU Linker documentation](https://sourceware.org/binutils/docs/ld/Scripts.html).

## Purpose and Role in Splat

Linker script generation is a critical function of splat that creates `.ld` files to guide the linking process when rebuilding a binary from decompiled or disassembled code. The generated linker script:

- Defines the memory layout of the final binary
- Specifies where each code and data section should be placed in both ROM and RAM (VRAM)
- Creates symbols for section boundaries and sizes
- Ensures the rebuilt binary matches the original memory layout

Accurate linker scripts are essential for decompilation projects as they ensure that memory references and addresses work correctly in the rebuilt binary.

Sources: [src/splat/util/options.py:98-144](), [docs/Configuration.md:347-574]()

## Linker Script Generation Process

The following diagram shows how the linker script generation fits into the overall splat workflow:

```mermaid
flowchart TD
    YAMLConfig["YAML Configuration"]
    OptionsInit["Options Initialization\nld_script_path, subalign, etc."]
    SegmentsInit["Segments Initialization"]
    ScanPhase["Scan Phase"]
    SplitPhase["Split Phase"]
    LinkerGen["Linker Script Generation"]
    OutputFiles["Output Files\n.s, .c, .bin, etc."]
    LinkerScript["Linker Script (.ld)"]
    
    YAMLConfig --> OptionsInit
    YAMLConfig --> SegmentsInit
    OptionsInit --> ScanPhase
    SegmentsInit --> ScanPhase
    ScanPhase --> SplitPhase
    SplitPhase --> LinkerGen
    SplitPhase --> OutputFiles
    LinkerGen --> LinkerScript
```

Sources: [src/splat/util/options.py:98-144](), [test.py:56-98]()

## Configuration Options

Splat provides numerous options to customize linker script generation. These options can be set in the global `options` section of the YAML configuration file.

### Basic Linker Script Options

| Option | Description | Default |
|--------|-------------|---------|
| `ld_script_path` | Path to output the linker script | `"{basename}.ld"` |
| `subalign` | Sub-alignment (in bytes) of sections | `16` |
| `emit_subalign` | Whether to emit the SUBALIGN directive | `True` |
| `auto_link_sections` | Sections to automatically add entries for | `[".data", ".rodata", ".bss"]` |

### Section Management Options

| Option | Description | Default |
|--------|-------------|---------|
| `ld_discard_section` | Add a wildcard discard section | `True` |
| `ld_sections_allowlist` | Sections to preserve during link time | `[]` |
| `ld_sections_denylist` | Sections to discard during link time | `[]` |
| `ld_wildcard_sections` | Use wildcards for section linking | `False` |

### Advanced Options

| Option | Description | Default |
|--------|-------------|---------|
| `ld_use_symbolic_vram_addresses` | Use symbolic expressions for VRAM addresses | `True` |
| `ld_partial_linking` | Enable partial linking of segments | `False` |
| `ld_legacy_generation` | Use legacy linker script generation | `False` |
| `ld_dependencies` | Generate dependency files for linker scripts | `False` |
| `ld_fill_value` | Value for FILL directive or null to disable | `0` |
| `ld_bss_is_noload` | Mark BSS sections as NOLOAD | `True` (except PSX) |
| `ld_align_segment_start` | Alignment for segment starts | `null` |
| `ld_align_segment_vram_end` | Align segment VRAM end symbols | `True` |
| `ld_align_section_vram_end` | Align section end symbols | `True` |
| `segment_end_before_align` | Place end symbols before alignment | `False` |
| `segment_symbols_style` | Style for segment symbols | `"splat"` |

Sources: [src/splat/util/options.py:92-145](), [docs/Configuration.md:347-574]()

## Structure of Generated Linker Scripts

The linker scripts generated by splat follow a consistent structure as shown in the example below:

```mermaid
classDiagram
    class LinkerScript {
        SECTIONS command
        __romPos variable
        Segment definition blocks
        Discard section
    }
    
    class SegmentBlock {
        segment_ROM_START symbol
        segment_VRAM symbol
        .segment section definition
        FILL directive
        Section start/end/size symbols
        Object file references
        Alignment directives
        ROM position tracking
    }
    
    class BSSSectionBlock {
        segment_bss_VRAM symbol
        .segment_bss section with NOLOAD
        BSS start/end/size symbols
        Object file references
    }
    
    class DiscardSection {
        /DISCARD/ section
        Wildcard pattern *(*);
    }
    
    LinkerScript --> SegmentBlock: "contains"
    LinkerScript --> BSSSectionBlock: "contains for BSS"
    LinkerScript --> DiscardSection: "contains if enabled"
```

Sources: [test/basic_app/expected/basic_app.ld:1-80]()

### Section Definition Example

For each segment defined in the configuration, splat generates a corresponding section in the linker script:

```
segment_ROM_START = __romPos;
segment_VRAM = ADDR(.segment);
.segment segment_vram_address : AT(segment_ROM_START) SUBALIGN(16)
{
    FILL(0x00000000);
    segment_SECTION_START = .;
    build/path/to/object.o(.section);
    . = ALIGN(., 16);
    segment_SECTION_END = .;
    segment_SECTION_SIZE = ABSOLUTE(segment_SECTION_END - segment_SECTION_START);
}
__romPos += SIZEOF(.segment);
__romPos = ALIGN(__romPos, 16);
. = ALIGN(., 16);
segment_ROM_END = __romPos;
segment_VRAM_END = .;
```

Sources: [test/basic_app/expected/basic_app.ld:4-17]()

### BSS Section Example

BSS sections (uninitialized data) are handled specially with the `NOLOAD` attribute:

```
segment_bss_VRAM = ADDR(.segment_bss);
.segment_bss (NOLOAD) : SUBALIGN(16)
{
    FILL(0x00000000);
    segment_BSS_START = .;
    build/path/to/object.o(.bss);
    . = ALIGN(., 16);
    segment_BSS_END = .;
    segment_BSS_SIZE = ABSOLUTE(segment_BSS_END - segment_BSS_START);
}
```

Sources: [test/basic_app/expected/basic_app.ld:59-69]()

### Discard Section

If `ld_discard_section` is enabled (default), splat adds a wildcard discard section at the end of the linker script:

```
/DISCARD/ :
{
    *(*);
}
```

This tells the linker to discard any sections not explicitly included in the script.

Sources: [test/basic_app/expected/basic_app.ld:76-79](), [docs/Configuration.md:404-409]()

## Segment Types and Linker Script Generation

Different segment types are represented differently in the generated linker script:

```mermaid
flowchart TD
    YamlSegments["YAML Segment Definitions"]
    CodeSeg["Code Segments\n(code)"]
    DataSeg["Data Segments\n(data, .data)"]
    RodataSeg["Read-Only Data\n(rodata, .rodata)"]
    BssSeg["BSS Segments\n(bss, .bss)"]
    HeaderSeg["Header Segments\n(header)"]
    BinarySeg["Binary Segments\n(bin)"]
    
    YamlSegments --> CodeSeg
    YamlSegments --> DataSeg
    YamlSegments --> RodataSeg
    YamlSegments --> BssSeg
    YamlSegments --> HeaderSeg
    YamlSegments --> BinarySeg
    
    CodeSeg --> TextSection[".text section\nwith .text entries"]
    CodeSeg --> DataSection[".data section\nwith .data entries"]
    CodeSeg --> RodataSection[".rodata section\nwith .rodata entries"]
    CodeSeg --> BssSection[".bss section (NOLOAD)\nwith .bss entries"]
    
    DataSeg --> DataSection
    RodataSeg --> RodataSection
    BssSeg --> BssSection
    HeaderSeg --> HeaderSection[".data section\nfor header data"]
    BinarySeg --> BinarySection[".data section\nfor binary data"]
```

Sources: [docs/Segments.md:1-576](), [test/basic_app/expected/basic_app.ld:1-80]()

### Code Segments

Code segments (`code` type) typically contain multiple sections (`.text`, `.data`, `.rodata`, etc.) and may also have BSS sections. In the linker script, each section type is handled separately.

### Data Segments

Data segments (`data`, `.data` types) are placed in the `.data` section of the linker script. The period-prefixed version (`.data`) tells the linker to pull the section from the compiled object of a corresponding `c` segment.

### Rodata Segments

Read-only data segments (`rodata`, `.rodata` types) are placed in the `.rodata` section. Similar to data segments, the period-prefixed version links to sections in compiled objects.

### BSS Segments

BSS segments (`bss`, `.bss` types) represent uninitialized data and use the `NOLOAD` attribute in the linker script.

Sources: [docs/Segments.md:1-576]()

## Customizing Linker Scripts at the Segment Level

Many linker script options can be overridden at the segment level:

| Segment Option | Description |
|----------------|-------------|
| `linker_section_order` | Override section order for this segment |
| `linker_section` | Override section directive for this segment |
| `ld_fill_value` | Override FILL value for this segment |
| `ld_align_segment_start` | Override segment start alignment |
| `subalign` | Override sub-alignment for this segment |

Example YAML configuration with segment-level overrides:

```yaml
segments:
  - name: boot
    type: code
    start: 0x1000
    vram: 0x80001000
    ld_fill_value: 0xAA
    subalign: 8
    subsegments:
      - [0x1000, c, boot]
```

Sources: [docs/Segments.md:487-575]()

## Example Linker Script

Below is an excerpt from an example linker script generated by splat for a basic application:

```
SECTIONS
{
    __romPos = 0;
    header_ROM_START = __romPos;
    header_VRAM = ADDR(.header);
    .header : AT(header_ROM_START) SUBALIGN(16)
    {
        FILL(0x00000000);
        header_DATA_START = .;
        build/asm/header.o(.data);
        header_DATA_END = .;
        header_DATA_SIZE = ABSOLUTE(header_DATA_END - header_DATA_START);
    }
    __romPos += SIZEOF(.header);
    header_ROM_END = __romPos;
    header_VRAM_END = .;

    boot_ROM_START = __romPos;
    boot_VRAM = ADDR(.boot);
    .boot 0x80000400 : AT(boot_ROM_START) SUBALIGN(16)
    {
        FILL(0x00000000);
        boot_TEXT_START = .;
        build/src/main.o(.text);
        build/asm/handwritten.o(.text);
        . = ALIGN(., 16);
        boot_TEXT_END = .;
        boot_TEXT_SIZE = ABSOLUTE(boot_TEXT_END - boot_TEXT_START);
        boot_DATA_START = .;
        build/asm/data/main.data.o(.data);
        build/asm/handwritten.o(.data);
        . = ALIGN(., 16);
        boot_DATA_END = .;
        boot_DATA_SIZE = ABSOLUTE(boot_DATA_END - boot_DATA_START);
        boot_RODATA_START = .;
        build/src/main.o(.rodata);
        build/asm/handwritten.o(.rodata);
        . = ALIGN(., 16);
        boot_RODATA_END = .;
        boot_RODATA_SIZE = ABSOLUTE(boot_RODATA_END - boot_RODATA_START);
    }
    boot_bss_VRAM = ADDR(.boot_bss);
    .boot_bss (NOLOAD) : SUBALIGN(16)
    {
        FILL(0x00000000);
        boot_BSS_START = .;
        build/asm/data/main.bss.o(.bss);
        build/asm/handwritten.o(.bss);
        . = ALIGN(., 16);
        boot_BSS_END = .;
        boot_BSS_SIZE = ABSOLUTE(boot_BSS_END - boot_BSS_START);
    }
    __romPos += SIZEOF(.boot);
    __romPos = ALIGN(__romPos, 16);
    . = ALIGN(., 16);
    boot_ROM_END = __romPos;
    boot_VRAM_END = .;

    /DISCARD/ :
    {
        *(*);
    }
}
```

This example shows the structure of a linker script with a header segment and a code segment (with text, data, rodata, and bss sections).

Sources: [test/basic_app/expected/basic_app.ld:1-80]()

## Relationship to Other Splat Components

The linker script generation feature interacts with other components of splat:

```mermaid
flowchart TD
    YAMLConfig["YAML Configuration"]
    SegmentDefs["Segment Definitions"]
    SymbolsManager["Symbols Manager"]
    DisassemblyEngine["Disassembly Engine"]
    SplitEngine["Split Engine"]
    LinkerGen["Linker Script Generator"]
    BuildSystem["External Build System"]
    
    YAMLConfig --> SegmentDefs
    YAMLConfig --> LinkerGen
    SegmentDefs --> SymbolsManager
    SymbolsManager --> DisassemblyEngine
    DisassemblyEngine --> SplitEngine
    SegmentDefs --> SplitEngine
    SegmentDefs --> LinkerGen
    SplitEngine -->|"Generated Files\n.s, .c, .data.s"| BuildSystem
    LinkerGen -->|".ld file"| BuildSystem
    BuildSystem -->|"Compiled Objects\n.o files"| BuildSystem
    BuildSystem -->|"Final Binary"| BuildSystem
```

The linker script generator uses information from the segment definitions to create the linker script, which is then used by the external build system along with the generated source files to produce the final binary.

Sources: [src/splat/util/options.py:98-145](), [test/basic_app/splat.yaml:1-44]()

## Conclusion

Linker script generation is a critical component of the splat tool that ensures accurate memory layout in the rebuilt binary. By automatically creating linker scripts based on segment definitions and configuration options, splat reduces the manual effort required in decompilation projects and helps ensure that the rebuilt binary matches the original.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides information for developers who want to contribute to or extend the splat binary splitting tool. It covers the development environment setup, project structure, testing, and extension points. For information about using splat in your projects, see [Overview](#1) and [Getting Started](#1.2).

## Setting Up a Development Environment

Splat requires Python 3.9 or higher. You can set up a development environment using the following steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/ethteck/splat.git
   cd splat
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

This will install splat in development mode with all required dependencies, including:
- Core dependencies: PyYAML, pylibyaml, tqdm, intervaltree, colorama
- MIPS-specific dependencies: spimdisasm, rabbitizer, pygfxd, n64img, crunch64
- Development tools: mypy, black, types-PyYAML, types-colorama

Sources: [pyproject.toml:8-35]()

## Project Structure

Splat follows a modular architecture that separates concerns into different components.

```mermaid
graph TD
    subgraph "Core Components"
        SRC["src/splat"]
        UTIL["splat.util"]
        SEGTYPE["splat.segtypes"]
        PLATFORM["splat.platforms"]
        DISASM["splat.disassembler"]
        SCRIPTS["splat.scripts"]
    end

    SRC --> UTIL
    SRC --> SEGTYPE
    SRC --> PLATFORM
    SRC --> DISASM
    SRC --> SCRIPTS

    SCRIPTS --> SPLIT["split.py"]
    SCRIPTS --> CONFIG["create_config.py"]

    UTIL --> OPTIONS["options.py"]
    UTIL --> SYMBOLS["symbols.py"]
    UTIL --> CONF["conf.py"]

    SEGTYPE --> SEG_COMMON["common"]
    SEGTYPE --> SEG_N64["n64"]
    SEGTYPE --> SEG_PSX["psx"]
    SEGTYPE --> SEG_PS2["ps2"]
    SEGTYPE --> SEG_PSP["psp"]

    SEG_COMMON --> CODE["code.py"]
    SEG_COMMON --> DATA["data.py"]
    SEG_COMMON --> RODATA["rodata.py"]
    SEG_COMMON --> BSS["bss.py"]

    PLATFORM --> N64["n64.py"]
    PLATFORM --> PSX["psx.py"]
    PLATFORM --> PS2["ps2.py"]
    PLATFORM --> PSP["psp.py"]

    DISASM --> SPIMDISASM["spimdisasm_disassembler.py"]

    subgraph "External Dependencies"
        SPIMDISASM_LIB["spimdisasm"]
        RABBITIZER["rabbitizer"]
        N64IMG["n64img"]
        CRUNCH64["crunch64"]
    end

    SPIMDISASM --> SPIMDISASM_LIB
    DISASM --> RABBITIZER
    SEG_N64 --> N64IMG
    SEG_N64 --> CRUNCH64
```

Sources: [pyproject.toml:13-28]()

### Key Components

- **splat.util**: Contains utility functions and configuration management.
- **splat.segtypes**: Defines different segment types for handling various parts of the binary.
- **splat.platforms**: Platform-specific code for different gaming systems.
- **splat.disassembler**: Handles disassembly of code segments.
- **splat.scripts**: Contains entry points like split.py and create_config.py.

## Extension Points

Splat is designed to be extensible through various mechanisms. The two main extension points are custom segment types and platform support.

### Creating Custom Segment Types

Custom segment types allow you to handle specialized data formats or processing requirements.

```mermaid
classDiagram
    class Segment {
        +type: str
        +rom_start: int
        +rom_end: int
        +vram_start: int
        +split()
        +scan()
        +get_linker_entries()
    }
    
    class CommonSegment {
        +name: str
        +get_path()
    }
    
    class CustomSegment {
        +custom_property: any
        +custom_method()
    }
    
    Segment <|-- CommonSegment
    CommonSegment <|-- CustomSegment
    
    note for CustomSegment "Extend from appropriate base\nclass for your segment type"
```

To create a custom segment type:

1. Identify the appropriate base class to extend:
   - For general segments: `splat.segtypes.common.segment.Segment`
   - For code-related segments: `splat.segtypes.common.code.CommonSegCode`
   - For data-related segments: `splat.segtypes.common.data.CommonSegData`

2. Implement required methods:
   - `split()`: Generate output files
   - `scan()`: Analyze the segment before splitting
   - `get_linker_entries()`: Generate linker script entries

3. Register your segment type by placing it in the correct directory structure:
   - Platform-specific: `segtypes/<platform>/<type>.py`
   - Common: `segtypes/common/<type>.py`

Example directory structure:
```
segtypes/
├── common/
│   ├── segment.py
│   ├── code.py
│   └── data.py
├── n64/
│   ├── gfx.py
│   └── custom_segment.py
```

### Supporting New Platforms

Platform support in splat is modular, allowing for the addition of new gaming systems.

```mermaid
classDiagram
    class Platform {
        +name: str
        +process_segment_type()
        +create_segments()
        +get_default_options()
    }
    
    class N64Platform {
        +endianness: "big"
        +n64_specific_method()
    }
    
    class NewPlatform {
        +endianness: "little"|"big"
        +platform_specific_method()
    }
    
    Platform <|-- N64Platform
    Platform <|-- NewPlatform
```

To add support for a new platform:

1. Create a new platform class in `splat.platforms`
2. Implement platform-specific segment types in `splat.segtypes.<platform>`
3. Add any specialized disassembly logic needed for the platform

Sources: [CHANGELOG.md:330-367]()

## Testing

Testing your changes to splat is essential to ensure they work correctly and don't break existing functionality.

### Manual Testing

For testing your changes:

1. Create a test configuration file (YAML)
2. Prepare a small test binary
3. Run splat with your test configuration
4. Verify the output

Basic testing command:
```bash
python -m splat split path/to/config.yaml --rom path/to/binary
```

### Automated Testing

The splat project uses Continuous Integration (CI) to automatically test changes:

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Pipeline"]
    CI --> LINT["Linting (black, mypy)"]
    CI --> TEST["Run Tests"]
    CI --> CROSS["Cross-Platform Testing<br>Linux, Windows, MacOS"]
    
    LINT --> RESULT["Pass/Fail"]
    TEST --> RESULT
    CROSS --> RESULT
    
    RESULT --> MERGE["Ready to Merge"]
```

The CI system tests:
- Code formatting and type checking
- Compatibility across multiple operating systems
- Basic functionality tests

Sources: [CHANGELOG.md:14]()

## Extending Splat

When building extensions for splat, there are a few key considerations:

### Import Paths

Since splat can be used both as a Python package and as a submodule/subrepo, import paths need to be handled carefully:

For package installation:
```python
from splat.util import options
from splat.segtypes.common.segment import Segment
```

For submodule/subrepo usage:
```python
from ...util import options
from ..common.segment import Segment
```

Sources: [CHANGELOG.md:332-367]()

### Symbol Management

When working with symbols:

- Symbol attributes can be set in `symbol_addrs.txt`
- The `Symbol` class in `splat.util.symbols` handles symbol management
- Symbols can have attributes like `type`, `rom`, `size`, `visibility`, etc.

### Versioning

Splat follows semantic versioning:
- Major version: Breaking changes
- Minor version: New features without breaking changes
- Patch version: Bug fixes and small changes

When making changes that affect the API, make sure to document them appropriately.

Sources: [CHANGELOG.md:1-5]()

## Conclusion

Contributing to splat involves understanding its modular architecture and extension points. By following the guidelines in this document, you can effectively develop and test changes to splat, whether you're fixing bugs, adding features, or supporting new platforms.

For more information about specific components, see [Package Structure](#8.2).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.py](test.py)
- [test/basic_app/expected/.splache](test/basic_app/expected/.splache)
- [test/basic_app/expected/asm/data/main.bss.s](test/basic_app/expected/asm/data/main.bss.s)
- [test/basic_app/expected/asm/data/main.data.s](test/basic_app/expected/asm/data/main.data.s)
- [test/basic_app/expected/asm/handwritten.s](test/basic_app/expected/asm/handwritten.s)
- [test/basic_app/expected/asm/nonmatchings/main/D_80000510.s](test/basic_app/expected/asm/nonmatchings/main/D_80000510.s)
- [test/basic_app/expected/asm/nonmatchings/main/func_80000400.s](test/basic_app/expected/asm/nonmatchings/main/func_80000400.s)
- [test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s](test/basic_app/expected/asm/nonmatchings/main/func_800004A0.s)
- [test/basic_app/expected/basic_app.ld](test/basic_app/expected/basic_app.ld)
- [test/basic_app/splat.yaml](test/basic_app/splat.yaml)

</details>



This page documents the testing infrastructure and processes for the splat tool. It explains how to run tests, understand the test architecture, and add new tests when contributing to splat development.

## Overview

Splat includes a test suite that verifies the correctness of its core functionality, ensuring that changes don't break existing features. The test infrastructure primarily uses Python's built-in `unittest` framework and focuses on validating the binary splitting process by comparing actual outputs against expected reference files.

```mermaid
flowchart TD
    A["Test Runner (unittest)"] --> B["Test Cases"]
    B --> C["Basic App Test"]
    B --> D["Unit Tests"]
    C --> E["Run splat on test binary"]
    E --> F["Compare with expected output"]
    D --> G["Symbol Tests"]
    D --> H["Segment Type Tests"]
    D --> I["Context Init Tests"]
```

Sources: [test.py:1-20]()

## Test Infrastructure

The test infrastructure consists of the following components:

1. **Main Test File**: The `test.py` file in the root directory contains all test cases.
2. **Test Fixtures**: The `test/basic_app` directory contains test fixtures including:
   - A sample binary
   - Configuration file (`splat.yaml`)
   - Expected output files after running splat (in the `expected` directory)

The `Testing` class in `test.py` extends `unittest.TestCase` and provides helper methods for comparing files and directories:

| Method | Purpose |
|--------|---------|
| `compare_files` | Compares two files line by line |
| `get_same_files` | Recursively collects files that are identical between two directories |
| `get_diff_files` | Recursively collects files that differ between two directories |
| `get_left_only_files` | Recursively collects files that exist only in the left directory |
| `get_right_only_files` | Recursively collects files that exist only in the right directory |

```mermaid
classDiagram
    class "unittest.TestCase" {
        +setUp()
        +tearDown()
        +assertEqual()
        +assertListEqual()
        +...()
    }
    
    class "Testing" {
        +compare_files(test_path, ref_path)
        +get_same_files(dcmp, out)
        +get_diff_files(dcmp, out)
        +get_left_only_files(dcmp, out)
        +get_right_only_files(dcmp, out)
        +test_basic_app()
    }
    
    class "Symbols" {
        +test_check_valid_type()
        +test_add_symbol_to_spim_segment()
        +test_add_symbol_to_spim_section()
        +test_create_symbol_from_spim_symbol()
    }
    
    class "Rodata" {
        +test_disassemble_data()
        +test_get_possible_text_subsegment_for_symbol()
    }
    
    class "Bss" {
        +test_disassemble_data()
    }
    
    class "SymbolsInitialize" {
        +test_attrs()
        +test_boolean_attrs()
        +test_ignore()
    }
    
    class "InitializeSpimContext" {
        +test_overlay()
        +test_global()
    }
    
    "unittest.TestCase" <|-- "Testing"
    "unittest.TestCase" <|-- "Symbols"
    "unittest.TestCase" <|-- "Rodata"
    "unittest.TestCase" <|-- "Bss"
    "unittest.TestCase" <|-- "SymbolsInitialize"
    "unittest.TestCase" <|-- "InitializeSpimContext"
```

Sources: [test.py:19-55]()

## Running Tests

To run the tests, use the Python unittest module from the root directory of the splat repository:

```
python -m unittest test.py
```

You can also run a specific test class or method:

```
python -m unittest test.Testing
python -m unittest test.Testing.test_basic_app
```

When running tests, the output will indicate which tests passed and which failed. For failed tests, the system provides detailed information about the differences between expected and actual outputs.

Sources: [test.py:519-520]()

## Test Cases

### Basic App Test

The main integration test is `test_basic_app`, which:

1. Runs splat on a test configuration file (`test/basic_app/splat.yaml`)
2. Compares the generated output with reference files in `test/basic_app/expected`
3. Reports any differences in file content or structure

```mermaid
flowchart LR
    A["test_basic_app()"] --> B["Run splat with test/basic_app/splat.yaml"]
    B --> C["Compare directories using filecmp.dircmp"]
    C --> D["Collect same files"]
    C --> E["Collect different files"]
    C --> F["Collect left-only files"]
    C --> G["Collect right-only files"]
    E --> H["Display differences for debugging"]
    H --> I["Assert no differences exist"]
```

The test passes if the generated output exactly matches the expected output. If there are differences, the test will fail and print a diff of the changed files.

Sources: [test.py:56-98](), [test/basic_app/splat.yaml:1-43](), [test/basic_app/expected/.splache:1-6]()

### Unit Tests

In addition to the integration test, the test file contains several unit test classes that test specific components of splat:

1. **Symbols Tests**: Test symbol management functions (validation, creation, manipulation)
2. **Rodata Tests**: Test read-only data segment handling
3. **Bss Tests**: Test BSS segment handling
4. **SymbolsInitialize Tests**: Test symbol initialization and attribute handling
5. **InitializeSpimContext Tests**: Test SPIM context initialization for different scenarios

Each test class focuses on a specific aspect of the codebase and tests various edge cases and functionality.

#### Symbol Tests

The `Symbols` class tests symbol-related functionality including:

- Validating symbol types
- Adding symbols to SPIM segments and sections
- Creating symbols from SPIM symbols

It verifies that symbols are correctly processed and converted between splat's internal representation and SPIM's representation.

Sources: [test.py:135-226]()

#### Segment Type Tests

Several test classes focus on specific segment types:

- **Rodata**: Tests for read-only data segments
- **Bss**: Tests for BSS segments

These tests verify that segments correctly process binary data and generate the appropriate disassembly.

Sources: [test.py:239-347]()

#### Initialization Tests

The `SymbolsInitialize` and `InitializeSpimContext` classes test the initialization process:

- Symbol attribute parsing from symbol address files
- Handling of boolean attributes
- Overlay segment initialization
- Global segment settings

These tests ensure that the configuration is correctly parsed and applied to the splat environment.

Sources: [test.py:349-517]()

## Test Fixtures

The test fixtures in the `test/basic_app` directory provide a controlled environment for testing splat's functionality:

1. **Configuration**: `test/basic_app/splat.yaml` defines a simple splat configuration
2. **Expected Output**: The `test/basic_app/expected` directory contains reference files that should be produced by splat
3. **Cache**: `.splache` contains cached information for faster processing

The test configuration includes various segment types (code, data, rodata, bss) to test different aspects of splat's functionality.

```mermaid
flowchart TD
    A["test/basic_app/"] --> B["splat.yaml"]
    A --> C["expected/"]
    C --> D[".splache"]
    C --> E["basic_app.ld"]
    C --> F["asm/"]
    F --> G["data/*.s"]
    F --> H["nonmatchings/*.s"]
    F --> I["handwritten.s"]
```

Sources: [test/basic_app/splat.yaml:1-43](), [test/basic_app/expected/basic_app.ld:1-81](), [test/basic_app/expected/asm/data/main.data.s:1-14](), [test/basic_app/expected/asm/handwritten.s:1-16](), [test/basic_app/expected/asm/nonmatchings/main/func_80000400.s:1-70]()

## Adding New Tests

When adding new features to splat, you should also add corresponding tests. Here are guidelines for adding new tests:

1. **Unit Tests**: For testing individual functions or components, add new test methods to an existing test class or create a new test class if appropriate.

2. **Test Fixtures**: If your feature requires testing with a specific binary or configuration:
   - Add necessary test files to a subdirectory under `test/`
   - Create expected output files that represent the correct results
   - Write a test method that runs splat with your configuration and compares the output with the expected files

3. **Test Case Structure**: Follow the existing pattern of using the `unittest` framework:
   - Extend `unittest.TestCase`
   - Use assertion methods to verify results
   - Include setup and teardown if necessary
   - Make tests independent and idempotent

4. **Test Environment**: Ensure your tests work in a clean environment:
   - Reset global state where necessary
   - Clean up any generated files after tests
   - Use the provided helper methods for file comparison

Sources: [test.py:19-55](), [test.py:56-98]()

## Best Practices

1. **Make Tests Deterministic**: Ensure tests produce the same results on each run
2. **Test Edge Cases**: Include tests for boundary conditions and error handling
3. **Keep Tests Fast**: Minimize dependencies and file I/O when possible
4. **Use Helper Methods**: Leverage the existing helper methods for file comparison
5. **Test in Isolation**: Each test should be independent of others
6. **Document Test Purpose**: Include comments explaining what each test is verifying

Sources: [test.py:19-98]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [src/splat/__init__.py](src/splat/__init__.py)
- [src/splat/disassembler/spimdisasm_disassembler.py](src/splat/disassembler/spimdisasm_disassembler.py)
- [src/splat/util/compiler.py](src/splat/util/compiler.py)

</details>



This page documents the internal structure of the splat package, explaining how the codebase is organized and how different components interact with each other. For information about how to use splat's features, see [Core Concepts](#2) and [Configuration](#3).

## Overview

The splat package is organized into several major modules, each responsible for a distinct part of the binary splitting functionality. The top-level package structure follows a modular design that separates concerns like platform handling, segment type implementations, and utility functions.

```mermaid
graph TD
    splat["splat (main package)"] --> util["util (utility functions)"]
    splat --> disassembler["disassembler (binary code analysis)"]
    splat --> platforms["platforms (platform-specific code)"]
    splat --> segtypes["segtypes (segment handling)"]
    splat --> scripts["scripts (CLI commands)"]
```

Sources: [src/splat/__init__.py:6-12]()

## Main Package Components

### util Module

The `util` module provides utility functions and common code used throughout the splat package. This includes configuration handling, symbol management, and compiler options.

Key components in this module include:

- **options.py**: Manages global configuration options
- **symbols.py**: Handles symbol parsing and management
- **conf.py**: Configuration file loading and processing
- **compiler.py**: Contains compiler-specific settings and configurations

```mermaid
classDiagram
    class compiler {
        +Compiler GCC
        +Compiler SN64
        +Compiler IDO
        +Compiler KMC
        +Compiler EGCS
        +Compiler PSYQ
        +Compiler MWCCPS2
        +Compiler EEGCC
        +for_name(name) Compiler
    }
    
    class Compiler {
        +name: str
        +asm_function_macro: str
        +asm_function_alt_macro: str
        +asm_jtbl_label_macro: str 
        +asm_data_macro: str
        +asm_end_label: str
        +asm_ehtable_label_macro: str
        +c_newline: str
        +asm_inc_header: str
        +asm_emit_size_directive: Optional[bool]
        +j_as_branch: bool
    }
```

Sources: [src/splat/util/compiler.py:1-78]()

### disassembler Module

The `disassembler` module handles the disassembly of binary code. It primarily integrates with external libraries like `spimdisasm` and `rabbitizer` to provide disassembly functionality.

The main component is the `SpimdisasmDisassembler` class, which configures and uses spimdisasm for disassembly operations:

```mermaid
classDiagram
    class Disassembler {
        <<abstract>>
        +configure()
        +check_version()
        +known_types()
    }
    
    class SpimdisasmDisassembler {
        +SPIMDISASM_MIN: tuple
        +configure()
        +check_version(skip_version_check, splat_version)
        +known_types() Set[str]
    }
    
    Disassembler <|-- SpimdisasmDisassembler
```

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:1-133]()

### platforms Module

The `platforms` module contains platform-specific code for different console platforms supported by splat, including:

- Nintendo 64 (N64)
- PlayStation (PSX)
- PlayStation 2 (PS2)
- PlayStation Portable (PSP)

Each platform implementation provides specialized handling for the unique aspects of that console's binaries and architecture.

### segtypes Module

The `segtypes` module defines different segment types for binary splitting. The base `Segment` class provides common functionality, with specialized segment type implementations for various types of data:

```mermaid
classDiagram
    class Segment {
        +type: str
        +rom_start: int
        +rom_end: int
        +vram_start: int
        +scan()
        +split()
        +get_linker_entries()
    }
    
    class CommonSegment {
        +common implementation details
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
    
    Segment <|-- CommonSegment
    CommonSegment <|-- CommonSegCode
    CommonSegment <|-- CommonSegData
    CommonSegData <|-- CommonSegRodata
    CommonSegData <|-- CommonSegBss
    CommonSegment <|-- CommonSegC
```

Sources: System overview diagrams provided

### scripts Module

The `scripts` module contains the command-line interface scripts for splat:

- **split.py**: The main binary splitting script
- **create_config.py**: Generates configuration files for splitting

## Package Dependencies

Splat relies on several external libraries to provide its functionality:

| Dependency | Purpose |
|------------|---------|
| spimdisasm | MIPS disassembly engine (version 1.33.0+) |
| rabbitizer | MIPS instruction processing |
| PyYAML/pylibyaml | YAML configuration processing |
| n64img | N64 image processing |
| crunch64 | Compression utilities |
| intervaltree | Range management |
| tqdm | Progress bars |
| pygfxd | Graphics data processing |

```mermaid
graph LR
    splat["splat package"] --> spimdisasm["spimdisasm ≥1.33.0"]
    splat --> rabbitizer["rabbitizer ≥1.10.0"]
    splat --> n64img["n64img ≥0.1.4"]
    splat --> crunch64["crunch64 ≥0.2.0"]
    splat --> PyYAML["PyYAML/pylibyaml"]
    splat --> intervaltree["intervaltree"]
    splat --> tqdm["tqdm"]
    splat --> pygfxd["pygfxd"]
```

Sources: [requirements.txt:1-11]()

## Inter-Module Relationships

The modules work together to provide the binary splitting functionality:

```mermaid
flowchart TB
    subgraph "splat Package"
        scripts["scripts module"] --> util["util module"]
        scripts --> segtypes["segtypes module"]
        
        segtypes --> disassembler["disassembler module"]
        segtypes --> platforms["platforms module"]
        segtypes --> util
        
        platforms --> util
        platforms --> disassembler
        
        disassembler --> util
    end
    
    subgraph "External Dependencies"
        disassembler --> spimdisasm["spimdisasm library"]
        disassembler --> rabbitizer["rabbitizer library"]
        segtypes --> n64img["n64img library"]
        segtypes --> crunch64["crunch64 library"]
    end
    
    util --> PyYAML["PyYAML library"]
```

Sources: System overview diagrams provided, [src/splat/__init__.py:6-12]()

## Disassembler Configuration Details

The `SpimdisasmDisassembler` class in the disassembler module configures the external spimdisasm library with various options based on the global splat configuration. This includes settings for:

- Endianness configuration
- Register naming conventions
- Output formatting options
- Compiler-specific behavior 
- String detection sensitivity

```mermaid
flowchart TD
    opts["splat.util.options.opts"] --> disassembler["SpimdisasmDisassembler"]
    disassembler --> configure["configure()"]
    
    configure --> spimdisasm_config["spimdisasm.common.GlobalConfig"]
    configure --> rabbitizer_config["rabbitizer.config"]
    
    spimdisasm_config --> endian["ENDIAN"]
    spimdisasm_config --> compiler["COMPILER"]
    spimdisasm_config --> labels["ASM_TEXT_LABEL, etc."]
    spimdisasm_config --> string_guesser["RODATA_STRING_GUESSER_LEVEL"]
    
    rabbitizer_config --> register_names["regNames_gprAbiNames"]
    rabbitizer_config --> mnemonic_format["misc_opcodeLJust"]
```

Sources: [src/splat/disassembler/spimdisasm_disassembler.py:12-122]()

## Compiler Support

The `util.compiler` module defines several compiler classes that represent different compiler toolchains supported by splat:

| Compiler | Description | Notable Features |
|----------|-------------|------------------|
| GCC | GNU Compiler Collection | Uses `.set noat` and `.set noreorder` |
| SN64 | SN Systems N64 compiler | Uses `.globl` for labels, CRLF line endings |
| IDO | SGI IDO compiler | Common N64 compiler |
| KMC | Probably Kinetix MIPS C compiler | Treats J as branch |
| EGCS | Experimental GNU Compiler System | Used by iQue |
| PSYQ | Sony PlayStation SDK compiler | Used for PS1 games |
| MWCCPS2 | Metrowerks CodeWarrior for PS2 | Used for PS2 games |
| EEGCC | GCC targeting PS2's Emotion Engine | Used for PS2 games |

Each compiler has specific settings that affect how assembly code is generated and formatted.

Sources: [src/splat/util/compiler.py:20-73]()

## Conclusion

The splat package follows a modular design with clear separation of concerns between components. This organization allows for:

1. Platform-specific code to be isolated in the platforms module
2. Different segment types to be defined in the segtypes module
3. Generic utility functions to be shared via the util module
4. Integration with external libraries like spimdisasm for specialized tasks

This structure makes it easier to maintain and extend the codebase, particularly when adding support for new platforms or segment types.