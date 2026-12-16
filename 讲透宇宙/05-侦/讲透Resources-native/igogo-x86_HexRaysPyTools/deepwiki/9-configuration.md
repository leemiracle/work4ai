<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 9 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme.md](readme.md)

</details>



## Introduction

The Configuration system in HexRaysPyTools allows customization of the plugin's behavior to suit different workflows and analysis needs. This document covers available configuration options and how they affect plugin functionality.

For information about the plugin's initialization process that uses these settings, see [Initialization Flow](#2.1).

## Configuration File Location

HexRaysPyTools stores its configuration in a plain text file located at:

```
IDADIR\cfg\HexRaysPyTools.cfg
```

Where `IDADIR` is your IDA Pro installation directory.

## Available Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `debug_message_level` | Integer | (not specified) | Controls log verbosity level |
| `propagate_through_all_names` | Boolean | False | Controls which variables can be renamed |
| `store_xrefs` | Boolean | True | Controls cross-reference storage |
| `scan_any_type` | Boolean | False | Controls which variable types can be scanned |

Sources: [readme.md:33-36]()

## Detailed Configuration Option Descriptions

### debug_message_level

Controls the verbosity of debug messages displayed during plugin execution. Higher values result in more detailed logs.

- Default: Not explicitly specified
- Recommended for bug reporting: 10 (provides detailed debugging information)

When set to a higher value, the plugin outputs more diagnostic information, which is useful when reporting issues.

### propagate_through_all_names

Controls the behavior of the Name Propagation feature, which is used for recursive variable renaming.

- When `False` (default): Only renames default variables (e.g., `v1`, `a2`)
- When `True`: Renames any variable regardless of current name

This option is particularly useful when you want to maintain naming consistency across all variables in a codebase.

### store_xrefs

Determines whether the plugin collects and stores cross-references to structure fields during decompilation.

- When `True` (default): Stores cross-references inside the database
- When `False`: Does not store cross-references, potentially reducing database size

This setting directly affects the functionality of the Structure Cross-references feature (Ctrl+X).

### scan_any_type

Controls which variable types can be analyzed by the variable scanning system.

- When `False` (default): Only basic types (`DWORD`, `QWORD`, `void *`, etc.) and pointers to undefined structures can be scanned
- When `True`: Any variable type can be scanned, including complex user-defined types

This setting is particularly useful for analyzing complex data structures.

Sources: [readme.md:33-36]()

## Configuration Loading Workflow

The following diagram illustrates how configuration settings are loaded and applied during plugin initialization:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "HexRaysPyTools.py"
    participant Settings as "Settings System"
    participant ConfigFile as "HexRaysPyTools.cfg"
    
    IDA->>Plugin: Load plugin
    Plugin->>Settings: load_settings()
    Settings->>ConfigFile: Read configuration
    ConfigFile-->>Settings: Return settings values
    Settings-->>Plugin: Apply settings
    Plugin->>Plugin: Initialize subsystems with settings
    Note over Plugin: Subsystems adjust behavior based on settings
```

Sources: Based on system architecture diagram in introduction material

## Configuration Impact on Plugin Features

The following diagram illustrates how configuration options influence different components of the plugin:

```mermaid
flowchart TD
    subgraph "Configuration Options"
        debug_message["debug_message_level"]
        propagate_names["propagate_through_all_names"]
        store_xrefs["store_xrefs"]
        scan_types["scan_any_type"]
    end
    
    subgraph "Plugin Components"
        logger["Logger System"]
        variable_scanner["variable_scanner.py"]
        xref_storage["XrefStorage"]
        name_propagation["Name Propagation"]
    end
    
    debug_message --> logger
    propagate_names --> name_propagation
    store_xrefs --> xref_storage
    scan_types --> variable_scanner
    
    subgraph "Features"
        struct_builder["Structure Builder"]
        field_xrefs["Field Cross-References"]
        variable_renaming["Variable Renaming"]
        debugging["Plugin Debugging"]
    end
    
    logger --> debugging
    variable_scanner --> struct_builder
    xref_storage --> field_xrefs
    name_propagation --> variable_renaming
```

Sources: Based on system architecture diagram and [readme.md:33-36]()

## Configuration Use Cases

### Debugging Plugin Issues
Set `debug_message_level` to 10 when experiencing problems with the plugin to gather detailed logs for issue reporting.

### Enhanced Structure Analysis
Set `scan_any_type` to `True` when working with complex codebases that utilize many custom types, allowing the Variable Scanner to analyze a wider range of variables.

### Database Size Optimization
Set `store_xrefs` to `False` when working with very large databases and memory usage is a concern. This disables the Structure Cross-references feature but reduces database size.

### Comprehensive Variable Renaming
Set `propagate_through_all_names` to `True` when you want to apply consistent naming conventions throughout your codebase, affecting all variables rather than just default-named ones.

## Settings Integration with Other Systems

The configuration settings interact with several core plugin systems:

- `debug_message_level` affects logging throughout all plugin components
- `propagate_through_all_names` controls the behavior of the Name Propagation system ([Renaming and Propagation](#6.1))
- `store_xrefs` determines whether the XrefStorage system collects and stores cross-references ([Field Cross-References](#3.3))
- `scan_any_type` influences the Variable Scanner's behavior ([Variable Scanning](#3.2))

Sources: [readme.md:33-36]()

## Modifying Configuration

The configuration file is a plain text file that can be edited with any text editor. Changes to configuration settings take effect the next time IDA Pro and the HexRaysPyTools plugin are started.

It is recommended to back up your configuration file before making changes.