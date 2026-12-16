# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esp32_image_parser.py](esp32_image_parser.py)

</details>



## Purpose and Scope

The ESP32 Image Parser is a comprehensive firmware analysis toolkit designed to parse, extract, and convert ESP32 flash memory images into standard debugging formats. This toolkit enables reverse engineering, firmware analysis, and debugging workflows by bridging the gap between ESP32's proprietary binary formats and standard development tools.

This document provides a high-level overview of the system architecture, core capabilities, and integration patterns. For detailed usage instructions, see [Command Line Interface](#3). For technical implementation details of individual components, see [System Architecture](#4).

## System Architecture Overview

The ESP32 Image Parser follows a modular architecture centered around the main CLI tool `esp32_image_parser.py`, which orchestrates specialized parsing modules and integrates with external tools from the Espressif ecosystem.

### Core System Components

```mermaid
graph TB
    subgraph "Main Entry Point"
        A[esp32_image_parser.py] --> B["main()"]
        B --> C["argparse"]
        C --> D["Action Dispatcher"]
    end
    
    subgraph "Action Handlers"
        D --> E["show_partitions"]
        D --> F["dump_partition"]
        D --> G["create_elf"]
        D --> H["dump_nvs"]
    end
    
    subgraph "Core Modules"
        I[esp32_firmware_reader.py]
        J[read_nvs.py]
        I --> K["read_partition_table()"]
        I --> L["dump_bytes()"]
        J --> M["read_nvs_pages()"]
    end
    
    subgraph "External Dependencies"
        N[esptool]
        O[makeelf]
        P[hexdump]
        N --> Q["LoadFirmwareImage"]
        O --> R["ELF"]
    end
    
    E --> K
    F --> L
    G --> Q
    G --> R
    H --> M
    
    G --> S["image2elf()"]
    S --> T["add_elf_symbols()"]
```

**Core System Components Integration**

Sources: [esp32_image_parser.py:1-282](), [README.md:1-41]()

### Data Processing Pipeline

The system implements a multi-stage data processing pipeline that transforms ESP32 proprietary formats into standard analysis formats:

```mermaid
flowchart TD
    A["ESP32 Flash Image"] --> B["esp32_image_parser.py"]
    B --> C{"args.action"}
    
    C -->|"show_partitions"| D["read_partition_table()"]
    D --> E["Partition Table Display"]
    
    C -->|"dump_partition"| F["dump_bytes()"]
    F --> G["Raw Binary Files"]
    
    C -->|"create_elf"| H["Multi-Stage ELF Creation"]
    H --> I["dump_bytes() for app partition"]
    I --> J["LoadFirmwareImage()"]
    J --> K["image2elf()"]
    K --> L["add_elf_symbols()"]
    L --> M["ELF Executable"]
    
    C -->|"dump_nvs"| N["dump_bytes() for NVS"]
    N --> O["read_nvs_pages()"]
    O --> P["JSON/Text Output"]
    
    Q["symbols_dump.txt"] --> L
    R["Partition Table at 0x8000"] --> D
    S["NVS Binary Structure"] --> O
```

**ESP32 Data Processing Pipeline**

Sources: [esp32_image_parser.py:215-281](), [esp32_image_parser.py:40-186]()

## Core Capabilities Matrix

The toolkit provides four primary capabilities, each targeting different aspects of ESP32 firmware analysis:

| Capability | Input Format | Processing Module | Output Format | Primary Use Case |
|------------|--------------|-------------------|---------------|------------------|
| **Partition Analysis** | ESP32 Flash Image | `read_partition_table()` | Human-readable table | Flash layout exploration |
| **Binary Extraction** | ESP32 Flash Image | `dump_bytes()` | Raw binary files | Data extraction |
| **ELF Reconstruction** | App Partition | `image2elf()` + `esptool` | Standard ELF | Reverse engineering |
| **NVS Parsing** | NVS Partition | `read_nvs_pages()` | JSON/Text | Configuration analysis |

### ELF Reconstruction Process

The ELF reconstruction capability represents the most complex processing pipeline in the system, involving multiple transformation stages:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "esp32_image_parser.py"
    participant Reader as "esp32_firmware_reader.py"
    participant Esptool as "esptool.LoadFirmwareImage"
    participant Makeelf as "makeelf.elf.ELF"
    participant Symbols as "symbols_dump.txt"
    participant Output as "ELF File"
    
    CLI->>Main: "create_elf action"
    Main->>Reader: "dump_bytes() for app partition"
    Reader-->>Main: "Binary partition data"
    Main->>Esptool: "LoadFirmwareImage(filename)"
    Esptool-->>Main: "Parsed segments and entrypoint"
    Main->>Main: "image2elf() processing"
    Note over Main: "Section mapping and ELF construction"
    Main->>Makeelf: "ELF() with segments"
    Main->>Symbols: "add_elf_symbols()"
    Symbols-->>Main: "Symbol table data"
    Main->>Output: "Write ELF binary"
```

**ELF Reconstruction Sequence**

Sources: [esp32_image_parser.py:40-186](), [esp32_image_parser.py:253-264]()

## Integration Architecture

The system heavily integrates with external tools while maintaining clear separation of concerns:

### External Tool Dependencies

- **esptool**: Provides `LoadFirmwareImage` class for parsing ESP32 firmware format and memory mapping
- **makeelf**: Supplies `ELF` class for constructing standard ELF executables  
- **hexdump**: Used for binary data inspection (referenced in requirements)

### Memory Mapping and Section Translation

The `image2elf()` function implements sophisticated memory mapping logic to translate ESP32 memory regions into ELF sections:

```mermaid
graph TD
    A["ESP32 Memory Regions"] --> B["Section Mapping Logic"]
    
    B --> C["DROM → .flash.rodata"]
    B --> D["BYTE_ACCESSIBLE, DRAM, DMA → .dram0.data"]
    B --> E["IROM → .flash.text"]
    B --> F["IRAM → .iram0.vectors + .iram0.text"]
    
    G["Section Attributes"] --> H["Flags: W/A/X"]
    G --> I["Alignment: 4/16 bytes"]
    G --> J["Entry Size: 0x00"]
    
    C --> K["ELF Section Creation"]
    D --> K
    E --> K
    F --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Program Header Generation"]
    L --> M["Final ELF Binary"]
```

**Memory Mapping Translation Process**

Sources: [esp32_image_parser.py:52-127](), [esp32_image_parser.py:67-73]()

## Key Workflows

The system supports four primary workflows, each optimized for different analysis scenarios:

### 1. Flash Layout Exploration
- **Entry Point**: `show_partitions` action
- **Process**: Parse partition table at offset 0x8000
- **Output**: Human-readable partition information

### 2. Raw Data Extraction  
- **Entry Point**: `dump_partition` action
- **Process**: Extract binary data from specified partition
- **Output**: Raw binary files for further analysis

### 3. Reverse Engineering Preparation
- **Entry Point**: `create_elf` action
- **Process**: Convert app partition to debuggable ELF format
- **Output**: Standard ELF executable with symbols

### 4. Configuration Analysis
- **Entry Point**: `dump_nvs` action  
- **Process**: Parse NVS key-value storage format
- **Output**: Structured JSON or text representation

This modular architecture enables the toolkit to serve as a comprehensive bridge between ESP32's proprietary formats and standard firmware analysis workflows, supporting both automated processing and interactive debugging scenarios.

Sources: [esp32_image_parser.py:1-282](), [README.md:6-40]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation and initial setup process for the ESP32 Image Parser toolkit. It provides step-by-step instructions for installing dependencies, configuring the environment, and verifying that the system is ready for firmware analysis operations.

For information about using the installed tool, see [Command Line Interface](#3). For technical details about the external dependencies, see [External Dependencies](#5).

## Prerequisites

The ESP32 Image Parser requires Python 3.x and access to standard system tools. The system integrates with several external utilities that must be properly installed and accessible in the system PATH.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | Version 3.6+ | Core runtime environment |
| pip | Latest version | Package installation |
| System PATH | Write access | External tool integration |

### Target Platform Support

The toolkit operates on standard Unix-like environments and Windows systems that support Python package installation. The external dependencies are cross-platform compatible.

Sources: [README.md:1-41]()

## Dependency Architecture

The installation process establishes a dependency chain that connects the main parser to external tools and libraries. Understanding this relationship helps ensure proper setup.

### External Dependency Graph

```mermaid
graph TD
    A["esp32_image_parser.py"] --> B["esptool"]
    A --> C["makeelf"] 
    A --> D["hexdump"]
    A --> E["Python Standard Library"]
    
    F["requirements.txt"] --> B
    F --> C  
    F --> D
    
    B --> G["ESP32 Firmware Loading"]
    C --> H["ELF File Generation"]
    D --> I["Binary Data Inspection"]
    
    J["ESP32 Flash Images"] --> A
    A --> K["Generated ELF Files"]
    A --> L["Extracted Partitions"]
    A --> M["NVS Data Analysis"]
```

This diagram shows how the installation dependencies in `requirements.txt` enable the main parser to interact with ESP32 firmware through specialized external tools.

Sources: [requirements.txt:1-4](), [README.md:12-13]()

### Installation Flow Process

```mermaid
flowchart TD
    A["Start Installation"] --> B["Verify Python 3.6+"]
    B --> C["Clone/Download Repository"] 
    C --> D["Navigate to Project Directory"]
    D --> E["Execute pip install -r requirements.txt"]
    
    E --> F["Install esptool"]
    E --> G["Install makeelf"]
    E --> H["Install hexdump"]
    
    F --> I["Verify esptool Installation"]
    G --> J["Verify makeelf Installation"] 
    H --> K["Verify hexdump Installation"]
    
    I --> L["Test Basic Functionality"]
    J --> L
    K --> L
    
    L --> M["Installation Complete"]
    
    B --> N["Python Version Error"]
    E --> O["pip Installation Error"]
    L --> P["Verification Failed"]
```

Sources: [README.md:12-13](), [requirements.txt:1-4]()

## Installation Process

### Step 1: Environment Preparation

Ensure Python 3.6 or later is installed and accessible via the `python3` command:

```bash
python3 --version
```

Verify that `pip` is available for package installation:

```bash
pip --version
```

### Step 2: Repository Setup

Navigate to the directory containing the ESP32 Image Parser files. The repository should contain these key files:

| File | Purpose |
|------|---------|
| `esp32_image_parser.py` | Main CLI tool |
| `requirements.txt` | Dependency specifications |
| `esp32_firmware_reader.py` | Partition parsing module |
| `read_nvs.py` | NVS analysis module |

### Step 3: Dependency Installation

Execute the primary installation command from the project directory:

```bash
pip install -r requirements.txt
```

This command installs the three core external dependencies specified in [requirements.txt:1-3]():

- **esptool**: ESP32 firmware manipulation library
- **makeelf**: ELF file construction utilities  
- **hexdump**: Binary data inspection tools

### Step 4: Installation Verification

Verify that each external dependency is properly installed and accessible:

```bash
# Test esptool availability
python3 -c "import esptool; print('esptool installed successfully')"

# Test makeelf availability  
python3 -c "import makeelf; print('makeelf installed successfully')"

# Test hexdump availability (may require system-level installation)
hexdump -C /dev/null | head -1
```

### Step 5: Functional Testing

Test the main parser with a basic command to ensure the installation is complete:

```bash
python3 esp32_image_parser.py --help
```

This should display the available actions without errors, confirming that all dependencies are properly linked.

Sources: [README.md:12-13](), [requirements.txt:1-4]()

## Post-Installation Configuration

### Path Configuration

Ensure that the installed packages are accessible to the `esp32_image_parser.py` module. The parser imports and utilizes these dependencies through Python's module system as shown in the main parser implementation.

### Symbol Files Setup

For enhanced ELF generation capabilities, place any available `symbols_dump.txt` files in the project directory. These files provide symbol information that improves the quality of generated ELF files during the `create_elf` operation.

### Workspace Preparation  

Create a working directory for firmware analysis operations:

```bash
mkdir esp32_analysis
cd esp32_analysis
```

This directory will contain input firmware images and generated output files during analysis operations.

Sources: [README.md:28-31]()

## Troubleshooting Common Issues

### Dependency Resolution Problems

If `pip install` fails, try upgrading pip first:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Module Import Errors

If the main parser reports missing modules, verify the installation location matches the Python environment being used:

```bash
python3 -m pip list | grep -E "(esptool|makeelf|hexdump)"
```

### Permission Issues

On some systems, user-level installation may be required:

```bash
pip install --user -r requirements.txt
```

### System Tool Dependencies

The `hexdump` utility may require system-level installation on some platforms:

```bash
# Ubuntu/Debian
sudo apt-get install bsdmainutils

# macOS  
brew install hexdump

# Windows
# hexdump functionality provided by Python hexdump package
```

Sources: [requirements.txt:1-4]()

## Verification Checklist

After completing installation, verify these components are working:

- [ ] Python 3.6+ is accessible via `python3` command
- [ ] `pip install -r requirements.txt` executed without errors
- [ ] `esptool` module imports successfully in Python
- [ ] `makeelf` module imports successfully in Python  
- [ ] `hexdump` utility or Python package is accessible
- [ ] `python3 esp32_image_parser.py --help` displays usage information
- [ ] Working directory is prepared for analysis operations

The system is now ready for ESP32 firmware analysis operations as documented in [Command Line Interface](#3).

Sources: [README.md:1-41](), [requirements.txt:1-4]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [esp32_image_parser.py](esp32_image_parser.py)

</details>



This document covers the primary command-line interface provided by the ESP32 Image Parser toolkit through the `esp32_image_parser.py` script. The CLI serves as the main entry point for all firmware analysis operations, providing a unified interface to partition analysis, binary extraction, ELF generation, and NVS parsing capabilities.

For detailed information about the underlying parsing modules, see [System Architecture](#4). For installation and dependency setup, see [Installation and Setup](#2).

## CLI Architecture Overview

The command-line interface is implemented as a single Python script that dispatches to specialized parsing modules based on user-specified actions. The main execution flow follows a pattern of argument parsing, partition table reading, and action-specific processing.

```mermaid
graph TD
    A["main()"] --> B["argparse.ArgumentParser"]
    B --> C["args.parse_args()"]
    C --> D["open(args.input, 'rb')"]
    D --> E["read_partition_table()"]
    E --> F{"args.action"}
    F -->|"show_partitions"| G["Display partition info"]
    F -->|"dump_partition"| H["dump_partition()"]
    F -->|"create_elf"| I["image2elf()"]
    F -->|"dump_nvs"| J["read_nvs_pages()"]
    H --> K["dump_bytes()"]
    I --> L["LoadFirmwareImage()"]
    I --> M["ELF creation"]
    J --> N["NVS parsing"]
```

**Sources:** [esp32_image_parser.py:215-281]()

## Command Structure

The CLI follows a consistent pattern where users specify an action, input file, and optional parameters. All operations begin by parsing the ESP32 partition table to understand the flash layout.

```mermaid
graph LR
    A["python3 esp32_image_parser.py"] --> B["action"]
    A --> C["input_file"]
    A --> D["-partition"]
    A --> E["-output"]
    A --> F["-nvs_output_type"]
    A --> G["-v"]
    
    B --> B1["show_partitions"]
    B --> B2["dump_partition"]
    B --> B3["create_elf"]
    B --> B4["dump_nvs"]
    
    D --> D1["Partition name"]
    E --> E1["Output filename"]
    F --> F1["text | json"]
    G --> G1["Verbose mode"]
```

**Sources:** [esp32_image_parser.py:216-224]()

## Required Arguments

| Argument | Description | Values |
|----------|-------------|---------|
| `action` | Operation to perform | `show_partitions`, `dump_partition`, `create_elf`, `dump_nvs` |
| `input` | ESP32 flash image file | Path to `.bin` file |

**Sources:** [esp32_image_parser.py:218-219]()

## Optional Arguments

| Argument | Description | Default | Required For |
|----------|-------------|---------|--------------|
| `-output` | Output file name | Auto-generated | `create_elf` |
| `-partition` | Target partition name | None | `dump_partition`, `create_elf`, `dump_nvs` |
| `-nvs_output_type` | NVS output format | `text` | `dump_nvs` (optional) |
| `-v` | Enable verbose output | `False` | All actions (optional) |

**Sources:** [esp32_image_parser.py:220-223]()

## Action Execution Flow

The CLI implements a dispatch pattern where each action follows a common initialization sequence before executing action-specific logic.

```mermaid
sequenceDiagram
    participant User
    participant main as "main()"
    participant argparse as "ArgumentParser"
    participant file_io as "File I/O"
    participant reader as "esp32_firmware_reader"
    participant action as "Action Handler"
    
    User->>main: "Command line arguments"
    main->>argparse: "parse_args()"
    argparse-->>main: "Parsed arguments"
    main->>file_io: "open(args.input, 'rb')"
    file_io-->>main: "File handle"
    main->>reader: "read_partition_table(fh, verbose)"
    reader-->>main: "Partition table dict"
    main->>action: "Execute specific action"
    action-->>main: "Action results"
    main->>User: "Output/files"
```

**Sources:** [esp32_image_parser.py:225-281]()

## Partition Validation Logic

Each action that requires a partition performs validation to ensure the specified partition exists and is compatible with the requested operation.

```mermaid
graph TD
    A["Action requires partition"] --> B{"args.partition is None"}
    B -->|Yes| C["Print 'Need partition name'"]
    B -->|No| D["part_name = args.partition"]
    D --> E{"part_name in part_table"}
    E -->|No| F["Print 'Partition not found'"]
    E -->|Yes| G["part = part_table[part_name]"]
    G --> H["Action-specific validation"]
    H --> I["Execute action"]
    
    C --> J["Return/Exit"]
    F --> J
```

**Sources:** [esp32_image_parser.py:236-278]()

## Verbose Output Control

The CLI implements a verbose mode that affects output across multiple modules. The verbose flag is propagated to underlying parsing functions to control diagnostic output.

```mermaid
graph TD
    A["Verbose mode logic"] --> B{"args.action == 'show_partitions'"}
    B -->|Yes| C["verbose = True"]
    B -->|No| D{"args.v is True"}
    D -->|Yes| C
    D -->|No| E["verbose = False"]
    C --> F["read_partition_table(fh, verbose)"]
    E --> F
    F --> G["image2elf(..., verbose)"]
```

**Sources:** [esp32_image_parser.py:228-234]()

## Error Handling Patterns

The CLI implements basic error handling for common failure scenarios, with different error messages for different types of validation failures.

| Error Condition | Error Message | Location |
|-----------------|---------------|----------|
| Missing partition argument | "Need partition name" | [esp32_image_parser.py:238]() |
| Partition not found | "Partition 'X' not found." | [esp32_image_parser.py:278]() |
| Wrong partition type for ELF | "Uh oh... bad partition type. Can't convert to ELF" | [esp32_image_parser.py:256]() |
| Wrong partition type for NVS | "Uh oh... bad partition type. Can only dump NVS partition type." | [esp32_image_parser.py:267]() |
| Missing output file for ELF | "Need output file name" | [esp32_image_parser.py:259]() |

**Sources:** [esp32_image_parser.py:238](), [esp32_image_parser.py:256](), [esp32_image_parser.py:259](), [esp32_image_parser.py:267](), [esp32_image_parser.py:278]()

## Output File Naming Convention

The CLI uses a consistent naming convention for auto-generated output files when the `-output` parameter is not specified.

```mermaid
graph TD
    A["Output file naming"] --> B{"args.output specified"}
    B -->|Yes| C["Use args.output"]
    B -->|No| D{"Action type"}
    D -->|dump_partition| E["part_name + '_out.bin'"]
    D -->|create_elf| F["image_base_name() + '.elf'"]
    D -->|dump_nvs| G["part_name + '_out.bin'"]
```

**Sources:** [esp32_image_parser.py:244-246](), [esp32_image_parser.py:181]()

---

# Page: Partition Operations

# Partition Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_firmware_reader.py](esp32_firmware_reader.py)
- [esp32_image_parser.py](esp32_image_parser.py)

</details>



This document covers the partition exploration and extraction capabilities of the ESP32 Image Parser, specifically the `show_partitions` and `dump_partition` commands. These operations allow users to analyze the flash memory layout of ESP32 firmware images and extract individual partitions for further analysis.

For ELF file generation from app partitions, see [ELF Generation](#3.2). For NVS partition analysis, see [NVS Analysis](#3.3).

## Overview

The ESP32 Image Parser provides two primary partition operations:

| Command | Purpose | Output |
|---------|---------|--------|
| `show_partitions` | Display partition table information | Human-readable listing |
| `dump_partition` | Extract partition data to file | Binary data file |

Both operations rely on the partition table stored at offset `0x8000` in ESP32 flash images, which contains metadata about each partition's location, size, type, and purpose.

## Show Partitions Command

The `show_partitions` command reads and displays the partition table from an ESP32 firmware image. This provides an overview of how the flash memory is organized and what partitions are available for extraction or analysis.

### Usage

```bash
python esp32_image_parser.py show_partitions firmware.bin
```

### Output Format

The command displays each partition with the following information:
- **Label**: Partition name (e.g., `nvs`, `ota_0`, `spiffs`)
- **Offset**: Starting address in flash memory (hexadecimal)
- **Length**: Partition size in bytes
- **Type**: Numeric type with human-readable label (`APP` or `DATA`)
- **Sub Type**: Numeric subtype with descriptive label

### Partition Type Mapping

The system recognizes the following partition types:

**APP Partitions (Type 0x00)**
- `0x00`: FACTORY
- `0x10-0x1F`: OTA partitions (`ota_0` through `ota_15`)
- `0x20`: TEST

**DATA Partitions (Type 0x01)**
- `0x00`: OTA data
- `0x01`: RF calibration data
- `0x02`: WiFi configuration
- `0x04`: NVS (Non-Volatile Storage)

Sources: [esp32_image_parser.py:218](), [esp32_image_parser.py:230-234](), [esp32_firmware_reader.py:6-24](), [esp32_firmware_reader.py:30-79]()

## Dump Partition Command

The `dump_partition` command extracts the binary data from a specified partition and saves it to a file. This enables detailed analysis of individual partitions using external tools or the parser's specialized analysis commands.

### Usage

```bash
python esp32_image_parser.py dump_partition firmware.bin -partition ota_0 -output app.bin
```

### Parameters

- `firmware.bin`: Input ESP32 firmware image
- `-partition`: Name of partition to extract (must match label from partition table)
- `-output`: Output filename (optional, defaults to `{partition_name}_out.bin`)

### Implementation Flow

**Partition Operation Data Flow**
```mermaid
flowchart TD
    A["esp32_image_parser.py main()"] --> B["read_partition_table()"]
    B --> C["seek to 0x8000"]
    C --> D["parse partition entries"]
    D --> E["build partition_table dict"]
    E --> F{Action Type}
    
    F -->|"show_partitions"| G["display partition info"]
    F -->|"dump_partition"| H["validate partition exists"]
    
    H --> I["dump_partition()"]
    I --> J["dump_bytes()"]
    J --> K["seek to partition offset"]
    K --> L["read partition size bytes"]
    L --> M["write to output file"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [esp32_image_parser.py:227-252](), [esp32_image_parser.py:211-213](), [esp32_firmware_reader.py:80-87]()

## Technical Implementation

### Partition Table Parsing

The partition table parsing is implemented in the `read_partition_table()` function, which processes up to 95 partition entries starting from flash offset `0x8000`.

**Partition Table Structure Processing**
```mermaid
flowchart LR
    A["Flash Offset 0x8000"] --> B["Read 32-byte entries"]
    B --> C{Magic Bytes}
    C -->|"0xAA50"| D["Valid partition entry"]
    C -->|"0xFFFF"| E["End marker"]
    C -->|"0xEBEB"| F["MD5 checksum"]
    
    D --> G["Parse entry fields"]
    G --> H["type (1 byte)"]
    G --> I["subtype (1 byte)"]
    G --> J["offset (4 bytes)"]
    G --> K["size (4 bytes)"]
    G --> L["label (16 bytes)"]
    G --> M["flags (4 bytes)"]
    
    H --> N["partition_table dict"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Each partition entry contains:
- Magic bytes (`0xAA50`) for validation
- Type and subtype classification
- Flash offset and size information
- ASCII label (null-terminated, max 16 chars)
- Flags for additional attributes

Sources: [esp32_firmware_reader.py:30-79]()

### Binary Data Extraction

The `dump_bytes()` function handles the low-level extraction of partition data:

1. **Seek**: Position file handle at partition offset
2. **Read**: Extract specified number of bytes
3. **Write**: Save data to output file
4. **Return**: Provide filename and data for further processing

**Code Implementation Mapping**
```mermaid
graph TB
    subgraph "esp32_image_parser.py"
        A["main() line 215"]
        B["dump_partition() line 211"]
    end
    
    subgraph "esp32_firmware_reader.py"
        C["read_partition_table() line 30"]
        D["dump_bytes() line 80"]
        E["PART_TYPES dict line 6"]
        F["PART_SUBTYPES_* dicts line 11-24"]
    end
    
    A --> C
    A --> B
    B --> D
    C --> E
    C --> F
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [esp32_firmware_reader.py:80-87](), [esp32_image_parser.py:211-213]()

## Error Handling and Validation

The partition operations include several validation steps:

- **Magic byte verification**: Ensures partition table integrity
- **Partition existence check**: Validates requested partition name exists
- **Bounds checking**: Prevents reading beyond partition boundaries
- **File handle management**: Proper resource cleanup after operations

When a partition is not found, the system displays an error message and exits gracefully rather than attempting invalid operations.

Sources: [esp32_image_parser.py:248-278](), [esp32_firmware_reader.py:36-51]()

---

# Page: ELF Generation

# ELF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_image_parser.py](esp32_image_parser.py)
- [symbols_dump.txt](symbols_dump.txt)

</details>



The ELF Generation functionality converts ESP32 firmware images into standard ELF (Executable and Linkable Format) files that can be analyzed with conventional debugging and reverse engineering tools. This process transforms ESP32's proprietary firmware format into a universally recognized executable format compatible with tools like GDB, objdump, and disassemblers.

For information about other command-line actions, see [Partition Operations](#3.1) and [NVS Analysis](#3.3). For technical details about the underlying parser architecture, see [Main Parser Engine](#4.1).

## Process Overview

The ELF generation process involves extracting firmware data from an ESP32 application partition, parsing its memory segments using `esptool`, and reconstructing it as a proper ELF executable with correct section headers, program headers, and symbol information.

```mermaid
flowchart TD
    Input["ESP32 Flash Image"] --> Extract["dump_partition()"]
    Extract --> Parse["esptool.LoadFirmwareImage()"]
    Parse --> ELF["makeelf.elf.ELF()"]
    ELF --> Segments["Process Memory Segments"]
    Segments --> Sections["Create ELF Sections"]
    Sections --> Symbols["add_elf_symbols()"]
    Symbols --> Headers["Generate Program Headers"]
    Headers --> Output["Write ELF File"]
    
    SymFile["symbols_dump.txt"] --> Symbols
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
    style SymFile fill:#f9f9f9
```

**ELF Generation Workflow**

Sources: [esp32_image_parser.py:40-186](), [esp32_image_parser.py:253-264]()

## Memory Segment Mapping

The ESP32 uses specific memory regions for different types of code and data. The ELF generation process maps these hardware-specific segments to standard ELF sections using predefined mappings.

| ESP32 Segment | ELF Section | Purpose | Flags |
|---------------|-------------|---------|-------|
| `DROM` | `.flash.rodata` | Read-only data in flash | `WA` (Write, Alloc) |
| `BYTE_ACCESSIBLE, DRAM, DMA` | `.dram0.data` | RAM data section | `WA` (Write, Alloc) |
| `IROM` | `.flash.text` | Code in flash memory | `AX` (Alloc, Exec) |
| `IRAM` (first) | `.iram0.vectors` | Interrupt vectors | `AX` (Alloc, Exec) |
| `IRAM` (subsequent) | `.iram0.text` | Fast code in RAM | `AX` (Alloc, Exec) |

```mermaid
graph LR
    subgraph "ESP32 Memory Layout"
        DROM["DROM<br/>Flash ROM Data"]
        DRAM["DRAM<br/>Data RAM"]
        IROM["IROM<br/>Flash Code"]
        IRAM["IRAM<br/>Instruction RAM"]
    end
    
    subgraph "ELF Sections"
        FlashRO[".flash.rodata"]
        DramData[".dram0.data"]
        FlashText[".flash.text"]
        IramVec[".iram0.vectors"]
        IramText[".iram0.text"]
    end
    
    DROM --> FlashRO
    DRAM --> DramData
    IROM --> FlashText
    IRAM --> IramVec
    IRAM --> IramText
```

**Memory Segment to ELF Section Mapping**

Sources: [esp32_image_parser.py:53-58](), [esp32_image_parser.py:67-73](), [esp32_image_parser.py:92-103]()

## Implementation Details

### Core Conversion Function

The `image2elf()` function orchestrates the entire conversion process. It takes an ESP32 firmware file and produces a corresponding ELF executable.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main()"
    participant Convert as "image2elf()"
    participant ESP as "esptool.LoadFirmwareImage"
    participant ELF as "makeelf.elf.ELF"
    participant Sym as "add_elf_symbols()"
    
    CLI->>Main: "create_elf action"
    Main->>Convert: "image2elf(filename, output_file)"
    Convert->>ESP: "LoadFirmwareImage('esp32', filename)"
    ESP-->>Convert: "Image with segments"
    Convert->>ELF: "ELF(e_machine=EM_XTENSA)"
    ELF-->>Convert: "ELF object"
    Convert->>Convert: "Process segments → sections"
    Convert->>Sym: "add_elf_symbols(elf)"
    Sym-->>Convert: "Symbols added"
    Convert->>Convert: "Create program headers"
    Convert->>Convert: "Write ELF file"
```

**ELF Generation Sequence**

Sources: [esp32_image_parser.py:40-48](), [esp32_image_parser.py:253-264]()

### Segment Processing Logic

The conversion handles the special case where `IRAM` segments are split into vectors and text sections. The first `IRAM` segment becomes `.iram0.vectors` while subsequent ones become `.iram0.text`.

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Segment identification | Maps memory addresses to segment names using `image.ROM_LOADER.MEMORY_MAP` |
| 2 | Section name resolution | Converts ESP32 segment names to ELF section names |
| 3 | Data aggregation | Combines multiple segments into single sections when needed |
| 4 | Attribute application | Applies predefined ELF section attributes (flags, alignment, etc.) |

Sources: [esp32_image_parser.py:78-114](), [esp32_image_parser.py:117-128]()

### Symbol Integration

The `add_elf_symbols()` function reads symbol information from `symbols_dump.txt` and adds it to the ELF's symbol table. Each line in the symbol file contains symbol binding, type, size, address, and name information.

```mermaid
flowchart LR
    SymFile["symbols_dump.txt"] --> Parse["Parse symbol lines"]
    Parse --> Extract["Extract binding, type, size, address, name"]
    Extract --> Map["Map to ELF symbol constants"]
    Map --> Add["elf.append_symbol()"]
    
    subgraph "Symbol Mappings"
        BindMap["bind_map:<br/>LOCAL → STB_LOCAL<br/>GLOBAL → STB_GLOBAL"]
        TypeMap["type_map:<br/>NOTYPE → STT_NOTYPE<br/>OBJECT → STT_OBJECT<br/>FUNC → STT_FUNC<br/>FILE → STT_FILE"]
    end
    
    Map --> BindMap
    Map --> TypeMap
```

**Symbol Processing Flow**

Sources: [esp32_image_parser.py:187-203](), [symbols_dump.txt:1-889]()

### Program Header Creation

Program headers define how the ELF sections should be loaded into memory at runtime. The system creates loadable segments with appropriate permissions for each section type.

| Section | Permissions | Alignment | Type |
|---------|-------------|-----------|------|
| `.flash.rodata` | `rw` (read-write) | 0x1000 | `PT_LOAD` |
| `.dram0.data` | `rw` (read-write) | 0x1000 | `PT_LOAD` |
| `.iram0.vectors` | `rwx` (read-write-execute) | 0x1000 | `PT_LOAD` |
| `.flash.text` | `rx` (read-execute) | 0x1000 | `PT_LOAD` |

Sources: [esp32_image_parser.py:135-140](), [esp32_image_parser.py:150-176]()

## Command Line Usage

The ELF generation is triggered using the `create_elf` action:

```bash
python esp32_image_parser.py create_elf firmware.bin -partition ota_0 -output firmware.elf
```

### Prerequisites

1. **Application Partition**: Only partitions with type 0 (application) can be converted to ELF
2. **Symbol File**: `symbols_dump.txt` must be present in the working directory for symbol information
3. **Output File**: Must specify an output filename with `-output` parameter

### Validation Steps

The system performs several validation checks:

- Verifies the specified partition exists in the partition table
- Confirms the partition type is 0 (application type)
- Ensures required dependencies (`esptool`, `makeelf`) are available

Sources: [esp32_image_parser.py:253-264](), [esp32_image_parser.py:218-224]()

## Technical Specifications

### ELF Configuration

The generated ELF files use the following specifications:

- **Architecture**: `EM_XTENSA` (Tensilica Xtensa)
- **Endianness**: `ELFDATA2LSB` (Little-endian)
- **Entry Point**: Extracted from ESP32 image's entrypoint field
- **Section Alignment**: 4-16 bytes depending on section type
- **Program Header Alignment**: 0x1000 (4KB pages)

### Dependencies

| External Tool | Purpose | Usage |
|---------------|---------|-------|
| `esptool.LoadFirmwareImage` | ESP32 firmware parsing | Extracts segments and metadata |
| `makeelf.elf.ELF` | ELF file construction | Creates ELF headers and sections |
| `esp32_firmware_reader.dump_bytes` | Binary extraction | Extracts partition data from flash image |

Sources: [esp32_image_parser.py:7-10](), [esp32_image_parser.py:47-48](), [esp32_image_parser.py:261]()

---

# Page: NVS Analysis

# NVS Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_image_parser.py](esp32_image_parser.py)
- [read_nvs.py](read_nvs.py)

</details>



This document covers the Non-Volatile Storage (NVS) analysis capabilities of the ESP32 Image Parser. NVS is ESP32's key-value storage system used for storing configuration data, WiFi credentials, and application settings in flash memory. The `dump_nvs` command extracts and parses NVS partition data into human-readable formats.

For information about other command-line operations, see [Partition Operations](#3.1) and [ELF Generation](#3.2). For technical details about the NVS parser implementation, see [NVS Parser Module](#4.3).

## Command Usage

The `dump_nvs` action extracts and analyzes NVS partitions from ESP32 firmware images:

```bash
python esp32_image_parser.py dump_nvs firmware.bin -partition nvs -nvs_output_type text
python esp32_image_parser.py dump_nvs firmware.bin -partition nvs -nvs_output_type json
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `dump_nvs` | Action specifying NVS analysis operation |
| `input` | Path to ESP32 firmware image file |
| `-partition` | Name of NVS partition to analyze (e.g., "nvs") |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `-nvs_output_type` | `text` | Output format: `text` for human-readable or `json` for structured data |
| `-output` | `{partition}_out.bin` | Custom output filename for extracted partition |

Sources: [esp32_image_parser.py:218-224](), [esp32_image_parser.py:265-276]()

## NVS Data Structure Overview

The ESP32 NVS system organizes data into pages containing entries with various data types:

### NVS Data Flow

```mermaid
flowchart TD
    A["ESP32 Flash Image"] --> B["dump_nvs action"]
    B --> C["Partition Validation"]
    C --> D["dump_partition()"]
    D --> E["Binary NVS File"]
    E --> F["read_nvs_pages()"]
    F --> G["Page State Analysis"]
    G --> H["Entry State Bitmap"]
    H --> I["parse_nvs_entries()"]
    I --> J["Data Type Processing"]
    J --> K["Namespace Resolution"]
    K --> L["Text Output"]
    K --> M["JSON Output"]
```

Sources: [esp32_image_parser.py:265-276](), [read_nvs.py:195-257]()

### NVS Page Structure

```mermaid
graph TB
    subgraph "NVS Page (4096 bytes)"
        A["Page Header (32 bytes)"]
        B["Entry State Bitmap (32 bytes)"]
        C["126 Entries (32 bytes each)"]
    end
    
    subgraph "Page Header Fields"
        D["page_state: nvs_sector_states"]
        E["seq_no: Sequence Number"] 
        F["version: Page Version"]
        G["crc_32: CRC32 Checksum"]
    end
    
    subgraph "Entry Structure"
        H["ns: Namespace Index"]
        I["type: nvs_types"]
        J["span: Multi-entry Data"]
        K["chunk_index: Blob Chunks"]
        L["key: 16-byte Key Name"]
        M["data: 8-byte Value/Size"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
```

Sources: [read_nvs.py:195-257](), [read_nvs.py:29-35]()

## Data Type Support

The NVS parser handles multiple data types defined in `nvs_types`:

### Supported Data Types

| Type Code | Type Name | Description | Parser Function |
|-----------|-----------|-------------|----------------|
| `0x01` | `U8` | Unsigned 8-bit integer | `struct.unpack("<B")` |
| `0x11` | `I8` | Signed 8-bit integer | `struct.unpack("<b")` |
| `0x02` | `U16` | Unsigned 16-bit integer | `struct.unpack("<H")` |
| `0x12` | `I16` | Signed 16-bit integer | `struct.unpack("<h")` |
| `0x04` | `U32` | Unsigned 32-bit integer | `struct.unpack("<I")` |
| `0x14` | `I32` | Signed 32-bit integer | `struct.unpack("<i")` |
| `0x08` | `U64` | Unsigned 64-bit integer | Not implemented |
| `0x18` | `I64` | Signed 64-bit integer | Not implemented |
| `0x21` | `STR` | String data | Multi-entry ASCII decode |
| `0x41` | `BLOB` | Binary data | Multi-entry hexdump |
| `0x42` | `BLOB_DATA` | Blob data chunk | Multi-entry base64 |
| `0x48` | `BLOB_IDX` | Blob index metadata | Chunk management |

### Entry State Processing

Entry states are encoded in a bitmap using 2 bits per entry:

| State Code | State Name | Description |
|------------|------------|-------------|
| `3` | `Empty` | Unwritten entry slot |
| `2` | `Written` | Valid data entry |
| `0` | `Erased` | Deleted entry |

Sources: [read_nvs.py:7-21](), [read_nvs.py:23-27](), [read_nvs.py:225-236]()

## Parsing Implementation

### Entry Processing Flow

```mermaid
flowchart TD
    A["parse_nvs_entries()"] --> B["Iterate 126 Entries"]
    B --> C["Extract Entry Fields"]
    C --> D["entry_ns, entry_type, entry_span"]
    D --> E["Decode Key String"]
    E --> F["Type-Based Processing"]
    
    F --> G["U8/I8: Single Byte"]
    F --> H["U16/I16: Two Bytes"] 
    F --> I["U32/I32: Four Bytes"]
    F --> J["STR: Multi-Entry String"]
    F --> K["BLOB: Multi-Entry Binary"]
    F --> L["BLOB_IDX: Index Metadata"]
    
    G --> M["Namespace Registration"]
    H --> N["Standard Output"]
    I --> N
    J --> O["ASCII Decode"]
    K --> P["Base64 Encode"]
    L --> Q["Chunk Management"]
    
    M --> R["namespaces Dictionary"]
    N --> S["entry_data Structure"]
    O --> S
    P --> S
    Q --> S
```

### Multi-Entry Data Handling

String and blob data spans multiple entries:

```mermaid
graph LR
    A["Entry 0: Header"] --> B["entry_span = 3"]
    B --> C["Entry 1: Data Part 1"]
    C --> D["Entry 2: Data Part 2"] 
    D --> E["Combined Data"]
    E --> F["Size-Limited Extract"]
```

Sources: [read_nvs.py:39-193](), [read_nvs.py:131-143](), [read_nvs.py:145-171]()

## Output Formats

### Text Output Format

The default text format provides hierarchical display:

```
Page 0
  page state : ACTIVE
  page seq no. : 1
  page version : 1
  crc 32 : 1234567890
  
  Entry 0
  Bitmap State : Written
    Written Entry 0
      NS Index : 1
          NS : wifi
      Type : STR
      Span : 2
      Key : ssid
      String :
        Size : 12
        Data : MyNetwork
```

### JSON Output Format  

The JSON format structures all data for programmatic access:

```json
{
  "page_state": "ACTIVE",
  "page_seq_no": 1,
  "page_version": 1,
  "entries": [
    {
      "entry_state": "Written",
      "entry_ns_index": 1,
      "entry_ns": "wifi",
      "entry_type": "STR",
      "entry_key": "ssid",
      "entry_data": "MyNetwork"
    }
  ]
}
```

Sources: [esp32_image_parser.py:271-276](), [read_nvs.py:75-192]()

## Namespace Management

The NVS system uses namespaces to organize key-value pairs. Namespace entries have special handling:

- Namespace entries use `entry_ns = 0` 
- The `entry_data` contains the namespace index
- The `key` contains the namespace name
- `namespaces` dictionary maps indices to names

```mermaid
graph LR
    A["Namespace Entry"] --> B["entry_ns = 0"]
    B --> C["data = namespace_index"]  
    C --> D["key = namespace_name"]
    D --> E["namespaces[index] = name"]
    E --> F["Future Entry Resolution"]
```

Sources: [read_nvs.py:37](), [read_nvs.py:96-97](), [read_nvs.py:79-81]()

## Partition Validation

The `dump_nvs` command validates partition types before processing:

- Partition type must equal `1` (data partition)  
- Partition subtype must equal `2` (NVS partition)
- Other subtypes like `4` (encryption keys) are rejected

This ensures only valid NVS partitions are processed by the `read_nvs_pages()` function.

Sources: [esp32_image_parser.py:266-267]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_firmware_reader.py](esp32_firmware_reader.py)
- [esp32_image_parser.py](esp32_image_parser.py)
- [read_nvs.py](read_nvs.py)

</details>



This document provides a technical overview of the ESP32 Image Parser system architecture, focusing on how the core modules interact to process ESP32 firmware images and transform them into various output formats. The system serves as a bridge between ESP32's proprietary flash image formats and standard development tools.

For detailed information about individual modules, see [Main Parser Engine](#4.1), [Firmware Reader Module](#4.2), and [NVS Parser Module](#4.3). For information about external tool integration, see [External Dependencies](#5).

## Architecture Overview

The ESP32 Image Parser implements a modular architecture centered around a main dispatcher that coordinates specialized parsing modules. The system processes ESP32 flash images through multiple transformation pipelines depending on the requested operation.

**Core System Architecture**

```mermaid
graph TB
    subgraph "CLI Interface"
        main["main()"]
        argparse["argparse"]
    end
    
    subgraph "Core Orchestrator"
        image_parser["esp32_image_parser.py"]
        image2elf["image2elf()"]
        dump_partition["dump_partition()"]
        add_elf_symbols["add_elf_symbols()"]
    end
    
    subgraph "Specialized Parsers"
        firmware_reader["esp32_firmware_reader.py"]
        read_partition_table["read_partition_table()"]
        dump_bytes["dump_bytes()"]
        nvs_parser["read_nvs.py"]
        read_nvs_pages["read_nvs_pages()"]
        parse_nvs_entries["parse_nvs_entries()"]
    end
    
    subgraph "External Tools"
        LoadFirmwareImage["esptool.LoadFirmwareImage"]
        makeelf_ELF["makeelf.elf.ELF"]
        hexdump["hexdump"]
    end
    
    subgraph "Data Sources"
        flash_image["ESP32 Flash Image"]
        symbols_dump["symbols_dump.txt"]
    end
    
    main --> image_parser
    image_parser --> read_partition_table
    image_parser --> dump_partition
    image_parser --> image2elf
    image_parser --> read_nvs_pages
    
    read_partition_table --> dump_bytes
    dump_partition --> dump_bytes
    image2elf --> LoadFirmwareImage
    image2elf --> makeelf_ELF
    image2elf --> add_elf_symbols
    read_nvs_pages --> parse_nvs_entries
    
    flash_image --> read_partition_table
    symbols_dump --> add_elf_symbols
    parse_nvs_entries --> hexdump
```

Sources: [esp32_image_parser.py:1-282](), [esp32_firmware_reader.py:1-88](), [read_nvs.py:1-276]()

## Data Processing Pipeline

The system implements four distinct processing pipelines, each triggered by a specific CLI action. The main dispatcher in `main()` determines the appropriate pipeline based on the `action` argument.

**Action-Based Processing Flow**

```mermaid
flowchart TD
    input["ESP32 Flash Image Input"] --> main_func["main()"]
    main_func --> read_pt["read_partition_table(fh, verbose)"]
    
    read_pt --> action_switch{"args.action"}
    
    action_switch -->|"show_partitions"| display["Display Partition Table"]
    
    action_switch -->|"dump_partition"| dp_flow["dump_partition()"]
    dp_flow --> dump_bytes_1["dump_bytes(fh, offset, size, dump_file)"]
    dump_bytes_1 --> binary_out["*.bin Output File"]
    
    action_switch -->|"create_elf"| elf_flow["ELF Creation Pipeline"]
    elf_flow --> dump_bytes_2["dump_bytes() for App Partition"]
    dump_bytes_2 --> LoadFirmwareImage_call["esptool.LoadFirmwareImage('esp32', filename)"]
    LoadFirmwareImage_call --> image2elf_process["image2elf(filename, output_file, verbose)"]
    image2elf_process --> elf_creation["makeelf.elf.ELF()"]
    elf_creation --> symbol_integration["add_elf_symbols(elf)"]
    symbol_integration --> elf_out["*.elf Output File"]
    
    action_switch -->|"dump_nvs"| nvs_flow["NVS Processing Pipeline"]
    nvs_flow --> dump_bytes_3["dump_bytes() for NVS Partition"]
    dump_bytes_3 --> read_nvs_pages_call["read_nvs_pages(fh)"]
    read_nvs_pages_call --> parse_nvs_entries_call["parse_nvs_entries(entries, bitmap)"]
    parse_nvs_entries_call --> json_text_out["JSON/Text Output"]
```

Sources: [esp32_image_parser.py:215-281](), [esp32_image_parser.py:40-186](), [read_nvs.py:195-257]()

## Core Module Interactions

The system uses a hierarchical module structure where `esp32_image_parser.py` acts as the central coordinator, delegating specialized tasks to domain-specific modules.

**Module Interaction Pattern**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "esp32_image_parser.main()"
    participant Reader as "esp32_firmware_reader"
    participant NVS as "read_nvs"
    participant External as "External Tools"
    participant FS as "File System"
    
    CLI->>Main: "Execute with action + image file"
    Main->>Reader: "read_partition_table(fh, verbose=True/False)"
    Reader->>FS: "fh.seek(0x8000), parse partition entries"
    Reader-->>Main: "partition_table dict"
    
    alt show_partitions
        Main-->>CLI: "Display partition metadata"
    else dump_partition
        Main->>Reader: "dump_bytes(fh, part['offset'], part['size'], dump_file)"
        Reader->>FS: "Extract raw partition data"
        Reader-->>Main: "Binary data written to file"
    else create_elf
        Main->>Reader: "dump_bytes() for app partition"
        Main->>External: "esptool.LoadFirmwareImage('esp32', filename)"
        Main->>External: "makeelf.elf.ELF(e_machine=EM.EM_XTENSA)"
        Main->>FS: "Load symbols_dump.txt"
        Main->>FS: "Write ELF file"
    else dump_nvs
        Main->>Reader: "dump_bytes() for NVS partition"
        Main->>NVS: "read_nvs_pages(fh)"
        NVS->>NVS: "parse_nvs_entries(entries, bitmap)"
        NVS-->>Main: "Structured NVS data"
        Main-->>CLI: "JSON/Text output"
    end
```

Sources: [esp32_image_parser.py:227-278](), [esp32_firmware_reader.py:30-79](), [read_nvs.py:195-257]()

## Data Structure Transformation

The system performs complex data transformations, particularly in the ELF creation pipeline where ESP32 firmware segments must be mapped to standard ELF sections and program headers.

**ELF Transformation Process**

```mermaid
graph TB
    subgraph "ESP32 Firmware Structure"
        esp_image["LoadFirmwareImage object"]
        segments["image.segments[]"]
        entrypoint["image.entrypoint"]
        memory_map["ROM_LOADER.MEMORY_MAP"]
    end
    
    subgraph "Section Mapping Logic"
        section_map["section_map dict"]
        sect_attr_map["sect_attr_map dict"]
        calcShFlg["calcShFlg(flags)"]
        calcPhFlg["calcPhFlg(flags)"]
    end
    
    subgraph "ELF Construction"
        elf_obj["makeelf.elf.ELF object"]
        append_section["_append_section()"]
        append_special["append_special_section()"]
        Phdr_table["Elf.Phdr_table[]"]
    end
    
    subgraph "Symbol Integration"
        symbols_file["symbols_dump.txt"]
        bind_map["bind_map dict"]
        type_map["type_map dict"]
        append_symbol["append_symbol()"]
    end
    
    esp_image --> segments
    segments --> section_map
    section_map --> sect_attr_map
    sect_attr_map --> calcShFlg
    calcShFlg --> append_section
    append_section --> elf_obj
    
    symbols_file --> bind_map
    bind_map --> type_map
    type_map --> append_symbol
    append_symbol --> elf_obj
    
    elf_obj --> Phdr_table
```

Key mappings defined in [esp32_image_parser.py:53-73]():
- `'DROM'` → `'.flash.rodata'`
- `'BYTE_ACCESSIBLE, DRAM, DMA'` → `'.dram0.data'`
- `'IROM'` → `'.flash.text'`
- `'IRAM'` → `'.iram0.vectors'` + `'.iram0.text'`

Sources: [esp32_image_parser.py:40-186](), [esp32_image_parser.py:187-203]()

## NVS Data Processing Architecture

The NVS parsing subsystem implements a specialized pipeline for processing ESP32's Non-Volatile Storage format, handling multiple data types and namespace resolution.

**NVS Processing Components**

```mermaid
graph TD
    subgraph "NVS File Structure"
        nvs_file["NVS Binary File"]
        pages["4096-byte Pages"]
        page_header["Page Header (64 bytes)"]
        entry_bitmap["Entry State Bitmap (32 bytes)"]
        entries["Entry Data (32 bytes each)"]
    end
    
    subgraph "Processing Functions"
        read_nvs_pages_func["read_nvs_pages()"]
        parse_nvs_entries_func["parse_nvs_entries()"]
        nvs_sector_states["nvs_sector_states dict"]
        nvs_types["nvs_types dict"]
        entry_state_descs["entry_state_descs dict"]
    end
    
    subgraph "Data Extraction"
        namespace_resolution["namespaces dict"]
        type_parsing["Type-specific parsing"]
        hexdump_display["hexdump() for BLOB data"]
        base64_encoding["base64.b64encode()"]
    end
    
    nvs_file --> pages
    pages --> page_header
    pages --> entry_bitmap
    pages --> entries
    
    pages --> read_nvs_pages_func
    read_nvs_pages_func --> nvs_sector_states
    entries --> parse_nvs_entries_func
    parse_nvs_entries_func --> nvs_types
    parse_nvs_entries_func --> entry_state_descs
    
    parse_nvs_entries_func --> namespace_resolution
    parse_nvs_entries_func --> type_parsing
    type_parsing --> hexdump_display
    type_parsing --> base64_encoding
```

NVS data types supported [read_nvs.py:7-21]():
- Integer types: `U8`, `I8`, `U16`, `I16`, `U32`, `I32`, `U64`, `I64`
- String type: `STR`
- Binary types: `BLOB`, `BLOB_DATA`, `BLOB_IDX`

Sources: [read_nvs.py:7-35](), [read_nvs.py:39-193](), [read_nvs.py:195-257]()

## External Tool Integration Points

The system integrates with several external tools through well-defined interfaces, maintaining separation between ESP32-specific logic and standard toolchain components.

| External Tool | Integration Point | Purpose | Key Functions Used |
|---------------|-------------------|---------|-------------------|
| `esptool` | [esp32_image_parser.py:8](), [esp32_image_parser.py:41]() | ESP32 firmware loading | `LoadFirmwareImage('esp32', filename)` |
| `makeelf` | [esp32_image_parser.py:7](), [esp32_image_parser.py:47]() | ELF file generation | `ELF()`, `_append_section()`, `append_symbol()` |
| `hexdump` | [read_nvs.py:5](), [read_nvs.py:156,170]() | Binary data visualization | `hexdump(data)` |

**External Integration Architecture**

```mermaid
graph LR
    subgraph "ESP32 Image Parser"
        main_system["esp32_image_parser.py"]
        nvs_system["read_nvs.py"]
    end
    
    subgraph "Espressif Ecosystem"
        esptool_pkg["esptool package"]
        LoadFirmwareImage_cls["LoadFirmwareImage class"]
        ROM_LOADER["ROM_LOADER.MEMORY_MAP"]
    end
    
    subgraph "ELF Toolchain"
        makeelf_pkg["makeelf package"]
        ELF_cls["elf.ELF class"]
        elf_constants["EM, SHF, PF, etc."]
    end
    
    subgraph "Standard Tools"
        hexdump_pkg["hexdump package"]
        base64_mod["base64 module"]
        struct_mod["struct module"]
    end
    
    main_system --> LoadFirmwareImage_cls
    main_system --> ELF_cls
    main_system --> elf_constants
    nvs_system --> hexdump_pkg
    nvs_system --> base64_mod
    nvs_system --> struct_mod
    
    LoadFirmwareImage_cls --> ROM_LOADER
```

Sources: [esp32_image_parser.py:7-10](), [read_nvs.py:1-5](), [requirements.txt (referenced)]()

## System Capabilities Summary

The ESP32 Image Parser provides a comprehensive transformation pipeline from proprietary ESP32 formats to industry-standard formats:

| Input Format | Processing Module | Output Format | Key Function |
|--------------|-------------------|---------------|--------------|
| ESP32 Flash Image | `esp32_firmware_reader` | Partition Table Display | `read_partition_table()` |
| ESP32 Flash Image | `esp32_firmware_reader` | Raw Binary Dumps | `dump_bytes()` |
| ESP32 App Partition | `esp32_image_parser` | Standard ELF Executable | `image2elf()` |
| ESP32 NVS Partition | `read_nvs` | Structured JSON/Text | `read_nvs_pages()` |

The architecture enables firmware analysis, reverse engineering, and integration with standard debugging tools by bridging ESP32's proprietary formats with universally supported standards like ELF and JSON.

Sources: [esp32_image_parser.py:1-282](), [esp32_firmware_reader.py:1-88](), [read_nvs.py:1-276]()

---

# Page: Main Parser Engine

# Main Parser Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_image_parser.py](esp32_image_parser.py)

</details>



This document provides technical documentation for the core `esp32_image_parser.py` module, which serves as the central orchestrator and command-line interface for the ESP32 Image Parser system. This module coordinates all parsing operations and implements the complex ELF conversion functionality.

For information about the partition parsing subsystem, see [Firmware Reader Module](#4.2). For NVS-specific parsing logic, see [NVS Parser Module](#4.3). For user-facing command documentation, see [Command Line Interface](#3).

## Core Architecture Overview

The main parser engine acts as the central dispatcher that coordinates between user commands, specialized parsing modules, and external tools. It implements the primary business logic for converting ESP32 firmware images into standard debugging formats.

```mermaid
graph TB
    subgraph "Main Parser Engine (esp32_image_parser.py)"
        A["main()"]
        B["image2elf()"]
        C["add_elf_symbols()"]
        D["dump_partition()"]
        E[Helper Functions]
    end
    
    subgraph "External Dependencies"
        F["esptool.LoadFirmwareImage"]
        G["makeelf.elf.ELF"]
        H["symbols_dump.txt"]
    end
    
    subgraph "Internal Modules"
        I["esp32_firmware_reader.read_partition_table()"]
        J["esp32_firmware_reader.dump_bytes()"]
        K["read_nvs.read_nvs_pages()"]
    end
    
    subgraph "File System"
        L["Input Flash Images"]
        M["Output ELF Files"]
        N["Binary Dumps"]
    end
    
    A --> I
    A --> D
    B --> F
    B --> G
    B --> C
    C --> H
    D --> J
    A --> K
    
    I --> L
    J --> L
    J --> N
    B --> M
    K --> N
    
    E -.-> B
    E -.-> A
```

**Core Engine Components**

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `main()` | CLI argument parsing and action dispatch | Command validation, module coordination |
| `image2elf()` | ESP32-to-ELF conversion engine | Segment processing, section mapping, ELF generation |
| `add_elf_symbols()` | Symbol table integration | Symbol parsing from external files |
| Helper Functions | ELF format utilities | Flag calculations, path processing |

Sources: [esp32_image_parser.py:215-281](), [esp32_image_parser.py:40-186](), [esp32_image_parser.py:187-204]()

## Command Processing Flow

The main parser implements a dispatch pattern where the `main()` function routes commands to appropriate handlers based on the `action` argument.

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["argparse.ArgumentParser()"]
    B --> C{"args.action"}
    
    C -->|"show_partitions"| D["read_partition_table(verbose=True)"]
    C -->|"dump_partition"| E["dump_partition()"]
    C -->|"create_elf"| F["ELF Creation Pipeline"]
    C -->|"dump_nvs"| G["NVS Processing Pipeline"]
    
    D --> H["Display Partition Table"]
    
    E --> I["dump_bytes()"]
    I --> J["Write Binary File"]
    
    F --> K["dump_partition()"]
    K --> L["image2elf()"]
    L --> M["Write ELF File"]
    
    G --> N["dump_partition()"]
    N --> O["read_nvs_pages()"]
    O --> P["JSON/Text Output"]
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
    style G fill:#f3e5f5
```

**Command Validation Logic**

The parser enforces specific constraints for different operations:

- **ELF Creation**: Requires partition type `0` (app partition) [esp32_image_parser.py:254-257]()
- **NVS Dumping**: Requires partition type `1` subtype `2` (NVS partition) [esp32_image_parser.py:266-268]()
- **Partition Operations**: Validates partition existence in partition table [esp32_image_parser.py:248-278]()

Sources: [esp32_image_parser.py:215-281](), [esp32_image_parser.py:236-278]()

## ELF Conversion Engine

The `image2elf()` function implements the core logic for converting ESP32 firmware images into standard ELF executables. This process involves complex segment mapping, section creation, and program header generation.

```mermaid
graph TB
    subgraph "image2elf() Processing Pipeline"
        A["LoadFirmwareImage('esp32', filename)"]
        B["Segment Analysis Loop"]
        C["Section Mapping"]
        D["ELF Section Creation"]
        E["Symbol Integration"]
        F["Program Header Generation"]
        G["ELF File Output"]
    end
    
    subgraph "Segment Processing"
        H["ROM_LOADER.MEMORY_MAP"]
        I["segment_name Resolution"]
        J["section_map Lookup"]
        K["Special IRAM Handling"]
    end
    
    subgraph "ELF Structure Building"
        L["sect_attr_map"]
        M["calcShFlg()"]
        N["calcPhFlg()"]
        O["Elf32_Phdr Creation"]
    end
    
    A --> B
    B --> H
    H --> I
    I --> J
    I --> K
    J --> C
    K --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    L --> D
    M --> D
    N --> F
    O --> F
```

**Section Mapping Configuration**

The engine uses predefined mappings to convert ESP32 memory segments to ELF sections:

| ESP32 Segment | ELF Section | Flags | Purpose |
|---------------|-------------|-------|---------|
| `DROM` | `.flash.rodata` | `WA` | Read-only data in flash |
| `BYTE_ACCESSIBLE, DRAM, DMA` | `.dram0.data` | `WA` | Data RAM |
| `IROM` | `.flash.text` | `AX` | Instruction code in flash |
| `IRAM` | `.iram0.vectors`, `.iram0.text` | `AX` | Instruction RAM (split) |

**IRAM Special Handling**

The engine implements special logic for IRAM segments, which are split into two ELF sections:
- First IRAM segment becomes `.iram0.vectors` 
- Subsequent IRAM segments become `.iram0.text`

This is handled by the `iram_seen` flag tracking mechanism [esp32_image_parser.py:80-99]().

Sources: [esp32_image_parser.py:40-186](), [esp32_image_parser.py:53-73](), [esp32_image_parser.py:76-128]()

## Symbol Integration System

The `add_elf_symbols()` function integrates external symbol information from `symbols_dump.txt` into the generated ELF file, enabling proper debugging and reverse engineering workflows.

```mermaid
graph LR
    A["symbols_dump.txt"] --> B["add_elf_symbols()"]
    B --> C["Symbol Line Parsing"]
    C --> D["Type/Bind Mapping"]
    D --> E["elf.append_symbol()"]
    
    subgraph "Symbol Mapping Tables"
        F["bind_map: LOCAL/GLOBAL → STB constants"]
        G["type_map: NOTYPE/OBJECT/FUNC/FILE → STT constants"]
    end
    
    subgraph "Symbol Fields"
        H["sym_name (line[7])"]
        I["sym_val (line[1], hex)"]
        J["sym_size (line[2], int)"]
        K["sym_binding (line[4])"]
        L["sym_type (line[3])"]
    end
    
    D --> F
    D --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
```

**Symbol File Format**

The parser expects `symbols_dump.txt` with space-separated fields:
- Field 1: Symbol value (hexadecimal)
- Field 2: Symbol size (decimal)  
- Field 3: Symbol type (`NOTYPE`, `OBJECT`, `FUNC`, `FILE`)
- Field 4: Symbol binding (`LOCAL`, `GLOBAL`)
- Field 7: Symbol name

All symbols are assigned to section index `0xfff1` (absolute section) [esp32_image_parser.py:202-203]().

Sources: [esp32_image_parser.py:187-204](), [esp32_image_parser.py:192-193]()

## Module Coordination Patterns

The main parser engine coordinates with specialized modules through well-defined interfaces, maintaining separation of concerns while providing unified functionality.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main()"
    participant Reader as "esp32_firmware_reader"
    participant NVS as "read_nvs"
    participant External as "esptool/makeelf"
    participant FS as "File System"
    
    CLI->>Main: "Execute with args"
    Main->>Reader: "read_partition_table(fh, verbose)"
    Reader->>FS: "Parse flash at 0x8000"
    Reader-->>Main: "partition table dict"
    
    alt create_elf action
        Main->>Reader: "dump_bytes(part_offset, part_size)"
        Reader-->>Main: "binary partition data"
        Main->>External: "LoadFirmwareImage(filename)"
        External-->>Main: "firmware image object"
        Main->>External: "ELF() constructor"
        Main->>Main: "image2elf() processing"
        Main->>FS: "write ELF file"
    else dump_nvs action
        Main->>Reader: "dump_bytes(nvs_offset, nvs_size)"
        Main->>NVS: "read_nvs_pages(dump_file)"
        NVS-->>Main: "structured NVS data"
        Main->>CLI: "JSON/text output"
    end
```

**Error Handling Strategy**

The engine implements validation at multiple levels:

1. **Argument Validation**: Required parameters checked before processing [esp32_image_parser.py:237-239]()
2. **Partition Type Validation**: Ensures compatibility between action and partition type [esp32_image_parser.py:254-257](), [esp32_image_parser.py:266-268]()
3. **File System Operations**: Handles missing symbol files gracefully [esp32_image_parser.py:189]()

**Utility Functions**

The engine provides several utility functions for ELF format handling:

| Function | Purpose | Returns |
|----------|---------|---------|
| `calcShFlg(flags)` | Convert string flags to ELF section header flags | Integer bitmask |
| `calcPhFlg(flags)` | Convert string flags to ELF program header flags | Integer bitmask |
| `image_base_name(path)` | Extract filename without extension | String |

Sources: [esp32_image_parser.py:215-281](), [esp32_image_parser.py:12-38](), [esp32_image_parser.py:211-213]()

---

# Page: Firmware Reader Module

# Firmware Reader Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_firmware_reader.py](esp32_firmware_reader.py)

</details>



This document covers the `esp32_firmware_reader.py` module, which provides low-level firmware parsing capabilities for ESP32 flash images. The module is responsible for reading partition tables, classifying partition types, and extracting binary data from specific flash regions.

For information about how this module integrates with the main parser workflow, see [Main Parser Engine](#4.1). For details about NVS-specific parsing that builds on this module's extraction capabilities, see [NVS Parser Module](#4.3).

## Core Functionality

The Firmware Reader Module serves as the foundation for ESP32 flash image analysis by providing direct access to the partition table structure and raw binary data. It operates at the lowest level of the parsing stack, handling the ESP32's proprietary partition table format located at flash offset `0x8000`.

### Firmware Reader Module Architecture

```mermaid
flowchart TD
    A["ESP32 Flash Image"] --> B["read_partition_table()"]
    B --> C["Partition Table at 0x8000"]
    C --> D["Magic Bytes Validation"]
    D --> E{"Entry Type Check"}
    
    E -->|"0xAA50"| F["Partition Entry"]
    E -->|"0xFFFF"| G["End Marker"]
    E -->|"0xEBEB"| H["MD5 Checksum"]
    
    F --> I["Parse Entry Fields"]
    I --> J["part_type classification"]
    I --> K["part_subtype classification"]
    I --> L["part_offset extraction"]
    I --> M["part_size extraction"]
    I --> N["part_label decoding"]
    
    G --> O["Return partition_table dict"]
    H --> P["Extract MD5 hash"]
    P --> C
    
    J --> Q["PART_TYPES lookup"]
    K --> R["PART_SUBTYPES_APP/DATA lookup"]
    
    Q --> S["APP or DATA classification"]
    R --> T["Subtype label assignment"]
    
    subgraph "Binary Extraction"
        U["dump_bytes()"] --> V["fh.seek(offset)"]
        V --> W["fh.read(length)"]
        W --> X["Write to output file"]
    end
    
    O --> U
```

Sources: [esp32_firmware_reader.py:30-79](), [esp32_firmware_reader.py:80-87]()

## Partition Table Parsing

The `read_partition_table()` function implements the ESP32 partition table parsing algorithm, which reads from the standardized flash offset `0x8000`. The parser handles up to 95 partitions and processes three distinct entry types.

### Partition Table Entry Structure

| Field | Size | Type | Description |
|-------|------|------|-------------|
| Magic | 2 bytes | `0xAA50` | Partition entry identifier |
| Type | 1 byte | Integer | Primary partition classification |
| Subtype | 1 byte | Integer | Secondary partition classification |
| Offset | 4 bytes | Little-endian uint32 | Flash offset in bytes |
| Size | 4 bytes | Little-endian uint32 | Partition size in bytes |
| Label | 16 bytes | ASCII string | Null-terminated partition name |
| Flags | 4 bytes | Binary | Partition-specific flags |

The parsing loop continues until it encounters an end marker (`0xFFFF`) followed by 30 bytes of `0xFF`, indicating the end of the partition table.

Sources: [esp32_firmware_reader.py:30-52](), [esp32_firmware_reader.py:53-79]()

### Partition Classification System

```mermaid
graph TD
    A["part_type"] --> B{"Type Value"}
    B -->|"0x00"| C["APP"]
    B -->|"0x01"| D["DATA"]
    B -->|"other"| E["unknown"]
    
    C --> F["PART_SUBTYPES_APP lookup"]
    D --> G["PART_SUBTYPES_DATA lookup"]
    
    F --> H{"APP Subtype"}
    H -->|"0x00"| I["FACTORY"]
    H -->|"0x20"| J["TEST"]
    H -->|"0x10-0x1F"| K["ota_0 to ota_15"]
    
    G --> L{"DATA Subtype"}
    L -->|"0x00"| M["OTA"]
    L -->|"0x01"| N["RF"]
    L -->|"0x02"| O["WIFI"]
    L -->|"0x04"| P["NVS"]
    
    subgraph "Data Structures"
        Q["PART_TYPES dict"]
        R["PART_SUBTYPES_APP dict"]
        S["PART_SUBTYPES_DATA dict"]
    end
    
    Q --> B
    R --> H
    S --> L
```

The classification system uses predefined dictionaries to map numeric type codes to human-readable labels. The `PART_SUBTYPES_APP` dictionary dynamically generates OTA partition labels for indices 0-15 using a loop construct.

Sources: [esp32_firmware_reader.py:6-24](), [esp32_firmware_reader.py:61-69]()

## Binary Data Extraction

The `dump_bytes()` function provides direct binary extraction capabilities from any flash offset. This function serves as the foundation for partition content extraction used by higher-level parsers.

### Data Extraction Process

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant D as "dump_bytes()"
    participant F as "File Handle"
    participant O as "Output File"
    
    C->>D: "dump_bytes(fh, offset, length, filename)"
    D->>F: "fh.seek(offset)"
    F-->>D: "Position set"
    D->>F: "fh.read(length)"
    F-->>D: "Binary data"
    D->>O: "open(filename, 'wb')"
    D->>O: "write(data)"
    D->>O: "close()"
    D-->>C: "Return (filename, data) tuple"
```

The function returns both the output filename and the extracted binary data as a tuple, enabling both file-based persistence and in-memory processing workflows.

Sources: [esp32_firmware_reader.py:80-87]()

## Integration Points

The Firmware Reader Module serves as a dependency for multiple system components:

### Module Integration Map

```mermaid
graph LR
    A["esp32_image_parser.py"] --> B["read_partition_table()"]
    A --> C["dump_bytes()"]
    
    B --> D["show_partitions action"]
    C --> E["dump_partition action"]
    C --> F["create_elf action"]
    C --> G["dump_nvs action"]
    
    G --> H["read_nvs.py"]
    F --> I["esptool.LoadFirmwareImage"]
    
    subgraph "Output Data"
        J["partition_table dict"]
        K["Binary files (.bin, .dump)"]
        L["In-memory binary data"]
    end
    
    B --> J
    C --> K
    C --> L
    
    J --> D
    K --> E
    L --> H
    L --> I
```

The module's `partition_table` dictionary structure contains partition metadata accessible by label name, with each entry providing type, subtype, offset, size, and flags information for downstream processing.

Sources: [esp32_firmware_reader.py:78](), [esp32_firmware_reader.py:80-87]()

## Verbose Output Support

The module includes a `print_verbose()` helper function that enables detailed parsing diagnostics when verbose mode is activated. This functionality supports debugging and development workflows by providing step-by-step parsing information including partition details, MD5 checksums, and extraction progress.

Sources: [esp32_firmware_reader.py:26-28](), [esp32_firmware_reader.py:34-76]()

---

# Page: NVS Parser Module

# NVS Parser Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [read_nvs.py](read_nvs.py)

</details>



## Purpose and Scope

The NVS Parser Module (`read_nvs.py`) provides specialized functionality for parsing and extracting data from ESP32 Non-Volatile Storage (NVS) partitions. This module handles the complex binary format used by ESP32's key-value storage system, converting raw NVS partition data into structured, human-readable information.

For information about the main parser orchestration, see [Main Parser Engine](#4.1). For details about partition extraction and binary handling, see [Firmware Reader Module](#4.2).

Sources: [read_nvs.py:1-276]()

## Architecture Overview

The NVS Parser Module operates as a standalone parsing subsystem that processes binary NVS data through a multi-layered approach:

```mermaid
graph TD
    A["read_nvs_pages()"] --> B["Page Processing Loop"]
    B --> C["Page Header Parsing"]
    B --> D["Entry State Bitmap Decoding"]
    B --> E["parse_nvs_entries()"]
    
    E --> F["Entry Loop (0-125)"]
    F --> G["Entry Header Extraction"]
    F --> H["Key Decoding"]
    F --> I["Type-Specific Data Parsing"]
    
    I --> J["U8/I8/U16/I16/U32/I32"]
    I --> K["STR"]
    I --> L["BLOB/BLOB_DATA"]
    I --> M["BLOB_IDX"]
    
    N["nvs_types"] --> I
    O["entry_state_descs"] --> F
    P["nvs_sector_states"] --> C
    Q["namespaces"] --> G
```

The module uses several global dictionaries to manage NVS format specifications and maintains a global `namespaces` dictionary for namespace resolution during parsing.

Sources: [read_nvs.py:7-35](), [read_nvs.py:195-257](), [read_nvs.py:39-193]()

## Data Structures and Constants

The module defines several critical data structures that map ESP32 NVS binary format to human-readable descriptions:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `nvs_types` | Maps type codes to type names | [read_nvs.py:7-21]() |
| `entry_state_descs` | Describes entry states (Empty/Written/Erased) | [read_nvs.py:23-27]() |
| `nvs_sector_states` | Maps sector state values to descriptions | [read_nvs.py:29-35]() |
| `namespaces` | Global namespace index to name mapping | [read_nvs.py:37]() |

### Supported Data Types

The parser supports the complete ESP32 NVS data type specification:

```mermaid
graph LR
    A["NVS Entry Types"] --> B["Integer Types"]
    A --> C["String/Blob Types"]
    A --> D["Special Types"]
    
    B --> E["U8 (0x01)"]
    B --> F["I8 (0x11)"]
    B --> G["U16 (0x02)"]
    B --> H["I16 (0x12)"]
    B --> I["U32 (0x04)"]
    B --> J["I32 (0x14)"]
    B --> K["U64 (0x08)"]
    B --> L["I64 (0x18)"]
    
    C --> M["STR (0x21)"]
    C --> N["BLOB (0x41)"]
    C --> O["BLOB_DATA (0x42)"]
    
    D --> P["BLOB_IDX (0x48)"]
    D --> Q["ANY (0xFF)"]
```

Sources: [read_nvs.py:7-21]()

## Parsing Workflow

The NVS parsing process follows a structured sequence that handles both page-level and entry-level parsing:

```mermaid
sequenceDiagram
    participant Main as "esp32_image_parser.py"
    participant Reader as "esp32_firmware_reader.py"
    participant NVS as "read_nvs.py"
    participant File as "Binary NVS Data"
    
    Main->>Reader: "dump_bytes() for NVS partition"
    Reader-->>Main: "NVS binary data"
    Main->>NVS: "read_nvs_pages(fh)"
    
    loop "For each 4KB page"
        NVS->>File: "Read page header (32 bytes)"
        NVS->>NVS: "Parse page_state, seq_no, version, crc_32"
        NVS->>File: "Read entry_state_bitmap (32 bytes)"
        NVS->>NVS: "Decode bitmap to entry states"
        
        loop "For each entry (0-125)"
            NVS->>File: "Read entry data (32 bytes)"
            NVS->>NVS: "parse_nvs_entries()"
            NVS->>NVS: "Extract key from bytes 8-24"
            NVS->>NVS: "Parse data based on entry_type"
            
            alt "Namespace entry (ns=0)"
                NVS->>NVS: "Update namespaces dict"
            else "Regular entry"
                NVS->>NVS: "Resolve namespace from index"
            end
        end
    end
    
    NVS-->>Main: "Structured page data"
```

Sources: [read_nvs.py:195-257](), [read_nvs.py:39-193]()

## Entry Processing Logic

The `parse_nvs_entries()` function implements comprehensive entry parsing with type-specific handling:

### Entry Structure Parsing

Each NVS entry follows a fixed 32-byte structure:
- Bytes 0: Namespace index (`entry_ns`)
- Byte 1: Entry type (`entry_type`)
- Byte 2: Span count (`entry_span`)
- Byte 3: Chunk index (`chunk_index`)
- Bytes 8-24: Key (null-terminated string)
- Bytes 24-32: Data payload

Sources: [read_nvs.py:51-58]()

### Type-Specific Data Extraction

The parser implements specialized handling for each NVS data type:

```mermaid
flowchart TD
    A["Entry Type Check"] --> B{"`nvs_types[entry_type]`"}
    
    B -->|"U8/I8"| C["struct.unpack 1 byte"]
    B -->|"U16/I16"| D["struct.unpack 2 bytes"]
    B -->|"U32/I32"| E["struct.unpack 4 bytes"]
    B -->|"STR"| F["Multi-entry string parsing"]
    B -->|"BLOB/BLOB_DATA"| G["Multi-entry blob parsing"]
    B -->|"BLOB_IDX"| H["Blob index metadata"]
    
    F --> I["Read size from first 2 bytes"]
    F --> J["Span multiple entries for data"]
    F --> K["Decode as ASCII string"]
    
    G --> L["Read size from first 2 bytes"]
    G --> M["Span multiple entries for data"]
    G --> N["Base64 encode binary data"]
    
    H --> O["Extract size, chunk_count, chunk_start"]
```

Sources: [read_nvs.py:93-188]()

## Page Structure Management

The NVS format organizes data into 4KB pages with specific header structures:

### Page Header Format
- Bytes 0-3: Page state (`nvs_sector_states`)
- Bytes 4-7: Sequence number
- Byte 8: Version (XOR 0xFF + 1)
- Bytes 28-31: CRC32 checksum
- Bytes 32-63: Entry state bitmap (32 bytes)

### Entry State Bitmap Decoding

The entry state bitmap uses 2 bits per entry to encode 126 possible entries per page:

```python
# Bitmap decoding logic from read_nvs.py:228-235
for entry_num in range(0, 126):
    bitnum = entry_num * 2
    byte_index = int(bitnum / 8)
    temp = entry_state_bitmap[byte_index]
    temp = temp >> (6 - (bitnum % 8))
    temp = temp & 3
    entry_state_bitmap_decoded += str(temp)
```

Sources: [read_nvs.py:205-238]()

## Namespace Resolution

The module implements dynamic namespace resolution through the global `namespaces` dictionary. When parsing entries with namespace index 0 (namespace definitions), the parser updates the mapping:

```python
# Namespace registration from read_nvs.py:96-97
if(entry_ns == 0):
    namespaces[data] = key
```

This allows subsequent entries to resolve their namespace index to the actual namespace name during parsing.

Sources: [read_nvs.py:79-82](), [read_nvs.py:96-97]()

## Integration Points

The NVS Parser Module integrates with the larger system through well-defined interfaces:

### Input Interface
- Accepts file handle pointing to raw NVS partition data
- Called via `read_nvs_pages(fh)` from main parser
- Processes binary data extracted by `esp32_firmware_reader.py`

### Output Interface
- Returns structured Python dictionaries containing parsed NVS data
- Supports both console output (via print statements) and structured data return
- Data includes page metadata, entry details, and resolved namespace information

Sources: [read_nvs.py:195-257]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [esp32_image_parser.py](esp32_image_parser.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the external Python packages and tools required by the ESP32 Image Parser system. It details each dependency's role, usage patterns, and integration points within the codebase.

For information about the internal module architecture, see [System Architecture](#4). For installation procedures, see [Installation and Setup](#2).

## Overview

The ESP32 Image Parser relies on three primary external dependencies to bridge ESP32 proprietary formats with standard development tools. These dependencies handle low-level firmware operations, ELF file generation, and binary data inspection.

### Dependency Summary

| Package | Purpose | Primary Usage |
|---------|---------|---------------|
| `esptool` | ESP32 firmware loading and parsing | Loading ESP32 firmware images into analyzable format |
| `makeelf` | ELF file construction | Converting ESP32 segments into standard ELF executables |
| `hexdump` | Binary data inspection | Debugging and binary analysis support |

Sources: [requirements.txt:1-3]()

## Dependency Architecture

The following diagram shows how external dependencies integrate with the core system:

```mermaid
graph TB
    subgraph "External Dependencies"
        esptool["esptool"]
        makeelf["makeelf.elf"]
        hexdump["hexdump"]
    end
    
    subgraph "Core System"
        main["esp32_image_parser.py"]
        reader["esp32_firmware_reader.py"]
        nvs["read_nvs.py"]
    end
    
    subgraph "Data Flow"
        firmware["ESP32 Firmware Images"]
        elf_output["ELF Executables"]
        binary_output["Binary Dumps"]
    end
    
    firmware --> esptool
    esptool --> main
    makeelf --> main
    hexdump --> main
    
    main --> reader
    main --> nvs
    main --> elf_output
    main --> binary_output
```

Sources: [esp32_image_parser.py:7-8](), [requirements.txt:1-3]()

## esptool Integration

The `esptool` package provides the foundation for ESP32 firmware manipulation within the system.

### Key Usage Points

- **LoadFirmwareImage**: Primary interface for loading ESP32 firmware images
- **Memory mapping**: Provides ESP32 memory layout information through `ROM_LOADER.MEMORY_MAP`
- **Segment parsing**: Enables extraction of individual firmware segments

### Code Integration

```mermaid
flowchart LR
    firmware_file["Firmware File"] --> LoadFirmwareImage["LoadFirmwareImage('esp32', filename)"]
    LoadFirmwareImage --> image_object["esptool.FirmwareImage"]
    image_object --> segments["image.segments"]
    image_object --> entrypoint["image.entrypoint"]
    image_object --> memory_map["image.ROM_LOADER.MEMORY_MAP"]
    
    segments --> segment_processing["Segment Processing Loop"]
    entrypoint --> elf_header["ELF Header Generation"]
    memory_map --> segment_naming["Segment Name Resolution"]
```

The `LoadFirmwareImage` function creates a firmware image object that exposes:
- `segments`: List of memory segments with address, data, and attributes
- `entrypoint`: Program entry point address
- `ROM_LOADER.MEMORY_MAP`: Memory region definitions for segment classification

Sources: [esp32_image_parser.py:41](), [esp32_image_parser.py:84]()

## makeelf Integration

The `makeelf` package handles ELF file construction from ESP32 firmware segments.

### Core Components Used

- **ELF**: Main ELF file constructor
- **Section Headers**: `SHF`, `SHT` for section attributes
- **Program Headers**: `PF`, `PT` for segment attributes  
- **Symbol Tables**: `STB`, `STT` for symbol binding and types
- **Architecture Support**: `EM.EM_XTENSA` for Xtensa processor architecture

### ELF Construction Process

```mermaid
sequenceDiagram
    participant main as "image2elf()"
    participant elf_obj as "ELF Object"
    participant sections as "Section Processing"
    participant symbols as "Symbol Processing"
    participant segments as "Program Headers"
    
    main->>elf_obj: "ELF(e_machine=EM.EM_XTENSA)"
    main->>elf_obj: "e_entry = image.entrypoint"
    
    loop "For each ESP32 segment"
        main->>sections: "_append_section(name, data, addr)"
        sections->>elf_obj: "Add section with SHT.SHT_PROGBITS"
    end
    
    main->>symbols: "append_special_section('.symtab')"
    main->>symbols: "add_elf_symbols(elf)"
    
    loop "For each ELF segment"
        main->>segments: "Elf32_Phdr(PT.PT_LOAD)"
        segments->>elf_obj: "Add program header"
    end
    
    main->>elf_obj: "bytes(elf)"
```

### Section Mapping

The system maps ESP32 memory regions to ELF sections using predefined mappings:

| ESP32 Region | ELF Section | Attributes |
|--------------|-------------|------------|
| `DROM` | `.flash.rodata` | Write + Allocate |
| `BYTE_ACCESSIBLE, DRAM, DMA` | `.dram0.data` | Write + Allocate |
| `IROM` | `.flash.text` | Allocate + Execute |
| `IRAM` | `.iram0.vectors` / `.iram0.text` | Allocate + Execute |

Sources: [esp32_image_parser.py:47](), [esp32_image_parser.py:53-58](), [esp32_image_parser.py:67-73]()

## hexdump Support

The `hexdump` package provides binary inspection capabilities for debugging and analysis workflows.

### Integration Context

While `hexdump` is listed as a required dependency, its usage is primarily for:
- Development and debugging assistance
- Binary data inspection during development
- Supporting manual analysis workflows

The package enables developers to examine binary data structures and verify parsing results during development and troubleshooting.

Sources: [requirements.txt:3]()

## Dependency Relationships

The following dependency flow shows how external packages integrate with core functionality:

```mermaid
graph TD
    subgraph "Input Processing"
        esp32_image["ESP32 Firmware Image"]
        LoadFirmwareImage["esptool.LoadFirmwareImage"]
    end
    
    subgraph "Data Transformation"
        segments["Firmware Segments"]
        section_mapping["ESP32 to ELF Section Mapping"]
        elf_construction["makeelf.ELF Construction"]
    end
    
    subgraph "Output Generation"
        elf_file["Standard ELF Executable"]
        binary_dumps["Raw Binary Files"]
    end
    
    subgraph "Development Support"
        hexdump_analysis["hexdump Analysis"]
        debugging["Binary Inspection"]
    end
    
    esp32_image --> LoadFirmwareImage
    LoadFirmwareImage --> segments
    segments --> section_mapping
    section_mapping --> elf_construction
    elf_construction --> elf_file
    segments --> binary_dumps
    
    binary_dumps --> hexdump_analysis
    hexdump_analysis --> debugging
```

### Critical Dependencies

- **esptool**: Cannot function without this package - provides the only mechanism for parsing ESP32 firmware format
- **makeelf**: Essential for ELF generation functionality - no alternative ELF construction method exists in the codebase
- **hexdump**: Supporting tool for development and debugging workflows

Sources: [esp32_image_parser.py:7-8](), [requirements.txt:1-3]()

## Version Compatibility

The system uses these dependencies without explicit version constraints in `requirements.txt`, relying on the latest compatible versions available through pip. This approach assumes:

- **esptool**: Stable API for `LoadFirmwareImage` and memory mapping
- **makeelf**: Consistent ELF construction interface
- **hexdump**: Standard binary inspection functionality

For production deployments, consider pinning specific versions to ensure reproducible builds.

Sources: [requirements.txt:1-4]()

---

# Page: Development Information

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.md](LICENSE.md)
- [requirements.txt](requirements.txt)
- [symbols_dump.txt](symbols_dump.txt)

</details>



This document provides essential information for developers and contributors working with the ESP32 Image Parser codebase. It covers development dependencies, symbol file formats, licensing terms, and development environment setup. For general installation instructions, see [Installation and Setup](#2). For detailed information about external tool dependencies and their usage, see [External Dependencies](#5).

## Development Dependencies

The ESP32 Image Parser requires several external Python packages for proper functionality. These dependencies are managed through the standard Python package management system.

### Required Packages

The project dependencies are defined in the requirements file:

| Package | Purpose | Usage in Codebase |
|---------|---------|-------------------|
| `makeelf` | ELF file generation | Used by `esp32_image_parser.py` for creating ELF executables from ESP32 firmware segments |
| `esptool` | ESP32 firmware manipulation | Used for loading and parsing ESP32 firmware images |
| `hexdump` | Binary data inspection | Used for debugging and binary data visualization |

**Development Dependency Workflow**

```mermaid
graph TD
    A["requirements.txt"] --> B["pip install -r requirements.txt"]
    B --> C["makeelf package"]
    B --> D["esptool package"] 
    B --> E["hexdump package"]
    
    C --> F["esp32_image_parser.py"]
    D --> F
    E --> F
    
    F --> G["ELF Generation"]
    F --> H["Firmware Parsing"]
    F --> I["Binary Analysis"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

Sources: [requirements.txt:1-4]()

## Symbol Files and Debugging Information

The ESP32 Image Parser integrates with symbol information to enhance ELF file generation and debugging capabilities. Symbol files provide critical metadata about firmware functions, variables, and memory layouts.

### Symbol File Structure

The symbol dump format follows standard ELF symbol table conventions:

```mermaid
graph TB
    A["symbols_dump.txt"] --> B["Symbol Entry Parser"]
    B --> C["Symbol Index"]
    B --> D["Address Value"] 
    B --> E["Symbol Type"]
    B --> F["Binding Info"]
    B --> G["Section Info"]
    B --> H["Symbol Name"]
    
    C --> I["ELF Symbol Table"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["makeelf.elf.ELF"]
    J --> K["Final ELF Executable"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style J fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

### Symbol Categories

The symbol file contains several categories of debugging information:

| Symbol Type | Example | Purpose |
|-------------|---------|---------|
| `FILE` | `xtensa_vectors.S.obj` | Source file references |
| `NOTYPE` | `KEXC_pc`, `UEXC_ps` | Assembly labels and constants |
| `FUNC` | `__sseek`, `__sinit` | Function definitions |
| `OBJECT` | `__sf_fake_stderr`, `_ctype_` | Global variables and data structures |

**Key Symbol Patterns:**

- **Exception Handling**: `KEXC_*` (Kernel Exception), `UEXC_*` (User Exception), `XT_STK_*` (Xtensa Stack)
- **Runtime System**: `__sf_*` (Standard File), `__*di3` (GCC runtime functions)
- **ESP32 Specific**: `esp_*`, `gpio_*`, `uart_*`, `rtc_*`

Sources: [symbols_dump.txt:1-889]()

## Licensing Information

The ESP32 Image Parser is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Terms

**Copyright**: Tenable, Inc. (2020)

**Permissions**:
- Commercial use
- Modification
- Distribution
- Private use

**Conditions**:
- License and copyright notice must be included
- No warranty provided

**Key License Points**:
- Software provided "AS IS" without warranty
- Authors not liable for damages or claims
- Standard MIT License terms apply

Sources: [LICENSE.md:1-22]()

## Development Environment Setup

### Git Configuration

The repository includes basic Git configuration for development:

```mermaid
graph LR
    A[".gitignore"] --> B["Excludes .DS_Store"]
    B --> C["macOS Compatibility"]
    
    D["Development Workflow"] --> E["Clone Repository"]
    E --> F["Install Dependencies"]
    F --> G["Configure Environment"]
    G --> H["Begin Development"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Development Process

1. **Environment Preparation**
   - Python 3.x environment
   - Package manager (pip) available
   - Git repository access

2. **Dependency Installation**
   ```bash
   pip install -r requirements.txt
   ```

3. **Symbol File Preparation**
   - Obtain `symbols_dump.txt` from ESP32 firmware build
   - Place in project root directory
   - Ensure proper symbol format

4. **Testing Setup**
   - ESP32 firmware images for testing
   - Verification of tool chain functionality
   - Cross-platform compatibility check

Sources: [.gitignore:1-2](), [requirements.txt:1-4]()

## Development Architecture Integration

The development tools integrate with the main parser architecture through well-defined interfaces:

```mermaid
graph TB
    subgraph "Development Tools"
        A["makeelf"]
        B["esptool"] 
        C["hexdump"]
        D["symbols_dump.txt"]
    end
    
    subgraph "Parser Core"
        E["esp32_image_parser.py"]
        F["esp32_firmware_reader.py"]
        G["read_nvs.py"]
    end
    
    subgraph "Output Generation"
        H["ELF Files"]
        I["Binary Dumps"]
        J["NVS Data"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    
    E --> H
    F --> I
    G --> J
    
    style E fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

### Integration Points

- **ELF Generation**: `makeelf` package integrated through Python imports
- **Firmware Loading**: `esptool.LoadFirmwareImage` class usage
- **Symbol Integration**: Direct file parsing of symbol dump format
- **Binary Analysis**: `hexdump` for development debugging

Sources: [requirements.txt:1-4](), [symbols_dump.txt:1-889]()

## Contributing Guidelines

### Code Style and Standards

- Follow Python PEP 8 conventions
- Maintain compatibility with existing external dependencies
- Preserve symbol file format compatibility
- Ensure cross-platform functionality

### Symbol File Maintenance

- Validate symbol dump format before integration
- Maintain ESP32 architecture compatibility
- Document symbol format changes
- Test ELF generation with symbol integration

### License Compliance

- Maintain MIT License terms
- Include proper attribution for Tenable, Inc.
- Ensure derivative works comply with license requirements
- Document any additional dependencies and their licenses

Sources: [LICENSE.md:1-22](), [requirements.txt:1-4]()