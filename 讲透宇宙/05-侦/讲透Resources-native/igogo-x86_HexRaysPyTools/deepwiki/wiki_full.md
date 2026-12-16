# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools.py](HexRaysPyTools.py)
- [HexRaysPyTools/__init__.py](HexRaysPyTools/__init__.py)
- [readme.md](readme.md)

</details>



This document provides a high-level overview of the HexRaysPyTools plugin architecture and its main components. It covers the system organization, initialization flow, and component relationships. For details about specific initialization processes, see [Initialization Flow](#2.1). For information about individual core systems, see [Core Systems](#2.2).

## System Organization

HexRaysPyTools is designed as a modular plugin for IDA Pro that enhances the Hex-Rays decompiler with additional functionality. The architecture follows a clear separation of concerns, with components organized into logical groupings.

```mermaid
graph TD
    IDA["IDA Pro / Hex-Rays"] --- Plugin["HexRaysPyTools.py<br>Plugin Entry Point"]
    
    Plugin --> Init["Initialization"]
    Plugin --> Core["Core Components"]
    Plugin --> CB["Callbacks"]
    Plugin --> UI["UI Components"]
    
    Init --> Settings["Settings Manager"]
    Init --> Cache["Cache System"]
    Init --> CBM["Callback Manager"]
    Init --> AM["Action Manager"]
    
    Core --> TS["TemporaryStructure<br>Model"]
    Core --> CL["Classes System"]
    Core --> SG["Structure Graph"]
    Core --> HF["Helper Functions"]
    Core --> VS["Variable Scanner"]
    Core --> XS["XrefStorage"]
    
    CB --> SS["Struct Scanning"]
    CB --> VR["Variable Renaming"]
    CB --> CR["Code Restructuring"]
    CB --> VT["Virtual Table Handling"]
    
    UI --> SB["Structure Builder"]
    UI --> CV["Class Viewer"]
    UI --> SGV["Structure Graph Viewer"]
```

Sources: [HexRaysPyTools.py:1-50]()

The system is organized into four main categories:

1. **Initialization Components**: Handle plugin setup, settings loading, and registration with IDA Pro
2. **Core Components**: Provide the fundamental functionality for structure analysis and class reconstruction
3. **Callbacks**: Process Hex-Rays events and user actions
4. **UI Components**: Provide user interfaces for interacting with the plugin's features

## Plugin Lifecycle

HexRaysPyTools follows the standard IDA Pro plugin lifecycle, with specific initialization and termination processes:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGIN_ENTRY as "PLUGIN_ENTRY()"
    participant Settings as "Settings"
    participant MyPlugin as "MyPlugin"
    participant Components as "Components"
    
    IDA->>PLUGIN_ENTRY: Load plugin
    PLUGIN_ENTRY->>Settings: load_settings()
    PLUGIN_ENTRY->>IDA: Register IDB open callback
    PLUGIN_ENTRY->>MyPlugin: Create instance
    PLUGIN_ENTRY-->>IDA: Return plugin instance
    
    IDA->>MyPlugin: init()
    MyPlugin->>IDA: Check Hex-Rays SDK
    MyPlugin->>Components: Initialize action_manager
    MyPlugin->>Components: Initialize hx_callback_manager
    MyPlugin->>Components: Create TemporaryStructureModel
    MyPlugin->>Components: Initialize constants
    MyPlugin->>Components: Open XrefStorage
    MyPlugin-->>IDA: Return PLUGIN_KEEP
    
    Note over IDA,Components: Plugin is now active
    
    IDA->>Cache: On IDB open: initialize_cache()
    
    Note over IDA,Components: Later...
    
    IDA->>MyPlugin: term()
    MyPlugin->>Components: Finalize action_manager
    MyPlugin->>Components: Finalize hx_callback_manager
    MyPlugin->>Components: Close XrefStorage
    MyPlugin->>IDA: Terminate Hex-Rays plugin
```

Sources: [HexRaysPyTools.py:13-50]()

The lifecycle consists of:

1. **Plugin Loading**: The `PLUGIN_ENTRY()` function is called by IDA Pro
   - Loads settings
   - Sets up logging
   - Registers a callback for IDB opening events
   - Returns a `MyPlugin` instance

2. **Initialization**: The `init()` method of `MyPlugin` is called
   - Verifies Hex-Rays SDK is available
   - Initializes action and callback managers
   - Creates the temporary structure model
   - Initializes constants
   - Opens the XrefStorage for cross-references

3. **IDB Opening**: When a database is opened, the cache is initialized

4. **Termination**: The `term()` method is called when IDA Pro closes or the plugin is unloaded
   - Finalizes action and callback managers
   - Closes the XrefStorage
   - Terminates the Hex-Rays plugin

## Core Components

The plugin's functionality is built around several key components:

### TemporaryStructureModel

Serves as the foundation for structure reconstruction, managing temporary structures during analysis until they can be finalized into IDA's type system.

### XrefStorage

Tracks cross-references to structure fields across the entire codebase, helping users understand how structures are used throughout the program.

### Callback and Action Systems

Manage the integration with IDA Pro and Hex-Rays, providing hooks for responding to events and registering actions in the user interface.

```mermaid
classDiagram
    class TemporaryStructureModel {
        +items: list
        +add_row(member)
        +pack()
        +finalize()
    }
    
    class XrefStorage {
        +open()
        +close()
        +update(function_offset, data)
        +get_structure_info(ordinal, offset)
    }
    
    class CallbackManager {
        +initialize()
        +finalize()
        +register_callbacks()
    }
    
    class ActionManager {
        +initialize()
        +finalize()
        +register_actions()
    }
    
    class MyPlugin {
        +init()
        +run()
        +term()
    }
    
    MyPlugin --> TemporaryStructureModel: creates
    MyPlugin --> XrefStorage: initializes
    MyPlugin --> CallbackManager: initializes
    MyPlugin --> ActionManager: initializes
```

Sources: [HexRaysPyTools.py:8-31]()

## Integration Points

HexRaysPyTools integrates with IDA Pro and Hex-Rays at several key points:

1. **Plugin Registration**: Registers with IDA Pro as a plugin via the `PLUGIN_ENTRY()` function
2. **Hex-Rays Initialization**: Initializes the Hex-Rays SDK integration in the `init()` method
3. **Action Registration**: Registers custom actions with IDA Pro's interface
4. **Callback Registration**: Sets up callbacks for Hex-Rays events
5. **Database Integration**: Registers for database open events to initialize cache

This integration allows the plugin to extend IDA Pro's functionality seamlessly, providing additional capabilities for reverse engineering complex code structures.

## User Interface Components

The plugin provides several specialized UI components:

1. **Structure Builder**: For creating and modifying structures based on code analysis
2. **Class Viewer**: For viewing and managing C++ classes with virtual tables
3. **Structure Graph Viewer**: For visualizing relationships between structures

These components are integrated with IDA Pro's interface and provide specialized tools for reverse engineering tasks.

## Data Flow

The data flow within the plugin generally follows this pattern:

```mermaid
flowchart TD
    subgraph "Scanning Phase"
        A["User selects variable"] --> B["Scanner analyzes usage"]
        B --> C["Data collected in temporary structure"]
    end
    
    subgraph "Analysis Phase"
        C --> D["User edits fields in Structure Builder"]
        D --> E["Conflicts resolved"]
    end
    
    subgraph "Finalization Phase"
        E --> F["Structure finalized"]
        F --> G["Type applied to variables"]
        F --> H["XrefStorage updated"]
    end
    
    subgraph "Usage Phase"
        G --> I["Cross-references available"]
        H --> I
    end
```

Sources: [HexRaysPyTools.py:8-10](), [readme.md:43-102]()

The plugin collects information about structure usage through scanning, stores it in temporary models, allows user manipulation, and finally integrates the results back into IDA Pro's type system.

## System Dependencies

HexRaysPyTools has the following key dependencies:

1. **IDA Pro**: The host application
2. **Hex-Rays Decompiler**: Required for pseudocode analysis
3. **Python**: Either Python 2 or 3, depending on the IDA Pro version

The plugin is designed to work with IDA Pro 7.x and its architecture accommodates the different Python versions used by different IDA Pro releases.

Sources: [readme.md:21]()

## Configuration System

The plugin includes a configuration system that allows users to customize its behavior. This is implemented through the settings module loaded during initialization.

Key configuration options include:
- Debug message level
- Name propagation behavior
- Cross-reference storage options
- Variable scanning behavior

The settings are loaded at plugin startup and affect the behavior of various components throughout the system.

Sources: [HexRaysPyTools.py:46](), [readme.md:28-36]()

---

# Page: Initialization Flow

# Initialization Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools.py](HexRaysPyTools.py)

</details>



## Purpose and Scope

This document details the initialization flow of HexRaysPyTools, explaining how the plugin loads, registers with IDA Pro, initializes its core components, and handles termination. It covers the entry point, component initialization, callback registration, and cleanup processes.

For information about the core systems that are initialized during this process, see [Core Systems](#2.2).

## Plugin Entry and Loading Sequence

The initialization sequence begins when IDA Pro loads the plugin and calls the `PLUGIN_ENTRY()` function.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGIN as "PLUGIN_ENTRY()"
    participant Settings as "settings"
    participant Plugin as "MyPlugin"
    participant HexRays as "Hex-Rays SDK"
    participant ActionMgr as "action_manager"
    participant CallbackMgr as "hx_callback_manager"
    participant Cache as "cache"
    participant TempStruct as "TemporaryStructureModel"
    participant Xrefs as "XrefStorage"
    
    IDA->>PLUGIN: Load plugin
    PLUGIN->>Settings: load_settings()
    PLUGIN->>IDA: Register NW_OPENIDB callback
    PLUGIN->>IDA: Return MyPlugin instance
    
    IDA->>Plugin: Call init()
    Plugin->>HexRays: init_hexrays_plugin()
    alt Initialization Success
        Plugin->>ActionMgr: initialize()
        Plugin->>CallbackMgr: initialize()
        Plugin->>TempStruct: Create instance
        Plugin->>Cache: Set temporary_structure
        Plugin->>Xrefs: open()
        Plugin-->>IDA: Return PLUGIN_KEEP
        
        IDA->>Cache: Call initialize_cache() on IDB open
    else Initialization Failure
        Plugin-->>IDA: Return PLUGIN_SKIP
    end
    
    note over IDA,Xrefs: Later, when IDA is closing
    
    IDA->>Plugin: Call term()
    Plugin->>ActionMgr: finalize()
    Plugin->>CallbackMgr: finalize()
    Plugin->>Xrefs: close()
    Plugin->>HexRays: term_hexrays_plugin()
```

Sources: [HexRaysPyTools.py:45-50](), [HexRaysPyTools.py:20-31](), [HexRaysPyTools.py:37-42]()

## Plugin Entry Point

The `PLUGIN_ENTRY()` function serves as the entry point for the plugin. It performs the following tasks:

1. Loads plugin settings
2. Configures logging
3. Registers a callback for database open events
4. Returns a new instance of the `MyPlugin` class

```mermaid
flowchart TD
    A["PLUGIN_ENTRY()"] --> B["settings.load_settings()"]
    A --> C["Configure logging"]
    A --> D["Register NW_OPENIDB callback to cache.initialize_cache"]
    A --> E["Return MyPlugin instance"]
```

Sources: [HexRaysPyTools.py:45-50]()

## Plugin Class Structure

The `MyPlugin` class follows IDA Pro's plugin interface requirements, implementing the necessary methods for integration.

| Method | Purpose |
|--------|---------|
| `init()` | Called when IDA loads the plugin; initializes components |
| `run()` | Called when the plugin is executed (not used) |
| `term()` | Called when IDA is closing; performs cleanup |

```python
class MyPlugin(idaapi.plugin_t):
    flags = 0
    comment = "Plugin for automatic classes reconstruction"
    help = "See https://github.com/igogo-x86/HexRaysPyTools/blob/master/readme.md"
    wanted_name = "HexRaysPyTools"
    wanted_hotkey = ""
```

Sources: [HexRaysPyTools.py:13-19]()

## Initialization Method

The `init()` method is responsible for initializing all core components of the plugin:

1. Verifies Hex-Rays decompiler is available
2. Initializes the action manager
3. Initializes the callback manager
4. Creates a temporary structure model
5. Initializes constants
6. Opens the XrefStorage system

```mermaid
flowchart TD
    A["init()"] --> B["Check Hex-Rays availability"]
    B -->|Success| C["action_manager.initialize()"]
    B -->|Failure| D["Return PLUGIN_SKIP"]
    
    C --> E["hx_callback_manager.initialize()"]
    E --> F["Create TemporaryStructureModel"]
    F --> G["const.init()"]
    G --> H["XrefStorage().open()"]
    H --> I["Return PLUGIN_KEEP"]
```

Sources: [HexRaysPyTools.py:20-31]()

## Component Relationships

During initialization, several key components are set up that form the foundation of the plugin's functionality.

```mermaid
classDiagram
    class MyPlugin {
        +init()
        +run()
        +term()
    }
    
    class ActionManager {
        +initialize()
        +finalize()
        +register_actions()
    }
    
    class CallbackManager {
        +initialize()
        +finalize()
        +register_callbacks()
    }
    
    class TemporaryStructureModel {
        +items: list
    }
    
    class XrefStorage {
        +open()
        +close()
        +update()
    }
    
    class Cache {
        +initialize_cache()
        +temporary_structure
    }
    
    MyPlugin --> ActionManager: initializes
    MyPlugin --> CallbackManager: initializes
    MyPlugin --> TemporaryStructureModel: creates
    MyPlugin --> XrefStorage: opens/closes
    Cache --> TemporaryStructureModel: stores reference
```

Sources: [HexRaysPyTools.py:5-10](), [HexRaysPyTools.py:27-29]()

## Cache Initialization

When an IDA database is opened, the registered callback `cache.initialize_cache` is triggered. This function initializes various caches used throughout the plugin's operation, such as:

1. Structure information cache
2. Type information cache
3. Cross-reference data

The cache is essential for the plugin's performance, as it stores information that would be expensive to recalculate repeatedly.

Sources: [HexRaysPyTools.py:49]()

## Termination Process

The `term()` method handles plugin shutdown and resource cleanup:

1. Finalizes the action manager (unregisters actions)
2. Finalizes the callback manager (unregisters callbacks)
3. Closes the XrefStorage system
4. Terminates the Hex-Rays plugin integration

```mermaid
flowchart TD
    A["term()"] --> B["action_manager.finalize()"]
    B --> C["hx_callback_manager.finalize()"]
    C --> D["XrefStorage().close()"]
    D --> E["idaapi.term_hexrays_plugin()"]
```

Sources: [HexRaysPyTools.py:37-42]()

## Key Files and Modules

The initialization flow involves several key files, each with a specific role:

| File/Module | Role in Initialization |
|-------------|------------------------|
| `HexRaysPyTools.py` | Contains the main plugin class and entry point |
| `settings.py` | Manages plugin configuration |
| `callbacks.py` | Provides the callback and action managers |
| `core/cache.py` | Manages the plugin's cache system |
| `core/const.py` | Defines constants used throughout the plugin |
| `core/struct_xrefs.py` | Contains the XrefStorage system |
| `core/temporary_structure.py` | Defines the TemporaryStructureModel |

Sources: [HexRaysPyTools.py:5-10]()

## Technical Implementation Details

The plugin integrates with IDA Pro using the standard plugin API:

1. **Plugin Registration**: Returns a class derived from `idaapi.plugin_t`
2. **Return Values**:
   - `PLUGIN_KEEP`: Returned when initialization succeeds
   - `PLUGIN_SKIP`: Returned when the Hex-Rays SDK is not available
3. **Callback Registration**: Uses `idaapi.notify_when()` to register for IDA events
4. **Plugin Flags**: The `flags` attribute is set to 0, indicating standard loading

The `wanted_name` attribute defines how the plugin appears in IDA's plugin list, while `comment` provides a brief description.

Sources: [HexRaysPyTools.py:13-19](), [HexRaysPyTools.py:45-50]()

## Summary

The initialization flow of HexRaysPyTools follows a systematic process that ensures all components are properly set up before the plugin becomes fully operational. The flow begins with the `PLUGIN_ENTRY()` function, continues through the plugin's `init()` method that initializes core components, and concludes with the `term()` method that handles cleanup when the plugin is unloaded.

This structured initialization process enables the plugin to integrate seamlessly with IDA Pro and the Hex-Rays decompiler, providing enhanced functionality for reverse engineering and code analysis.

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools.py](HexRaysPyTools.py)
- [HexRaysPyTools/core/__init__.py](HexRaysPyTools/core/__init__.py)
- [HexRaysPyTools/core/common.py](HexRaysPyTools/core/common.py)
- [HexRaysPyTools/core/const.py](HexRaysPyTools/core/const.py)

</details>



The Core Systems of HexRaysPyTools provide the fundamental functionality that powers the plugin's capabilities for structure and class reconstruction. This document explains the main subsystems of the plugin and how they interact. For details about how these systems are initialized, see [Initialization Flow](#2.1).

## Core Components Overview

HexRaysPyTools is built around several key subsystems that work together to provide comprehensive structure analysis and class reconstruction functionality.

```mermaid
graph TD
    subgraph "HexRaysPyTools Core Systems"
        TS["TemporaryStructureModel"] --> XS["XrefStorage"]
        TS --> VS["Variable Scanner"]
        VS --> XS
        TS --> CL["Classes"]
        CL --> VT["Virtual Tables"]
        SG["Structure Graph"] --> TS
        HF["Helper Functions"] --- TS
        HF --- VS
        HF --- XS
        HF --- SG
    end
    
    subgraph "External Interfaces"
        UI["UI Components"] --> TS
        UI --> CL
        UI --> SG
        CB["Callbacks"] --> TS
        CB --> VS
        CB --> XS
    end
```
*Diagram: Core System Components and Relationships*

Sources: [HexRaysPyTools.py:4-10]()

## Key System Components

### Temporary Structure System

The Temporary Structure system is the central component for structure reconstruction. It provides a model (`TemporaryStructureModel`) that manages temporary structures during the reconstruction process.

Main responsibilities:
- Creating and managing temporary structures
- Adding, removing, and modifying structure members
- Handling substructures and arrays
- Finalizing structures into IDA's local types

```mermaid
classDiagram
    class TemporaryStructureModel {
        +items: list
        +add_row(member)
        +pack()
        +finalize()
        +disable_rows(indices)
        +enable_rows(indices)
        +pack_substructure(indices)
        +unpack_substructure(indices)
        +resolve_types()
    }
    
    class Member {
        +offset: int
        +name: string
        +tinfo: tinfo_t
        +get_udt_member()
    }
    
    TemporaryStructureModel "1" -- "*" Member: contains
```
*Diagram: Temporary Structure Model Class Relationships*

Sources: [HexRaysPyTools.py:28](), [HexRaysPyTools/core/temporary_structure.py]() (referenced but not shown in file list)

### XrefStorage

The XrefStorage system tracks cross-references to structure fields throughout the codebase. It maintains a database of field accesses that helps identify where and how structures are used.

Main responsibilities:
- Storing references to structure fields
- Providing field usage information for structure reconstruction
- Facilitating field navigation and analysis

Sources: [HexRaysPyTools.py:9](), [HexRaysPyTools.py:30](), [HexRaysPyTools.py:41]()

### Variable Scanner

The Variable Scanner analyzes decompiled code to infer structure types from variable usage patterns. It identifies potential structures and their fields by examining how variables are accessed in code.

Main responsibilities:
- Scanning variables for structure patterns
- Inferring field types and offsets
- Detecting potential arrays and substructures

Sources: [HexRaysPyTools.py:5]() (implied by importation of core components)

### Classes System

The Classes system handles C++ class reconstruction, focusing on identifying and processing class hierarchies, virtual tables, and member functions.

Main responsibilities:
- Detecting and reconstructing C++ classes
- Managing virtual tables
- Creating class structures with proper inheritance

```mermaid
classDiagram
    class Class {
        +name: string
        +ordinal: int
        +vtables: dict
        +create_class()
        +update_from_local_types()
        +update_local_type()
    }
    
    class VirtualTable {
        +address: int
        +virtual_functions: list
        +populate()
        +import_to_structures()
        +show_virtual_functions()
        +scan_virtual_function()
    }
    
    VirtualTable "1" -- "*" VirtualFunction: contains
    Class "1" -- "*" VirtualTable: contains
```
*Diagram: Classes and Virtual Tables Relationships*

Sources: [HexRaysPyTools.py:6]() (implied by importation of core components)

### Structure Graph

The Structure Graph visualizes relationships between structures, allowing users to explore dependencies and connections between different data types.

Main responsibilities:
- Building a graph representation of structure relationships
- Calculating edges between structure nodes
- Providing visualization of structure dependencies

```mermaid
classDiagram
    class StructureGraph {
        +initialize_nodes()
        +calculate_edges()
        +get_nodes()
        +get_edges()
    }
    
    StructureGraph "1" -- "*" LocalType: contains
```
*Diagram: Structure Graph Class*

Sources: [HexRaysPyTools.py:6-7]() (implied by importation of core components)

### Helper Functions and Constants

The Helper Functions provide utility methods used throughout the plugin, while Constants define commonly used type information and values.

Main responsibilities:
- String manipulation for demangled names
- Type conversion utilities
- Predefined types and constants

Sources: [HexRaysPyTools/core/common.py:1-117](), [HexRaysPyTools/core/const.py:1-61]()

## System Interaction Model

The core systems in HexRaysPyTools interact in specific ways to provide the plugin's functionality:

```mermaid
sequenceDiagram
    participant User
    participant VS as "Variable Scanner"
    participant TS as "TemporaryStructureModel"
    participant XS as "XrefStorage"
    participant CL as "Classes System"
    
    User->>VS: Scan variable
    VS->>TS: Add discovered members
    VS->>XS: Record field references
    
    User->>TS: Modify structure
    TS->>TS: Update internal model
    
    User->>CL: Reconstruct class
    CL->>TS: Create structure from class
    CL->>CL: Handle virtual tables
    
    User->>XS: Find field references
    XS->>User: Display reference information
```
*Diagram: Core System Interaction Flow*

Sources: [HexRaysPyTools.py:13-43]()

## Core System Initialization

During plugin initialization, the core systems are set up in the following order:

1. Settings are loaded (`settings.load_settings()`)
2. Action manager is initialized (`action_manager.initialize()`)
3. Callback manager is initialized (`hx_callback_manager.initialize()`)
4. Temporary structure model is created (`cache.temporary_structure = TemporaryStructureModel()`)
5. Constants are initialized (`const.init()`)
6. XrefStorage is opened (`XrefStorage().open()`)

This initialization order ensures that dependencies between systems are properly resolved.

```mermaid
flowchart TD
    subgraph "Plugin Entry"
        A["PLUGIN_ENTRY()"]
        A --> B["Load settings"]
        A --> C["Set up logging"]
        A --> D["Register IDB open callback"]
    end
    
    subgraph "Plugin Init"
        E["init()"]
        E --> F["Check Hex-Rays SDK"]
        F --> G["Initialize action manager"]
        G --> H["Initialize callback manager"]
        H --> I["Create TemporaryStructureModel"]
        I --> J["Initialize constants"]
        J --> K["Open XrefStorage"]
    end
    
    subgraph "Plugin Termination"
        L["term()"]
        L --> M["Finalize action manager"]
        M --> N["Finalize callback manager"]
        N --> O["Close XrefStorage"]
    end
    
    A --> E
    K --> L
```
*Diagram: Core System Initialization and Termination Flow*

Sources: [HexRaysPyTools.py:20-42](), [HexRaysPyTools.py:45-50]()

## Fundamental Types and Constants

HexRaysPyTools defines several fundamental types and constants used throughout the core systems. These are initialized in the `const.py` module:

| Type Name | Description | IDA Type |
|-----------|-------------|----------|
| VOID_TINFO | Void type | idaapi.BT_VOID |
| PVOID_TINFO | Pointer to void | Pointer to VOID_TINFO |
| CONST_VOID_TINFO | Const void | idaapi.BT_VOID \| idaapi.BTM_CONST |
| CONST_PVOID_TINFO | Pointer to const void | Pointer to CONST_VOID_TINFO |
| CHAR_TINFO | Character type | idaapi.BTF_CHAR |
| PCHAR_TINFO | Pointer to character | Pointer to CHAR_TINFO |
| BYTE_TINFO | Byte type | idaapi.BTF_BYTE |
| PBYTE_TINFO | Pointer to byte | idaapi.dummy_ptrtype(1, False) |
| X_WORD_TINFO | Word type (DWORD for x32, QWORD for x64) | idaapi.get_unk_type(EA_SIZE) |
| PX_WORD_TINFO | Pointer to word | idaapi.dummy_ptrtype(EA_SIZE, False) |

Sources: [HexRaysPyTools/core/const.py:3-60]()

## Helper Utilities

The `common.py` module provides helper utilities for the core systems, particularly for handling demangled C++ names. The main function is `demangled_name_to_c_str`, which converts demangled C++ names into valid C identifiers by replacing special characters and operator symbols.

This functionality is essential for class reconstruction, as it allows the plugin to create valid C structures from demangled C++ names containing illegal characters.

Sources: [HexRaysPyTools/core/common.py:7-117]()

## Core System Cache

The plugin maintains a cache system that stores temporary data and structures between sessions. The `cache.py` module (not shown in the file list) provides this functionality, and the temporary structure model is stored in this cache:

```python
cache.temporary_structure = TemporaryStructureModel()
```

The cache is initialized when an IDB is opened, through the `cache.initialize_cache` callback registered with IDA.

Sources: [HexRaysPyTools.py:28](), [HexRaysPyTools.py:49]()

---

# Page: Structure Reconstruction

# Structure Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/new_field_creation.py](HexRaysPyTools/callbacks/new_field_creation.py)
- [HexRaysPyTools/core/temporary_structure.py](HexRaysPyTools/core/temporary_structure.py)
- [readme.md](readme.md)

</details>



Structure Reconstruction is a core feature of HexRaysPyTools that facilitates the analysis of binary code by reconstructing C/C++ structures from decompiled code. This system enables reverse engineers to progressively build structures from observed memory accesses, infer field types, and generate proper type definitions that can be applied throughout the codebase.

