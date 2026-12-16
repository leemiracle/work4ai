<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools.py](HexRaysPyTools.py)
- [readme.md](readme.md)

</details>



HexRaysPyTools is a plugin for IDA Pro designed to enhance reverse engineering workflows by providing advanced capabilities for C++ class reconstruction, structure analysis, and decompiler output improvement. This plugin helps analysts transform and understand complex code more efficiently through automated structure recognition, cross-reference tracking, and code manipulation.

For information on the plugin's architecture and component relationships, see [Architecture](#2).

## Purpose & Scope

HexRaysPyTools extends the Hex-Rays decompiler with the following key capabilities:

- Automatic reconstruction of structures and C++ classes
- Detection and analysis of virtual function tables
- Improved visualization of structure relationships
- Enhanced manipulation of decompiled code
- Cross-reference tracking for structure fields
- Intelligent variable renaming and type propagation

Sources: [HexRaysPyTools.py:13-18](), [readme.md:16-21]()

## System Overview

HexRaysPyTools integrates with IDA Pro's Hex-Rays decompiler to provide additional functionality through context menu actions, keyboard shortcuts, and dedicated views.

### Plugin Architecture

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        idaAPI["IDA Pro API"]
        hexRaysAPI["Hex-Rays Decompiler API"]
    end
    
    subgraph "HexRaysPyTools Plugin"
        pluginMain["MyPlugin Class"]
        callbackMgr["Callback Manager"]
        actionMgr["Action Manager"]
        
        subgraph "Core Components"
            tempStruct["TemporaryStructure"]
            xrefStorage["XrefStorage"]
            varScanner["Variable Scanner"]
            classes["Classes & VTables"]
            structGraph["Structure Graph"]
        end
        
        subgraph "UI Components"
            structBuilder["Structure Builder"]
            classViewer["Class Viewer"]
            graphViewer["Structure Graph Viewer"]
        end
    end
    
    idaAPI --- pluginMain
    hexRaysAPI --- pluginMain
    pluginMain --- callbackMgr
    pluginMain --- actionMgr
    callbackMgr --- tempStruct
    callbackMgr --- xrefStorage
    actionMgr --- structBuilder
    actionMgr --- classViewer 
    actionMgr --- graphViewer
    tempStruct --- structBuilder
    xrefStorage --- structBuilder
    classes --- classViewer
    structGraph --- graphViewer
```

Sources: [HexRaysPyTools.py:13-42](), [readme.md:44-135]()

### Initialization Flow

HexRaysPyTools follows a specific initialization sequence when loaded by IDA Pro:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "MyPlugin"
    participant Cache as "Cache"
    participant AM as "Action Manager"
    participant CM as "Callback Manager"
    participant XS as "XrefStorage"
    
    IDA->>+Plugin: PLUGIN_ENTRY()
    Plugin->>Plugin: load_settings()
    Plugin->>Plugin: Configure logging
    Plugin->>IDA: Register IDB open callback
    IDA->>+Plugin: init()
    Plugin->>IDA: Check Hex-Rays initialization
    Plugin->>AM: initialize()
    Plugin->>CM: initialize()
    Plugin->>Cache: Create temporary_structure
    Plugin->>Plugin: Initialize constants
    Plugin->>XS: open()
    Plugin-->>-IDA: Return PLUGIN_KEEP
    
    IDA->>+Plugin: IDB opened event
    Plugin->>Cache: initialize_cache()
    Plugin-->>-IDA: Continue
    
    Note over IDA,Plugin: Later, when IDA closes...
    
    IDA->>+Plugin: term()
    Plugin->>AM: finalize()
    Plugin->>CM: finalize()
    Plugin->>XS: close()
    Plugin->>IDA: term_hexrays_plugin()
    Plugin-->>-IDA: Done
```

Sources: [HexRaysPyTools.py:21-50]()

## Key Features

HexRaysPyTools organizes its functionality into several major feature areas:

### 1. Structure Reconstruction

Enables analysts to build and refine structures by gathering field usage information through code analysis:

- Structure scanning from variables (contextual and recursive deep scanning)
- Structure Builder interface for managing discovered fields
- Field cross-reference tracking
- Recognition of structures by size or "shape" matching

Sources: [readme.md:43-134]()

### 2. C++ Class Analysis

Tools for working with C++ class hierarchies:

- Automatic virtual table detection and analysis
- Class Viewer for managing class relationships
- First argument type inference for virtual methods
- Class renaming and type propagation

Sources: [readme.md:220-237]()

### 3. Code Manipulation

Features that improve decompiler output readability:

- Containing structure recognition (CONTAINING_RECORD patterns)
- Function signature manipulation
- Variable type recasting
- Intelligent variable renaming and propagation
- If-statement restructuring for improved readability

Sources: [readme.md:135-219]()

### 4. Structure Visualization

Tools for understanding structure relationships:

- Structure Graph for visualizing type dependencies
- Interactive navigation of structure relationships

Sources: [readme.md:239-255]()

## User Interaction Flow

The plugin provides multiple entry points for accessing its functionality:

```mermaid
flowchart TD
    subgraph "Entry Points"
        menu["View Menu"]
        contextMenu["Context Menu"]
        hotkeys["Hotkeys"]
    end
    
    subgraph "Primary Features"
        structBuilder["Structure Builder (Alt+F8)"]
        classViewer["Class Viewer"]
        structGraph["Structure Graph (G)"]
        scanVar["Scan Variable"]
        deepScan["Deep Scan Variable"]
        fieldXrefs["Field Cross-References (Ctrl+X)"]
        recast["Recast Variables (Shift+R/L)"]
        rename["Rename (Shift+N)"]
        propagate["Name Propagation (P)"]
        ifRestructure["IF Restructuring"]
    end
    
    menu --> structBuilder
    menu --> classViewer
    
    contextMenu --> scanVar
    contextMenu --> deepScan
    contextMenu --> fieldXrefs
    contextMenu --> recast
    contextMenu --> rename
    contextMenu --> propagate
    contextMenu --> ifRestructure
    contextMenu --> structGraph
    
    hotkeys --> structBuilder
    hotkeys --> recast
    hotkeys --> rename
    hotkeys --> propagate
    hotkeys --> fieldXrefs
    hotkeys --> structGraph
```

Sources: [readme.md:55-219]()

## Integration with IDA Pro

HexRaysPyTools integrates with IDA Pro through several mechanisms:

1. **Plugin Registration** - Registers with IDA through the standard plugin interface
2. **Action Registration** - Adds context menu items for different UI elements
3. **Callback Registration** - Hooks into Hex-Rays events to gather information
4. **Database Integration** - Stores cross-references and other information within the IDB
5. **Type System Integration** - Modifies and creates types in IDA's local types

Sources: [HexRaysPyTools.py:13-50]()

## Usage Guidelines

The typical workflow for using HexRaysPyTools involves:

1. Identify a structure or class to reconstruct
2. Open Structure Builder (Alt+F8)
3. Scan variables that point to the structure
4. Resolve conflicts and finalize structure creation
5. Apply structure types to other variables
6. Use cross-references to further understand usage patterns
7. Utilize code manipulation features to improve readability

For more detailed information on specific components, see:
- [Structure Reconstruction](#3) for details on building structures
- [Class Reconstruction](#4) for working with C++ classes
- [User Interface](#5) for interface component details
- [Code Manipulation](#6) for code enhancement features

Sources: [readme.md:46-52]()

---

