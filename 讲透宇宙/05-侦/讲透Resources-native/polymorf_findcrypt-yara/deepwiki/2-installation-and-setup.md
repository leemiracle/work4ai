<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)

</details>



This document covers the complete installation and configuration process for the findcrypt-yara plugin, including dependency management, file placement, and initial setup verification. The plugin requires proper integration with both IDA Pro's plugin system and the YARA pattern matching framework.

For information about using the plugin after installation, see [Basic Usage and Operations](#5.1). For details about the plugin's internal architecture, see [Core Plugin Architecture](#3).

## Prerequisites and Dependencies

The findcrypt-yara plugin requires specific dependencies to function correctly within the IDA Pro environment.

### Required Dependencies

| Component | Package Name | Installation Method | Notes |
|-----------|--------------|-------------------|-------|
| YARA Python Bindings | `yara-python` | `pip install yara-python` | **Critical**: Do not install the `yara` package |
| IDA Pro | N/A | Commercial license | Version 7.0+ recommended |
| Python Runtime | N/A | Bundled with IDA Pro | Uses IDA's embedded Python |

**Important**: The plugin specifically requires `yara-python`, not the `yara` pip package. The `yara` package is incompatible and will cause import failures.

Sources: [README.md:7-9](), [findcrypt3.py:9]()

## Installation Process Flow

The following diagram illustrates the complete installation and initialization sequence:

```mermaid
graph TD
    A["Install yara-python"] --> B["Copy findcrypt3.py to IDA plugins"]
    B --> C["Copy findcrypt3.rules to same directory"]
    C --> D["Start IDA Pro"]
    D --> E["Plugin auto-initializes"]
    E --> F["Findcrypt_Plugin_t.init() called"]
    F --> G["get_user_directory() creates directories"]
    G --> H["Menu integration completed"]
    H --> I["Plugin ready for use"]
    
    F --> J["Register hotkey Ctrl-Alt-F"]
    F --> K["Register menu item in Search menu"]
    J --> H
    K --> H
```

**Installation Process Components**

Sources: [findcrypt3.py:120-147](), [findcrypt3.py:161-167]()

## Directory Structure and File Placement

The plugin establishes a specific directory structure for both core files and user customizations.

### Core Plugin Files

```mermaid
graph TB
    subgraph "IDA_Pro_Installation"
        A["IDA Pro Installation Directory"]
        B["plugins/"]
        C["findcrypt3.py"]
        D["findcrypt3.rules"]
    end
    
    A --> B
    B --> C
    B --> D
    
    subgraph "Runtime_Constants"
        E["YARARULES_CFGFILE"]
        F["VERSION = '0.2'"]
    end
    
    C --> E
    C --> F
    D --> E
```

**Core Files Location**
- Main plugin: `<IDA_PLUGINS_DIR>/findcrypt3.py`
- Global rules: `<IDA_PLUGINS_DIR>/findcrypt3.rules`

The `YARARULES_CFGFILE` constant points to the global rules file location, calculated dynamically using `os.path.dirname(os.path.abspath(__file__))`.

Sources: [findcrypt3.py:14](), [findcrypt3.py:13]()

### User Directory Structure

The plugin automatically creates a user-specific directory structure for custom rules:

```mermaid
graph TB
    subgraph "Platform_Specific_Paths"
        A["Linux/macOS: ~/.idapro/"]
        B["Windows: %APPDATA%/Hex-Rays/IDA Pro/"]
    end
    
    subgraph "Common_Structure"
        C["plugins/"]
        D["findcrypt-yara/"]
        E["*.rules files"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    
    subgraph "Code_Implementation"
        F["ida_diskio.get_user_idadir()"]
        G["get_user_directory()"]
        H["os.makedirs(res_dir, 0o755)"]
    end
    
    F --> G
    G --> H
    H --> D
```

**Directory Creation Process**

The `get_user_directory()` method implements the following logic:
1. Calls `ida_diskio.get_user_idadir()` to get platform-specific user directory
2. Appends `plugins/findcrypt-yara/` to the path
3. Creates directory structure with permissions `0o755` if it doesn't exist
4. Returns the full path for rule file discovery

Sources: [findcrypt3.py:161-167](), [README.md:13-15]()

## Rule File Discovery System

The plugin uses a dual-source approach for YARA rules, combining global rules with user-defined customizations.

### Rule File Loading Mechanism

```mermaid
graph TD
    A["get_rules_files()"] --> B["Initialize rules_filepaths dict"]
    B --> C["Add global rules"]
    C --> D["Scan user directory"]
    D --> E["glob.glob(*.rules)"]
    E --> F["Update rules_filepaths"]
    F --> G["Return complete ruleset"]
    
    subgraph "File_Sources"
        H["YARARULES_CFGFILE (global)"]
        I["user_directory/*.rules"]
    end
    
    C --> H
    E --> I
    
    subgraph "Result_Structure"
        J["{'global': 'path/to/findcrypt3.rules'}"]
        K["{'filename.rules': 'full/path'}"]
    end
    
    H --> J
    I --> K
```

**Rule Discovery Implementation**

The `get_rules_files()` method returns a dictionary mapping rule file identifiers to their full file paths:
- Global rules use the key `"global"`
- User rules use their filename as the key
- All paths are resolved to absolute paths for YARA compilation

Sources: [findcrypt3.py:170-175]()

## Plugin Initialization and Integration

The plugin integrates with IDA Pro through a standardized plugin interface with specific initialization requirements.

### Initialization Sequence

| Phase | Method | Actions Performed |
|-------|--------|------------------|
| 1 | `PLUGIN_ENTRY()` | Returns `Findcrypt_Plugin_t` instance |
| 2 | `init()` | Registers menu handlers, creates directories |
| 3 | Menu Registration | Adds "Find crypto constants" to Search menu |
| 4 | Hotkey Registration | Binds `Ctrl-Alt-F` to search function |
| 5 | Status Output | Prints configuration information to console |

**Plugin Class Structure**

The `Findcrypt_Plugin_t` class inherits from `idaapi.plugin_t` and defines:
- `comment`: Plugin description
- `wanted_name`: Display name "Findcrypt"
- `wanted_hotkey`: "Ctrl-Alt-F"
- `flags`: `idaapi.PLUGIN_KEEP` for persistent loading

Sources: [findcrypt3.py:113-118](), [findcrypt3.py:231-232]()

## Installation Verification

After installation, the plugin provides immediate feedback about its configuration status.

### Verification Output

Upon successful initialization, the plugin outputs configuration information:

```
================================================================================
Findcrypt v0.2 by David BERARD, 2017
Findcrypt search shortcut key is Ctrl-Alt-F
Global rules in /path/to/findcrypt3.rules
User-defined rules in /path/to/user/directory/*.rules
================================================================================
```

This output confirms:
- Plugin version and author information
- Hotkey binding success
- Global rules file location
- User rules directory path

Sources: [findcrypt3.py:140-145]()

### Menu Integration Verification

The plugin should appear in two locations:
1. **Search Menu**: "Find crypto constants" menu item
2. **Hotkey**: `Ctrl-Alt-F` keyboard shortcut

Both trigger the `Searcher.activate()` method, which calls the main `search()` function.

Sources: [findcrypt3.py:132-139](), [findcrypt3.py:58-61]()

## Troubleshooting Common Installation Issues

### YARA Import Errors

**Symptom**: `ImportError: No module named 'yara'`
**Solution**: Install `yara-python` package, not `yara` package

**Symptom**: Plugin fails to load with YARA-related errors
**Solution**: Verify YARA installation compatibility with IDA Pro's Python environment

### Directory Permission Issues

**Symptom**: Plugin cannot create user directory
**Solution**: Ensure write permissions to IDA Pro user directory

The `get_user_directory()` method uses `os.makedirs(res_dir, 0o755)` which requires appropriate filesystem permissions.

### Rule File Loading Issues

**Symptom**: No rules found or compilation errors
**Solution**: Verify `findcrypt3.rules` is in the same directory as `findcrypt3.py`

The `YARARULES_CFGFILE` path calculation depends on the plugin file location.

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:14]()

---