For information about class reconstruction specifically, see [Class Reconstruction](#4), and for the user interface components used for structure manipulation, see [Structure Builder](#5.1).

## System Overview

The Structure Reconstruction system provides a comprehensive workflow for identifying structure fields, tracking their usage across functions, and assembling them into coherent structures that can be inserted into IDA's type system.

```mermaid
flowchart TD
    A["Decompiled Code"] --> B["Variable Scanning"]
    B --> C["Temporary Structure Creation"]
    C --> D["Structure Modification"]
    D --> E["Structure Finalization"]
    E --> F["Type Application"]
    F --> G["Structure Added to IDA Types"]
    
    B --> H["Cross-Reference Collection"]
    H --> D
    
    I["Deep Variable Scanning"] --> B
```

Sources: [readme.md:42-61](), [HexRaysPyTools/core/temporary_structure.py:441-784]()

## Core Components

The Structure Reconstruction system is built around several key components that work together to enable structure analysis and creation.

```mermaid
classDiagram
    class "TemporaryStructureModel" {
        +items: list
        +main_offset: int
        +collisions: list
        +add_row()
        +pack()
        +finalize()
        +refresh_collisions()
        +calculate_array_size()
    }
    
    class "AbstractMember" {
        +offset: int
        +enabled: bool
        +is_array: bool
        +scanned_variables: set
        +switch_array_flag()
        +set_enabled()
        +has_collision()
    }
    
    class "Member" {
        +tinfo: tinfo_t
        +name: string
        +get_udt_member()
        +activate()
    }
    
    class "VoidMember" {
        +font: QFont
    }
    
    class "VirtualTable" {
        +address: int
        +virtual_functions: list
        +vtable_name: string
        +populate()
        +show_virtual_functions()
    }
    
    class "VirtualFunction" {
        +address: int
        +offset: int
        +visited: bool
        +show_location()
    }
    
    AbstractMember <|-- Member
    AbstractMember <|-- VirtualTable
    Member <|-- VoidMember
    TemporaryStructureModel "1" o-- "*" AbstractMember : contains
    VirtualTable "1" o-- "*" VirtualFunction : contains
```

Sources: [HexRaysPyTools/core/temporary_structure.py:39-118](), [HexRaysPyTools/core/temporary_structure.py:119-182](), [HexRaysPyTools/core/temporary_structure.py:183-386](), [HexRaysPyTools/core/temporary_structure.py:388-432](), [HexRaysPyTools/core/temporary_structure.py:441-784]()

### Temporary Structure Model

The `TemporaryStructureModel` is the central component that manages the structure reconstruction process. It stores the list of potential structure members (`items`), handles collisions between fields, and provides methods for manipulating the temporary structure.

Key features of the model include:
- Tracking field offsets and types
- Detecting and visualizing collisions between fields
- Calculating array sizes based on field spacing
- Packing and finalizing structures into IDA's type system
- Recognizing structure "shapes" to match existing types

Sources: [HexRaysPyTools/core/temporary_structure.py:441-784]()

### Members and Fields

The Structure Reconstruction system uses several classes to represent different types of structure members:

1. **AbstractMember** - Base class for all structure members with common properties:
   - Offset from structure base
   - Type information
   - Enabled/disabled state
   - Array flag
   - List of scanned variables where this member was observed

2. **Member** - Represents a regular structure field with a specific type and name

3. **VoidMember** - Special member type used for padding or unidentified memory

4. **VirtualTable** - Represents a virtual table pointer in a C++ class structure
   - Automatically populates virtual functions
   - Provides functionality to scan and analyze virtual functions
   - Manages import of virtual tables to IDA structures

Sources: [HexRaysPyTools/core/temporary_structure.py:39-118](), [HexRaysPyTools/core/temporary_structure.py:183-386](), [HexRaysPyTools/core/temporary_structure.py:388-432]()

## Reconstruction Workflow

The structure reconstruction process involves several steps to identify, collect, and organize structure members into coherent types.

```mermaid
sequenceDiagram
    participant User
    participant Scanner as "Variable Scanner"
    participant Builder as "Structure Builder"
    participant Model as "Temporary Structure Model"
    participant IDA as "IDA Type System"
    
    User->>Scanner: Scan Variable
    Scanner->>Model: Add Member
    Model->>Builder: Update View
    User->>Builder: Modify Structure
    User->>Builder: Resolve Conflicts
    User->>Builder: Finalize
    Model->>IDA: Create Structure Type
    IDA->>Scanner: Apply Type to Variables
```

Sources: [readme.md:46-51](), [HexRaysPyTools/core/temporary_structure.py:535-589]()

### 1. Variable Scanning

The process begins with scanning variables in decompiled code to identify potential structure fields:

- **Regular Scan**: Analyzes a variable within a single function, identifying field accesses like `var->field` or `var.field`
- **Deep Scan**: Recursively scans the variable across function boundaries, following variables that are passed as arguments

When a variable is scanned, the system extracts information about field offsets, observed types, and usage patterns.

Sources: [readme.md:58-61](), [HexRaysPyTools/core/temporary_structure.py:621-629]()

### 2. Structure Building

The collected field information is added to the temporary structure model, which organizes fields by offset and handles:

- **Collision Detection**: Identifying and visualizing overlapping fields
- **Type Resolution**: Determining the most appropriate type for each field
- **Array Detection**: Recognizing and marking consecutive fields with the same type as arrays
- **Substructure Packing**: Creating nested structures for groups of related fields

Users can interact with the structure through the Structure Builder interface to modify fields, resolve conflicts, and organize the structure.

Sources: [HexRaysPyTools/core/temporary_structure.py:519-629](), [HexRaysPyTools/core/temporary_structure.py:643-687]()

### 3. Structure Finalization

Once the structure is properly organized, it can be finalized:

1. The system generates a C-like type declaration
2. The user can edit the declaration if needed
3. The structure is added to IDA's Local Types
4. All variables that were scanned are updated with the new type

This process creates a properly defined structure that can be used throughout the codebase.

Sources: [HexRaysPyTools/core/temporary_structure.py:535-589](), [HexRaysPyTools/core/temporary_structure.py:691-694]()

## Field Cross-References

An important feature of the Structure Reconstruction system is its ability to track cross-references to structure fields. During decompilation, the system collects information about where each field is accessed in the code.

```mermaid
flowchart TD
    A["F5 Pressed (Decompile)"] --> B["Code Decompiled"]
    B --> C["Field References Collected"]
    C --> D["References Stored in Cache"]
    E["User Views Field Xrefs"] --> F["Display References"]
    F --> G["Navigate to Reference"]
```

Sources: [readme.md:100-101]()

Key aspects of the field cross-references system:

1. **Collection**: As code is decompiled, field references are automatically collected
2. **Storage**: References are stored in a cache for quick access
3. **Navigation**: Users can view references to fields and navigate to their usage in code
4. **Iterative Improvement**: As more code is decompiled, more references are collected, improving structure reconstruction

This feature helps users understand how structures are used throughout the codebase and assists in identifying additional fields or refining existing ones.

Sources: [readme.md:100-101](), [HexRaysPyTools/core/temporary_structure.py:804-823]()

## Advanced Features

The Structure Reconstruction system includes several advanced features to handle complex scenarios.

### Structure Recognition by Shape

The system can recognize existing structures that match the observed field pattern:

1. Fields collected through scanning are compared against existing structures
2. Structures with matching field offsets and compatible types are identified
3. Users can select the appropriate structure to apply it to the variable

This feature helps identify standard structures like Windows API structures or library types that might be used in the binary.

Sources: [readme.md:117-133](), [HexRaysPyTools/core/temporary_structure.py:643-687]()

### Gap Field Manipulation

When structures have gaps or padding between fields, the system provides tools to handle them appropriately:

1. **Gap Detection**: Identifying space between recognized fields
2. **Custom Field Creation**: Adding new fields in gap regions
3. **Padding Generation**: Automatically generating padding when needed

```mermaid
sequenceDiagram
    participant User
    participant HexRays as "Hex-Rays View"
    participant CreateField as "CreateNewField Action"
    participant Structure as "Structure Type"
    
    User->>HexRays: Right-click on gap field
    User->>CreateField: Select "Create New Field"
    CreateField->>User: Prompt for field declaration
    User->>CreateField: Enter field type and name
    CreateField->>Structure: Parse declaration
    CreateField->>Structure: Insert new field
    CreateField->>Structure: Adjust padding
    Structure->>HexRays: Refresh view
```

Sources: [HexRaysPyTools/callbacks/new_field_creation.py:22-136]()

### Containing Structure Detection

For negative offsets or CONTAINING_RECORD patterns (accessing a structure through a field pointer), the system can identify the containing structure:

1. When access to memory outside the structure boundaries is detected
2. Users can select a containing structure that would include both the original structure and the accessed field
3. The code is transformed to use CONTAINING_RECORD macro, making it more readable

Sources: [readme.md:138-157]()

## Integration with Other Components

The Structure Reconstruction system integrates with other components of HexRaysPyTools to provide a comprehensive reverse engineering solution.

```mermaid
flowchart TD
    A["Structure Reconstruction"] --> B["Class Reconstruction"]
    A --> C["Structure Graph"]
    A --> D["Field Cross-References"]
    
    B --> E["Virtual Table Analysis"]
    C --> F["Structure Relationships"]
    
    A --> G["Variable Renaming/Propagation"]
    A --> H["Type Library Integration"]
```

Sources: [readme.md:9-12]()

Key integrations include:

1. **Class Reconstruction**: Structures with virtual tables can be promoted to classes and managed through the Class Viewer

2. **Structure Graph**: Visualizes relationships between structures, showing how they reference each other

3. **Variable Renaming and Propagation**: As structures are identified, variable names can be propagated to related variables

4. **Type Library Integration**: Reconstructed structures can be compared against or imported from type libraries

This integration ensures that structure reconstruction is not an isolated feature but part of a holistic approach to understanding and manipulating decompiled code.

Sources: [readme.md:220-246](), [readme.md:239-255]()

## Summary

The Structure Reconstruction system in HexRaysPyTools provides a powerful set of tools for identifying, building, and managing structures in decompiled code. Through an iterative process of scanning, building, and refinement, users can create accurate structure definitions that significantly improve code readability and analysis.

The system's integration with other components like Class Reconstruction, Field Cross-References, and Structure Graph visualization creates a comprehensive environment for reverse engineering complex code bases with structured data types.

---

# Page: Temporary Structure System

# Temporary Structure System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/new_field_creation.py](HexRaysPyTools/callbacks/new_field_creation.py)
- [HexRaysPyTools/core/temporary_structure.py](HexRaysPyTools/core/temporary_structure.py)

</details>



The Temporary Structure System is a core component of HexRaysPyTools that enables the creation and manipulation of structure definitions during reverse engineering. It provides a flexible framework for incrementally building structure definitions by scanning variables, managing structure members, and handling virtual function tables before finalizing them as permanent types in IDA Pro.

For information about how variables are scanned to infer structure information, see [Variable Scanning](#3.2).

## Overview and Purpose

The Temporary Structure System serves as the foundation for structure reconstruction in HexRaysPyTools. It allows reverse engineers to:

1. Create temporary structure models that represent potential C/C++ structs or classes
2. Add and manage structure members, including regular fields and virtual tables
3. Handle collisions between overlapping fields
4. Convert reconstructed structures into permanent types in IDA Pro's local type system
5. Apply these types to variables in decompiled code

```mermaid
flowchart TD
    A["Reverse Engineer"] -->|"Identifies potential structure"| B["Scan Variable"]
    B --> C["Variable Scanner creates Members"]
    C --> D["Members added to TemporaryStructureModel"]
    D --> E["User refines structure in Structure Builder"]
    E -->|"Edits members"| E
    E -->|"Resolves collisions"| E
    E -->|"Sets arrays"| E
    E --> F["Pack/Finalize Structure"]
    F --> G["Structure created in IDA's Local Types"]
    G --> H["Structure applied to variables"]
```

Sources: [HexRaysPyTools/core/temporary_structure.py:441-795]()

## Core Components

The Temporary Structure System consists of several interrelated classes that model different aspects of a structure during reconstruction.

```mermaid
classDiagram
    AbstractMember <|-- Member
    AbstractMember <|-- VirtualTable
    Member <|-- VoidMember
    VirtualTable --> "many" VirtualFunction
    VirtualFunction <|-- ImportedVirtualFunction
    TemporaryStructureModel --> "many" AbstractMember

    class AbstractMember {
        +offset: int
        +origin: int
        +enabled: bool
        +is_array: bool
        +scanned_variables: set
        +tinfo: tinfo_t
        +type_equals_to(tinfo)
        +switch_array_flag()
        +activate(temp_struct)
        +set_enabled(enable)
        +has_collision(other)
    }
    
    class Member {
        +name: string
        +get_udt_member(array_size, offset)
        +activate(temp_struct)
    }
    
    class VoidMember {
        +type_equals_to(tinfo)
        +switch_array_flag()
        +set_enabled(enable)
    }
    
    class VirtualTable {
        +address: int
        +virtual_functions: list
        +name: string
        +vtable_name: string
        +populate()
        +create_tinfo()
        +import_to_structures()
        +show_virtual_functions(temp_struct)
        +scan_virtual_function(index, temp_struct)
    }
    
    class VirtualFunction {
        +address: int
        +offset: int
        +visited: bool
        +get_ptr_tinfo()
        +get_udt_member()
        +get_information()
        +show_location()
    }
    
    class TemporaryStructureModel {
        +main_offset: int
        +items: list
        +collisions: list
        +add_row(member)
        +get_name()
        +pack(start, stop)
        +have_member(member)
        +have_collision(row)
        +refresh_collisions()
        +finalize()
        +disable_rows(indices)
        +enable_rows(indices)
        +set_origin(indices)
        +make_array(indices)
        +pack_substructure(indices)
        +unpack_substructure(indices)
        +resolve_types()
    }
```

Sources: [HexRaysPyTools/core/temporary_structure.py:39-117](), [HexRaysPyTools/core/temporary_structure.py:119-180](), [HexRaysPyTools/core/temporary_structure.py:182-386](), [HexRaysPyTools/core/temporary_structure.py:388-419](), [HexRaysPyTools/core/temporary_structure.py:421-438](), [HexRaysPyTools/core/temporary_structure.py:441-795]()

### TemporaryStructureModel

The `TemporaryStructureModel` is the central class of the system. It extends `QtCore.QAbstractTableModel` to provide both data storage and UI representation capabilities. This class manages a collection of structure members, handles collisions between them, and provides methods to manipulate and finalize the structure.

Key properties:
- `main_offset`: The base offset from where variables are scanned
- `items`: List of members (fields) in the structure
- `collisions`: List of booleans indicating if members have collisions

Key methods:
- `add_row(member)`: Add a new member to the structure
- `pack(start, stop)`: Create a permanent structure type from the temporary structure
- `finalize()`: Pack the structure and clear the model
- `disable_rows(indices)` / `enable_rows(indices)`: Enable or disable members
- `make_array(indices)`: Mark a member as an array
- `resolve_types()`: Automatically resolve collisions based on member scores

Sources: [HexRaysPyTools/core/temporary_structure.py:441-795]()

### AbstractMember

`AbstractMember` is the base class for all members in a temporary structure. It provides common properties and methods for structure members.

Key properties:
- `offset`: Offset of the member from the base of the structure
- `origin`: The offset from which the variable was scanned
- `enabled`: Whether the member is enabled in the structure
- `is_array`: Whether the member is treated as an array
- `scanned_variables`: Set of variables from which this member was derived

Key methods:
- `type_equals_to(tinfo)`: Check if the member's type equals another type
- `switch_array_flag()`: Toggle the array flag
- `has_collision(other)`: Check if this member overlaps with another

Sources: [HexRaysPyTools/core/temporary_structure.py:39-117]()

### Member

`Member` is a concrete implementation of `AbstractMember` that represents a regular field in a structure.

Key properties:
- `name`: Name of the member (default: "field_XXX" where XXX is the offset)
- `tinfo`: Type information (IDA's `tinfo_t`)

Key methods:
- `get_udt_member(array_size, offset)`: Create an IDA `udt_member_t` for this member
- `activate(temp_struct)`: Allow user to change the type of this member

Sources: [HexRaysPyTools/core/temporary_structure.py:388-419]()

### VoidMember

`VoidMember` is a special type of `Member` for void/byte fields, typically used for padding or unrecognized data.

Key methods:
- `type_equals_to(tinfo)`: Always returns True (can be replaced by any type)
- `switch_array_flag()`: No-op (void members are always arrays)
- `set_enabled(enable)`: Set enabled status

Sources: [HexRaysPyTools/core/temporary_structure.py:421-438]()

### VirtualTable

`VirtualTable` represents a virtual function table in a C++ class. It extends `AbstractMember` and contains a list of `VirtualFunction` objects.

Key properties:
- `address`: Address of the virtual table in memory
- `virtual_functions`: List of functions in the virtual table
- `name`: Name of the virtual table in the structure
- `vtable_name`: Name of the virtual table type

Key methods:
- `populate()`: Populate the virtual table with functions
- `create_tinfo()`: Create a type info for the virtual table
- `import_to_structures()`: Import the virtual table to IDA's structures
- `show_virtual_functions(temp_struct)`: Show a list of functions in the virtual table
- `scan_virtual_function(index, temp_struct)`: Scan a specific virtual function
- `scan_virtual_functions(temp_struct)`: Scan all virtual functions

Sources: [HexRaysPyTools/core/temporary_structure.py:182-386]()

### VirtualFunction and ImportedVirtualFunction

`VirtualFunction` represents a function in a virtual table, while `ImportedVirtualFunction` is a special subclass for imported functions.

Key properties:
- `address`: Address of the function
- `offset`: Offset in the virtual table
- `visited`: Whether the function has been visited

Key methods:
- `get_ptr_tinfo()`: Get a pointer to the function's type info
- `get_udt_member()`: Create an IDA `udt_member_t` for this function
- `get_information()`: Get information about the function for display
- `show_location()`: Show the function in IDA

Sources: [HexRaysPyTools/core/temporary_structure.py:119-180]()

## Workflow and Usage

The Temporary Structure System follows a specific workflow for structure reconstruction:

1. **Creation**: A temporary structure is created, typically when a user scans a variable
2. **Population**: Members are added to the structure through variable scanning
3. **Refinement**: The user refines the structure by enabling/disabling members, setting arrays, etc.
4. **Finalization**: The structure is packed into a permanent IDA type
5. **Application**: The new type is applied to variables in the code

```mermaid
sequenceDiagram
    participant User
    participant Scanner as "Variable Scanner"
    participant TSM as "TemporaryStructureModel"
    participant IDA

    User->>+Scanner: Scan Variable
    Scanner->>Scanner: Analyze variable uses
    Scanner->>TSM: add_row(Member)
    Scanner->>-User: Scanning complete

    User->>+TSM: Modify structure
    Note over User,TSM: Enable/disable members,<br>Make arrays, etc.
    TSM->>-User: Structure updated

    User->>+TSM: pack() / finalize()
    TSM->>TSM: Create udt_data
    TSM->>IDA: Create new type
    IDA->>+User: Show type definition
    User->>-IDA: Confirm type
    
    TSM->>IDA: Apply type to variables
    IDA->>-User: Types applied
```

Sources: [HexRaysPyTools/core/temporary_structure.py:536-589](), [HexRaysPyTools/core/temporary_structure.py:691-695]()

### Adding Members

Members are added to a temporary structure using the `add_row(member)` method of `TemporaryStructureModel`. This method:
1. Checks if the member already exists in the structure
2. Inserts the member in the correct position (sorted by offset)
3. Refreshes collision information
4. Updates the model

Sources: [HexRaysPyTools/core/temporary_structure.py:519-625]()

### Handling Collisions

Collisions occur when two or more members overlap in memory. The system provides several ways to handle collisions:

1. **Manual Resolution**: Users can enable/disable members to resolve collisions
2. **Automatic Resolution**: The `resolve_types()` method automatically resolves collisions based on member scores
3. **Visual Indication**: Colliding members are highlighted in the UI

The system tracks collisions using the `collisions` list and the `refresh_collisions()` method.

Sources: [HexRaysPyTools/core/temporary_structure.py:595-618](), [HexRaysPyTools/core/temporary_structure.py:747-772]()

### Creating Arrays

Members can be marked as arrays using the `make_array(indices)` method, which calls `switch_array_flag()` on the selected member. The size of the array is calculated automatically based on the next enabled member using the `calculate_array_size(row)` method.

Sources: [HexRaysPyTools/core/temporary_structure.py:639-643](), [HexRaysPyTools/core/temporary_structure.py:713-717]()

### Packing Structures

Temporary structures are converted to permanent IDA types using the `pack(start, stop)` method. This method:

1. Checks for collisions
2. Creates an IDA `udt_type_data_t` object
3. Adds members to the structure, handling padding as needed
4. Creates a new type in IDA's local types
5. Applies the type to variables

The `finalize()` method calls `pack()` and then clears the model.

Sources: [HexRaysPyTools/core/temporary_structure.py:536-589](), [HexRaysPyTools/core/temporary_structure.py:691-695]()

## Virtual Table Handling

The Temporary Structure System includes special support for virtual tables through the `VirtualTable` class. This support enables:

1. Identification of virtual tables in memory
2. Extraction of virtual functions
3. Analysis of function signatures
4. Creation of virtual table structures in IDA

The `VirtualTable` class provides methods to show and scan virtual functions, which can help in understanding the class hierarchy and behavior.

```mermaid
flowchart TD
    A["User adds VirtualTable"] --> B["VirtualTable.populate()"]
    B --> C["VirtualFunctions created"]
    C --> D["User views functions"]
    D -->|"Double-click"| E["Show function in IDA"]
    D -->|"Scan"| F["Scan virtual function"]
    F --> G["Variable Scanner analyzes function"]
    G --> H["New members added to structure"]
```

Sources: [HexRaysPyTools/core/temporary_structure.py:182-386]()

## Integration with Other Systems

The Temporary Structure System integrates with several other components of HexRaysPyTools:

1. **Variable Scanner**: Scans variables to identify potential structure members and adds them to the temporary structure
2. **Structure Builder**: Provides a UI for managing temporary structures
3. **Field Cross-References**: Identifies references to structure fields
4. **Type Library**: Helps recognize known structure types

This integration creates a powerful system for structure reconstruction that combines automatic analysis with user guidance.

Sources: [HexRaysPyTools/core/temporary_structure.py:306-309]()

## Internal Scoring System

The system uses a scoring mechanism to determine which members are most likely to be correct when resolving collisions. The score is calculated based on:

1. The type of the member (with simpler types receiving lower scores)
2. Whether the member is a function pointer (function pointers receive high scores)
3. Whether the member is a virtual table (virtual tables receive the highest scores)

This scoring system is used by the `resolve_types()` method to automatically resolve collisions.

| Type | Score | Notes |
|------|-------|-------|
| Basic integer types | Low | `unsigned __int8`, `__int8`, etc. |
| Pointer types | Medium | `void *`, `char *`, etc. |
| Function pointers | High | Depends on complexity of signature |
| Virtual tables | Highest | Fixed score of 0x2000 |

Sources: [HexRaysPyTools/core/temporary_structure.py:15-21](), [HexRaysPyTools/core/temporary_structure.py:76-93]()

## Conclusion

The Temporary Structure System is a fundamental component of HexRaysPyTools that enables flexible and powerful structure reconstruction. By providing a framework for incrementally building and refining structures, it helps reverse engineers understand complex data structures in binary code.

The system's ability to handle different types of members, resolve collisions, and integrate with other components makes it a versatile tool for reverse engineering complex applications.

---

# Page: Variable Scanning

# Variable Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/api.py](HexRaysPyTools/api.py)
- [HexRaysPyTools/callbacks/guess_allocation.py](HexRaysPyTools/callbacks/guess_allocation.py)
- [HexRaysPyTools/core/variable_scanner.py](HexRaysPyTools/core/variable_scanner.py)

</details>



## Purpose and Scope

The Variable Scanning system is a core component of HexRaysPyTools that analyzes how variables are used throughout decompiled code to infer structural information. This subsystem enables the plugin to reconstruct C/C++ structures by examining variable access patterns, memory operations, and parameter passing.

This document covers the architecture, components, and workflows of the Variable Scanning system. For information about how inferred structures are stored and manipulated, see [Temporary Structure System](#3.1).

## System Architecture

Variable Scanning uses a visitor pattern to traverse the Abstract Syntax Tree (AST) of decompiled functions, looking for patterns that suggest structure usage. The system can perform different types of scans:

1. **Shallow Scanning**: Examines variable usage within a single function
2. **Deep Scanning**: Recursively follows variables through function calls
3. **Return Value Scanning**: Analyzes how function return values are used in caller functions

```mermaid
flowchart TD
    A["Variable in Decompiled Code"] --> B{"Scan Type Selection"}
    B -->|"Shallow Scan"| C["NewShallowSearchVisitor"]
    B -->|"Deep Scan"| D["NewDeepSearchVisitor"]
    B -->|"Return Value Scan"| E["DeepReturnVisitor"]
    
    C --> F["SearchVisitor"]
    D --> F
    E --> F
    
    F --> G["Structure Member Extraction"]
    G --> H["Member Addition to Temporary Structure"]
    
    subgraph "Inferred Objects"
        I1["Variables"]
        I2["Parameters"]
        I3["Global Objects"]
        I4["Structure Fields"]
    end
    
    I1 --> A
    I2 --> A
    I3 --> A
    I4 --> A
```

**Variable Scanning System Components**

Sources: [HexRaysPyTools/core/variable_scanner.py:11-338]()

## Scanned Objects

The system uses a class hierarchy to represent different kinds of objects that can be scanned. The base class is `ScannedObject`, with specialized subclasses for different variable types.

```mermaid
classDiagram
    class ScannedObject {
        +name: string
        +expression_address: ea_t
        +func_ea: ea_t
        +origin: int
        +_applicable: bool
        +apply_type(tinfo)
        +create(obj, expression_address, origin, applicable)
        +to_list()
    }
    
    class ScannedGlobalObject {
        +__obj_ea: ea_t
        +apply_type(tinfo)
    }
    
    class ScannedVariableObject {
        +__lvar: lvar_locator_t
        +apply_type(tinfo)
    }
    
    class ScannedStructureMemberObject {
        +__struct_name: string
        +__struct_offset: int
        +apply_type(tinfo)
    }
    
    ScannedObject <|-- ScannedGlobalObject
    ScannedObject <|-- ScannedVariableObject
    ScannedObject <|-- ScannedStructureMemberObject
```

**Scanned Object Class Hierarchy**

Each scanned object stores information about a variable, its origin (offset in original structure), and has the ability to apply a type to the variable once structure inference is complete.

| Object Type | Description | Application Method |
|-------------|-------------|-------------------|
| `ScannedGlobalObject` | Global variables or objects | Sets type info using `idaapi.set_tinfo()` |
| `ScannedVariableObject` | Local variables within functions | Sets variable type in decompiler view |
| `ScannedStructureMemberObject` | Structure members | Not yet implemented |

Sources: [HexRaysPyTools/core/variable_scanner.py:19-115]()

## Search Visitors

The `SearchVisitor` class extends the `ObjectVisitor` from the API and provides the core functionality for scanning variables and extracting structure members.

```mermaid
classDiagram
    class ObjectVisitor {
        +process()
        +set_callbacks()
        +_manipulate(cexpr, obj)
    }
    
    class SearchVisitor {
        +__origin: int
        +__temporary_structure: TemporaryStructure
        +_manipulate(cexpr, obj)
        +_get_member(offset, cexpr, obj, tinfo, obj_ea)
        +_parse_call(call_cexpr, arg_cexpr, offset)
        +_parse_left_assignee(cexpr, offset)
        +__extract_member_from_pointer(cexpr, obj)
        +__extract_member_from_xword(cexpr, obj)
        +__extract_member(cexpr, obj, offset, parents, parents_type)
    }
    
    class NewShallowSearchVisitor {
    }
    
    class NewDeepSearchVisitor {
    }
    
    class DeepReturnVisitor {
        +__callers_ea: list
        +__call_obj: Object
        +_start()
        +_finish()
        +__prepare_scanner()
        +__iter_callers()
    }
    
    ObjectVisitor <|-- SearchVisitor
    SearchVisitor <|-- NewShallowSearchVisitor
    SearchVisitor <|-- NewDeepSearchVisitor
    NewDeepSearchVisitor <|-- DeepReturnVisitor
```

**Search Visitor Class Hierarchy**

The search visitors traverse the AST of the decompiled code looking for patterns that suggest structure access. When such patterns are found, they extract member information and add it to the temporary structure.

Sources: [HexRaysPyTools/core/variable_scanner.py:117-297](), [HexRaysPyTools/core/variable_scanner.py:298-338]()

## Member Extraction Process

The core of Variable Scanning is the extraction of structure members from variable accesses. This is handled by methods in the `SearchVisitor` class:

1. `__extract_member_from_pointer`: Extracts structure members from pointer dereferences
2. `__extract_member_from_xword`: Extracts structure members from direct access
3. `__extract_member`: Common extraction logic for both approaches

The visitor analyzes expression patterns to identify:
- Offset calculation (e.g., `var + offset`)
- Type casts (e.g., `(TYPE*)var`)
- Dereferences (e.g., `*(TYPE*)(var + offset)`)
- Assignments (e.g., `*(TYPE*)(var + offset) = value`)
- Function calls with structure pointers (e.g., `function((TYPE*)(var + offset))`)

When an access pattern is identified, the system:
1. Determines the offset within the structure
2. Identifies the type of the member
3. Creates a `Member` object with this information
4. Adds the member to the temporary structure

Sources: [HexRaysPyTools/core/variable_scanner.py:130-296]()

## Variable Scanning Workflow

The variable scanning process follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as HexRaysPyTools
    participant Scanner as VariableScanner
    participant Visitor as SearchVisitor
    participant TempStruct as TemporaryStructure
    
    User->>Plugin: Right-click on variable
    User->>Plugin: Select "Scan variable" or "Deep scan"
    Plugin->>Scanner: Create appropriate visitor
    
    alt Shallow Scan
        Scanner->>Visitor: Create NewShallowSearchVisitor
    else Deep Scan
        Scanner->>Visitor: Create NewDeepSearchVisitor
    else Return Value Scan
        Scanner->>Visitor: Create DeepReturnVisitor
    end
    
    Scanner->>Visitor: Process()
    
    loop For each expression
        Visitor->>Visitor: Visit expression
        Visitor->>Visitor: Check for structure access patterns
        Visitor->>Visitor: Extract member information
        Visitor->>TempStruct: Add member
    end
    
    alt Deep or Return Scan
        loop For function calls
            Visitor->>Scanner: Scan function parameters/return values
        end
    end
    
    Visitor->>Scanner: Return collected information
    Scanner->>Plugin: Display temporary structure
    Plugin->>User: Show structure builder interface
```

**Variable Scanning Workflow**

For deep scanning, the visitor maintains a set of already scanned functions to avoid infinite recursion in cyclic call graphs. The system also has a debug mode that can visualize the scan tree.

Sources: [HexRaysPyTools/core/variable_scanner.py:11-16](), [HexRaysPyTools/core/variable_scanner.py:298-338]()

## Integration with ScanObject API

The Variable Scanner relies heavily on the `ScanObject` API, which provides abstractions for different kinds of objects in the decompiled code:

| ScanObject Type | Description | Purpose in Scanning |
|-----------------|-------------|---------------------|
| `VariableObject` | Local variables | Tracks function parameters and local vars |
| `StructPtrObject` | Structure pointer access | Tracks structure field access via pointers |
| `StructRefObject` | Structure reference access | Tracks structure field access via references |
| `GlobalVariableObject` | Global variables | Tracks global structure instances |
| `CallArgObject` | Function call arguments | Tracks variables passed to functions |
| `ReturnedObject` | Function return values | Tracks function return values |
| `MemoryAllocationObject` | Memory allocations | Identifies structure allocations |

The `ScannedObject.create()` method acts as a factory, creating the appropriate `ScannedObject` subclass based on the `ScanObject` type:

```
ScanObject (from API) → ScannedObject.create() → Appropriate ScannedObject subclass
```

Sources: [HexRaysPyTools/api.py:13-205](), [HexRaysPyTools/core/variable_scanner.py:42-51]()

## Type Inference

One of the primary purposes of variable scanning is to infer the types of structure members. This is accomplished by analyzing:

1. **Assignment expressions**: When a value is assigned to a structure field
2. **Function call parameters**: When a structure field is passed to a function
3. **Type casts**: When a structure field is cast to a specific type
4. **Object references**: When a structure field holds a reference to a known object

The search visitor has specialized methods for handling different scenarios:

- `__deref_tinfo`: Dereferences a pointer type to get the pointed type
- `_parse_call`: Analyzes function calls to infer parameter types
- `_parse_left_assignee`: Analyzes assignments to infer types

For special cases like virtual tables and function pointers, the system has additional logic:

```python
if temporary_structure.VirtualTable.check_address(obj_ea):
    return temporary_structure.VirtualTable(offset, obj_ea, scan_obj, self.__origin)
if helper.is_code_ea(obj_ea):
    cfunc = helper.decompile_function(obj_ea)
    if cfunc:
        tinfo = cfunc.type
        tinfo.create_ptr(tinfo)
    else:
        tinfo = const.DUMMY_FUNC
    return temporary_structure.Member(offset, tinfo, scan_obj, self.__origin)
```

This enables detection of virtual tables and function pointers within structures, contributing to C++ class reconstruction.

Sources: [HexRaysPyTools/core/variable_scanner.py:145-177](), [HexRaysPyTools/core/variable_scanner.py:278-296]()

## Practical Usage

Variable scanning can be triggered in several ways:

1. **Right-click on a variable → Scan variable**: Performs shallow scanning of the variable
2. **Right-click on a variable → Deep scan variable**: Scans the variable and follows it through function calls
3. **Right-click on a function → Deep scan return value**: Scans how the return value is used in caller functions

The scanning results are added to a temporary structure, which can then be edited in the Structure Builder and eventually applied back to the variables.

Note that there is a configuration setting `SETTING_SCAN_ALL_ARGUMENTS` that controls whether all function arguments should be recursively scanned or only the first one.

Sources: [HexRaysPyTools/core/variable_scanner.py:11-13]()

## Example: Guess Allocation

One practical application of variable scanning is the "Guess Allocation" feature, which uses recursive upwards scanning to trace where memory for a structure is allocated.

This feature analyzes a variable and finds:
- HEAP allocations (e.g., `malloc`, `operator new`)
- STACK allocations (variables with address-of operator)
- GLOBAL allocations (global variables)

This information helps users understand the lifetime and ownership of structures, which is valuable for reverse engineering object-oriented code.

Sources: [HexRaysPyTools/callbacks/guess_allocation.py:9-65]()

## Conclusion

The Variable Scanning system is a powerful component of HexRaysPyTools that enables automatic structure reconstruction by analyzing how variables are used in decompiled code. By examining memory access patterns, function calls, and type casts, it builds up a picture of structure layouts that may not be explicit in the binary.

This system integrates with the Temporary Structure system to create and refine structures, which can then be applied back to the decompiled code to improve readability and analysis.

---

# Page: Field Cross-References

# Field Cross-References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/struct_xref_collector.py](HexRaysPyTools/callbacks/struct_xref_collector.py)
- [HexRaysPyTools/core/struct_xrefs.py](HexRaysPyTools/core/struct_xrefs.py)
- [HexRaysPyTools/core/structure_graph.py](HexRaysPyTools/core/structure_graph.py)

</details>



## Purpose and Scope

The Field Cross-References system is responsible for tracking and managing references to structure fields throughout a binary. It collects, stores, and provides access to cross-reference data that shows where and how structure fields are accessed in the code. This information is crucial for understanding structure usage patterns, aiding in structure reconstruction, and improving understanding of complex binary code.

This system focuses exclusively on tracking field references within structures. For information about structure reconstruction, see [Temporary Structure System](#3.1), and for variable scanning, see [Variable Scanning](#3.2).

Sources: [HexRaysPyTools/core/struct_xrefs.py:1-110]()

## System Architecture

The Field Cross-References system consists of three main components that work together to collect, store, and provide access to structure field references:

1. **XrefStorage** - Singleton class that maintains a persistent store of all structure field references
2. **StructXrefCollector** - HexRays event handler that initiates the collection process
3. **StructXrefCollectorVisitor** - C-tree visitor that identifies and extracts structure field references

### Field Cross-References System Architecture

```mermaid
flowchart TD
    subgraph "Collection Process"
        HexRays["HexRays Decompiler"] -->|"Maturity Event"| Collector["StructXrefCollector"]
        Collector -->|"Processes Function"| Visitor["StructXrefCollectorVisitor"]
        Visitor -->|"Traverses C-tree"| MemAccess["Memory Access Expressions"]
        MemAccess -->|"Extract Reference Info"| XrefInfo["XrefInfo (func_ea, offset, line, type)"]
        XrefInfo -->|"Update"| Storage["XrefStorage"]
    end

    subgraph "Storage System"
        Storage -->|"Persist"| IDA_DB["IDA Database"]
        Storage -->|"Query"| Client["Client Systems"]
    end

    subgraph "Usage"
        Client -->|"Get References For Field"| FieldXrefs["Field Reference List"]
        FieldXrefs -->|"Display"| UI["User Interface"]
    end
```

Sources: [HexRaysPyTools/callbacks/struct_xref_collector.py:97-107](), [HexRaysPyTools/core/struct_xrefs.py:10-25]()

## Core Components

### XrefStorage

`XrefStorage` is a singleton class that serves as the central repository for structure field cross-references. It uses a multi-level nested dictionary to store references organized by structure ordinal, function offset, and field offset.

```mermaid
classDiagram
    class XrefStorage {
        -storage: dict
        -__delete_items_helper: defaultdict
        +open()
        +close()
        +save()
        +update(function_offset, data)
        +get_structure_info(ordinal, struct_offset)
    }
    
    class XrefInfo {
        +func_ea: int
        +offset: int
        +line: str
        +type: str
    }
    
    XrefStorage -- XrefInfo : returns
```

Key features of `XrefStorage`:
- Uses a singleton pattern to ensure a single instance across the application
- Persists cross-reference data in the IDA database using JSON serialization
- Provides methods for adding, updating, and querying cross-references
- Manages memory usage by only keeping relevant data

Sources: [HexRaysPyTools/core/struct_xrefs.py:24-109]()

### StructXrefCollector

`StructXrefCollector` is a HexRays event handler that triggers the collection process when a function is fully decompiled. It's registered with the HexRays callback system to receive decompilation maturity events.

```mermaid
classDiagram
    class StructXrefCollector {
        +handle(event, *args)
    }
    
    class HexRaysEventHandler {
        +handle(event, *args)
    }
    
    StructXrefCollector --|> HexRaysEventHandler
```

When a function reaches the `CMAT_FINAL` maturity level (indicating decompilation is complete), `StructXrefCollector` creates a `StructXrefCollectorVisitor` to analyze the function and update the `XrefStorage` with any structure field references found.

Sources: [HexRaysPyTools/callbacks/struct_xref_collector.py:97-107]()

### StructXrefCollectorVisitor

`StructXrefCollectorVisitor` is the workhorse of the system, traversing the C-tree (AST) representation of a decompiled function to identify and extract structure field references.

```mermaid
classDiagram
    class StructXrefCollectorVisitor {
        -__cfunc: cfunc_t
        -__function_address: int
        -__result: dict
        -__storage: XrefStorage
        +visit_expr(expression)
        +process()
        -__find_ref_address(cexpr)
        -__get_type(cexpr)
        -__get_line()
    }
    
    class ctree_parentee_t {
        +apply_to(item, parent)
        +parents: list
    }
    
    StructXrefCollectorVisitor --|> ctree_parentee_t
```

The visitor focuses on two specific expression types:
- `cot_memptr` - Structure access via pointer (e.g., `ptr->field`)
- `cot_memref` - Structure access via reference (e.g., `struct.field`)

For each structure field access, the visitor extracts:
- Structure type ordinal
- Field offset within the structure
- Address of the access
- Type of access (read, write, or function argument)
- Source code line containing the access

Sources: [HexRaysPyTools/callbacks/struct_xref_collector.py:13-96]()

## Data Model

### Storage Format

The cross-reference data is stored in a nested dictionary structure with the following hierarchy:

```mermaid
flowchart TD
    Storage[Storage Dictionary] --> Ordinals["Ordinals {ordinal: dict}"]
    Ordinals --> Functions["Functions {func_offset: dict}"]
    Functions --> Fields["Fields {field_offset: list}"]
    Fields --> Xrefs["Xrefs [(offset, line, type)]"]
```

This structure allows efficient lookups by structure ordinal and field offset when needed.

### XrefInfo

Information about each individual cross-reference is represented by the `XrefInfo` namedtuple, which contains:

| Field | Type | Description |
|-------|------|-------------|
| func_ea | int | Function address containing the reference |
| offset | int | Offset from function start to the reference |
| line | str | Decompiled source code line containing the reference |
| type | str | Type of reference: 'R' (read), 'W' (write), or 'Arg' (function argument) |

Sources: [HexRaysPyTools/core/struct_xrefs.py:11]()

## Collection Process

### Reference Collection Flow

```mermaid
sequenceDiagram
    participant HexRays as HexRays Decompiler
    participant Collector as StructXrefCollector
    participant Visitor as StructXrefCollectorVisitor
    participant Storage as XrefStorage
    
    HexRays->>Collector: hxe_maturity event (CMAT_FINAL)
    Collector->>Visitor: Create visitor with cfunc
    Visitor->>Visitor: apply_to(cfunc.body)
    
    loop For each expression
        Visitor->>Visitor: visit_expr(expression)
        alt expression is cot_memptr or cot_memref
            Visitor->>Visitor: Extract structure info
            Visitor->>Visitor: Find reference address
            Visitor->>Visitor: Determine usage type (R/W/Arg)
            Visitor->>Visitor: Get source code line
            Visitor->>Visitor: Add to result dictionary
        end
    end
    
    Visitor->>Storage: update(function_address, result)
    Storage->>Storage: Update internal storage
```

### Reference Type Detection

The system categorizes each reference into one of three types:

1. **Read (R)** - The structure field's value is read but not modified
2. **Write (W)** - The structure field's value is being written to
3. **Argument (Arg)** - The structure field is passed as a function argument

The type is determined by examining the parent expressions in the C-tree, particularly looking for assignment operations (`cot_asg`) and function calls (`cot_call`).

Sources: [HexRaysPyTools/callbacks/struct_xref_collector.py:74-89]()

## Usage and Integration

### Getting Field References

To retrieve references to a specific structure field, client code can use the `get_structure_info` method of `XrefStorage`:

```python
# Get all references to field at offset X in structure with ordinal Y
xrefs = XrefStorage().get_structure_info(ordinal=Y, struct_offset=X)

# Each xref contains function address, offset within function, source line, and access type
for xref in xrefs:
    print(f"Function: {hex(xref.func_ea)}, Offset: {xref.offset}, Type: {xref.type}")
    print(f"Code: {xref.line}")
```

### Integration with Other Systems

The Field Cross-References system integrates with other HexRaysPyTools components:

1. **Structure Reconstruction** - Helps understand how structures are used across the codebase
2. **Class Reconstruction** - Provides insights about class field usage patterns
3. **Structure Graph** - Complements structural relationship visualization with usage information

Sources: [HexRaysPyTools/core/struct_xrefs.py:72-85]()

## Storage Management

The system includes several features to manage storage efficiently:

1. **Persistent Storage** - Cross-references are stored in the IDA database using a named blob
2. **Configurable Storage** - Storage can be disabled via settings (`STORE_XREFS`)
3. **Clean Updates** - When rescanning a function, obsolete references are removed
4. **JSON Serialization** - Data is serialized using JSON for persistence

Sources: [HexRaysPyTools/core/struct_xrefs.py:56-62](), [HexRaysPyTools/core/struct_xrefs.py:36-49]()

---

# Page: Class Reconstruction

# Class Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/classes.py](HexRaysPyTools/core/classes.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

HexRaysPyTools' Class Reconstruction system is designed to identify, manage, and manipulate C++ classes in a decompiled binary. It primarily focuses on virtual table detection and class hierarchy reconstruction, making it easier to understand complex object-oriented code structure in reverse engineering tasks. 

For information on related systems, see [Structure Reconstruction](#3) for general structure-related capabilities, [Virtual Tables](#4.1) for detailed information on virtual table processing, and [Class Viewer](#4.2) for information about the user interface specifically for working with classes.

## Core Model

The class reconstruction system in HexRaysPyTools revolves around three primary entities: Classes, Virtual Tables, and Virtual Methods. The system identifies these components by scanning IDA's local types database for structures that contain pointers to other structures with function pointers.

```mermaid
classDiagram
    direction TB
    Class "1" -- "*" VirtualTable : contains
    VirtualTable "1" -- "*" VirtualMethod : contains
    VirtualMethod "*" -- "*" VirtualMethod : parent/child
    
    class Class {
        +name: string
        +ordinal: int
        +vtables: dict
        +create_class()
        +update_from_local_types()
        +update_local_type()
    }
    
    class VirtualTable {
        +ordinal: int
        +tinfo: tinfo_t
        +class_: list
        +virtual_functions: list
        +update()
        +update_local_type()
    }
    
    class VirtualMethod {
        +tinfo: tinfo_t
        +name: string
        +parents: list
        +ra_addresses: list
        +commit()
        +open_function()
    }
```

Sources: [HexRaysPyTools/core/classes.py:13-398]()

## Class Discovery and Identification Process

The class reconstruction system works by analyzing IDA's local types to identify potential C++ classes, then processing the relationship between structures and their pointers to virtual tables.

```mermaid
flowchart TB
    Start["Initialize Class Scanner"] --> ScanLocalTypes["Scan IDA Local Types"]
    ScanLocalTypes --> LoopTypes["For each ordinal in Local Types"]
    LoopTypes --> GetType["Get tinfo for ordinal"]
    GetType --> CheckStruct{"Is Structure?"}
    CheckStruct -- "Yes" --> LookFields["Examine structure fields"]
    CheckStruct -- "No" --> NextType["Next Type"]
    LookFields --> FindPointers["Look for pointers to other structures"]
    FindPointers --> CheckVTable{"Has vtable pointers?"}
    CheckVTable -- "Yes" --> CreateClass["Create Class instance"]
    CheckVTable -- "No" --> NextType
    CreateClass --> CreateVTables["Create VirtualTable instances"]
    CreateVTables --> CreateVMethods["Create VirtualMethod instances"]
    CreateVMethods --> NextType
    NextType --> LoopTypes
    LoopTypes -- "All processed" --> End["Display Class hierarchy"]
```

Sources: [HexRaysPyTools/core/classes.py:282-316](), [HexRaysPyTools/core/classes.py:435-467]()

## Key Components

### Class

The `Class` class represents a C++ class discovered in the binary and operates as the top-level container in the class hierarchy. It manages a collection of virtual tables and provides functions for creating, updating, and synchronizing with IDA's local types database.

Key attributes and methods:
- `name`: The class name (structure name in IDA)
- `ordinal`: The type ordinal in IDA's local types
- `vtables`: Dictionary of virtual tables, with offsets as keys
- `create_class()`: Static method that analyzes a type ordinal to create a Class instance
- `update_from_local_types()`: Refreshes the class from IDA's local types database
- `update_local_type()`: Applies changes back to IDA's local types database

Sources: [HexRaysPyTools/core/classes.py:282-398]()

### VirtualTable

The `VirtualTable` class represents a virtual function table found within a class structure. Each virtual table contains a set of virtual functions and is linked to the parent class.

Key attributes and methods:
- `ordinal`: The ordinal in IDA's local types
- `tinfo`: Type information for the virtual table
- `class_`: Reference to the parent Class object(s)
- `virtual_functions`: List of VirtualMethod objects
- `update()`: Updates the virtual table from IDA's local types
- `update_local_type()`: Applies changes back to IDA's local types
- `set_first_argument_type()`: Sets the this-pointer type for all virtual functions

Sources: [HexRaysPyTools/core/classes.py:164-279]()

### VirtualMethod

The `VirtualMethod` class represents a single virtual function within a virtual table. It tracks the function's name, type, and addresses where it's implemented.

Key attributes and methods:
- `tinfo`: Type information for the function
- `name`: Function name
- `parents`: List of parent VirtualTable objects
- `ra_addresses`: List of relative addresses where the function is implemented
- `commit()`: Applies name and type changes to the IDA database
- `open_function()`: Opens the function in IDA's decompiler view
- `set_first_argument_type()`: Sets the this-pointer type for the function

Sources: [HexRaysPyTools/core/classes.py:13-162]()

## Class Reconstruction Workflow

```mermaid
sequenceDiagram
    participant User
    participant ClassViewer as "Class Viewer"
    participant Scanner as "Class Scanner"
    participant IDA as "IDA Database"
    
    User->>ClassViewer: Open Classes View
    ClassViewer->>Scanner: Initialize class scanner
    Scanner->>IDA: Query all local types
    loop For each structure type
        Scanner->>IDA: Get type information
        Scanner->>Scanner: Check for vtable pointers
        alt Has vtable pointers
            Scanner->>Scanner: Create Class instance
            Scanner->>Scanner: Create VirtualTable instances
            Scanner->>Scanner: Create VirtualMethod instances
        end
    end
    Scanner->>ClassViewer: Return class hierarchy
    ClassViewer->>User: Display class tree
    
    User->>ClassViewer: Edit class/method name or type
    ClassViewer->>Scanner: Mark item as modified
    
    User->>ClassViewer: Commit changes
    ClassViewer->>Scanner: Update local types
    Scanner->>IDA: Apply changes to database
    
    User->>ClassViewer: Double-click on virtual function
    ClassViewer->>Scanner: Open function
    Scanner->>IDA: Navigate to function implementation
```

Sources: [HexRaysPyTools/core/classes.py:435-587]()

## Integration with IDA Pro

The class reconstruction system integrates with IDA Pro through several key interfaces:

1. **Local Types Database**: The system reads and writes to IDA's local types database to discover class structures and update them when modifications are made.

2. **Function Navigation**: When a user selects a virtual function, the system uses IDA's API to navigate to the function's implementation in the disassembly or decompiler view.

3. **Type Information**: The system leverages IDA's type information system (`tinfo_t`) to manage and manipulate type definitions.

4. **Name Management**: The system can rename functions in the database when virtual function names are modified.

Sources: [HexRaysPyTools/core/classes.py:146-156](), [HexRaysPyTools/core/classes.py:335-341]()

## User Interface

The Class Viewer interface presents a hierarchical tree view of discovered classes:

1. **Top Level**: Class names
2. **Second Level**: Virtual tables within each class
3. **Third Level**: Virtual functions within each virtual table

The interface provides several features:

- **Visual Indicators**: Modified items appear in italic font to indicate pending changes
- **Inline Editing**: Class names, virtual table names, and function declarations can be edited directly
- **Context Menu**: Right-clicking provides options to set the first argument type, refresh the view, commit changes, or roll back changes
- **Filtering**: Classes can be filtered by name or by the existence of functions matching a regular expression pattern
- **Navigation**: Double-clicking on a virtual function navigates to its implementation

Sources: [HexRaysPyTools/core/classes.py:434-614](), [readme.md:220-236]()

## Class Reconstruction Example

Here's a simplified example of how class reconstruction works in practice:

1. The user opens the Class Viewer (View → Open Subview → Classes)
2. HexRaysPyTools scans all types in IDA's local types database
3. For each structure that contains pointers to virtual tables, a Class object is created
4. The Class Viewer displays a hierarchical view of all discovered classes
5. The user can edit class names, function names, and function declarations
6. Changes can be committed to update the IDA database or rolled back to discard changes
7. The user can navigate to virtual function implementations by double-clicking on them

## Best Practices

1. **Rename Functions First**: It's recommended to rename virtual functions before debugging, as IDA can sometimes change default names, making it harder to track virtual tables.

2. **Commit Changes Frequently**: After making a set of related changes, commit them to keep the IDA database synchronized with your understanding of the code.

3. **Use Set First Argument Type**: This feature automatically sets the "this" pointer type for all virtual functions, improving type propagation in the decompiler.

4. **Use Filtering**: When working with large codebases, use filtering to focus on specific classes or functions.

Sources: [readme.md:227-236]()

## Related Systems

The Class Reconstruction system works closely with other HexRaysPyTools subsystems:

- **Structure Reconstruction**: Classes are specialized structures, and the class reconstruction system builds on the structure reconstruction capabilities.
- **Virtual Table Analysis**: The detection and processing of virtual tables is a core part of class reconstruction.
- **Type Library Integration**: The system can import types from IDA's type libraries to improve class reconstruction.

For more information on these related systems, see [Structure Reconstruction](#3), [Virtual Tables](#4.1), and [Type Library Integration](#7.1).

---

# Page: Virtual Tables

# Virtual Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/classes.py](HexRaysPyTools/core/classes.py)

</details>



## Purpose and Scope

This document describes the Virtual Tables system within HexRaysPyTools, which handles the detection, representation, and manipulation of C++ virtual function tables (vtables) in binary files. The system enables reconstruction of C++ class hierarchies and facilitates navigation to virtual function implementations. For information about the broader Class Reconstruction system, see [Class Reconstruction](#4).

## Overview

In C++ programs, virtual tables are compiler-generated structures that support runtime polymorphism. Each class with virtual functions has an associated vtable containing function pointers. The Virtual Tables system in HexRaysPyTools detects these tables, reconstructs their relationships, and allows users to work with them through the Class Viewer interface.

## Core Classes

The Virtual Tables system is implemented primarily in `classes.py` and consists of three main classes:

```mermaid
classDiagram
    Class "1" -- "*" VirtualTable : vtables[offset]
    VirtualTable "1" -- "*" VirtualMethod : virtual_functions
    VirtualMethod -- "all_virtual_functions" : registered in
    VirtualTable -- "all_virtual_tables" : registered in
    
    class Class {
        +name: string
        +ordinal: int
        +vtables: dict
        +modified: bool
        +create_class(ordinal)
        +update_local_type()
    }
    
    class VirtualTable {
        +ordinal: int
        +tinfo: tinfo_t
        +class_: list
        +virtual_functions: list
        +name: string
        +create(tinfo, class_)
        +update_local_type()
    }
    
    class VirtualMethod {
        +tinfo: tinfo_t
        +name: string
        +parents: list
        +ra_addresses: list
        +create(tinfo, name, parent)
        +open_function()
        +commit()
    }
```

Sources: [HexRaysPyTools/core/classes.py:13-162](), [HexRaysPyTools/core/classes.py:164-277](), [HexRaysPyTools/core/classes.py:282-398]()

### VirtualMethod

The `VirtualMethod` class represents a single virtual function within a vtable:
- Stores function type information (`tinfo`), name, and addresses
- Tracks its parent vtables
- Manages function name and signature modifications
- Provides navigation to function implementations

Global registry:
```python
all_virtual_functions = {}  # name -> VirtualMethod
```

Key methods:
- `create(tinfo, name, parent)`: Creates or retrieves a VirtualMethod instance
- `open_function()`: Navigates to the function implementation
- `commit()`: Applies changes to the IDA database

Sources: [HexRaysPyTools/core/classes.py:13-162]()

### VirtualTable

The `VirtualTable` class represents a complete vtable structure:
- Contains a list of `VirtualMethod` objects
- References the IDA type system via an ordinal
- Tracks its parent class(es)
- Manages type updates

Global registry:
```python
all_virtual_tables = {}  # ordinal -> VirtualTable
```

Key methods:
- `create(tinfo, class_)`: Creates or retrieves a VirtualTable instance
- `update_local_type()`: Updates the vtable structure in IDA's type system
- `set_first_argument_type(class_name)`: Sets the 'this' pointer type for all functions

Sources: [HexRaysPyTools/core/classes.py:164-277]()

### Class

The `Class` class represents a C++ class with virtual tables:
- Maintains a dictionary of vtables keyed by offset
- Interacts with IDA's type system
- Manages class name and structure modifications

Key methods:
- `create_class(ordinal)`: Static factory method to create a Class from an IDA type
- `update_local_type()`: Updates the class structure in IDA's type system
- `set_first_argument_type(class_name)`: Sets the 'this' pointer type for the primary vtable

Sources: [HexRaysPyTools/core/classes.py:282-398]()

## Virtual Table Detection Process

```mermaid
flowchart TD
    A["Class.create_class(ordinal)"] --> B["Get tinfo for ordinal"]
    B --> C{"Is structure?"}
    C -- "Yes" --> D["Examine fields"]
    C -- "No" --> Z["Return None"]
    D --> E["For each field"]
    E --> F{"Is pointer?"}
    F -- "Yes" --> G["Get pointed object"]
    F -- "No" --> E
    G --> H{"Is structure?"}
    H -- "Yes" --> I["Get details"]
    H -- "No" --> E
    I --> J{"All members are function pointers?"}
    J -- "Yes" --> K["Record as vtable at offset"]
    J -- "No" --> E
    K --> L{"Any vtables found?"}
    L -- "Yes" --> M["Create Class object"]
    L -- "No" --> Z
    M --> N["Create VirtualTable objects"]
    N --> O["Return class"]
```

Sources: [HexRaysPyTools/core/classes.py:292-315]()

The vtable detection process:

1. The `create_class` method examines a numbered type from IDA's database
2. If the type is a structure, it examines each field:
   - If a field is a pointer to another structure
   - If that structure contains only function pointers
   - Then it's considered a vtable
3. If vtables are found, a `Class` object is created
4. For each vtable, a `VirtualTable` object is created
5. For each function in the vtable, a `VirtualMethod` object is created

Detection criteria for vtables:
- Must be a pointer to a structure
- The pointed structure must contain only function pointers

## User Interaction with Virtual Tables

```mermaid
sequenceDiagram
    participant User
    participant TreeModel as "TreeModel (classes.py)"
    participant Class as "Class"
    participant VTable as "VirtualTable"
    participant VMethod as "VirtualMethod"
    
    User->>TreeModel: "Open Class Viewer"
    TreeModel->>TreeModel: "setupModelData()"
    TreeModel->>Class: "create_class() for each ordinal"
    Class->>VTable: "create() for each vtable"
    VTable->>VMethod: "create() for each function"
    TreeModel->>User: "Display class hierarchy"
    
    User->>TreeModel: "Edit function name"
    TreeModel->>VMethod: "setData()"
    VMethod->>VMethod: "name_modified = True"
    
    User->>TreeModel: "Double-click function"
    TreeModel->>VMethod: "open_function()"
    VMethod->>User: "Display function in IDA"
    
    User->>TreeModel: "Commit changes"
    TreeModel->>Class: "update_local_type()"
    Class->>VTable: "update_local_type()"
    VTable->>VMethod: "commit()"
```

Sources: [HexRaysPyTools/core/classes.py:435-587]()

The Class Viewer provides the primary interface for working with virtual tables:

1. When opened, it scans all types in the IDA database to find classes with vtables
2. Users can:
   - View the class hierarchy with vtables and functions
   - Edit class names, vtable names, and function names/signatures
   - Navigate to function implementations by double-clicking
   - Commit changes to update the IDA database

## Data Model and UI Integration

The Class Viewer uses a tree model to represent the hierarchy:

```
Root
├── Class 1
│   ├── VirtualTable at offset 0
│   │   ├── VirtualMethod 1
│   │   ├── VirtualMethod 2
│   │   └── ...
│   └── VirtualTable at offset X
│       └── ...
└── Class 2
    └── ...
```

Classes are represented by the `TreeModel` and `TreeItem` classes, which integrate with Qt's Model/View framework:

| Class Component | UI Representation |
|-----------------|-------------------|
| Class           | Top-level item    |
| VirtualTable    | Second-level item |
| VirtualMethod   | Third-level item  |

Each item displays:
- Name of the class/vtable/method
- Function signature (for methods)
- Address (for methods)

Sources: [HexRaysPyTools/core/classes.py:401-545]()

## Feature: Setting 'this' Pointer Type

One important feature is the ability to set the 'this' pointer type for all methods in a vtable:

```mermaid
flowchart TD
    A["User selects function(s)"] --> B["set_first_argument_type(indexes)"]
    B --> C{"Class name known?"}
    C -- "Yes" --> D["Use known class name"]
    C -- "No" --> E["Show class chooser dialog"]
    E --> F["User selects class"]
    F --> D
    D --> G["For each selected item"]
    G --> H["item.set_first_argument_type(class_name)"]
    H --> I["VirtualMethod.set_first_argument_type"]
    I --> J["Create class_tinfo"]
    J --> K["Set first argument type to class_tinfo*"]
    K --> L["Mark tinfo as modified"]
```

Sources: [HexRaysPyTools/core/classes.py:108-126](), [HexRaysPyTools/core/classes.py:548-559]()

This feature:
1. Takes a selected method or methods
2. Either uses the known class name or asks the user to select one
3. Creates a pointer to the class type
4. Sets the first argument ('this') of each method to this pointer type
5. Marks the type information as modified so it can be committed

## Global State Management

The system maintains global state through two dictionaries:

```python
all_virtual_functions = {}  # name -> VirtualMethod
all_virtual_tables = {}     # ordinal -> VirtualTable
```

These ensure that there's only one instance of each virtual table or method in memory, even if they're referenced by multiple classes or tables.

When the Class Viewer is refreshed, these dictionaries are cleared and rebuilt:

```python
def setupModelData(self, root):
    idaapi.show_wait_box("Looking for classes...")
    
    all_virtual_functions.clear()
    all_virtual_tables.clear()
    
    classes = []
    for ordinal in range(1, idaapi.get_ordinal_qty(idaapi.cvar.idati)):
        result = Class.create_class(ordinal)
        if result:
            classes.append(result)
    
    # Build tree items...
    
    idaapi.hide_wait_box()
```

Sources: [HexRaysPyTools/core/classes.py:446-466]()

## Summary

The Virtual Tables system in HexRaysPyTools provides a comprehensive framework for:

1. Detecting virtual tables in binaries
2. Representing the relationships between classes, vtables, and methods
3. Providing a user interface for viewing and editing these structures
4. Updating the IDA database with changes made by users

This system is a crucial component of the overall Class Reconstruction feature of HexRaysPyTools, allowing analysts to better understand and work with C++ code in binaries.

---

# Page: Class Viewer

# Class Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/classes.py](HexRaysPyTools/core/classes.py)
- [HexRaysPyTools/forms.py](HexRaysPyTools/forms.py)
- [HexRaysPyTools/settings.py](HexRaysPyTools/settings.py)
- [readme.md](readme.md)

</details>



## Purpose and Overview

The Class Viewer is a specialized interface in HexRaysPyTools for managing C++ class reconstructions within IDA Pro. It provides a hierarchical view of classes, their virtual tables, and virtual functions discovered during the analysis process. The Class Viewer allows users to examine, edit, and commit changes to class structures, virtual function signatures, and names.

For general information about class reconstruction as a whole process, see [Class Reconstruction](#4).

Sources: [readme.md:220-227]()

## Interface and Components

The Class Viewer is accessible through the IDA Pro menu at **View > Open Subview > Classes**. When opened, it presents a tree-structured view of all discovered C++ classes.

```mermaid
graph TD
    subgraph "Class Viewer"
        A["Tree View Component"] --> B["Class Node"]
        B --> C["Virtual Table Node"]
        C --> D["Virtual Function Node"]
        E["Filter Control"] --> A
        F["Context Menu"] --> A
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [forms.py:149-171](), [readme.md:220-227]()

### UI Layout

The Class Viewer interface consists of two main components:

1. **Tree View** - Displays the hierarchy of:
   - Classes (bold font)
   - Virtual tables (regular font)
   - Virtual functions (regular font)

2. **Filter Control** - A text input field at the bottom that allows filtering the tree view

When classes or functions are modified, they appear in *italic* font to indicate pending changes.

Sources: [forms.py:173-222](), [core/classes.py:365-368]()

```mermaid
classDiagram
    class ClassViewer {
        +class_tree: QTreeView
        +line_edit_filter: QLineEdit
        +proxy_model: ProxyModel
        +class_model: TreeModel
        +menu: QMenu
        +init_ui()
        +show_menu()
    }
    
    class ProxyModel {
        +filter_by_function: bool
        +set_regexp_filter(regexp)
        +filterAcceptsRow(row, parent)
    }
    
    class TreeModel {
        +rootItem: TreeItem
        +refreshed: pyqtSignal
        +setupModelData(root)
        +refresh()
        +rollback()
        +commit()
        +set_first_argument_type(indexes)
    }
    
    ClassViewer --> ProxyModel : uses
    ClassViewer --> TreeModel : uses
    ProxyModel --> TreeModel : filters
```

Sources: [forms.py:150-166](), [core/classes.py:435-442](), [core/classes.py:589-613]()

## Data Model

The Class Viewer is built on three main data structures that represent the C++ class hierarchy:

```mermaid
classDiagram
    class Class {
        +name: string
        +ordinal: int
        +vtables: dict
        +modified: bool
        +update_from_local_types()
        +update_local_type()
        +set_first_argument_type()
    }
    
    class VirtualTable {
        +ordinal: int
        +tinfo: tinfo_t
        +name: string
        +virtual_functions: list
        +modified: bool
        +update()
        +update_local_type()
        +set_first_argument_type()
    }
    
    class VirtualMethod {
        +tinfo: tinfo_t
        +name: string
        +parents: list
        +ra_addresses: list
        +name_modified: bool
        +tinfo_modified: bool
        +update()
        +open_function()
        +commit()
    }
    
    Class "1" --> "*" VirtualTable : contains
    VirtualTable "1" --> "*" VirtualMethod : contains
    VirtualMethod "*" --> "*" VirtualTable : references
```

Sources: [core/classes.py:13-162](), [core/classes.py:164-279](), [core/classes.py:282-398]()

### Class

A `Class` object represents a C++ class with the following key attributes:

- **name**: The name of the class
- **ordinal**: The numeric identifier in IDA's local types
- **vtables**: A dictionary of virtual tables with offset as keys

Each class can have multiple virtual tables, typically at different offsets within the class structure.

Sources: [core/classes.py:282-398]()

### Virtual Table

A `VirtualTable` represents a table of virtual functions, with these key attributes:

- **ordinal**: The numeric identifier in IDA's local types
- **tinfo**: Type information of the virtual table
- **name**: The name of the virtual table (usually matches its type name)
- **virtual_functions**: List of `VirtualMethod` objects in this table

Sources: [core/classes.py:164-279]()

### Virtual Method

A `VirtualMethod` represents a virtual function in a class with these key attributes:

- **tinfo**: Type information (function signature)
- **name**: The function name
- **parents**: List of `VirtualTable` objects that contain this method
- **ra_addresses**: List of addresses where this function is referenced

Sources: [core/classes.py:13-162]()

## User Interactions

The Class Viewer supports several key interactions:

### Filtering Classes and Methods

Users can filter the displayed classes using the filter input at the bottom of the viewer:

- Regular filter: Shows only classes matching the text
- Function filter: Prefix with "!" to show classes containing functions matching the text

For example, typing "Controller" would show only classes with "Controller" in their name, while typing "!Initialize" would show classes that have methods containing "Initialize".

Sources: [forms.py:183-188](), [core/classes.py:589-613](), [readme.md:237-238]()

### Context Menu Actions

Right-clicking in the Class Viewer shows a context menu with the following actions:

1. **Expand All / Collapse All**: Control tree view expansion
2. **Refresh**: Clear all and rescan local types for information
3. **Rollback**: Undo pending changes
4. **Commit**: Apply all changes to the IDA database
5. **Set First Argument Type**: Set the type of the first argument (typically "this") of selected virtual methods

Sources: [forms.py:198-216](), [forms.py:235-244](), [readme.md:230-236]()

```mermaid
flowchart TD
    A["User Action"] --> B{"Action Type"}
    B -->|"Edit Name/Type"| C["Item modified\n(Becomes italic)"]
    B -->|"Double-click function"| D["Navigate to\nfunction code"]
    B -->|"Refresh"| E["Rescan IDA Types"]
    B -->|"Commit"| F["Update IDA Database"]
    B -->|"Rollback"| G["Revert Changes"]
    B -->|"Set First Argument"| H["Update Function\nSignatures"]
    
    C --> I{"Commit?"}
    I -->|"Yes"| F
    I -->|"No"| J["Changes stay\npending"]
```

Sources: [core/classes.py:146-156](), [core/classes.py:583-586](), [core/classes.py:572-576]()

### Editing Class and Function Data

The Class Viewer allows editing:

1. **Class Names**: By double-clicking on a class name
2. **Virtual Table Names**: By double-clicking on a virtual table name  
3. **Function Names**: By double-clicking on a function name
4. **Function Signatures**: By double-clicking on a function declaration

All changes are marked in *italic* font until committed.

Sources: [core/classes.py:42-77](), [readme.md:229]()

### Navigating to Functions

Double-clicking on a virtual function entry navigates to that function in the disassembly or decompiler view. If a function has multiple addresses (same name in multiple places), a chooser dialog appears to select the specific instance.

Sources: [core/classes.py:130-144](), [forms.py:222-224]()

## Implementation Details

### Tree Model

The Class Viewer uses a custom tree model (`TreeModel` in [core/classes.py:435-587]()) which populates the tree with classes found in IDA's local types. The model scans the IDA database for structures that contain virtual table pointers and builds the class hierarchy.

The model utilizes helper classes:
- `TreeItem`: Provides the tree structure for the model
- `ProxyModel`: Handles filtering of the tree items

Sources: [core/classes.py:401-433](), [core/classes.py:589-613]()

### Data Collection Process

When the Class Viewer is initialized or refreshed, it performs the following steps:

1. Scans all numbered types in IDA's database
2. For each type, checks if it's a structure that might be a class
3. For each potential class, looks for fields that are pointers to structures containing function pointers
4. If such fields are found, considers them as virtual tables
5. Creates the hierarchy of Class → Virtual Table → Virtual Method objects
6. Populates the tree view with this hierarchy

Sources: [core/classes.py:444-466]()

### Tracking Changes

The Class Viewer tracks modifications through Boolean flags:

- `modified` in `Class` and `VirtualTable` classes
- `name_modified` and `tinfo_modified` in `VirtualMethod` class

When users edit names or signatures, these flags are set, and the UI updates to show items in italic font.

Sources: [core/classes.py:44-45](), [core/classes.py:189-204](), [core/classes.py:332-341]()

## Common Workflows

### Renaming Virtual Functions

1. Locate the function in the Class Viewer tree
2. Double-click on the function name
3. Enter the new name
4. Right-click and select "Commit" to apply changes

### Setting Appropriate First Argument Types

For virtual methods, it's important to set the correct "this" pointer type:

1. Select one or more methods in the tree
2. Right-click and select "Set First Argument Type"
3. Choose the appropriate class type from the list
4. Commit changes

This ensures proper type propagation when the function is decompiled.

Sources: [core/classes.py:108-126](), [core/classes.py:205-207](), [readme.md:233-235]()

### Filtering for Specific Functionality

To find classes implementing specific functionality:

1. Type "!" followed by a method name pattern in the filter box
2. The tree will show only classes containing methods matching the pattern

This is useful when looking for implementations of interfaces or specific behaviors.

Sources: [core/classes.py:347-351](), [core/classes.py:596-611](), [readme.md:237-238]()

## Integration with IDA Pro

The Class Viewer integrates with IDA Pro's type system and decompiler:

1. It reads class definitions from IDA's local types
2. When changes are committed, it updates:
   - Function names in the IDA database
   - Function signatures in the decompiler
   - Structure definitions in local types

This integration ensures that class information is consistent throughout the IDA analysis.

Sources: [core/classes.py:146-156](), [core/classes.py:332-341](), [core/classes.py:583-586]()

## Configuration

The Class Viewer doesn't have specific configuration settings, but it's affected by general HexRaysPyTools settings in the configuration file ([settings.py:11-21]()):

- `DEBUG_MESSAGE_LEVEL`: Controls logging verbosity
- `STORE_XREFS`: Whether to store cross-references information

Sources: [settings.py:11-21]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/forms.py](HexRaysPyTools/forms.py)
- [HexRaysPyTools/settings.py](HexRaysPyTools/settings.py)
- [readme.md](readme.md)

</details>



This document covers the user interface components of HexRaysPyTools. It provides detailed information about the main interface elements available in the plugin, including the Structure Builder, Class Viewer, and Structure Graph Viewer. For information about the underlying architecture, see [Architecture](#2).

## Overview

HexRaysPyTools enhances IDA Pro's interface with several specialized UI components that facilitate structure reconstruction, class analysis, and visualization tasks. The plugin integrates with IDA Pro's interface by adding new views, context menu items, and shortcut keys.

```mermaid
graph TD
    subgraph "IDA Pro Interface"
        A["IDA Main Interface"]
        B["Hex-Rays Decompiler Window"]
    end
    
    subgraph "HexRaysPyTools UI Components"
        C["Structure Builder"]
        D["Class Viewer"]
        E["Structure Graph Viewer"]
        F["Context Menu Extensions"]
    end
    
    A --> F
    B --> F
    F --> C
    F --> D
    F --> E
```

Sources: [readme.md:54-106](), [forms.py:21-108](), [forms.py:114-147](), [forms.py:149-245]()

## Main Components

### Structure Builder

The Structure Builder is the primary interface for reconstructing structures from decompiled code. It displays a table of structure members with their offsets, names, and types, allowing users to edit and manipulate the structure being built.

To access the Structure Builder:
- Press Alt+F8
- Or select View → Open Subview → Structure Builder

```mermaid
classDiagram
    class StructureBuilder {
        +OnCreate(form)
        +init_ui()
        +OnClose(form)
        +Show(caption, options)
    }
    
    class QPushButton {
        +clicked.connect(function)
    }
    
    class QTableView {
        +setModel(model)
        +activated.connect(function)
    }
    
    class StructureModel {
        +finalize()
        +disable_rows(indexes)
        +enable_rows(indexes)
        +set_origin(indexes)
        +make_array(indexes)
        +pack_substructure(indexes)
        +unpack_substructure(indexes)
        +remove_items(indexes)
        +resolve_types()
        +clear()
        +recognize_shape(indexes)
        +activated(index)
    }
    
    StructureBuilder -- QTableView : contains
    StructureBuilder -- QPushButton : contains
    QTableView -- StructureModel : displays
    QPushButton -- StructureModel : triggers actions on
```

Sources: [forms.py:21-108](), [readme.md:55-104]()

#### Structure Builder Interface

The Structure Builder interface consists of:

1. **Structure Members Table** - Displays structure fields with:
   - Offset - Position within the structure
   - Name - Field name
   - Type - Field data type
   - Enabled status - Active fields are shown normally, disabled fields are grayed out

2. **Action Buttons**:

| Button | Shortcut | Function |
|--------|----------|----------|
| Finalize | F | Creates the final structure and applies it to scanned variables |
| Disable | D | Disables selected rows (useful for conflict resolution) |
| Enable | E | Enables previously disabled rows |
| Origin | O | Sets the base offset for new fields |
| Array | A | Converts selected fields into an array |
| Pack | P | Creates a substructure from selected fields |
| Unpack | U | Expands a substructure into individual fields |
| Remove | R | Removes selected items from the builder |
| Resolve | - | Automatically resolves type conflicts |
| Recognize Shape | - | Finds structures with similar shapes |
| Clear | - | Removes all items from the builder |

Sources: [forms.py:42-52](), [forms.py:73-92](), [forms.py:93-104](), [readme.md:78-97]()

### Class Viewer

The Class Viewer displays and manages C++ classes reconstructed from the binary. It shows classes with their virtual function tables in a hierarchical tree view.

To access the Class Viewer:
- Select View → Open Subview → Classes

```mermaid
classDiagram
    class ClassViewer {
        +OnCreate(form)
        +init_ui()
        +OnClose(form)
        +Show(caption, options)
        +show_menu(point)
    }
    
    class QTreeView {
        +setModel(model)
        +activated.connect(function)
        +customContextMenuRequested.connect(function)
    }
    
    class QLineEdit {
        +textChanged.connect(function)
    }
    
    class ProxyModel {
        +setSourceModel(model)
        +set_regexp_filter(text)
        +mapToSource(index)
    }
    
    class ClassModel {
        +open_function(index)
        +set_first_argument_type(indexes)
        +rollback()
        +refresh()
        +commit()
    }
    
    ClassViewer -- QTreeView : contains
    ClassViewer -- QLineEdit : contains
    QTreeView -- ProxyModel : displays
    ProxyModel -- ClassModel : filters
    QLineEdit -- ProxyModel : updates filter
```

Sources: [forms.py:149-245](), [readme.md:220-238]()

#### Class Viewer Interface

The Class Viewer interface consists of:

1. **Class Tree** - A hierarchical view showing:
   - Classes with their names and properties
   - Virtual function tables (shown in bold)
   - Virtual functions with signatures

2. **Filter Bar** - Allows filtering classes by name or function presence
   - Normal text filters by class name
   - Text prefixed with "!" filters by function name

3. **Context Menu Options**:

| Option | Function |
|--------|----------|
| Expand All / Collapse All | Expands or collapses the tree view |
| Refresh | Clears and rescans local types |
| Rollback | Undoes changes |
| Commit | Applies changes to the database |
| Set First Argument Type | Sets the type of the first argument for selected functions |

Sources: [forms.py:174-226](), [readme.md:228-237](), [forms.py:156-162](), [forms.py:210-215]()

### Structure Graph Viewer

The Structure Graph Viewer visualizes relationships between structures, showing how they reference each other. 

To access the Structure Graph Viewer:
1. Open Local Types window in IDA
2. Select one or more structures
3. Right-click and select "Show Graph" (or press "G")

```mermaid
classDiagram
    class StructureGraphViewer {
        +OnRefresh()
        +OnGetText(node_id)
        +OnHint(node_id)
        +OnDblClick(node_id)
        +change_selected(ordinals)
    }
    
    class StructureGraph {
        +get_nodes()
        +get_edges()
        +local_types
        +change_selected(ordinals)
    }
    
    StructureGraphViewer -- StructureGraph : uses
```

Sources: [forms.py:114-147](), [readme.md:239-256]()

#### Structure Graph Display

The Structure Graph shows:
- Nodes representing structures, enums, and unions
- Edges showing relationships between structures
- Type information via tooltips when hovering over nodes

Node representation:
- Regular nodes - structures
- Dark green nodes - unions
- Light green nodes - enums

Double-clicking on a node recalculates the graph with that node as the focus.

Sources: [forms.py:130-146](), [readme.md:242-246](), [readme.md:251-254]()

## Context Menu Extensions

HexRaysPyTools adds numerous context menu items to the IDA Pro interface, providing quick access to the plugin's functionality. These menu items appear when right-clicking in the Pseudocode (decompiler) window.

```mermaid
graph TD
    A["Right-click in Pseudocode Window"]
    
    subgraph "Variable Context Menu"
        B1["Scan Variable"]
        B2["Deep Scan Variable"]
        B3["Recognize Shape"]
        B4["Rename"]
        B5["Name Propagation (P)"]
    end
    
    subgraph "Function Context Menu"
        C1["Deep Scan Returned Value"]
        C2["Remove Return"]
    end
    
    subgraph "Structure Field Context Menu"
        D1["Field Xrefs (Ctrl+X)"]
        D2["Select Containing Structure"]
    end
    
    subgraph "Number Context Menu"
        E1["Structures with this size (W)"]
    end
    
    subgraph "If Statement Context Menu"
        F1["Swap then/else branches"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    A --> C1
    A --> C2
    A --> D1
    A --> D2
    A --> E1
    A --> F1
```

Sources: [readme.md:7-14](), [readme.md:57-61](), [readme.md:100-110](), [readme.md:112-115](), [readme.md:158-162](), [readme.md:191-192]()

### Context Menu Actions

The context menu provides the following key actions:

| Context | Action | Function | Shortcut |
|---------|--------|----------|----------|
| Variable | Scan Variable | Collects structure information within the current function | - |
| Variable | Deep Scan Variable | Recursively scans through function calls | - |
| Variable | Recognize Shape | Matches the variable to existing structures | - |
| Variable | Name Propagation | Propagates variable names to related variables | P |
| Function | Deep Scan Returned Value | Analyzes places where function result is used | - |
| Structure Field | Field Xrefs | Shows cross-references to structure fields | Ctrl+X |
| Number | Structures with this size | Finds structures matching a specific size | W |
| If Statement | Swap then/else | Swaps branches of if statement | - |

Sources: [readme.md:58-61](), [readme.md:100-101](), [readme.md:112-114](), [readme.md:186-188](), [readme.md:191-192]()

## User Interface Configuration

The plugin's UI behavior can be configured through the settings file located at `IDADIR\cfg\HexRaysPyTools.cfg`. Several settings affect how the UI behaves:

```mermaid
graph LR
    A["HexRaysPyTools.cfg"]
    A --> B["debug_message_level"]
    A --> C["propagate_through_all_names"]
    A --> D["store_xrefs"]
    A --> E["scan_any_type"]
```

Sources: [settings.py:1-60](), [readme.md:28-36]()

### Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| debug_message_level | Controls verbosity of debug messages | 10 |
| propagate_through_all_names | When true, name propagation affects all variables, not just default names | False |
| store_xrefs | Enables storing cross-references to structure fields in the database | True |
| scan_any_type | When true, allows scanning of any variable type (not just basic types) | False |

Sources: [settings.py:13-21](), [readme.md:33-36]()

## Workflow Integration

The UI components work together to provide a seamless workflow for structure reconstruction and code analysis. The typical workflows integrate these components:

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as "Decompiler Window"
    participant StructBld as "Structure Builder"
    participant ClassView as "Class Viewer"
    participant Graph as "Structure Graph"
    
    User->>Decompiler: Right-click on variable
    Decompiler->>User: Show context menu
    User->>Decompiler: Select "Scan Variable"
    Decompiler->>StructBld: Send scan results
    User->>StructBld: Edit structure
    User->>StructBld: Click "Finalize"
    StructBld->>Decompiler: Apply structure type
    
    User->>StructBld: Click "Recognize Shape"
    StructBld->>User: Show matching structures
    
    User->>Decompiler: Right-click on vtable
    User->>ClassView: Open Class Viewer
    User->>ClassView: Edit class information
    User->>ClassView: Click "Commit"
    ClassView->>Decompiler: Update class definitions
    
    User->>Graph: Open Structure Graph
    User->>Graph: Navigate related structures
```

Sources: [readme.md:46-53](), [readme.md:220-237](), [readme.md:239-256]()

---

# Page: Structure Builder

# Structure Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/new_field_creation.py](HexRaysPyTools/callbacks/new_field_creation.py)
- [HexRaysPyTools/core/temporary_structure.py](HexRaysPyTools/core/temporary_structure.py)
- [HexRaysPyTools/forms.py](HexRaysPyTools/forms.py)
- [HexRaysPyTools/settings.py](HexRaysPyTools/settings.py)
- [readme.md](readme.md)

</details>



The Structure Builder is a core feature of HexRaysPyTools that enables interactive creation and manipulation of data structures during reverse engineering. It serves as the primary interface for reconstructing C/C++ structures from decompiled code by gathering, displaying, and organizing information about memory accesses.

For information about class reconstruction specifically, see the [Class Viewer](#4.2) page. For details about the underlying temporary structure system that powers the builder, see [Temporary Structure System](#3.1).

## Overview

The Structure Builder provides a visual interface that collects and organizes information about structure fields discovered during variable scanning operations. It allows reverse engineers to:

1. View all collected structure field information in one place
2. Resolve field collisions
3. Edit field types and names
4. Create arrays and substructures
5. Finalize structures for use in IDA

```mermaid
flowchart TD
    A["User Actions"] --> B["Variable Scanner"]
    B --> C["Temporary Structure Model"]
    C --> D["Structure Builder UI"]
    D --> E["Finalized Structure"]
    E --> F["IDA Local Types"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F component
```

Sources: [readme.md:46-55](). [HexRaysPyTools/core/temporary_structure.py:441-456]().

## User Interface

The Structure Builder UI displays a table with three columns:
- **Offset**: The offset of the field within the structure
- **Type**: The detected type of the field
- **Name**: The name of the field (editable)

Below the table are several action buttons that provide structure manipulation functionality:

```mermaid
graph TD
    subgraph "Structure Builder Interface"
        Table["Structure Table View"] --> Controls
        
        subgraph Controls
            B1["Finalize Button"] --- B2["Enable Button"]
            B2 --- B3["Disable Button"]
            B3 --- B4["Origin Button"]
            B4 --- B5["Resolve Button"]
            B5 --- B6["Recognize Shape Button"]
            
            C1["Array Button"] --- C2["Pack Button"]
            C2 --- C3["Unpack Button"] 
            C3 --- C4["Remove Button"]
            C4 --- C5["Clear Button"]
        end
    end
    
    Table --> |"Double-click on offset"| XrefWindow["Field Cross-References Window"]
    Table --> |"Double-click on virtual table"| VTableWindow["Virtual Functions Window"]
    
    B1 --> |"Creates structure in IDA"| FinalizeAction
    B2B3 --> |"Handles field collisions"| CollisionResolution
    B6 --> |"Matches with existing types"| TypeRecognition
```

Sources: [HexRaysPyTools/forms.py:21-106](). [readme.md:55-96]().

## Key Components

### TemporaryStructureModel

The Structure Builder's core is the `TemporaryStructureModel` class, which manages structure member information and provides data to the UI.

```mermaid
classDiagram
    class TemporaryStructureModel {
        +items: List~AbstractMember~
        +main_offset: int
        +add_row(member)
        +pack()
        +finalize()
        +disable_rows(indices)
        +enable_rows(indices)
        +set_origin(indices)
        +make_array(indices)
        +pack_substructure(indices)
        +unpack_substructure(indices)
        +resolve_types()
    }
    
    class AbstractMember {
        +offset: int
        +origin: int
        +enabled: bool
        +is_array: bool
        +scanned_variables: Set
        +tinfo: tinfo_t
    }
    
    class Member {
        +name: string
        +type_name: string
        +size: int
    }
    
    class VirtualTable {
        +address: int
        +virtual_functions: List
        +vtable_name: string
    }
    
    AbstractMember <|-- Member
    AbstractMember <|-- VirtualTable
    TemporaryStructureModel o-- AbstractMember
```

Sources: [HexRaysPyTools/core/temporary_structure.py:39-117](). [HexRaysPyTools/core/temporary_structure.py:441-446]().

### Member Types

The Structure Builder handles different types of structure members:

1. **Regular Members**: Basic data fields with a type and offset
2. **Virtual Tables**: Special members that represent C++ virtual function tables
3. **Void Members**: Used for padding and special cases

Each member maintains a list of "scanned variables" - references to where this field was accessed in the code, which can be used for cross-references.

Sources: [HexRaysPyTools/core/temporary_structure.py:388-420](). [HexRaysPyTools/core/temporary_structure.py:182-386]().

## Features and Operations

### Opening the Structure Builder

The Structure Builder can be opened in two ways:
1. Using the Alt+F8 hotkey
2. From the View menu -> Open Subview -> Structure Builder

Once opened, it displays an empty table until structure information is gathered.

Sources: [readme.md:55-57]().

### Scanning Variables

To populate the Structure Builder with data:

1. Right-click on a variable in the pseudocode view
2. Select "Scan Variable" to analyze field usage within the current function
3. For more thorough analysis, use "Deep Scan Variable" to analyze all functions where the structure pointer is passed as an argument

The scanner will detect memory accesses and add them to the Structure Builder's model.

Sources: [readme.md:58-61]().

### Virtual Table Handling

Virtual tables are displayed with **bold** font in the Structure Builder. When detected:

1. Double-click on a virtual table entry to see all virtual functions
2. In the virtual functions window, you can navigate to each function
3. Visited functions are marked with checkmarks

The virtual table information is used when finalizing structures to create proper C++ class representations.

```mermaid
sequenceDiagram
    actor User
    participant SB as "Structure Builder"
    participant VT as "VirtualTable Class"
    participant VTW as "Virtual Table Window"
    participant IDA as "IDA View"
    
    User->>SB: Double-click on virtual table
    SB->>VT: activate()
    VT->>VTW: show_virtual_functions()
    VTW-->>User: Display list of virtual functions
    User->>VTW: Select function
    VTW->>IDA: show_location()
    Note over VTW,IDA: Function opens in IDA view
```

Sources: [HexRaysPyTools/core/temporary_structure.py:182-386](). [readme.md:67-69]().

### Cross-References

Double-clicking on a field's offset in the Structure Builder opens a window showing all locations where this field was accessed. This helps understand how the structure is used throughout the code.

Sources: [HexRaysPyTools/core/temporary_structure.py:810-822](). [readme.md:72-74]().

### Collision Resolution

When field accesses overlap, the Structure Builder highlights them in yellow to indicate a collision. To resolve these:

1. Select conflicting fields
2. Use the "Disable" button to disable less relevant fields
3. Alternatively, use the "Resolve Conflicts" button for automatic resolution based on type priority

The plugin assigns higher priority to more specific types (e.g., `SOCKET` > `_DWORD`).

Sources: [HexRaysPyTools/core/temporary_structure.py:747-772](). [readme.md:97-98]().

### Creating Arrays

To define arrays in the structure:

1. Select a field you believe is part of an array
2. Click the "Array" button or use the "A" hotkey
3. The Structure Builder automatically calculates the array size based on the next field's offset

Sources: [HexRaysPyTools/core/temporary_structure.py:520-531]().

### Packing Substructures

To create nested structures:

1. Select multiple fields that form a logical substructure
2. Click the "Pack" button or use the "P" hotkey
3. The selected fields will be replaced with a single field of the new structure type

Sources: [HexRaysPyTools/core/temporary_structure.py:719-729]().

### Unpacking Substructures

To expand a substructure into individual fields:

1. Select a field with a structure type
2. Click the "Unpack" button or use the "U" hotkey
3. The structure field will be replaced with its component fields

Sources: [HexRaysPyTools/core/temporary_structure.py:730-746]().

### Recognizing Structures

The Structure Builder can match detected patterns with existing structures:

1. Select fields you want to recognize
2. Click the "Recognize Shape" button
3. The plugin will search for matching structures in available type libraries
4. If a match is found, the selected fields will be replaced with the recognized structure

Sources: [HexRaysPyTools/core/temporary_structure.py:655-687](). [readme.md:117-133]().

### Finalizing Structures

When you're satisfied with the structure:

1. Click the "Finalize" button or use the "F" hotkey
2. A dialog will appear showing the C structure declaration
3. You can edit this declaration if needed
4. Confirm to create the structure in IDA's Local Types
5. All scanned variables that were used to build the structure will be automatically typed with the new structure

```mermaid
sequenceDiagram
    actor User
    participant SB as "Structure Builder"
    participant TSM as "TemporaryStructureModel"
    participant IDA as "IDA API"
    
    User->>SB: Click "Finalize"
    SB->>TSM: finalize()
    TSM->>TSM: pack()
    TSM->>IDA: Display editable structure declaration
    User->>IDA: Edit (if needed) and confirm
    IDA->>IDA: idc_set_local_type()
    IDA->>TSM: Return structure ID
    TSM->>TSM: Apply type to scanned variables
    TSM->>SB: clear()
```

Sources: [HexRaysPyTools/core/temporary_structure.py:536-589](). [readme.md:79-94]().

## Integration with Other Components

The Structure Builder integrates with other HexRaysPyTools components:

1. **Variable Scanner**: Provides the data that populates the Structure Builder
2. **XrefStorage**: Maintains cross-references to structure fields
3. **Class Reconstruction**: Uses virtual table information to build classes
4. **Type Libraries**: When recognizing structures

```mermaid
graph TD
    VarScanner["Variable Scanner"] --> |"Sends field data"| StructBuilder["Structure Builder"]
    XrefStorage["XRef Storage"] --> |"Provides field references"| StructBuilder
    StructBuilder --> |"Creates structures"| LocalTypes["IDA Local Types"]
    StructBuilder --> |"Provides VTable data"| ClassRecon["Class Reconstruction"]
    TypeLibs["Type Libraries"] --> |"Used for structure recognition"| StructBuilder
```

Sources: [readme.md:100-101](). [HexRaysPyTools/core/temporary_structure.py:305-308]().

## Keyboard Shortcuts

The Structure Builder provides several keyboard shortcuts for efficient operation:

| Shortcut | Action |
|----------|--------|
| F | Finalize structure |
| D | Disable selected fields |
| E | Enable selected fields |
| O | Set origin offset |
| A | Make array of selected field |
| P | Pack selected fields into substructure |
| U | Unpack selected structure field |
| R | Remove selected fields |

Sources: [HexRaysPyTools/forms.py:54-61]().

## Implementation Details

### UI Implementation

The Structure Builder's UI is implemented using Qt via PyQt5. The main components are:

1. `StructureBuilder` class (forms.py) - Creates the form and sets up UI elements
2. `QTableView` - Displays the structure information
3. Action buttons - Connected to methods in the `TemporaryStructureModel`

Sources: [HexRaysPyTools/forms.py:21-106]().

### Data Model Implementation

The data model uses Qt's Model/View architecture:

1. `TemporaryStructureModel` inherits from `QtCore.QAbstractTableModel`
2. It overrides methods like `data()`, `rowCount()`, `columnCount()`, etc.
3. It maintains an ordered list of structure members
4. The UI responds to model changes through signals/slots

Sources: [HexRaysPyTools/core/temporary_structure.py:441-517]().

### Field Creation Process

When new fields are detected:

1. `Member` or `VirtualTable` objects are created
2. These are added to the model using `add_row()`
3. The model maintains the items in sorted order by offset
4. The UI is updated to reflect the changes

Sources: [HexRaysPyTools/core/temporary_structure.py:620-624]().

### Virtual Function Scanning

The Structure Builder can scan virtual functions to enhance structure information:

1. Double-click on a virtual table
2. Select a function to scan
3. The plugin decompiles the function
4. It analyzes the first parameter (the `this` pointer)
5. Found structure information is added to the model

Sources: [HexRaysPyTools/core/temporary_structure.py:283-316]().

## Best Practices

### When to Use Structure Builder

- When dealing with complex data structures that are accessed across multiple functions
- When reconstructing C++ classes with virtual tables
- When standard structure analysis in IDA is insufficient

### Effective Structure Building

1. Start by scanning variables in key functions
2. Use "Deep Scan" for more thorough analysis
3. Resolve collisions carefully, prioritizing meaningful types
4. Consider creating substructures for logical groupings
5. Utilize the "Recognize Shape" feature to match existing types
6. Verify the structure before finalizing

### Handling Common Issues

- **Overlapping Fields**: Use the Disable/Enable buttons to resolve
- **Incorrect Type Detection**: Double-click on the type to edit it
- **Size Mismatches**: Verify array sizes and padding
- **Missing Fields**: Scan additional variables that might access different parts of the structure

---

# Page: Structure Graph

# Structure Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/forms.py](HexRaysPyTools/forms.py)
- [HexRaysPyTools/settings.py](HexRaysPyTools/settings.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

The Structure Graph component of HexRaysPyTools visualizes relationships between structures in IDA Pro's local types. It allows users to identify dependencies and references between structures, enhancing understanding of complex data type hierarchies. The visualization makes it easier to navigate and comprehend how different structures relate to each other within the binary being analyzed.

This document covers the Structure Graph viewer implementation, its user interface, and how it integrates with IDA Pro's type system. For information about creating and manipulating structures, see [Structure Builder](#5.1).

```mermaid
graph TD
    subgraph "Structure Graph System"
        SG["StructureGraph"]
        SGV["StructureGraphViewer"]
    end
    
    subgraph "User Interface"
        LTV["Local Types View"]
        CTX["Context Menu"]
    end
    
    subgraph "IDA API"
        IDAGT["IDA Graph API"]
        IDALT["IDA Local Types"]
    end

    LTV -- "Select structures" --> CTX
    CTX -- "Show Graph (G)" --> SG
    SG -- "analyze relationships" --> SG
    SG -- "provides data" --> SGV
    SGV -- "displays using" --> IDAGT
    SG -- "queries" --> IDALT
```

Sources: [readme.md:239-255]()

## Architecture

The Structure Graph system consists of two primary components:

1. **StructureGraph** - Core component that analyzes relationships between structures, identifying which structures reference others
2. **StructureGraphViewer** - UI component that displays the graph visualization using IDA Pro's GraphViewer

```mermaid
classDiagram
    class StructureGraph {
        -local_types: dict
        +initialize_nodes()
        +calculate_edges()
        +get_nodes()
        +get_edges()
        +change_selected(ordinals)
    }
    
    class StructureGraphViewer {
        -graph: StructureGraph
        -nodes_id: dict
        +OnRefresh()
        +OnGetText(node_id)
        +OnHint(node_id)
        +OnDblClick(node_id)
        +change_selected(ordinals)
    }
    
    class LocalType {
        +name_and_color: str
        +hint: str
    }
    
    StructureGraphViewer --> StructureGraph: uses
    StructureGraph o-- LocalType: contains
```

Sources: [HexRaysPyTools/forms.py:114-147]()

## User Interaction

The Structure Graph is accessed through IDA Pro's Local Types view. Users can select one or more structures, right-click, and choose "Show Graph" (or press the "G" hotkey) to visualize relationships.

### Usage Flow

1. Open IDA Pro's Local Types view
2. Select one or more structures of interest
3. Right-click and select "Show Graph" (or press "G")
4. The plugin analyzes the selected structures and displays the graph
5. Double-click on any node to recalculate the graph with that structure as the focal point
6. Hover over nodes to see C-like typedef information in hint messages

```mermaid
sequenceDiagram
    participant User
    participant LocalTypes as "Local Types View"
    participant StructureGraph
    participant StructureGraphViewer
    
    User->>LocalTypes: Open Local Types
    User->>LocalTypes: Select structure(s)
    User->>LocalTypes: Right-click "Show Graph" (G)
    LocalTypes->>StructureGraph: Initialize with selected structures
    StructureGraph->>StructureGraph: initialize_nodes()
    StructureGraph->>StructureGraph: calculate_edges()
    StructureGraph->>StructureGraphViewer: Create viewer with graph data
    StructureGraphViewer->>User: Display graph
    
    Note over User,StructureGraphViewer: Interaction with Graph
    
    User->>StructureGraphViewer: Double-click on node
    StructureGraphViewer->>StructureGraph: change_selected()
    StructureGraph->>StructureGraph: Recalculate graph for selected node
    StructureGraphViewer->>StructureGraphViewer: Refresh()
    StructureGraphViewer->>User: Display updated graph
    
    User->>StructureGraphViewer: Hover over node
    StructureGraphViewer->>User: Display structure typedef hint
```

Sources: [readme.md:239-255](), [HexRaysPyTools/forms.py:114-147]()

## Visual Representation

The Structure Graph uses different visual representations for different types of structures:

| Node Type | Visual Representation | Description |
|-----------|------------------------|-------------|
| Structure | Default node | A regular structure/class |
| Union | Dark green node | A union type |
| Enum | Light green node | An enumeration type |

### Edge Interpretation

Edges in the graph represent dependencies between structures. An edge from Structure A to Structure B indicates that Structure A contains a field of type Structure B (or a pointer to Structure B).

```mermaid
graph LR
    subgraph "Structure Graph Example"
        A["Person"] --> B["Address"]
        A --> C["PhoneNumber"]
        D["Company"] --> A
        D --> B
    end
```

This example shows a relationship where:
- `Person` structure contains fields of type `Address` and `PhoneNumber`
- `Company` structure contains fields of type `Person` and `Address`

Sources: [readme.md:239-255]()

## Implementation Details

The Structure Graph viewer is implemented as a class that inherits from IDA Pro's `GraphViewer` class. It provides custom implementations for the following methods:

- `OnRefresh()`: Rebuilds the graph by clearing and repopulating nodes and edges
- `OnGetText()`: Returns the name and type information for each node
- `OnHint()`: Provides C-like typedef information when hovering over nodes
- `OnDblClick()`: Handles node selection to recalculate the graph

```mermaid
sequenceDiagram
    participant StructureGraphViewer
    participant StructureGraph
    participant IDAGraphViewer as "idaapi.GraphViewer"
    
    Note over StructureGraphViewer,IDAGraphViewer: Initialization
    StructureGraphViewer->>IDAGraphViewer: Constructor(title)
    StructureGraphViewer->>StructureGraphViewer: Store graph object
    
    Note over StructureGraphViewer,IDAGraphViewer: Graph Refresh
    StructureGraphViewer->>StructureGraphViewer: OnRefresh()
    StructureGraphViewer->>StructureGraphViewer: Clear()
    StructureGraphViewer->>StructureGraph: get_nodes()
    StructureGraphViewer->>IDAGraphViewer: AddNode() for each node
    StructureGraphViewer->>StructureGraph: get_edges()
    StructureGraphViewer->>IDAGraphViewer: AddEdge() for each edge
    
    Note over StructureGraphViewer,IDAGraphViewer: Node Interaction
    StructureGraphViewer->>StructureGraphViewer: OnGetText(node_id)
    StructureGraphViewer->>StructureGraph: local_types[ordinal].name_and_color
    StructureGraphViewer->>StructureGraphViewer: OnHint(node_id)
    StructureGraphViewer->>StructureGraph: local_types[ordinal].hint
    StructureGraphViewer->>StructureGraphViewer: OnDblClick(node_id)
    StructureGraphViewer->>StructureGraphViewer: change_selected([ordinal])
    StructureGraphViewer->>StructureGraph: change_selected(ordinals)
    StructureGraphViewer->>StructureGraphViewer: Refresh()
```

Sources: [HexRaysPyTools/forms.py:114-147]()

### Key Methods of StructureGraphViewer

The `StructureGraphViewer` class implements several key methods to handle graph visualization and interaction:

1. **OnRefresh** - Rebuilds the graph when the data changes:
   ```python
   def OnRefresh(self):
       self.Clear()
       self.nodes_id.clear()
       for node in self.graph.get_nodes():
           self.nodes_id[node] = self.AddNode(node)
       for first, second in self.graph.get_edges():
           self.AddEdge(self.nodes_id[first], self.nodes_id[second])
       return True
   ```

2. **OnGetText** - Returns the display text for a node:
   ```python
   def OnGetText(self, node_id):
       return self.graph.local_types[self[node_id]].name_and_color
   ```

3. **OnHint** - Provides tooltip information when hovering over a node:
   ```python
   def OnHint(self, node_id):
       try:
           ordinal = self[node_id]
           return self.graph.local_types[ordinal].hint
       except KeyError:
           return
   ```

4. **OnDblClick** - Handles double-click events on nodes:
   ```python
   def OnDblClick(self, node_id):
       self.change_selected([self[node_id]])
   ```

Sources: [HexRaysPyTools/forms.py:114-147]()

## Use Cases

The Structure Graph is particularly useful in the following scenarios:

1. **Reverse engineering complex data structures**: Visualizing relationships helps understand how structures relate to each other

2. **Identifying inheritance hierarchies**: When reconstructing C++ classes, the graph can show inheritance relationships

3. **Finding structure dependencies**: Quickly identify which structures depend on others before making changes

4. **Exploring type definitions**: Easily navigate between related structures by double-clicking on nodes

5. **Documenting data structure relationships**: The visual representation provides a clear picture of data organization

Sources: [readme.md:239-255]()

## Integration with HexRaysPyTools

The Structure Graph integrates with other components of HexRaysPyTools:

```mermaid
graph TD
    subgraph "HexRaysPyTools Components"
        SG["Structure Graph"]
        SB["Structure Builder"]
        VS["Variable Scanner"]
        CR["Class Reconstruction"]
    end
    
    subgraph "IDA Pro Integration"
        LT["Local Types"]
        PS["Pseudocode View"]
    end
    
    SB -- "creates/modifies" --> LT
    VS -- "identifies" --> LT
    CR -- "creates/modifies" --> LT
    LT -- "provides data to" --> SG
    SG -- "visualizes" --> LT
    PS -- "uses" --> LT
```

The Structure Graph complements other features of HexRaysPyTools by providing visualization for the structures created and modified through the Structure Builder and Class Reconstruction components.

Sources: [readme.md:1-277]()

## Conclusion

The Structure Graph component is a powerful visualization tool that helps reverse engineers understand relationships between structures in a binary. By providing an interactive graph of structure dependencies, it enhances the user's ability to comprehend complex data organizations and class hierarchies.

The implementation leverages IDA Pro's GraphViewer framework to create an interactive graph that displays structure relationships, with features like node hints, double-click navigation, and visual differentiation of structure types.

---

# Page: Code Manipulation

# Code Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/renames.py](HexRaysPyTools/callbacks/renames.py)
- [readme.md](readme.md)

</details>



HexRaysPyTools provides several powerful features for manipulating decompiled code to improve its readability and understandability. These features enable users to efficiently rename variables, restructure conditional statements, handle complex data structures with negative offsets, and modify function signatures. This page details these code manipulation capabilities and how they are implemented within the plugin.

For information about structure reconstruction, see [Structure Reconstruction](#3). For details on class reconstruction, see [Class Reconstruction](#4).

## Renaming Features

HexRaysPyTools provides sophisticated variable renaming capabilities that go beyond the basic functionality offered by IDA Pro.

### Renaming System Architecture

The following diagram shows the inheritance hierarchy of renaming actions and their relationships:

```mermaid
classDiagram
    class HexRaysPopupAction {
        +check(hx_view)
        +activate(ctx)
    }
    class RenameOther {
        +description: "Take other name"
        +hotkey: "Ctrl+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameInside {
        +description: "Rename inside argument"
        +hotkey: "Shift+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameOutside {
        +description: "Take argument name"
        +hotkey: "Ctrl+Shift+N"
        +check(hx_view)
        +activate(ctx)
        -__extract_rename_info(cfunc, ctree_item)
    }
    class RenameUsingAssert {
        +description: "Rename as assert argument"
        +check(hx_view)
        +activate(ctx)
        -__can_be_part_of_assert(cfunc, ctree_item)
    }
    class PropagateName {
        +description: "Propagate name"
        +hotkey: "P"
        +check(hx_view)
        +activate(ctx)
        -__extract_propagate_info(cfunc, ctree_item)
    }
    
    HexRaysPopupAction <|-- RenameOther
    HexRaysPopupAction <|-- RenameInside
    HexRaysPopupAction <|-- RenameOutside
    HexRaysPopupAction <|-- RenameUsingAssert
    HexRaysPopupAction <|-- PropagateName
```

Sources: [HexRaysPyTools/callbacks/renames.py:33-349]()

### Available Renaming Actions

The plugin offers five primary renaming operations:

| Action | Hotkey | Description |
|--------|--------|-------------|
| Take other name | Ctrl+N | Copies the name from another variable in an assignment |
| Rename inside argument | Shift+N | Updates function parameter name based on passed variable name |
| Take argument name | Ctrl+Shift+N | Applies function parameter name to the variable |
| Rename as assert argument | None | Mass-renames functions based on assert statement string arguments |
| Propagate name | P | Recursively propagates a variable's name through the codebase |

Sources: [HexRaysPyTools/callbacks/renames.py:33-143](), [HexRaysPyTools/callbacks/renames.py:206-343]()

### Name Propagation Process

The name propagation feature (triggered by pressing 'P') is particularly powerful as it follows variable usage across function boundaries:

```mermaid
flowchart TD
    A["User selects variable and presses 'P'"] --> B["PropagateName.activate called"]
    B --> C["_NamePropagator created"]
    C --> D["RecursiveObjectDownwardsVisitor.process"]
    D --> E{"Object type?"}
    E --> |"Global Object"| F1["Rename global variable"]
    E --> |"Local Variable"| F2["Rename local variable"]
    E --> |"Structure Member"| F3["Rename structure member"]
    F1 --> G["Refresh decompiler view"]
    F2 --> G
    F3 --> G
```

Sources: [HexRaysPyTools/callbacks/renames.py:266-313](), [HexRaysPyTools/callbacks/renames.py:316-342]()

## If Statement Untangling

The plugin can restructure complex conditional statements to make them more readable through both manual and automatic transformations.

### Manual Transformation

Users can right-click on an `if` statement to manually swap the `then` and `else` branches.

### Automatic Transformation

The plugin automatically transforms patterns like:

```c
if (condition) {
    statement_1;
    statement_2;
    ...
    return another_value;
}
return value;
```

Into the more readable form:

```c
if (opposite_condition) {
    return value;
}
statement_1;
statement_2;
...
return another_value;
```

This eliminates deeply nested code and improves readability by moving the exceptional case to the beginning of the code block.

Sources: [readme.md:192-218]()

## Containing Structures

When working with complex data structures, the plugin helps identify containing structures and improves code representation.

### Finding Containing Structures

When a variable accesses memory outside its structure boundaries (negative offsets), the plugin can help identify the parent structure:

1. Right-click on the variable
2. Select "Containing Structure"
3. Choose the appropriate structure and offset

### CONTAINING_RECORD Pattern Transformation

Before transformation:
```c
v1 = *((_DWORD *)a1 - 3);
```

After transformation:
```c
v1 = CONTAINING_RECORD(a1, struct_name, field_name)->field_outside;
```

This transformation replaces cryptic pointer arithmetic with the standard Windows `CONTAINING_RECORD` macro, making the code significantly more readable.

Sources: [readme.md:135-157]()

## Function Signature Manipulation

The plugin allows direct modification of function signatures from the decompiler view:

### Removing Return Types

Right-clicking on the first line of a function allows converting its return type to `void` or from `void` to `_DWORD`.

### Removing Arguments

Right-clicking on a function argument allows removing it from the signature.

### Converting Calling Conventions

Right-clicking on the calling convention allows switching to `__usercall` or `__userpurge` (same as `__usercall` but the callee cleans the stack).

Sources: [readme.md:158-163]()

## Recasting Variables

The plugin provides hotkeys for type conversions to quickly propagate types between expressions:

```mermaid
graph TD
    A["User selects expression and presses hotkey"] --> B{"Hotkey pressed"}
    B -->|"Shift+L"| C["Apply cast type to left-side variable"]
    B -->|"Shift+R"| D["Apply cast type to right-side variable"]
    C --> E["Refresh view"]
    D --> E
```

The following table shows the effect of recasting operations:

| Original Expression | Shift+L Effect | Shift+R Effect |
|---------------------|----------------|----------------|
| var = (TYPE) expr | var type → TYPE | |
| expr = (TYPE) var | | var type → TYPE |
| function(..., (TYPE) var, ...) | function's argument → TYPE | var type → TYPE |
| (TYPE) function(...) | | function's return type → TYPE |
| return (TYPE) var | function's return type → TYPE | var type → TYPE |
| struct.field = (TYPE) var | field type → TYPE | |
| pstruct->field = (TYPE) var | field type → TYPE | |

Sources: [readme.md:164-177]()

## General Code Manipulation Workflow

All code manipulation features follow a similar workflow pattern:

```mermaid
sequenceDiagram
    participant User
    participant HexRaysView as "Hex-Rays View"
    participant ActionManager as "Action Manager"
    participant RenameCallback as "Rename Callback"
    participant CodeManipulator as "Code Manipulator"
    
    User->>HexRaysView: Right-click on code element
    HexRaysView->>ActionManager: Check applicable actions
    ActionManager->>RenameCallback: Call check() method
    RenameCallback->>ActionManager: Return applicability
    ActionManager->>HexRaysView: Display applicable actions
    User->>HexRaysView: Select action
    HexRaysView->>RenameCallback: Call activate() method
    RenameCallback->>CodeManipulator: Extract required information
    CodeManipulator->>HexRaysView: Apply transformation
    HexRaysView->>User: Display transformed code
```

This sequence illustrates how user interactions are processed through the plugin's action system, with specialized callbacks handling each type of code manipulation action.

Sources: [HexRaysPyTools/callbacks/renames.py:33-49](), [HexRaysPyTools/callbacks/renames.py:345-349]()

## Configuration Options

Several configuration options affect code manipulation behavior:

| Setting | Description | Default |
|---------|-------------|---------|
| debug_message_level | Controls verbosity of debug messages | 0 |
| propagate_through_all_names | Whether to rename all variables or only default ones | False |
| store_xrefs | Whether to store cross-references for later use | True |
| scan_any_type | Whether scanning applies to any variable type | False |

These settings can be configured in `IDADIR\cfg\HexRaysPyTools.cfg`.

Sources: [readme.md:28-36]()

---

# Page: Renaming and Propagation

# Renaming and Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/renames.py](HexRaysPyTools/callbacks/renames.py)
- [readme.md](readme.md)

</details>



This document outlines the intelligent variable renaming and name propagation features in HexRaysPyTools. These features help improve code readability by automating the renaming of variables, function parameters, and structure members based on contextual information within the decompiled code.

## Overview

The Renaming and Propagation system provides several mechanisms for efficiently renaming variables and propagating meaningful names throughout related code elements. This helps reverse engineers quickly improve the readability of decompiled code without manual renaming of each instance.

```mermaid
flowchart TD
    subgraph "Renaming System"
        R1["Variable Renaming"]
        R2["Function Argument Renaming"]
        R3["Assert-based Renaming"]
        R4["Name Propagation"]
    end

    subgraph "Actions"
        A1["RenameOther (Ctrl+N)"]
        A2["RenameInside (Shift+N)"]
        A3["RenameOutside (Ctrl+Shift+N)"]
        A4["RenameUsingAssert"]
        A5["PropagateName (P)"]
    end

    subgraph "Implementation"
        I1["_should_be_renamed()"]
        I2["_is_default_name()"]
        I3["_NamePropagator"]
        I4["_RenameUsingAssertVisitor"]
    end

    R1 --> A1
    R1 --> A3
    R2 --> A2
    R2 --> A3
    R3 --> A4
    R4 --> A5

    A1 --> I1
    A1 --> I2
    A2 --> I1
    A2 --> I2
    A3 --> I1
    A3 --> I2
    A4 --> I4
    A5 --> I3
    A5 --> I2
```

Sources: [HexRaysPyTools/callbacks/renames.py:1-349]()

## Renaming Actions

HexRaysPyTools provides four different renaming actions that are accessible through right-click context menus in the decompiler view.

### Take Other Name (Ctrl+N)

This action renames a variable using the name from the other side of an assignment expression. It's useful when the decompiled code uses generic variable names (like `v1`) but the variable is assigned from a more meaningfully named variable.

**Example Use Case:**
```c
v1 = buffer_size; // Right-click on v1 and select "Take other name" 
                  // to rename v1 to buffer_size
```

Sources: [HexRaysPyTools/callbacks/renames.py:33-76]()

### Rename Inside Argument (Shift+N)

This action renames a function parameter definition using the name of a variable passed to the function. This is useful for improving function signatures with more descriptive parameter names.

**Example Use Case:**
```c
// When you have code like:
some_function(connection_handle);

// Right-click on connection_handle and select "Rename inside argument"
// Function signature becomes:
int some_function(HANDLE connection_handle);
```

Sources: [HexRaysPyTools/callbacks/renames.py:78-119]()

### Take Argument Name (Ctrl+Shift+N)

This is the opposite of "Rename Inside Argument" - it renames a variable using the name from a function's parameter definition. This is useful when the function already has descriptive parameter names.

**Example Use Case:**
```c
// When you have a function with named parameters:
int process_data(char* data_buffer, size_t buffer_length)

// Called with generic variables:
process_data(v1, v2);

// Right-click on v1 and select "Take argument name"
// v1 becomes data_buffer
```

Sources: [HexRaysPyTools/callbacks/renames.py:121-161]()

### Rename as Assert Argument

This feature leverages assert statements to automatically rename functions based on string literals passed to assertion functions. This is especially useful for code bases that use descriptive assertions.

**Example Use Case:**
```c
// When you have code like:
assert("initialize_connection", result);

// Right-click on the string and select "Rename as assert argument"
// All matching function declarations will be renamed to "initialize_connection"
```

```mermaid
sequenceDiagram
    participant User as "User"
    participant Menu as "Context Menu"
    participant Visitor as "_RenameUsingAssertVisitor"
    participant IDA as "IDA API"
    
    User->>Menu: Right-click on string in assert()
    User->>Menu: Select "Rename as assert argument"
    Menu->>Visitor: Create and process
    Visitor->>Visitor: Find all calls to assert()
    Visitor->>Visitor: Extract string literal from each call
    Visitor->>IDA: Rename function with string value
    IDA->>User: Show renamed function
```

Sources: [HexRaysPyTools/callbacks/renames.py:163-264]()

## Name Propagation (P)

The Name Propagation feature is one of the most powerful tools in the plugin. It recursively traverses the codebase and propagates a selected variable's name to all related variables, global objects, and structure members.

```mermaid
flowchart LR
    A["Selected Name"] --> B[_NamePropagator]
    B --> C1["Local Variables"]
    B --> C2["Global Variables"]
    B --> C3["Structure Members"]
    
    B --> D[RecursiveObjectDownwardsVisitor]
    D --> E["Functions Using Selected Variable"]
    E --> B
```

When you select a variable with a meaningful name and press `P`, the plugin:

1. Analyzes the current function for references to the selected variable
2. Identifies related variables, global objects, and structure members
3. Recursively traverses functions that use the selected variable
4. Renames all related elements to match the selected name (with prefix `_` added if needed)

By default, the plugin only renames variables with default names (like `v1`), but this behavior can be changed in the configuration to rename all variables regardless of their current name.

**Configuration Option:**
- `propagate_through_all_names`: When set to `True`, propagates names to all variables regardless of their current name. Default is `False`, which only renames default variables.

Sources: [HexRaysPyTools/callbacks/renames.py:266-342](), [readme.md:34-36]()

## Implementation Details

The renaming system relies on detecting patterns in the pseudocode structure and applying appropriate renames. Here's how the key components work together:

### Helper Functions

1. **_should_be_renamed**: Determines if a rename operation should proceed by:
   - Checking if the new name is not a default name
   - Verifying the old and new names are actually different (ignoring prefixes)

2. **_is_default_name**: Identifies IDA's default variable names using regular expressions:
   - Matches patterns like `v1`, `a2`, etc.
   - Identifies auto-generated field names like `field_`, `dword`, etc.

Sources: [HexRaysPyTools/callbacks/renames.py:16-30]()

### The `_NamePropagator` Class

This class extends `RecursiveObjectDownwardsVisitor` from the plugin's API to traverse the function call graph recursively. For each encountered variable, it:

1. Checks if the variable is related to the originally selected variable
2. Determines if the variable should be renamed based on configuration settings
3. Applies the appropriate rename operation to:
   - Local variables
   - Global objects 
   - Structure members

The visitor follows these steps:
1. Switching to the current function's view
2. Examining each expression for relevant objects
3. Renaming the objects with appropriate prefixes if name conflicts occur
4. Switching back to the original view and refreshing it

Sources: [HexRaysPyTools/callbacks/renames.py:266-313]()

### Action Registration

All renaming actions are registered with the plugin's action manager:

```mermaid
flowchart LR
    subgraph "Action Registration"
        A1["action_manager.register()"]
    end
    
    subgraph "Renaming Actions"
        R1["RenameOther"]
        R2["RenameInside"]
        R3["RenameOutside"]
        R4["RenameUsingAssert"]
        R5["PropagateName"]
    end
    
    R1 --> A1
    R2 --> A1
    R3 --> A1
    R4 --> A1
    R5 --> A1
```

Each action is derived from `HexRaysPopupAction` and implements the required `check()` and `activate()` methods to determine when the action should be available and what it should do when selected.

Sources: [HexRaysPyTools/callbacks/renames.py:345-349]()

## Use Cases and Benefits

The renaming and propagation system provides several key benefits:

1. **Accelerated Reverse Engineering**: Quickly propagate meaningful names throughout the codebase
2. **Improved Readability**: Replace generic variable names with context-appropriate names
3. **Consistency**: Ensure consistent naming across related code elements
4. **Reduced Manual Work**: Automate the tedious process of renaming variables

When working with large codebases, these features significantly reduce the time needed to transform auto-generated variable names into a more readable, maintainable codebase.

Sources: [readme.md:164-188]()

## Relationship to Other Systems

The Renaming and Propagation system is part of the broader Code Manipulation features of HexRaysPyTools. For other code manipulation features, see:

- [If Statement Untangling](#6.2) for simplifying complex conditional statements
- [Negative Offsets](#6.3) for handling special patterns like CONTAINING_RECORD

The system also leverages the plugin's core API, particularly the object visitation system, to perform recursive traversal of the code.

---

# Page: If Statement Untangling

# If Statement Untangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/callbacks.py](HexRaysPyTools/callbacks/callbacks.py)
- [HexRaysPyTools/callbacks/swap_if.py](HexRaysPyTools/callbacks/swap_if.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

The "If Statement Untangling" feature in HexRaysPyTools helps improve decompiled code readability by restructuring complex or nested if statements. This document describes the two main capabilities of this system:

1. Manual swapping of then/else branches to improve code clarity
2. Automatic restructuring of specific if-return patterns to create more linear code flow

For information about other code manipulation features, see [Renaming and Propagation](#6.1) and [Negative Offsets](#6.3).

## Overview

Complex control flow in compiled code often leads to convoluted if-statement structures in decompiled output. The If Statement Untangling system addresses this by providing both manual controls and automatic transformations that make code more readable by:

- Allowing users to swap then/else branches with a simple click or hotkey
- Automatically flattening nested if-return patterns
- Persisting user preferences for if-statement structures across decompilation sessions

### System Workflow

```mermaid
flowchart TD
    A["User right-clicks on 'if'"] -->|"Shift+S"| B["SwapThenElse action triggered"]
    B --> C["Invert condition and swap branches"]
    C --> D["Store information about swap"]
    D --> E["Refresh pseudocode view"]
    
    F["Decompiler regenerates code"] --> G["SilentIfSwapper checks for stored swaps"]
    G -->|"Swaps exist"| H["Apply stored then/else swaps"]
    G -->|"SpaghettiVisitor runs"| I["Restructure if-return patterns"]
    
    J["Saved preferences"] --- D
    J --- G
```

Sources: [HexRaysPyTools/callbacks/swap_if.py:63-94](), [HexRaysPyTools/callbacks/swap_if.py:169-185]()

## Manual Then/Else Branch Swapping

The manual branch swapping feature allows users to change the presentation of if statements by swapping the then and else branches while maintaining logical equivalence.

### How to Use

1. In the pseudocode view, right-click on an if statement
2. Select "Swap then/else" from the context menu, or press the Shift+S hotkey
3. The condition will be inverted and the branches will be swapped

This is particularly useful when you want to prioritize the positive logic path or simplify nested conditions.

```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "Pseudocode View"
    participant S as "SwapThenElse Action"
    participant I as "IDA Database"
    
    U->>P: Right-click on if statement
    U->>P: Select "Swap then/else" or press Shift+S
    P->>S: Trigger SwapThenElse action
    S->>S: Check if valid if statement with else branch
    S->>S: Invert condition
    S->>S: Swap then/else branches
    S->>I: Store information about swap
    S->>P: Refresh view
```

Sources: [HexRaysPyTools/callbacks/swap_if.py:63-94]()

### Behind the Scenes

When a branch swap is performed, the plugin:

1. Inverts the logical condition using `lnot()` from the Hex-Rays API
2. Swaps the pointers to the then and else blocks
3. Stores the if statement address in an internal array to maintain the swap across decompilation sessions

The persistence is achieved by:
- Creating an array in the IDA database with a special prefix
- Storing the relative virtual addresses (RVAs) of swapped if statements
- Checking and applying the swaps whenever decompilation occurs

Sources: [HexRaysPyTools/callbacks/swap_if.py:8-61]()

## Automatic Code Restructuring

The plugin automatically transforms certain if-return patterns to create more linear code flows. This automatic restructuring triggers during decompilation.

### If-Return Pattern Transformation

```mermaid
graph TD
    subgraph "Before Transformation"
        A1["if (condition) {"] --> B1["statement_1;"]
        B1 --> C1["statement_2;"]
        C1 --> D1["..."]
        D1 --> E1["return another_value;"]
        A1 -->|"else"| F1["return value;"]
    end
    
    subgraph "After Transformation"
        A2["if (!condition) {"] --> B2["return value;"]
        A2 -->|"else (implicit)"| C2["statement_1;"]
        C2 --> D2["statement_2;"]
        D2 --> E2["..."]
        E2 --> F2["return another_value;"]
    end
```

This transformation flattens the code structure by:
1. Inverting the if condition
2. Moving the "else" return into the if block
3. Moving the "then" block statements into the main code flow

Sources: [HexRaysPyTools/callbacks/swap_if.py:116-166](), [readme.md:197-218]()

### Transformation Process

The automatic restructuring is performed by the `SpaghettiVisitor` class, which:

1. Identifies blocks with an if statement followed by a return statement
2. Checks if the if statement doesn't have an else branch
3. Inverts the if condition
4. Removes the return statement from the block
5. Extracts statements from the "then" branch and adds them to the main block
6. Adds the original return statement to the "then" branch
7. Adds the original return statement back to the main block if needed

This transformation is applied during the `CMAT_TRANS2` maturity phase of decompilation.

Sources: [HexRaysPyTools/callbacks/swap_if.py:116-166](), [HexRaysPyTools/callbacks/swap_if.py:169-185]()

## System Architecture

The If Statement Untangling system consists of several interrelated components:

```mermaid
classDiagram
    class HexRaysCallbackManager {
        +register(event, handler)
        +initialize()
        +finalize()
    }
    
    class HexRaysEventHandler {
        +handle(event, *args)
    }
    
    class SilentIfSwapper {
        +handle(event, *args)
    }
    
    class SwapThenElseVisitor {
        -__inverted: list
        +visit_insn(insn)
        +apply_to(*args)
    }
    
    class SpaghettiVisitor {
        +visit_insn(instruction)
        +apply_to(*args)
    }
    
    class SwapThenElse {
        +description: string
        +hotkey: string
        +check(hx_view)
        +activate(ctx)
        +update(ctx)
    }
    
    HexRaysEventHandler <|-- SilentIfSwapper
    SilentIfSwapper --> SwapThenElseVisitor: creates
    SilentIfSwapper --> SpaghettiVisitor: creates
    HexRaysCallbackManager --> HexRaysEventHandler: manages
    SwapThenElse --> "inverse_if()" : calls
    SwapThenElse --> "invert()" : calls
```

Sources: [HexRaysPyTools/callbacks/swap_if.py:63-94](), [HexRaysPyTools/callbacks/callbacks.py:1-34](), [HexRaysPyTools/callbacks/swap_if.py:97-185]()

## Implementation Details

### Condition Inversion

The plugin uses the Hex-Rays API's `lnot()` function to create the logical NOT of an expression:

```mermaid
sequenceDiagram
    participant F as "inverse_if_condition()"
    participant T as "Temporary cexpr_t"
    participant L as "lnot() API"
    
    F->>T: Create temporary expression
    F->>T: Copy original condition
    F->>L: Create logical NOT of expression
    F->>F: Swap original condition with inverted one
```

Sources: [HexRaysPyTools/callbacks/swap_if.py:8-16]()

### Storage Mechanism

The plugin uses IDA's array storage system to maintain information about swapped if statements:

1. Creates array names with prefix `$HexRaysPyTools:IfThenElse:`
2. Stores function RVAs (Relative Virtual Addresses) as part of the array name
3. Stores if statement RVAs as space-separated string values in the array

When a user toggles a swap, the if statement's RVA is either added to or removed from the storage.

Sources: [HexRaysPyTools/callbacks/swap_if.py:23-61]()

### Callback Registration

The system registers two key callbacks to interact with the Hex-Rays decompilation process:

1. `SilentIfSwapper` registered for the `hxe_maturity` event to:
   - Apply stored swaps during the `CMAT_TRANS1` maturity phase
   - Apply automatic restructuring during the `CMAT_TRANS2` maturity phase

This ensures that the modifications are applied at the appropriate points in the decompilation process.

Sources: [HexRaysPyTools/callbacks/swap_if.py:169-186](), [HexRaysPyTools/callbacks/callbacks.py:5-26]()

## Examples

### Manual Swap Example

Original pseudocode:
```c
if (is_error) {
    log_error();
    return ERROR_CODE;
} else {
    process_data();
    return SUCCESS_CODE;
}
```

After manual swap:
```c
if (!is_error) {
    process_data();
    return SUCCESS_CODE;
} else {
    log_error();
    return ERROR_CODE;
}
```

### Automatic Restructuring Example

Original pseudocode:
```c
if (data != NULL) {
    process_data(data);
    clean_resources();
    return SUCCESS_CODE;
}
return ERROR_CODE;
```

After automatic restructuring:
```c
if (data == NULL) {
    return ERROR_CODE;
}
process_data(data);
clean_resources();
return SUCCESS_CODE;
```

This transformation eliminates nesting and makes the code more linear and readable.

Sources: [readme.md:197-218](), [HexRaysPyTools/callbacks/swap_if.py:116-166]()

## Summary

The If Statement Untangling system improves code readability by:

1. Providing a manual way to swap then/else branches through UI actions
2. Automatically restructuring specific if-return patterns
3. Persisting user preferences across decompilation sessions

These capabilities help reverse engineers work with cleaner, more readable decompiled code, making analysis more efficient.

---

# Page: Negative Offsets

# Negative Offsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/member_double_click.py](HexRaysPyTools/callbacks/member_double_click.py)
- [HexRaysPyTools/callbacks/negative_offsets.py](HexRaysPyTools/callbacks/negative_offsets.py)

</details>



## Purpose and Scope

This document explains how HexRaysPyTools handles negative offsets and the CONTAINING_RECORD pattern in decompiled code. The plugin automatically detects pointer arithmetic that may indicate access to parent structures through member pointers, simplifies such code by replacing it with CONTAINING_RECORD macros, and provides UI actions for managing these reconstructions.

For information about other code manipulation features, see [Renaming and Propagation](#6.1) and [If Statement Untangling](#6.2).

## The CONTAINING_RECORD Pattern

The CONTAINING_RECORD pattern (also known as container_of in Linux) is a common C/C++ technique where a pointer to a member of a larger structure is used to obtain a pointer to the containing structure itself. This pattern is widely used in systems programming, especially in the Windows kernel.

```mermaid
graph TD
    subgraph "Memory Layout"
        A["ParentStructure"] --- B["field1"]
        A --- C["ChildStructure"]
        A --- D["field2"]
        E["childPtr"] --> C
    end

    subgraph "CONTAINING_RECORD Calculation"
        F["CONTAINING_RECORD(childPtr, Parent, child)"] --> G["parentPtr = childPtr - offsetof(Parent, child)"]
    end
```

### Example:

When analyzing code with pointer arithmetic like:

```c
struct_a *ptr = (struct_a *)((char *)field_ptr - 0x10);
```

The plugin recognizes this as potentially accessing a parent structure where `field_ptr` points to a field at offset `0x10` in the parent structure.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:138-142]()

## Detection and Analysis Process

The plugin detects negative offset patterns through a multi-step process during the decompilation maturity phase.

```mermaid
sequenceDiagram
    participant HexRays as "Hex-Rays Decompiler"
    participant PNC as "PotentialNegativeCollector"
    participant SV as "SearchVisitor"
    participant AV as "AnalyseVisitor"
    participant RV as "ReplaceVisitor"
    
    HexRays->>PNC: hxe_maturity(CMAT_BUILT)
    PNC->>SV: apply_to(cfunc.body)
    SV-->>PNC: Return existing CONTAINING_RECORD
    PNC->>PNC: Parse magic comments
    PNC->>AV: apply_to(cfunc.body)
    AV-->>PNC: Return potential negative offsets
    PNC->>RV: apply_to(cfunc.body)
    RV-->>PNC: Replace with CONTAINING_RECORD
    PNC-->>HexRays: Return updated code
```

### Finding Existing CONTAINING_RECORD Macros

The `SearchVisitor` first scans the decompiled code to find any CONTAINING_RECORD macros already inserted by IDA Pro or in previous runs of the plugin.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:208-237]()

### Parsing Magic Comments

Next, the plugin checks local variables for special comments containing structure and offset information in the format ```StructureName+Offset```. These comments, added by the user or previous plugin runs, store the containing structure information.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:15-32]()

### Detecting Potential Negative Offsets

For pointers to structures, the plugin analyzes expressions using `AnalyseVisitor` to find:
1. Pointer arithmetic that extends beyond structure boundaries (`ptr + num` where `num` >= structure size)
2. Subtractions from pointers that could indicate negative offsets (`ptr - num`)

These patterns are collected as potential candidates for containing structure reconstruction.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:240-267]()

## Replacement with CONTAINING_RECORD Macros

When negative offset patterns are detected, the `ReplaceVisitor` transforms the code by replacing pointer arithmetic with CONTAINING_RECORD macro calls, making the code more readable and expressive.

```mermaid
classDiagram
    class ReplaceVisitor {
        -negative_lvars
        -pvoid_tinfo
        +visit_expr(expression)
        +create_containing_record(expression, index, offset)
    }
    
    class NegativeLocalInfo {
        +tinfo
        +size
        +parent_tinfo
        +offset
        +member_name
    }
    
    ReplaceVisitor --> NegativeLocalInfo: uses
```

The transformation process:
1. Identifies expressions like `ptr + offset` or `ptr - offset`
2. Creates a CONTAINING_RECORD macro call with appropriate arguments:
   - The variable pointer 
   - The parent structure type
   - The member name

The resulting code is more semantically clear and maintains the original functionality.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:123-206]()

## Finding Compatible Containing Structures

To determine which structures might be valid containers for a structure at a negative offset, the plugin implements the `find_containing_structures` method, which:

1. Searches through the type library for structures
2. Finds structures that contain the target structure at compatible offsets
3. Returns a list of candidates with their ordinals, offsets, member names, and structure names

```mermaid
graph TD
    subgraph "find_containing_structures"
        A["Start with Target Structure"] --> B["Calculate min/max offsets"]
        B --> C["For each structure in type library"]
        C --> D["Find members matching target type"]
        D --> E["Check if offsets are compatible"]
        E --> F["Return list of candidate structures"]
    end
```

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:92-120]()

## User Interface for Managing Containing Structures

The plugin provides two context menu actions for managing containing structures:

1. **Select Containing Structure**: Appears when right-clicking on a variable with potential negative offsets. Opens a dialog to select a containing structure from available type libraries.

2. **Reset Containing Structure**: Appears when right-clicking on a variable that already has a containing structure assigned. Removes the magic comment and resets the variable to its original state.

```mermaid
flowchart TD
    A["Right-click on variable"] --> B{"Has potential\nnegative offsets?"}
    B -->|Yes| C["Select Containing Structure"]
    B -->|No| D{"Has magic\ncomment?"}
    D -->|Yes| E["Reset Containing Structure"]
    D -->|No| F["No actions available"]
    
    C --> G["Choose type library"]
    G --> H["Select structure from list"]
    H --> I["Add magic comment to variable"]
    
    E --> J["Remove magic comment"]
```

Sources: 
- [HexRaysPyTools/callbacks/negative_offsets.py:317-337]() 
- [HexRaysPyTools/callbacks/negative_offsets.py:339-385]()

## Integration with the Plugin Architecture

The negative offset handling system is integrated with the HexRaysPyTools plugin architecture through the callback system:

1. `PotentialNegativeCollector` is registered as a handler for the `hxe_maturity` event
2. `ResetContainingStructure` and `SelectContainingStructure` are registered as popup actions

This allows the negative offset handling to operate seamlessly within the decompiler process and expose a user-friendly interface for manual adjustments.

| Component | Type | Purpose |
|-----------|------|---------|
| `PotentialNegativeCollector` | Callback handler | Handles decompiler maturity events to detect and process negative offsets |
| `ResetContainingStructure` | Popup action | Allows removing containing structure information from variables |
| `SelectContainingStructure` | Popup action | Provides UI for selecting a containing structure for a variable |
| `NegativeLocalInfo` | Data class | Stores information about a negative offset relationship |
| `NegativeLocalCandidate` | Data class | Represents a potential negative offset candidate |

Sources: 
- [HexRaysPyTools/callbacks/negative_offsets.py:270-314]()
- [HexRaysPyTools/callbacks/negative_offsets.py:336]()
- [HexRaysPyTools/callbacks/negative_offsets.py:385]()

## Real-World Benefits

The negative offset handling provides several benefits for reverse engineers:

1. **Improved Code Readability**: Replacing complex pointer arithmetic with clear CONTAINING_RECORD macros makes the decompiled code easier to understand.

2. **Structure Relationship Discovery**: Helps identify relationships between structures that might otherwise be missed.

3. **Cross-Reference Enhancement**: By recognizing the relationship between nested structures, the plugin provides better cross-referencing capabilities.

4. **Common Pattern Recognition**: Automatically recognizes and simplifies a common programming pattern used in system-level code.

## Technical Implementation Details

### Storage of Containing Structure Information

Information about containing structures is stored in two ways:

1. **Magic Comments**: For persistent storage, the plugin attaches special comments to local variables in the format ```StructureName+Offset```.

2. **Runtime Collection**: During analysis, potential negative offsets are stored in the global `potential_negatives` dictionary, mapping local variable indices to `NegativeLocalCandidate` objects.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:11-12](), [HexRaysPyTools/callbacks/negative_offsets.py:21-32]()

### Finding Deep Structure Members

The `find_deep_members` helper function is used to recursively search for instances of a target structure type within a parent structure, including nested structures. It returns a list of tuples containing the offset and fully qualified name of each matching member.

Sources: [HexRaysPyTools/callbacks/negative_offsets.py:35-46]()

---

# Page: Helper Systems

# Helper Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/core/__init__.py](HexRaysPyTools/core/__init__.py)
- [HexRaysPyTools/core/common.py](HexRaysPyTools/core/common.py)
- [HexRaysPyTools/core/const.py](HexRaysPyTools/core/const.py)
- [HexRaysPyTools/core/helper.py](HexRaysPyTools/core/helper.py)

</details>



## Purpose and Scope

The Helper Systems in HexRaysPyTools provide a collection of utility functions and tools that support the core functionality of the plugin. These helpers abstract common operations related to IDA Pro's API, making it easier to work with addresses, functions, structures, and other elements of the decompiled code. This page documents the various helper utilities available, their purposes, and how they can be integrated with other components of the plugin.

For information about specific structure handling, see [Temporary Structure System](#3.1).
For information about class reconstruction, see [Class Reconstruction](#4).

## Overview of Helper Structure

```mermaid
graph TD
    subgraph "Helper Systems"
        A["Address and Memory Helpers"]
        B["Function and Argument Helpers"]
        C["Structure Manipulation Helpers"]
        D["Formatting and Naming Helpers"]
        E["IDB Storage Helpers"]
        F["Specialized Visitors"]
        G["Name Conversion Utilities"]
        H["Constant Definitions"]
    end

    A --> AA["is_imported_ea()"]
    A --> AB["is_code_ea()"]
    A --> AC["is_rw_ea()"]
    A --> AD["get_ptr()"]

    B --> BA["get_func_argument_info()"]
    B --> BB["set_func_argument()"]
    B --> BC["get_func_arg_name()"]
    B --> BD["set_func_return()"]

    C --> CA["get_fields_at_offset()"]
    C --> CB["get_member_name()"]
    C --> CC["change_member_name()"]
    C --> CD["import_structure()"]

    D --> DA["to_hex()"]
    D --> DB["to_nice_str()"]
    D --> DC["demangled_name_to_c_str()"]

    E --> EA["save_long_str_to_idb()"]
    E --> EB["load_long_str_from_idb()"]

    F --> FA["FunctionTouchVisitor"]

    G --> GA["demangled_name_to_c_str()"]

    H --> HA["Type Information Constants"]
```

Sources: [HexRaysPyTools/core/helper.py:1-411](), [HexRaysPyTools/core/common.py:1-117](), [HexRaysPyTools/core/const.py:1-61]()

## Address and Memory Helpers

These functions help validate and work with memory addresses in IDA Pro:

| Function | Purpose |
|----------|---------|
| `is_imported_ea(ea)` | Checks if an address is imported from external libraries |
| `is_code_ea(ea)` | Checks if an address belongs to a code segment |
| `is_rw_ea(ea)` | Checks if an address belongs to a readable and writable segment |
| `get_ptr(ea)` | Reads a pointer value at the specified address |
| `get_ordinal(tinfo)` | Returns the non-zero ordinal of a type if it exists in the database |

```mermaid
sequenceDiagram
    participant User as "Caller Function"
    participant Helper as "Helper Functions"
    participant IDA as "IDA API"
    
    User->>Helper: is_imported_ea(address)
    Helper->>IDA: get_segm_name(address)
    IDA-->>Helper: segment name
    alt segment name is ".plt"
        Helper-->>User: true
    else segment not plt
        Helper->>IDA: get_imagebase()
        IDA-->>Helper: image_base
        Helper->>Helper: check if (ea + image_base) in imported_ea cache
        Helper-->>User: result
    end

    User->>Helper: get_ptr(address)
    alt 64-bit architecture
        Helper->>IDA: get_64bit(address)
    else 32-bit architecture
        Helper->>IDA: get_32bit(address)
        alt ARM architecture
            Helper->>Helper: clear thumb bit (ptr &= -2)
        end
    end
    Helper-->>User: pointer value
```

Sources: [HexRaysPyTools/core/helper.py:16-43]()

## Function and Argument Helpers

These functions facilitate working with function signatures, arguments, and return types:

| Function | Purpose |
|----------|---------|
| `get_func_argument_info(function, expression)` | Gets the index and type of an argument in a function call |
| `set_func_argument(func_tinfo, index, arg_tinfo)` | Sets the type of a function argument |
| `get_func_arg_name(func_tinfo, arg_idx)` | Gets the name of a function argument |
| `set_func_arg_name(func_tinfo, arg_idx, name)` | Sets the name of a function argument |
| `set_funcptr_argument(funcptr_tinfo, index, arg_tinfo)` | Sets the type of an argument in a function pointer |
| `set_func_return(func_tinfo, return_tinfo)` | Sets the return type of a function |
| `get_virtual_func_addresses(name, tinfo, offset)` | Gets possible addresses of a virtual function |
| `choose_virtual_func_address(name, tinfo, offset)` | Provides a UI to choose between multiple virtual function addresses |

```mermaid
graph TD
    A["get_func_argument_info()"] -->|"Returns"| B["Argument Index and Type"]
    C["set_func_argument()"] -->|"Modifies"| D["Function Type Info"]
    E["get_func_arg_name()"] -->|"Returns"| F["Argument Name"]
    G["set_func_arg_name()"] -->|"Modifies"| D
    H["set_func_return()"] -->|"Modifies"| D
    I["get_virtual_func_addresses()"] -->|"Returns"| J["Addresses Array"]
    K["choose_virtual_func_address()"] -->|"Displays UI and Returns"| L["Selected Address"]

    M["Function Signature Helper Flow"]
    M -->|"1. Get function type"| N["func_tinfo"]
    N -->|"2. Extract function details"| O["func_data"]
    O -->|"3. Modify argument/return"| P["Update func_data"]
    P -->|"4. Recreate function type"| Q["func_tinfo.create_func(func_data)"]
```

Sources: [HexRaysPyTools/core/helper.py:57-166]()

## Structure Manipulation Helpers

These functions help manipulate and analyze structures and their fields:

| Function | Purpose |
|----------|---------|
| `get_fields_at_offset(tinfo, offset)` | Gets all possible types at specified offset in a structure |
| `get_member_name(tinfo, offset)` | Gets the name of a structure member at specified offset |
| `change_member_name(struct_name, offset, name)` | Changes the name of a structure member |
| `import_structure(name, tinfo)` | Imports a structure to IDA's local types |
| `create_padding_udt_member(offset, size)` | Creates a padding member for a structure |
| `search_duplicate_fields(udt_data)` | Finds duplicate fields in a structure |
| `get_nice_pointed_object(tinfo)` | Gets a nice pointer name if it exists |

```mermaid
graph TD
    A["Structure Analysis"] --> B["get_fields_at_offset()"]
    A --> C["get_member_name()"]
    A --> D["change_member_name()"]
    
    E["Structure Creation/Manipulation"] --> F["import_structure()"]
    E --> G["create_padding_udt_member()"]
    
    H["Field Duplicate Detection"] --> I["search_duplicate_fields()"]
    
    J["Type Discovery"] --> K["get_nice_pointed_object()"]
    
    subgraph "get_fields_at_offset"
        B1["Add tinfo if offset = 0"]
        B2["Get UDT details"]
        B3["Find member at offset"]
        B4["Process each member at offset"]
        B5["Handle special types (pointers, arrays, etc.)"]
        B6["Recursively get fields for nested structures"]
        
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
    end
```

Sources: [HexRaysPyTools/core/helper.py:185-241](), [HexRaysPyTools/core/helper.py:343-362]()

## Formatting and Name Conversion Helpers

These functions help convert and format addresses, names, and types:

| Function | Purpose |
|----------|---------|
| `to_hex(ea)` | Formats an address as a hex string that can be clicked in the console |
| `to_nice_str(ea)` | Shows an address as function name + offset |
| `demangled_name_to_c_str(name)` | Converts demangled C++ names to valid C identifiers |
| `is_legal_type(tinfo)` | Checks if a type is considered legal for scanning |

```mermaid
graph TD
    A["to_hex(ea)"] --> B["Formatted hex address"]
    C["to_nice_str(ea)"] --> D["Function name + offset"]
    
    E["demangled_name_to_c_str(name)"] --> F["C-compatible identifier"]
    
    subgraph "demangled_name_to_c_str"
        G["Check if name needs conversion"]
        H["Replace operator symbols"] 
        I["Remove access specifiers"]
        J["Replace special characters"]
        K["Split by illegal characters"]
        L["Join with underscores"]
        
        G --> H --> I --> J --> K --> L
    end
```

Sources: [HexRaysPyTools/core/helper.py:307-321](), [HexRaysPyTools/core/common.py:7-117](), [HexRaysPyTools/core/helper.py:217-221]()

## IDB Storage Helpers

These functions provide utilities for saving and loading data to/from the IDA database:

| Function | Purpose |
|----------|---------|
| `save_long_str_to_idb(array_name, value)` | Saves a long string to the IDB by splitting it into chunks |
| `load_long_str_from_idb(array_name)` | Loads a long string from the IDB by combining chunks |

```mermaid
sequenceDiagram
    participant User as "Caller"
    participant Helper as "Helper Functions"
    participant IDA as "IDA Database"
    
    User->>Helper: save_long_str_to_idb(array_name, value)
    Helper->>IDA: get_array_id(array_name)
    IDA-->>Helper: array_id
    
    alt array exists
        Helper->>IDA: delete_array(id)
    end
    
    Helper->>IDA: create_array(array_name)
    IDA-->>Helper: new_array_id
    
    loop for each chunk
        Helper->>Helper: Split value into 1024-byte chunks
        Helper->>IDA: set_array_string(id, idx, chunk)
    end
    
    User->>Helper: load_long_str_from_idb(array_name)
    Helper->>IDA: get_array_id(array_name)
    IDA-->>Helper: array_id
    
    alt array exists
        Helper->>IDA: get_last_index(AR_STR, id)
        IDA-->>Helper: max_idx
        
        loop for each index
            Helper->>IDA: get_array_element(AR_STR, id, idx)
            IDA-->>Helper: chunk
            Helper->>Helper: append chunk to result
        end
        
        Helper-->>User: combined string
    else
        Helper-->>User: None
    end
```

Sources: [HexRaysPyTools/core/helper.py:322-341]()

## Specialized Visitor Classes

The plugin includes specialized visitor classes that help process and analyze decompiled code:

### FunctionTouchVisitor

The `FunctionTouchVisitor` class is a subclass of `idaapi.ctree_parentee_t` that traverses the control flow graph of a function to identify and "touch" (decompile) all called functions. This helps ensure that all relevant functions are decompiled and available for analysis.

```mermaid
classDiagram
    class idaapi_ctree_parentee_t {
        +apply_to()
        +visit_expr()
    }
    
    class FunctionTouchVisitor {
        -functions: set
        -cfunc: cfunc_t
        +visit_expr(expression)
        +touch_all()
        +process()
    }
    
    idaapi_ctree_parentee_t <|-- FunctionTouchVisitor
    
    note for FunctionTouchVisitor "Traverses function calls in a decompiled function and recursively decompiles them"
```

```mermaid
sequenceDiagram
    participant Caller
    participant FTV as "FunctionTouchVisitor"
    participant Decompiler as "IDA Decompiler"
    participant Cache as "Touched Cache"
    
    Caller->>FTV: new FunctionTouchVisitor(cfunc)
    Caller->>FTV: process()
    
    alt function not already processed
        FTV->>Cache: Add function to touched_functions
        FTV->>FTV: apply_to(cfunc.body)
        
        loop for each call expression
            FTV->>FTV: Add callee to functions set
        end
        
        FTV->>FTV: touch_all()
        
        loop for each function in set
            alt function not already touched and not imported
                FTV->>Decompiler: decompile(address)
                Decompiler-->>FTV: cfunc
                FTV->>FTV: new FunctionTouchVisitor(cfunc).process()
            end
        end
        
        FTV->>Decompiler: decompile(original_function)
        FTV-->>Caller: true
    else
        FTV-->>Caller: false
    end
```

Sources: [HexRaysPyTools/core/helper.py:273-304]()

## Helper Functions for Working with Code

These functions assist with decompilation and code analysis:

| Function | Purpose |
|----------|---------|
| `decompile_function(address)` | Safely decompiles a function at the given address |
| `find_asm_address(cexpr, parents)` | Finds the closest assembly address corresponding to a decompiled expression |
| `my_cexpr_t(*args, **kwargs)` | Provides a replacement for the buggy `cexpr_t()` function |
| `get_funcs_calling_address(ea)` | Returns all addresses of functions that call a function at the given address |

```mermaid
graph TD
    A["Code Analysis Functions"]
    
    A --> B["decompile_function(address)"]
    A --> C["find_asm_address(cexpr, parents)"]
    A --> D["my_cexpr_t(*args, **kwargs)"]
    A --> E["get_funcs_calling_address(ea)"]
    
    B -->|"Safe decompilation"| F["Handles decompilation failures"]
    
    C -->|"Address resolution"| G["Walks up parent expressions to find valid address"]
    
    D -->|"Expression creation"| H["Workaround for IDA API bugs"]
    
    E -->|"Cross-references"| I["Uses xref functions to find callers"]
```

Sources: [HexRaysPyTools/core/helper.py:365-410](), [HexRaysPyTools/core/helper.py:259-270]()

## Constants and Type Information

The plugin defines various constants and type information to simplify working with the IDA API:

```mermaid
graph TD
    A["const.py Module"] --> B["Architecture Constants"]
    A --> C["Type Information Constants"]
    A --> D["Expression Constants"]
    
    B --> B1["EA64: 64-bit mode flag"]
    B --> B2["EA_SIZE: Address size"]
    
    C --> C1["VOID_TINFO"]
    C --> C2["PVOID_TINFO"]
    C --> C3["BYTE_TINFO"]
    C --> C4["CONST_VOID_TINFO"]
    C --> C5["X_WORD_TINFO"]
    
    D --> D1["COT_ARITHMETIC: Expression types"]
    
    E["init() Function"] -->|"Initializes all constants"| F["Sets up type information based on architecture"]
```

The `init()` function in `const.py` initializes all the type information constants when the plugin is loaded. These constants are used throughout the plugin to simplify type handling.

Sources: [HexRaysPyTools/core/const.py:1-61]()

## Integration with Other Systems

The Helper Systems provide foundational support for other components of HexRaysPyTools:

```mermaid
graph TD
    A["Helper Systems"] --> B["Structure Reconstruction"]
    A --> C["Class Reconstruction"]
    A --> D["Variable Scanning"]
    A --> E["User Interface"]
    
    B -->|"Uses"| B1["Structure Analysis Helpers"]
    B -->|"Uses"| B2["Name Conversion"]
    
    C -->|"Uses"| C1["Virtual Function Helpers"]
    C -->|"Uses"| C2["Type Import Helpers"]
    
    D -->|"Uses"| D1["Type Validation"]
    D -->|"Uses"| D2["Expression Analysis"]
    
    E -->|"Uses"| E1["Formatting Helpers"]
    E -->|"Uses"| E2["Address Conversion"]
```

The Helper Systems provide a common foundation of utility functions that are used by multiple other components of the plugin, reducing code duplication and providing consistent behavior across the plugin.

Sources: [HexRaysPyTools/core/helper.py:1-411]()

## Usage Examples

### Example 1: Working with Function Arguments

```python
# Get information about a function argument
idx, arg_type = get_func_argument_info(call_expr, arg_expr)

# Set the type of a function argument
set_func_argument(func_tinfo, idx, new_type_info)

# Get the name of a function argument
arg_name = get_func_arg_name(func_tinfo, idx)

# Set the name of a function argument
set_func_arg_name(func_tinfo, idx, "new_name")
```

### Example 2: Working with Structures

```python
# Get all possible types at an offset in a structure
field_types = get_fields_at_offset(struct_tinfo, offset)

# Change the name of a structure member
change_member_name("MyStruct", 0x10, "new_field_name")

# Import a structure to IDA's local types
import_structure("MyStruct", struct_tinfo)
```

### Example 3: Address Formatting

```python
# Format an address for display in the console
hex_str = to_hex(address)  # "0x00401000" or "0x0000000000401000" for 64-bit

# Get a nice representation of an address (function name + offset)
nice_str = to_nice_str(address)  # "my_function+0x10"
```

Sources: [HexRaysPyTools/core/helper.py:113-166](), [HexRaysPyTools/core/helper.py:185-241](), [HexRaysPyTools/core/helper.py:307-321]()

---

# Page: Type Library Integration

# Type Library Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/struct_xref_representation.py](HexRaysPyTools/callbacks/struct_xref_representation.py)
- [HexRaysPyTools/callbacks/structs_by_size.py](HexRaysPyTools/callbacks/structs_by_size.py)
- [HexRaysPyTools/core/type_library.py](HexRaysPyTools/core/type_library.py)

</details>



This document describes the Type Library Integration subsystem in HexRaysPyTools, which provides facilities for interacting with IDA Pro's type libraries. The subsystem enables users to search for structures by size, import type definitions, and apply structure types to numerical expressions in decompiled code.

## Overview

The Type Library Integration subsystem serves as a bridge between HexRaysPyTools and IDA Pro's type libraries (TILs). It allows the plugin to:

1. Enumerate available type libraries
2. Search for structures by specific sizes
3. Import types from external libraries to the local types
4. Apply structure types to numerical constants in pseudocode

This functionality is particularly useful when reverse engineering binary code where size constants are used with memory allocation functions, helping to identify potential structure types based on their size.

```mermaid
flowchart TD
    subgraph "User Interface"
        A1["Right-click on number"]
        A2["Structure Selection Dialog"]
        A3["Type Applied in Pseudocode"]
    end

    subgraph "Type Library Integration"
        B1["type_library.py"]
        B2["choose_til()"]
        B3["import_type()"]
        B4["_enable_library_ordinals()"]
    end

    subgraph "IDA Pro APIs"
        C1["idaapi.get_ordinal_qty()"]
        C2["idaapi.import_type()"]
        C3["idaapi.get_numbered_type_name()"]
    end

    A1 -->|"Initiates"| B1
    B1 -->|"Presents library selection"| A2
    A2 -->|"Selected structure"| A3
    
    B1 -->|"Uses"| B2
    B1 -->|"Uses"| B3
    B2 -->|"May call"| B4
    
    B2 -->|"Queries"| C1
    B3 -->|"Calls"| C2
    A3 -->|"Uses"| C3
```

Sources: [HexRaysPyTools/core/type_library.py:10-67](), [HexRaysPyTools/callbacks/structs_by_size.py:8-32]()

## Core Components

The Type Library Integration subsystem consists of several key components:

### Type Library Representation

The subsystem uses a custom `til_t` structure that mirrors IDA's internal representation of type libraries:

```mermaid
classDiagram
    class "til_t" {
        name: char*
        desc: char*
        nbases: int
        base: til_t**
    }
```

This structure facilitates access to type library metadata and enables manipulation of library ordinals, which are necessary for importing and referencing types.

Sources: [HexRaysPyTools/core/type_library.py:10-19]()

### Type Library Selection

The `choose_til()` function presents users with a dialog to select from available type libraries, including both the local types database (idati) and any loaded external libraries.

```mermaid
sequenceDiagram
    participant User
    participant HexRaysPyTools as "HexRaysPyTools"
    participant chooseTil as "choose_til()"
    participant IDA as "IDA Pro API"
    
    User->>HexRaysPyTools: Request to find structure by size
    HexRaysPyTools->>chooseTil: Call choose_til()
    chooseTil->>IDA: Get idati (local types)
    chooseTil->>IDA: Enumerate base libraries
    chooseTil->>HexRaysPyTools: Display library selection dialog
    User->>HexRaysPyTools: Select library
    HexRaysPyTools->>chooseTil: Process selection
    chooseTil->>IDA: Get ordinal quantity
    alt Ordinals not enabled
        chooseTil->>IDA: Enable library ordinals
        chooseTil->>IDA: Get ordinal quantity again
    end
    chooseTil-->>HexRaysPyTools: Return selected library, max ordinal, and local flag
```

Sources: [HexRaysPyTools/core/type_library.py:39-63]()

### Type Importing Mechanism

The `import_type()` function imports types from external libraries into the local types database, making them available for use within the IDA database:

```mermaid
flowchart LR
    A["import_type(library, name)"] --> B{"Is external library?"}
    B -->|"Yes"| C["Get current ordinal count"]
    C --> D["Call idaapi.import_type()"]
    D --> E{"Import successful?"}
    E -->|"Yes"| F["Return new ordinal"]
    E -->|"No"| G["Return None"]
    B -->|"No"| G
```

Sources: [HexRaysPyTools/core/type_library.py:66-71]()

### Ordinal Enablement

The subsystem includes a platform-specific function `_enable_library_ordinals()` that enables ordinal access for a specified library using native IDA API calls through ctypes:

```mermaid
flowchart TD
    A["_enable_library_ordinals(library_num)"] --> B{"Determine platform"}
    B -->|"Windows"| C["Load ida.dll/ida64.dll"]
    B -->|"Linux"| D["Load libida.so/libida64.so"]
    B -->|"macOS"| E["Load libida.dylib/libida64.dylib"]
    C --> F["Call enable_numbered_types()"]
    D --> F
    E --> F
```

Sources: [HexRaysPyTools/core/type_library.py:22-36]()

## Integration with User Interface

The type library integration seamlessly connects to HexRaysPyTools' user interface through context menu actions:

### Structure Lookup by Size

The "Structures with this size" action (`GetStructureBySize` class) integrates with the decompiler interface to:

1. Extract the numeric value from a selected constant in pseudocode
2. Allow the user to search for structures matching that size
3. Apply the selected structure type to the numeric constant in the decompiler view

```mermaid
sequenceDiagram
    participant User
    participant GetStructureBySize as "GetStructureBySize"
    participant chooseStructBySize as "_choose_structure_by_size()"
    participant chooseTil as "choose_til()"
    participant IDA as "IDA Pro API"
    
    User->>GetStructureBySize: Right-click on number
    GetStructureBySize->>GetStructureBySize: Check if item is numeric constant
    GetStructureBySize->>chooseStructBySize: Call with number value
    chooseStructBySize->>chooseTil: Select type library
    chooseStructBySize->>IDA: Search structures by size
    chooseStructBySize->>User: Display matching structures
    User->>chooseStructBySize: Select structure
    chooseStructBySize-->>GetStructureBySize: Return selected ordinal
    GetStructureBySize->>IDA: Create number_format_t
    GetStructureBySize->>IDA: Set type_name from ordinal
    GetStructureBySize->>IDA: Apply to pseudocode
    GetStructureBySize->>IDA: Refresh view
```

Sources: [HexRaysPyTools/callbacks/structs_by_size.py:8-76]()

## Usage Example: Finding Structures by Size

When a user right-clicks on a numeric constant in decompiled code and selects "Structures with this size", the following process takes place:

1. The `GetStructureBySize` action's `check()` method verifies the item is a numeric expression
2. The `activate()` method extracts the numeric value
3. `_choose_structure_by_size()` is called to:
   - Prompt the user to select a type library via `choose_til()`
   - Scan the selected library for structures matching the size
   - Present matching structures in a selection dialog
4. If a structure is selected, it's either imported (if from an external library) or used directly (if local)
5. A number format is created and applied to the constant, associating it with the structure type
6. The decompiler view is refreshed to display the type information

This feature assists in identifying potential structure types when only size information is available, such as in allocation patterns like `malloc(sizeof(SomeStruct))`.

```
Example code transformation:
Before: some_ptr = malloc(0x28);
After:  some_ptr = malloc(sizeof(SomeStruct_t));
```

Sources: [HexRaysPyTools/callbacks/structs_by_size.py:35-75]()

## Table of Type Library Functions

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `choose_til()` | Presents a dialog for selecting a type library | None | Tuple: (selected_library, max_ordinal, is_local_type) or None |
| `import_type()` | Imports a type from external library to local types | library, name | New ordinal number or None |
| `_enable_library_ordinals()` | Enables ordinal access for a library | library_num | None |
| `_choose_structure_by_size()` | Finds structures with a specific size | size | Ordinal of selected type or None |

Sources: [HexRaysPyTools/core/type_library.py:22-71](), [HexRaysPyTools/callbacks/structs_by_size.py:8-32]()

## Integration with Other Subsystems

The Type Library Integration subsystem interacts with other parts of HexRaysPyTools:

1. **Structure Cross-References** - When structure types are applied, the Field Xrefs feature can be used to locate references to specific structure fields
2. **Variable Scanner** - Structure types applied through the Type Library Integration can be further analyzed by the Variable Scanner
3. **Temporary Structure System** - Types from libraries can be used as building blocks for constructing temporary structures

For more information about these related systems, see:
- [Structure Reconstruction](#3)
- [Variable Scanning](#3.2)
- [Field Cross-References](#3.3)

Sources: [HexRaysPyTools/callbacks/struct_xref_representation.py:9-52]()

## Limitations and Considerations

1. Type libraries must be loaded in IDA Pro before they can be used by HexRaysPyTools
2. Structure search is based on exact size matching, which may not find all relevant structures
3. Platform-specific code is used to enable ordinals, which may need updates for different IDA versions
4. Type application only works on numeric constants, not on expressions or variables

---

# Page: Extending HexRaysPyTools

# Extending HexRaysPyTools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/api.py](HexRaysPyTools/api.py)
- [HexRaysPyTools/callbacks/__init__.py](HexRaysPyTools/callbacks/__init__.py)
- [HexRaysPyTools/callbacks/actions.py](HexRaysPyTools/callbacks/actions.py)
- [HexRaysPyTools/callbacks/form_requests.py](HexRaysPyTools/callbacks/form_requests.py)
- [HexRaysPyTools/callbacks/guess_allocation.py](HexRaysPyTools/callbacks/guess_allocation.py)
- [HexRaysPyTools/callbacks/virtual_table_creation.py](HexRaysPyTools/callbacks/virtual_table_creation.py)

</details>



## Introduction

This page provides technical documentation for developers who want to extend HexRaysPyTools with new functionality. HexRaysPyTools is designed with extensibility in mind, offering several systems for adding new features without modifying the core codebase. This document focuses on the extension architecture, action system, callback system, and patterns for traversing and analyzing decompiler output.

For information about using the existing features of HexRaysPyTools, see [Overview](#1).

Sources: [HexRaysPyTools/callbacks/__init__.py:1-17]()

## Extension Architecture Overview

HexRaysPyTools provides several mechanisms for extending functionality:

1. **Action System**: Integrates with IDA Pro's action framework to add new menu items and keyboard shortcuts
2. **Callback System**: Hooks into Hex-Rays decompiler events to perform custom operations
3. **Visitor Pattern**: Provides traversal mechanisms for analyzing decompiled code
4. **API Classes**: Offers utility classes for structure and class reconstruction

The following diagram illustrates the extension architecture:

```mermaid
flowchart TD
    subgraph "Extension Architecture"
        A["ActionManager"] --> B["Action Registration"]
        A --> C["Popup Menu Integration"]
        
        D["CallbackManager"] --> E["Hex-Rays Events"]
        D --> F["IDA Events"]
        
        G["Visitor Classes"] --> H["Code Traversal"]
        G --> I["Object Analysis"]
        
        J["API Classes"] --> K["Structure Creation"]
        J --> L["Class Reconstruction"]
    end
    
    subgraph "Extension Points"
        M["New Actions"]
        N["Custom Callbacks"]
        O["Specialized Visitors"]
        P["New UI Components"]
    end
    
    B --> M
    C --> M
    E --> N
    F --> N
    H --> O
    I --> O
    K --> P
    L --> P
```

Sources: [HexRaysPyTools/callbacks/actions.py:1-92](), [HexRaysPyTools/callbacks/__init__.py:1-17]()

## Action System

The action system allows developers to add new menu items and keyboard shortcuts to IDA Pro's interface. Actions are registered with IDA Pro's action service and can appear in popup menus or be triggered via hotkeys.

### Action Classes Hierarchy

```mermaid
classDiagram
    class idaapi_action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class Action {
        +String name
        +String description
        +String hotkey
        +activate(ctx)
        +update(ctx)
    }
    
    class HexRaysPopupAction {
        +activate(ctx)
        +check(hx_view)
        +update(ctx)
    }
    
    idaapi_action_handler_t <|-- Action
    Action <|-- HexRaysPopupAction
```

### Creating a New Action

To create a new action:

1. Subclass `Action` or `HexRaysPopupAction`
2. Implement the required methods
3. Register the action with the `action_manager`

The key methods to implement are:

- `activate(ctx)`: Executed when the action is triggered
- `update(ctx)`: Determines whether the action should be enabled
- `check(hx_view)`: For popup actions, determines whether to show the action in the context menu

Example from the codebase:

```
class CreateVtable(actions.Action):
    description = "Create Virtual Table"
    hotkey = "V"

    def __init__(self):
        super(CreateVtable, self).__init__()

    @staticmethod
    def check(ea):
        return ea != idaapi.BADADDR and VirtualTable.check_address(ea)

    def activate(self, ctx):
        ea = ctx.cur_ea
        if self.check(ea):
            vtable = VirtualTable(0, ea)
            vtable.import_to_structures(True)

    def update(self, ctx):
        if ctx.widget_type == idaapi.BWN_DISASM:
            if self.check(ctx.cur_ea):
                idaapi.attach_action_to_popup(ctx.widget, None, self.name)
                return idaapi.AST_ENABLE
            idaapi.detach_action_from_popup(ctx.widget, self.name)
            return idaapi.AST_DISABLE
        return idaapi.AST_DISABLE_FOR_WIDGET
```

Sources: [HexRaysPyTools/callbacks/actions.py:6-92](), [HexRaysPyTools/callbacks/virtual_table_creation.py:1-35]()

## Callback System

The callback system allows hooking into Hex-Rays decompiler events and IDA Pro events. This enables execution of custom code in response to user actions or system events.

### Callback Architecture

```mermaid
flowchart TD
    subgraph "Callback System"
        A["CallbackManager"] --> B["register()"]
        A --> C["unregister()"]
        A --> D["handle_event()"]
        
        E["HexRaysEventHandler"] --> F["handle()"]
        
        G["HexRaysPopupRequestHandler"] --> H["handle()"]
    end
    
    I["Hex-Rays Event"] --> D
    D --> F
    
    J["Popup Menu Event"] --> D
    D --> H
```

### Event Types

HexRaysPyTools primarily hooks into these Hex-Rays events:

- `hxe_populating_popup`: When right-click menu is being populated
- `hxe_maturity`: When decompilation reaches a certain stage
- Other events defined in `idaapi.hxe_*` constants

### Creating a Custom Handler

To create a custom event handler:

1. Subclass `HexRaysEventHandler`
2. Implement the `handle(event, *args)` method
3. Register the handler with `hx_callback_manager`

Example from the codebase:

```
class HexRaysPopupRequestHandler(HexRaysEventHandler):
    """
    This is wrapper around HexRaysPopupAction which allows to dynamically decide whether to add Action to popup
    menu or not.
    Register this in CallbackManager.
    """
    def __init__(self, action):
        super(HexRaysPopupRequestHandler, self).__init__()
        self.__action = action

    def handle(self, event, *args):
        form, popup, hx_view = args
        if self.__action.check(hx_view):
            idaapi.attach_action_to_popup(form, popup, self.__action.name, None)
        return 0
```

Sources: [HexRaysPyTools/callbacks/actions.py:78-92]()

## Visitor Pattern for Code Traversal

HexRaysPyTools provides a set of visitor classes for traversing and analyzing decompiled code (ctree). These visitors make it easier to find and manipulate code patterns.

### Visitor Classes Hierarchy

```mermaid
classDiagram
    class idaapi_ctree_parentee_t {
        +apply_to(item, parent)
        +visit_expr(cexpr)
        +leave_expr(cexpr)
    }
    
    class ObjectVisitor {
        +process()
        +set_callbacks()
        +_manipulate(cexpr, obj)
    }
    
    class ObjectDownwardsVisitor {
        +visit_expr(cexpr)
        +leave_expr(cexpr)
    }
    
    class ObjectUpwardsVisitor {
        +visit_expr(cexpr)
        +leave_expr(cexpr)
        +process()
    }
    
    class RecursiveObjectVisitor {
        +process()
        +_recursive_process()
        +_check_call(cexpr)
    }
    
    class RecursiveObjectDownwardsVisitor {
        +_check_call(cexpr)
        +_recursive_process()
    }
    
    class RecursiveObjectUpwardsVisitor {
        +_check_call(cexpr)
        +_recursive_process()
    }
    
    idaapi_ctree_parentee_t <|-- ObjectVisitor
    ObjectVisitor <|-- ObjectDownwardsVisitor
    ObjectVisitor <|-- ObjectUpwardsVisitor
    ObjectVisitor <|-- RecursiveObjectVisitor
    RecursiveObjectVisitor <|-- RecursiveObjectDownwardsVisitor
    RecursiveObjectVisitor <|-- RecursiveObjectUpwardsVisitor
```

### Visitor Types

- **ObjectVisitor**: Base class for traversing ctree
- **ObjectDownwardsVisitor**: Traverses assignments to track where values go
- **ObjectUpwardsVisitor**: Traverses assignments to track where values come from
- **RecursiveObjectVisitor**: Follows cross-function boundaries
- **RecursiveObjectDownwardsVisitor**: Follows values across function calls
- **RecursiveObjectUpwardsVisitor**: Follows values through call chains

### Creating a Custom Visitor

To create a custom visitor:

1. Subclass one of the visitor classes
2. Override the `_manipulate(cexpr, obj)` method
3. Optionally override other methods like `process()`, `visit_expr()`, etc.

Example from the codebase:

```
class _GuessAllocationVisitor(api.RecursiveObjectUpwardsVisitor):
    def __init__(self, cfunc, obj):
        super(_GuessAllocationVisitor, self).__init__(cfunc, obj, skip_after_object=True)
        self._data = []

    def _manipulate(self, cexpr, obj):
        if obj.id == api.SO_LOCAL_VARIABLE:
            parent = self.parent_expr()
            if parent.op == idaapi.cot_asg:
                alloc_obj = api.MemoryAllocationObject.create(self._cfunc, self.parent_expr().y)
                if alloc_obj:
                    self._data.append([alloc_obj.ea, obj.name, self._get_line(), "HEAP"])
            elif self.parent_expr().op == idaapi.cot_ref:
                self._data.append([helper.find_asm_address(cexpr, self.parents), obj.name, self._get_line(), "STACK"])
        elif obj.id == api.SO_GLOBAL_OBJECT:
            self._data.append([helper.find_asm_address(cexpr, self.parents), obj.name, self._get_line(), "GLOBAL"])

    def _finish(self):
        chooser = _StructAllocChoose(self._data)
        chooser.Show(False)
```

Sources: [HexRaysPyTools/api.py:211-580](), [HexRaysPyTools/callbacks/guess_allocation.py:24-44]()

## Creating UI Components

HexRaysPyTools provides mechanisms for creating custom UI components, such as dialogs, choosers, and forms.

### Common UI Components

- **Choose Dialogs**: For displaying lists of items
- **Forms**: For user input and displaying data
- **Graph Views**: For visualizing relationships

### UI Component Creation Process

```mermaid
sequenceDiagram
    participant A as "Developer Code"
    participant B as "Action Class"
    participant C as "Form/Dialog Class"
    participant D as "IDA Pro UI"
    
    A->>B: Register action
    B->>A: Action triggered
    A->>C: Create form/dialog
    C->>D: Show()
    D->>C: User interaction
    C->>A: Process result
```

Example from the codebase:

```
class ShowStructureBuilder(actions.HexRaysPopupAction):
    description = "Show Structure Builder"
    hotkey = "Alt+F8"

    def __init__(self):
        super(ShowStructureBuilder, self).__init__()

    def check(self, hx_view):
        return True

    def activate(self, ctx):
        tform = idaapi.find_widget("Structure Builder")
        if tform:
            idaapi.activate_widget(tform, True)
        else:
            StructureBuilder(cache.temporary_structure).Show()

    def update(self, ctx):
        return idaapi.AST_ENABLE_ALWAYS
```

Sources: [HexRaysPyTools/callbacks/form_requests.py:63-84]()

## Extension Workflow

The following diagram illustrates the complete workflow for extending HexRaysPyTools with a new feature:

```mermaid
flowchart TD
    A["1. Create Action Class"] --> B["2. Implement Activation Logic"]
    B --> C["3. Register with ActionManager"]
    
    D["1. Create Event Handler"] --> E["2. Implement Handle Method"]
    E --> F["3. Register with CallbackManager"]
    
    G["1. Create Visitor Class"] --> H["2. Implement Manipulation Logic"]
    H --> I["3. Create Action to Launch Visitor"]
    
    J["1. Define UI Component"] --> K["2. Connect to Data Model"]
    K --> L["3. Create Action to Show UI"]
    
    subgraph "Extension Types"
        A
        D
        G
        J
    end
    
    subgraph "Implementation"
        B
        E
        H
        K
    end
    
    subgraph "Registration"
        C
        F
        I
        L
    end
```

### Typical Extension Implementation Steps

1. **Identify the extension point**:
   - Menu action
   - Context menu
   - Keyboard shortcut
   - Automatic analysis
   
2. **Choose the appropriate class to extend**:
   - `Action` or `HexRaysPopupAction` for UI interactions
   - `HexRaysEventHandler` for event responses
   - One of the visitor classes for code analysis
   
3. **Implement the required methods**:
   - `activate()` for actions
   - `handle()` for event handlers
   - `_manipulate()` for visitors
   
4. **Register with the appropriate manager**:
   - `action_manager.register(your_action)`
   - `hx_callback_manager.register(event_type, your_handler)`

5. **Test your extension**

Sources: [HexRaysPyTools/callbacks/actions.py:6-92](), [HexRaysPyTools/callbacks/form_requests.py:10-84](), [HexRaysPyTools/callbacks/guess_allocation.py:46-65]()

## Complete Extension Example

The table below outlines the components you would typically create for a new feature:

| Component | Purpose | Base Class | Key Methods |
|-----------|---------|------------|-------------|
| Action | UI entry point | `HexRaysPopupAction` | `activate()`, `check()` |
| Visitor | Code analysis | `RecursiveObjectDownwardsVisitor` | `_manipulate()`, `_finish()` |
| UI Component | Result display | `MyChoose` or `Form` | `OnGetLine()`, `OnSelectLine()` |

The `guess_allocation.py` file provides a complete example of this pattern:

1. `GuessAllocation` class (action)
2. `_GuessAllocationVisitor` class (visitor)
3. `_StructAllocChoose` class (UI component)

When the user triggers the action, the visitor analyzes the code and populates data, which is then displayed in the chooser dialog.

Sources: [HexRaysPyTools/callbacks/guess_allocation.py:1-65]()

## Best Practices

1. **Use existing abstractions**:
   - Use the visitor pattern for code traversal
   - Use the action system for UI integration
   - Use the callback system for event handling

2. **Maintain separation of concerns**:
   - Actions should handle user interaction
   - Visitors should handle code analysis
   - UI components should handle data display

3. **Leverage the API**:
   - Use the `ScanObject` hierarchy for type information
   - Use the helper functions for common operations

4. **Follow naming conventions**:
   - Actions should have descriptive names
   - Include a clear description and hotkey if applicable
   - Use consistent class naming

5. **Handle errors gracefully**:
   - Check for `None` values
   - Validate input before processing
   - Provide feedback to the user

Sources: [HexRaysPyTools/api.py:13-185](), [HexRaysPyTools/callbacks/virtual_table_creation.py:1-35]()

## Related Pages

- [Callback System](#8.1) - Detailed information about the callback system
- [Action Management](#8.2) - Detailed information about the action system
- [Structure Reconstruction](#3) - Learn about the structure reconstruction system
- [Class Reconstruction](#4) - Learn about the class reconstruction system

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/__init__.py](HexRaysPyTools/callbacks/__init__.py)
- [HexRaysPyTools/callbacks/form_requests.py](HexRaysPyTools/callbacks/form_requests.py)
- [HexRaysPyTools/callbacks/virtual_table_creation.py](HexRaysPyTools/callbacks/virtual_table_creation.py)

</details>



This document explains the Callback System in HexRaysPyTools, a framework that handles interactions between IDA Pro, the Hex-Rays decompiler, and the plugin's functionality. The system enables HexRaysPyTools to respond to user actions like right-clicks, key presses, and other interface events.

For information about extending the plugin UI with custom actions, see [Action Management](#8.2).

## Purpose

The Callback System serves as the interface layer between IDA Pro/Hex-Rays events and HexRaysPyTools functionality. It provides a structured way to:

1. Register callback functions that respond to specific IDA/Hex-Rays events
2. Define actions that can be triggered via context menus, keyboard shortcuts, or other UI elements
3. Create UI integrations like popups and menu items
4. Control when specific features are available based on context

## Architecture

The Callback System is organized as a collection of callback modules, each implementing specific functionality triggered by different types of events.

```mermaid
graph TD
    A["IDA Pro / Hex-Rays Events"] --> B["Callback Manager"]
    B --> C1["Form Requests"]
    B --> C2["Virtual Table Creation"]
    B --> C3["Variable Renaming"]
    B --> C4["Structure Scanning"]
    B --> C5["If Statement Handling"]
    B --> C6["Negative Offsets"]
    
    C1 --> D["HexRaysPyTools Core Functionality"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
```

**Diagram: Callback System Architecture**

Sources: [HexRaysPyTools/callbacks/__init__.py:1-16]()

## Callback Types

The Callback System includes several specialized callback types, each designed to handle specific aspects of IDA Pro and Hex-Rays functionality:

| Callback Type | Purpose | Example |
|---------------|---------|---------|
| Form Requests | Opens and manages UI forms and views | Structure Builder, Class Viewer |
| Virtual Table Creation | Handles creation of virtual tables | Creating vtables from disassembly |
| Renaming | Manages variable and function renaming | Propagating field names |
| Scanners | Analyzes variables and structures | Scanning variables for type info |
| Struct Xrefs | Collects and displays structure references | Finding structure field usage |
| If Statement Handling | Restructures if statements | Swapping then/else branches |
| Negative Offsets | Handles negative offsets in structures | CONTAINING_RECORD patterns |

Sources: [HexRaysPyTools/callbacks/__init__.py:1-16]()

## Action System Implementation

The Action System forms the foundation of the Callback System. Each callback implementation extends a base Action class and defines when and how it should be activated.

```mermaid
classDiagram
    class Action {
        +description: string
        +hotkey: string
        +activate(ctx)
        +update(ctx)
    }
    
    class HexRaysPopupAction {
        +check(hx_view)
    }
    
    class ShowStructureBuilder {
        +description: "Show Structure Builder"
        +hotkey: "Alt+F8"
        +check(hx_view)
        +activate(ctx)
        +update(ctx)
    }
    
    class CreateVtable {
        +description: "Create Virtual Table"
        +hotkey: "V"
        +check(ea)
        +activate(ctx)
        +update(ctx)
    }
    
    Action <|-- HexRaysPopupAction
    HexRaysPopupAction <|-- ShowStructureBuilder
    Action <|-- CreateVtable
```

**Diagram: Action Class Hierarchy**

Sources: [HexRaysPyTools/callbacks/form_requests.py:10-84](), [HexRaysPyTools/callbacks/virtual_table_creation.py:7-34]()

### Action Registration

Actions must be registered with the action manager to be available within IDA Pro:

```python
actions.action_manager.register(ShowStructureBuilder())
```

Some actions are also attached to menus:

```python
idaapi.attach_action_to_menu('View/Open subviews/Local types', show_classes.name, idaapi.SETMENU_APP)
```

Sources: [HexRaysPyTools/callbacks/form_requests.py:58-60](), [HexRaysPyTools/callbacks/form_requests.py:84]()

## Form Request Callbacks

Form request callbacks handle the creation and management of UI forms like the Structure Builder, Class Viewer, and Structure Graph.

### Implementation Examples

The `ShowStructureBuilder` class demonstrates a typical form request callback:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Action as "ShowStructureBuilder"
    participant Form as "Structure Builder Form"
    
    User->>IDA: Press Alt+F8 or select from menu
    IDA->>Action: activate(ctx)
    Action->>IDA: find_widget("Structure Builder")
    alt Form already exists
        IDA-->>Action: Return widget handle
        Action->>IDA: activate_widget(widget)
    else Form doesn't exist
        Action->>Form: Create new StructureBuilder
        Form->>IDA: Show()
    end
    IDA-->>User: Display Structure Builder
```

**Diagram: Form Request Callback Flow**

Sources: [HexRaysPyTools/callbacks/form_requests.py:63-84]()

## Virtual Table Creation Callbacks

The Virtual Table Creation callback demonstrates context-sensitive behavior, only activating when the cursor is positioned at a potential virtual table address.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro (Disassembly View)"
    participant Action as "CreateVtable"
    participant VTable as "VirtualTable"
    
    User->>IDA: Right-click at address
    IDA->>Action: update(ctx)
    Action->>Action: check(ctx.cur_ea)
    Action->>VTable: check_address(ea)
    
    alt Valid vtable address
        VTable-->>Action: Return true
        Action->>IDA: attach_action_to_popup(ctx.widget)
        Action-->>IDA: Return AST_ENABLE
        IDA-->>User: Show "Create Virtual Table" in menu
        User->>IDA: Select "Create Virtual Table"
        IDA->>Action: activate(ctx)
        Action->>VTable: Create VirtualTable(0, ea)
        VTable->>VTable: import_to_structures(True)
    else Not a vtable address
        VTable-->>Action: Return false
        Action->>IDA: detach_action_from_popup(ctx.widget)
        Action-->>IDA: Return AST_DISABLE
    end
```

**Diagram: Virtual Table Creation Callback Flow**

Sources: [HexRaysPyTools/callbacks/virtual_table_creation.py:7-34]()

## Creating Custom Callbacks

To create a custom callback in HexRaysPyTools, you need to:

1. Create a new action class that inherits from `actions.Action` or one of its subclasses
2. Implement the required methods (`activate`, `update`, and potentially `check`)
3. Register the action with the action manager

### Base Action Template

```python
class MyCustomAction(actions.Action):
    description = "My Custom Action"
    hotkey = "Alt+X"  # Optional

    def activate(self, ctx):
        # Implement the action logic here
        # ctx contains context information like current address, widget, etc.
        pass

    def update(self, ctx):
        # Determine when this action should be enabled/visible
        if appropriate_condition:
            return idaapi.AST_ENABLE
        return idaapi.AST_DISABLE
```

### Context-Sensitive Actions

For actions that should only appear in specific contexts (like the disassembly view):

```python
def update(self, ctx):
    if ctx.widget_type == idaapi.BWN_DISASM:
        # Only in disassembly view
        if self.check(ctx.cur_ea):
            idaapi.attach_action_to_popup(ctx.widget, None, self.name)
            return idaapi.AST_ENABLE
        idaapi.detach_action_from_popup(ctx.widget, self.name)
    return idaapi.AST_DISABLE_FOR_WIDGET
```

### Hex-Rays Specific Actions

For actions specific to the Hex-Rays decompiler view:

```python
class MyHexRaysAction(actions.HexRaysPopupAction):
    description = "My Hex-Rays Action"
    
    def check(self, hx_view):
        # Check if applicable in current decompiler view
        return True
        
    def activate(self, ctx):
        # Implement action logic
        pass
```

## Callback Registration Flow

When HexRaysPyTools initializes, it registers all the callback actions with IDA Pro through the action manager. The registration process connects HexRaysPyTools callbacks to IDA Pro events.

```mermaid
sequenceDiagram
    participant Plugin as "HexRaysPyTools"
    participant ActionMgr as "Action Manager"
    participant CallbackMgr as "Callback Manager"
    participant IDA as "IDA Pro"
    
    Plugin->>ActionMgr: initialize()
    Plugin->>CallbackMgr: initialize()
    
    CallbackMgr->>ActionMgr: register ShowClasses()
    ActionMgr->>IDA: register_action(ShowClasses)
    CallbackMgr->>IDA: attach_action_to_menu('View/Open subviews/Local types', ShowClasses)
    
    CallbackMgr->>ActionMgr: register ShowStructureBuilder()
    ActionMgr->>IDA: register_action(ShowStructureBuilder)
    
    CallbackMgr->>ActionMgr: register CreateVtable()
    ActionMgr->>IDA: register_action(CreateVtable)
    
    Note over Plugin,IDA: Additional callbacks registered...
```

**Diagram: Callback Registration Process**

Sources: [HexRaysPyTools/callbacks/form_requests.py:58-60](), [HexRaysPyTools/callbacks/form_requests.py:84](), [HexRaysPyTools/callbacks/virtual_table_creation.py:34]()

## Best Practices

When extending the Callback System with new callbacks:

1. **Follow existing patterns**: Study existing callback implementations for similar functionality
2. **Use descriptive names and documentation**: Make your callback's purpose clear
3. **Implement context checking**: Ensure your callback is only active in appropriate contexts
4. **Register at initialization**: Register callbacks during plugin initialization
5. **Clean up on termination**: Detach actions when the plugin terminates
6. **Use hotkeys sparingly**: Only assign hotkeys to frequently used actions

## Conclusion

The Callback System provides a flexible framework for extending IDA Pro and Hex-Rays functionality through HexRaysPyTools. By understanding and using this system, you can add new features that integrate seamlessly with the IDA Pro interface and respond appropriately to user actions.

---

# Page: Action Management

# Action Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/callbacks/actions.py](HexRaysPyTools/callbacks/actions.py)

</details>



## Purpose and Scope

The Action Management system in HexRaysPyTools provides a framework for registering and handling user interface actions within IDA Pro and the Hex-Rays decompiler. This system enables plugin developers to create, register, and manage custom actions that can be triggered via context menus, hotkeys, or other UI interactions. This document covers the Action Management architecture, components, and usage patterns for developers looking to extend HexRaysPyTools with new functionality.

For information about how these actions interact with IDA Pro and Hex-Rays events, see the [Callback System](#8.1).

## Action Management Architecture

The Action Management system is designed to simplify the process of creating and registering actions with IDA Pro while integrating them with the Hex-Rays decompiler interface. The system consists of three main components:

1. **ActionManager**: Centralized registry for all actions
2. **Action Classes**: Base classes that developers extend to create custom actions
3. **Event Handlers**: Handlers that connect actions to UI events

```mermaid
classDiagram
    class ActionManager {
        -__actions: list
        +register(action)
        +initialize()
        +finalize()
    }
    
    class Action {
        +description: str
        +hotkey: str
        +name: property
        +activate(ctx)
        +update(ctx)
    }
    
    class HexRaysPopupAction {
        +activate(ctx)
        +check(hx_view)
        +update(ctx)
    }
    
    class HexRaysPopupRequestHandler {
        -__action: HexRaysPopupAction
        +handle(event, *args)
    }
    
    class HexRaysEventHandler {
        +handle(event, *args)
    }
    
    ActionManager -- Action : registers
    Action <|-- HexRaysPopupAction : extends
    HexRaysEventHandler <|-- HexRaysPopupRequestHandler : extends
    HexRaysPopupRequestHandler -- HexRaysPopupAction : wraps
```

Sources: [HexRaysPyTools/callbacks/actions.py:6-93]()

## The Action Manager

The `ActionManager` class serves as a central registry for all actions in HexRaysPyTools. It maintains a list of registered actions and handles their registration with IDA Pro and cleanup when the plugin is unloaded.

### Key Methods

| Method | Purpose |
|--------|---------|
| `register(action)` | Registers an action with IDA Pro and the internal registry |
| `initialize()` | Called during plugin initialization (currently empty) |
| `finalize()` | Unregisters all actions when the plugin is unloaded |

The `action_manager` is a singleton instance of `ActionManager` that is used throughout the plugin.

Sources: [HexRaysPyTools/callbacks/actions.py:6-26]()

## Action Classes

HexRaysPyTools provides two base action classes that developers can extend to create custom actions:

### Base Action Class

The `Action` class is a wrapper around IDA Pro's `idaapi.action_handler_t` that adds convenience features:

- Automatic name generation based on the class name
- Simplified registration through the ActionManager
- Abstract methods for handling activation and update events

```python
class MyCustomAction(Action):
    description = "Description shown in UI"
    hotkey = "Ctrl+Alt+X"  # Optional hotkey

    def activate(self, ctx):
        # Implement action logic here
        return 1  # Return 1 to indicate success

    def update(self, ctx):
        return idaapi.AST_ENABLE_ALWAYS  # Always enable this action
```

Sources: [HexRaysPyTools/callbacks/actions.py:29-49]()

### Hex-Rays Popup Actions

The `HexRaysPopupAction` class extends `Action` for creating context menu items in the Hex-Rays decompiler window:

- Adds a `check` method that determines if the action should appear in the context menu
- Automatically enables the action only in the decompiler window
- Can be triggered by hotkeys without right-clicking

```python
class MyDecompilerAction(HexRaysPopupAction):
    description = "Action in decompiler window"
    hotkey = "Ctrl+Alt+Y"  # Optional hotkey

    def activate(self, ctx):
        # Implement action logic here
        return 1

    def check(self, hx_view):
        # Determine if action should appear in context menu
        # Return True to show action, False to hide it
        return True
```

Sources: [HexRaysPyTools/callbacks/actions.py:52-76]()

## Action Registration Flow

The following diagram illustrates how actions are registered and integrated with the UI:

```mermaid
sequenceDiagram
    participant Plugin as "HexRaysPyTools Plugin"
    participant Manager as "action_manager"
    participant IDA as "IDA Pro API"
    participant Callbacks as "HX Callback Manager"
    participant Handler as "HexRaysPopupRequestHandler"
    
    Plugin->>Manager: register(action)
    Manager->>Manager: __actions.append(action)
    Manager->>IDA: register_action(action_desc_t)
    
    alt is HexRaysPopupAction
        Manager->>Handler: create HexRaysPopupRequestHandler(action)
        Manager->>Callbacks: register(hxe_populating_popup, handler)
    end
    
    Note over IDA: Later, when IDA shows popup menu
    IDA->>Callbacks: trigger hxe_populating_popup
    Callbacks->>Handler: handle(event, form, popup, hx_view)
    Handler->>action: check(hx_view)
    
    alt check returns True
        Handler->>IDA: attach_action_to_popup(form, popup, action.name)
    end
    
    Note over IDA: When user clicks menu item
    IDA->>action: activate(ctx)
```

Sources: [HexRaysPyTools/callbacks/actions.py:10-16](), [HexRaysPyTools/callbacks/actions.py:78-92]()

## Popup Request Handling

The `HexRaysPopupRequestHandler` class connects `HexRaysPopupAction` instances to the Hex-Rays decompiler's context menu system:

1. It's registered with the `hxe_populating_popup` event through the Callback System
2. When a context menu is displayed, it checks if its associated action should be shown
3. If the check passes, it attaches the action to the popup menu

This on-demand mechanism ensures that context menu actions only appear when they're relevant to the current selection or context.

```mermaid
flowchart TD
    A["Right-click in Decompiler"] --> B["Hex-Rays fires hxe_populating_popup event"]
    B --> C["HexRaysPopupRequestHandler.handle() called"]
    C --> D{"Action.check(hx_view)"}
    D -->|"True"| E["Attach action to popup menu"]
    D -->|"False"| F["Do nothing (action not shown)"]
    E --> G["User clicks on menu item"]
    G --> H["Action.activate(ctx) called"]
    H --> I["Action performs its operation"]
```

Sources: [HexRaysPyTools/callbacks/actions.py:78-92]()

## Creating Custom Actions

To create a custom action in HexRaysPyTools, follow these steps:

1. **Create an Action class**:
   - Inherit from `Action` or `HexRaysPopupAction`
   - Define `description` and optional `hotkey`
   - Implement required methods

2. **Register with the Action Manager**:
   - Create an instance of your action class
   - Call `action_manager.register(your_action_instance)`

3. **Implement action logic**:
   - For basic actions, override `activate()` and `update()`
   - For popup actions, also override `check()` to control when the action appears

### Action Lifecycle

| Method | When Called | Purpose |
|--------|-------------|---------|
| `check(hx_view)` | When right-clicking in decompiler | Determines if action should appear in the menu |
| `update(ctx)` | When UI updates | Determines if action should be enabled or disabled |
| `activate(ctx)` | When user selects the action | Executes the action's logic |

Sources: [HexRaysPyTools/callbacks/actions.py:29-76]()

## Integration with Callback System

The Action Management system integrates tightly with the Callback System (see [Callback System](#8.1)). When a `HexRaysPopupAction` is registered, a corresponding `HexRaysPopupRequestHandler` is created and registered with the callback manager for the `hxe_populating_popup` event.

```mermaid
classDiagram
    class action_manager {
        +register(action)
    }
    
    class hx_callback_manager {
        +register(event_type, handler)
    }
    
    class HexRaysPopupAction {
        +check(hx_view)
        +activate(ctx)
    }
    
    class HexRaysPopupRequestHandler {
        -__action: HexRaysPopupAction
        +handle(event, *args)
    }
    
    class HexRaysEventHandler {
        +handle(event, *args)
    }
    
    action_manager --> HexRaysPopupAction : registers
    action_manager --> hx_callback_manager : uses
    action_manager --> HexRaysPopupRequestHandler : creates
    hx_callback_manager --> HexRaysEventHandler : registers
    HexRaysEventHandler <|-- HexRaysPopupRequestHandler : extends
    HexRaysPopupRequestHandler --> HexRaysPopupAction : wraps
```

This integration enables actions to be added to the context menu dynamically based on the current state of the decompiler and the selection.

Sources: [HexRaysPyTools/callbacks/actions.py:10-16](), [HexRaysPyTools/callbacks/actions.py:78-92]()

## Best Practices for Custom Actions

When creating custom actions for HexRaysPyTools, consider these best practices:

1. **Action Names**: Names are automatically derived from class names, so use descriptive class names
2. **Specific Checks**: Make your `check()` method as specific as possible to avoid cluttering the context menu
3. **Thorough Context Validation**: Always validate the context in your `activate()` method, even if you perform checks in `check()`
4. **Hotkey Conflicts**: Be mindful of potential hotkey conflicts with IDA Pro or other plugins
5. **Error Handling**: Implement proper error handling to prevent crashes during action execution

## Summary

The Action Management system in HexRaysPyTools provides a structured way to create, register, and handle user interface actions. By extending the base action classes and registering them with the action manager, developers can add new functionality to the plugin that integrates seamlessly with IDA Pro and the Hex-Rays decompiler.

This system offers several advantages:
- Simplified action registration and management
- Integration with the decompiler's context menu
- Support for hotkeys
- Automatic cleanup when the plugin unloads

For developers creating extensions to HexRaysPyTools, the Action Management system offers a clean API for adding new user interface elements and functionality.

---

# Page: Configuration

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