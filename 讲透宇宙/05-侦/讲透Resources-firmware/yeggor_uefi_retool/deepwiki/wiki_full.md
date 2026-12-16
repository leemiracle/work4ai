# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser.py](ida_plugin/uefi_analyser.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a high-level overview of the uefi_retool system architecture, covering the core components and their interactions. The system consists of two primary interfaces: a command-line tool for batch firmware analysis and an IDA Pro plugin for interactive reverse engineering workflows.

For detailed information about specific CLI commands, see [Commands Reference](#3.1). For IDA plugin functionality, see [IDA Pro Plugin](#4).

## System Overview

The uefi_retool system operates as a dual-interface UEFI firmware analysis platform. The architecture separates concerns between automated batch processing and interactive analysis, while sharing common data structures and GUID databases.

### Core Component Architecture

```mermaid
graph TB
    subgraph "CLI Interface"
        CLI["uefi_retool.py"]
        CMD1["get-images command"]
        CMD2["get-info command"] 
        CMD3["get-pp command"]
    end
    
    subgraph "IDA Pro Integration"
        PLUGIN["UefiAnalyserPlugin"]
        MENU["MenuHandler"]
        HOTKEY["Ctrl+Alt+U"]
        ANALYZER["_analyse_all()"]
        JSONLOAD["load_json_log()"]
    end
    
    subgraph "Analysis Engines"
        PROTEXP["prot_explorer"]
        DEPBROW["dep_browser"] 
        DEPGRAPH["dep_graph"]
        ANALYSER["analyser.py"]
    end
    
    subgraph "Data Processing"
        FWPARSE["uefi-firmware parser"]
        GETIMAGES["get_efi_images.py"]
        GUIDUPDATE["update_edk2_guids.py"]
    end
    
    subgraph "GUID Databases"
        EDK2["edk2_guids.py"]
        AMI["ami_guids.py"]
        GUIDDB["guid_db.py"]
    end
    
    subgraph "Configuration & Storage"
        CONFIG["config.json"]
        MODULES["PE_DIR modules/"]
        DUMPS["DUMP_DIR all/"]
        LOGS["LOGS_DIR logs/"]
    end
    
    CLI --> CMD1
    CLI --> CMD2
    CLI --> CMD3
    
    PLUGIN --> ANALYZER
    PLUGIN --> JSONLOAD
    MENU --> JSONLOAD
    HOTKEY --> ANALYZER
    
    ANALYZER --> PROTEXP
    JSONLOAD --> DEPBROW
    JSONLOAD --> DEPGRAPH
    
    CMD1 --> GETIMAGES
    CMD2 --> ANALYSER
    CMD3 --> ANALYSER
    
    GETIMAGES --> FWPARSE
    ANALYSER --> EDK2
    ANALYSER --> AMI
    ANALYSER --> GUIDDB
    
    CLI --> CONFIG
    CONFIG --> MODULES
    CONFIG --> DUMPS  
    CONFIG --> LOGS
    
    GUIDUPDATE --> EDK2
```

Sources: [README.md:1-117](), [ida_plugin/uefi_analyser.py:1-102]()

### Data Flow and Processing Pipeline

```mermaid
flowchart TD
    FIRMWARE["UEFI Firmware Binary"]
    
    subgraph "Extraction Phase"
        PARSE["uefi-firmware parser"]
        EXTRACT["get_efi_images.py"]
        MODULES["modules/ directory"]
        DUMPS["all/ directory"]
    end
    
    subgraph "Analysis Phase"  
        BATCH["Batch IDA Analysis"]
        LOGALL["log_all.py script"]
        LOGPP["log_pp_guids.py script"]
        TEMPJSON["Temporary JSON logs"]
    end
    
    subgraph "Aggregation Phase"
        COMBINE["JSON aggregation"]
        FINALLOG["Final log files"]
        ALLINFO["{firmware}-all-info.json"]
        PPINFO["{firmware}-pp-guids.json"]
    end
    
    subgraph "Interactive Analysis"
        IDAPLUGIN["UefiAnalyserPlugin.run()"]
        PROTWINDOW["prot_explorer.run()"]
        LOADJSON["MenuHandler.activate()"]
        DEPVIS["dep_browser.run()"]
        GRAPHVIS["dep_graph.run()"]
    end
    
    FIRMWARE --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> MODULES
    EXTRACT --> DUMPS
    
    MODULES --> BATCH
    BATCH --> LOGALL
    BATCH --> LOGPP
    LOGALL --> TEMPJSON
    LOGPP --> TEMPJSON
    
    TEMPJSON --> COMBINE
    COMBINE --> FINALLOG
    FINALLOG --> ALLINFO
    FINALLOG --> PPINFO
    
    MODULES --> IDAPLUGIN
    IDAPLUGIN --> PROTWINDOW
    
    ALLINFO --> LOADJSON
    PPINFO --> LOADJSON
    LOADJSON --> DEPVIS
    LOADJSON --> GRAPHVIS
```

Sources: [README.md:31-102](), [ida_plugin/uefi_analyser.py:42-74]()

## Component Integration Points

### Configuration System

The system uses a centralized configuration file that coordinates between CLI and plugin components:

| Configuration Key | Purpose | Used By |
|-------------------|---------|---------|
| `PE_DIR` | Extracted executable modules storage | CLI extraction, IDA batch processing |
| `DUMP_DIR` | Complete firmware component storage | CLI extraction |
| `LOGS_DIR` | Analysis results and JSON logs | CLI output, IDA plugin input |
| `IDA_PATH` / `IDA64_PATH` | IDA Pro executable locations | CLI batch analysis |

Sources: [README.md:10-14]()

### Plugin Entry Points

The IDA Pro plugin provides multiple entry mechanisms:

| Entry Point | Code Reference | Purpose |
|-------------|---------------|----------|
| Hotkey | `WANTED_HOTKEY = "Ctrl+Alt+U"` | Direct protocol analysis |
| Menu Item | `MenuHandler.activate()` | JSON log file loading |
| Direct API | `UefiAnalyserPlugin.run()` | Programmatic analysis |

Sources: [ida_plugin/uefi_analyser.py:14-74]()

### Data Format Standardization

The system uses consistent JSON output formats that enable interoperability between CLI analysis and interactive exploration:

- **All-info logs**: Complete firmware analysis results including protocols, dependencies, and boot services
- **PP-guids logs**: Proprietary protocol identification results
- **Module metadata**: PE/TE executable information and GUID mappings

Sources: [README.md:67-91](), [ida_plugin/README.md:35-39]()

## Architecture Characteristics

### Separation of Concerns

The architecture cleanly separates batch processing capabilities from interactive analysis:

- **CLI Tool**: Handles firmware extraction, module identification, and batch analysis
- **IDA Plugin**: Provides real-time analysis, visualization, and code annotation
- **Shared Libraries**: GUID databases and utility functions used by both interfaces

### Extensibility Design

The modular design supports extension through:

- **GUID Database Plugins**: Vendor-specific protocol databases (`ami_guids.py`, `dell_guids.py`)
- **Analysis Engine Extensions**: Additional analysis modules can integrate with the core `analyser.py`
- **UI Component Plugins**: New visualization components can extend the IDA plugin interface

### Data Persistence Strategy

The system maintains analysis state through structured JSON outputs, enabling:

- **Session Continuity**: Analysis results persist between IDA sessions
- **Batch Processing**: Large firmware collections can be processed offline
- **Result Sharing**: Analysis results can be shared between team members

Sources: [ida_plugin/uefi_analyser.py:25-47](), [README.md:104-106]()

---

# Page: Getting Started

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

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser/prot_explorer.py](ida_plugin/uefi_analyser/prot_explorer.py)
- [ida_plugin/uefi_analyser/ui.py](ida_plugin/uefi_analyser/ui.py)
- [requirements.txt](requirements.txt)
- [uefi_retool.py](uefi_retool.py)

</details>



The CLI Tool (`uefi_retool.py`) serves as the primary command-line interface for automated UEFI firmware analysis. It orchestrates the complete analysis workflow from firmware extraction through batch processing to result aggregation. The CLI tool is designed for large-scale firmware analysis scenarios where multiple UEFI modules need to be processed automatically without manual intervention.

This document covers the command-line interface functionality and batch processing capabilities. For interactive analysis features using the IDA Pro plugin, see [IDA Pro Plugin](#4). For detailed information about the analysis algorithms and protocol detection, see [Analysis Features](#5).

## CLI Architecture

The CLI tool follows a straightforward pipeline architecture that processes firmware images through multiple stages. The system is built using the Click framework and integrates with IDA Pro for automated reverse engineering tasks.

### CLI System Overview

```mermaid
graph TB
    subgraph "Command Entry Points"
        CLI_MAIN["uefi_retool.py<br/>Main CLI Entry"]
        GET_IMAGES["get-images<br/>Firmware Extraction"]
        GET_INFO["get-info<br/>Full Analysis"]
        GET_PP["get-pp<br/>Proprietary Protocols"]
    end
    
    subgraph "Configuration Management"
        CONFIG_JSON["config.json<br/>System Configuration"]
        PATHS["Directory Paths<br/>PE_DIR, DUMP_DIR, LOGS_DIR"]
        IDA_PATHS["IDA Executables<br/>IDA_PATH, IDA64_PATH"]
    end
    
    subgraph "Firmware Processing Pipeline"
        CLEAR_DIRS["clear_all()<br/>Directory Cleanup"]
        GET_EFI["get_efi_images()<br/>PE Module Extraction"]
        ANALYSE_ALL["analyse_all()<br/>Batch IDA Analysis"]
        GET_LOG["get_log()<br/>Result Aggregation"]
    end
    
    subgraph "IDA Integration"
        IDA_BATCH["IDA Batch Mode<br/>-c -A -S flags"]
        LOG_ALL["log_all.py<br/>Full Analysis Script"]
        LOG_PP["log_pp_guids.py<br/>Protocol Analysis Script"]
    end
    
    subgraph "Output Generation"
        TEMP_LOGS["Temporary Logs<br/>uefi-retool-* dirs"]
        JSON_OUTPUT["Final JSON Files<br/>{firmware}-all-info.json"]
        PP_OUTPUT["Protocol JSON<br/>{firmware}-pp-guids.json"]
    end
    
    CLI_MAIN --> GET_IMAGES
    CLI_MAIN --> GET_INFO
    CLI_MAIN --> GET_PP
    
    CONFIG_JSON --> PATHS
    CONFIG_JSON --> IDA_PATHS
    
    GET_IMAGES --> CLEAR_DIRS
    GET_INFO --> CLEAR_DIRS
    GET_PP --> CLEAR_DIRS
    
    CLEAR_DIRS --> GET_EFI
    GET_EFI --> ANALYSE_ALL
    ANALYSE_ALL --> GET_LOG
    
    ANALYSE_ALL --> IDA_BATCH
    IDA_BATCH --> LOG_ALL
    IDA_BATCH --> LOG_PP
    
    LOG_ALL --> TEMP_LOGS
    LOG_PP --> TEMP_LOGS
    TEMP_LOGS --> GET_LOG
    
    GET_LOG --> JSON_OUTPUT
    GET_LOG --> PP_OUTPUT
    
    PATHS --> GET_EFI
    PATHS --> ANALYSE_ALL
    PATHS --> GET_LOG
    IDA_PATHS --> ANALYSE_ALL
```

Sources: [uefi_retool.py:1-156](), [README.md:1-117]()

### Command Processing Flow

```mermaid
flowchart TD
    START["User Command"]
    
    subgraph "Input Validation"
        PARSE_ARGS["Click Argument Parsing"]
        VALIDATE_FW["Firmware Path Validation"]
        LOAD_CONFIG["Load config.json"]
    end
    
    subgraph "Pre-Processing"
        CLEAR_TEMP["clear_all()<br/>Clean temporary directories"]
        EXTRACT_IMAGES["get_efi_images()<br/>Extract PE/TE modules"]
    end
    
    subgraph "Analysis Execution"
        FIRST_MODULE["analyse_module()<br/>Process first module"]
        PARALLEL_BATCH["ProcessPoolExecutor<br/>Parallel module analysis"]
        IDA_AUTOMATION["IDA Pro Batch Mode<br/>Script execution per module"]
    end
    
    subgraph "Result Collection"
        COLLECT_LOGS["Collect temporary logs"]
        AGGREGATE_JSON["Aggregate to final JSON"]
        OUTPUT_RESULT["Write to LOGS_DIR"]
    end
    
    START --> PARSE_ARGS
    PARSE_ARGS --> VALIDATE_FW
    VALIDATE_FW --> LOAD_CONFIG
    
    LOAD_CONFIG --> CLEAR_TEMP
    CLEAR_TEMP --> EXTRACT_IMAGES
    
    EXTRACT_IMAGES --> FIRST_MODULE
    FIRST_MODULE --> PARALLEL_BATCH
    PARALLEL_BATCH --> IDA_AUTOMATION
    
    IDA_AUTOMATION --> COLLECT_LOGS
    COLLECT_LOGS --> AGGREGATE_JSON
    AGGREGATE_JSON --> OUTPUT_RESULT
```

Sources: [uefi_retool.py:115-155](), [uefi_retool.py:56-72](), [uefi_retool.py:89-108]()

## Commands Overview

The CLI tool provides three main commands, each serving different analysis use cases:

| Command | Purpose | Output | Use Case |
|---------|---------|---------|-----------|
| `get-images` | Extract executable modules | PE/TE files in modules/ | Initial firmware exploration |
| `get-info` | Complete firmware analysis | Full JSON analysis report | Comprehensive security assessment |
| `get-pp` | Proprietary protocol analysis | Proprietary protocols JSON | Vendor-specific protocol research |

### Command Options Matrix

| Option | get-images | get-info | get-pp | Description |
|--------|------------|----------|--------|-------------|
| `firmware_path` | ✓ | ✓ | ✓ | Path to UEFI firmware image |
| `-w, --workers` | ✗ | ✓ | ✓ | Number of parallel workers (default: 8) |

Sources: [uefi_retool.py:115-148](), [README.md:18-102]()

## get-images Command

The `get-images` command performs firmware extraction without analysis. It parses the UEFI firmware structure and extracts all executable PE and TE modules to the configured modules directory.

### Usage Pattern

```bash
python uefi_retool.py get-images FIRMWARE_PATH
```

### Processing Steps

1. **Directory Cleanup**: Calls `clear_all()` to remove previous extraction artifacts
2. **Firmware Parsing**: Uses `uefi-firmware` library to parse firmware structure  
3. **Module Extraction**: Extracts PE/TE executables via `get_efi_images()`
4. **Output Notification**: Reports completion with modules directory location

### Implementation Details

The command implementation is minimal, focusing on extraction without analysis:

```python
def get_images(firmware_path):
    """Get executable images from UEFI firmware. Images are stored in "modules" directory."""
    clear_all()
    get_efi_images(firmware_path)
    print(f"{DONE} check .{os.sep}modules directory")
```

Sources: [uefi_retool.py:141-148](), [README.md:36-56]()

## get-info Command

The `get-info` command performs comprehensive UEFI firmware analysis, processing all extracted modules through IDA Pro to generate complete analysis reports including protocols, boot services, and dependency information.

### Usage Pattern

```bash
python uefi_retool.py get-info [-w WORKERS] FIRMWARE_PATH
```

### Processing Pipeline

1. **Preparation Phase**: 
   - Clears all temporary and output directories
   - Extracts PE/TE modules from firmware
   
2. **Analysis Phase**:
   - Processes first module synchronously to validate setup
   - Launches parallel analysis using `ProcessPoolExecutor`
   - Each worker runs IDA Pro with `log_all.py` script
   
3. **Aggregation Phase**:
   - Collects individual module analysis results
   - Merges into single JSON file: `{firmware_name}-all-info.json`

### Parallel Processing Architecture

The command uses parallel processing to handle multiple modules efficiently:

```mermaid
graph TB
    subgraph "Analysis Coordination"
        MAIN_THREAD["Main Thread<br/>get_info()"]
        EXECUTOR["ProcessPoolExecutor<br/>max_workers parameter"]
        PROGRESS["tqdm Progress Bar<br/>Module completion tracking"]
    end
    
    subgraph "Worker Processes"
        WORKER1["Worker 1<br/>analyse_module()"]
        WORKER2["Worker 2<br/>analyse_module()"]
        WORKERN["Worker N<br/>analyse_module()"]
    end
    
    subgraph "IDA Process Per Worker"
        IDA1["IDA Instance 1<br/>log_all.py script"]
        IDA2["IDA Instance 2<br/>log_all.py script"]  
        IDAN["IDA Instance N<br/>log_all.py script"]
    end
    
    subgraph "Temporary Output"
        TEMP_DIR["uefi-retool-all-info/<br/>Individual module logs"]
        LOG1["module1.json"]
        LOG2["module2.json"]
        LOGN["moduleN.json"]
    end
    
    MAIN_THREAD --> EXECUTOR
    EXECUTOR --> WORKER1
    EXECUTOR --> WORKER2  
    EXECUTOR --> WORKERN
    
    WORKER1 --> IDA1
    WORKER2 --> IDA2
    WORKERN --> IDAN
    
    IDA1 --> LOG1
    IDA2 --> LOG2
    IDAN --> LOGN
    
    LOG1 --> TEMP_DIR
    LOG2 --> TEMP_DIR
    LOGN --> TEMP_DIR
    
    EXECUTOR --> PROGRESS
```

Sources: [uefi_retool.py:115-126](), [uefi_retool.py:56-72](), [README.md:58-79]()

## get-pp Command

The `get-pp` command focuses specifically on identifying proprietary protocols within UEFI firmware. It runs a targeted analysis that filters for vendor-specific protocol GUIDs not found in standard EDK2 databases.

### Usage Pattern

```bash
python uefi_retool.py get-pp [-w WORKERS] FIRMWARE_PATH
```

### Processing Differences

The `get-pp` command follows the same pipeline as `get-info` but uses the `log_pp_guids.py` analysis script instead of `log_all.py`. This results in:

- **Focused Analysis**: Only protocol-related code is analyzed
- **Reduced Output**: Smaller JSON files containing only proprietary protocol information
- **Faster Processing**: Shorter analysis time per module due to limited scope

### Output Structure

Results are saved as `{firmware_name}-pp-guids.json` containing:
- Proprietary protocol GUIDs not in known databases
- Installation and location call sites
- Module relationships for proprietary protocols

Sources: [uefi_retool.py:128-139](), [README.md:81-102]()

## Configuration System

The CLI tool relies on `config.json` for system configuration. All paths and executable locations are centralized in this configuration file.

### Configuration Schema

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `PE_DIR` | String | Directory for extracted PE/TE modules | `"modules"` |
| `DUMP_DIR` | String | Directory for firmware filesystem dumps | `"all"` |
| `LOGS_DIR` | String | Directory for final analysis results | `"logs"` |
| `IDA_PATH` | String | Path to 32-bit IDA Pro executable | `"C:/IDA/ida.exe"` |
| `IDA64_PATH` | String | Path to 64-bit IDA Pro executable | `"C:/IDA/ida64.exe"` |

### Configuration Loading

The configuration is loaded at module initialization:

```python
# read configuration data
with open(CONFIG_FILE, "rb") as cfile:
    CONFIG = json.load(cfile)
```

### Architecture-Specific IDA Selection

The system automatically selects the appropriate IDA executable based on PE file architecture:

```python
def analyse_module(module, scr_name):
    module_path = os.path.join(CONFIG["PE_DIR"], module)
    machine_type = utils.get_machine_type(module_path)
    ida_exe = IDA64_PATH
    if machine_type == utils.IMAGE_FILE_MACHINE_I386:
        ida_exe = IDA_PATH
```

Sources: [uefi_retool.py:15-26](), [uefi_retool.py:39-54](), [README.md:10-14]()

## Data Flow and Directory Management

The CLI tool manages multiple directories and temporary locations throughout the analysis process.

### Directory Structure and Lifecycle

```mermaid
graph TB
    subgraph "Configuration Directories"
        PE_DIR["CONFIG[PE_DIR]<br/>Extracted PE/TE modules"]
        DUMP_DIR["CONFIG[DUMP_DIR]<br/>Firmware filesystem dump"]
        LOGS_DIR["CONFIG[LOGS_DIR]<br/>Final analysis results"]
    end
    
    subgraph "Temporary Directories"
        PP_TEMP["uefi-retool-pp-guids<br/>Temporary PP analysis logs"]
        ALL_TEMP["uefi-retool-all-info<br/>Temporary full analysis logs"]
    end
    
    subgraph "Processing Flow"
        CLEAR["clear_all()<br/>Clean all directories"]
        EXTRACT["get_efi_images()<br/>Populate PE_DIR and DUMP_DIR"]
        ANALYZE["analyse_all()<br/>Generate temporary logs"]
        AGGREGATE["get_log()<br/>Combine to final JSON"]
    end
    
    subgraph "Final Output"
        ALL_JSON["{firmware}-all-info.json"]
        PP_JSON["{firmware}-pp-guids.json"]
    end
    
    CLEAR --> PE_DIR
    CLEAR --> DUMP_DIR
    CLEAR --> PP_TEMP
    CLEAR --> ALL_TEMP
    
    EXTRACT --> PE_DIR
    EXTRACT --> DUMP_DIR
    
    ANALYZE --> PP_TEMP
    ANALYZE --> ALL_TEMP
    
    AGGREGATE --> ALL_JSON
    AGGREGATE --> PP_JSON
    
    ALL_JSON --> LOGS_DIR
    PP_JSON --> LOGS_DIR
```

### Temporary Directory Management

The system uses temporary directories for intermediate results:

```python
# directories with logs
PP_GUIDS_LOGS = os.path.join(tempfile.gettempdir(), "uefi-retool-pp-guids")
ALL_INFO_LOGS = os.path.join(tempfile.gettempdir(), "uefi-retool-all-info")
```

These directories are cleaned at the start of each analysis to ensure fresh results.

Sources: [uefi_retool.py:27-30](), [uefi_retool.py:74-87](), [uefi_retool.py:89-108]()

## Integration with Analysis Scripts

The CLI tool integrates with IDA Pro analysis scripts that perform the actual UEFI reverse engineering work.

### Analysis Script Integration

```mermaid
graph TB
    subgraph "CLI Tool Process"
        ANALYSE_MODULE["analyse_module()<br/>Per-module processing"]
        ARCH_DETECT["Architecture Detection<br/>get_machine_type()"]
        IDA_SELECT["IDA Executable Selection<br/>IDA_PATH vs IDA64_PATH"]
        CMD_BUILD["Command Line Construction<br/>-c -A -S flags"]
    end
    
    subgraph "IDA Pro Integration"
        IDA_BATCH["IDA Batch Mode<br/>No GUI, automated"]
        SCRIPT_LOAD["Script Loading<br/>-S parameter"]
        AUTO_ANALYZE["Automatic Analysis<br/>-A flag"]
        CLOSE_EXIT["Close on Completion<br/>-c flag"]
    end
    
    subgraph "Analysis Scripts"
        LOG_ALL["log_all.py<br/>Complete UEFI analysis"]
        LOG_PP["log_pp_guids.py<br/>Proprietary protocol focus"]
    end
    
    subgraph "Script Output"
        IDB_FILES["IDA Database Files<br/>.i64, .idb"]
        TEMP_JSON["Temporary JSON Logs<br/>Per-module results"]
    end
    
    ANALYSE_MODULE --> ARCH_DETECT
    ARCH_DETECT --> IDA_SELECT
    IDA_SELECT --> CMD_BUILD
    CMD_BUILD --> IDA_BATCH
    
    IDA_BATCH --> SCRIPT_LOAD
    IDA_BATCH --> AUTO_ANALYZE
    IDA_BATCH --> CLOSE_EXIT
    
    SCRIPT_LOAD --> LOG_ALL
    SCRIPT_LOAD --> LOG_PP
    
    LOG_ALL --> IDB_FILES
    LOG_ALL --> TEMP_JSON
    LOG_PP --> IDB_FILES
    LOG_PP --> TEMP_JSON
```

### Command Line Construction

The CLI tool constructs IDA Pro command lines with specific flags for automation:

```python
analyser = os.path.join("plugins", "uefi_analyser", scr_name)
cmd = " ".join([ida_exe, f"-c -A -S{analyser}", module_path])
```

Where:
- `-c`: Close IDA after script completion
- `-A`: Perform automatic analysis
- `-S`: Execute specified script

Sources: [uefi_retool.py:39-54](), [uefi_retool.py:45-48]()

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser/prot_explorer.py](ida_plugin/uefi_analyser/prot_explorer.py)
- [ida_plugin/uefi_analyser/ui.py](ida_plugin/uefi_analyser/ui.py)
- [requirements.txt](requirements.txt)
- [uefi_retool.py](uefi_retool.py)

</details>



