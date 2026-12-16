<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 7 Technical Reference · fetched 2026-11-16 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [tools/utils.py](tools/utils.py)

</details>



This document provides low-level technical details about the uefi_retool system, including service offset tables, architecture detection mechanisms, configuration structures, and key data formats. This reference is intended for developers working with the codebase internals or extending the analysis capabilities.

For high-level system architecture information, see [System Architecture](#1.1). For analysis feature details, see [Analysis Features](#5). For GUID database structures, see [GUID Databases](#6).

## Service Offset Tables

The uefi_retool system uses predefined offset tables to locate UEFI Boot Services and SMM Services within the system service tables. These offsets are architecture-specific and critical for accurate service call identification.

### Boot Services Offset Tables

The system maintains separate offset tables for x86 and x64 architectures, reflecting the different pointer sizes and structure layouts:

| Service Name | x64 Offset | x86 Offset | Purpose |
|--------------|------------|------------|---------|
| `InstallProtocolInterface` | 0x80 | 0x4C | Install protocol handler |
| `ReinstallProtocolInterface` | 0x88 | 0x50 | Replace protocol handler |
| `UninstallProtocolInterface` | 0x90 | 0x54 | Remove protocol handler |
| `HandleProtocol` | 0x98 | 0x58 | Get protocol interface |
| `RegisterProtocolNotify` | 0xA8 | 0x60 | Register protocol callback |
| `OpenProtocol` | 0x118 | 0x98 | Open protocol interface |
| `CloseProtocol` | 0x120 | 0x9C | Close protocol interface |
| `OpenProtocolInformation` | 0x128 | 0xA0 | Get protocol open info |
| `ProtocolsPerHandle` | 0x130 | 0xA4 | List handle protocols |
| `LocateHandleBuffer` | 0x138 | 0xA8 | Find protocol handles |
| `LocateProtocol` | 0x140 | 0xAC | Find protocol instance |
| `InstallMultipleProtocolInterfaces` | 0x148 | 0xB0 | Install multiple protocols |
| `UninstallMultipleProtocolInterfaces` | 0x150 | 0xB4 | Remove multiple protocols |

### SMM Services Offset Tables

System Management Mode (SMM) services have their own offset tables:

| Service Name | x64 Offset | x86 Offset |
|--------------|------------|------------|
| `SmmInstallProtocolInterface` | 0xA8 | 0x60 |
| `SmmUninstallProtocolInterface` | 0xB0 | 0x64 |
| `SmmHandleProtocol` | 0xB8 | 0x68 |
| `SmmRegisterProtocolNotify` | 0xC0 | 0x6C |
| `SmmLocateProtocol` | 0xD0 | 0x74 |

**Service Offset Table Usage**
```mermaid
graph TB
    IDAAnalysis["IDA Analysis Engine"]
    ArchDetect["get_machine_type()"]
    PEHeader["PE File Header"]
    
    TableSelect{Architecture?}
    X64Table["BOOT_SERVICES_OFFSET_x64"]
    X86Table["BOOT_SERVICES_OFFSET_x86"]
    
    ServiceLookup["Service Call Detection"]
    OffsetCalc["Address + Service Offset"]
    ServiceIdent["Service Identification"]
    
    IDAAnalysis --> ArchDetect
    ArchDetect --> PEHeader
    PEHeader --> TableSelect
    
    TableSelect -->|x64| X64Table
    TableSelect -->|x86| X86Table
    
    X64Table --> ServiceLookup
    X86Table --> ServiceLookup
    
    ServiceLookup --> OffsetCalc
    OffsetCalc --> ServiceIdent
```

Sources: [ida_plugin/uefi_analyser/tables.py:3-49]()

## Architecture Detection and Support

The system automatically detects PE file architecture to select appropriate service offset tables and analysis strategies.

### PE File Architecture Detection

The `get_machine_type()` function implements architecture detection by parsing PE headers:

**Architecture Detection Process**
```mermaid
graph LR
    PEFile["PE/TE Module File"]
    ReadHeader["Read PE Header"]
    ExtractPointer["Extract PE Pointer @ 0x3C"]
    FileHeader["Navigate to File Header"]
    MachineType["Extract Machine Type"]
    
    ArchType{Machine Type Value}
    X64Arch["IMAGE_FILE_MACHINE_IA64<br/>0x8664"]
    X86Arch["IMAGE_FILE_MACHINE_I386<br/>0x014c"]
    
    PEFile --> ReadHeader
    ReadHeader --> ExtractPointer
    ExtractPointer --> FileHeader
    FileHeader --> MachineType
    MachineType --> ArchType
    
    ArchType -->|0x8664| X64Arch
    ArchType -->|0x014c| X86Arch
```

### Architecture Constants and Utilities

The system defines architecture-specific constants for PE file analysis:

| Constant | Value | Purpose |
|----------|-------|---------|
| `IMAGE_FILE_MACHINE_IA64` | 0x8664 | x64 architecture identifier |
| `IMAGE_FILE_MACHINE_I386` | 0x014c | x86 architecture identifier |
| `PE_OFFSET` | 0x3c | PE header pointer location |

The `get_num_le()` function handles little-endian number conversion for PE header parsing, essential for cross-platform compatibility.

Sources: [tools/utils.py:3-24]()

## Configuration System

The uefi_retool system uses a JSON-based configuration file to manage directory paths and tool locations.

### Configuration Structure

The `config.json` file defines the following configuration parameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `DUMP_DIR` | `"all"` | Firmware dump storage directory |
| `PE_DIR` | `"modules"` | Extracted PE module directory |
| `LOGS_DIR` | `"logs"` | Analysis result log directory |
| `IDA_PATH` | `"C:\\Program Files\\IDA Pro 7.6\\ida.exe"` | 32-bit IDA Pro executable path |
| `IDA64_PATH` | `"C:\\Program Files\\IDA Pro 7.6\\ida64.exe"` | 64-bit IDA Pro executable path |

**Configuration Data Flow**
```mermaid
graph TB
    ConfigFile["config.json"]
    CLITool["uefi_retool.py"]
    
    DumpDir["DUMP_DIR<br/>Firmware Images"]
    PEDir["PE_DIR<br/>Extracted Modules"]
    LogsDir["LOGS_DIR<br/>Analysis Results"]
    IDAPath["IDA_PATH<br/>32-bit IDA Pro"]
    IDA64Path["IDA64_PATH<br/>64-bit IDA Pro"]
    
    BatchAnalysis["Batch Analysis Process"]
    ArchSelect{Architecture}
    IDA32["32-bit IDA Process"]
    IDA64["64-bit IDA Process"]
    
    ConfigFile --> CLITool
    CLITool --> DumpDir
    CLITool --> PEDir
    CLITool --> LogsDir
    CLITool --> BatchAnalysis
    
    BatchAnalysis --> ArchSelect
    ArchSelect -->|x86| IDAPath
    ArchSelect -->|x64| IDA64Path
    
    IDAPath --> IDA32
    IDA64Path --> IDA64
```

### Directory Structure Management

The configuration system establishes a standardized directory structure for organizing analysis data:

- **Firmware Storage**: `DUMP_DIR` contains original firmware images and extracted components
- **Module Extraction**: `PE_DIR` stores individual PE/TE modules extracted from firmware
- **Analysis Results**: `LOGS_DIR` contains JSON log files with analysis results
- **Tool Integration**: IDA paths enable automated batch analysis across architectures

Sources: [config.json:1-7]()

## Data Processing Constants

The system defines several technical constants used throughout the analysis pipeline:

### PE File Processing Constants

- `PE_OFFSET` (0x3c): Standard location of PE header pointer in DOS stub
- Architecture identification values for machine type classification
- Little-endian number conversion utilities for cross-platform compatibility

### Service Table Offsets

The offset tables provide precise locations for UEFI service functions within their respective service tables. These offsets account for:

- **Pointer Size Differences**: x64 uses 8-byte pointers, x86 uses 4-byte pointers
- **Structure Padding**: Different alignment requirements between architectures  
- **Service Table Layout**: Standard UEFI Boot Services and SMM Services table structures

The offset values are derived from UEFI specification structures and verified against multiple firmware implementations to ensure broad compatibility.

Sources: [ida_plugin/uefi_analyser/tables.py:3-49](), [tools/utils.py:3-6]()

---

