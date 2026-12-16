<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 2 Architecture · fetched 2026-11-16 -->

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

