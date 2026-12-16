<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.json](config.json)
- [ida_plugin/README.md](ida_plugin/README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides installation, configuration, and basic usage instructions for the uefi_retool system. It covers both the command-line interface and IDA Pro plugin components needed to perform UEFI firmware analysis.

For detailed CLI command reference, see [Commands Reference](#3.1). For comprehensive IDA plugin documentation, see [IDA Pro Plugin](#4).

## Installation and Dependencies

The uefi_retool system requires Python dependencies and proper configuration before use. The tool consists of two main components that can be used independently or together.

### Python Dependencies Installation

Install the required Python packages using the requirements file:

```bash
pip install -r requirements.txt
```

The core dependencies include:
- `Click` for CLI interface
- `colorama` for terminal output formatting  
- `terminaltables` for tabular data display
- `tqdm` for progress bars
- `uefi-firmware-parser` for firmware parsing capabilities

### IDA Pro Plugin Installation

For interactive analysis capabilities, copy the IDA plugin files to your IDA Pro plugins directory:

```bash
# Copy both the plugin file and directory
cp ida_plugin/uefi_analyser.py %IDA_DIR%/plugins/
cp -r ida_plugin/uefi_analyser %IDA_DIR%/plugins/
```

#### Installation Flow Diagram

```mermaid
flowchart TB
    START["User starts installation"]
    
    subgraph "Python Setup"
        CLONE["Clone repository"]
        VENV["Create virtual environment (optional)"]
        INSTALL["pip install -r requirements.txt"]
    end
    
    subgraph "IDA Plugin Setup"
        LOCATE["Locate IDA plugins directory"]
        COPY_PY["Copy uefi_analyser.py"]
        COPY_DIR["Copy uefi_analyser/ directory"]
    end
    
    subgraph "Configuration"
        EDIT_CONFIG["Edit config.json"]
        SET_PATHS["Set directory paths"]
        SET_IDA["Set IDA executable paths"]
    end
    
    VERIFY["Verify installation"]
    READY["Ready for analysis"]
    
    START --> CLONE
    CLONE --> VENV
    VENV --> INSTALL
    INSTALL --> LOCATE
    LOCATE --> COPY_PY
    COPY_PY --> COPY_DIR
    COPY_DIR --> EDIT_CONFIG
    EDIT_CONFIG --> SET_PATHS
    SET_PATHS --> SET_IDA
    SET_IDA --> VERIFY
    VERIFY --> READY
```

Sources: [README.md:9-16](), [ida_plugin/README.md:7-9](), [requirements.txt:1-6]()

## Configuration System

The system uses a JSON configuration file that defines directory paths and tool locations. Edit the `config.json` file to match your environment:

| Configuration Key | Purpose | Example Value |
|------------------|---------|---------------|
| `PE_DIR` | Directory for extracted PE/TE executable modules | `"modules"` |
| `DUMP_DIR` | Directory for firmware filesystem components | `"all"` |
| `LOGS_DIR` | Directory for analysis output logs | `"logs"` |
| `IDA_PATH` | Path to 32-bit IDA Pro executable | `"C:\\Program Files\\IDA Pro 7.6\\ida.exe"` |
| `IDA64_PATH` | Path to 64-bit IDA Pro executable | `"C:\\Program Files\\IDA Pro 7.6\\ida64.exe"` |

### Directory Structure After Configuration

```mermaid
graph TB
    ROOT["Project Root Directory"]
    
    subgraph "Configuration"
        CONFIG["config.json"]
    end
    
    subgraph "Source Code"
        CLI["uefi_retool.py"]
        PLUGIN_DIR["ida_plugin/"]
        TOOLS["tools/"]
    end
    
    subgraph "Analysis Directories"
        MODULES["modules/<br/>PE_DIR"]
        DUMP["all/<br/>DUMP_DIR"] 
        LOGS["logs/<br/>LOGS_DIR"]
    end
    
    subgraph "External Tools"
        IDA32["ida.exe<br/>IDA_PATH"]
        IDA64["ida64.exe<br/>IDA64_PATH"]
    end
    
    ROOT --> CONFIG
    ROOT --> CLI
    ROOT --> PLUGIN_DIR
    ROOT --> TOOLS
    ROOT --> MODULES
    ROOT --> DUMP
    ROOT --> LOGS
    
    CONFIG -.-> MODULES
    CONFIG -.-> DUMP
    CONFIG -.-> LOGS
    CONFIG -.-> IDA32
    CONFIG -.-> IDA64
```

Sources: [config.json:1-7](), [README.md:10-14]()

## Basic CLI Workflow

The command-line interface provides three main commands for firmware analysis. Each command operates on UEFI firmware binary files and produces different types of output.

### Command Overview

| Command | Purpose | Output Location |
|---------|---------|-----------------|
| `get-images` | Extract PE/TE modules from firmware | `{PE_DIR}/` directory |
| `get-info` | Complete firmware analysis | `{LOGS_DIR}/{firmware}-all-info.json` |
| `get-pp` | Proprietary protocol analysis | `{LOGS_DIR}/{firmware}-pp.json` |

### CLI Workflow Diagram

```mermaid
flowchart TD
    FIRMWARE["UEFI Firmware Binary"]
    
    subgraph "CLI Commands"
        GET_IMAGES["python uefi_retool.py get-images"]
        GET_INFO["python uefi_retool.py get-info"]
        GET_PP["python uefi_retool.py get-pp"]
    end
    
    subgraph "Processing"
        PARSE["uefi-firmware parser<br/>Extract components"]
        BATCH_IDA["Batch IDA analysis<br/>ida.exe / ida64.exe"]
        GUID_MATCH["GUID matching<br/>edk2_guids.py, ami_guids.py"]
    end
    
    subgraph "Output Files"
        PE_MODULES["modules/*.efi<br/>modules/*.exe"]
        ALL_JSON["logs/*-all-info.json"]
        PP_JSON["logs/*-pp.json"]
        TEMP_LOGS["logs/temp_*.json"]
    end
    
    FIRMWARE --> GET_IMAGES
    FIRMWARE --> GET_INFO
    FIRMWARE --> GET_PP
    
    GET_IMAGES --> PARSE
    GET_INFO --> PARSE
    GET_PP --> PARSE
    
    PARSE --> BATCH_IDA
    BATCH_IDA --> GUID_MATCH
    
    GET_IMAGES --> PE_MODULES
    GET_INFO --> ALL_JSON
    GET_PP --> PP_JSON
    
    BATCH_IDA --> TEMP_LOGS
    TEMP_LOGS --> ALL_JSON
    TEMP_LOGS --> PP_JSON
```

Sources: [README.md:20-34](), [README.md:36-102]()

## Basic IDA Plugin Workflow

The IDA Pro plugin provides interactive analysis capabilities for individual UEFI modules and firmware-wide dependency analysis.

### Plugin Activation Methods

| Method | Description | Usage |
|--------|-------------|-------|
| Menu Navigation | `Edit` → `Plugins` → `UEFI analyser` | Interactive access |
| Hotkey | `Ctrl+Alt+U` | Quick analysis of current module |
| JSON Loading | `File` → `uefi_retool...` or `Ctrl+Alt+J` | Load batch analysis results |

### IDA Plugin Integration Diagram

```mermaid
flowchart TB
    subgraph "IDA Pro Environment"
        IDA_CORE["IDA Pro Core"]
        IDA_MENU["Edit Menu"]
        FILE_MENU["File Menu"]
        HOTKEYS["Keyboard Shortcuts"]
    end
    
    subgraph "Plugin Entry Points"
        MAIN_PLUGIN["uefi_analyser.py<br/>PLUGIN_ENTRY()"]
        MENU_HANDLER["Menu item handler"]
        JSON_LOADER["JSON file loader"]
    end
    
    subgraph "Analysis Components"
        ANALYSER["analyser.py<br/>Analyser class"]
        PROTOCOL_EXPLORER["prot_explorer.py<br/>ProtocolExplorer"]
        DEP_BROWSER["dep_browser.py<br/>DependencyBrowser"]
        DEP_GRAPH["dep_graph.py<br/>DependencyGraph"]
    end
    
    subgraph "Analysis Data"
        CURRENT_MODULE["Current IDA database"]
        JSON_LOGS["Batch analysis logs<br/>*-all-info.json"]
        GUID_DATABASES["GUID databases<br/>edk2_guids.py, ami_guids.py"]
    end
    
    IDA_MENU --> MENU_HANDLER
    FILE_MENU --> JSON_LOADER
    HOTKEYS --> MAIN_PLUGIN
    
    MENU_HANDLER --> MAIN_PLUGIN
    JSON_LOADER --> MAIN_PLUGIN
    
    MAIN_PLUGIN --> ANALYSER
    MAIN_PLUGIN --> PROTOCOL_EXPLORER
    MAIN_PLUGIN --> DEP_BROWSER
    MAIN_PLUGIN --> DEP_GRAPH
    
    ANALYSER --> CURRENT_MODULE
    ANALYSER --> GUID_DATABASES
    DEP_BROWSER --> JSON_LOGS
    DEP_GRAPH --> JSON_LOGS
```

Sources: [ida_plugin/README.md:11-13](), [ida_plugin/README.md:28-39]()

## First Analysis Example

This example demonstrates a complete analysis workflow using a UEFI firmware file.

### Step 1: Extract Executable Images

```bash
python uefi_retool.py get-images firmware.bin
```

This command extracts PE/TE executable modules from the firmware and stores them in the `modules/` directory.

### Step 2: Perform Complete Analysis

```bash
python uefi_retool.py get-info -w 6 firmware.bin
```

This command performs comprehensive analysis using 6 worker processes and generates a JSON log file with all analysis results.

### Step 3: Interactive Analysis in IDA

1. Open any extracted module from `modules/` directory in IDA Pro
2. Press `Ctrl+Alt+U` to analyze the current module
3. Use `File` → `uefi_retool...` to load the complete analysis results
4. Explore protocols, dependencies, and relationships using the plugin interface

### Analysis Output Structure

```mermaid
graph TB
    subgraph "Batch Analysis Output"
        ALL_INFO["firmware-all-info.json<br/>Complete analysis results"]
        PP_INFO["firmware-pp.json<br/>Proprietary protocols"]
        TEMP_FILES["temp_*.json<br/>Individual module results"]
    end
    
    subgraph "Extracted Files"
        PE_FILES["modules/*.efi<br/>modules/*.exe<br/>Executable modules"]
        DUMP_FILES["all/*<br/>All firmware components"]
    end
    
    subgraph "IDA Plugin Data"
        PROTOCOLS["Protocol information<br/>GUIDs and services"]
        DEPENDENCIES["Module dependencies<br/>Consumer/producer relationships"]
        BOOT_SERVICES["Boot Services calls<br/>InstallProtocol, LocateProtocol"]
    end
    
    ALL_INFO --> PROTOCOLS
    ALL_INFO --> DEPENDENCIES
    PP_INFO --> PROTOCOLS
    TEMP_FILES --> ALL_INFO
    TEMP_FILES --> PP_INFO
    
    PE_FILES -.-> TEMP_FILES
    DUMP_FILES -.-> TEMP_FILES
```

Sources: [README.md:52-78](), [ida_plugin/README.md:29-35]()

---

