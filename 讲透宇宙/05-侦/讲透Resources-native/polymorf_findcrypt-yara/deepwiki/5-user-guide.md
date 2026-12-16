<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 5 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [findcrypt3.py](findcrypt3.py)
- [screen.png](screen.png)

</details>



This document provides comprehensive guidance for using the findcrypt-yara plugin in IDA Pro to detect cryptographic constants, algorithms, and library implementations in binary files. The guide covers basic operations, result interpretation, and customization options.

For installation and setup procedures, see [Installation and Setup](#2). For detailed information about the detection rules and patterns, see [Cryptographic Detection Rules](#4). For development and contribution guidelines, see [Development and Contribution](#6).

## Purpose and Scope

The findcrypt-yara plugin enables reverse engineers to automatically identify cryptographic implementations in binary files by scanning memory segments for known patterns, constants, and API signatures. The plugin integrates seamlessly with IDA Pro's workflow, providing both automated detection and manual navigation capabilities.

## Plugin Integration Overview

The plugin integrates with IDA Pro through multiple entry points and provides a streamlined user experience:

### User Interaction Flow

```mermaid
graph TD
    A["User loads binary in IDA Pro"] --> B["Plugin auto-initializes"]
    B --> C["Menu item added to Search menu"]
    B --> D["Hotkey Ctrl-Alt-F registered"]
    B --> E["User directory created"]
    
    C --> F["User clicks 'Find crypto constants'"]
    D --> F
    
    F --> G["Findcrypt_Plugin_t.search()"]
    G --> H["_get_memory() extracts segments"]
    G --> I["get_rules_files() loads YARA rules"]
    
    H --> J["yarasearch() performs matching"]
    I --> J
    
    J --> K["YaraSearchResultChooser displays results"]
    K --> L["User selects result row"]
    L --> M["idc.jumpto() navigates to address"]
    
    J --> N["idaapi.set_name() creates symbols"]
    N --> O["IDA Pro database updated"]
    
    style G fill:#e1f5fe
    style J fill:#fff3e0
    style K fill:#e8f5e8
```

Sources: [findcrypt3.py:113-232]()

### Core Plugin Components and User Interface

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["Search Menu Item<br/>('Find crypto constants')"]
        B["Keyboard Shortcut<br/>(Ctrl-Alt-F)"]
        C["YaraSearchResultChooser<br/>(Results Dialog)"]
    end
    
    subgraph "Plugin Controller"
        D["Findcrypt_Plugin_t"]
        E["Searcher.activate()"]
        F["search() method"]
    end
    
    subgraph "Core Processing"
        G["_get_memory()<br/>(Extract binary segments)"]
        H["get_rules_files()<br/>(Load YARA patterns)"]
        I["yarasearch()<br/>(Pattern matching)"]
        J["toVirtualAddress()<br/>(Address translation)"]
    end
    
    subgraph "Output Integration"
        K["idaapi.set_name()<br/>(Create symbol names)"]
        L["idc.jumpto()<br/>(Navigate to location)"]
        M["IDA Pro Database<br/>(Updated with findings)"]
    end
    
    A --> E
    B --> E
    E --> F
    F --> G
    F --> H
    G --> I
    H --> I
    I --> J
    I --> C
    J --> K
    C --> L
    K --> M
    L --> M
    
    style D fill:#e1f5fe
    style C fill:#fff3e0
    style I fill:#e8f5e8
```

Sources: [findcrypt3.py:58-61](), [findcrypt3.py:70-108](), [findcrypt3.py:178-184](), [findcrypt3.py:185-212]()

## Basic Operation Workflow

### Triggering a Search

The plugin provides two methods to initiate cryptographic pattern detection:

| Method | Access Path | Function Called |
|--------|-------------|-----------------|
| Keyboard Shortcut | `Ctrl-Alt-F` | [findcrypt3.py:117]() |
| Menu Item | `Search → Find crypto constants` | [findcrypt3.py:139]() |

Both methods invoke the same `search()` method in the `Findcrypt_Plugin_t` class.

### Search Process and Data Flow

```mermaid
graph TD
    A["search() initiated"] --> B["_get_memory()"]
    B --> C["Extract all IDA segments<br/>idautils.Segments()"]
    C --> D["Concatenate segment bytes<br/>ida_bytes.get_bytes()"]
    D --> E["Build offset mapping<br/>[(start, start_len, end_len)]"]
    
    A --> F["get_rules_files()"]
    F --> G["Load global rules<br/>findcrypt3.rules"]
    F --> H["Load user rules<br/>user_directory/*.rules"]
    
    E --> I["yara.compile(filepaths=rules)"]
    G --> I
    H --> I
    
    I --> J["rules.match(data=memory)"]
    J --> K["yarasearch() processes matches"]
    K --> L["toVirtualAddress() converts offsets"]
    K --> M["idaapi.set_name() creates symbols"]
    K --> N["YaraSearchResultChooser() displays results"]
    
    style B fill:#e1f5fe
    style I fill:#fff3e0
    style K fill:#e8f5e8
```

Sources: [findcrypt3.py:178-184](), [findcrypt3.py:214-224](), [findcrypt3.py:170-175](), [findcrypt3.py:185-212]()

## Rule File Management

The plugin operates with a two-tier rule system:

### Rule File Locations

| Rule Type | Location | Variable Reference |
|-----------|----------|-------------------|
| Global Rules | Plugin directory: `findcrypt3.rules` | `YARARULES_CFGFILE` [findcrypt3.py:14]() |
| User Rules | Platform-specific directory: `*.rules` | `self.user_directory` [findcrypt3.py:131]() |

### User Directory Structure

The plugin automatically creates a user directory for custom rules:

```mermaid
graph TB
    A["ida_diskio.get_user_idadir()"] --> B["User IDA directory"]
    B --> C["plugins/ subdirectory"]
    C --> D["findcrypt-yara/ subdirectory"]
    D --> E["*.rules files<br/>(User-defined patterns)"]
    
    F["get_user_directory()"] --> G["os.makedirs(res_dir, 0o755)"]
    G --> D
    
    style D fill:#e1f5fe
    style E fill:#fff3e0
```

**Platform-specific paths:**
- Linux/macOS: `$HOME/.idapro/plugins/findcrypt-yara/*.rules`
- Windows: `%APPDATA%\Roaming\Hex-Rays\IDA Pro\plugins\findcrypt-yara\*.rules`

Sources: [findcrypt3.py:161-167](), [README.md:13-15]()

## Results Interpretation

### Result Display Structure

The `YaraSearchResultChooser` presents detection results in a tabular format:

| Column | Data Type | Source | Purpose |
|--------|-----------|--------|---------|
| Address | `CHCOL_HEX` | `toVirtualAddress()` | Virtual address in IDA Pro |
| Rules file | `CHCOL_PLAIN` | `match.namespace` | Source rule file name |
| Name | `CHCOL_PLAIN` | `match.rule + address` | Generated symbol name |
| String | `CHCOL_PLAIN` | `string.identifier` | YARA rule string identifier |
| Value | `CHCOL_PLAIN` | `repr(matched_data)` | Human-readable matched bytes |
| Hex | `CHCOL_PLAIN` | `matched_data.hex()` | Hexadecimal representation |

Sources: [findcrypt3.py:70-86](), [findcrypt3.py:198-210]()

### Symbol Naming Convention

The plugin automatically creates symbol names using the pattern:
```
{rule_name}_{virtual_address_hex}
```

For API-related detections (rules ending with `_API`), additional string data is appended when available.

Sources: [findcrypt3.py:193-197](), [findcrypt3.py:206-209]()

## Navigation and Integration

### Result Navigation

Selecting any row in the results dialog triggers navigation to the corresponding address:

```mermaid
graph LR
    A["User clicks result row"] --> B["OnSelectLine(n)"]
    B --> C["idc.jumpto(items[n][0])"]
    C --> D["IDA Pro disassembly view<br/>navigates to address"]
    
    style B fill:#e1f5fe
    style C fill:#fff3e0
```

Sources: [findcrypt3.py:94-96]()

### Database Integration

The plugin modifies the IDA Pro database by:
1. Creating named locations for detected patterns
2. Enabling cross-references to cryptographic constants
3. Facilitating code analysis through improved symbol information

## Advanced Usage Topics

For detailed coverage of advanced topics, refer to the following specialized sections:

- **[Basic Usage and Operations](#5.1)** - Step-by-step operational procedures and common workflows
- **[Custom Rule Development](#5.2)** - Creating and managing custom YARA detection rules  
- **[Results Analysis and Navigation](#5.3)** - Advanced result interpretation and analysis techniques

Sources: [findcrypt3.py:1-233](), [README.md:1-16]()

---

