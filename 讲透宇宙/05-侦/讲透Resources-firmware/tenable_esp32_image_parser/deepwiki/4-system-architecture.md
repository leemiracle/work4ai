<!-- source: DeepWiki mcp.deepwiki.com · repo tenable/esp32_image_parser · page 4 System Architecture · fetched 2026-11-16 -->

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

