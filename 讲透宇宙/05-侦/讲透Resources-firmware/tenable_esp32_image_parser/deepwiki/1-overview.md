<!-- source: DeepWiki mcp.deepwiki.com · repo tenable/esp32_image_parser · page 1 Overview · fetched 2026-11-16 -->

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

