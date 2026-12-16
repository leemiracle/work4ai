<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/AngryPluginDemo.gif](images/AngryPluginDemo.gif)
- [src/main/java/angryghidra/AngryGhidraPlugin.java](src/main/java/angryghidra/AngryGhidraPlugin.java)

</details>



## Purpose and Scope

AngryGhidra is a plugin that integrates the [angr](https://github.com/angr/angr) symbolic execution engine with the Ghidra reverse engineering framework. It enables users to perform symbolic execution analyses directly within Ghidra's interface, making complex binary analysis tasks more accessible and efficient. This plugin is particularly useful for reverse engineering challenges, vulnerability research, and CTF (Capture The Flag) competitions.

This overview provides an introduction to AngryGhidra, its architecture, and its core functionality. For detailed installation instructions, see [Installation and Setup](#2). For information on using the plugin's interface, see [User Interface](#3).

Sources: [README.md:1-5]()

## Key Features

AngryGhidra offers the following key capabilities:

- One-click symbolic execution within Ghidra's environment
- Setting execution targets (start, destination, and avoid addresses) via hotkeys or context menu
- Visualization of execution paths directly in Ghidra's code browser
- Support for memory patching during symbolic execution
- Hook management for modifying program behavior during analysis
- Integration with Ghidra's analysis tools and visualizations

Sources: [README.md:5-9](), [src/main/java/angryghidra/AngryGhidraPlugin.java:11-17]()

## System Architecture

AngryGhidra's architecture bridges Ghidra (Java-based) with angr (Python-based) through a carefully designed component structure.

### High-Level Architecture Diagram

```mermaid
graph TD
    User(["User"]) --> Ghidra["Ghidra Framework"]
    Ghidra --> AngryGhidraPlugin["AngryGhidraPlugin"]
    
    subgraph "Java Components"
        AngryGhidraPlugin --> AngryGhidraProvider["AngryGhidraProvider"]
        AngryGhidraPlugin --> AngryGhidraPopupMenu["AngryGhidraPopupMenu"]
        AngryGhidraPopupMenu --> UserAddressStorage["UserAddressStorage"]
        AngryGhidraProvider --> HookHandler["Hook Management"]
        AngryGhidraProvider --> AngrProcessing["AngrProcessing"]
        AngrProcessing --> LocalColorizingService["LocalColorizingService"]
    end
    
    subgraph "Python Components"
        AngrProcessing --> AngryGhidraPython["angryghidra.py"]
        AngryGhidraPython --> Angr["Angr Framework"]
        AngryGhidraPython --> Claripy["Claripy Solver"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-55]()

### Core Components

AngryGhidra consists of several key components that work together:

1. **AngryGhidraPlugin** - The main plugin class that integrates with Ghidra and initializes other components
2. **AngryGhidraProvider** - Manages the user interface and coordinates between components
3. **AngryGhidraPopupMenu** - Handles context menu integration and hotkey actions
4. **UserAddressStorage** - Stores and manages addresses (start, destination, avoid) selected by the user
5. **AngrProcessing** - Coordinates the symbolic execution and processes results
6. **LocalColorizingService** - Handles visualization of execution paths in Ghidra
7. **Python Backend** - Executes symbolic analysis using the angr framework

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-55]()

## Workflow and Data Flow

### User Workflow Diagram

```mermaid
sequenceDiagram
    actor User
    participant Ghidra
    participant Plugin as "AngryGhidraPlugin"
    participant Provider as "AngryGhidraProvider"
    participant PopupMenu as "AngryGhidraPopupMenu"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr
    
    User->>Ghidra: Load binary
    User->>PopupMenu: Set destination address (Z)
    PopupMenu->>UserAddressStorage: Store destination
    User->>PopupMenu: Set start address (X)
    PopupMenu->>UserAddressStorage: Store start
    User->>PopupMenu: Set avoid addresses (J)
    PopupMenu->>UserAddressStorage: Store avoid
    
    User->>Provider: Configure options
    User->>Provider: Click Run
    Provider->>Processing: preparetoRun()
    Processing->>Python: Execute script
    Python->>Angr: Perform symbolic execution
    Angr->>Python: Return results
    Python->>Processing: Return solution and trace
    Processing->>Provider: Update UI with results
    Processing->>LocalColorizingService: Highlight addresses
```

This diagram illustrates the typical workflow when using AngryGhidra. Users set key addresses using hotkeys, configure execution options, and run the analysis. The system then performs symbolic execution and displays results visually in Ghidra.

Sources: [README.md:11-24]()

### Data Flow Diagram

```mermaid
flowchart LR
    User(["User"]) --> GUI["AngryGhidraProvider"]
    User --> PopupMenu["AngryGhidraPopupMenu"]
    
    subgraph "Configuration Phase"
        GUI --> Options["Symbolic Execution Options"]
        PopupMenu --> AddressSetting["Address Setting via Hotkeys"]
        AddressSetting --> AddressStorage["UserAddressStorage"]
        Options --> JSONConfig["JSON Configuration"]
        AddressStorage --> JSONConfig
    end
    
    subgraph "Execution Phase"
        JSONConfig --> PythonScript["angryghidra.py"]
        PythonScript --> SymbolicExecution["Angr Symbolic Execution"]
        SymbolicExecution --> Results["Execution Results"]
    end
    
    subgraph "Visualization Phase"
        Results --> TraceProcessing["Trace Processing"]
        TraceProcessing --> AddressHighlighting["LocalColorizingService"]
        TraceProcessing --> SolutionDisplay["Solution Display"]
    end
```

This diagram shows how data flows through the AngryGhidra system, from user configuration through symbolic execution to result visualization.

Sources: [README.md:5-9](), [README.md:27-34]()

## Component Details

### Plugin Integration

The `AngryGhidraPlugin` class serves as the entry point for the plugin's integration with Ghidra. It extends Ghidra's `ProgramPlugin` class and is responsible for:

- Initializing other components (Provider, PopupMenu, etc.)
- Managing program activation events
- Providing color services for visualization
- Maintaining the address storage system

```mermaid
classDiagram
    class AngryGhidraPlugin {
        -PluginTool mTool
        -Program mProgram
        -UserAddressStorage addressStorage
        -AngryGhidraProvider provider
        -AngryGhidraPopupMenu popup
        -LocalColorizingService colorService
        +programActivated(Program)
        +provideColorService()
        +getProvider()
        +getAddressStorage()
    }
    
    class AngryGhidraProvider {
        -Program program
        -LocalColorizingService colorService
        -AngrProcessing angrProcessing
        +setProgram(Program)
        +setColorService(LocalColorizingService)
    }
    
    class AngryGhidraPopupMenu {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +setColorService(LocalColorizingService)
    }
    
    class UserAddressStorage {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
    }
    
    AngryGhidraPlugin --> AngryGhidraProvider : creates
    AngryGhidraPlugin --> AngryGhidraPopupMenu : creates
    AngryGhidraPlugin --> UserAddressStorage : creates
    AngryGhidraPlugin --> LocalColorizingService : creates
    AngryGhidraProvider ..> LocalColorizingService : uses
    AngryGhidraPopupMenu ..> UserAddressStorage : uses
    AngryGhidraPopupMenu ..> LocalColorizingService : uses
```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-55]()

### User Interaction

AngryGhidra provides several methods for user interaction:

1. **Hotkeys** - Quick shortcuts for setting and resetting addresses:
   - `Z` - Set destination address
   - `X` - Set start address
   - `J` - Set avoid address
   - `K` - Reset destination address
   - `T` - Reset start address
   - `P` - Reset avoid address
   - `U` - Apply patched bytes

2. **Context Menu** - Right-click options for setting addresses and running analyses

3. **Configuration Panel** - GUI for setting execution options and parameters

For more details on hotkeys and the context menu, see [Hotkeys and Context Menu](#3.1).

Sources: [README.md:11-24]()

## Technical Summary

AngryGhidra operates in three main phases:

1. **Configuration Phase**: Users set target addresses and configure symbolic execution parameters.
2. **Execution Phase**: The plugin communicates with the angr framework to perform symbolic execution.
3. **Visualization Phase**: Results are processed and displayed within Ghidra's interface.

The architecture efficiently separates concerns between user interface management, address tracking, and symbolic execution processing, making the system both user-friendly and technically robust.

For more detailed information about performing symbolic execution with AngryGhidra, see [Symbolic Execution with AngryGhidra](#4).

Sources: [README.md:5-9](), [src/main/java/angryghidra/AngryGhidraPlugin.java:11-17]()

---