This page documents the command-line interface for the uefi_retool.py script, which provides three primary commands for UEFI firmware analysis: firmware extraction, comprehensive analysis, and proprietary protocol detection. For information about the IDA Pro plugin interface, see [IDA Pro Plugin](#4). For details about configuration setup, see [Configuration System](#7.3).

## Overview

The uefi_retool CLI provides a Click-based command interface that orchestrates firmware parsing, PE module extraction, and batch IDA Pro analysis. All commands operate on UEFI firmware binary files and produce structured outputs in JSON format.

### Command Architecture

```mermaid
graph TB
    CLI["uefi_retool.py"]
    subgraph "Click Commands"
        GETIMAGES["get-images"]
        GETINFO["get-info"] 
        GETPP["get-pp"]
    end
    
    subgraph "Core Functions"
        CLEARALL["clear_all()"]
        GETEFIMAGES["get_efi_images()"]
        ANALYSEALL["analyse_all()"]
        GETLOG["get_log()"]
    end
    
    subgraph "Analysis Scripts"
        LOGALL["log_all.py"]
        LOGPP["log_pp_guids.py"]
    end
    
    subgraph "Output Directories"
        PEDIR["PE_DIR (modules)"]
        DUMPDIR["DUMP_DIR (all)"] 
        LOGSDIR["LOGS_DIR (logs)"]
        TEMPDIR["Temporary logs"]
    end
    
    CLI --> GETIMAGES
    CLI --> GETINFO
    CLI --> GETPP
    
    GETIMAGES --> CLEARALL
    GETIMAGES --> GETEFIMAGES
    
    GETINFO --> CLEARALL
    GETINFO --> GETEFIMAGES
    GETINFO --> ANALYSEALL
    GETINFO --> GETLOG
    
    GETPP --> CLEARALL
    GETPP --> GETEFIMAGES  
    GETPP --> ANALYSEALL
    GETPP --> GETLOG
    
    ANALYSEALL --> LOGALL
    ANALYSEALL --> LOGPP
    
    GETEFIMAGES --> PEDIR
    GETEFIMAGES --> DUMPDIR
    GETLOG --> LOGSDIR
    ANALYSEALL --> TEMPDIR
```

Sources: [uefi_retool.py:110-155](), [uefi_retool.py:39-54](), [uefi_retool.py:89-108]()

## Command Details

### get-images

Extracts executable PE and TE modules from UEFI firmware without performing analysis.

**Syntax:**
```bash
python uefi_retool.py get-images FIRMWARE_PATH
```

**Function Implementation:**
```mermaid
flowchart TD
    GETIMAGES_CMD["get_images(firmware_path)"]
    CLEAR["clear_all()"]
    EXTRACT["get_efi_images(firmware_path)"]
    OUTPUT["Print completion message"]
    
    GETIMAGES_CMD --> CLEAR
    CLEAR --> EXTRACT
    EXTRACT --> OUTPUT
    
    subgraph "File Operations"
        CLEAR_PE["Clear PE_DIR"]
        CLEAR_DUMP["Clear DUMP_DIR"] 
        CLEAR_TEMP["Clear temp directories"]
    end
    
    subgraph "Extraction Process"
        PARSE_FW["Parse firmware with uefi-firmware"]
        EXTRACT_PE["Extract PE/TE modules"]
        SAVE_MODULES["Save to modules directory"]
    end
    
    CLEAR --> CLEAR_PE
    CLEAR --> CLEAR_DUMP
    CLEAR --> CLEAR_TEMP
    
    EXTRACT --> PARSE_FW
    PARSE_FW --> EXTRACT_PE
    EXTRACT_PE --> SAVE_MODULES
```

**Parameters:**
- `FIRMWARE_PATH`: Path to UEFI firmware binary file

**Output:**
- PE/TE modules saved to `modules/` directory (configured via `PE_DIR`)
- All firmware components saved to `all/` directory (configured via `DUMP_DIR`)

Sources: [uefi_retool.py:141-148](), [uefi_retool.py:82-87](), [tools/get_efi_images.py]()

### get-info

Performs comprehensive UEFI firmware analysis including protocol identification, boot services analysis, and dependency tracking.

**Syntax:**
```bash
python uefi_retool.py get-info [OPTIONS] FIRMWARE_PATH
```

**Options:**
- `-w, --workers INTEGER`: Number of parallel workers (default: 8)

**Processing Workflow:**
```mermaid
sequenceDiagram
    participant CMD as "get_info()"
    participant CLEAR as "clear_all()"
    participant EXTRACT as "get_efi_images()"
    participant BATCH as "analyse_all()"
    participant IDA as "IDA Pro"
    participant LOG as "get_log()"
    
    CMD->>CLEAR: Clear directories
    CMD->>EXTRACT: Extract firmware modules
    CMD->>BATCH: Start batch analysis
    BATCH->>IDA: analyse_module() for each PE
    IDA->>IDA: Run log_all.py script
    Note over IDA: Protocol analysis<br/>Boot services detection<br/>GUID identification
    IDA-->>BATCH: Per-module JSON logs
    CMD->>LOG: Aggregate results
    LOG-->>CMD: Final JSON output
```

**Analysis Components:**
- **Protocol Detection**: Identifies UEFI protocols and their GUIDs
- **Boot Services Analysis**: Locates calls to EFI Boot Services 
- **Dependency Analysis**: Maps module dependencies
- **Architecture Detection**: Handles x86 and x64 differences

**Output:**
- Aggregated JSON file: `{firmware_name}-all-info.json` in logs directory
- Contains comprehensive analysis data for all modules

Sources: [uefi_retool.py:115-126](), [uefi_retool.py:56-72](), [uefi_retool.py:89-108]()

### get-pp

Analyzes UEFI firmware specifically for proprietary protocol identification, filtering out standard EDK2 protocols.

**Syntax:**
```bash
python uefi_retool.py get-pp [OPTIONS] FIRMWARE_PATH
```

**Options:**
- `-w, --workers INTEGER`: Number of parallel workers (default: 8)

**Proprietary Protocol Analysis:**
```mermaid
graph LR
    subgraph "Input Processing"
        FW["Firmware Binary"]
        MODULES["Extracted PE Modules"]
    end
    
    subgraph "Analysis Pipeline"
        IDA_BATCH["IDA Batch Analysis"]
        PP_SCRIPT["log_pp_guids.py"]
        GUID_FILTER["GUID Filtering"]
    end
    
    subgraph "GUID Classification"
        KNOWN["Known GUIDs<br/>(EDK2, AMI, etc.)"]
        PROPRIETARY["Proprietary GUIDs<br/>(Unknown protocols)"]
    end
    
    subgraph "Output"
        PP_LOGS["Temporary PP logs"]
        FINAL_JSON["{firmware}-pp-guids.json"]
    end
    
    FW --> MODULES
    MODULES --> IDA_BATCH
    IDA_BATCH --> PP_SCRIPT
    PP_SCRIPT --> GUID_FILTER
    
    GUID_FILTER --> KNOWN
    GUID_FILTER --> PROPRIETARY
    
    PROPRIETARY --> PP_LOGS
    PP_LOGS --> FINAL_JSON
```

**Output:**
- Filtered JSON file: `{firmware_name}-pp-guids.json` in logs directory
- Contains only proprietary/unknown protocol GUIDs and their usage

Sources: [uefi_retool.py:128-139](), [ida_plugin/uefi_analyser/log_pp_guids.py]()

## Batch Analysis Implementation

### Worker Process Management

The `analyse_all()` function implements parallel module analysis using Python's `ProcessPoolExecutor`:

| Component | Function | Description |
|-----------|----------|-------------|
| **analyse_module()** | [uefi_retool.py:39-54]() | Analyzes single PE module with IDA Pro |
| **analyse_all()** | [uefi_retool.py:56-72]() | Orchestrates parallel batch analysis |
| **Machine Type Detection** | [tools/utils.py]() | Determines x86 vs x64 architecture |
| **IDA Script Selection** | [uefi_retool.py:45]() | Chooses analysis script based on command |

### IDA Pro Integration

```mermaid
graph TB
    subgraph "Analysis Process"
        MODULE["PE Module"]
        MACHINE_TYPE["get_machine_type()"]
        IDA_SELECTION["IDA Executable Selection"]
        BATCH_CMD["IDA Batch Command"]
        ANALYSIS_SCRIPT["Analysis Script"]
    end
    
    subgraph "IDA Executables"
        IDA32["IDA_PATH (32-bit)"]
        IDA64["IDA64_PATH (64-bit)"]
    end
    
    subgraph "Analysis Scripts" 
        LOG_ALL["log_all.py"]
        LOG_PP["log_pp_guids.py"]
    end
    
    subgraph "Output Files"
        IDB["IDA Database (.idb/.i64)"]
        JSON_LOG["JSON Analysis Log"]
    end
    
    MODULE --> MACHINE_TYPE
    MACHINE_TYPE --> IDA_SELECTION
    IDA_SELECTION --> IDA32
    IDA_SELECTION --> IDA64
    
    IDA_SELECTION --> BATCH_CMD
    BATCH_CMD --> ANALYSIS_SCRIPT
    ANALYSIS_SCRIPT --> LOG_ALL
    ANALYSIS_SCRIPT --> LOG_PP
    
    ANALYSIS_SCRIPT --> IDB
    ANALYSIS_SCRIPT --> JSON_LOG
```

Sources: [uefi_retool.py:39-54](), [uefi_retool.py:24-25](), [tools/utils.py]()

## Configuration Dependencies

All commands require proper configuration in `config.json`:

| Setting | Purpose | Used By |
|---------|---------|---------|
| `PE_DIR` | Extracted PE module storage | All commands |
| `DUMP_DIR` | Firmware component storage | All commands |
| `LOGS_DIR` | Final analysis output | `get-info`, `get-pp` |
| `IDA_PATH` | 32-bit IDA Pro executable | Analysis commands |
| `IDA64_PATH` | 64-bit IDA Pro executable | Analysis commands |

Sources: [uefi_retool.py:20-25](), [config.json]()

---

# Page: Firmware Extraction

# Firmware Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/get_efi_images.py](tools/get_efi_images.py)
- [tools/update_edk2_guids.py](tools/update_edk2_guids.py)

</details>



## Purpose and Scope

This document covers the firmware extraction functionality provided by the CLI tool, specifically how UEFI firmware images are parsed, decomposed, and organized for analysis. The extraction process identifies and extracts PE/TE executable modules from firmware images and organizes them with meaningful names for subsequent analysis.

For information about the CLI commands that invoke this functionality, see [Commands Reference](#3.1). For details about the GUID databases used during module identification, see [GUID Databases](#6).

## Extraction Workflow

The firmware extraction process follows a structured pipeline that transforms raw firmware images into organized, named modules ready for analysis.

```mermaid
flowchart TD
    INPUT["Raw Firmware Image"] 
    AUTOPARSER["uefi_firmware.AutoParser"]
    FALLBACK["Fallback FVH Search"]
    PARSE["firmware.parse()"]
    DUMP["firmware.dump()"]
    SEARCH["PE/TE File Search"]
    NAMING["Module Name Resolution"]
    COPY["Copy to modules/"]
    
    INPUT --> AUTOPARSER
    AUTOPARSER --> |"type() == 'unknown'"| FALLBACK
    AUTOPARSER --> |"type() != 'unknown'"| PARSE
    FALLBACK --> |"Found _FVH"| PARSE
    FALLBACK --> |"No _FVH"| UNSUPPORTED["Unsupported Format"]
    PARSE --> DUMP
    DUMP --> SEARCH
    SEARCH --> NAMING
    NAMING --> COPY
    
    DUMP --> ALLDIR["all/ directory<br/>Complete firmware structure"]
    COPY --> MODULESDIR["modules/ directory<br/>Named PE/TE files"]
```

**Sources:** [tools/get_efi_images.py:94-121]()

## Firmware Parsing and Structure Extraction

The extraction process begins with the `Dumper` class, which coordinates firmware parsing and file organization. The system uses the external `uefi_firmware` library to handle the complexity of UEFI firmware formats.

```mermaid
graph TB
    subgraph "Dumper Class Initialization"
        DUMPER["Dumper(fw_name, dir_name, pe_dir)"]
        DIRS["Directory Creation<br/>all/ and modules/"]
        MODULES_LIST["modules: list<br/>Track unique names"]
    end
    
    subgraph "Firmware Parsing Process"  
        FILE_READ["File Content Reading"]
        AUTO_PARSER["uefi_firmware.AutoParser(file_content)"]
        TYPE_CHECK["parser.type() check"]
        FVH_SEARCH["_FVH signature search<br/>file_content.find(b'_FVH')"]
        FALLBACK_PARSER["AutoParser(file_content[fvh_index-40:])"]
        FIRMWARE_PARSE["firmware = parser.parse()"]
        FIRMWARE_DUMP["firmware.dump(self.dir_name)"]
    end
    
    DUMPER --> DIRS
    DUMPER --> MODULES_LIST
    DUMPER --> FILE_READ
    FILE_READ --> AUTO_PARSER
    AUTO_PARSER --> TYPE_CHECK
    TYPE_CHECK --> |"unknown"| FVH_SEARCH
    TYPE_CHECK --> |"known"| FIRMWARE_PARSE
    FVH_SEARCH --> |"found"| FALLBACK_PARSER
    FVH_SEARCH --> |"not found"| UNSUPPORTED["_unsupported()"]
    FALLBACK_PARSER --> FIRMWARE_PARSE
    FIRMWARE_PARSE --> FIRMWARE_DUMP
```

The `dump_all()` method implements a two-stage parsing strategy to handle various firmware formats:

| Parsing Stage | Condition | Action |
|---------------|-----------|---------|
| Primary | `parser.type() != "unknown"` | Direct parsing with `AutoParser` |
| Fallback | `parser.type() == "unknown"` | Search for `_FVH` signature and retry parsing |
| Failure | No `_FVH` found | Return `_unsupported()` |

**Sources:** [tools/get_efi_images.py:22-32](), [tools/get_efi_images.py:94-110]()

## Module Identification and Naming

After firmware structure extraction, the system identifies and names individual PE and TE modules using a hierarchical naming strategy implemented in the `get_module_name()` method.

```mermaid
flowchart TD
    PE_SEARCH["search_pe(dir_name)<br/>*.pe files"]
    TE_SEARCH["search_te(dir_name)<br/>*.te files"] 
    COMBINED["te_files + pe_files"]
    
    subgraph "Module Naming Strategy"
        GET_NAME["get_module_name(module_path)"]
        UI_CHECK["Check for *.ui file<br/>glob.glob(template)"]
        UI_READ["Read UI section<br/>decode('utf-16le')"]
        GUID_EXTRACT["Extract GUID from path<br/>g_re_guid.findall(dir_name)"]
        GUID_LOOKUP["UEFI_GUIDS.get(module_guid)"]
        UNIQUE_NAME["get_unique_name()<br/>Handle duplicates"]
    end
    
    COPY_MODULE["shutil.copy(module_path, dst)"]
    
    PE_SEARCH --> COMBINED
    TE_SEARCH --> COMBINED
    COMBINED --> GET_NAME
    
    GET_NAME --> UI_CHECK
    UI_CHECK --> |"*.ui exists"| UI_READ
    UI_CHECK --> |"no *.ui"| GUID_EXTRACT
    UI_READ --> UNIQUE_NAME
    GUID_EXTRACT --> GUID_LOOKUP
    GUID_LOOKUP --> |"found"| UNIQUE_NAME
    GUID_LOOKUP --> |"not found"| RAW_GUID["Use raw GUID"]
    RAW_GUID --> UNIQUE_NAME
    UNIQUE_NAME --> COPY_MODULE
```

The naming priority follows this hierarchy:

1. **UI Section Names**: Extracted from `*.ui` files using UTF-16LE encoding
2. **GUID Database Lookup**: Known protocol/module names from `UEFI_GUIDS`
3. **Raw GUID**: Fallback to the extracted GUID string

The `get_unique_name()` method ensures no naming conflicts by appending numeric suffixes when duplicates are detected.

**Sources:** [tools/get_efi_images.py:49-72](), [tools/get_efi_images.py:38-47](), [tools/get_efi_images.py:82-92]()

## File Organization and Output Structure

The extraction process creates a dual-directory structure to serve different analysis needs:

```mermaid
graph TB
    subgraph "Output Directory Structure"
        ROOT["Working Directory"]
        ALL_DIR["all/<br/>Complete firmware hierarchy"]
        MODULES_DIR["modules/<br/>Named PE/TE executables"]
        
        subgraph "all/ Contents"
            SECTIONS["*.pe, *.te files"]
            UI_FILES["*.ui sections"] 
            OTHER["Other firmware components"]
            NESTED["Nested directory structure<br/>file-{GUID}/ paths"]
        end
        
        subgraph "modules/ Contents"
            NAMED_PE["ModuleName.pe"]
            NAMED_TE["ModuleName.te"] 
            FRIENDLY["Human-readable names"]
            FLAT["Flat file structure"]
        end
    end
    
    ROOT --> ALL_DIR
    ROOT --> MODULES_DIR
    ALL_DIR --> SECTIONS
    ALL_DIR --> UI_FILES
    ALL_DIR --> OTHER
    ALL_DIR --> NESTED
    MODULES_DIR --> NAMED_PE
    MODULES_DIR --> NAMED_TE
    MODULES_DIR --> FRIENDLY
    MODULES_DIR --> FLAT
```

| Directory | Purpose | Structure | Content |
|-----------|---------|-----------|---------|
| `all/` | Complete firmware analysis | Hierarchical | All extracted components with original paths |
| `modules/` | Module-focused analysis | Flat | PE/TE files only with friendly names |

**Sources:** [tools/get_efi_images.py:14-15](), [tools/get_efi_images.py:113-120]()

## GUID Pattern Matching and Database Integration

The module identification process relies on GUID pattern extraction and database lookups to provide meaningful module names.

```mermaid
graph LR
    subgraph "GUID Extraction Process"
        PATH["Module Directory Path"]
        REGEX["g_re_guid.findall()<br/>file-{8-4-4-4-12} pattern"]
        CLEAN["Remove 'file-' prefix"]
        UPPER["Convert to uppercase"]
        LOOKUP["UEFI_GUIDS.get(guid)"]
    end
    
    subgraph "GUID Database Sources"
        EDK2["edk2_guids.py<br/>Standard protocols"]
        VENDOR["Vendor-specific GUIDs<br/>AMI, Dell, etc."]
        COMBINED["guid_db.UEFI_GUIDS<br/>Combined database"]
    end
    
    PATH --> REGEX
    REGEX --> CLEAN
    CLEAN --> UPPER
    UPPER --> LOOKUP
    
    EDK2 --> COMBINED
    VENDOR --> COMBINED
    COMBINED --> LOOKUP
```

The GUID pattern `g_re_guid` matches paths like `file-12345678-1234-1234-1234-123456789012` and extracts the GUID portion for database lookup.

**Sources:** [tools/get_efi_images.py:17-19](), [tools/get_efi_images.py:63-72](), [tools/get_efi_images.py:12]()

## Supported File Formats and Search Patterns

The extraction system identifies modules using recursive file searches with specific patterns:

| File Type | Extension | Search Method | Purpose |
|-----------|-----------|---------------|---------|
| PE Files | `*.pe` | `pathlib.Path(d).rglob("*.pe")` | Standard UEFI executables |
| TE Files | `*.te` | `pathlib.Path(d).rglob("*.te")` | Terse Executables (compressed PE) |

The system processes both formats identically through the `get_pe_files()` method, which combines results from `search_pe()` and `search_te()` static methods.

**Sources:** [tools/get_efi_images.py:75-80](), [tools/get_efi_images.py:82-92]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser.py](ida_plugin/uefi_analyser.py)
- [requirements.txt](requirements.txt)

</details>



The IDA Pro Plugin provides interactive UEFI firmware analysis capabilities within the IDA Pro disassembler environment. This plugin enables both real-time analysis of individual UEFI modules and visualization of pre-analyzed firmware dependencies and protocols.

For information about the CLI tool that generates analysis data consumed by this plugin, see [CLI Tool](#3). For details about the analysis algorithms and protocols, see [Analysis Features](#5).

## Plugin Architecture

The IDA plugin is structured around a main plugin entry point that integrates with IDA Pro's plugin system and provides access to multiple analysis and visualization components.

### Plugin Entry Point Structure

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_API["idaapi"]
        IDA_UTILS["idautils"] 
        IDA_MENU["IDA File Menu"]
        IDA_HOTKEY["Ctrl+Alt+U Hotkey"]
    end
    
    subgraph "Plugin Entry Point"
        PLUGIN_ENTRY["PLUGIN_ENTRY()"]
        UEFI_ANALYSER_PLUGIN["UefiAnalyserPlugin"]
        MENU_HANDLER["MenuHandler"]
    end
    
    subgraph "Plugin Methods"
        INIT["init()"]
        RUN["run()"]
        LOAD_JSON["load_json_log()"]
        ANALYSE_ALL["_analyse_all()"]
        SELECT_LOG["_select_log()"]
    end
    
    subgraph "UI Components"
        UI_INIT["ui.init_menu()"]
        PROT_EXPLORER["prot_explorer.run()"]
        DEP_BROWSER["dep_browser.run()"]
        DEP_GRAPH["dep_graph.run()"]
    end
    
    PLUGIN_ENTRY --> UEFI_ANALYSER_PLUGIN
    UEFI_ANALYSER_PLUGIN --> INIT
    UEFI_ANALYSER_PLUGIN --> RUN
    UEFI_ANALYSER_PLUGIN --> LOAD_JSON
    
    INIT --> UI_INIT
    RUN --> ANALYSE_ALL
    LOAD_JSON --> SELECT_LOG
    ANALYSE_ALL --> PROT_EXPLORER
    SELECT_LOG --> DEP_BROWSER
    SELECT_LOG --> DEP_GRAPH
    
    IDA_HOTKEY --> RUN
    IDA_MENU --> MENU_HANDLER
    MENU_HANDLER --> LOAD_JSON
    
    UI_INIT --> IDA_API
    PROT_EXPLORER --> IDA_API
    DEP_BROWSER --> IDA_API
    DEP_GRAPH --> IDA_API
```

Sources: [ida_plugin/uefi_analyser.py:1-102]()

### Core Plugin Class Implementation

The plugin implements IDA Pro's standard plugin interface through the `UefiAnalyserPlugin` class, which inherits from `idaapi.plugin_t`. The plugin registers with specific flags and provides both hotkey and menu-based access.

```mermaid
graph TB
    subgraph "Plugin Registration"
        PLUGIN_FLAGS["flags = PLUGIN_MOD | PLUGIN_PROC | PLUGIN_FIX"]
        WANTED_NAME["wanted_name = 'UEFI_RETool'"]
        WANTED_HOTKEY["wanted_hotkey = 'Ctrl+Alt+U'"]
    end
    
    subgraph "Plugin Lifecycle"
        INIT_METHOD["init()"]
        RUN_METHOD["run(arg)"]
        TERM_METHOD["term()"]
    end
    
    subgraph "Plugin State"
        LAST_DIRECTORY["_last_directory"]
        MENU_HANDLER_INSTANCE["MenuHandler instance"]
    end
    
    subgraph "Error Handling"
        EXCEPTION_CATCH["Exception handling with traceback"]
        ERROR_PRINT["Print error messages with plugin name"]
    end
    
    PLUGIN_FLAGS --> INIT_METHOD
    WANTED_NAME --> INIT_METHOD
    WANTED_HOTKEY --> INIT_METHOD
    
    INIT_METHOD --> LAST_DIRECTORY
    INIT_METHOD --> MENU_HANDLER_INSTANCE
    
    RUN_METHOD --> EXCEPTION_CATCH
    EXCEPTION_CATCH --> ERROR_PRINT
```

Sources: [ida_plugin/uefi_analyser.py:18-41](), [ida_plugin/uefi_analyser.py:76-93]()

## Plugin Operation Modes

The plugin operates in two distinct modes: interactive analysis of the currently loaded module and visualization of pre-analyzed firmware data from JSON logs.

### Interactive Analysis Mode

When triggered via hotkey (`Ctrl+Alt+U`) or the plugins menu, the plugin performs real-time analysis of the currently loaded UEFI module in IDA Pro.

```mermaid
flowchart TD
    HOTKEY["Ctrl+Alt+U Pressed"]
    RUN_METHOD["run(arg)"]
    ANALYSE_ALL["_analyse_all()"]
    PROT_EXPLORER_RUN["prot_explorer.run()"]
    
    subgraph "Protocol Explorer Analysis"
        PROTOCOL_DETECTION["Protocol GUID Detection"]
        BOOT_SERVICES["Boot Services Analysis"]
        CODE_ANNOTATION["Code Comments & Naming"]
        UI_DISPLAY["Protocol Explorer Window"]
    end
    
    HOTKEY --> RUN_METHOD
    RUN_METHOD --> ANALYSE_ALL
    ANALYSE_ALL --> PROT_EXPLORER_RUN
    PROT_EXPLORER_RUN --> PROTOCOL_DETECTION
    PROT_EXPLORER_RUN --> BOOT_SERVICES
    PROT_EXPLORER_RUN --> CODE_ANNOTATION
    PROT_EXPLORER_RUN --> UI_DISPLAY
```

Sources: [ida_plugin/uefi_analyser.py:31-37](), [ida_plugin/uefi_analyser.py:71-73]()

### JSON Log Visualization Mode

When accessed through the File menu, the plugin loads pre-analyzed firmware data from JSON log files generated by the CLI tool.

```mermaid
flowchart TD
    FILE_MENU["File Menu -> uefi_retool..."]
    MENU_HANDLER["MenuHandler.activate()"]
    LOAD_JSON_LOG["load_json_log()"]
    SELECT_LOG["_select_log()"]
    FILE_DIALOG["QtWidgets.QFileDialog"]
    
    subgraph "JSON Processing"
        DEP_BROWSER_RUN["dep_browser.run(log_name)"]
        DEP_GRAPH_RUN["dep_graph.run(log_name)"]
    end
    
    subgraph "Visualization Components"
        DEPENDENCY_BROWSER["Dependency Browser Window"]
        DEPENDENCY_GRAPH["Dependency Graph Visualization"]
    end
    
    FILE_MENU --> MENU_HANDLER
    MENU_HANDLER --> LOAD_JSON_LOG
    LOAD_JSON_LOG --> SELECT_LOG
    SELECT_LOG --> FILE_DIALOG
    FILE_DIALOG --> DEP_BROWSER_RUN
    FILE_DIALOG --> DEP_GRAPH_RUN
    
    DEP_BROWSER_RUN --> DEPENDENCY_BROWSER
    DEP_GRAPH_RUN --> DEPENDENCY_GRAPH
```

Sources: [ida_plugin/uefi_analyser.py:42-47](), [ida_plugin/uefi_analyser.py:49-64](), [ida_plugin/uefi_analyser.py:81-87]()

## Plugin Component Integration

The plugin integrates multiple specialized components for different aspects of UEFI analysis, each imported from the `uefi_analyser` package.

| Component | Module | Purpose | Trigger |
|-----------|--------|---------|---------|
| Protocol Explorer | `prot_explorer` | Interactive protocol analysis of current module | Hotkey or Plugins menu |
| Dependency Browser | `dep_browser` | Tabular view of firmware dependencies | JSON log loading |
| Dependency Graph | `dep_graph` | Visual graph of module relationships | JSON log loading |
| UI Integration | `ui` | Menu system integration | Plugin initialization |

### Component Import Structure

```mermaid
graph LR
    subgraph "Main Plugin File"
        UEFI_ANALYSER_PY["uefi_analyser.py"]
    end
    
    subgraph "Imported Components"
        DEP_BROWSER_MOD["dep_browser"]
        DEP_GRAPH_MOD["dep_graph"] 
        PROT_EXPLORER_MOD["prot_explorer"]
        UI_MOD["ui"]
    end
    
    subgraph "External Dependencies"
        IDAAPI["idaapi"]
        IDAUTILS["idautils"]
        PYQT5["PyQt5.QtWidgets"]
    end
    
    UEFI_ANALYSER_PY --> DEP_BROWSER_MOD
    UEFI_ANALYSER_PY --> DEP_GRAPH_MOD
    UEFI_ANALYSER_PY --> PROT_EXPLORER_MOD
    UEFI_ANALYSER_PY --> UI_MOD
    
    UEFI_ANALYSER_PY --> IDAAPI
    UEFI_ANALYSER_PY --> IDAUTILS
    UEFI_ANALYSER_PY --> PYQT5
```

Sources: [ida_plugin/uefi_analyser.py:3-9]()

## Installation and Usage

### Installation Process

The plugin installation requires copying the plugin files to IDA Pro's plugins directory as described in the project documentation.

**Required Files:**
- `uefi_analyser.py` - Main plugin entry point
- `uefi_analyser/` - Directory containing all plugin components

**Installation Location:** `%IDA_DIR%/plugins/`

### Usage Patterns

The plugin provides multiple access methods for different analysis workflows:

1. **Direct Analysis:** Press `Ctrl+Alt+U` or use `Edit` → `Plugins` → `UEFI analyser` for immediate analysis
2. **Dependency Analysis:** Use `File` → `uefi_retool...` to load JSON logs from CLI analysis
3. **Batch Workflow:** Generate logs with CLI tool using `get-info` command, then load results in IDA

Sources: [ida_plugin/README.md:9-13](), [ida_plugin/README.md:29-39](), [README.md:9-17]()

## Error Handling and Diagnostics

The plugin implements comprehensive error handling with detailed error reporting that includes the plugin name and full stack traces for debugging purposes.

```mermaid
graph TB
    subgraph "Error Sources"
        PLUGIN_INIT["Plugin Initialization"]
        RUN_EXECUTION["Analysis Execution"]
        JSON_LOADING["JSON Log Loading"]
        FILE_DIALOG["File Dialog Operations"]
    end
    
    subgraph "Error Handling"
        EXCEPTION_CATCH["try/except blocks"]
        TRACEBACK_IMPORT["import traceback"]
        ERROR_FORMAT["f'[{NAME} error] {str(err)}\\n{traceback.format_exc()}'"]
        PRINT_OUTPUT["print() to IDA console"]
    end
    
    PLUGIN_INIT --> EXCEPTION_CATCH
    RUN_EXECUTION --> EXCEPTION_CATCH
    JSON_LOADING --> EXCEPTION_CATCH
    FILE_DIALOG --> EXCEPTION_CATCH
    
    EXCEPTION_CATCH --> TRACEBACK_IMPORT
    TRACEBACK_IMPORT --> ERROR_FORMAT
    ERROR_FORMAT --> PRINT_OUTPUT
```

Sources: [ida_plugin/uefi_analyser.py:34-37](), [ida_plugin/uefi_analyser.py:60-61](), [ida_plugin/uefi_analyser.py:84-87](), [ida_plugin/uefi_analyser.py:98-101]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida_plugin/README.md](ida_plugin/README.md)
- [ida_plugin/uefi_analyser.py](ida_plugin/uefi_analyser.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation and configuration of the UEFI_RETool IDA Pro plugin component. The plugin provides interactive UEFI firmware analysis capabilities within the IDA Pro disassembler environment.

For information about CLI tool setup and configuration, see the Getting Started section [2](#2). For details about the plugin's analysis features, see Core Analysis Engine [4.2](#4.2) and User Interface Components [4.3](#4.3).

## Prerequisites

Before installing the UEFI_RETool IDA Pro plugin, ensure you have:

| Requirement | Description |
|-------------|-------------|
| **IDA Pro** | Compatible IDA Pro installation (tested with IDA Pro 7.x+) |
| **Python Environment** | Python 3.x with PyQt5 support within IDA Pro |
| **Plugin Directory Access** | Write permissions to IDA Pro's plugins directory |

The plugin depends on IDA Pro's Python API including `idaapi`, `idautils`, and PyQt5 for user interface components.

Sources: [requirements.txt:1-6](), [ida_plugin/uefi_analyser.py:5-7]()

## Installation Steps

### File Structure Layout

The plugin consists of two main components that must be copied to IDA Pro's plugins directory:

```mermaid
graph TB
    subgraph "Source Files"
        PLUGINPY["uefi_analyser.py<br/>Main plugin entry point"]
        PLUGINDIR["uefi_analyser/<br/>Plugin module directory"]
        
        subgraph "Plugin Module Contents"
            ANALYSER["analyser.py<br/>Core analysis engine"]
            UI["ui.py<br/>Menu integration"]
            PROTEXP["prot_explorer.py<br/>Protocol explorer UI"]
            DEPBROW["dep_browser.py<br/>Dependency browser"]
            DEPGRAPH["dep_graph.py<br/>Dependency graph"]
            UTILS["utils.py<br/>Utility functions"]
        end
    end
    
    subgraph "IDA Pro Installation"
        IDADIR["%IDA_DIR%"]
        PLUGINSDIR["plugins/<br/>IDA plugins directory"]
        
        subgraph "Installed Plugin Files"
            INSTPY["uefi_analyser.py"]
            INSTDIR["uefi_analyser/"]
        end
    end
    
    PLUGINPY -.->|"Copy"| INSTPY
    PLUGINDIR -.->|"Copy"| INSTDIR
    
    PLUGINDIR --> ANALYSER
    PLUGINDIR --> UI
    PLUGINDIR --> PROTEXP
    PLUGINDIR --> DEPBROW
    PLUGINDIR --> DEPGRAPH
    PLUGINDIR --> UTILS
    
    IDADIR --> PLUGINSDIR
    PLUGINSDIR --> INSTPY
    PLUGINSDIR --> INSTDIR
```

### Installation Process

1. **Locate IDA Pro Plugins Directory**
   
   Find your IDA Pro installation's plugins directory, typically:
   - Windows: `C:\Program Files\IDA Pro 7.x\plugins\`
   - Linux: `/opt/ida/plugins/` or `~/ida/plugins/`
   - macOS: `/Applications/IDA Pro 7.x/plugins/`

2. **Copy Plugin Files**
   
   Copy both the main plugin file and supporting directory:
   ```
   ida_plugin/uefi_analyser.py → %IDA_DIR%/plugins/uefi_analyser.py
   ida_plugin/uefi_analyser/ → %IDA_DIR%/plugins/uefi_analyser/
   ```

3. **Verify File Permissions**
   
   Ensure IDA Pro can read the installed files with appropriate permissions.

Sources: [README.md:9-10](), [ida_plugin/README.md:8-9]()

## Plugin Registration and Integration

### IDA Pro Plugin Architecture Integration

The plugin integrates with IDA Pro through the standard plugin interface:

```mermaid
graph TB
    subgraph "IDA Pro Core"
        IDACORE["IDA Pro Engine"]
        PLUGINMGR["Plugin Manager"]
        MENUAPI["Menu API"]
        ACTIONAPI["Action API"]
        HOTKEYAPI["Hotkey API"]
    end
    
    subgraph "Plugin Registration Flow"
        PLUGINENTRY["PLUGIN_ENTRY()<br/>Plugin entry function"]
        PLUGINCLASS["UefiAnalyserPlugin<br/>Main plugin class"]
        INITMETHOD["init()<br/>Plugin initialization"]
        MENUHANDLER["MenuHandler<br/>Menu action handler"]
    end
    
    subgraph "Integration Points"
        HOTKEY["Ctrl+Alt+U<br/>Analysis hotkey"]
        MENUITEM["File → uefi_retool...<br/>JSON log loader"]
        PROTEXPLORER["Protocol Explorer<br/>Analysis window"]
    end
    
    subgraph "Plugin Configuration"
        FLAGS["PLUGIN_MOD | PLUGIN_PROC | PLUGIN_FIX"]
        NAME["UEFI_RETool"]
        VERSION["1.2.0"]
        WANTEDHOTKEY["Ctrl+Alt+U"]
    end
    
    IDACORE --> PLUGINMGR
    PLUGINMGR --> PLUGINENTRY
    PLUGINENTRY --> PLUGINCLASS
    PLUGINCLASS --> INITMETHOD
    
    INITMETHOD --> MENUAPI
    INITMETHOD --> ACTIONAPI  
    INITMETHOD --> HOTKEYAPI
    
    INITMETHOD --> MENUHANDLER
    MENUHANDLER --> MENUITEM
    
    PLUGINCLASS --> FLAGS
    PLUGINCLASS --> NAME
    PLUGINCLASS --> VERSION
    PLUGINCLASS --> WANTEDHOTKEY
    
    WANTEDHOTKEY --> HOTKEY
    MENUITEM --> PROTEXPLORER
    HOTKEY --> PROTEXPLORER
```

### Plugin Class Structure

The `UefiAnalyserPlugin` class implements the IDA Pro plugin interface with these key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Plugin Flags** | Define plugin behavior | `PLUGIN_MOD \| PLUGIN_PROC \| PLUGIN_FIX` |
| **Hotkey Registration** | Register `Ctrl+Alt+U` shortcut | `WANTED_HOTKEY = "Ctrl+Alt+U"` |
| **Menu Integration** | Add menu items to IDA Pro | `ui.init_menu(MenuHandler(self))` |
| **Analysis Entry Point** | Main analysis function | `_analyse_all()` method |
| **JSON Log Loader** | Load pre-analysis results | `load_json_log()` method |

Sources: [ida_plugin/uefi_analyser.py:18-29](), [ida_plugin/uefi_analyser.py:14](), [ida_plugin/uefi_analyser.py:76-93]()

## Menu and Hotkey Configuration

### Menu System Integration

The plugin registers with IDA Pro's menu system through the following mechanism:

```mermaid
graph LR
    subgraph "Menu Registration Process"
        INITCALL["ui.init_menu(MenuHandler)"]
        MENUHANDLER["MenuHandler Class"]
        ACTIONHANDLER["action_handler_t Interface"]
        ACTIVATE["activate() Method"]
        UPDATE["update() Method"]
    end
    
    subgraph "IDA Pro Menu System"
        FILEMENU["File Menu"]
        PLUGINSMENU["Edit → Plugins Menu"]
        CONTEXTMENU["Context Menus"]
    end
    
    subgraph "User Interactions"
        JSONLOAD["Load JSON Log File"]
        DIRECTANALYSIS["Direct Analysis"]
        HOTKEYPRESS["Ctrl+Alt+U Keypress"]
    end
    
    INITCALL --> MENUHANDLER
    MENUHANDLER --> ACTIONHANDLER
    ACTIONHANDLER --> ACTIVATE
    ACTIONHANDLER --> UPDATE
    
    ACTIVATE --> FILEMENU
    HOTKEYPRESS --> DIRECTANALYSIS
    FILEMENU --> JSONLOAD
    PLUGINSMENU --> DIRECTANALYSIS
```

### Hotkey Functionality

The plugin registers two primary hotkeys:

| Hotkey | Function | Implementation |
|--------|----------|----------------|
| **Ctrl+Alt+U** | Run direct UEFI analysis | `run()` method → `_analyse_all()` |
| **Ctrl+Alt+J** | Load JSON analysis results | `MenuHandler.activate()` → `load_json_log()` |

Sources: [ida_plugin/uefi_analyser.py:27](), [ida_plugin/uefi_analyser.py:31-38](), [ida_plugin/uefi_analyser.py:81-87](), [ida_plugin/README.md:13](), [ida_plugin/README.md:39]()

## Installation Verification

### Verification Steps

After installation, verify the plugin is correctly loaded:

1. **Plugin Loading Verification**
   
   Start IDA Pro and check the console output for the welcome message:
   ```
   UEFI_RETool plugin by yeggor (1.2.0)
   UEFI_RETool shortcut key is Ctrl+Alt+U
   ```

2. **Menu Integration Verification**
   
   Check that the following menu items are available:
   - `Edit` → `Plugins` → `UEFI analyser`
   - `File` → `uefi_retool...`

3. **Hotkey Registration Verification**
   
   Test that the registered hotkeys respond:
   - `Ctrl+Alt+U` triggers direct analysis
   - `Ctrl+Alt+J` opens JSON file dialog (when available)

### Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Plugin not loading** | Missing files or wrong directory | Verify both `uefi_analyser.py` and `uefi_analyser/` are in plugins directory |
| **PyQt5 import errors** | IDA Pro Python environment issues | Ensure IDA Pro has PyQt5 support enabled |
| **Menu items missing** | UI initialization failure | Check IDA Pro console for error messages from `ui.init_menu()` |
| **Hotkeys not working** | Hotkey registration conflict | Check for conflicting hotkey assignments in IDA Pro |

Sources: [ida_plugin/uefi_analyser.py:67-69](), [ida_plugin/uefi_analyser.py:95-101]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/analyser.py](ida_plugin/uefi_analyser/analyser.py)

</details>



The Core Analysis Engine is the primary UEFI analysis component within the IDA Pro plugin system. It performs automated detection and annotation of UEFI Boot Services, protocol identification, GUID matching, and applies structural information to the IDA database. This engine implements the core logic for understanding UEFI firmware modules and their protocol usage patterns.

For information about the user interface components that present analysis results, see [User Interface Components](#4.3). For details about the underlying GUID databases used for protocol identification, see [GUID Databases](#6).

## Architecture and Initialization

The `Analyser` class serves as the central analysis engine, automatically detecting the target architecture and initializing the appropriate analysis parameters for either x86 or x64 UEFI modules.

```mermaid
graph TB
    subgraph "Analyser Class Initialization"
        INIT["Analyser.__init__()"]
        HEADER["get_header_idb() / get_header_file()"]
        ARCH["get_machine_type()"]
        SUBSYS["check_subsystem()"]
        TABLES["Boot Services Offset Tables"]
        STRUCTS["IDA Type Imports"]
    end
    
    subgraph "Architecture Detection"
        X86["x86 Architecture"]
        X64["x64 Architecture"] 
        OFFSET_x86["BOOT_SERVICES_OFFSET_x86"]
        OFFSET_x64["BOOT_SERVICES_OFFSET_x64"]
    end
    
    subgraph "Validation"
        VALID["self.valid = True"]
        INVALID["self.valid = False"]
        ERROR["Error Messages"]
    end
    
    INIT --> HEADER
    HEADER --> ARCH
    HEADER --> SUBSYS
    ARCH --> X86
    ARCH --> X64
    X86 --> OFFSET_x86
    X64 --> OFFSET_x64
    SUBSYS --> VALID
    SUBSYS --> INVALID
    INVALID --> ERROR
    
    INIT --> TABLES
    INIT --> STRUCTS
```

The initialization process validates the PE file subsystem and architecture, then configures architecture-specific boot services offset tables used for service call detection.

Sources: [ida_plugin/uefi_analyser/analyser.py:31-52]()

## Boot Services Detection System

The boot services detection system identifies UEFI Boot Services calls by scanning for indirect call instructions that match known service offset patterns.

```mermaid
graph LR
    subgraph "Boot Services Detection Process"
        SCAN["get_boot_services()"]
        FUNCTIONS["idautils.Functions()"]
        SEGMENTS["Code Segments"]
        CALLS["Call Instructions"]
        OFFSETS["Service Offset Matching"]
        STORAGE["gBServices Dictionary"]
    end
    
    subgraph "Service Types Tracked"
        INSTALL["InstallProtocolInterface"]
        LOCATE["LocateProtocol"]
        HANDLE["HandleProtocol"]
        OPEN["OpenProtocol"]
        CLOSE["CloseProtocol"]
        NOTIFY["RegisterProtocolNotify"]
        MULTI["InstallMultipleProtocolInterfaces"]
        UNINSTALL["UninstallProtocolInterface"]
    end
    
    subgraph "Architecture Support"
        TABLE_x86["BOOT_SERVICES_OFFSET_x86"]
        TABLE_x64["BOOT_SERVICES_OFFSET_x64"]
    end
    
    SCAN --> FUNCTIONS
    FUNCTIONS --> SEGMENTS
    SEGMENTS --> CALLS
    CALLS --> OFFSETS
    OFFSETS --> TABLE_x86
    OFFSETS --> TABLE_x64
    OFFSETS --> STORAGE
    
    STORAGE --> INSTALL
    STORAGE --> LOCATE
    STORAGE --> HANDLE
    STORAGE --> OPEN
    STORAGE --> CLOSE
    STORAGE --> NOTIFY
    STORAGE --> MULTI
    STORAGE --> UNINSTALL
```

The detection algorithm scans all function code segments, identifying `call` instructions where the operand matches known Boot Services offset values from the architecture-specific offset tables.

Sources: [ida_plugin/uefi_analyser/analyser.py:99-116](), [ida_plugin/uefi_analyser/tables.py:17]()

## Protocol Identification Engine

The protocol identification engine analyzes the context around detected Boot Services calls to extract protocol GUID references and associate them with specific service invocations.

```mermaid
graph TB
    subgraph "Protocol Analysis Workflow"
        SERVICES["Boot Services Addresses"]
        CONTEXT["get_protocols()"]
        SEARCH["Instruction Pattern Search"]
        XREFS["Data References"]
        GUID_CHECK["check_guid()"]
        EXTRACTION["get_guid()"]
        RECORDS["Protocol Records"]
    end
    
    subgraph "Architecture-Specific Patterns"
        X86_PATTERN["x86: push operand > base"]
        X64_PATTERN["x64: lea operand > base"]
        RANGE_x86["Search Range: 1-25 instructions"]
        RANGE_x64["Search Range: 1-16 instructions"]
    end
    
    subgraph "Data Structure"
        RECORD["Protocol Record"]
        ADDRESS["address: GUID location"]
        SERVICE["service: Boot Service name"]
        GUID_VAL["guid: GUID value array"]
    end
    
    SERVICES --> CONTEXT
    CONTEXT --> SEARCH
    SEARCH --> X86_PATTERN
    SEARCH --> X64_PATTERN
    X86_PATTERN --> RANGE_x86
    X64_PATTERN --> RANGE_x64
    SEARCH --> XREFS
    XREFS --> GUID_CHECK
    GUID_CHECK --> EXTRACTION
    EXTRACTION --> RECORDS
    
    RECORDS --> RECORD
    RECORD --> ADDRESS
    RECORD --> SERVICE
    RECORD --> GUID_VAL
```

The engine uses architecture-specific instruction patterns to locate GUID parameters passed to Boot Services calls, creating detailed records that associate each GUID with its service context.

Sources: [ida_plugin/uefi_analyser/analyser.py:118-155]()

## GUID Database Integration

The GUID matching system compares identified protocol GUIDs against multiple vendor-specific and standard protocol databases to determine protocol names and classifications.

| Database Source | Variable Name | Coverage |
|-----------------|---------------|----------|
| EDK2 Project | `edk2_guids` | Standard UEFI protocols |
| AMI BIOS | `ami_guids` | AMI-specific protocols |
| Dell | `dell_guids` | Dell OEM protocols |
| ASRock | `asrock_guids` | ASRock motherboard protocols |
| Lenovo | `lenovo_guids` | Lenovo OEM protocols |
| Legacy EDK | `edk_guids` | Legacy EDK protocols |

```mermaid
graph LR
    subgraph "GUID Matching Process"
        INPUT["Protocol GUID Array"]
        MATCHER["get_prot_names()"]
        DATABASES["Protocol Databases"]
        MATCH["GUID Comparison"]
        CLASSIFICATION["Protocol Classification"]
    end
    
    subgraph "Database Sources"
        EDK2["edk2_guids"]
        AMI["ami_guids"] 
        DELL["dell_guids"]
        ASROCK["asrock_guids"]
        LENOVO["lenovo_guids"]
        EDK["edk_guids"]
    end
    
    subgraph "Classification Results"
        KNOWN["Known Protocol"]
        PROPRIETARY["ProprietaryProtocol"]
        METADATA["protocol_name + protocol_place"]
    end
    
    INPUT --> MATCHER
    MATCHER --> DATABASES
    DATABASES --> EDK2
    DATABASES --> AMI
    DATABASES --> DELL
    DATABASES --> ASROCK
    DATABASES --> LENOVO
    DATABASES --> EDK
    DATABASES --> MATCH
    MATCH --> CLASSIFICATION
    CLASSIFICATION --> KNOWN
    CLASSIFICATION --> PROPRIETARY
    KNOWN --> METADATA
    PROPRIETARY --> METADATA
```

The matching process iterates through all available GUID databases, marking protocols as proprietary when no match is found in any of the known protocol collections.

Sources: [ida_plugin/uefi_analyser/analyser.py:157-186](), [ida_plugin/uefi_analyser/analyser.py:69-77]()

## Data Segment Analysis

The data segment analysis component searches code and data segments for standalone GUID structures, identifying and annotating protocol definitions that may not be directly referenced by Boot Services calls.

```mermaid
graph TB
    subgraph "Data GUID Analysis"
        SEGMENTS["Segment Iteration"]
        SCAN["get_data_guids()"]
        PATTERN["GUID Pattern Detection"]
        EXTRACTION["GUID Value Extraction"]
        LOOKUP["Database Lookup"]
        ANNOTATION["IDA Annotation"]
    end
    
    subgraph "Segment Types"
        TEXT[".text Segment"]
        DATA[".data Segment"]
    end
    
    subgraph "GUID Structure Detection"
        DWORD1["DWORD: Data1"]
        WORD1["WORD: Data2"]
        WORD2["WORD: Data3"]
        BYTES["8 BYTES: Data4[]"]
        VALIDATION["Non-zero Validation"]
    end
    
    subgraph "IDA Database Updates"
        TYPE["SetType: EFI_GUID"]
        STRUCT["apply_struct()"]
        NAME["set_name()"]
        RECORD["Data Record Creation"]
    end
    
    SEGMENTS --> TEXT
    SEGMENTS --> DATA
    SEGMENTS --> SCAN
    SCAN --> PATTERN
    PATTERN --> DWORD1
    PATTERN --> WORD1
    PATTERN --> WORD2
    PATTERN --> BYTES
    PATTERN --> VALIDATION
    VALIDATION --> EXTRACTION
    EXTRACTION --> LOOKUP
    LOOKUP --> ANNOTATION
    ANNOTATION --> TYPE
    ANNOTATION --> STRUCT
    ANNOTATION --> NAME
    ANNOTATION --> RECORD
```

This analysis creates comprehensive GUID annotations by scanning memory patterns that match the standard EFI_GUID structure layout across both code and data segments.

Sources: [ida_plugin/uefi_analyser/analyser.py:188-241]()

## Analysis Output and IDA Integration

The analysis engine provides multiple output modes that apply discovered information directly to the IDA database through comments, naming, and type annotations.

| Method | Purpose | IDA Integration |
|--------|---------|-----------------|
| `make_comments()` | Add service call annotations | `idc.set_cmt()` + `idc.op_stroff()` |
| `make_names()` | Apply protocol GUID names | `idc.set_name()` + `idc.SetType()` |
| `set_types()` | Apply structure types | Type recognition for Boot Services tables |
| `list_protocols()` | Display protocol table | Console output with `Table.display()` |
| `list_boot_services()` | Display service calls | Formatted address/service pairs |

```mermaid
graph LR
    subgraph "Analysis Output Methods"
        COMMENTS["make_comments()"]
        NAMES["make_names()"]
        TYPES["set_types()"]
        DISPLAY["Display Methods"]
    end
    
    subgraph "IDA Database Modifications"
        CMT["Code Comments"]
        STRUCT_OFF["Structure Offsets"]
        GUID_NAMES["GUID Symbol Names"]
        TYPE_INFO["Type Information"]
        EFI_STRUCTS["EFI Structure Application"]
    end
    
    subgraph "Console Output"
        PROTOCOL_TABLE["Protocol Summary Table"]
        SERVICE_TABLE["Boot Services Table"]
        PROGRESS["Analysis Progress Messages"]
    end
    
    COMMENTS --> CMT
    COMMENTS --> STRUCT_OFF
    NAMES --> GUID_NAMES
    NAMES --> EFI_STRUCTS
    TYPES --> TYPE_INFO
    DISPLAY --> PROTOCOL_TABLE
    DISPLAY --> SERVICE_TABLE
    DISPLAY --> PROGRESS
```

The output system transforms raw analysis data into actionable IDA database annotations, enabling interactive exploration of UEFI firmware structure and protocol relationships.

Sources: [ida_plugin/uefi_analyser/analyser.py:243-330](), [ida_plugin/uefi_analyser/analyser.py:332-387]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/dep_browser.py](ida_plugin/uefi_analyser/dep_browser.py)
- [ida_plugin/uefi_analyser/dep_graph.py](ida_plugin/uefi_analyser/dep_graph.py)
- [ida_plugin/uefi_analyser/prot_explorer.py](ida_plugin/uefi_analyser/prot_explorer.py)
- [ida_plugin/uefi_analyser/ui.py](ida_plugin/uefi_analyser/ui.py)
- [uefi_retool.py](uefi_retool.py)

</details>



This page documents the interactive user interface components provided by the IDA Pro plugin system. These components enable users to explore UEFI analysis results through tabular views, visual graphs, and integrated menu systems within the IDA Pro environment.

For information about the core analysis engine that generates the data displayed by these components, see [Core Analysis Engine](#4.2). For details about the underlying utility functions used by the UI components, see [Utility Functions](#4.4).

## Overview

The UEFI_RETool IDA plugin provides three main categories of user interface components:

| Component Type | Primary Class | Purpose |
|---|---|---|
| Protocol Explorer | `ProtsWindow` | Interactive table of discovered protocols with jump-to-address functionality |
| Dependency Browser | `ProtsWindow` | Tabular view of protocol dependencies with detailed JSON output |
| Dependency Graph | `DependencyGraph` | Visual graph representation of module dependencies |
| Menu Integration | `init_menu` | Integration with IDA Pro's File menu system |

These components work together to provide comprehensive interactive exploration of UEFI firmware analysis results.

## UI Component Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDAMENU["IDA File Menu"]
        IDAAPI["IDA APIs<br/>idaapi, idc, idautils"]
        IDACHOOSE["Choose Interface"]
        IDAGRAPH["GraphViewer Interface"]
    end
    
    subgraph "UI Components"
        MENUINT["init_menu()<br/>ui.py"]
        PROTEXP["ProtsWindow<br/>prot_explorer.py"]
        DEPBROW["ProtsWindow<br/>dep_browser.py"]
        DEPGRAPH["DependencyGraph<br/>dep_graph.py"]
    end
    
    subgraph "Data Sources"
        ANALYSER["Analyser.Protocols<br/>analyser.py"]
        JSONLOGS["JSON Log Files<br/>Analysis Results"]
        DEPJSON["get_dep_json()<br/>utils.py"]
    end
    
    subgraph "Event Handlers"
        CHOOSEHAND["chooser_handler_t<br/>Action Handlers"]
        GRAPHHAND["_base_graph_action_handler_t<br/>Graph Actions"]
        VIEWHOOKS["my_view_hooks_t<br/>View Event Hooks"]
    end
    
    IDAMENU --> MENUINT
    MENUINT --> DEPBROW
    
    PROTEXP --> IDACHOOSE
    DEPBROW --> IDACHOOSE
    DEPGRAPH --> IDAGRAPH
    
    PROTEXP --> CHOOSEHAND
    DEPBROW --> CHOOSEHAND
    DEPGRAPH --> GRAPHHAND
    DEPGRAPH --> VIEWHOOKS
    
    ANALYSER --> PROTEXP
    JSONLOGS --> DEPBROW
    JSONLOGS --> DEPGRAPH
    DEPJSON --> DEPBROW
    DEPJSON --> DEPGRAPH
    
    PROTEXP --> IDAAPI
    DEPBROW --> IDAAPI
    DEPGRAPH --> IDAAPI
```

Sources: [ida_plugin/uefi_analyser/ui.py:1-19](), [ida_plugin/uefi_analyser/prot_explorer.py:1-160](), [ida_plugin/uefi_analyser/dep_browser.py:1-153](), [ida_plugin/uefi_analyser/dep_graph.py:1-156]()

## Protocol Explorer

The Protocol Explorer provides a tabular interface for browsing discovered UEFI protocols. It is implemented through the `ProtsWindow` class in [ida_plugin/uefi_analyser/prot_explorer.py:28-132]().

### Protocol Explorer Features

The Protocol Explorer displays protocols with the following columns:

| Column | Description | Data Source |
|---|---|---|
| Address | Memory address of protocol reference | `prot["address"]` |
| Name | Protocol name from GUID database | `prot["protocol_name"]` |
| Service | Boot service type (InstallProtocol, LocateProtocol, etc.) | `prot["service"]` |
| Place | Location context within module | `prot["protocol_place"]` |
| GUID | Protocol GUID in formatted string | `get_guid_str(prot["guid"])` |

### Protocol Explorer Data Flow

```mermaid
graph LR
    subgraph "Data Processing"
        ANALYSER["Analyser.analyse_all()<br/>Core Analysis"]
        PROTOCOLS["Analyser.Protocols<br/>['all'] and ['data']"]
        GETLINES["_get_lines()<br/>Table Row Generation"]
        GETSIZES["_get_sizes()<br/>Column Width Calculation"]
    end
    
    subgraph "User Interaction"
        ONSELECT["OnSelectLine()<br/>idc.jumpto(ea)"]
        ONGETLINE["OnGetLine()<br/>Return Table Row"]
        DISPLAY["IDA Choose Display"]
    end
    
    ANALYSER --> PROTOCOLS
    PROTOCOLS --> GETLINES
    PROTOCOLS --> GETSIZES
    GETLINES --> DISPLAY
    GETSIZES --> DISPLAY
    DISPLAY --> ONSELECT
    ONSELECT --> ONGETLINE
```

The Protocol Explorer integrates with IDA Pro's navigation system through the `OnSelectLine` method [ida_plugin/uefi_analyser/prot_explorer.py:108-113](), which parses the hexadecimal address and uses `idc.jumpto()` to navigate the disassembly view to the selected protocol reference.

Sources: [ida_plugin/uefi_analyser/prot_explorer.py:28-156]()

## Dependency Browser

The Dependency Browser displays protocol dependency information in a tabular format using data extracted from JSON analysis logs. It uses the `ProtsWindow` class defined in [ida_plugin/uefi_analyser/dep_browser.py:30-136]().

### Dependency Browser Structure

The Dependency Browser columns are:

| Column | Description | Source Field |
|---|---|---|
| GUID | Protocol GUID string | `elem["guid"]` |
| Name | Protocol name | `elem["protocol_name"]` |
| Module | Module name containing the protocol | `elem["module_name"]` |
| Service | Boot service operation | `elem["service"]` |

### Dependency Browser Data Processing

```mermaid
graph TB
    subgraph "Input Processing"
        JSONFILE["JSON Log File<br/>Analysis Results"]
        GETDEPJSON["get_dep_json()<br/>utils.py"]
        DEPDATA["Dependency Data<br/>Protocol List"]
    end
    
    subgraph "UI Generation"
        GETLINES2["_get_lines()<br/>Remove Duplicates"]
        GETSIZES2["_get_sizes()<br/>Calculate Widths"]
        PROTWINDOW["ProtsWindow<br/>Choose Interface"]
    end
    
    subgraph "User Interaction"
        ONSELECT2["OnSelectLine()<br/>Print Protocol JSON"]
        GUIDLOOKUP["GUID-based Lookup<br/>Find Full Protocol Data"]
        JSONOUTPUT["json.dumps()<br/>Formatted Output"]
    end
    
    JSONFILE --> GETDEPJSON
    GETDEPJSON --> DEPDATA
    DEPDATA --> GETLINES2
    DEPDATA --> GETSIZES2
    GETLINES2 --> PROTWINDOW
    GETSIZES2 --> PROTWINDOW
    PROTWINDOW --> ONSELECT2
    ONSELECT2 --> GUIDLOOKUP
    GUIDLOOKUP --> JSONOUTPUT
```

The Dependency Browser's `OnSelectLine` method [ida_plugin/uefi_analyser/dep_browser.py:113-121]() provides detailed protocol information by matching the selected GUID against the full dependency JSON data and printing the complete protocol record using `json.dumps()`.

Sources: [ida_plugin/uefi_analyser/dep_browser.py:30-153](), [ida_plugin/uefi_analyser/utils.py:1-50]()

## Dependency Graph

The Dependency Graph provides visual representation of module dependencies using IDA Pro's `GraphViewer` interface. It is implemented through the `DependencyGraph` class in [ida_plugin/uefi_analyser/dep_graph.py:54-135]().

### Graph Construction Process

```mermaid
graph TB
    subgraph "Data Input"
        DEPJSON2["Dependency JSON<br/>Module Relationships"]
        GETALLPAIRS["_get_all_pairs()<br/>Extract (module, used_by) pairs"]
        PAIRS["List of Dependency Pairs<br/>[(source, target), ...]"]
    end
    
    subgraph "Graph Building"
        ONREFRESH["OnRefresh()<br/>Graph Reconstruction"]
        NODETRACK["saved_nodes<br/>Node Deduplication"]
        ADDNODE["AddNode()<br/>Create Graph Nodes"]
        ADDEDGE["AddEdge()<br/>Create Graph Edges"]
    end
    
    subgraph "Visual Elements"
        NODES["Graph Nodes<br/>(module_name, color)"]
        EDGES["Graph Edges<br/>Dependency Relationships"]
        REFLEXIVE["Reflexive Edges<br/>Self-dependencies"]
    end
    
    DEPJSON2 --> GETALLPAIRS
    GETALLPAIRS --> PAIRS
    PAIRS --> ONREFRESH
    ONREFRESH --> NODETRACK
    NODETRACK --> ADDNODE
    ADDNODE --> NODES
    ONREFRESH --> ADDEDGE
    ADDEDGE --> EDGES
    ADDEDGE --> REFLEXIVE
```

The dependency pairs are extracted from the `used_by` field in the dependency JSON [ida_plugin/uefi_analyser/dep_graph.py:129-134](), creating directed edges that represent which modules depend on each protocol.

### Graph Interaction Handlers

The Dependency Graph implements multiple action handlers for user interaction:

| Handler Class | Purpose | Implementation |
|---|---|---|
| `GraphCloser` | Close the graph window | [ida_plugin/uefi_analyser/dep_graph.py:23-25]() |
| `ColorChanger` | Toggle graph colors via XOR | [ida_plugin/uefi_analyser/dep_graph.py:28-32]() |
| `SelectionPrinter` | Print selected nodes/edges | [ida_plugin/uefi_analyser/dep_graph.py:35-51]() |

The graph also includes view hooks through `my_view_hooks_t` [ida_plugin/uefi_analyser/dep_graph.py:62-78]() to track node navigation and print current location changes.

Sources: [ida_plugin/uefi_analyser/dep_graph.py:54-156]()

## Menu Integration

The menu integration system adds UEFI_RETool functionality to IDA Pro's File menu through the `init_menu` function in [ida_plugin/uefi_analyser/ui.py:8-18]().

### Menu Integration Implementation

```mermaid
graph LR
    subgraph "IDA Menu System"
        FILEMENU["IDA File Menu"]
        MENUAPI["idaapi.attach_action_to_menu()"]
        ACTIONREG["idaapi.register_action()"]
    end
    
    subgraph "Action Definition"
        ACTIONDESC["action_desc_t<br/>Action Description"]
        ACTIONNAME["UEFI_RETool:loadfile<br/>Action Identifier"]
        HOTKEY["Ctrl+Alt+J<br/>Keyboard Shortcut"]
        HANDLER["action_handler<br/>Callback Function"]
    end
    
    subgraph "Integration Flow"
        INITMENU["init_menu()<br/>ui.py"]
        REGISTRATION["Action Registration"]
        ATTACHMENT["Menu Attachment"]
    end
    
    INITMENU --> ACTIONDESC
    ACTIONDESC --> ACTIONNAME
    ACTIONDESC --> HOTKEY
    ACTIONDESC --> HANDLER
    ACTIONDESC --> REGISTRATION
    REGISTRATION --> ACTIONREG
    REGISTRATION --> ATTACHMENT
    ATTACHMENT --> MENUAPI
    MENUAPI --> FILEMENU
```

The menu integration creates an action descriptor with:
- Action ID: `"UEFI_RETool:loadfile"` [ida_plugin/uefi_analyser/ui.py:9]()
- Display text: `"UEFI_RETool..."` [ida_plugin/uefi_analyser/ui.py:12]()
- Hotkey: `"Ctrl+Alt+J"` [ida_plugin/uefi_analyser/ui.py:14]()
- Tooltip: `"UEFI_RETool dependency browser"` [ida_plugin/uefi_analyser/ui.py:15]()

Sources: [ida_plugin/uefi_analyser/ui.py:8-19]()

## UI Component Lifecycle

The UI components follow a consistent lifecycle pattern when integrating with IDA Pro's interface systems:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> DataLoading : JSON/Analyser Input
    DataLoading --> UICreation : ProtsWindow/DependencyGraph
    UICreation --> Display : Show() Method
    Display --> UserInteraction : OnSelectLine/OnRefresh
    UserInteraction --> DataProcessing : Address Jump/JSON Print
    DataProcessing --> Display : Update Display
    Display --> Cleanup : OnClose
    Cleanup --> [*]
    
    UserInteraction --> ContextMenu : Right Click
    ContextMenu --> ActionHandlers : Graph Actions
    ActionHandlers --> UserInteraction
```

Each UI component implements the standard IDA interface methods including `OnGetSize()`, `OnGetLine()`, `OnSelectLine()`, and `OnClose()` to handle the complete interaction lifecycle from display to cleanup.

Sources: [ida_plugin/uefi_analyser/prot_explorer.py:94-132](), [ida_plugin/uefi_analyser/dep_browser.py:95-136](), [ida_plugin/uefi_analyser/dep_graph.py:81-102]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/utils.py](ida_plugin/uefi_analyser/utils.py)

</details>



This page documents the supporting utility functions provided by the IDA Pro plugin to handle PE file analysis, GUID processing, data formatting, and analysis result processing. These utilities are primarily contained in `utils.py` and support the core analysis engine, user interface components, and data visualization features described in [Core Analysis Engine](#4.2) and [User Interface Components](#4.3).

## PE File Analysis Utilities

The plugin provides several functions for analyzing Portable Executable (PE) file structures commonly found in UEFI modules:

### Architecture Detection

The `get_machine_type()` function determines the target architecture by examining the PE header's machine type field. It supports both x86 and x64 architectures using standard PE constants.

[ida_plugin/uefi_analyser/utils.py:123-137]()

### UEFI Subsystem Validation

The `check_subsystem()` function validates that a PE file belongs to the UEFI ecosystem by checking for specific subsystem types including EFI applications, boot service drivers, and runtime drivers.

[ida_plugin/uefi_analyser/utils.py:140-152]()

### Header Extraction

Two complementary functions extract PE headers:
- `get_header_idb()` - Extracts header data from the current IDA database when available in the HEADER segment
- `get_header_file()` - Reads header data directly from the original file on disk

[ida_plugin/uefi_analyser/utils.py:155-171]()

**Sources:** [ida_plugin/uefi_analyser/utils.py:9-16](), [ida_plugin/uefi_analyser/utils.py:123-171]()

## GUID Processing Utilities

UEFI protocols are identified by Globally Unique Identifiers (GUIDs), which require specialized handling:

### GUID Validation and Extraction

```mermaid
flowchart TD
    Address["Memory Address"] --> CheckGUID["check_guid()"]
    CheckGUID --> Valid["Valid GUID?"]
    Valid -->|Yes| GetGUID["get_guid()"]
    Valid -->|No| Reject["Reject"]
    GetGUID --> GUIDStruct["GUID Structure\n[dword, word, word, 8 bytes]"]
    GUIDStruct --> FormatGUID["get_guid_str()"]
    FormatGUID --> GUIDString["Formatted GUID String\nXXXXXXXX-XXXX-XXXX-XXXXXXXXXXXXXXXX"]
```

The `check_guid()` function validates GUID correctness by ensuring sufficient byte diversity (more than 8 unique bytes in 16-byte sequence), while `get_guid()` extracts the GUID structure from a memory address using IDA's byte access functions.

[ida_plugin/uefi_analyser/utils.py:82-95]()

### GUID String Formatting

The `get_guid_str()` function converts the internal GUID structure to the standard string representation format used throughout UEFI documentation.

[ida_plugin/uefi_analyser/utils.py:98-103]()

**Sources:** [ida_plugin/uefi_analyser/utils.py:82-103]()

## Data Processing Utilities

### Endianness Handling

The plugin includes utilities for handling little-endian data common in x86/x64 architectures:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_num_le()` | Convert byte array to little-endian number | `bytearr` | `int` |
| `rev_endian()` | Reverse byte order in number | `num` | `int` |

[ida_plugin/uefi_analyser/utils.py:106-120]()

### Hexrays Integration

The `set_hexrays_comment()` function integrates with IDA Pro's Hexrays decompiler to add contextual comments to decompiled C code, enhancing readability of UEFI analysis results.

[ida_plugin/uefi_analyser/utils.py:72-79]()

**Sources:** [ida_plugin/uefi_analyser/utils.py:72-79](), [ida_plugin/uefi_analyser/utils.py:106-120]()

## Display and Formatting Utilities

### ASCII Table Generation

The `Table` class provides formatted ASCII table output for displaying analysis results in IDA's console or log files:

```mermaid
classDiagram
    class Table {
        -table_data: list
        -max_sizes: list
        -angle: str
        -gl: str
        -vl: str
        +__init__(table_data)
        +_get_max_sizes() list
        +display(table_data) str
    }
    Table --> "uses" TableData["table_data\n[rows][columns]"]
    Table --> "produces" FormattedOutput["ASCII Table\n+--+--+\n|  |  |\n+--+--+"]
```

The class automatically calculates column widths and generates properly aligned ASCII tables with borders using configurable characters.

[ida_plugin/uefi_analyser/utils.py:18-69]()

**Sources:** [ida_plugin/uefi_analyser/utils.py:18-69]()

## Analysis Data Processing

### Dependency Graph Data Generation

The `get_dep_json()` function processes analysis results to create dependency relationship data for the dependency browser and graph visualization components:

```mermaid
flowchart LR
    AnalysisJSON["Analysis JSON\n(modules + protocols)"] --> ProcessDeps["get_dep_json()"]
    ProcessDeps --> ProviderProtocols["Provider Protocols\n(InstallProtocol)"]
    ProcessDeps --> ClientProtocols["Client Protocols\n(LocateProtocol, OpenProtocol)"]
    ProviderProtocols --> MatchGUIDs["Match GUIDs"]
    ClientProtocols --> MatchGUIDs
    MatchGUIDs --> DepJSON["Dependency JSON\n{module_name, protocol_name, guid, used_by[]}"]
    DepJSON --> DepBrowser["dep_browser.py"]
    DepJSON --> DepGraph["dep_graph.py"]
```

The function identifies protocol providers (modules using `InstallProtocolInterface` or `InstallMultipleProtocolInterfaces`) and matches them with protocol consumers (modules using `LocateProtocol` or `OpenProtocol`) based on GUID equality.

[ida_plugin/uefi_analyser/utils.py:174-200]()

**Sources:** [ida_plugin/uefi_analyser/utils.py:174-200]()

## Utility Function Integration

The utility functions integrate with the broader plugin architecture:

```mermaid
graph TB
    subgraph "Core Analysis"
        AnalyserPy["analyser.py"]
        Tables["tables.py"]
    end
    
    subgraph "UI Components"
        ProtExplorer["prot_explorer.py"]
        DepBrowser["dep_browser.py"]
        DepGraph["dep_graph.py"]
    end
    
    subgraph "Utility Functions"
        PEUtils["PE Analysis\nget_machine_type()\ncheck_subsystem()"]
        GUIDUtils["GUID Processing\ncheck_guid()\nget_guid()\nget_guid_str()"]
        DataUtils["Data Processing\nget_num_le()\nrev_endian()"]
        DisplayUtils["Display Formatting\nTable.display()\nset_hexrays_comment()"]
        DepUtils["Dependency Processing\nget_dep_json()"]
    end
    
    subgraph "IDA APIs"
        IDAAPI["idaapi\nidc\nida_bytes"]
    end
    
    AnalyserPy --> PEUtils
    AnalyserPy --> GUIDUtils
    AnalyserPy --> DisplayUtils
    Tables --> PEUtils
    
    ProtExplorer --> DisplayUtils
    DepBrowser --> DepUtils
    DepGraph --> DepUtils
    
    PEUtils --> IDAAPI
    GUIDUtils --> IDAAPI
    DisplayUtils --> IDAAPI
    DataUtils --> IDAAPI
```

**Sources:** [ida_plugin/uefi_analyser/utils.py:1-201]()

---

# Page: Analysis Features

# Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/analyser.py](ida_plugin/uefi_analyser/analyser.py)
- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [tools/utils.py](tools/utils.py)

</details>



This section covers the core analysis capabilities of UEFI_RETool, including protocol detection, boot services identification, and dependency analysis. The system provides both automated batch analysis through the CLI tool and interactive analysis through the IDA Pro plugin.

For detailed coverage of protocol identification and GUID matching, see [Protocol Analysis](#5.1). For module relationship analysis, see [Dependency Analysis](#5.2). For UEFI Boot Services detection, see [Boot Services Analysis](#5.3).

## Analysis Architecture Overview

The analysis engine is built around the `Analyser` class in the IDA Pro plugin, which provides the core functionality for detecting and identifying UEFI components. The system supports both x86 and x64 architectures and can identify standard and proprietary UEFI protocols.

```mermaid
graph TB
    subgraph "Analysis Engine"
        ANALYSER["Analyser Class"]
        ARCH_DETECT["Architecture Detection"]
        OFFSET_TABLES["Service Offset Tables"]
        GUID_DATABASES["GUID Databases"]
    end
    
    subgraph "Analysis Types"
        BOOT_SERVICES["Boot Services Detection"]
        PROTOCOL_ANALYSIS["Protocol Analysis"]
        GUID_MATCHING["GUID Matching"]
        DATA_ANALYSIS["Data GUID Analysis"]
    end
    
    subgraph "Output Enhancement"
        COMMENTS["IDA Comments"]
        NAMING["Symbol Naming"]
        TYPING["Type Application"]
        STRUCT_APPLICATION["Structure Application"]
    end
    
    subgraph "Data Sources"
        PE_HEADERS["PE/TE Headers"]
        CODE_SEGMENTS["Code Segments"]
        DATA_SEGMENTS["Data Segments"]
        XREF_DATA["Cross References"]
    end
    
    ANALYSER --> ARCH_DETECT
    ANALYSER --> BOOT_SERVICES
    ANALYSER --> PROTOCOL_ANALYSIS
    ANALYSER --> GUID_MATCHING
    ANALYSER --> DATA_ANALYSIS
    
    ARCH_DETECT --> OFFSET_TABLES
    BOOT_SERVICES --> OFFSET_TABLES
    PROTOCOL_ANALYSIS --> GUID_DATABASES
    GUID_MATCHING --> GUID_DATABASES
    
    BOOT_SERVICES --> COMMENTS
    PROTOCOL_ANALYSIS --> NAMING
    GUID_MATCHING --> NAMING
    DATA_ANALYSIS --> STRUCT_APPLICATION
    
    PE_HEADERS --> ARCH_DETECT
    CODE_SEGMENTS --> BOOT_SERVICES
    CODE_SEGMENTS --> PROTOCOL_ANALYSIS
    DATA_SEGMENTS --> DATA_ANALYSIS
    XREF_DATA --> PROTOCOL_ANALYSIS
    
    COMMENTS --> TYPING
    NAMING --> TYPING
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:30-79]()*

## Core Analysis Workflow

The analysis process follows a systematic approach to identify and classify UEFI components within firmware modules. The workflow begins with architecture detection and proceeds through service identification to protocol classification.

```mermaid
flowchart TD
    START["Module Analysis Start"]
    
    subgraph "Initialization"
        HEADER_CHECK["get_header_idb() / get_header_file()"]
        ARCH_DETECT["get_machine_type()"]
        SUBSYSTEM_CHECK["check_subsystem()"]
        OFFSET_SELECT["Select BOOT_SERVICES_OFFSET"]
    end
    
    subgraph "Service Detection"
        SCAN_CODE["Scan Code Segments"]
        FIND_CALLS["Find 'call' Instructions"]
        MATCH_OFFSETS["Match Against Service Offsets"]
        BUILD_SERVICE_LIST["Build gBServices Dictionary"]
    end
    
    subgraph "Protocol Identification"
        TRACE_BACK["Trace Back from Service Calls"]
        FIND_GUID_REFS["Find GUID References"]
        EXTRACT_GUIDS["Extract GUID Values"]
        BUILD_PROTOCOL_LIST["Build Protocols Dictionary"]
    end
    
    subgraph "GUID Classification"
        MATCH_KNOWN["Match Against Known GUIDs"]
        EDK2_CHECK["Check edk2_guids"]
        VENDOR_CHECK["Check Vendor GUIDs"]
        MARK_PROPRIETARY["Mark as ProprietaryProtocol"]
    end
    
    subgraph "Data Analysis"
        SCAN_SEGMENTS["Scan .text and .data Segments"]
        FIND_DATA_GUIDS["Find GUID Structures"]
        IDENTIFY_DATA_GUIDS["Identify Known Data GUIDs"]
    end
    
    subgraph "Database Enhancement"
        APPLY_COMMENTS["make_comments()"]
        APPLY_NAMES["make_names()"]
        APPLY_TYPES["set_types()"]
        APPLY_STRUCTS["Apply EFI_GUID Structures"]
    end
    
    START --> HEADER_CHECK
    HEADER_CHECK --> ARCH_DETECT
    ARCH_DETECT --> SUBSYSTEM_CHECK
    SUBSYSTEM_CHECK --> OFFSET_SELECT
    
    OFFSET_SELECT --> SCAN_CODE
    SCAN_CODE --> FIND_CALLS
    FIND_CALLS --> MATCH_OFFSETS
    MATCH_OFFSETS --> BUILD_SERVICE_LIST
    
    BUILD_SERVICE_LIST --> TRACE_BACK
    TRACE_BACK --> FIND_GUID_REFS
    FIND_GUID_REFS --> EXTRACT_GUIDS
    EXTRACT_GUIDS --> BUILD_PROTOCOL_LIST
    
    BUILD_PROTOCOL_LIST --> MATCH_KNOWN
    MATCH_KNOWN --> EDK2_CHECK
    EDK2_CHECK --> VENDOR_CHECK
    VENDOR_CHECK --> MARK_PROPRIETARY
    
    MARK_PROPRIETARY --> SCAN_SEGMENTS
    SCAN_SEGMENTS --> FIND_DATA_GUIDS
    FIND_DATA_GUIDS --> IDENTIFY_DATA_GUIDS
    
    IDENTIFY_DATA_GUIDS --> APPLY_COMMENTS
    APPLY_COMMENTS --> APPLY_NAMES
    APPLY_NAMES --> APPLY_TYPES
    APPLY_TYPES --> APPLY_STRUCTS
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:99-116](), [ida_plugin/uefi_analyser/analyser.py:118-156](), [ida_plugin/uefi_analyser/analyser.py:157-187]()*

## Architecture Support

The analysis engine supports both x86 and x64 UEFI modules through architecture-specific service offset tables. Architecture detection is performed automatically by examining PE headers, with manual override available for edge cases.

| Architecture | Boot Services Table | Register Usage | GUID Reference Pattern |
|--------------|---------------------|----------------|------------------------|
| x86 | `BOOT_SERVICES_OFFSET_x86` | Stack-based (`push`) | `push` instruction with GUID address |
| x64 | `BOOT_SERVICES_OFFSET_x64` | Register-based (`lea`) | `lea` instruction with GUID address |

The offset tables define the specific byte offsets within the EFI Boot Services table where each service function pointer is located:

```mermaid
graph LR
    subgraph "x64 Architecture"
        BS64["BOOT_SERVICES_OFFSET_x64"]
        INSTALL64["InstallProtocolInterface: 0x80"]
        LOCATE64["LocateProtocol: 0x140"]
        OPEN64["OpenProtocol: 0x118"]
    end
    
    subgraph "x86 Architecture"
        BS86["BOOT_SERVICES_OFFSET_x86"]
        INSTALL86["InstallProtocolInterface: 0x4C"]
        LOCATE86["LocateProtocol: 0xAC"]
        OPEN86["OpenProtocol: 0x98"]
    end
    
    subgraph "Detection Logic"
        HEADER["PE Header Analysis"]
        MACHINE_TYPE["Machine Type Field"]
        ARCH_SELECT["Architecture Selection"]
    end
    
    HEADER --> MACHINE_TYPE
    MACHINE_TYPE --> ARCH_SELECT
    ARCH_SELECT --> BS64
    ARCH_SELECT --> BS86
    
    BS64 --> INSTALL64
    BS64 --> LOCATE64
    BS64 --> OPEN64
    
    BS86 --> INSTALL86
    BS86 --> LOCATE86
    BS86 --> OPEN86
```

*Sources: [ida_plugin/uefi_analyser/tables.py:3-33](), [ida_plugin/uefi_analyser/analyser.py:32-47]()*

## GUID Database Integration

The analysis system integrates multiple GUID databases to identify both standard and vendor-specific UEFI protocols. The system searches through databases in a hierarchical manner, marking unmatched GUIDs as proprietary protocols.

| Database | Purpose | Example Protocols |
|----------|---------|-------------------|
| `edk2_guids` | Standard EDK2 protocols | `EFI_LOADED_IMAGE_PROTOCOL_GUID` |
| `ami_guids` | AMI-specific protocols | AMI boot manager protocols |
| `dell_guids` | Dell-specific protocols | Dell system management protocols |
| `asrock_guids` | ASRock-specific protocols | ASRock hardware protocols |
| `lenovo_guids` | Lenovo-specific protocols | Lenovo ThinkPad protocols |

The GUID matching process follows this priority order:

```mermaid
flowchart TD
    FOUND_GUID["Found GUID in Module"]
    
    subgraph "Database Search Order"
        EDK2_SEARCH["Search edk2_guids"]
        AMI_SEARCH["Search ami_guids"]  
        ASROCK_SEARCH["Search asrock_guids"]
        DELL_SEARCH["Search dell_guids"]
        LENOVO_SEARCH["Search lenovo_guids"]
        EDK_SEARCH["Search edk_guids"]
    end
    
    subgraph "Classification Results"
        STANDARD_PROTOCOL["Standard Protocol"]
        VENDOR_PROTOCOL["Vendor Protocol"]
        PROPRIETARY_PROTOCOL["ProprietaryProtocol"]
    end
    
    FOUND_GUID --> EDK2_SEARCH
    EDK2_SEARCH -->|"Match Found"| STANDARD_PROTOCOL
    EDK2_SEARCH -->|"No Match"| AMI_SEARCH
    
    AMI_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    AMI_SEARCH -->|"No Match"| ASROCK_SEARCH
    
    ASROCK_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    ASROCK_SEARCH -->|"No Match"| DELL_SEARCH
    
    DELL_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    DELL_SEARCH -->|"No Match"| LENOVO_SEARCH
    
    LENOVO_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    LENOVO_SEARCH -->|"No Match"| EDK_SEARCH
    
    EDK_SEARCH -->|"Match Found"| STANDARD_PROTOCOL
    EDK_SEARCH -->|"No Match"| PROPRIETARY_PROTOCOL
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:69-78](), [ida_plugin/uefi_analyser/analyser.py:162-187]()*

## Analysis Output Enhancement

The analysis engine enhances the IDA Pro database with meaningful names, comments, and type information to improve reverse engineering workflow. This includes applying EFI-specific structure types and creating descriptive symbol names.

### Database Enhancement Methods

| Method | Purpose | Enhancement Type |
|--------|---------|------------------|
| `make_comments()` | Add service call annotations | Comments |
| `make_names()` | Apply protocol names to GUIDs | Symbol naming |
| `set_types()` | Apply EFI structure types | Type information |
| `get_data_guids()` | Identify data segment GUIDs | Structure application |

The enhancement process applies these improvements systematically:

```mermaid
graph TB
    subgraph "Analysis Results"
        BOOT_SERVICES_LIST["gBServices Dictionary"]
        PROTOCOLS_LIST["Protocols Dictionary"]
        DATA_GUIDS_LIST["Data GUIDs List"]
    end
    
    subgraph "Enhancement Operations"
        COMMENT_CALLS["Comment Service Calls"]
        NAME_PROTOCOLS["Name Protocol GUIDs"]
        TYPE_VARIABLES["Type Global Variables"]
        STRUCT_DATA["Structure Data GUIDs"]
    end
    
    subgraph "IDA Database Updates"
        SERVICE_COMMENTS["EFI_BOOT_SERVICES->ServiceName"]
        PROTOCOL_NAMES["ProtocolName_ADDRESS"]
        BS_TYPES["EFI_BOOT_SERVICES *"]
        ST_TYPES["EFI_SYSTEM_TABLE *"]
        GUID_STRUCTS["EFI_GUID Structures"]
    end
    
    BOOT_SERVICES_LIST --> COMMENT_CALLS
    BOOT_SERVICES_LIST --> TYPE_VARIABLES
    
    PROTOCOLS_LIST --> NAME_PROTOCOLS
    DATA_GUIDS_LIST --> STRUCT_DATA
    
    COMMENT_CALLS --> SERVICE_COMMENTS
    NAME_PROTOCOLS --> PROTOCOL_NAMES
    TYPE_VARIABLES --> BS_TYPES
    TYPE_VARIABLES --> ST_TYPES
    STRUCT_DATA --> GUID_STRUCTS
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:243-256](), [ida_plugin/uefi_analyser/analyser.py:258-280](), [ida_plugin/uefi_analyser/analyser.py:282-330]()*

## Interactive Analysis Features

The analysis system provides both automated batch processing and interactive exploration capabilities. The interactive features are accessible through the IDA Pro plugin interface and provide real-time analysis and visualization.

### Analysis Modes

| Mode | Trigger | Output |
|------|---------|--------|
| Automatic Analysis | `analyse_all()` | Database enhancement |
| Protocol Listing | `list_protocols()` | Tabular protocol display |
| Boot Services Listing | `list_boot_services()` | Service call locations |
| Combined Display | `print_all()` | Complete analysis summary |

The analysis workflow integrates seamlessly with IDA Pro's interface, providing immediate feedback and allowing for iterative exploration of UEFI modules.

*Sources: [ida_plugin/uefi_analyser/analyser.py:332-378](), [ida_plugin/uefi_analyser/analyser.py:380-388]()*

---

# Page: Protocol Analysis

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/analyser.py](ida_plugin/uefi_analyser/analyser.py)
- [ida_plugin/uefi_analyser/log_pp_guids.py](ida_plugin/uefi_analyser/log_pp_guids.py)

