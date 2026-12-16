<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/LazyIDA · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



This document covers the installation, system requirements, and initial usage of LazyIDA to help users quickly set up and begin using the plugin. For comprehensive feature documentation, see [Feature Guide](#3). For technical implementation details, see [Technical Documentation](#4).

## System Requirements

LazyIDA is designed to work with modern IDA Pro installations and has specific version requirements:

| Requirement | Specification |
|-------------|---------------|
| IDA Pro Version | 7.4 or higher |
| Plugin Type | Python-based IDA plugin |
| Architecture Support | x86, x64, ARM |
| Dependencies | IDA Python API, standard Python libraries |

The plugin automatically detects the target architecture and adapts its functionality accordingly, particularly for vulnerability scanning features.

Sources: [ida-plugin.json:8]()

## Installation Process

LazyIDA follows the standard IDA Pro plugin installation pattern. The installation involves placing the plugin file in the correct directory and allowing IDA Pro to automatically load it on startup.

### Installation Flow

```mermaid
flowchart TD
    A["Download LazyIDA.py"] --> B["Locate IDA Pro Installation"]
    B --> C["Navigate to plugins/ Directory"]  
    C --> D["Copy LazyIDA.py to plugins/"]
    D --> E["Restart IDA Pro"]
    E --> F["IDA Loads ida-plugin.json Metadata"]
    F --> G["IDA Registers LazyIDA.py Entry Point"]
    G --> H["Plugin Initialization Complete"]
    H --> I["LazyIDA_t.init() Executed"]
    I --> J["Action Handlers Registered"]
    J --> K["UI and Hex-Rays Hooks Installed"]
    K --> L["Plugin Ready for Use"]
```

### Step-by-Step Installation

1. **Download the Plugin**: Obtain the `LazyIDA.py` file from the repository
2. **Locate IDA Installation**: Find your IDA Pro installation directory
3. **Access Plugins Folder**: Navigate to the `plugins` subfolder within the IDA installation
4. **Copy Plugin File**: Place `LazyIDA.py` into the plugins directory
5. **Restart IDA Pro**: Close and reopen IDA Pro to load the new plugin

The plugin manifest [`ida-plugin.json`] contains metadata that IDA Pro uses for plugin registration, including version compatibility and categorization information.

Sources: [README.md:4-5](), [ida-plugin.json:1-12]()

## Plugin Loading and Initialization

Once installed, LazyIDA follows a specific initialization sequence that integrates with IDA Pro's plugin architecture.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Manifest as "ida-plugin.json"
    participant Plugin as "LazyIDA.py"
    participant Actions as "Action Handlers"
    participant Hooks as "Hook System"
    
    IDA->>Manifest: "Read plugin metadata"
    Manifest-->>IDA: "Plugin info and compatibility"
    IDA->>Plugin: "Load LazyIDA.py entry point"
    Plugin->>Plugin: "Architecture detection"
    Plugin->>Actions: "Register hotkey_action_handler_t"
    Plugin->>Actions: "Register menu_action_handler_t" 
    Plugin->>Actions: "Register hexrays_action_handler_t"
    Plugin->>Hooks: "Install UI_Hook"
    Plugin->>Hooks: "Install HexRays_Hook"
    Plugin-->>IDA: "Initialization complete"
```

The plugin registers three main action handler classes and installs hook systems for dynamic menu population and event handling.

Sources: [ida-plugin.json:2-6]()

## Basic Usage Overview

LazyIDA provides functionality through multiple interaction methods: keyboard shortcuts, context menus, and double-click actions. Understanding these interaction patterns is essential for effective usage.

### Primary Interface Methods

```mermaid
graph TB
    subgraph "User Input Methods"
        A["Keyboard Shortcuts"]
        B["Context Menus"] 
        C["Double-Click Actions"]
    end
    
    subgraph "IDA Pro Views"
        D["Disassembly Window"]
        E["Hex-Rays Decompiler"]
        F["Hex View"]
    end
    
    subgraph "LazyIDA Handlers"
        G["hotkey_action_handler_t"]  
        H["menu_action_handler_t"]
        I["hexrays_action_handler_t"]
        J["UI_Hook"]
        K["HexRays_Hook"]
    end
    
    A --> G
    B --> H
    C --> K
    
    D --> G
    D --> H
    D --> J
    
    E --> I
    E --> K
    
    F --> H
    F --> J
```

### Core Keyboard Shortcuts

The plugin provides context-sensitive shortcuts that vary depending on the active IDA Pro window:

| Window Type | Shortcut | Function | Handler |
|-------------|----------|----------|---------|
| Disassembly | `w` | Copy current address to clipboard | `hotkey_action_handler_t` |
| Hex-Rays | `w` | Copy current item address | `hexrays_action_handler_t` |
| Hex-Rays | `c` | Copy current item name | `hexrays_action_handler_t` |
| Hex-Rays | `v` | Remove return type | `hexrays_action_handler_t` |

### Context Menu Integration

LazyIDA dynamically adds menu items to IDA Pro's context menus based on the current selection and context. The menu system provides access to:

- Data format conversion utilities
- XOR operations and NOP filling
- Format string vulnerability scanning
- Address manipulation functions

Sources: [README.md:20-26]()

## Verification and First Steps

After installation, verify that LazyIDA is working correctly by testing basic functionality.

### Quick Verification Steps

1. **Test Address Copying**: In a disassembly window, press `w` to copy the current address
2. **Verify Context Menus**: Right-click in various IDA views to see LazyIDA menu options
3. **Test Hex-Rays Integration**: If Hex-Rays is available, press `w` in decompiler view

### Common Features to Explore

| Feature Category | Description | Access Method |
|------------------|-------------|---------------|
| Data Conversion | Convert selections to various formats | Right-click menu |
| Address Operations | Copy EA/FO addresses | Keyboard shortcuts |
| Vulnerability Scanning | Detect format string issues | Context menu |
| Return Type Removal | Clean Hex-Rays output | `v` shortcut |

## Next Steps

Once LazyIDA is installed and verified, explore the comprehensive feature set:

- **Data Operations**: See [Data Conversion and Manipulation](#3.1) for format conversion and manipulation features
- **Navigation Tools**: See [Address and Navigation Tools](#3.2) for address handling and location parsing
- **Decompiler Features**: See [Hex-Rays Decompiler Integration](#3.3) for enhanced decompiler functionality  
- **Security Analysis**: See [Vulnerability Analysis](#3.4) for format string vulnerability scanning

For troubleshooting installation issues or understanding the plugin's internal architecture, refer to [Plugin Architecture](#4.1).

Sources: [README.md:7-26](), [ida-plugin.json:8-10]()

---

