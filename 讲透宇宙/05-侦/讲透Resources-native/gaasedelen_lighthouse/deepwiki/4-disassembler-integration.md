<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lighthouse · page 4 Disassembler Integration · fetched 2026-11-16 -->

# Disassembler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/integration/core.py](plugins/lighthouse/integration/core.py)
- [plugins/lighthouse/integration/ida_loader.py](plugins/lighthouse/integration/ida_loader.py)

</details>



This document provides an overview of how Lighthouse integrates with different disassemblers. It explains the architecture that allows Lighthouse to function across multiple reverse engineering platforms while maintaining consistent functionality. For specific details about integration with individual disassemblers, see [IDA Pro Integration](#4.1) and [Binary Ninja Integration](#4.2).

## 1. Integration Architecture

Lighthouse employs an abstraction layer to support multiple disassemblers while maintaining a consistent core codebase. This architecture follows the Adapter pattern, where a common interface defines the required interactions with any supported disassembler.

### Abstract Integration Framework

```mermaid
classDiagram
    class "LighthouseCore" {
        <<abstract>>
        +load()
        +unload()
        +get_context(dctx)
        -_install_ui()
        -_uninstall_ui()
        -_install_load_file()* 
        -_install_load_batch()* 
        -_install_open_coverage_xref()* 
        -_install_open_coverage_overview()* 
    }
    class "LighthouseIDA" {
        +get_context(dctx)
        -_install_load_file()
        -_install_load_batch()
        -_install_open_coverage_xref()
        -_install_open_coverage_overview()
    }
    class "LighthouseBinja" {
        +get_context(dctx)
        -_install_load_file()
        -_install_load_batch()
        -_install_open_coverage_xref()
        -_install_open_coverage_overview()
    }
    
    "LighthouseCore" <|-- "LighthouseIDA"
    "LighthouseCore" <|-- "LighthouseBinja"
    
    note for "LighthouseCore" "Abstract base class that defines the integration interface"
    note for "LighthouseIDA" "IDA Pro-specific implementation"
    note for "LighthouseBinja" "Binary Ninja-specific implementation"
```

Sources: [plugins/lighthouse/integration/core.py:21-156]()

The integration architecture centers around the `LighthouseCore` abstract base class, which defines a common interface that all disassembler-specific implementations must satisfy. This class handles common functionality but delegates disassembler-specific operations to abstract methods (marked with *) that must be implemented by subclasses.

## 2. Integration Components

The disassembler integration consists of several key components:

### 2.1 Loading and Unloading

Each disassembler integration must implement a way to load and unload the plugin. The loading process involves:

1. Initializing plugin state
2. Setting up the UI integration 
3. Establishing database access
4. Creating entry points for headless/terminal access

Similarly, unloading requires:
1. Removing UI integrations
2. Cleaning up any plugin resources
3. Terminating active contexts (stopping threads, cleaning up Qt state)

```mermaid
sequenceDiagram
    participant "Disassembler" as D
    participant "Plugin Loader" as P
    participant "LighthouseCore" as LC
    participant "UI Components" as UI
    
    D->>P: initialize plugin
    P->>LC: load()
    LC->>LC: initialize state
    LC->>UI: install UI components
    LC->>D: register capabilities
    
    Note over D,UI: Plugin running...
    
    D->>P: terminate plugin
    P->>LC: unload()
    LC->>UI: uninstall UI components
    LC->>LC: terminate contexts
```

Sources: [plugins/lighthouse/integration/core.py:36-81](), [plugins/lighthouse/integration/ida_loader.py:31-93]()

### 2.2 UI Integration Points

Lighthouse integrates with the disassembler's UI through several key points:

| Integration Point | Purpose | Method |
|-------------------|---------|--------|
| Load File Menu | Allows users to load individual coverage files | `_install_load_file()` |
| Load Batch Menu | Allows users to load and aggregate multiple coverage files | `_install_load_batch()` |
| Coverage Xref | Adds a context menu to see which coverage files include a specific address | `_install_open_coverage_xref()` |
| Coverage Overview | Adds a menu entry to open the coverage overview window | `_install_open_coverage_overview()` |

Sources: [plugins/lighthouse/integration/core.py:109-181]()

### 2.3 Context Management

Each disassembler may support multiple open databases simultaneously. Lighthouse tracks these through context objects:

```mermaid
graph TD
    subgraph "Context Management"
        LC["LighthouseCore"]
        LC -->|"maintains"| CM["lighthouse_contexts dictionary"]
        CM -->|"maps"| DCTX["Database Context"]
        CM -->|"to"| LCTX["Lighthouse Context"]
        
        LCTX -->|"contains"| DIR["CoverageDirector"]
        LCTX -->|"contains"| META["DatabaseMetadata"]
        LCTX -->|"contains"| PAINT["DatabasePainter"]
        LCTX -->|"contains"| UI["UI Components"]
    end
```

Sources: [plugins/lighthouse/integration/core.py:97-103]()

The `get_context()` method is a critical part of the integration, providing access to the appropriate Lighthouse context for a given database context. This allows Lighthouse to maintain separate state for each open database.

## 3. Implementation-Specific Adaptation

Each disassembler implementation must adapt the abstract interface to work with the specific disassembler's API.

### 3.1 Disassembler API Adaptation

```mermaid
graph TD
    subgraph "Disassembler Integration"
        LHC["LighthouseCore"]
        LHC -->|"abstract interface"| LHIDA["LighthouseIDA"]
        LHC -->|"abstract interface"| LHBINJA["LighthouseBinja"]
        
        LHIDA -->|"uses"| IDAAPI["IDA API"]
        LHBINJA -->|"uses"| BNAPI["Binary Ninja API"]
        
        IDAAPI -->|"provides"| IDAFunc["IDA-specific functions"]
        BNAPI -->|"provides"| BNFunc["Binja-specific functions"]
    end
```

Sources: [plugins/lighthouse/integration/core.py:127-181]()

The disassembler-specific implementations handle:

1. **UI Adaptation**: Mapping Lighthouse's required UI elements to the disassembler's UI framework
2. **Database Access**: Adapting metadata extraction to the disassembler's database API
3. **Visualization**: Implementing the painting system for the disassembler's views

### 3.2 Painter System

A key component of the integration is the painting system, which visualizes coverage data in the disassembler's views:

```mermaid
graph TD
    subgraph "Painting System"
        DBP["DatabasePainter (abstract)"]
        DBP -->|"implemented by"| IDAP["IDAPainter"]
        DBP -->|"implemented by"| BNJP["BinjaPainter"]
        
        IDAP -->|"paints in"| IDAV["IDA Views"]
        BNJP -->|"paints in"| BNV["Binary Ninja Views"]
        
        COV["Coverage Data"] -->|"used by"| DBP
    end
```

Sources: [plugins/lighthouse/integration/core.py:187-194]()

## 4. User Interface Integration

Lighthouse integrates its UI components into the disassembler's interface to provide a seamless user experience:

```mermaid
graph TD
    subgraph "UI Integration"
        LH["LighthouseCore"]
        LH -->|"installs"| FM["File Menu Items"]
        LH -->|"installs"| CM["Context Menu Items"]
        LH -->|"installs"| VM["View Menu Items"]
        LH -->|"registers"| DW["Dockable Widgets"]
        
        FM -->|"contains"| LF["Load File"]
        FM -->|"contains"| LB["Load Batch"]
        CM -->|"contains"| CX["Coverage Xref"]
        VM -->|"contains"| CO["Coverage Overview"]
        
        DW -->|"contains"| COW["Coverage Overview Widget"]
    end
```

Sources: [plugins/lighthouse/integration/core.py:47-64](), [plugins/lighthouse/integration/core.py:196-243]()

### 4.1 User Action Flow

Lighthouse provides several interactive features that work across disassemblers:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Disassembler UI"
    participant Core as "LighthouseCore"
    participant Dir as "Coverage Director"
    participant View as "Coverage Views"
    
    User->>UI: Select "Load Coverage File(s)"
    UI->>Core: interactive_load_file()
    Core->>Dir: load_coverage_files()
    Dir-->>Core: created_coverage
    Core->>View: Update displayed coverage
    
    User->>UI: Right-click address
    UI->>Core: open_coverage_xref()
    Core->>User: Display Coverage Xref dialog
    
    User->>UI: Open Coverage Overview
    UI->>Core: open_coverage_overview()
    Core->>View: Display coverage statistics
```

Sources: [plugins/lighthouse/integration/core.py:245-397]()

## 5. Plugin Loading Lifecycle

The integration with each disassembler follows a specific lifecycle:

| Phase | Description |
|-------|-------------|
| Initialization | Disassembler loads the plugin module and calls entry point |
| Loading | Plugin sets up UI elements and registers capabilities with disassembler |
| Operation | Plugin responds to user interactions and performs coverage operations |
| Unloading | Plugin cleans up UI elements and terminates any running threads |

Sources: [plugins/lighthouse/integration/ida_loader.py:31-93]()

For IDA Pro, this is implemented through the standard IDA plugin architecture with `init()`, `run()`, and `term()` methods. Binary Ninja uses a similar plugin infrastructure with its own lifecycle methods.

## Summary

Lighthouse's disassembler integration architecture provides a flexible framework that:

1. Abstracts disassembler-specific details behind a common interface
2. Maintains separate contexts for multiple open databases
3. Adapts UI elements to each disassembler's interface
4. Enables consistent coverage visualization across platforms

This architecture allows Lighthouse to provide the same core functionality across different disassemblers while adapting to each platform's specific requirements and capabilities.

For details about specific implementations, see [IDA Pro Integration](#4.1) and [Binary Ninja Integration](#4.2).

---