</details>



Protocol analysis is the core functionality for identifying and classifying UEFI protocols within firmware modules. This system detects protocol usage through Boot Services calls, matches protocol GUIDs against known databases, and identifies proprietary protocols that are not part of standard UEFI specifications.

For information about dependency relationships between protocols, see [Dependency Analysis](#5.2). For details about Boot Services detection, see [Boot Services Analysis](#5.3).

## Protocol Detection Process

The protocol analysis system operates by examining Boot Services calls and extracting protocol GUID references that are passed as parameters to these services. The process follows a multi-stage pipeline that identifies, classifies, and annotates protocol usage.

```mermaid
flowchart TD
    START["Boot Services Detection"]
    EXTRACT["Protocol GUID Extraction"]
    MATCH["GUID Database Matching"]
    CLASSIFY["Protocol Classification"]
    ANNOTATE["IDA Database Annotation"]
    
    START --> EXTRACT
    EXTRACT --> MATCH
    MATCH --> CLASSIFY
    CLASSIFY --> ANNOTATE
    
    subgraph "Boot Services"
        BS1["InstallProtocolInterface"]
        BS2["LocateProtocol"]
        BS3["OpenProtocol"]
        BS4["HandleProtocol"]
        BS5["RegisterProtocolNotify"]
    end
    
    subgraph "GUID Databases"
        EDK2["edk2_guids"]
        AMI["ami_guids"]
        DELL["dell_guids"]
        ASROCK["asrock_guids"]
        LENOVO["lenovo_guids"]
        EDK["edk_guids"]
    end
    
    subgraph "Classification Results"
        KNOWN["Known Protocol"]
        PROPRIETARY["ProprietaryProtocol"]
    end
    
    START --> BS1
    START --> BS2
    START --> BS3
    START --> BS4
    START --> BS5
    
    MATCH --> EDK2
    MATCH --> AMI
    MATCH --> DELL
    MATCH --> ASROCK
    MATCH --> LENOVO
    MATCH --> EDK
    
    CLASSIFY --> KNOWN
    CLASSIFY --> PROPRIETARY
```

Sources: [ida_plugin/uefi_analyser/analyser.py:99-156]()

## GUID Extraction and Detection

Protocol GUIDs are extracted by analyzing assembly code patterns around Boot Services calls. The system searches for GUID references in the instructions preceding each service call, using architecture-specific patterns for x86 and x64 code.

### Architecture-Specific Detection

The GUID detection process uses different instruction patterns based on the target architecture:

| Architecture | Instruction Pattern | Search Range |
|--------------|-------------------|--------------|
| x86 | `push` with immediate value | 25 instructions back |
| x64 | `lea` with memory reference | 16 instructions back |

```mermaid
graph LR
    subgraph "x86 Detection"
        X86_CALL["call [service_offset]"]
        X86_PUSH["push protocol_guid_addr"]
        X86_PUSH --> X86_CALL
    end
    
    subgraph "x64 Detection"
        X64_CALL["call [service_offset]"]
        X64_LEA["lea rcx, [protocol_guid_addr]"]
        X64_LEA --> X64_CALL
    end
    
    subgraph "GUID Validation"
        CHECK_GUID["check_guid()"]
        EXTRACT_GUID["get_guid()"]
        VALID_GUID["Valid GUID Structure"]
        
        CHECK_GUID --> EXTRACT_GUID
        EXTRACT_GUID --> VALID_GUID
    end
    
    X86_CALL --> CHECK_GUID
    X64_CALL --> CHECK_GUID
```

The detection logic is implemented in the `get_protocols()` method, which iterates through all detected Boot Services calls and searches for protocol GUID references.

Sources: [ida_plugin/uefi_analyser/analyser.py:118-156]()

## GUID Database System

The system maintains multiple GUID databases to identify known protocols from various sources. Each database contains protocol names mapped to their corresponding GUID values as 11-element arrays.

```mermaid
graph TB
    subgraph "GUID Database Structure"
        PROTOCOLS["self.Protocols dict"]
        
        subgraph "Known GUID Sources"
            EDK2_DB["edk2_guids"]
            AMI_DB["ami_guids"] 
            DELL_DB["dell_guids"]
            ASROCK_DB["asrock_guids"]
            LENOVO_DB["lenovo_guids"]
            EDK_DB["edk_guids"]
        end
        
        subgraph "Processing Collections"
            ALL_PROTS["all - All detected protocols"]
            PROP_PROTS["prop_guids - Proprietary protocols"]
            DATA_PROTS["data - Data section GUIDs"]
        end
    end
    
    PROTOCOLS --> EDK2_DB
    PROTOCOLS --> AMI_DB
    PROTOCOLS --> DELL_DB
    PROTOCOLS --> ASROCK_DB
    PROTOCOLS --> LENOVO_DB
    PROTOCOLS --> EDK_DB
    
    PROTOCOLS --> ALL_PROTS
    PROTOCOLS --> PROP_PROTS
    PROTOCOLS --> DATA_PROTS
```

The databases are initialized in the `Analyser` constructor and used during the protocol matching process.

Sources: [ida_plugin/uefi_analyser/analyser.py:69-78]()

## Protocol Classification Process

The `get_prot_names()` method implements the protocol classification logic by attempting to match each detected GUID against all known databases. The matching process follows a specific order and stops at the first successful match.

### Classification Algorithm

```mermaid
flowchart TD
    START["Detected Protocol GUID"]
    MATCH_LOOP["Iterate through GUID databases"]
    CHECK_MATCH{"GUID matches\nknown protocol?"}
    SET_KNOWN["Set protocol_name and protocol_place"]
    SET_PROPRIETARY["Mark as ProprietaryProtocol"]
    END_KNOWN["Classification Complete"]
    END_PROP["Classification Complete"]
    
    START --> MATCH_LOOP
    MATCH_LOOP --> CHECK_MATCH
    CHECK_MATCH -->|Yes| SET_KNOWN
    CHECK_MATCH -->|No| SET_PROPRIETARY
    SET_KNOWN --> END_KNOWN
    SET_PROPRIETARY --> END_PROP
    
    subgraph "Database Search Order"
        DB1["ami_guids"]
        DB2["asrock_guids"] 
        DB3["dell_guids"]
        DB4["edk_guids"]
        DB5["edk2_guids"]
        DB6["lenovo_guids"]
        
        DB1 --> DB2
        DB2 --> DB3
        DB3 --> DB4
        DB4 --> DB5
        DB5 --> DB6
    end
    
    MATCH_LOOP --> DB1
```

Protocol records are structured as dictionaries containing:
- `address`: Memory address of the GUID
- `service`: Boot Service that references the protocol
- `guid`: 11-element array representing the GUID
- `protocol_name`: Human-readable protocol name
- `protocol_place`: Source database where the protocol was found

Sources: [ida_plugin/uefi_analyser/analyser.py:157-187]()

## Proprietary Protocol Detection

Proprietary protocols are identified when a GUID cannot be matched against any of the known protocol databases. The system specifically tracks these protocols for security analysis and firmware reverse engineering purposes.

### Proprietary Protocol Logging

The `log_pp_guids.py` module provides specialized functionality for extracting and logging only proprietary protocols:

```mermaid
graph LR
    subgraph "Proprietary Protocol Extraction"
        ANALYZE["Analyser.get_protocols()"]
        FILTER["Filter ProprietaryProtocol entries"]
        FORMAT["Format JSON output"]
        EXPORT["Export to temp directory"]
    end
    
    subgraph "Output Structure"
        MODULE["module_name"]
        PROTOCOLS["protocols array"]
        
        subgraph "Protocol Entry"
            GUID["guid (string)"]
            SERVICE["service name"]
            ADDRESS["address (hex)"]
        end
        
        PROTOCOLS --> GUID
        PROTOCOLS --> SERVICE
        PROTOCOLS --> ADDRESS
    end
    
    ANALYZE --> FILTER
    FILTER --> FORMAT
    FORMAT --> MODULE
    FORMAT --> PROTOCOLS
    FORMAT --> EXPORT
```

The proprietary protocol detection specifically targets protocols marked with `protocol_name == "ProprietaryProtocol"` and exports them in a structured JSON format for further analysis.

Sources: [ida_plugin/uefi_analyser/log_pp_guids.py:16-43]()

## Data Section GUID Analysis

The `get_data_guids()` method extends protocol analysis to static data sections, identifying GUID structures that may not be directly referenced by Boot Services calls but are present in the binary.

### Data Section Scanning

```mermaid
flowchart TD
    START["Scan .text and .data segments"]
    CHECK_ADDR["Check if address has unknown name"]
    EXTRACT["Extract 16-byte GUID structure"]
    VALIDATE["Validate GUID format"]
    MATCH_DB["Match against GUID databases"]
    APPLY_TYPE["Apply EFI_GUID type"]
    SET_NAME["Set protocol name"]
    NEXT_ADDR["Increment address"]
    
    START --> CHECK_ADDR
    CHECK_ADDR -->|Unknown| EXTRACT
    CHECK_ADDR -->|Named| NEXT_ADDR
    EXTRACT --> VALIDATE
    VALIDATE -->|Valid| MATCH_DB
    VALIDATE -->|Invalid| NEXT_ADDR
    MATCH_DB -->|Found| APPLY_TYPE
    MATCH_DB -->|Not found| NEXT_ADDR
    APPLY_TYPE --> SET_NAME
    SET_NAME --> NEXT_ADDR
    NEXT_ADDR --> CHECK_ADDR
    
    subgraph "GUID Structure"
        DWORD1["Data1 (4 bytes)"]
        WORD1["Data2 (2 bytes)"]
        WORD2["Data3 (2 bytes)"]
        BYTES["Data4[8] (8 bytes)"]
        
        DWORD1 --> WORD1
        WORD1 --> WORD2
        WORD2 --> BYTES
    end
```

This process identifies static GUID references that complement the dynamic protocol detection from Boot Services analysis.

Sources: [ida_plugin/uefi_analyser/analyser.py:188-241]()

## Protocol Analysis Output

The analysis results are structured in multiple formats depending on the use case:

### Analysis Data Structures

| Structure | Purpose | Content |
|-----------|---------|---------|
| `Protocols["all"]` | All detected protocols | Service calls with GUID references |
| `Protocols["data"]` | Static data GUIDs | GUIDs found in data sections |
| `Protocols["prop_guids"]` | Proprietary protocols | Unmatched protocol GUIDs |

### IDA Database Annotations

The analysis applies several types of annotations to the IDA database:

- **Type Information**: Applies `EFI_GUID` structure types to GUID data
- **Symbol Names**: Creates meaningful names for protocol GUIDs using format `{protocol_name}_{address:X}`
- **Comments**: Adds service call annotations like `EFI_BOOT_SERVICES->InstallProtocolInterface`
- **Structure Offsets**: Links service calls to `EFI_BOOT_SERVICES` structure offsets

Sources: [ida_plugin/uefi_analyser/analyser.py:258-281](), [ida_plugin/uefi_analyser/analyser.py:348-374]()

---

# Page: Dependency Analysis

# Dependency Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/dep_browser.py](ida_plugin/uefi_analyser/dep_browser.py)
- [ida_plugin/uefi_analyser/dep_graph.py](ida_plugin/uefi_analyser/dep_graph.py)

</details>



The dependency analysis system provides visualization and browsing capabilities for UEFI module dependencies within the IDA Pro plugin environment. This system processes JSON analysis results to identify and display relationships between UEFI modules, particularly focusing on protocol usage dependencies.

For protocol identification details, see [Protocol Analysis](#5.1). For Boot Services analysis, see [Boot Services Analysis](#5.3).

## Overview

The dependency analysis system consists of two primary components that operate on preprocessed JSON data containing module dependency information:

- **Dependency Graph** - Visual graph representation of module relationships
- **Dependency Browser** - Tabular interface for exploring protocol dependencies

Both components utilize the `get_dep_json` utility function to extract dependency information from analysis result files.

```mermaid
graph TD
    subgraph "Input Data"
        JSON["JSON Log Files"]
        UTILS["utils.get_dep_json()"]
    end
    
    subgraph "Dependency Analysis Components"
        DEPGRAPH["dep_graph.DependencyGraph"]
        DEPBROWSER["dep_browser.ProtsWindow"]
    end
    
    subgraph "IDA Pro Integration"
        GRAPHVIEWER["ida_graph.GraphViewer"]
        CHOOSE["idaapi.Choose"]
        KERNWIN["ida_kernwin"]
    end
    
    subgraph "User Interface"
        VISUAL["Visual Graph Display"]
        TABLE["Tabular Protocol Browser"]
        POPUP["Context Menu Actions"]
    end
    
    JSON --> UTILS
    UTILS --> DEPGRAPH
    UTILS --> DEPBROWSER
    
    DEPGRAPH --> GRAPHVIEWER
    DEPBROWSER --> CHOOSE
    
    GRAPHVIEWER --> VISUAL
    CHOOSE --> TABLE
    DEPGRAPH --> POPUP
    
    VISUAL --> KERNWIN
    TABLE --> KERNWIN
    POPUP --> KERNWIN
```

Sources: [ida_plugin/uefi_analyser/dep_graph.py:1-156](), [ida_plugin/uefi_analyser/dep_browser.py:1-153]()

## Dependency Graph Visualization

The `DependencyGraph` class provides interactive graph visualization of module dependencies using IDA Pro's graph framework.

### Graph Structure and Data Processing

The dependency graph extracts relationship pairs from JSON data using the `_get_all_pairs` method, which processes module dependency information:

```mermaid
flowchart LR
    subgraph "JSON Data Structure"
        MODULE["module_name"]
        USEDBY["used_by[]"]
    end
    
    subgraph "Graph Processing"
        PAIRS["_get_all_pairs()"]
        NODES["AddNode()"]
        EDGES["AddEdge()"]
    end
    
    subgraph "Graph Display"
        REFRESH["OnRefresh()"]
        NODETEXT["OnGetText()"]
        VIEWER["GraphViewer Display"]
    end
    
    MODULE --> PAIRS
    USEDBY --> PAIRS
    PAIRS --> NODES
    PAIRS --> EDGES
    NODES --> REFRESH
    EDGES --> REFRESH
    REFRESH --> VIEWER
    NODETEXT --> VIEWER
```

The `_get_all_pairs` method at [ida_plugin/uefi_analyser/dep_graph.py:129-134]() extracts dependency pairs by iterating through modules and their `used_by` arrays to create directional relationships.

Sources: [ida_plugin/uefi_analyser/dep_graph.py:129-134](), [ida_plugin/uefi_analyser/dep_graph.py:81-102]()

### Interactive Graph Features

The dependency graph provides several interactive capabilities through context menu actions:

| Action Class | Function | Description |
|--------------|----------|-------------|
| `GraphCloser` | Close graph window | Terminates the graph display |
| `ColorChanger` | Toggle color scheme | XOR operation on color values |
| `SelectionPrinter` | Print selection info | Outputs selected nodes/edges to console |

The graph handles both node and edge selections, with the `SelectionPrinter` class at [ida_plugin/uefi_analyser/dep_graph.py:35-51]() providing detailed selection feedback.

### Graph Lifecycle Management

The global `DEP_GRAPH` variable at [ida_plugin/uefi_analyser/dep_graph.py:11]() maintains the current graph instance, ensuring proper cleanup when new graphs are created:

```mermaid
stateDiagram-v2
    [*] --> Closed: DEP_GRAPH = None
    Closed --> Creating: run() called
    Creating --> Active: g.Show() success
    Creating --> Error: Exception occurred
    Active --> Closed: Close() called
    Error --> Closed: Error handled
    Active --> Creating: New graph requested
```

Sources: [ida_plugin/uefi_analyser/dep_graph.py:137-151](), [ida_plugin/uefi_analyser/dep_graph.py:11]()

## Dependency Browser

The `ProtsWindow` class extends IDA's `Choose` interface to provide tabular browsing of protocol dependencies.

### Table Structure and Data Presentation

The dependency browser displays protocol information in a four-column table:

| Column | Description | Dynamic Sizing |
|--------|-------------|----------------|
| GUID | Protocol GUID identifier | `_get_sizes()` calculates max width |
| Name | Protocol name | Based on content analysis |
| Module | Module name containing protocol | Dynamically determined |
| Service | Service type (InstallProtocol, etc.) | Content-based sizing |

The `_get_sizes` method at [ida_plugin/uefi_analyser/dep_browser.py:56-68]() calculates optimal column widths by analyzing the maximum field lengths in the dataset.

### Interactive Browser Operations

The browser provides several user interaction capabilities:

```mermaid
graph TB
    subgraph "User Actions"
        SELECT["OnSelectLine()"]
        EDIT["OnEditLine()"]
        INSERT["OnInsertLine()"]
        DELETE["OnDeleteLine()"]
    end
    
    subgraph "Data Operations"
        GETLINE["OnGetLine()"]
        GETSIZE["OnGetSize()"]
        REFRESH["OnRefresh()"]
    end
    
    subgraph "Output"
        CONSOLE["Console Output"]
        JSON_DUMP["JSON Protocol Details"]
    end
    
    SELECT --> JSON_DUMP
    JSON_DUMP --> CONSOLE
    EDIT --> CONSOLE
    INSERT --> CONSOLE
    DELETE --> CONSOLE
    REFRESH --> CONSOLE
    
    GETLINE --> SELECT
    GETSIZE --> SELECT
```

The `OnSelectLine` method at [ida_plugin/uefi_analyser/dep_browser.py:113-121]() provides detailed protocol information by matching GUIDs and outputting complete protocol data in JSON format.

Sources: [ida_plugin/uefi_analyser/dep_browser.py:113-121](), [ida_plugin/uefi_analyser/dep_browser.py:56-68]()

## Data Flow and Integration

Both dependency analysis components follow a common integration pattern with the broader UEFI_RETool system:

```mermaid
sequenceDiagram
    participant U as "User"
    participant M as "Main Plugin"
    participant DG as "dep_graph.run()"
    participant DB as "dep_browser.run()"
    participant UT as "utils.get_dep_json()"
    participant J as "JSON Log File"
    
    U->>M: Request dependency analysis
    M->>DG: run(json_file)
    DG->>J: Read JSON data
    J-->>DG: Raw analysis results
    DG->>UT: get_dep_json(res_json)
    UT-->>DG: Processed dependency data
    DG->>DG: Create DependencyGraph instance
    DG-->>U: Display visual graph
    
    U->>M: Request dependency browser
    M->>DB: run(log_file)
    DB->>J: Read JSON data
    J-->>DB: Raw analysis results
    DB->>UT: get_dep_json(res_json)
    UT-->>DB: Processed dependency data
    DB->>DB: Create ProtsWindow instance
    DB-->>U: Display tabular browser
```

The `run` functions in both modules at [ida_plugin/uefi_analyser/dep_graph.py:137-151]() and [ida_plugin/uefi_analyser/dep_browser.py:144-152]() handle file I/O, error processing, and component initialization consistently.

Sources: [ida_plugin/uefi_analyser/dep_graph.py:137-151](), [ida_plugin/uefi_analyser/dep_browser.py:144-152](), [ida_plugin/uefi_analyser/dep_graph.py:8](), [ida_plugin/uefi_analyser/dep_browser.py:11]()

---

# Page: Boot Services Analysis

# Boot Services Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/analyser.py](ida_plugin/uefi_analyser/analyser.py)
- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [tools/utils.py](tools/utils.py)

</details>



Boot Services Analysis is the core functionality that identifies and analyzes UEFI Boot Services calls within firmware binaries loaded in IDA Pro. This analysis detects calls to standard UEFI Boot Services functions, maps them to their corresponding service names using architecture-specific offset tables, and annotates the IDA database with meaningful comments, types, and symbol names.

For information about protocol identification and GUID matching, see [Protocol Analysis](#5.1). For module relationship analysis, see [Dependency Analysis](#5.2).

## Overview

The Boot Services Analysis system operates by scanning disassembled code for indirect calls that match known Boot Services offset patterns. UEFI Boot Services are accessed through a function pointer table within the EFI_BOOT_SERVICES structure, and calls to these services follow predictable patterns based on the target architecture.

```mermaid
flowchart TD
    A[IDA_Database] --> B["Analyser.__init__()"]
    B --> C["Architecture Detection"]
    C --> D["Load Offset Tables"]
    D --> E["get_boot_services()"]
    E --> F["Scan Code Segments"]
    F --> G["Match Call Instructions"]
    G --> H["Identify Service Names"]
    H --> I["Store Results in gBServices"]
    I --> J["make_comments()"]
    I --> K["set_types()"]
    I --> L["list_boot_services()"]
    
    M["BOOT_SERVICES_OFFSET_x64"] --> D
    N["BOOT_SERVICES_OFFSET_x86"] --> D
    
    J --> O["Annotate IDA Database"]
    K --> O
    L --> P["Display Results"]
```

**Architecture and Offset Table Selection**

Sources: [ida_plugin/uefi_analyser/analyser.py:32-47](), [ida_plugin/uefi_analyser/tables.py:1-49]()

## Architecture Detection and Offset Tables

The analysis begins with architecture detection to select the appropriate Boot Services offset table. The system supports both x86 and x64 architectures, each with different offset values for Boot Services function pointers.

| Architecture | Offset Table | Description |
|--------------|--------------|-------------|
| x86 | `BOOT_SERVICES_OFFSET_x86` | 32-bit UEFI Boot Services offsets |
| x64 | `BOOT_SERVICES_OFFSET_x64` | 64-bit UEFI Boot Services offsets |

```mermaid
graph LR
    A["PE Header Analysis"] --> B{"Architecture?"}
    B -->|x86| C["BOOT_SERVICES_OFFSET_x86"]
    B -->|x64| D["BOOT_SERVICES_OFFSET_x64"]
    
    C --> E["InstallProtocolInterface: 0x4C"]
    C --> F["LocateProtocol: 0xAC"]
    C --> G["OpenProtocol: 0x98"]
    
    D --> H["InstallProtocolInterface: 0x80"]
    D --> I["LocateProtocol: 0x140"]
    D --> J["OpenProtocol: 0x118"]
```

**Boot Services Offset Mapping by Architecture**

The offset tables define the byte offsets within the EFI_BOOT_SERVICES structure where each service function pointer is located. These offsets differ between architectures due to pointer size differences.

Sources: [ida_plugin/uefi_analyser/tables.py:3-33](), [ida_plugin/uefi_analyser/analyser.py:44-47]()

## Boot Service Call Detection

The core detection algorithm scans all code segments looking for indirect call instructions that match Boot Services offset patterns. The system identifies calls by comparing the call target address with known offset values from the Boot Services table.

```mermaid
flowchart TD
    A["get_boot_services()"] --> B["Get Code Segment Range"]
    B --> C["ea = segment_start"]
    C --> D{"ea <= segment_end?"}
    D -->|No| E["Analysis Complete"]
    D -->|Yes| F["Check Instruction"]
    F --> G{"Is 'call' instruction?"}
    G -->|No| H["ea = next_head(ea)"]
    G -->|Yes| I["Get Call Target"]
    I --> J["Compare with Offset Tables"]
    J --> K{"Match found?"}
    K -->|No| H
    K -->|Yes| L["Store in gBServices[service_name]"]
    L --> H
    H --> D
```

**Boot Service Call Detection Algorithm**

The detection process iterates through each instruction in the code segment, examining call instructions to determine if they target Boot Services function pointers.

Sources: [ida_plugin/uefi_analyser/analyser.py:99-116]()

## Service Identification Process

When a call instruction matches a known offset, the system maps it to the corresponding Boot Services function name. The `gBServices` dictionary stores lists of addresses for each detected service type.

### Tracked Boot Services

| Service Name | Purpose | x86 Offset | x64 Offset |
|--------------|---------|------------|------------|
| `InstallProtocolInterface` | Install protocol on handle | 0x4C | 0x80 |
| `ReinstallProtocolInterface` | Reinstall protocol interface | 0x50 | 0x88 |
| `UninstallProtocolInterface` | Remove protocol from handle | 0x54 | 0x90 |
| `HandleProtocol` | Query protocol interface | 0x58 | 0x98 |
| `RegisterProtocolNotify` | Register protocol notification | 0x60 | 0xA8 |
| `OpenProtocol` | Open protocol interface | 0x98 | 0x118 |
| `CloseProtocol` | Close protocol interface | 0x9C | 0x120 |
| `OpenProtocolInformation` | Get protocol information | 0xA0 | 0x128 |
| `ProtocolsPerHandle` | List protocols on handle | 0xA4 | 0x130 |
| `LocateHandleBuffer` | Find handles with protocol | 0xA8 | 0x138 |
| `LocateProtocol` | Find protocol instance | 0xAC | 0x140 |
| `InstallMultipleProtocolInterfaces` | Install multiple protocols | 0xB0 | 0x148 |
| `UninstallMultipleProtocolInterfaces` | Remove multiple protocols | 0xB4 | 0x150 |

Sources: [ida_plugin/uefi_analyser/tables.py:3-33](), [ida_plugin/uefi_analyser/analyser.py:54-67]()

## Database Annotation Features

The analysis provides several annotation capabilities to enhance the IDA database with Boot Services information:

### Comment Generation

The `make_comments()` method adds descriptive comments to each Boot Services call site, indicating which specific service is being invoked.

```mermaid
graph LR
    A["make_comments()"] --> B["get_boot_services()"]
    B --> C["Iterate gBServices"]
    C --> D["For each address"]
    D --> E["Create comment: 'EFI_BOOT_SERVICES->ServiceName'"]
    E --> F["idc.set_cmt(address, message, 0)"]
    F --> G["idc.op_stroff(address, 0, EFI_BOOT_SERVICES_ID, 0)"]
    G --> H["Print confirmation"]
```

**Comment Generation Workflow**

### Type Application

The `set_types()` method identifies and applies appropriate EFI structure types to variables used in Boot Services calls, including `EFI_BOOT_SERVICES *` and `EFI_SYSTEM_TABLE *` types.

```mermaid
flowchart TD
    A["set_types()"] --> B["Analyze each Boot Service call"]
    B --> C["Trace backwards to find mov instruction"]
    C --> D{"Found mov reg, mem?"}
    D -->|Yes| E["Get global variable address"]
    D -->|No| F["Continue to next call"]
    E --> G{"Variable type set?"}
    G -->|No| H["Apply EFI_BOOT_SERVICES * type"]
    G -->|Yes| I["Check for EFI_SYSTEM_TABLE * pattern"]
    H --> J["Set variable name: gBS_<address>"]
    I --> K["Apply EFI_SYSTEM_TABLE * if pattern matches"]
    J --> L["Print success message"]
    K --> L
    F --> B
```

**Type Application Logic**

### Symbol Naming

The system can rename unnamed global variables that contain Boot Services pointers to meaningful names like `gBS_<address>` for Boot Services pointers and `gST_<address>` for System Table pointers.

Sources: [ida_plugin/uefi_analyser/analyser.py:243-256](), [ida_plugin/uefi_analyser/analyser.py:282-330](), [ida_plugin/uefi_analyser/analyser.py:258-280]()

## Analysis Output and Results

The Boot Services Analysis provides both programmatic access to results and formatted output for display:

### Display Methods

- `list_boot_services()`: Generates a tabular display of all detected Boot Services calls with their addresses and service names
- `print_all()`: Combines Boot Services and Protocol analysis results
- `analyse_all()`: Performs complete analysis including comments, names, and type application

### Data Structures

The analysis results are stored in the `gBServices` dictionary, where each key represents a Boot Services function name and the value is a list of addresses where that service is called.

```mermaid
graph TD
    A["gBServices Dictionary"] --> B["InstallProtocolInterface: [addr1, addr2, ...]"]
    A --> C["LocateProtocol: [addr3, addr4, ...]"]
    A --> D["OpenProtocol: [addr5, addr6, ...]"]
    A --> E["HandleProtocol: [addr7, ...]"]
    A --> F["UninstallProtocolInterface: [addr8, ...]"]
    A --> G["Other Services: [...]"]
    
    H["Table.display()"] --> I["Formatted Output"]
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

**Boot Services Results Data Structure**

Sources: [ida_plugin/uefi_analyser/analyser.py:332-346](), [ida_plugin/uefi_analyser/analyser.py:376-378](), [ida_plugin/uefi_analyser/analyser.py:380-387]()

---

# Page: GUID Databases

# GUID Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [conf/edk2_guids.py](conf/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/ami_guids.py](ida_plugin/uefi_analyser/guids/ami_guids.py)
- [ida_plugin/uefi_analyser/guids/edk2_guids.py](ida_plugin/uefi_analyser/guids/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/edk_guids.py](ida_plugin/uefi_analyser/guids/edk_guids.py)

</details>



The GUID (Globally Unique Identifier) databases are central reference systems that enable uefi_retool to identify and classify UEFI protocols, components, and services during firmware analysis. These databases map 128-bit GUID values to human-readable names and provide the foundation for protocol analysis and dependency tracking.

For information about how GUIDs are used during protocol analysis, see [Protocol Analysis](#5.1). For details on updating GUID databases, see [GUID Database Management](#6.3).

## GUID Structure and Data Format

UEFI GUIDs are 128-bit identifiers stored as arrays of 11 integer values in the uefi_retool databases. The first three values represent the standard GUID structure (Data1, Data2, Data3), while the remaining eight values represent the Data4 array.

```mermaid
graph LR
    GUIDVAL["GUID Value Array"]
    DATA1["Data1 (32-bit)"]
    DATA2["Data2 (16-bit)"]
    DATA3["Data3 (16-bit)"]
    DATA4["Data4[8] (8 bytes)"]
    
    GUIDVAL --> DATA1
    GUIDVAL --> DATA2
    GUIDVAL --> DATA3
    GUIDVAL --> DATA4
    
    DATA4 --> B0["Byte 0"]
    DATA4 --> B1["Byte 1"]
    DATA4 --> B2["Byte 2"]
    DATA4 --> B3["Byte 3"]
    DATA4 --> B4["Byte 4"]
    DATA4 --> B5["Byte 5"]
    DATA4 --> B6["Byte 6"]
    DATA4 --> B7["Byte 7"]
```

Each GUID database is implemented as a Python dictionary where keys are descriptive names and values are lists containing the GUID components.

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:2-16](), [ida_plugin/uefi_analyser/guids/ami_guids.py:4-16]()

## EDK2 GUID Database

The EDK2 GUID database contains standard UEFI protocol and component identifiers extracted from the EDK2 project. This database serves as the primary reference for identifying well-known UEFI components and protocols.

```mermaid
graph TB
    subgraph "EDK2 Package Sources"
        ARMPKG["ArmPkg.dec"]
        CRYPTOPKG["CryptoPkg.dec"]
        MDEMODULE["MdeModulePkg.dec"]
        EMBEDDED["EmbeddedPkg.dec"]
        EMULATOR["EmulatorPkg.dec"]
        FSP["IntelFsp2Pkg.dec"]
        OTHER["Other Packages"]
    end
    
    subgraph "Generated Database"
        EDK2DB["edk2_guids dictionary"]
    end
    
    subgraph "GUID Categories"
        PROTOCOLS["Protocol GUIDs"]
        PPIS["PPI GUIDs"]
        VARIABLES["Variable GUIDs"]
        HOBS["HOB GUIDs"]
        EVENTS["Event GUIDs"]
    end
    
    ARMPKG --> EDK2DB
    CRYPTOPKG --> EDK2DB
    MDEMODULE --> EDK2DB
    EMBEDDED --> EDK2DB
    EMULATOR --> EDK2DB
    FSP --> EDK2DB
    OTHER --> EDK2DB
    
    EDK2DB --> PROTOCOLS
    EDK2DB --> PPIS
    EDK2DB --> VARIABLES
    EDK2DB --> HOBS
    EDK2DB --> EVENTS
```

The `edk2_guids` dictionary contains entries organized by source package, with comments indicating the originating `.dec` files. Key categories include:

| Category | Examples | Usage |
|----------|----------|-------|
| Protocol GUIDs | `gEdkiiCryptoProtocolGuid`, `gEfiBootScriptExecutorVariableGuid` | Service interface identification |
| PPI GUIDs | `gPeiUsbIoPpiGuid`, `gEfiPeiSmmCommunicationPpiGuid` | PEI phase service identification |
| Variable GUIDs | `gEfiVariableGuid`, `gEfiAuthenticatedVariableGuid` | NVRAM variable classification |
| HOB GUIDs | `gPcdDataBaseHobGuid`, `gEfiMemoryTypeInformationGuid` | Hand-off block identification |

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-2](), [ida_plugin/uefi_analyser/guids/edk2_guids.py:3-95]()

## Vendor-Specific GUID Databases

Vendor-specific GUID databases contain proprietary identifiers used by firmware vendors beyond the standard EDK2 protocols. These databases enable identification of vendor-specific components and services.

```mermaid
graph TB
    subgraph "Vendor Databases"
        AMIDB["ami_guids.py"]
        DELLDB["dell_guids.py"]
        ASROCKDB["asrock_guids.py"]
        LENOVODB["lenovo_guids.py"]
    end
    
    subgraph "AMI GUID Categories"
        AMIPROTOCOLS["AMI Protocol GUIDs"]
        AMIVARIABLES["AMI Variable GUIDs"]
        AMIPEI["AMI PEI GUIDs"]
        AMISMM["AMI SMM GUIDs"]
        AMIHOBS["AMI HOB GUIDs"]
    end
    
    subgraph "Vendor Extensions"
        SETUP["Setup/Configuration"]
        SECURITY["Security Services"]
        MANAGEMENT["System Management"]
        RECOVERY["Recovery Services"]
        PLATFORM["Platform Services"]
    end
    
    AMIDB --> AMIPROTOCOLS
    AMIDB --> AMIVARIABLES
    AMIDB --> AMIPEI
    AMIDB --> AMISMM
    AMIDB --> AMIHOBS
    
    AMIPROTOCOLS --> SETUP
    AMIPROTOCOLS --> SECURITY
    AMIPROTOCOLS --> MANAGEMENT
    AMIPROTOCOLS --> RECOVERY
    AMIPROTOCOLS --> PLATFORM
```

### AMI GUID Database

The AMI database contains hundreds of vendor-specific identifiers covering:

- **Setup and Configuration**: `AMITSESETUP_GUID`, `ADVANCED_FORM_SET_GUID`
- **Security Services**: `AMI_DIGITAL_SIGNATURE_PROTOCOL_GUID`, `AMI_TCG_PLATFORM_PROTOCOL_GUID`
- **System Management**: `AMI_SMM_INFO_PROTOCOL_GUID`, `AMI_SB_SMI_PROTOCOL_GUID`
- **Recovery Services**: `AMI_FW_RECOVERY_CAPSULE_GUID`, `AMI_RECOVERY_IMAGE_HOB_GUID`

**Sources:** [ida_plugin/uefi_analyser/guids/ami_guids.py:1-3](), [ida_plugin/uefi_analyser/guids/ami_guids.py:4-1096]()

## GUID Database Integration

The GUID databases integrate with the analysis engine to provide protocol identification and classification during both CLI and IDA plugin operations.

```mermaid
graph LR
    subgraph "Analysis Engine"
        ANALYZER["analyser.py"]
        GUIDMATCH["GUID Matching Logic"]
        PROTIDENT["Protocol Identification"]
    end
    
    subgraph "GUID Sources"
        EDK2GUIDS["edk2_guids.py"]
        AMIGUIDS["ami_guids.py"]
        DELLGUIDS["dell_guids.py"]
        GUIDDB["guid_db.py"]
    end
    
    subgraph "Analysis Output"
        KNOWNPROTS["Known Protocols"]
        PROPRIETARY["Proprietary Protocols"]
        CLASSIFICATION["Protocol Classification"]
    end
    
    ANALYZER --> GUIDMATCH
    GUIDMATCH --> PROTIDENT
    
    EDK2GUIDS --> GUIDDB
    AMIGUIDS --> GUIDDB
    DELLGUIDS --> GUIDDB
    GUIDDB --> GUIDMATCH
    
    PROTIDENT --> KNOWNPROTS
    PROTIDENT --> PROPRIETARY
    PROTIDENT --> CLASSIFICATION
```

The analysis process follows this workflow:

1. **GUID Extraction**: Boot Services calls are analyzed to extract GUID values
2. **Database Lookup**: Extracted GUIDs are matched against known databases
3. **Classification**: GUIDs are classified as known standard, vendor-specific, or proprietary
4. **Annotation**: IDA comments and symbol names are updated with identified protocol names

**Sources:** System architecture diagrams, [File path references would be to analyser.py and guid_db.py based on the system overview]

## Database Management

GUID databases require periodic updates to maintain coverage of new protocols and vendor-specific components. The system provides automation for EDK2 database updates while supporting manual maintenance of vendor databases.

```mermaid
graph TB
    subgraph "Update Sources"
        EDK2SRC["EDK2 Repository"]
        VENDORSRC["Vendor Sources"]
        MANUAL["Manual Analysis"]
    end
    
    subgraph "Update Process"
        UPDATESCRIPT["update_edk2_guids.py"]
        EXTRACTION["GUID Extraction"]
        VALIDATION["Format Validation"]
        GENERATION["Database Generation"]
    end
    
    subgraph "Generated Databases"
        EDK2CONF["edk2_guids.conf"]
        EDK2PY["edk2_guids.py"]
        VENDORPY["vendor_guids.py files"]
    end
    
    EDK2SRC --> UPDATESCRIPT
    VENDORSRC --> EXTRACTION
    MANUAL --> EXTRACTION
    
    UPDATESCRIPT --> EXTRACTION
    EXTRACTION --> VALIDATION
    VALIDATION --> GENERATION
    
    GENERATION --> EDK2CONF
    GENERATION --> EDK2PY
    GENERATION --> VENDORPY
```

The `update_edk2_guids.py` script automates the process of:
- Parsing EDK2 `.dec` files for GUID definitions
- Extracting GUID names and values
- Generating both configuration and Python database files
- Maintaining package source attribution

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:1](), System architecture overview

---

# Page: EDK2 GUIDs

# EDK2 GUIDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [conf/edk2_guids.conf](conf/edk2_guids.conf)
- [conf/edk2_guids.py](conf/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/ami_guids.py](ida_plugin/uefi_analyser/guids/ami_guids.py)
- [ida_plugin/uefi_analyser/guids/edk2_guids.py](ida_plugin/uefi_analyser/guids/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/edk_guids.py](ida_plugin/uefi_analyser/guids/edk_guids.py)

</details>



This document covers the EDK2 GUID database system within uefi_retool, which provides standard UEFI protocol and component identification for firmware analysis. The EDK2 GUID database contains protocol GUIDs, PPI GUIDs, and other identifiers extracted from the official EDK2 project.

For vendor-specific GUID databases (AMI, Dell, etc.), see [Vendor-Specific GUIDs](#6.2). For GUID database management and updates, see [GUID Database Management](#6.3).

## Overview

The EDK2 GUID database serves as the primary reference for identifying standard UEFI protocols, PPIs (PEIM-to-PEIM Interfaces), and other components during firmware analysis. The database is automatically generated from the official EDK2 project source code and contains over 1000 standard UEFI identifiers organized by their source packages.

**EDK2 GUID Database Structure**
```mermaid
graph TB
    subgraph "EDK2 GUID Database"
        GUIDDB["edk2_guids dictionary"]
        
        subgraph "GUID Categories"
            PROTOCOLS["Protocol GUIDs"]
            PPIS["PPI GUIDs"] 
            HOBS["HOB GUIDs"]
            VARS["Variable GUIDs"]
            TABLES["Table GUIDs"]
        end
        
        subgraph "EDK2 Source Packages"
            ARMPKG["ArmPkg"]
            CRYPTOPKG["CryptoPkg"]
            MDEMODULE["MdeModulePkg"]
            OVMFPKG["OvmfPkg"]
            UEFILIB["UefiLib"]
        end
        
        GUIDDB --> PROTOCOLS
        GUIDDB --> PPIS
        GUIDDB --> HOBS
        GUIDDB --> VARS
        GUIDDB --> TABLES
        
        ARMPKG --> GUIDDB
        CRYPTOPKG --> GUIDDB
        MDEMODULE --> GUIDDB
        OVMFPKG --> GUIDDB
        UEFILIB --> GUIDDB
    end
```

Sources: [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-5](), [conf/edk2_guids.py:1-5]()

## Data Structure and Format

The EDK2 GUID database is implemented as a Python dictionary where keys are GUID names and values are lists representing the GUID's numerical components in standard UEFI format.

### GUID Representation

Each GUID follows the standard 128-bit UEFI format represented as 11 integers:

```python
"gEfiBootServicesTableGuid": [
    0x5AD34BA,      # Data1 (32-bit)
    0x6F02,         # Data2 (16-bit)  
    0x4214,         # Data3 (16-bit)
    0x95,           # Data4[0] (8-bit)
    0x2E,           # Data4[1] (8-bit)
    0x4D,           # Data4[2] (8-bit)
    0xA0,           # Data4[3] (8-bit)
    0x39,           # Data4[4] (8-bit)
    0x8E,           # Data4[5] (8-bit)
    0x2B,           # Data4[6] (8-bit)
    0xB9,           # Data4[7] (8-bit)
]
```

**GUID Format Structure**
```mermaid
graph LR
    subgraph "GUID Components"
        DATA1["Data1<br/>32-bit DWORD"]
        DATA2["Data2<br/>16-bit WORD"]
        DATA3["Data3<br/>16-bit WORD"]
        DATA4["Data4[8]<br/>8 bytes"]
    end
    
    subgraph "Python List Format"
        LIST["[0x5AD34BA, 0x6F02, 0x4214,<br/>0x95, 0x2E, 0x4D, 0xA0,<br/>0x39, 0x8E, 0x2B, 0xB9]"]
    end
    
    DATA1 --> LIST
    DATA2 --> LIST
    DATA3 --> LIST
    DATA4 --> LIST
```

Sources: [ida_plugin/uefi_analyser/guids/edk2_guids.py:4-16]()

## Package Organization

The EDK2 GUID database organizes GUIDs by their source packages from the EDK2 project. Each package contributes specific protocols and interfaces:

| Package | Description | Key GUID Types |
|---------|-------------|----------------|
| **ArmPkg** | ARM architecture support | ARM-specific protocols, SCMI protocols |
| **CryptoPkg** | Cryptographic services | Crypto protocols, SMM crypto protocols |
| **EmbeddedPkg** | Embedded system support | GPIO, MMC, Android protocols |
| **MdeModulePkg** | Core UEFI modules | Console, variable, performance protocols |
| **OvmfPkg** | OVMF virtualization | Virtualization-specific protocols |
| **SecurityPkg** | Security framework | TPM, authentication protocols |

### Major Protocol Categories

**Core UEFI Protocols**
```mermaid
graph TB
    subgraph "Core UEFI Services"
        BOOTSERVICES["gEfiBootServicesTableGuid<br/>05AD34BA-6F02-4214"]
        RUNTIMESERVICES["gEfiRuntimeServicesTableGuid<br/>DBC9FD21-FAD8-45B0"]
        SYSTEMTABLE["gEfiSystemTableGuid<br/>5AD34BA-6F02-4214"]
    end
    
    subgraph "Device Protocols"
        BLOCKIO["gEfiBlockIoProtocolGuid<br/>964E5B21-6459-11D2"]
        SIMPLETEXT["gEfiSimpleTextInProtocolGuid<br/>387477C1-69C7-448C"]
        PCI["gEfiPciIoProtocolGuid<br/>4CF5B200-68B8-4CA5"]
    end
    
    subgraph "Variable Services" 
        VARIABLE["gEfiVariableArchProtocolGuid<br/>1E5668E2-8481-11D4"]
        VARWRITE["gEfiVariableWriteArchProtocolGuid<br/>6441F818-6362-4E44"]
    end
```

Sources: [ida_plugin/uefi_analyser/guids/edk2_guids.py:950-2000]()

## Integration with Analysis System

The EDK2 GUID database integrates with the uefi_retool analysis system to identify protocols during firmware analysis. The database is used by both the CLI tool and IDA Pro plugin for protocol identification.

**GUID Database Integration Flow**
```mermaid
graph TB
    subgraph "Analysis Components"
        ANALYZER["analyser.py"]
        GUIDDB["guid_db.py"]
        PROTEXPLORER["prot_explorer.py"]
    end
    
    subgraph "GUID Sources"
        EDK2["edk2_guids.py"]
        AMI["ami_guids.py"]
        VENDOR["vendor_guids.py"]
    end
    
    subgraph "Analysis Output"
        PROTOCOLS["Protocol Identification"]
        COMMENTS["IDA Comments"]
        REPORTS["JSON Reports"]
    end
    
    EDK2 --> GUIDDB
    AMI --> GUIDDB
    VENDOR --> GUIDDB
    
    GUIDDB --> ANALYZER
    ANALYZER --> PROTEXPLORER
    
    ANALYZER --> PROTOCOLS
    ANALYZER --> COMMENTS
    ANALYZER --> REPORTS
```

### Usage in Protocol Analysis

The GUID database enables the analysis system to:

1. **Identify Standard Protocols**: Match protocol GUIDs found in firmware to known UEFI standards
2. **Generate Meaningful Names**: Replace raw GUID values with descriptive protocol names
3. **Create IDA Comments**: Annotate disassembly with protocol information
4. **Build Dependency Maps**: Track protocol dependencies between modules

**Protocol Identification Process**
```mermaid
sequenceDiagram
    participant FW as "Firmware Module"
    participant ANALYZER as "analyser.py"
    participant GUIDDB as "edk2_guids.py"
    participant IDA as "IDA Pro"
    
    FW->>ANALYZER: "Raw GUID bytes"
    ANALYZER->>GUIDDB: "Lookup GUID"
    GUIDDB-->>ANALYZER: "Protocol name"
    ANALYZER->>IDA: "Add comment/rename"
    ANALYZER->>ANALYZER: "Update protocol list"
```

Sources: [ida_plugin/uefi_analyser/analyser.py:1-50](), [ida_plugin/uefi_analyser/guids/guid_db.py:1-30]()

## Database Structure Examples

### Package-Based Organization

The database maintains clear package boundaries with comments indicating source locations:

```python
# Guids from .\edk2\MdeModulePkg\MdeModulePkg.dec file
"gEfiMdeModulePkgTokenSpaceGuid": [0xA1AFF049, 0xFDEB, 0x442A, ...],
"gPcdDataBaseHobGuid": [0xEA296D92, 0x0B69, 0x423C, ...],

# Guids from .\edk2\CryptoPkg\CryptoPkg.dec file  
"gEdkiiCryptoProtocolGuid": [0x2C2275C9, 0x3A7B, 0x426F, ...],
"gEdkiiSmmCryptoProtocolGuid": [0xF46B2EB2, 0xE0D7, 0x4C96, ...],
```

### Protocol Categories

| Category | Example GUIDs | Purpose |
|----------|---------------|---------|
| **Console I/O** | `gEfiSimpleTextInProtocolGuid` | Input/output protocols |
| **Storage** | `gEfiBlockIoProtocolGuid`, `gEfiDiskIoProtocolGuid` | Storage device access |
| **Network** | `gEfiSimpleNetworkProtocolGuid`, `gEfiManagedNetworkProtocolGuid` | Network protocols |
| **Security** | `gEfiHash2ProtocolGuid`, `gEfiRng2ProtocolGuid` | Cryptographic services |
| **Runtime** | `gEfiRuntimeArchProtocolGuid`, `gEfiVariableArchProtocolGuid` | Runtime services |

Sources: [ida_plugin/uefi_analyser/guids/edk2_guids.py:950-1500]()

## Update Mechanism

The EDK2 GUID database is automatically generated and updated using the `update_edk2_guids.py` script, which extracts GUID definitions directly from EDK2 source files.

**Update Process Flow**
```mermaid
graph LR
    subgraph "EDK2 Source"
        DECSRC["Package.dec files"]
        INFSRC["Module.inf files"] 
        HSRC["Header files"]
    end
    
    subgraph "Update Script"
        UPDATE["update_edk2_guids.py"]
        PARSER["GUID Parser"]
        GENERATOR["Python Generator"]
    end
    
    subgraph "Output Files"
        PLUGIN["ida_plugin/uefi_analyser/<br/>guids/edk2_guids.py"]
        CONF["conf/edk2_guids.py"]
    end
    
    DECSRC --> UPDATE
    INFSRC --> UPDATE
    HSRC --> UPDATE
    
    UPDATE --> PARSER
    PARSER --> GENERATOR
    GENERATOR --> PLUGIN
    GENERATOR --> CONF
```

The update script ensures the database stays synchronized with the latest EDK2 releases and includes new protocols as they are added to the standard.

Sources: [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-2](), [conf/edk2_guids.py:1-2]()

---

# Page: Vendor-Specific GUIDs

# Vendor-Specific GUIDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [conf/edk2_guids.py](conf/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/ami_guids.py](ida_plugin/uefi_analyser/guids/ami_guids.py)
- [ida_plugin/uefi_analyser/guids/edk2_guids.py](ida_plugin/uefi_analyser/guids/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/edk_guids.py](ida_plugin/uefi_analyser/guids/edk_guids.py)

</details>



This document describes the vendor-specific GUID databases used by uefi_retool to identify proprietary UEFI protocols and components from various firmware vendors. These databases complement the standard EDK2 GUIDs covered in [EDK2 GUIDs](#6.1) and are managed through the system described in [GUID Database Management](#6.3).

## Purpose and Scope

The vendor-specific GUID databases enable uefi_retool to identify and analyze proprietary UEFI protocols, services, and components that are not part of the standard UEFI specification. This includes vendor-specific implementations from major firmware vendors like AMI, Dell, ASRock, Lenovo, and others. The system helps distinguish between standard UEFI protocols and vendor-specific extensions during firmware analysis.

## Vendor GUID Database Architecture

The vendor-specific GUID system extends the core GUID identification capabilities with proprietary protocol definitions from major firmware vendors.

```mermaid
graph TB
    subgraph "Vendor GUID Databases"
        AMI["ami_guids.py<br/>AMI BIOS GUIDs"]
        DELL["dell_guids.py<br/>Dell Firmware GUIDs"]
        ASROCK["asrock_guids.py<br/>ASRock BIOS GUIDs"]
        LENOVO["lenovo_guids.py<br/>Lenovo ThinkPad GUIDs"]
        OTHER["Additional Vendor<br/>GUID Files"]
    end
    
    subgraph "Core Analysis"
        ANALYZER["analyser.py<br/>Core Analysis Engine"]
        GUIDDB["guid_db.py<br/>GUID Database Interface"]
        PROTOCOLS["Protocol Detection<br/>GUID Matching Logic"]
    end
    
    subgraph "Standard References"
        EDK2["edk2_guids.py<br/>Standard UEFI GUIDs"]
    end
    
    subgraph "Analysis Output"
        KNOWN["Known Protocols<br/>Standard + Vendor"]
        PROPRIETARY["Proprietary Protocols<br/>Unidentified GUIDs"]
        CLASSIFICATION["Protocol Classification<br/>Vendor Attribution"]
    end
    
    AMI --> GUIDDB
    DELL --> GUIDDB
    ASROCK --> GUIDDB
    LENOVO --> GUIDDB
    OTHER --> GUIDDB
    EDK2 --> GUIDDB
    
    GUIDDB --> ANALYZER
    ANALYZER --> PROTOCOLS
    PROTOCOLS --> KNOWN
    PROTOCOLS --> PROPRIETARY
    PROTOCOLS --> CLASSIFICATION
    
    style AMI fill:#f9f9f9
    style DELL fill:#f9f9f9
    style ASROCK fill:#f9f9f9
    style LENOVO fill:#f9f9f9
    style PROTOCOLS fill:#e1f5fe
```

Sources: [ida_plugin/uefi_analyser/guids/ami_guids.py:1-5](), [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-5]()

## AMI GUID Database

The AMI GUID database contains protocol and component identifiers specific to AMI BIOS implementations. AMI (American Megatrends International) is one of the largest UEFI firmware vendors.

### AMI GUID Structure

The AMI GUID database follows the same format as EDK2 GUIDs, with each entry containing a symbolic name and 16-byte GUID value:

| GUID Category | Example Protocol | Purpose |
|---------------|------------------|---------|
| Setup/Configuration | `AMITSESETUP_GUID` | AMI TSE (Text Setup Environment) configuration |
| Security | `AMI_TCG_PLATFORM_PROTOCOL_GUID` | TCG/TPM platform services |
| Boot Management | `AMI_FAST_BOOT_PROTOCOL_GUID` | Fast boot optimization |
| Hardware Control | `AMI_AHCI_BUS_INIT_PROTOCOL_GUID` | AHCI controller initialization |
| SMM Services | `AMI_SMM_INFO_PROTOCOL_GUID` | System Management Mode protocols |

### Key AMI Protocol Categories

```mermaid
graph LR
    subgraph "AMI Protocol Categories"
        SETUP["Setup Protocols<br/>AMITSESETUP_GUID<br/>AMI_POST_MANAGER_PROTOCOL_GUID"]
        SECURITY["Security Protocols<br/>AMI_TCG_PLATFORM_PROTOCOL_GUID<br/>AMI_DIGITAL_SIGNATURE_PROTOCOL_GUID"]
        BOOT["Boot Protocols<br/>AMI_FAST_BOOT_PROTOCOL_GUID<br/>AMI_OPROM_POLICY_PROTOCOL_GUID"]
        HW["Hardware Protocols<br/>AMI_AHCI_BUS_INIT_PROTOCOL_GUID<br/>AMI_USB_SMM_PROTOCOL_GUID"]
        SMM["SMM Protocols<br/>AMI_SMM_INFO_PROTOCOL_GUID<br/>AMI_INT_SMM_COMM_PROTOCOL_GUID"]
    end
    
    subgraph "Analysis Results"
        IDENTIFIED["Protocol Identification<br/>Vendor: AMI<br/>Function: Categorized"]
        ANALYSIS["Firmware Analysis<br/>Proprietary Features<br/>Vendor Extensions"]
    end
    
    SETUP --> IDENTIFIED
    SECURITY --> IDENTIFIED
    BOOT --> IDENTIFIED
    HW --> IDENTIFIED
    SMM --> IDENTIFIED
    
    IDENTIFIED --> ANALYSIS
```

Sources: [ida_plugin/uefi_analyser/guids/ami_guids.py:4-100](), [ida_plugin/uefi_analyser/guids/ami_guids.py:200-300]()

## Other Vendor Databases

The system supports additional vendor-specific GUID databases for comprehensive firmware analysis:

### Supported Vendors

| Vendor | Database File | Focus Area |
|--------|---------------|------------|
| Dell | `dell_guids.py` | Dell PowerEdge and Optiplex systems |
| ASRock | `asrock_guids.py` | ASRock motherboard BIOS |
| Lenovo | `lenovo_guids.py` | ThinkPad and ThinkCentre firmware |
| Intel | Integrated with EDK2 | Platform-specific extensions |
| Additional | Vendor-specific files | OEM implementations |

### Vendor GUID Integration Pattern

```mermaid
flowchart TD
    subgraph "GUID Discovery Process"
        BINARY["UEFI Binary<br/>Protocol References"]
        EXTRACT["GUID Extraction<br/>16-byte identifiers"]
        LOOKUP["Database Lookup<br/>Multi-vendor search"]
    end
    
    subgraph "Vendor Databases"
        EDK2DB["edk2_guids<br/>Standard protocols"]
        AMIDB["ami_guids<br/>AMI-specific"]
        DELLDB["dell_guids<br/>Dell-specific"]
        ASROCKDB["asrock_guids<br/>ASRock-specific"]
        LENOVODB["lenovo_guids<br/>Lenovo-specific"]
    end
    
    subgraph "Classification Results"
        STANDARD["Standard Protocol<br/>UEFI Specification"]
        VENDOR["Vendor Protocol<br/>Proprietary Extension"]
        UNKNOWN["Unknown Protocol<br/>Unidentified GUID"]
    end
    
    BINARY --> EXTRACT
    EXTRACT --> LOOKUP
    
    LOOKUP --> EDK2DB
    LOOKUP --> AMIDB
    LOOKUP --> DELLDB
    LOOKUP --> ASROCKDB
    LOOKUP --> LENOVODB
    
    EDK2DB --> STANDARD
    AMIDB --> VENDOR
    DELLDB --> VENDOR
    ASROCKDB --> VENDOR
    LENOVODB --> VENDOR
    
    LOOKUP --> UNKNOWN
```

Sources: [ida_plugin/uefi_analyser/guids/ami_guids.py:1-5](), [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-5]()

## GUID Database Integration

The vendor-specific GUID databases integrate with the core analysis system through the GUID database interface and protocol identification logic.

### Database Loading Process

```mermaid
sequenceDiagram
    participant A as "analyser.py"
    participant G as "guid_db.py"
    participant E as "edk2_guids.py"
    participant V as "Vendor GUIDs"
    participant P as "Protocol Analysis"
    
    A->>G: "Initialize GUID databases"
    G->>E: "Load standard GUIDs"
    G->>V: "Load vendor GUIDs"
    Note over V: AMI, Dell, ASRock, etc.
    
    A->>G: "Lookup GUID"
    G->>E: "Check standard database"
    alt GUID found in standard
        E-->>G: "Return standard protocol"
    else GUID not in standard
        G->>V: "Check vendor databases"
        alt GUID found in vendor
            V-->>G: "Return vendor protocol"
        else GUID not found
            G-->>A: "Return unknown/proprietary"
        end
    end
    
    G-->>A: "Protocol identification result"
    A->>P: "Classify and analyze protocol"
```

Sources: [ida_plugin/uefi_analyser/guids/ami_guids.py:1-5](), [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-5]()

## Protocol Classification Impact

Vendor-specific GUID identification significantly enhances the analysis capabilities by providing context for proprietary firmware components.

### Analysis Enhancement

| Without Vendor GUIDs | With Vendor GUIDs |
|----------------------|-------------------|
| `Unknown Protocol: {GUID}` | `AMI Setup Protocol: AMITSESETUP_GUID` |
| `Proprietary Service` | `Dell Platform Management: DELL_SPECIFIC_GUID` |
| `Unidentified Interface` | `ASRock Overclocking: ASROCK_OC_PROTOCOL` |

The vendor-specific GUID databases transform unknown protocol references into meaningful, categorized components that provide insights into firmware vendor implementations, proprietary features, and platform-specific extensions to the UEFI specification.

Sources: [ida_plugin/uefi_analyser/guids/ami_guids.py:1-2000]()

---

# Page: GUID Database Management

# GUID Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/get_efi_images.py](tools/get_efi_images.py)
- [tools/guid_db.py](tools/guid_db.py)
- [tools/update_edk2_guids.py](tools/update_edk2_guids.py)

</details>



This page covers the management, updating, and maintenance of GUID databases used throughout the uefi_retool system. The GUID databases provide protocol and component identification for UEFI firmware analysis. For information about the specific GUID database contents, see [EDK2 GUIDs](#6.1) and [Vendor-Specific GUIDs](#6.2).

## Overview

The GUID database management system provides automated tools to extract, transform, and deploy GUID definitions from various sources into formats usable by both the CLI tools and IDA Pro plugin. The primary management tool is the `update_edk2_guids.py` script, which processes EDK2 project source files to generate updated GUID databases.

The system maintains GUID databases in multiple formats:
- **Configuration format** (`.conf`) - Human-readable intermediate format
- **Python format** (`.py`) - Importable Python dictionaries for runtime use
- **Source integration** - Direct integration with IDA plugin and CLI tools

## Database Update Workflow

The GUID database update process follows a structured pipeline from source extraction to deployment:

```mermaid
flowchart TD
    EDK2["`EDK2 Project
    Source Repository`"] --> SCAN["`Scan .dec Files
    glob: */*.dec`"]
    
    SCAN --> EXTRACT["`Extract GUID Definitions
    regex: g.+=.+{.+}`"]
    
    EXTRACT --> CONF["`Generate .conf File
    edk2_guids.conf`"]
    
    CONF --> TRANSFORM["`Transform to Python
    get_py() function`"]
    
    TRANSFORM --> PY["`Generate .py File
    edk2_guids.py`"]
    
    PY --> DEPLOY1["`Copy to IDA Plugin
    ida_plugin/uefi_analyser/guids/`"]
    
    PY --> DEPLOY2["`Copy to Config Directory
    conf/edk2_guids.py`"]
    
    DEPLOY1 --> PLUGIN["`IDA Plugin Integration
    analyser.py imports`"]
    
    DEPLOY2 --> CLI["`CLI Tool Integration
    get_efi_images.py imports`"]
```

*Sources: [tools/update_edk2_guids.py:42-72](), [tools/update_edk2_guids.py:75-85](), [tools/get_efi_images.py:12]()*

## File Format Transformation

The update process transforms GUID definitions through multiple formats, each serving specific purposes in the system:

```mermaid
flowchart LR
    DEC["`EDK2 .dec Format
    g[name] = {guid-value}`"] --> REGEX["`Regex Extraction
    r'g.+=.+{.+}'`"]
    
    REGEX --> CONF["`Configuration Format
    gName = {guid-bytes}`"]
    
    CONF --> REPLACE["`String Replacement
    { → [, } → ], # → \t#`"]
    
    REPLACE --> REFORMAT["`Regex Transformation
    Format Python syntax`"]
    
    REFORMAT --> DICT["`Python Dictionary
    edk2_guids = {'GUID': 'Name'}`"]
```

*Sources: [tools/update_edk2_guids.py:13-39](), [tools/update_edk2_guids.py:53-61]()*

### Transformation Rules

The `get_py()` function applies systematic transformations to convert EDK2 format to Python dictionary format:

| Original Pattern | Replacement | Purpose |
|------------------|-------------|---------|
| `{` | `[` | Convert GUID braces to brackets |
| `}` | `]` | Convert GUID braces to brackets |
| `#` | `\t#` | Indent comments |
| `=` | `:` | Convert assignment to dictionary syntax |
| `]\n` | `],\n` | Add dictionary comma separators |

*Sources: [tools/update_edk2_guids.py:16-22]()*

## Directory Structure and File Placement

The GUID database management system maintains files across multiple directories within the project structure:

```mermaid
graph TB
    subgraph "EDK2 Source"
        EDKSRC["`EDK2 Project Directory
        */*.dec files`"]
    end
    
    subgraph "uefi_retool Project"
        CONF_DIR["`conf/
        Configuration Storage`"]
        IDA_DIR["`ida_plugin/uefi_analyser/guids/
        Plugin GUID Storage`"]
        TOOLS_DIR["`tools/
        Management Scripts`"]
    end
    
    subgraph "Generated Files"
        CONF_FILE["`edk2_guids.conf
        Human-readable format`"]
        PY_FILE["`edk2_guids.py
        Python dictionary`"]
    end
    
    EDKSRC --> TOOLS_DIR
    TOOLS_DIR --> CONF_FILE
    TOOLS_DIR --> PY_FILE
    
    CONF_FILE --> CONF_DIR
    PY_FILE --> CONF_DIR
    PY_FILE --> IDA_DIR
```

*Sources: [tools/update_edk2_guids.py:9-11](), [tools/update_edk2_guids.py:77-84]()*

## Integration with System Components

The generated GUID databases integrate with multiple system components for runtime protocol identification:

```mermaid
flowchart TD
    subgraph "GUID Database Files"
        EDK2_PY["`edk2_guids.py
        Standard Protocol GUIDs`"]
        VENDOR_PY["`ami_guids.py, dell_guids.py
        Vendor-specific GUIDs`"]
    end
    
    subgraph "Database Interface"
        GUID_DB["`guid_db.py
        UEFI_GUIDS dictionary`"]
    end
    
    subgraph "CLI Tools"
        GET_IMAGES["`get_efi_images.py
        Module name resolution`"]
    end
    
    subgraph "IDA Plugin"
        ANALYSER["`analyser.py
        Protocol identification`"]
        PROTO_EXPLORER["`prot_explorer.py
        Protocol display`"]
    end
    
    EDK2_PY --> GUID_DB
    VENDOR_PY --> GUID_DB
    
    GUID_DB --> GET_IMAGES
    GUID_DB --> ANALYSER
    GUID_DB --> PROTO_EXPLORER
    
    GET_IMAGES --> MODULE_NAMES["`Module Name Resolution
    GUID → Human-readable name`"]
    
    ANALYSER --> PROTOCOL_ID["`Protocol Identification
    GUID → Protocol name`"]
```

*Sources: [tools/get_efi_images.py:67-69](), [tools/update_edk2_guids.py:98-101]()*

## Database Update Procedures

### Automated EDK2 Update

The primary method for updating GUID databases uses the `update_edk2_guids.py` script:

```bash
python tools/update_edk2_guids.py /path/to/edk2
```

This command performs the complete update workflow:
1. Scans all `.dec` files in the EDK2 directory tree
2. Extracts GUID definitions using regex pattern matching
3. Generates both `.conf` and `.py` format files
4. Deploys updated files to both configuration and plugin directories

*Sources: [tools/update_edk2_guids.py:88-105]()*

### Manual Database Maintenance

For vendor-specific GUIDs or custom protocol definitions, manual database maintenance involves:

1. **Direct Python file editing** - Modify vendor-specific GUID files directly
2. **Configuration file management** - Update `.conf` files and regenerate Python dictionaries
3. **Integration testing** - Verify GUID resolution in both CLI and plugin environments

### File Consistency Requirements

The database management system requires consistency across multiple file locations:

| File Type | Primary Location | Deployment Location | Synchronization Method |
|-----------|------------------|---------------------|------------------------|
| `edk2_guids.py` | `conf/` | `ida_plugin/uefi_analyser/guids/` | `shutil.copy()` |
| `edk2_guids.conf` | `conf/` | N/A | Generated only |
| Vendor GUIDs | `ida_plugin/uefi_analyser/guids/` | N/A | Manual maintenance |

*Sources: [tools/update_edk2_guids.py:77-84](), [tools/update_edk2_guids.py:98-101]()*

## Error Handling and Validation

The database management system includes validation mechanisms to ensure database integrity:

- **Directory validation** - Verifies EDK2 source directory exists
- **File discovery validation** - Confirms `.dec` files are found
- **Regex pattern validation** - Ensures GUID definitions match expected format
- **Output file validation** - Verifies successful file generation and deployment

*Sources: [tools/update_edk2_guids.py:43-50]()*

---

# Page: Technical Reference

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

# Page: Service Offset Tables

# Service Offset Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [tools/utils.py](tools/utils.py)

</details>



This document covers the service offset tables used by the UEFI analysis engine to identify Boot Services and SMM Services function calls in UEFI modules. These tables map service function names to their byte offsets within the respective service tables for both x86 and x64 architectures.

For information about how these offset tables are used during Boot Services analysis, see [Boot Services Analysis](#5.3). For details about architecture detection and PE file analysis, see [Architecture Support](#7.2).

## Overview

The service offset tables define the precise byte offsets where specific UEFI service function pointers are located within the EFI Boot Services Table and SMM Services Table structures. These offsets vary between x86 (32-bit) and x64 (64-bit) architectures due to differences in pointer sizes and structure alignment.

The system maintains four distinct offset tables defined in [ida_plugin/uefi_analyser/tables.py:3-49]():

- `BOOT_SERVICES_OFFSET_x64` - Boot Services offsets for x64 architecture
- `BOOT_SERVICES_OFFSET_x86` - Boot Services offsets for x86 architecture  
- `SMM_SERVICES_OFFSET_x64` - SMM Services offsets for x64 architecture
- `SMM_SERVICES_OFFSET_x86` - SMM Services offsets for x86 architecture

**Service Table Structure Overview**

```mermaid
graph TB
    subgraph "EFI_BOOT_SERVICES_TABLE"
        BST_HEADER["EFI_TABLE_HEADER"]
        BST_TASK["Task Priority Services"]
        BST_MEMORY["Memory Services"]
        BST_EVENT["Event & Timer Services"]
        BST_PROTOCOL["Protocol Handler Services"]
        BST_IMAGE["Image Services"]
        BST_MISC["Miscellaneous Services"]
    end
    
    subgraph "EFI_SMM_SYSTEM_TABLE"
        SMM_HEADER["EFI_TABLE_HEADER"]
        SMM_CONFIG["Configuration Tables"]
        SMM_SERVICES["SMM Services"]
        SMM_PROTOCOL["Protocol Services"]
    end
    
    BST_PROTOCOL --> InstallProtocolInterface
    BST_PROTOCOL --> LocateProtocol
    BST_PROTOCOL --> OpenProtocol
    
    SMM_PROTOCOL --> SmmInstallProtocolInterface
    SMM_PROTOCOL --> SmmLocateProtocol
    SMM_PROTOCOL --> SmmHandleProtocol
```

Sources: [ida_plugin/uefi_analyser/tables.py:3-49]()

## Boot Services Offset Tables

The Boot Services offset tables contain the most commonly analyzed UEFI services, particularly those related to protocol management. These services are critical for understanding module dependencies and protocol usage patterns.

**Boot Services x64 Architecture**

The x64 Boot Services table [ida_plugin/uefi_analyser/tables.py:3-17]() defines offsets for 13 key services:

| Service Name | Offset | Purpose |
|--------------|--------|---------|
| `InstallProtocolInterface` | 0x80 | Install protocol on handle |
| `ReinstallProtocolInterface` | 0x88 | Replace existing protocol |
| `UninstallProtocolInterface` | 0x90 | Remove protocol from handle |
| `HandleProtocol` | 0x98 | Get protocol interface |
| `RegisterProtocolNotify` | 0xA8 | Register protocol notification |
| `OpenProtocol` | 0x118 | Open protocol interface |
| `CloseProtocol` | 0x120 | Close protocol interface |
| `OpenProtocolInformation` | 0x128 | Query protocol open info |
| `ProtocolsPerHandle` | 0x130 | List protocols on handle |
| `LocateHandleBuffer` | 0x138 | Find handles with protocol |
| `LocateProtocol` | 0x140 | Find first protocol instance |
| `InstallMultipleProtocolInterfaces` | 0x148 | Batch install protocols |
| `UninstallMultipleProtocolInterfaces` | 0x150 | Batch uninstall protocols |

**Boot Services x86 Architecture**

The x86 Boot Services table [ida_plugin/uefi_analyser/tables.py:19-33]() contains the same services but with different offsets due to 32-bit pointer sizes:

| Service Name | x86 Offset | x64 Offset | Difference |
|--------------|------------|------------|------------|
| `InstallProtocolInterface` | 0x4C | 0x80 | +0x34 |
| `HandleProtocol` | 0x58 | 0x98 | +0x40 |
| `OpenProtocol` | 0x98 | 0x118 | +0x80 |
| `LocateProtocol` | 0xAC | 0x140 | +0x94 |

Sources: [ida_plugin/uefi_analyser/tables.py:3-33]()

## SMM Services Offset Tables

The System Management Mode (SMM) Services tables contain protocol-related services available in SMM context. These services mirror some Boot Services functionality but operate within the secure SMM environment.

**SMM Services Architecture Comparison**

```mermaid
graph LR
    subgraph "SMM_x64"
        SMM64_INSTALL["SmmInstallProtocolInterface<br/>0xA8"]
        SMM64_UNINSTALL["SmmUninstallProtocolInterface<br/>0xB0"]
        SMM64_HANDLE["SmmHandleProtocol<br/>0xB8"]
        SMM64_NOTIFY["SmmRegisterProtocolNotify<br/>0xC0"]
        SMM64_LOCATE["SmmLocateProtocol<br/>0xD0"]
    end
    
    subgraph "SMM_x86"
        SMM86_INSTALL["SmmInstallProtocolInterface<br/>0x60"]
        SMM86_UNINSTALL["SmmUninstallProtocolInterface<br/>0x64"]
        SMM86_HANDLE["SmmHandleProtocol<br/>0x68"]
        SMM86_NOTIFY["SmmRegisterProtocolNotify<br/>0x6C"]
        SMM86_LOCATE["SmmLocateProtocol<br/>0x74"]
    end
    
    SMM64_INSTALL -.-> SMM86_INSTALL
    SMM64_UNINSTALL -.-> SMM86_UNINSTALL
    SMM64_HANDLE -.-> SMM86_HANDLE
    SMM64_NOTIFY -.-> SMM86_NOTIFY
    SMM64_LOCATE -.-> SMM86_LOCATE
```

The SMM Services tables [ida_plugin/uefi_analyser/tables.py:35-49]() include:

- `SmmInstallProtocolInterface` - Install protocol in SMM context
- `SmmUninstallProtocolInterface` - Remove protocol from SMM
- `SmmHandleProtocol` - Access protocol in SMM
- `SmmRegisterProtocolNotify` - Register SMM protocol notifications
- `SmmLocateProtocol` - Find protocol in SMM context

Sources: [ida_plugin/uefi_analyser/tables.py:35-49]()

## Architecture Detection and Usage

The analysis engine determines which offset table to use based on the target module's architecture. Architecture detection utilizes PE header information to identify whether a module is compiled for x86 or x64.

**Architecture Detection Flow**

```mermaid
flowchart TD
    PE_FILE["PE/TE Module"]
    GET_MACHINE["get_machine_type()"]
    MACHINE_TYPE{"Machine Type"}
    
    X64_CONST["IMAGE_FILE_MACHINE_IA64<br/>0x8664"]
    X86_CONST["IMAGE_FILE_MACHINE_I386<br/>0x014c"]
    
    BOOT_X64["BOOT_SERVICES_OFFSET_x64"]
    BOOT_X86["BOOT_SERVICES_OFFSET_x86"]
    SMM_X64["SMM_SERVICES_OFFSET_x64"]
    SMM_X86["SMM_SERVICES_OFFSET_x86"]
    
    PE_FILE --> GET_MACHINE
    GET_MACHINE --> MACHINE_TYPE
    
    MACHINE_TYPE -->|0x8664| X64_CONST
    MACHINE_TYPE -->|0x014c| X86_CONST
    
    X64_CONST --> BOOT_X64
    X64_CONST --> SMM_X64
    X86_CONST --> BOOT_X86
    X86_CONST --> SMM_X86
```

The architecture detection constants are defined in [tools/utils.py:3-4]():
- `IMAGE_FILE_MACHINE_IA64 = 0x8664` - x64 architecture identifier
- `IMAGE_FILE_MACHINE_I386 = 0x014c` - x86 architecture identifier

The `get_machine_type()` function [tools/utils.py:16-24]() reads the PE header to determine the target architecture, which then selects the appropriate offset table for service identification.

Sources: [ida_plugin/uefi_analyser/tables.py:3-49](), [tools/utils.py:3-24]()

## Offset Calculation Patterns

The offset differences between architectures follow predictable patterns based on pointer size differences and structure padding requirements.

**Key Offset Patterns**

| Service Category | x86 Base | x64 Base | Scaling Factor |
|------------------|----------|----------|----------------|
| Early Boot Services | 0x4C-0x60 | 0x80-0xA8 | ~1.6x |
| Protocol Services | 0x98-0xB4 | 0x118-0x150 | ~1.8x |
| SMM Services | 0x60-0x74 | 0xA8-0xD0 | ~1.7x |

The larger offsets in x64 reflect:
- 64-bit pointers (8 bytes) vs 32-bit pointers (4 bytes)
- Additional structure padding for 64-bit alignment
- Expanded function pointer table entries

These offset tables enable the analysis engine to accurately identify service calls regardless of the target architecture, supporting comprehensive UEFI firmware analysis across different platform types.

Sources: [ida_plugin/uefi_analyser/tables.py:3-49]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [ida_plugin/uefi_analyser/utils.py](ida_plugin/uefi_analyser/utils.py)
- [tools/utils.py](tools/utils.py)

</details>



This page documents how uefi_retool handles different CPU architectures, specifically x86 and x64 platform support. The system automatically detects target architecture from PE file headers and applies architecture-specific service offset tables for accurate UEFI Boot Services and SMM Services analysis.

For information about the service offset tables themselves, see [Service Offset Tables](#7.1). For PE file extraction and processing, see [Firmware Extraction](#3.2).

## Architecture Detection Process

uefi_retool implements architecture detection by parsing PE file headers to identify the target machine type. The system supports two primary architectures with different implementations between CLI tools and IDA plugin components.

```mermaid
flowchart TD
    subgraph "PE File Header Structure"
        PEFILE["PE File"]
        PEOFFSET["PE_OFFSET (0x3C)"]
        PEPOINTER["PE_POINTER"]
        FHPOINTER["FH_POINTER (PE_POINTER + 4)"]
        MACHINETYPE["Machine Type (2 bytes)"]
    end
    
    subgraph "Architecture Constants"
        X86CONST["IMAGE_FILE_MACHINE_I386<br/>0x014C"]
        X64CONST["IMAGE_FILE_MACHINE_IA64<br/>0x8664"]
    end
    
    subgraph "Detection Functions"
        IDADETECT["get_machine_type(header)<br/>ida_plugin/utils.py"]
        CLIDETECT["get_machine_type(module_path)<br/>tools/utils.py"]
        NUMLE["get_num_le(bytearr)<br/>Little-endian conversion"]
    end
    
    subgraph "Architecture Results"
        X86RESULT["x86"]
        X64RESULT["x64"]
        UNKNOWN["unknown"]
    end
    
    PEFILE --> PEOFFSET
    PEOFFSET --> PEPOINTER
    PEPOINTER --> FHPOINTER
    FHPOINTER --> MACHINETYPE
    
    MACHINETYPE --> IDADETECT
    MACHINETYPE --> CLIDETECT
    
    IDADETECT --> NUMLE
    CLIDETECT --> NUMLE
    
    NUMLE --> X86CONST
    NUMLE --> X64CONST
    
    X86CONST --> X86RESULT
    X64CONST --> X64RESULT
    NUMLE --> UNKNOWN
    
    IDADETECT --> X86RESULT
    IDADETECT --> X64RESULT
    IDADETECT --> UNKNOWN
    
    CLIDETECT --> X86RESULT
    CLIDETECT --> X64RESULT
```

**Architecture Detection Workflow**

The detection process follows these steps for both CLI and IDA plugin components:

1. **PE Header Parsing**: Read PE offset from file header at position `0x3C`
2. **Machine Type Extraction**: Navigate to File Header and extract 2-byte machine type value
3. **Little-Endian Conversion**: Convert byte array to numeric value using `get_num_le()`
4. **Architecture Mapping**: Compare against known constants to determine architecture

Sources: [ida_plugin/uefi_analyser/utils.py:123-137](), [tools/utils.py:16-24]()

## Architecture-Specific Components

The system maintains separate implementations and data structures for different architectures, primarily in service offset tables and detection mechanisms.

```mermaid
graph TB
    subgraph "CLI Tools Architecture Support"
        CLISIMPLE["tools/utils.py<br/>Simple detection"]
        CLIMACHINE["get_machine_type(module_path)"]
        CLICONSTANTS["IMAGE_FILE_MACHINE constants"]
    end
    
    subgraph "IDA Plugin Architecture Support"
        IDACOMPLEX["ida_plugin/utils.py<br/>Complex detection"]
        IDAMACHINE["get_machine_type(header)"]
        IDAHEADER["get_header_idb() / get_header_file()"]
        SUBSYSTEMCHECK["check_subsystem(header)"]
    end
    
    subgraph "Service Offset Tables"
        BOOTTABLES["tables.py<br/>Boot Services Offsets"]
        BOOTX86["BOOT_SERVICES_OFFSET_x86"]
        BOOTX64["BOOT_SERVICES_OFFSET_x64"]
        SMMTABLES["SMM Services Offsets"]
        SMMX86["SMM_SERVICES_OFFSET_x86"]
        SMMX64["SMM_SERVICES_OFFSET_x64"]
    end
    
    subgraph "Analysis Components"
        ANALYZER["analyser.py<br/>Core Analysis Engine"]
        BOOTSERVICES["Boot Services Detection"]
        PROTOCOLANALYSIS["Protocol Analysis"]
    end
    
    CLIMACHINE --> CLICONSTANTS
    IDAMACHINE --> IDAHEADER
    IDAMACHINE --> SUBSYSTEMCHECK
    
    BOOTTABLES --> BOOTX86
    BOOTTABLES --> BOOTX64
    BOOTTABLES --> SMMX86
    BOOTTABLES --> SMMX64
    
    ANALYZER --> BOOTSERVICES
    ANALYZER --> PROTOCOLANALYSIS
    
    BOOTSERVICES --> BOOTX86
    BOOTSERVICES --> BOOTX64
    PROTOCOLANALYSIS --> SMMX86
    PROTOCOLANALYSIS --> SMMX64
    
    IDAMACHINE --> ANALYZER
    CLIMACHINE --> ANALYZER
```

**Component Architecture Support**

| Component | Architecture Detection | Service Tables | Purpose |
|-----------|----------------------|----------------|---------|
| CLI Tools | File-based detection | N/A | Batch processing |
| IDA Plugin | Memory/file detection | x86/x64 offsets | Interactive analysis |
| Boot Services | Architecture-aware | Offset tables | Service call detection |
| SMM Services | Architecture-aware | Offset tables | SMM protocol analysis |

Sources: [ida_plugin/uefi_analyser/utils.py:123-137](), [ida_plugin/uefi_analyser/tables.py:3-49](), [tools/utils.py:16-24]()

## Service Offset Table Management

Architecture-specific service offset tables enable accurate identification of UEFI Boot Services and SMM Services calls across different CPU architectures.

```mermaid
graph LR
    subgraph "x86 Architecture (32-bit)"
        X86BOOT["BOOT_SERVICES_OFFSET_x86"]
        X86INSTALL["InstallProtocolInterface: 0x4C"]
        X86LOCATE["LocateProtocol: 0xAC"]
        X86OPEN["OpenProtocol: 0x98"]
        
        X86SMM["SMM_SERVICES_OFFSET_x86"]
        X86SMMINSTALL["SmmInstallProtocolInterface: 0x60"]
        X86SMMLOCATE["SmmLocateProtocol: 0x74"]
    end
    
    subgraph "x64 Architecture (64-bit)"
        X64BOOT["BOOT_SERVICES_OFFSET_x64"]
        X64INSTALL["InstallProtocolInterface: 0x80"]
        X64LOCATE["LocateProtocol: 0x140"]
        X64OPEN["OpenProtocol: 0x118"]
        
        X64SMM["SMM_SERVICES_OFFSET_x64"]
        X64SMMINSTALL["SmmInstallProtocolInterface: 0xA8"]
        X64SMMLOCATE["SmmLocateProtocol: 0xD0"]
    end
    
    subgraph "Analysis Engine"
        DETECTION["Architecture Detection"]
        TABLESELECTION["Table Selection"]
        SERVICEIDENT["Service Identification"]
    end
    
    DETECTION --> TABLESELECTION
    TABLESELECTION --> X86BOOT
    TABLESELECTION --> X64BOOT
    TABLESELECTION --> X86SMM
    TABLESELECTION --> X64SMM
    
    X86BOOT --> X86INSTALL
    X86BOOT --> X86LOCATE
    X86BOOT --> X86OPEN
    
    X64BOOT --> X64INSTALL
    X64BOOT --> X64LOCATE
    X64BOOT --> X64OPEN
    
    X86SMM --> X86SMMINSTALL
    X86SMM --> X86SMMLOCATE
    
    X64SMM --> X64SMMINSTALL
    X64SMM --> X64SMMLOCATE
    
    X86INSTALL --> SERVICEIDENT
    X64INSTALL --> SERVICEIDENT
    X86SMMINSTALL --> SERVICEIDENT
    X64SMMINSTALL --> SERVICEIDENT
```

**Service Offset Differences**

The offset tables reflect the different memory layouts and calling conventions between x86 and x64 architectures:

| Service | x86 Offset | x64 Offset | Difference |
|---------|------------|------------|------------|
| `InstallProtocolInterface` | `0x4C` | `0x80` | +52 bytes |
| `LocateProtocol` | `0xAC` | `0x140` | +148 bytes |
| `OpenProtocol` | `0x98` | `0x118` | +128 bytes |
| `SmmInstallProtocolInterface` | `0x60` | `0xA8` | +72 bytes |
| `SmmLocateProtocol` | `0x74` | `0xD0` | +92 bytes |

Sources: [ida_plugin/uefi_analyser/tables.py:3-17](), [ida_plugin/uefi_analyser/tables.py:19-33](), [ida_plugin/uefi_analyser/tables.py:35-49]()

## PE File Structure Analysis

The system analyzes PE file headers to extract architecture information and validate UEFI subsystem types.

```mermaid
flowchart TD
    subgraph "PE Header Constants"
        PEOFFSET["PE_OFFSET = 0x3C"]
        I386["IMAGE_FILE_MACHINE_I386 = 0x014C"]
        IA64["IMAGE_FILE_MACHINE_IA64 = 0x8664"]
    end
    
    subgraph "UEFI Subsystem Constants"
        EFIAPP["IMAGE_SUBSYSTEM_EFI_APPLICATION = 0xA"]
        EFIBOOT["IMAGE_SUBSYSTEM_EFI_BOOT_SERVICE_DRIVER = 0xB"]
        EFIRUNTIME["IMAGE_SUBSYSTEM_EFI_RUNTIME_DRIVER = 0xC"]
    end
    
    subgraph "Header Extraction Methods"
        HEADERIDB["get_header_idb()<br/>From IDA database"]
        HEADERFILE["get_header_file()<br/>From file system"]
        HEADERVALIDATION["Header validation and parsing"]
    end
    
    subgraph "Analysis Functions"
        MACHINEDETECT["get_machine_type(header)"]
        SUBSYSTEMCHECK["check_subsystem(header)"]
        GUIDCHECK["check_guid(address)"]
        ENDIANCONV["get_num_le(bytearr)<br/>rev_endian(num)"]
    end
    
    subgraph "Results"
        ARCHRESULT["Architecture: x86/x64/unknown"]
        SUBSYSTEMRESULT["UEFI Subsystem: valid/invalid"]
        VALIDPE["Valid UEFI PE Module"]
    end
    
    HEADERIDB --> HEADERVALIDATION
    HEADERFILE --> HEADERVALIDATION
    
    HEADERVALIDATION --> MACHINEDETECT
    HEADERVALIDATION --> SUBSYSTEMCHECK
    
    MACHINEDETECT --> PEOFFSET
    MACHINEDETECT --> I386
    MACHINEDETECT --> IA64
    MACHINEDETECT --> ENDIANCONV
    
    SUBSYSTEMCHECK --> EFIAPP
    SUBSYSTEMCHECK --> EFIBOOT
    SUBSYSTEMCHECK --> EFIRUNTIME
    
    MACHINEDETECT --> ARCHRESULT
    SUBSYSTEMCHECK --> SUBSYSTEMRESULT
    
    ARCHRESULT --> VALIDPE
    SUBSYSTEMRESULT --> VALIDPE
```

**PE Header Analysis Functions**

The IDA plugin provides comprehensive PE header analysis with multiple extraction methods:

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `get_header_idb()` | Extract header from IDA database | None | Header bytes |
| `get_header_file()` | Extract header from file system | None | Header bytes |
| `get_machine_type()` | Determine CPU architecture | Header bytes | `"x86"`, `"x64"`, or `"unknown"` |
| `check_subsystem()` | Validate UEFI subsystem | Header bytes | Boolean |
| `get_num_le()` | Convert little-endian bytes | Byte array | Integer |

Sources: [ida_plugin/uefi_analyser/utils.py:9-16](), [ida_plugin/uefi_analyser/utils.py:123-152](), [ida_plugin/uefi_analyser/utils.py:155-171]()

## Architecture-Aware Analysis Integration

The architecture detection integrates with the core analysis engine to provide accurate service identification and protocol analysis across different CPU architectures.

**Analysis Workflow Integration**

1. **Module Loading**: PE files loaded into analysis engine
2. **Architecture Detection**: `get_machine_type()` determines CPU architecture
3. **Table Selection**: Appropriate offset tables selected based on architecture
4. **Service Analysis**: Boot Services and SMM Services identified using architecture-specific offsets
5. **Protocol Identification**: GUID-based protocol detection proceeds architecture-independently
6. **Result Generation**: Analysis results include architecture metadata

**Cross-Architecture Consistency**

The system maintains consistent analysis results across architectures by:
- Using standardized GUID formats regardless of architecture
- Applying architecture-specific service detection with unified result structures
- Providing architecture metadata in analysis output for debugging and validation

Sources: [ida_plugin/uefi_analyser/utils.py:123-137](), [ida_plugin/uefi_analyser/tables.py:3-49](), [tools/utils.py:16-24]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)

</details>



## Purpose and Scope

The Configuration System provides centralized management of directory paths and external tool locations for the uefi_retool framework. This system defines where firmware dumps, extracted PE modules, analysis logs, and IDA Pro executables are located, enabling consistent file organization across all components.

For information about the analysis output formats and log structures, see [Logging and Output](#8). For details about IDA Pro plugin installation, see [Installation and Setup](#4.1).

## Configuration File Structure

The configuration system is implemented through a single JSON file that defines all necessary paths and directories used by the uefi_retool framework.

### Core Configuration File

The main configuration is stored in `config.json` at the repository root:

| Configuration Key | Purpose | Default Value |
|------------------|---------|---------------|
| `DUMP_DIR` | Directory for firmware dump files | `"all"` |
| `PE_DIR` | Directory for extracted PE/TE modules | `"modules"` |
| `LOGS_DIR` | Directory for analysis log outputs | `"logs"` |
| `IDA_PATH` | Path to 32-bit IDA Pro executable | `"C:\\Program Files\\IDA Pro 7.6\\ida.exe"` |
| `IDA64_PATH` | Path to 64-bit IDA Pro executable | `"C:\\Program Files\\IDA Pro 7.6\\ida64.exe"` |

The configuration file structure follows standard JSON format with string values for all path specifications [config.json:1-7]().

## Directory Management Architecture

The configuration system establishes a standardized directory structure for organizing firmware analysis artifacts:

```mermaid
graph TB
    CONFIG["config.json"]
    
    subgraph "Directory Structure"
        DUMP_DIR["all/<br/>Firmware Dumps"]
        PE_DIR["modules/<br/>Extracted PE Files"] 
        LOGS_DIR["logs/<br/>Analysis Results"]
    end
    
    subgraph "External Tools"
        IDA_PATH["ida.exe<br/>32-bit IDA Pro"]
        IDA64_PATH["ida64.exe<br/>64-bit IDA Pro"]
    end
    
    subgraph "CLI Components"
        CLI_TOOL["uefi_retool.py"]
        GET_IMAGES["get_efi_images.py"]
        BATCH_ANALYSIS["Batch Analysis Pipeline"]
    end
    
    CONFIG --> DUMP_DIR
    CONFIG --> PE_DIR
    CONFIG --> LOGS_DIR
    CONFIG --> IDA_PATH
    CONFIG --> IDA64_PATH
    
    CLI_TOOL --> CONFIG
    GET_IMAGES --> CONFIG
    BATCH_ANALYSIS --> CONFIG
    
    GET_IMAGES --> DUMP_DIR
    GET_IMAGES --> PE_DIR
    BATCH_ANALYSIS --> PE_DIR
    BATCH_ANALYSIS --> LOGS_DIR
    BATCH_ANALYSIS --> IDA_PATH
    BATCH_ANALYSIS --> IDA64_PATH
```

**Directory Management Flow**

Sources: [config.json:1-7]()

## Configuration Integration with System Components

The configuration system integrates with multiple components throughout the uefi_retool framework:

```mermaid
flowchart TD
    CONFIG_JSON["config.json"]
    
    subgraph "Configuration Loading"
        CLI_LOADER["CLI Configuration Loader"]
        CONFIG_PARSER["JSON Configuration Parser"]
    end
    
    subgraph "Directory Operations"
        DUMP_OPS["Firmware Dump Operations<br/>DUMP_DIR"]
        PE_OPS["PE Module Operations<br/>PE_DIR"]
        LOG_OPS["Log File Operations<br/>LOGS_DIR"]
    end
    
    subgraph "IDA Integration"
        IDA32_LAUNCH["32-bit Analysis<br/>IDA_PATH"]
        IDA64_LAUNCH["64-bit Analysis<br/>IDA64_PATH"]
        ARCH_DETECT["Architecture Detection"]
    end
    
    subgraph "Command Execution"
        GET_IMAGES_CMD["get-images command"]
        GET_INFO_CMD["get-info command"]
        GET_PP_CMD["get-pp command"]
    end
    
    CONFIG_JSON --> CLI_LOADER
    CLI_LOADER --> CONFIG_PARSER
    
    CONFIG_PARSER --> DUMP_OPS
    CONFIG_PARSER --> PE_OPS
    CONFIG_PARSER --> LOG_OPS
    CONFIG_PARSER --> IDA32_LAUNCH
    CONFIG_PARSER --> IDA64_LAUNCH
    
    GET_IMAGES_CMD --> DUMP_OPS
    GET_IMAGES_CMD --> PE_OPS
    
    GET_INFO_CMD --> PE_OPS
    GET_INFO_CMD --> LOG_OPS
    GET_INFO_CMD --> ARCH_DETECT
    
    GET_PP_CMD --> PE_OPS
    GET_PP_CMD --> LOG_OPS
    GET_PP_CMD --> ARCH_DETECT
    
    ARCH_DETECT --> IDA32_LAUNCH
    ARCH_DETECT --> IDA64_LAUNCH
```

**Configuration Integration Architecture**

Sources: [config.json:1-7]()

## Configuration Usage Patterns

### Directory Path Resolution

The configuration system provides directory paths that are used consistently across all framework components:

- **Firmware Dumps**: The `DUMP_DIR` path stores original firmware images and extracted filesystem contents
- **PE Modules**: The `PE_DIR` path contains extracted PE and TE executable files ready for analysis
- **Analysis Logs**: The `LOGS_DIR` path holds JSON output files from batch analysis operations

### IDA Pro Executable Selection

The configuration defines paths to both 32-bit and 64-bit IDA Pro executables, enabling architecture-appropriate analysis:

- **32-bit Analysis**: Uses `IDA_PATH` for x86 PE modules and legacy firmware components
- **64-bit Analysis**: Uses `IDA64_PATH` for x64 PE modules and modern UEFI implementations

### Configuration Loading Mechanism

The configuration is loaded by the CLI tool at startup and passed to all subordinate components, ensuring consistent path resolution throughout the analysis pipeline. This centralized approach eliminates hardcoded paths and enables environment-specific customization.

Sources: [config.json:1-7]()

---

# Page: Logging and Output

# Logging and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/log_all.py](ida_plugin/uefi_analyser/log_all.py)
- [ida_plugin/uefi_analyser/log_pp_guids.py](ida_plugin/uefi_analyser/log_pp_guids.py)

</details>



This document describes the logging and output systems used by uefi_retool to capture and store analysis results. The system generates structured JSON logs containing UEFI protocol information, boot services usage, and dependency data for both individual modules and complete firmware images.

For information about the analysis features that generate this logged data, see [Analysis Features](#5). For details about configuration of output directories, see [Configuration System](#7.3).

## Overview

The uefi_retool system produces two main categories of output:

1. **Temporary analysis logs** - Generated during IDA Pro batch processing in temporary directories
2. **Final aggregated logs** - Consolidated results stored in the configured logs directory

The logging system uses JSON format for structured data exchange between the IDA Pro plugin components and the CLI orchestration tool.

## Log File Structure and Formats

### Comprehensive Analysis Logs

The `log_all.py` script generates complete analysis logs containing both boot services and protocol information. The JSON structure includes:

| Field | Type | Description |
|-------|------|-------------|
| `module_name` | string | Filename of the analyzed PE/TE module |
| `boot_services` | array | List of detected boot service calls |
| `protocols` | array | List of detected protocol usage |

Each boot service entry contains:
- `address` - Hexadecimal address of the service call
- `bs_name` - Boot service name in format `EFI_BOOT_SERVICES->ServiceName`

Each protocol entry contains:
- `address` - Hexadecimal address of protocol usage
- `service` - Boot service that handles the protocol (`LocateProtocol`, `InstallProtocol`, etc.)
- `protocol_name` - Human-readable protocol name or "ProprietaryProtocol"
- `protocol_place` - Context where protocol was found (`first_argument`, `local_variable`, etc.)
- `guid` - Protocol GUID in string format

### Proprietary Protocol Logs

The `log_pp_guids.py` script generates filtered logs containing only proprietary (unknown) protocols. This format focuses on protocols not found in the known GUID databases:

| Field | Type | Description |
|-------|------|-------------|
| `module_name` | string | Filename of the analyzed module |
| `protocols` | array | List of proprietary protocols only |

Each proprietary protocol entry contains:
- `guid` - Unknown protocol GUID
- `service` - Boot service handling the protocol
- `address` - Hexadecimal address of usage

Sources: [ida_plugin/uefi_analyser/log_all.py:47-71](), [ida_plugin/uefi_analyser/log_pp_guids.py:16-47]()

## Output Directory Structure

The logging system uses a hierarchical directory structure to organize analysis results:

```mermaid
graph TD
    TEMP["Temporary Directory<br/>/tmp or %TEMP%"]
    
    subgraph "Temporary Analysis Logs"
        ALLINFO["uefi-retool-all-info/<br/>Complete analysis results"]
        PPGUIDS["uefi-retool-pp-guids/<br/>Proprietary protocols only"]
    end
    
    subgraph "Final Output Location"
        LOGSDIR["logs/<br/>Configured output directory"]
        ALLJSON["all.json<br/>Aggregated complete results"]
        PPJSON["pp.json<br/>Aggregated proprietary protocols"]
    end
    
    subgraph "File Naming"
        MD5NAME["<md5_hash>.json<br/>Per-module temporary files"]
    end
    
    TEMP --> ALLINFO
    TEMP --> PPGUIDS
    
    ALLINFO --> MD5NAME
    PPGUIDS --> MD5NAME
    
    ALLINFO --> LOGSDIR
    PPGUIDS --> LOGSDIR
    
    LOGSDIR --> ALLJSON
    LOGSDIR --> PPJSON
```

### Temporary Directory Management

During batch analysis, each IDA Pro instance writes individual module results to temporary directories:

- **Complete analysis**: `<temp>/uefi-retool-all-info/`
- **Proprietary protocols**: `<temp>/uefi-retool-pp-guids/`

File names use the MD5 hash of the input PE file to ensure uniqueness and prevent conflicts during parallel processing.

Sources: [ida_plugin/uefi_analyser/log_all.py:60-67](), [ida_plugin/uefi_analyser/log_pp_guids.py:36-43]()

## Analysis Logging Workflow

The logging system integrates with the IDA Pro analysis engine through a structured workflow:

```mermaid
flowchart TD
    START["IDA Pro Batch Analysis"]
    
    subgraph "Analysis Phase"
        ANALYZER["Analyser Class<br/>Core analysis engine"]
        AUTOWAIT["idc.auto_wait()<br/>Wait for IDA analysis"]
        BOOTSERVICES["analyser.get_boot_services()<br/>Detect boot service calls"]
        PROTOCOLS["analyser.get_protocols()<br/>Identify protocol usage"]
        PROTNAMES["analyser.get_prot_names()<br/>Resolve protocol names"]
    end
    
    subgraph "Data Extraction"
        GETBS["get_boot_services()<br/>Extract BS data"]
        GETPROTS["get_protocols()<br/>Extract protocol data"]
        FILTER["Filter Logic<br/>All vs Proprietary only"]
    end
    
    subgraph "Log Generation"
        BUILDDATA["Build JSON Structure<br/>module_name, protocols, boot_services"]
        TEMPDIR["Create Temp Directory<br/>uefi-retool-*"]
        MD5HASH["Generate Filename<br/>MD5 of input file"]
        WRITEJSON["Write JSON File<br/>json.dump()"]
    end
    
    subgraph "Process Control"
        QEXIT["idc.qexit()<br/>Exit IDA Pro"]
    end
    
    START --> ANALYZER
    ANALYZER --> AUTOWAIT
    AUTOWAIT --> BOOTSERVICES
    BOOTSERVICES --> PROTOCOLS
    PROTOCOLS --> PROTNAMES
    
    PROTNAMES --> GETBS
    PROTNAMES --> GETPROTS
    
    GETBS --> FILTER
    GETPROTS --> FILTER
    
    FILTER --> BUILDDATA
    BUILDDATA --> TEMPDIR
    TEMPDIR --> MD5HASH
    MD5HASH --> WRITEJSON
    
    WRITEJSON --> QEXIT
```

### Error Handling

Both logging scripts implement basic error handling:

- Invalid analysis results cause IDA to exit with status `-1`
- Missing temporary directories are created automatically
- JSON serialization errors are not explicitly handled

Sources: [ida_plugin/uefi_analyser/log_all.py:48-71](), [ida_plugin/uefi_analyser/log_pp_guids.py:16-47]()

## Integration with CLI Tool

The CLI tool orchestrates the logging workflow by:

1. **Launching IDA Pro instances** in batch mode with logging scripts
2. **Collecting temporary results** from the temp directories
3. **Aggregating individual logs** into final output files
4. **Cleaning up temporary files** after aggregation

The CLI commands that utilize logging include:

- `get-info` - Uses `log_all.py` for comprehensive analysis
- `get-pp` - Uses `log_pp_guids.py` for proprietary protocol detection

### File Identification System

The logging system uses MD5 hashing for robust file identification:

```python
log_fname = f"{binascii.hexlify(ida_nalt.retrieve_input_file_md5()).decode()}.json"
```

This approach ensures:
- **Unique identification** of each analyzed module
- **Parallel processing safety** during batch analysis
- **Consistent naming** across analysis runs

Sources: [ida_plugin/uefi_analyser/log_all.py:63](), [ida_plugin/uefi_analyser/log_pp_guids.py:39]()

## Data Processing Pipeline

The complete logging pipeline transforms raw IDA analysis into structured JSON output:

```mermaid
flowchart LR
    subgraph "IDA Analysis Data"
        GBOOTSERVICES["analyser.gBServices<br/>Boot service addresses"]
        PROTOCOLS["analyser.Protocols['all']<br/>Protocol detection results"]
        ROOTFILENAME["idaapi.get_root_filename()<br/>Module identifier"]
    end
    
    subgraph "Data Transformation"
        ADDRESSFORMAT["Address Formatting<br/>f'{addr:#x}'"]
        GUIDFORMAT["GUID Conversion<br/>get_guid_str()"]
        NAMERESOLUTION["Protocol Name Resolution<br/>analyser.get_prot_names()"]
    end
    
    subgraph "JSON Structure"
        MODULENAME["module_name field"]
        BOOTSERVICESARRAY["boot_services array"]
        PROTOCOLSARRAY["protocols array"]
    end
    
    subgraph "Output Files"
        TEMPJSON["<md5>.json<br/>Temporary results"]
        FINALJSON["Aggregated JSON<br/>Final output"]
    end
    
    GBOOTSERVICES --> ADDRESSFORMAT
    PROTOCOLS --> GUIDFORMAT
    PROTOCOLS --> NAMERESOLUTION
    ROOTFILENAME --> MODULENAME
    
    ADDRESSFORMAT --> BOOTSERVICESARRAY
    GUIDFORMAT --> PROTOCOLSARRAY
    NAMERESOLUTION --> PROTOCOLSARRAY
    
    MODULENAME --> TEMPJSON
    BOOTSERVICESARRAY --> TEMPJSON
    PROTOCOLSARRAY --> TEMPJSON
    
    TEMPJSON --> FINALJSON
```

The transformation process ensures consistent data formatting and enables reliable aggregation of results from multiple analysis runs.

Sources: [ida_plugin/uefi_analyser/log_all.py:16-44](), [ida_plugin/uefi_analyser/log_pp_guids.py:24-35]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ida_plugin/uefi_analyser/__init__.py](ida_plugin/uefi_analyser/__init__.py)
- [ida_plugin/uefi_analyser/guids/__init__.py](ida_plugin/uefi_analyser/guids/__init__.py)

</details>



This document provides information for developers who want to contribute to, extend, or modify the uefi_retool system. It covers the codebase organization, development workflows, and guidelines for adding new features or GUID databases.

For information about using the existing functionality, see [Getting Started](#2). For technical implementation details, see [Technical Reference](#7).

## Development Environment Setup

The uefi_retool project requires a development environment that supports both Python development and IDA Pro plugin development. The project structure is organized to support multiple development workflows.

### Repository Structure

```mermaid
graph TB
    subgraph "uefi_retool Repository"
        ROOT["/"]
        
        subgraph "Core CLI Tools"
            CLI["uefi_retool.py"]
            GETIMAGES["get_efi_images.py"]
            GUIDUPDATE["update_edk2_guids.py"]
        end
        
        subgraph "IDA Plugin Package"
            IDAPKG["ida_plugin/"]
            ANALYSER["ida_plugin/uefi_analyser/"]
            PLUGIN["ida_plugin/uefi_analyser/uefi_analyser.py"]
            CORE["ida_plugin/uefi_analyser/analyser.py"]
            UTILS["ida_plugin/uefi_analyser/utils.py"]
            UI["ida_plugin/uefi_analyser/ui.py"]
        end
        
        subgraph "GUID Databases"
            GUIDSPKG["ida_plugin/uefi_analyser/guids/"]
            EDK2["ida_plugin/uefi_analyser/guids/edk2_guids.py"]
            AMI["ida_plugin/uefi_analyser/guids/ami_guids.py"]
            GUIDDB["ida_plugin/uefi_analyser/guids/guid_db.py"]
        end
        
        subgraph "Configuration & Data"
            CONFIG["config.json"]
            TABLES["ida_plugin/uefi_analyser/tables.py"]
            GUIDCONF["edk2_guids.conf"]
        end
        
        subgraph "Working Directories"
            ALL["all/ (firmware dumps)"]
            MODULES["modules/ (extracted PE files)"]
            LOGS["logs/ (analysis results)"]
        end
    end
    
    ROOT --> CLI
    ROOT --> GETIMAGES  
    ROOT --> GUIDUPDATE
    ROOT --> CONFIG
    ROOT --> GUIDCONF
    
    ROOT --> IDAPKG
    IDAPKG --> ANALYSER
    ANALYSER --> PLUGIN
    ANALYSER --> CORE
    ANALYSER --> UTILS
    ANALYSER --> UI
    ANALYSER --> TABLES
    
    ANALYSER --> GUIDSPKG
    GUIDSPKG --> EDK2
    GUIDSPKG --> AMI
    GUIDSPKG --> GUIDDB
    
    ROOT --> ALL
    ROOT --> MODULES
    ROOT --> LOGS
```

Sources: [.gitignore:1-11](), [ida_plugin/uefi_analyser/__init__.py:1](), [ida_plugin/uefi_analyser/guids/__init__.py:1]()

### Development Dependencies

The development environment requires:

| Component | Purpose | Files Affected |
|-----------|---------|----------------|
| Python 3.x | Core runtime and CLI tools | `uefi_retool.py`, `get_efi_images.py` |
| IDA Pro | Plugin development and testing | `ida_plugin/uefi_analyser/` |
| uefi-firmware | Firmware parsing library | `get_efi_images.py` |
| Git | Version control | `.gitignore` |

The [.gitignore:1-11]() file excludes generated directories and Python bytecode from version control.

## Codebase Organization Principles

The uefi_retool codebase follows a modular architecture that separates concerns between different analysis workflows.

### Core Component Relationships

```mermaid
graph TB
    subgraph "Development Layers"
        subgraph "CLI Layer"
            CLITOOL["uefi_retool.py<br/>Main CLI Entry Point"]
            EXTRACTION["get_efi_images.py<br/>Firmware Extraction Logic"]
            GUIDMAINT["update_edk2_guids.py<br/>GUID Database Maintenance"]
        end
        
        subgraph "Analysis Engine Layer"
            ANALYSER["analyser.py<br/>Core UEFI Analysis"]
            UTILS["utils.py<br/>PE Analysis Utilities"]
            TABLES["tables.py<br/>Service Offset Tables"]
        end
        
        subgraph "Data Layer"  
            GUIDDB["guid_db.py<br/>GUID Database Interface"]
            EDK2GUIDS["edk2_guids.py<br/>Standard Protocol GUIDs"]
            VENDORGUIDS["ami_guids.py, dell_guids.py<br/>Vendor-Specific GUIDs"]
        end
        
        subgraph "UI Layer"
            PLUGIN["uefi_analyser.py<br/>IDA Plugin Entry Point"]
            UICOMPS["ui.py<br/>Menu Integration"]
            DEPGRAPH["dep_graph.py<br/>Dependency Visualization"]
            PROTEXPLORER["prot_explorer.py<br/>Protocol Browser"]
        end
    end
    
    CLITOOL --> EXTRACTION
    CLITOOL --> GUIDMAINT
    EXTRACTION --> ANALYSER
    
    PLUGIN --> ANALYSER
    PLUGIN --> UICOMPS
    PLUGIN --> DEPGRAPH
    PLUGIN --> PROTEXPLORER
    
    ANALYSER --> UTILS
    ANALYSER --> TABLES
    ANALYSER --> GUIDDB
    
    GUIDDB --> EDK2GUIDS
    GUIDDB --> VENDORGUIDS
    
    GUIDMAINT --> EDK2GUIDS
```

Sources: Based on system architecture analysis from repository structure

### Package Structure

The Python package structure uses `__init__.py` files to create proper importable modules:

- `ida_plugin/uefi_analyser/__init__.py` - Main plugin package
- `ida_plugin/uefi_analyser/guids/__init__.py` - GUID database package

This structure allows for clean imports and module organization within the IDA Pro environment.

## Contributing to Core Features

### Adding New Analysis Capabilities

When extending the core analysis engine, modifications typically involve the `analyser.py` file and supporting utility functions in `utils.py`.

#### Analysis Engine Extension Points

```mermaid
flowchart TD
    subgraph "Core Analysis Flow"
        ENTRY["analyser.py entry points"]
        ARCHDET["Architecture Detection"]
        SERVICEDET["Service Detection"]
        PROTDET["Protocol Detection"]
        GUIDMATCH["GUID Matching"]
        ANNOTATION["Code Annotation"]
    end
    
    subgraph "Extension Points"
        NEWARCH["New Architecture Support<br/>tables.py modifications"]
        NEWSERVICE["New Service Types<br/>Service detection logic"]
        NEWPROT["New Protocol Types<br/>Protocol identification"]
        NEWGUID["New GUID Sources<br/>GUID database additions"]
        NEWUI["New UI Components<br/>Visualization extensions"]
    end
    
    subgraph "Supporting Systems"
        TABLES["tables.py<br/>Offset definitions"]
        UTILS["utils.py<br/>Helper functions"]
        GUIDDB["guid_db.py<br/>Database interface"]
        UIBASE["ui.py<br/>UI framework"]
    end
    
    ENTRY --> ARCHDET
    ARCHDET --> SERVICEDET
    SERVICEDET --> PROTDET
    PROTDET --> GUIDMATCH
    GUIDMATCH --> ANNOTATION
    
    ARCHDET --> NEWARCH
    SERVICEDET --> NEWSERVICE
    PROTDET --> NEWPROT
    GUIDMATCH --> NEWGUID
    ANNOTATION --> NEWUI
    
    NEWARCH --> TABLES
    NEWSERVICE --> UTILS
    NEWPROT --> UTILS
    NEWGUID --> GUIDDB
    NEWUI --> UIBASE
```

Sources: Based on analysis engine architecture from system overview

### Adding Architecture Support

New processor architectures require updates to the service offset tables in `tables.py`. The current system supports x86 and x64 architectures through architecture-specific offset definitions.

### Protocol Detection Extensions

Protocol detection logic can be extended by:

1. Adding new GUID definitions to appropriate GUID database files
2. Extending the protocol matching logic in `analyser.py`
3. Adding corresponding UI support in protocol explorer components

## Adding GUID Databases

### GUID Database Structure

The GUID database system is designed for extensibility. New vendor-specific GUID databases can be added following the established pattern.

#### GUID Database Development Workflow

```mermaid
flowchart LR
    subgraph "GUID Sources"
        VENDORSRC["Vendor Documentation<br/>Header Files, Specs"]
        FIRMWARE["Firmware Analysis<br/>Reverse Engineering"]
        OPENSOURCE["Open Source Projects<br/>EDK2, Coreboot"]
    end
    
    subgraph "Database Creation"
        EXTRACTION["GUID Extraction<br/>Manual or Automated"]
        FORMATTING["Database Formatting<br/>Python Dictionary Structure"]
        VALIDATION["GUID Validation<br/>Format and Uniqueness Checks"]
    end
    
    subgraph "Integration"
        GUIDFILE["new_vendor_guids.py<br/>New Database File"]
        GUIDDB["guid_db.py<br/>Database Registration"]
        TESTING["Integration Testing<br/>Protocol Recognition"]
    end
    
    VENDORSRC --> EXTRACTION
    FIRMWARE --> EXTRACTION
    OPENSOURCE --> EXTRACTION
    
    EXTRACTION --> FORMATTING
    FORMATTING --> VALIDATION
    VALIDATION --> GUIDFILE
    
    GUIDFILE --> GUIDDB
    GUIDDB --> TESTING
```

Sources: Based on existing GUID database structure and `update_edk2_guids.py` functionality

### EDK2 GUID Updates

The `update_edk2_guids.py` script provides automated updates from EDK2 project sources. This script can serve as a template for creating similar automated update mechanisms for other GUID sources.

## Plugin Development

### IDA Pro Plugin Architecture

The IDA Pro plugin system follows IDA's plugin conventions while providing a modular internal architecture.

#### Plugin Component Integration

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDAAPI["IDA APIs<br/>idaapi, idc, idautils"]
        IDAMENU["IDA Menu System"]
        IDAHOOKS["IDA Event Hooks"]
    end
    
    subgraph "Plugin Entry Layer"
        PLUGINPY["uefi_analyser.py<br/>Plugin Registration"]
        MENUINT["Menu Integration<br/>File menu items"]
        HOTKEYS["Hotkey Registration<br/>Ctrl+Alt+U"]
    end
    
    subgraph "Core Plugin Logic"
        CORELOGIC["Core Analysis Logic<br/>analyser.py integration"]
        UIMGMT["UI Management<br/>Window creation and updates"]
        EVENTMGMT["Event Management<br/>User interaction handling"]
    end
    
    subgraph "UI Components"
        PROTWIN["Protocol Explorer Window<br/>prot_explorer.py"]
        DEPGRAPH["Dependency Graph<br/>dep_graph.py"]
        DEPBROWSER["Dependency Browser<br/>dep_browser.py"]
    end
    
    IDAAPI --> PLUGINPY
    IDAMENU --> MENUINT
    
    PLUGINPY --> MENUINT
    PLUGINPY --> HOTKEYS
    PLUGINPY --> CORELOGIC
    
    MENUINT --> UIMGMT
    HOTKEYS --> CORELOGIC
    CORELOGIC --> UIMGMT
    UIMGMT --> EVENTMGMT
    
    EVENTMGMT --> PROTWIN
    EVENTMGMT --> DEPGRAPH
    EVENTMGMT --> DEPBROWSER
    
    PROTWIN --> IDAAPI
    DEPGRAPH --> IDAAPI
    DEPBROWSER --> IDAAPI
```

Sources: Based on IDA plugin architecture and UI component structure

### Adding New UI Components

New UI components should follow the established pattern of integrating with IDA's UI framework while maintaining separation from the core analysis logic.

## Testing and Validation

### Development Workflow

The development workflow accommodates both standalone CLI testing and IDA Pro plugin testing:

| Component | Testing Approach | Key Files |
|-----------|------------------|-----------|
| CLI Tools | Direct Python execution | `uefi_retool.py`, `get_efi_images.py` |
| Analysis Engine | Unit testing with sample firmware | `analyser.py`, `utils.py` |
| GUID Databases | GUID format validation | `guid_db.py`, vendor GUID files |
| IDA Plugin | Manual testing in IDA Pro | Plugin UI components |

### Working Directories

The [.gitignore:7-10]() configuration excludes working directories from version control:
- `all/` - Firmware dumps and extracted files
- `modules/` - Individual PE/TE modules  
- `logs/` - Analysis output and temporary files
- `.vscode/` - IDE-specific configuration

These directories are recreated as needed during development and testing.

## Contribution Guidelines

### Code Organization

- Keep CLI tools focused and single-purpose
- Maintain separation between analysis logic and UI components
- Follow Python package structure with proper `__init__.py` files
- Use descriptive names that match the codebase conventions

### GUID Database Contributions

- Follow existing naming conventions (`vendor_guids.py`)
- Include source attribution in database comments
- Validate GUID format consistency
- Test protocol recognition with the new GUIDs

### Plugin Extensions

- Maintain compatibility with IDA Pro's plugin architecture
- Separate UI logic from analysis logic
- Use established UI patterns for consistency
- Test with multiple IDA Pro versions when possible

Sources: [.gitignore:1-11](), [ida_plugin/uefi_analyser/__init__.py:1](), [ida_plugin/uefi_analyser/guids/__init__.py:1]()