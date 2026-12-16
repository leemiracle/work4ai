<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 9 Development and Contribution · fetched 2026-11-16 -->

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