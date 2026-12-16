<!-- source: DeepWiki mcp.deepwiki.com · repo tenable/esp32_image_parser · page 3 Command Line Interface · fetched 2026-11-16 -->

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

