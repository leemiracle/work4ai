<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to the `uefi_retool` repository, a comprehensive tool for UEFI firmware reverse engineering that combines command-line batch processing with interactive analysis through an IDA Pro plugin. The system extracts executable images from UEFI firmware files, identifies protocols and dependencies, and provides both automated analysis and interactive exploration capabilities.

For detailed CLI command usage, see [Commands Reference](#3.1). For IDA plugin installation and setup, see [Installation and Setup](#4.1). For technical details about GUID databases, see [GUID Databases](#6).

## System Architecture

The `uefi_retool` system consists of two primary components that work together to provide comprehensive UEFI firmware analysis capabilities:

```mermaid
graph TB
    subgraph "CLI_COMPONENT" ["Command Line Interface"]
        CLI_TOOL["uefi_retool.py<br/>Main CLI Entry Point"]
        GET_IMAGES["get-images command<br/>Extract PE modules"]
        GET_INFO["get-info command<br/>Full firmware analysis"] 
        GET_PP["get-pp command<br/>Proprietary protocols"]
    end
    
    subgraph "IDA_COMPONENT" ["IDA Pro Plugin"]
        PLUGIN_ENTRY["uefi_analyser.py<br/>Plugin Entry Point"]
        ANALYSER["uefi_analyser/analyser.py<br/>Core Analysis Engine"]
        PROTOCOL_EXPLORER["uefi_analyser/prot_explorer.py<br/>Protocol Explorer UI"]
        DEP_BROWSER["uefi_analyser/dep_browser.py<br/>Dependency Browser"]
        DEP_GRAPH["uefi_analyser/dep_graph.py<br/>Dependency Visualization"]
    end
    
    subgraph "DATA_LAYER" ["Data and Configuration"]
        CONFIG["config.json<br/>System Configuration"]
        GUID_DATABASES["GUID Database Files<br/>edk2_guids.py, ami_guids.py"]
        SERVICE_TABLES["uefi_analyser/tables.py<br/>Boot Services Offsets"]
    end
    
    subgraph "FILESYSTEM" ["File System Structure"]
        MODULES_DIR["modules/<br/>Extracted PE Files"]
        LOGS_DIR["logs/<br/>Analysis Results JSON"]
        DUMP_DIR["all/<br/>Firmware Components"]
    end
    
    CLI_TOOL --> GET_IMAGES
    CLI_TOOL --> GET_INFO
    CLI_TOOL --> GET_PP
    
    GET_IMAGES --> MODULES_DIR
    GET_INFO --> LOGS_DIR
    GET_PP --> LOGS_DIR
    
    CLI_TOOL --> CONFIG
    CONFIG --> MODULES_DIR
    CONFIG --> LOGS_DIR
    CONFIG --> DUMP_DIR
    
    PLUGIN_ENTRY --> ANALYSER
    PLUGIN_ENTRY --> PROTOCOL_EXPLORER
    PLUGIN_ENTRY --> DEP_BROWSER
    PLUGIN_ENTRY --> DEP_GRAPH
    
    ANALYSER --> GUID_DATABASES
    ANALYSER --> SERVICE_TABLES
    
    DEP_BROWSER --> LOGS_DIR
    DEP_GRAPH --> LOGS_DIR
```

**Sources:** [README.md:1-117](), [ida_plugin/README.md:1-50]()

## Core Components and Workflow

The system operates through a two-stage process: batch extraction and analysis via CLI, followed by interactive exploration through the IDA Pro plugin:

```mermaid
flowchart LR
    subgraph "INPUT" ["Input Layer"]
        FIRMWARE_FILE["UEFI Firmware Binary"]
        CONFIG_JSON["config.json"]
    end
    
    subgraph "EXTRACTION" ["Extraction Stage"]
        UEFI_PARSER["uefi-firmware library<br/>Firmware Parser"]
        GET_EFI_IMAGES["get_efi_images.py<br/>Image Extractor"]
    end
    
    subgraph "ANALYSIS" ["Analysis Stage"]
        IDA_AUTOMATION["IDA Pro Automation<br/>Batch Processing"]
        LOG_ALL["log_all.py<br/>Complete Analysis"]
        LOG_PP["log_pp_guids.py<br/>Protocol Analysis"]
    end
    
    subgraph "INTERACTIVE" ["Interactive Layer"]
        IDA_PLUGIN["uefi_analyser.py<br/>Interactive Analysis"]
        ANALYSER_ENGINE["analyser.py<br/>Real-time Analysis"]
        UI_COMPONENTS["UI Components<br/>Explorer Windows"]
    end
    
    subgraph "OUTPUT" ["Output Layer"]
        PE_MODULES["PE/TE Module Files"]
        JSON_LOGS["JSON Analysis Logs"]
        IDA_ANNOTATIONS["IDA Database<br/>Comments & Names"]
    end
    
    FIRMWARE_FILE --> UEFI_PARSER
    CONFIG_JSON --> GET_EFI_IMAGES
    
    UEFI_PARSER --> GET_EFI_IMAGES
    GET_EFI_IMAGES --> PE_MODULES
    
    PE_MODULES --> IDA_AUTOMATION
    IDA_AUTOMATION --> LOG_ALL
    IDA_AUTOMATION --> LOG_PP
    
    LOG_ALL --> JSON_LOGS
    LOG_PP --> JSON_LOGS
    
    JSON_LOGS --> IDA_PLUGIN
    PE_MODULES --> IDA_PLUGIN
    
    IDA_PLUGIN --> ANALYSER_ENGINE
    ANALYSER_ENGINE --> UI_COMPONENTS
    ANALYSER_ENGINE --> IDA_ANNOTATIONS
```

**Sources:** [README.md:20-102](), [ida_plugin/README.md:27-39]()

## Primary Use Cases

The `uefi_retool` system supports three main analysis workflows:

| Command | Purpose | Output | Primary Files |
|---------|---------|--------|---------------|
| `get-images` | Extract executable images from firmware | PE/TE modules in `modules/` directory | [uefi_retool.py](), [get_efi_images.py]() |
| `get-info` | Complete firmware analysis with protocol and dependency detection | JSON logs in `logs/` directory | [log_all.py](), [analyser.py]() |
| `get-pp` | Identify proprietary protocols not in standard GUID databases | Filtered JSON logs focusing on unknown protocols | [log_pp_guids.py]() |

**Interactive Analysis Features:**
- **Protocol Explorer**: Tabular view of all detected UEFI protocols with GUID identification
- **Dependency Browser**: Navigate module dependencies and protocol relationships  
- **Dependency Graph**: Visual representation of firmware component relationships
- **Code Annotation**: Automatic commenting and symbol naming in IDA Pro disassembly

**Sources:** [README.md:31-34](), [README.md:36-102](), [ida_plugin/README.md:1-4]()

## Key Technical Components

The system relies on several core technical components that bridge firmware analysis with reverse engineering tools:

### GUID Database System
- `edk2_guids.py`: Standard UEFI protocol GUIDs from EDK2 project
- `ami_guids.py`, `dell_guids.py`: Vendor-specific protocol databases
- `guid_db.py`: Database interface for GUID resolution

### Architecture Support  
- `tables.py`: Boot Services offset tables for x86 and x64 architectures
- Architecture detection and PE/TE file format handling
- Cross-platform IDA Pro integration (`IDA_PATH`, `IDA64_PATH` configuration)

### Analysis Engines
- `analyser.py`: Core protocol detection and Boot Services identification
- `utils.py`: PE file analysis and utility functions  
- Service call detection using architecture-specific offset tables

**Sources:** [README.md:10-15](), [requirements.txt:1-6]()

---

