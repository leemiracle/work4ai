# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



This document provides comprehensive instructions for installing and configuring the AngryGhidra plugin. It covers prerequisites, installation steps, and initial configuration to ensure proper integration between Ghidra and the Angr symbolic execution engine.

For information about using the plugin's interface after installation, see [User Interface](#3).

## Prerequisites

Before installing AngryGhidra, ensure your environment meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Ghidra | A working installation of the Ghidra reverse engineering framework |
| Python 3 | Python 3.6 or later installed and accessible in PATH |
| Gradle | Build tool for compiling the plugin (often included with Ghidra) |
| Internet access | For downloading dependencies during installation |

Sources: [README.md:37-39]()

## Installation Process

The installation of AngryGhidra consists of three main phases: installing Python dependencies, building the plugin, and integrating it with Ghidra.

```mermaid
flowchart TB
    subgraph "Prerequisites Setup"
        A["Install Ghidra"] --> B["Install Python 3"]
        B --> C["Add Python to PATH"]
        C --> D["Install Gradle (if needed)"]
    end
    
    subgraph "AngryGhidra Installation"
        E["Install Angr (pip3 install angr)"] --> F["Clone AngryGhidra repository"]
        F --> G["Build with Gradle"]
        G --> H["Install Extension in Ghidra"]
    end
    
    subgraph "Plugin Activation"
        I["Enable in New Plugins window"] --> J["Or enable in Configure menu"]
        J --> K["Verify installation"]
    end
    
    D --> E
    H --> I
```

Sources: [README.md:36-42](), [build.gradle:1-15]()

### 1. Installing Python Dependencies

AngryGhidra requires the Angr symbolic execution engine to be installed in your Python environment:

1. Open a terminal or command prompt
2. Install Angr using pip:
   ```
   pip3 install angr
   ```
3. Verify Python 3 is in your system PATH environment variable
   - This step is **required** for the plugin to find and use the Python interpreter

Sources: [README.md:38-39]()

### 2. Building the Plugin

The plugin must be built using Gradle before it can be installed in Ghidra:

1. Set the Ghidra installation directory either by:
   - Setting the `GHIDRA_INSTALL_DIR` environment variable
   ```
   export GHIDRA_INSTALL_DIR=/path/to/ghidra
   ```
   - Or by passing it as a Gradle property
   ```
   gradle -PGHIDRA_INSTALL_DIR=/path/to/ghidra
   ```

2. Run the Gradle build command from the AngryGhidra project directory:
   ```
   gradle
   ```

This process will compile the plugin and package it as a Ghidra extension.

Sources: [README.md:40](), [build.gradle:1-33]()

### 3. Installing in Ghidra

After building the plugin, install it in Ghidra:

1. Launch Ghidra
2. Go to `File → Install Extensions...`
3. Navigate to the built extension file (typically in the `dist` directory of the AngryGhidra project)
4. Select the extension and click "Install"
5. Restart Ghidra when prompted

Sources: [README.md:40]()

## Configuration

After installation, the plugin must be enabled for each Ghidra project:

```mermaid
sequenceDiagram
    actor User
    participant Ghidra
    participant PluginManager as "Plugin Manager"
    participant AngryGhidra as "AngryGhidra Plugin"
    participant PythonEnv as "Python Environment"
    
    User->>Ghidra: Launch Ghidra
    User->>Ghidra: Open/Create Project
    Ghidra->>PluginManager: Initialize plugins
    alt New plugin detected
        PluginManager->>User: Show "New Plugins Found" dialog
        User->>PluginManager: Check "AngryGhidra" box
    else Manual configuration
        User->>Ghidra: Navigate to File → Configure → Miscellaneous
        User->>PluginManager: Enable "AngryGhidraPlugin"
    end
    PluginManager->>AngryGhidra: Initialize plugin
    AngryGhidra->>PythonEnv: Verify Python and Angr availability
    PythonEnv-->>AngryGhidra: Confirmation
    AngryGhidra-->>Ghidra: Add UI components
```

### Enabling the Plugin

There are two ways to enable the plugin:

1. **Automatic detection**:
   - When you open a project after installing the plugin, Ghidra will display a "New Plugins Found" dialog
   - Check the box next to "AngryGhidra" to enable it for your project

2. **Manual configuration**:
   - If the dialog doesn't appear, go to `File → Configure → Miscellaneous`
   - Find and enable "AngryGhidraPlugin" in the list

Sources: [README.md:41-42]()

## Component Integration Diagram

The following diagram illustrates how the installed components interact within the system:

```mermaid
graph TD
    subgraph "Development Environment"
        GradleBuild["Gradle Build System"]
        PluginSource["AngryGhidra Source Code"]
        JsonLib["JSON Library Dependency"]
    end
    
    subgraph "Runtime Environment"
        GhidraApp["Ghidra Application"]
        AngryPlugin["AngryGhidraPlugin"]
        PythonRuntime["Python 3 Runtime"]
        AngrLibrary["Angr Library"]
        ClaripySolver["Claripy Solver"]
    end
    
    GradleBuild -->|"Builds"| AngryPlugin
    PluginSource -->|"Source for"| GradleBuild
    JsonLib -->|"Integrated into"| GradleBuild
    
    GhidraApp -->|"Loads"| AngryPlugin
    AngryPlugin -->|"Executes"| PythonRuntime
    PythonRuntime -->|"Uses"| AngrLibrary
    AngrLibrary -->|"Uses"| ClaripySolver
```

Sources: [build.gradle:35-52](), [README.md:5]()

## Verification

To verify successful installation and configuration:

1. Launch Ghidra and open a project with a binary loaded
2. Look for the AngryGhidra plugin icon in the tool bar or check if it appears in the Ghidra CodeBrowser window
3. Try setting a destination address using the `Z` hotkey (this confirms the plugin's interface is working)
4. Run a simple symbolic execution to verify complete functionality

If the plugin doesn't appear to be working:

1. Check Console output for any error messages related to Python or Angr
2. Verify that Python 3 is correctly added to your PATH environment variable
3. Ensure Angr is properly installed in your Python environment

## Troubleshooting

Common installation issues and their solutions:

| Issue | Solution |
|-------|----------|
| "Python not found" error | Ensure Python 3 is installed and added to PATH |
| Gradle build fails | Check GHIDRA_INSTALL_DIR is set correctly |
| Plugin not appearing in Ghidra | Verify it's enabled in project configuration |
| Angr execution fails | Check Angr installation with `pip3 list \| grep angr` |

Sources: [README.md:37-42](), [build.gradle:17-32]()

The installation and setup process creates the connection between Ghidra's Java-based environment and the Python-based Angr symbolic execution engine, allowing them to work together through the AngryGhidra plugin interface.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/View.png](images/View.png)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



This page documents the main components of the AngryGhidra user interface and how to interact with them. The UI provides a comprehensive interface for configuring and executing symbolic analysis tasks using the Angr framework within Ghidra. For information about specific UI features like hotkeys and context menus, see [Hotkeys and Context Menu](#3.1).

## Overview

The AngryGhidra plugin provides a graphical interface that allows reverse engineers to configure symbolic execution parameters, run analysis, and view results directly within Ghidra. The UI is organized into several panels that handle different aspects of the symbolic execution setup process.

```mermaid
flowchart TB
    subgraph "AngryGhidra UI Structure"
        mainPanel["Main Panel"]
        mainPanel --> mainOptionsPanel["Main Options Panel"]
        mainPanel --> argsPanel["Arguments Panel"]
        mainPanel --> hookPanel["Hook Options Panel"]
        mainPanel --> customPanel["Custom Symbolic Options Panel"]
        mainPanel --> statusPanel["Status Panel"]
        
        mainOptionsPanel --> blankState["Blank State Configuration"]
        mainOptionsPanel --> findAddr["Find Address"]
        mainOptionsPanel --> avoidAddr["Avoid Addresses"]
        
        customPanel --> symMemory["Symbolic Memory Vectors"]
        customPanel --> memWrite["Memory Write"]
        customPanel --> regValues["Register Values"]
        
        statusPanel --> runControls["Run Controls"]
        statusPanel --> statusDisplay["Status Display"]
        statusPanel --> resultsDisplay["Results Display"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:63-72](), [src/main/java/angryghidra/AngryGhidraProvider.java:1113-1154]()

## Main Components

The AngryGhidra user interface is composed of several main component panels, each serving a specific purpose in the symbolic execution workflow:

### Main Options Panel

This panel contains the fundamental settings for symbolic execution:

- **Auto Load Libs** - Checkbox to enable automatic loading of libraries
- **Blank State** - Option to begin analysis from a blank state at a specific address
- **Find Address** - The target address that symbolic execution should reach
- **Avoid Addresses** - List of addresses that the execution should avoid

```mermaid
classDiagram
    class MainOptionsPanel {
        +AutoLoadLibs checkbox
        +BlankState checkbox
        +BlankStateAddress textfield
        +FindAddress textfield
        +AvoidAddresses checkbox
        +AvoidAddressesArea textarea
    }
    
    class AngryGhidraProvider {
        -mainOptionsPanel
        -addressStorage
        +getFindAddressTF()
        +getBSAddressTF()
        +getTextArea()
    }
    
    class UserAddressStorage {
        -destinationAddress
        -blankStateAddress
        -avoidAddresses[]
        +setDestinationAddress()
        +setBlankStateAddress()
        +addAvoidAddress()
    }
    
    AngryGhidraProvider --> MainOptionsPanel : creates
    AngryGhidraProvider --> UserAddressStorage : uses
    MainOptionsPanel ..> UserAddressStorage : updates via provider
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:194-196](), [src/main/java/angryghidra/AngryGhidraProvider.java:476-538]()

### Custom Symbolic Options Panel

This panel allows configuration of symbolic memory and register values:

- **Symbolic Vector Storage** - Define areas of memory to be treated as symbolic
- **Memory Write** - Specify memory locations and values to be written
- **Register Values** - Set specific register values for the analysis

```mermaid
flowchart TB
    subgraph "Custom Symbolic Options"
        symVector["Store Symbolic Vector"]
        memWrite["Write to Memory"]
        regValues["Register Values"]
        
        symVector --> addVector["Add Vector Button"]
        symVector --> vectorAddr["Vector Address Field"]
        symVector --> vectorLen["Vector Length Field"]
        
        memWrite --> addMemWrite["Add Memory Write Button"]
        memWrite --> memAddr["Memory Address Field"]
        memWrite --> memValue["Memory Value Field"]
        
        regValues --> addReg["Add Register Button"]
        regValues --> regName["Register Name Field"]
        regValues --> regValue["Register Value Field"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:691-735](), [src/main/java/angryghidra/AngryGhidraProvider.java:540-596](), [src/main/java/angryghidra/AngryGhidraProvider.java:737-873]()

### Arguments Panel

The Arguments panel allows users to configure program arguments for the analysis:

- Enable/disable argument passing
- Set the length for each argument
- Add multiple arguments as needed

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:206-227](), [src/main/java/angryghidra/AngryGhidraProvider.java:230-363]()

### Hook Options Panel

The Hook Options panel enables users to create and manage hooks, which are custom pieces of code that modify program execution during symbolic analysis:

- Add Hook button to create new hooks
- Display and management of existing hooks

For more detailed information on creating and managing hooks, see [Hook Management](#3.2).

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1109-1112](), [src/main/java/angryghidra/AngryGhidraProvider.java:1156-1199]()

### Status Panel

The Status panel provides controls for the analysis and displays results:

- **Run Button** - Start the symbolic execution
- **Stop Button** - Halt the execution
- **Reset Button** - Clear all settings and results
- **Status Display** - Shows current execution status
- **Results Display** - Shows solutions found during symbolic execution

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1012-1033](), [src/main/java/angryghidra/AngryGhidraProvider.java:1057-1106]()

## User Interface Workflow

The typical workflow for using the AngryGhidra UI involves the following steps:

```mermaid
sequenceDiagram
    actor User
    participant UI as "AngryGhidra UI"
    participant Config as "Configuration"
    participant Engine as "Angr Engine"
    participant Display as "Result Display"
    
    User->>UI: Set target address (Find)
    User->>UI: Set optional avoid addresses
    User->>UI: Configure memory vectors (optional)
    User->>UI: Set register values (optional)
    User->>UI: Add hooks (optional)
    User->>UI: Click Run button
    UI->>Config: Generate JSON configuration
    Config->>Engine: Execute symbolic analysis
    Engine->>Display: Return execution results
    Display->>UI: Show solution path
    Display->>UI: Update status display
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336]()

## Configuration to Execution

When a user clicks the "Run" button, the AngryGhidra UI collects all configuration parameters and creates a JSON configuration file that is passed to the Angr symbolic execution engine:

```mermaid
flowchart LR
    subgraph "UI Components"
        mainOpts["Main Options"]
        customOpts["Custom Options"]
        argOpts["Arguments"]
        hookOpts["Hooks"]
    end
    
    subgraph "Processing"
        jsonConfig["JSON Configuration"]
        angrProc["AngrProcessing"]
    end
    
    subgraph "Execution"
        angrEngine["Angr Engine"]
        results["Results"]
    end
    
    mainOpts -->|"Extract settings"| jsonConfig
    customOpts -->|"Extract settings"| jsonConfig
    argOpts -->|"Extract settings"| jsonConfig
    hookOpts -->|"Extract settings"| jsonConfig
    
    jsonConfig -->|"preparetoRun()"| angrProc
    angrProc -->|"Execute"| angrEngine
    angrEngine -->|"Return solution"| results
    results -->|"Display"| UI
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336]()

## UI Component Interaction

The AngryGhidra UI components interact with each other and with the underlying symbolic execution engine through a series of connections:

| UI Component | Main Function | Related Code Components |
|--------------|---------------|-------------------------|
| Main Options Panel | Set execution targets | UserAddressStorage, LocalColorizingService |
| Custom Symbolic Options | Configure symbolic memory and registers | JSON Configuration |
| Arguments Panel | Set program arguments | JSON Configuration |
| Hook Options Panel | Manage execution hooks | HookHandler, JSON Configuration |
| Status Panel | Control execution and view results | AngrProcessing |

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:115-130]()

## Address Management System

A key function of the AngryGhidra UI is managing the various program addresses that are needed for symbolic execution:

```mermaid
classDiagram
    class AngryGhidraProvider {
        -UserAddressStorage addressStorage
        -LocalColorizingService mColorService
        +getFindAddressTF()
        +getBSAddressTF()
        +getTextArea()
    }
    
    class UserAddressStorage {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
        +getDestinationAddress()
        +setDestinationAddress()
        +getBlankStateAddress()
        +setBlankStateAddress()
        +getAvoidAddresses()
        +addAvoidAddress()
        +removeAvoidAddress()
        +clearAvoidAddresses()
    }
    
    class LocalColorizingService {
        +colorAddress()
        +resetColor()
        +clearAllColors()
    }
    
    AngryGhidraProvider --> UserAddressStorage : uses
    AngryGhidraProvider --> LocalColorizingService : uses
    UserAddressStorage ..> LocalColorizingService : coordinates with
```

The UI coordinates between address text fields in the interface, the UserAddressStorage component that holds the actual address objects, and the LocalColorizingService that highlights these addresses in the Ghidra listing.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:118-129](), [src/main/java/angryghidra/AngryGhidraProvider.java:368-405](), [src/main/java/angryghidra/AngryGhidraProvider.java:414-439]()

## Reset Functionality

The UI provides a comprehensive reset function that clears all configured settings and results:

- Clears all address fields and removes highlighting
- Resets all checkboxes to their default state
- Removes all configured symbolic memory vectors
- Clears register settings
- Removes all hooks
- Resets the status display

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1339-1464]()

## Related Pages

- For information about keyboard shortcuts and context menu options, see [Hotkeys and Context Menu](#3.1)
- For details on creating and managing hooks, see [Hook Management](#3.2)
- For information on applying patched bytes, see [Applying Patched Bytes](#3.3)
- For more information about the symbolic execution process, see [Symbolic Execution with AngryGhidra](#4)

---

# Page: Hotkeys and Context Menu

# Hotkeys and Context Menu

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/java/angryghidra/AngryGhidraPopupMenu.java](src/main/java/angryghidra/AngryGhidraPopupMenu.java)

</details>



This document details the keyboard shortcuts and context menu options available in AngryGhidra. These interface elements allow users to efficiently set execution targets, manage addresses, and apply patched bytes for symbolic execution. For information about how these settings affect the execution process, see [Symbolic Execution with AngryGhidra](#4).

## Overview

AngryGhidra provides a set of hotkeys and context menu options to streamline the process of configuring symbolic execution parameters. These shortcuts allow users to:

1. Set start, destination, and avoid addresses
2. Reset previously configured addresses
3. Apply patched bytes to modify memory during symbolic execution

Sources: [README.md:11-25]()

## Hotkeys Reference

The following table summarizes all available hotkeys in AngryGhidra:

| Hotkey | Action | Description |
|--------|--------|-------------|
| `Z` | Set destination address | Marks the current address as the target to find |
| `X` | Set start address | Sets the current address as the starting point for symbolic execution |
| `J` | Set avoid address | Adds the current address to the list of addresses to avoid during execution |
| `K` | Reset destination address | Removes the destination address setting |
| `T` | Reset start address | Removes the start address setting |
| `P` | Reset avoid address | Removes the selected address from the avoid list |
| `U` | Apply patched bytes | Applies selected patched bytes to the angr project memory |

Sources: [README.md:11-25](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:62-294]()

## Hotkey and Menu System Architecture

The diagram below illustrates how hotkeys and context menu options are integrated into the AngryGhidra system:

```mermaid
flowchart TD
    User(["User"])
    User --> Hotkeys["Hotkey Actions"]
    User --> ContextMenu["Context Menu"]
    
    subgraph "AngryGhidraPopupMenu Class"
        Hotkeys --> KeyBindingSystem["KeyBindingData System"]
        ContextMenu --> MenuDataSystem["MenuData System"]
        
        KeyBindingSystem --> |"setupActions()"| ActionHandlers["Action Handlers"]
        MenuDataSystem --> |"setupActions()"| ActionHandlers
    end
    
    ActionHandlers --> UserAddressStorage["UserAddressStorage"]
    ActionHandlers --> ColorService["LocalColorizingService"]
    ActionHandlers --> UI["AngryGhidraProvider UI Components"]
    
    UserAddressStorage --> |"stores"| Addresses["Address Data"]
    ColorService --> |"highlights"| GhidraListing["Ghidra Code Listing"]
    UI --> |"updates"| FieldValues["Form Field Values"]
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:28-50](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:56-295]()

## Context Menu Structure

The AngryGhidra context menu is organized hierarchically and can be accessed by right-clicking in the code listing area. The menu structure is as follows:

```mermaid
graph TD
    Root["AngryGhidraPlugin"]
    
    Set["Set"]
    Unset["Unset"]
    ApplyBytes["Apply Patched Bytes"]
    
    SetDestination["Address to Find"]
    SetBlankState["Blank State Address"]
    SetAvoid["Avoid Address"]
    
    UnsetDestination["Address to Find"]
    UnsetBlankState["Blank State Address"]
    UnsetAvoid["Avoid Address"]
    
    Root --> Set
    Root --> Unset
    Root --> ApplyBytes
    
    Set --> SetDestination
    Set --> SetBlankState
    Set --> SetAvoid
    
    Unset --> UnsetDestination
    Unset --> UnsetBlankState
    Unset --> UnsetAvoid
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:76-80](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:98-102](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:123-127](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:145-149](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:168-172](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:201-205](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:291-293]()

## Address Management

AngryGhidra uses a color-coding system to visualize different types of addresses in the Ghidra listing:

| Address Type | Color | Hotkey to Set | Hotkey to Reset |
|--------------|-------|---------------|----------------|
| Destination Address | Green | `Z` | `K` |
| Start (Blank State) Address | Cyan | `X` | `T` |
| Avoid Addresses | Red | `J` | `P` |

When an address is set or reset using hotkeys or the context menu, the following actions occur:

1. The address is stored in or removed from the `UserAddressStorage` object
2. The address is highlighted or unhighlighted in the Ghidra listing using the `LocalColorizingService`
3. The corresponding UI field is updated with the address value
4. For avoid addresses, which can be multiple, they are displayed in a text area in the UI

### Address Setting Flow

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "AngryGhidraPopupMenu"
    participant Storage as "UserAddressStorage"
    participant ColorService as "LocalColorizingService"
    participant UI as "UI Fields"
    
    User->>ContextMenu: Press hotkey or use context menu
    alt Set Destination Address (Z)
        ContextMenu->>Storage: getDestinationAddress()
        alt Existing address found
            ContextMenu->>ColorService: resetColor(existingAddress)
        end
        ContextMenu->>Storage: setDestinationAddress(newAddress)
        ContextMenu->>ColorService: setColor(newAddress, GREEN)
        ContextMenu->>UI: Update findAddressField
    else Set Start Address (X)
        ContextMenu->>Storage: getBlankStateAddress()
        alt Existing address found
            ContextMenu->>ColorService: resetColor(existingAddress)
        end
        ContextMenu->>Storage: setBlankStateAddress(newAddress)
        ContextMenu->>ColorService: setColor(newAddress, CYAN)
        ContextMenu->>UI: Update blankStateAddressField and checkbox
    else Set Avoid Address (J)
        ContextMenu->>Storage: Check if address already in avoidAddresses
        alt Address not in list
            ContextMenu->>ColorService: setColor(address, RED)
            ContextMenu->>UI: Update textArea with address
            ContextMenu->>Storage: addAvoidAddress(address)
        end
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:62-128]()

### Address Resetting Flow

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "AngryGhidraPopupMenu"
    participant Storage as "UserAddressStorage"
    participant ColorService as "LocalColorizingService"
    participant UI as "UI Fields"
    
    User->>ContextMenu: Press reset hotkey or use context menu
    alt Reset Destination Address (K)
        ContextMenu->>Storage: getDestinationAddress()
        alt Address matches current position
            ContextMenu->>ColorService: resetColor(address)
            ContextMenu->>Storage: setDestinationAddress(null)
            ContextMenu->>UI: Clear findAddressField
        end
    else Reset Start Address (T)
        ContextMenu->>Storage: getBlankStateAddress()
        alt Address matches current position
            ContextMenu->>ColorService: resetColor(address)
            ContextMenu->>Storage: setBlankStateAddress(null)
            ContextMenu->>UI: Clear blankStateAddressField and uncheck checkbox
        end
    else Reset Avoid Address (P)
        ContextMenu->>Storage: Check if address in avoidAddresses
        alt Address in list
            ContextMenu->>ColorService: resetColor(address)
            ContextMenu->>UI: Remove address from textArea
            ContextMenu->>Storage: removeAvoidAddress(address)
        end
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:130-206]()

## Apply Patched Bytes

The "Apply Patched Bytes" feature (`U` hotkey) allows users to modify memory during symbolic execution by capturing and applying patched bytes from the current binary.

When using this feature:

1. Select a range of bytes in the code listing
2. Press `U` or use the context menu option "Apply Patched Bytes"
3. The bytes will be captured and added to the UI panel

### Patched Bytes Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "AngryGhidraPopupMenu"
    participant Memory as "Program Memory"
    participant UI as "UI Components"
    
    User->>ContextMenu: Select bytes and press U
    ContextMenu->>Memory: Get selection range and byte values
    ContextMenu->>ContextMenu: Convert bytes to hex string
    
    alt First patch entry
        ContextMenu->>UI: Set storeAddressTF and storeValueTF
    else Additional patch entries
        ContextMenu->>UI: Create new address and value fields
        ContextMenu->>UI: Create delete button
        ContextMenu->>UI: Update panel
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:208-294](), [README.md:23-24]()

## Integration with AngryGhidra System

The hotkeys and context menu components are central to the AngryGhidra workflow as they facilitate setting up the symbolic execution environment before running analysis:

```mermaid
flowchart LR
    User(["User"])
    
    subgraph "Configuration Phase"
        HotkeysMenu["Hotkeys & Context Menu"]
        HotkeysMenu --> |"Set"| StartAddr["Start Address (X)"]
        HotkeysMenu --> |"Set"| DestAddr["Destination Address (Z)"]
        HotkeysMenu --> |"Set"| AvoidAddrs["Avoid Addresses (J)"]
        HotkeysMenu --> |"Apply"| PatchedBytes["Patched Bytes (U)"]
    end
    
    subgraph "Execution Phase"
        StartAddr --> SymExConfig["Symbolic Execution Configuration"]
        DestAddr --> SymExConfig
        AvoidAddrs --> SymExConfig
        PatchedBytes --> SymExConfig
        SymExConfig --> AngrExecution["Angr Execution"]
    end
    
    subgraph "Results Phase"
        AngrExecution --> Results["Execution Results"]
        Results --> Visualization["Path Visualization"]
    end
    
    User --> HotkeysMenu
    User --> SymExConfig
```

Sources: [README.md:11-25](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:28-306]()

## Technical Implementation Details

The hotkeys and context menu are implemented in the `AngryGhidraPopupMenu` class which extends Ghidra's `ListingContextAction`. This class:

1. Creates actions for each hotkey/menu item with the `setupActions()` method
2. Associates actions with keyboard shortcuts using `setKeyBindingData()`
3. Defines menu structure using `setPopupMenuData()`
4. Implements the action behavior in the `actionPerformed()` method of each action
5. Updates both the internal data model (`UserAddressStorage`) and the UI elements

The `AngryGhidraPopupMenu` connects with other system components:
- `UserAddressStorage`: Stores address settings
- `LocalColorizingService`: Handles visual highlighting
- `AngryGhidraProvider`: Contains UI components that get updated

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:28-50](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:56-295]()

---

# Page: Hook Management

# Hook Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)
- [src/main/java/angryghidra/HookHandler.java](src/main/java/angryghidra/HookHandler.java)

</details>



## Purpose and Scope

This document explains how to create and manage hooks in AngryGhidra. Hooks allow you to modify program execution during symbolic analysis by replacing or skipping instructions at specific addresses and controlling register values. This is particularly useful for bypassing complex code sections, simulating external function behavior, or influencing the symbolic execution engine's path exploration.

## What are Hooks in AngryGhidra?

Hooks in AngryGhidra are user-defined modifications that alter the behavior of the target binary during symbolic execution. A hook consists of three main components:

1. **Hook Address**: The memory address where the hook will be applied
2. **Hook Length**: The number of bytes the hook will replace (instructions to skip)
3. **Register-Value Pairs**: Register states to set when the hook is triggered

When the symbolic execution engine reaches a hooked address, it skips the specified number of bytes and sets the registers to the values you defined, instead of executing the original instructions.

Sources: [src/main/java/angryghidra/HookHandler.java:29-399](), [src/main/java/angryghidra/AngryGhidraProvider.java:105]()

## Hook Architecture

```mermaid
flowchart TD
    User["User"] --> |"Creates"| Hook["Hook Definition"]
    Hook --> |"Contains"| HookAddress["Hook Address"]
    Hook --> |"Contains"| HookLength["Hook Length"]
    Hook --> |"Contains"| RegValuePairs["Register-Value Pairs"]
    
    Hook --> |"Stored in"| HooksHashMap["hooks HashMap"]
    HooksHashMap --> |"Added to"| AngrConfig["Angr Configuration JSON"]
    AngrConfig --> |"Processed by"| AngrBackend["Angr Backend"]
    
    subgraph "HookHandler GUI"
        HookGUI["HookHandler Window"]
        AddressField["Address Field"]
        LengthField["Length Field"]
        RegisterFields["Register Fields"]
        ValueFields["Value Fields"]
    end
    
    User --> HookGUI
    HookGUI --> Hook
```

Sources: [src/main/java/angryghidra/HookHandler.java:29-399](), [src/main/java/angryghidra/AngryGhidraProvider.java:1293-1309]()

## Creating Hooks

### Accessing the Hook Interface

To create a new hook:

1. Locate the "Hook options" panel in the main AngryGhidra interface
2. Click the "Add Hook" button to open the hook creation window

When you click "Add Hook", the `HookHandler` class is instantiated, which creates and displays a new window for hook configuration.

```mermaid
sequenceDiagram
    User->>AngryGhidraProvider: Click "Add Hook" button
    AngryGhidraProvider->>HookHandler: Create new HookHandler
    HookHandler->>HookHandler: initializeGui()
    HookHandler->>User: Display hook creation window
    User->>HookHandler: Enter hook address
    User->>HookHandler: Enter hook length
    User->>HookHandler: Configure register values
    User->>HookHandler: Click "Add" button
    HookHandler->>AngryGhidraProvider: Store hook data
    AngryGhidraProvider->>User: Display hook in main interface
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1157-1167](), [src/main/java/angryghidra/HookHandler.java:42-62]()

### Hook Configuration Window

The hook configuration window contains the following components:

1. **Hook Address**: The memory address where the hook should be applied (in hexadecimal format)
2. **Hook Length**: The number of bytes to skip at the hook address
3. **Register-Value Fields**: A set of fields for specifying register names and corresponding values
4. **Add Button**: To add additional register-value pairs
5. **Create Button**: To finalize the hook creation

Sources: [src/main/java/angryghidra/HookHandler.java:71-371]()

### Supported Value Formats

When specifying values for registers, you can use the following formats:

1. **Hexadecimal**: Values prefixed with "0x" (e.g., "0x1234")
2. **Decimal**: Plain numeric values (e.g., "42")
3. **Symbolic Vectors**: Values defined as "sv{length}" (e.g., "sv16" creates a 16-byte symbolic vector)

Symbolic vectors are particularly useful when you want to make a register hold a symbolic value for the execution engine to explore.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:48](), [src/main/java/angryghidra/HookHandler.java:108-122]()

## Hook Management Interface

```mermaid
classDiagram
    class AngryGhidraProvider {
        -HashMap~String[], String[][]~ hooks
        -HookHandler hookHandler
        -JPanel hookLablesPanel
        -ArrayList~JButton~ delHookBtns
        -ArrayList~JLabel~ lbHooks
        +putIntoHooks(String[], String[][])
        +removeFromHooks(String[], String[][])
        +setHookWindowState(boolean)
        +getHookWindowState()
    }
    
    class HookHandler {
        -AngryGhidraProvider mProvider
        -JFrame frame
        -IntegerTextField addressTF
        -IntegerTextField lengthTF
        -HashMap~JTextField, JTextField~ regsVals
        +showWindow()
        +initializeGui()
        +requestClearHooks()
        +toFront()
    }
    
    AngryGhidraProvider --> HookHandler : creates
    HookHandler --> AngryGhidraProvider : references
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:60](), [src/main/java/angryghidra/HookHandler.java:30-40]()

## Managing Existing Hooks

Once hooks are created, they are displayed in the "Hook options" panel in the main AngryGhidra interface. Each hook entry shows the hook address and provides a delete button to remove the hook if needed.

The hooks are stored in the `hooks` HashMap in the `AngryGhidraProvider` class. This HashMap uses a String array containing the hook address and length as the key, and a 2D String array containing the register-value pairs as the value.

When you reset the AngryGhidra state or manually remove hooks, the `requestClearHooks()` method in the `HookHandler` class is called to clear all hook data.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1450-1463](), [src/main/java/angryghidra/HookHandler.java:373-394]()

## Hook Processing During Symbolic Execution

When the user clicks the "Run" button to start symbolic execution, the hooks are processed and added to the JSON configuration that is sent to the angr backend. This process involves:

1. Converting the hooks from the internal representation to a JSON format
2. Adding the JSON representation to the angr configuration object
3. Writing the configuration to a temporary file
4. Passing the configuration file to the angr Python script

The JSON structure for hooks looks like:

```
"hooks": [
  {
    "0x400123": {
      "length": "5",
      "rax": "0x42",
      "rbx": "sv8"
    }
  },
  {
    "0x400234": {
      "length": "10",
      "rcx": "0"
    }
  }
]
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1293-1309](), [src/main/java/angryghidra/AngryGhidraProvider.java:1322-1335]()

## Example Use Cases

### 1. Bypassing Complex Functions

You can use hooks to bypass complex functions that might be difficult for the symbolic execution engine to analyze. For example, if a cryptographic function is causing state explosion, you can hook it and set the register values to the expected result.

### 2. Simulating External API Calls

For external API or library functions that are not included in the binary, you can create hooks to simulate their behavior by setting the appropriate register values (return values, etc.).

### 3. Forcing Execution Paths

By hooking conditional branches and setting flag registers, you can force the symbolic execution engine to explore specific paths of interest.

## Technical Implementation Details

The hook management system consists of two primary classes:

1. **AngryGhidraProvider**: Maintains the hook data and integrates hook management into the main interface
2. **HookHandler**: Provides the UI for creating and configuring hooks

The communication between these classes happens through direct method calls, with the `AngryGhidraProvider` creating and owning the `HookHandler` instance. When hooks are created or modified, the `HookHandler` calls methods on `AngryGhidraProvider` to update the hook data.

```mermaid
flowchart LR
    UserAddressStorage["UserAddressStorage"] --> AngryGhidraProvider
    AngryGhidraProvider["AngryGhidraProvider"] --> HookHandler
    AngryGhidraProvider --> AngrProcessing
    
    subgraph "Hook Data Model"
        AngryGhidraProvider --> |contains| HooksHashMap["hooks HashMap"]
        HooksHashMap --> |key| HookOptions["String[]: address, length"]
        HooksHashMap --> |value| RegValuePairs["String[][]: register-value pairs"]
    end
    
    subgraph "Hook Management UI"
        HookHandler --> |creates| HookConfigWindow["Hook Configuration Window"]
        HookConfigWindow --> |updates| HooksHashMap
    end
    
    subgraph "Angr Integration"
        AngrProcessing --> |creates| JSONConfig["JSON Configuration"]
        HooksHashMap --> |added to| JSONConfig
        JSONConfig --> |written to| TempFile["Temporary File"]
        TempFile --> |read by| AngrPython["angryghidra.py"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1157-1167](), [src/main/java/angryghidra/HookHandler.java:99-166]()

## Best Practices for Using Hooks

1. **Use Hooks Sparingly**: Each hook modifies the normal execution flow, which can make analysis results harder to interpret if overused.

2. **Document Hooks**: Keep track of what each hook is meant to simulate or bypass, especially for complex analyses.

3. **Check Hook Addresses**: Ensure hook addresses are valid for the target binary. Incorrect addresses won't trigger during execution.

4. **Verify Register Values**: Make sure register values make sense for the context where the hook is applied, especially for symbolic vectors.

5. **Reset Hooks When Needed**: Use the reset functionality to clear all hooks when starting a new analysis scenario.

## Related Features

For information about modifying memory during symbolic execution (rather than just skipping instructions), see [Applying Patched Bytes](#3.3).

---

# Page: Applying Patched Bytes

# Applying Patched Bytes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/ApplyPatchedBytes.png](images/ApplyPatchedBytes.png)
- [src/main/java/angryghidra/AngryGhidraPopupMenu.java](src/main/java/angryghidra/AngryGhidraPopupMenu.java)

</details>



## Purpose and Overview

This document explains how to apply patched bytes in AngryGhidra to modify memory during symbolic execution. When performing reverse engineering, it's often useful to test how a program would behave with specific modifications to its code or data. AngryGhidra's patched bytes feature allows you to select bytes in the Ghidra interface and have those modifications applied to the angr project's memory before symbolic execution begins.

For information about setting address targets for symbolic execution, see [Setting Execution Targets](#4.1). For information about managing hooks, see [Hook Management](#3.2).

Sources: [README.md:23-34]()

## Workflow for Applying Patched Bytes

The process of applying patched bytes involves selecting a range of bytes in Ghidra's listing view and using either a hotkey or context menu option to capture these bytes for later application during symbolic execution.

```mermaid
flowchart TD
    A["User selects bytes in Ghidra Listing"] --> B["User presses 'U' hotkey or selects 'Apply Patched Bytes' from context menu"]
    B --> C["Selected bytes are converted to hex value"]
    C --> D["Bytes are added to memory write panel"]
    D --> E["Upon execution, angr applies patches to simulated memory"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:23-24](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:208-294]()

## How to Apply Patched Bytes

### Using the Hotkey

The fastest way to apply patched bytes is to:

1. Select the range of bytes you want to patch in the Ghidra listing view
2. Press the `U` key to capture these bytes
3. The selected bytes will be added to the memory write panel in the AngryGhidra interface

### Using the Context Menu

Alternatively, you can:

1. Select the range of bytes you want to patch in the Ghidra listing view
2. Right-click to open the context menu
3. Navigate to `AngryGhidraPlugin` → `Apply Patched Bytes`
4. The selected bytes will be added to the memory write panel

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:290-294]()

## Technical Implementation

```mermaid
classDiagram
    class "AngryGhidraPopupMenu" {
        +setupActions()
        -applyPatchedBytes()
    }
    
    class "AngryGhidraProvider" {
        -IntegerTextField storeAddressTF
        -IntegerTextField storeValueTF
        -JPanel writeMemoryPanel
        +putIntoMemStore()
        +getWriteMemoryPanel()
    }
    
    class "UserAddressStorage" {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
    }
    
    class "Angr Symbolic Execution" {
        +write memory at execution
    }
    
    "AngryGhidraPopupMenu" --> "AngryGhidraProvider" : gets UI components
    "AngryGhidraPopupMenu" --> "UserAddressStorage" : stores address information
    "AngryGhidraProvider" --> "Angr Symbolic Execution" : provides patch data
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:208-294]()

### Patched Bytes Data Flow

The following diagram shows how the selected bytes move from Ghidra to angr's memory:

```mermaid
flowchart LR
    A["Ghidra Listing\nByte Selection"] --> |"User presses 'U'"| B["applyPatchedBytes\nmethod"]
    B --> C["Convert to hex value"]
    C --> D["Store in\nIntegerTextField"]
    D --> E["Add to\nwriteMemoryPanel"]
    E --> F["Pass to angr\nvia JSON config"]
    F --> G["Apply to angr\nproject memory"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:214-224]()

## UI Components for Patched Bytes

When you apply patched bytes, they are added to the memory write panel in the AngryGhidra interface. This panel contains:

1. A delete button for removing the patch
2. An address field showing where the bytes will be written
3. A value field showing what will be written

The panel allows you to add multiple patches, modify them, or remove them before running symbolic execution.

```mermaid
graph TD
    subgraph "AngryGhidra Memory Write Panel"
        A["Delete Button"] --> B["Address Field"]
        B --> C["Value Field"]
    end
    
    D["applyPatchedBytes method"] --> A
    D --> B
    D --> C
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:226-282]()

## Key Components in the Code

The patched bytes functionality is implemented primarily in the `AngryGhidraPopupMenu` class. Key components include:

| Component | Purpose |
|-----------|---------|
| `applyPatchedBytes` action | Captures selected bytes and adds them to the memory write panel |
| `writeMemoryPanel` | UI component that displays and manages memory patches |
| `storeAddressTF` | IntegerTextField that stores the address where bytes will be written |
| `storeValueTF` | IntegerTextField that stores the value to be written |
| Hotkey `U` | Keyboard shortcut to invoke the apply patched bytes functionality |

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:208-294](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:297-306]()

## Common Use Cases

1. **Patching Conditional Jumps**: Modify conditional jump instructions to force execution down a specific path
2. **Bypassing Checks**: Patch comparison instructions to bypass authentication or validation checks
3. **Modifying Constants**: Change hardcoded values to affect program behavior
4. **Testing "What-If" Scenarios**: See how symbolic execution behaves with different code paths

## Detailed Implementation

When a user selects bytes and triggers the Apply Patched Bytes action:

1. The code extracts the selected bytes from the current selection:
   ```
   Address minAddress = context.getSelection().getMinAddress();
   AddressIterator addressRange = context.getSelection().getAddresses(true);
   ```

2. It converts these bytes to a hexadecimal string:
   ```
   StringBuilder hexStringBuilder = new StringBuilder();
   for (Address address: addressRange) {
       byte selectedByte = context.getProgram().getMemory().getByte(address);
       hexStringBuilder.append(String.format("%02X", selectedByte));
   }
   ```

3. The hex string is converted to a BigInteger value:
   ```
   String hexValueString = hexStringBuilder.toString();
   BigInteger hexValue = new BigInteger(hexValueString, 16);
   ```

4. This value is then added to the memory write panel with the corresponding address:
   ```
   IntegerTextField addrTF = new IntegerTextField();
   addrTF.setHexMode();
   addrTF.setValue(minAddress.getOffset());
   
   IntegerTextField valTF = new IntegerTextField();
   valTF.setHexMode();
   valTF.setValue(hexValue);
   ```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:214-224](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:231-244]()

## Interaction with Symbolic Execution

When symbolic execution is started, AngryGhidra transfers the patched bytes information to the angr project. The angr project then applies these patches to its simulated memory before beginning execution. This allows the symbolic execution to proceed with the modified memory, enabling the analysis of "what-if" scenarios and exploration of different code paths.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "AngryGhidraPopupMenu" as AGPM
    participant "AngryGhidraProvider" as AGP
    participant "AngrProcessing" as AP
    participant "angryghidra.py" as PY
    participant "Angr Engine" as AE
    
    U->>AGPM: Select bytes and press 'U'
    AGPM->>AGP: Store address and value
    U->>AGP: Configure execution options
    U->>AGP: Click Run
    AGP->>AP: preparetoRun(angrFile)
    AP->>PY: Include patched bytes in JSON config
    PY->>AE: Apply patches to simulated memory
    AE->>PY: Perform symbolic execution
    PY->>AP: Return results
    AP->>AGP: Update UI with results
```

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:208-294]()

---

# Page: Symbolic Execution with AngryGhidra

# Symbolic Execution with AngryGhidra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angryghidra_script/angryghidra.py](angryghidra_script/angryghidra.py)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



## Introduction

This document explains how to perform symbolic execution analyses using AngryGhidra. Symbolic execution allows you to automatically discover inputs that lead a program to reach specific code locations through mathematical constraint solving. AngryGhidra connects Ghidra's reverse engineering capabilities with the Angr symbolic execution engine, providing a graphical interface for configuring and running symbolic analysis.

For information about installing the plugin, see [Installation and Setup](#2). For details on the UI components, see [User Interface](#3).

## Symbolic Execution Workflow

AngryGhidra implements symbolic execution through a three-phase process:

```mermaid
flowchart TD
    subgraph "1. Configuration Phase"
        A["Set Target Addresses"] --> B["Configure Symbolic Values"]
        B --> C["Set Additional Options"]
        C --> D["Generate JSON Configuration"]
    end
    
    subgraph "2. Execution Phase"
        D --> E["Run Python Script"]
        E --> F["Angr Symbolic Execution"]
    end
    
    subgraph "3. Analysis Phase"
        F --> G["Receive Results"]
        G --> H["Display Solutions"]
        G --> I["Highlight Execution Path"]
    end

    classDef phaseStyle fill:#f9f9f9,stroke:#333,stroke-width:1px
    class "1. Configuration Phase" phaseStyle
    class "2. Execution Phase" phaseStyle
    class "3. Analysis Phase" phaseStyle
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1199-1337](), [angryghidra_script/angryghidra.py:28-170]()

## Setting Target Addresses

The first step in symbolic execution is setting the target addresses:

1. **Find Address** (required): The destination address that you want the program to reach
2. **Blank State Address** (optional): The starting address for execution (if not using program entry point)
3. **Avoid Addresses** (optional): Addresses that the execution should not pass through

```mermaid
flowchart LR
    User([User]) 
    User --> A["Set Find Address"]
    User --> B["Set Blank State (optional)"]
    User --> C["Set Avoid Addresses (optional)"]
    
    subgraph "AddressStorage"
        D["destinationAddress"]
        E["blankStateAddress"]
        F["avoidAddresses (List)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G["JSON Configuration"]
    E --> G
    F --> G
    
    G --> H["Angr Explorer Technique"]
```

### Setting Addresses Methods

1. **UI Input Fields**: Enter addresses directly in the UI fields
2. **Hotkeys**: Use keyboard shortcuts in the code listing (see [Hotkeys and Context Menu](#3.1))
3. **Context Menu**: Right-click on addresses in the code listing

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:366-456]()

## Configuring Symbolic Values

AngryGhidra allows you to define which memory regions and registers should be treated as symbolic during execution:

### Symbolic Memory Vectors

Symbolic memory vectors represent input data of a specific length at a specific memory address:

| Option | Description |
|--------|-------------|
| Address | Memory address where symbolic data should be placed |
| Length | Number of bytes for the symbolic value |

```mermaid
classDiagram
    class SymbolicVector {
        Address address
        Integer length
        claripy.BVS symbolicValue
    }
    
    class AngryGhidraUI {
        vectorAddressTF
        vectorLenTF
        storeSymbolicVector()
    }
    
    class AngrExecution {
        createSymbolicVector()
        storeInMemory()
    }
    
    AngryGhidraUI --> SymbolicVector : configures
    SymbolicVector --> AngrExecution : passed to
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:874-1009](), [angryghidra_script/angryghidra.py:76-85]()

### Symbolic Registers

You can set registers to contain symbolic values:

| Option | Description |
|--------|-------------|
| Register | Name of the register (e.g., eax, rdi) |
| Value | Concrete value OR symbolic vector (sv{length}) |

The special format `sv{length}` (e.g., `sv16`) creates a symbolic vector of the specified length in bytes.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:737-873](), [angryghidra_script/angryghidra.py:94-107]()

### Program Arguments

For executables that take command-line arguments, you can make these arguments symbolic:

| Option | Description |
|--------|-------------|
| Length | Length of each symbolic argument in bytes |

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:229-363](), [angryghidra_script/angryghidra.py:48-54]()

## Memory and State Management

### Memory Store Operations

You can specify concrete values to write to specific memory addresses before symbolic execution begins:

| Option | Description |
|--------|-------------|
| Address | Memory address to write to |
| Value | Concrete value to write (hex) |

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:574-689](), [angryghidra_script/angryghidra.py:86-92]()

### Hooks

Hooks allow you to modify program behavior at specific addresses during execution. You can create hooks to modify register values when execution reaches a particular address:

```mermaid
sequenceDiagram
    participant User
    participant AngryGhidra as "AngryGhidra GUI"
    participant Hook as "HookHandler"
    participant Angr as "Angr Engine"
    
    User->>AngryGhidra: Click "Add Hook"
    AngryGhidra->>Hook: Create hook window
    User->>Hook: Set hook address
    User->>Hook: Set instruction length
    User->>Hook: Configure register values
    Hook->>AngryGhidra: Store hook configuration
    AngryGhidra->>Angr: Pass hook information
    Angr->>Angr: Install hook_function
    Note over Angr: When execution reaches hook address
    Angr->>Angr: Modify program state according to hook
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1156-1199](), [angryghidra_script/angryghidra.py:10-26](), [angryghidra_script/angryghidra.py:109-119]()

## Running Symbolic Execution

Once you've configured all the necessary parameters:

1. Click the **Run** button to start symbolic execution
2. AngryGhidra will:
   - Create a JSON configuration file with all parameters
   - Execute the Python script with Angr
   - Monitor for results
   - Process and display solutions

```mermaid
sequenceDiagram
    participant User
    participant Provider as "AngryGhidraProvider"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr as "Angr Engine"
    
    User->>Provider: Click "Run" button
    Provider->>Provider: Validate inputs
    Provider->>Provider: Generate JSON configuration
    Provider->>Processing: preparetoRun(angrOptionsFile)
    Processing->>Python: Execute script
    Python->>Python: Parse configuration
    Python->>Angr: Configure Project
    Python->>Angr: Set up symbolic values
    Python->>Angr: Install hooks
    Python->>Angr: Create simulation manager
    Python->>Angr: Use Explorer technique
    Angr->>Angr: Run symbolic execution
    Angr->>Python: Return results
    Python->>Processing: Output execution trace
    Python->>Processing: Output solutions
    Processing->>Provider: Update UI with results
    Processing->>Provider: Highlight execution path
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336](), [angryghidra_script/angryghidra.py:121-126]()

## JSON Configuration Format

The symbolic execution configuration is passed to Angr via a JSON file with the following structure:

```
{
  "binary_file": "/path/to/binary",
  "base_address": "0x400000",
  "auto_load_libs": true|false,
  "find_address": "0x401234",
  "blank_state": "0x401000",             // Optional
  "avoid_address": "0x401100,0x401200",  // Optional
  "arguments": {                         // Optional
    "1": "10",
    "2": "10"
  },
  "vectors": {                           // Optional
    "0x404000": "16",
    "0x404100": "8"
  },
  "mem_store": {                         // Optional
    "0x404200": "0xdeadbeef"
  },
  "regs_vals": {                         // Optional
    "eax": "0x10",
    "ebx": "sv8"
  },
  "hooks": [                             // Optional
    {
      "0x401500": {
        "length": "5",
        "eax": "0x1",
        "ebx": "sv4"
      }
    }
  ]
}
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1201-1316]()

## Analyzing Results

When symbolic execution finds a solution, AngryGhidra displays:

1. **Execution Trace**: The sequence of instructions executed to reach the target
2. **Solution Values**: The specific values for:
   - Command-line arguments
   - Symbolic memory regions
   - Symbolic vectors
   - Standard input values

```mermaid
flowchart TD
    subgraph "Solution Output"
        A["Execution Trace"]
        B["Command Line Arguments"]
        C["Symbolic Memory Values"]
        D["Symbolic Register Values"]
        E["Standard Input Solutions"]
    end
    
    subgraph "Visualization"
        F["Highlighted Instructions"]
        G["Colored Addresses"]
    end
    
    A --- F
    B --- H["Solution Display Box"]
    C --- H
    D --- H
    E --- H
```

### Result Format Example

```
t:0x401000
t:0x401005
...
t:0x401234
argv[1] = b'solution_value_1'
0x404000 = b'memory_solution'
b'symbolic_vector_solution'
stdin[1] = b'input_solution'
```

The `t:` prefix indicates a trace address (an instruction that was executed).

Sources: [angryghidra_script/angryghidra.py:128-169]()

## Common Issues and Troubleshooting

| Issue | Possible Solution |
|-------|------------------|
| Execution times out | Try using more avoid addresses to narrow the search space |
| No solution found | Check that the find address is reachable from the start point |
| Incorrect results | Verify symbolic memory configurations match program's expected input format |
| Performance issues | Reduce the size of symbolic vectors or add more constraints |

## Symbolic Execution Internals

AngryGhidra leverages the Angr framework's capabilities:

```mermaid
flowchart TB
    subgraph "AngryGhidra Java Components"
        A["AngryGhidraProvider"]
        B["AngrProcessing"]
        C["UserAddressStorage"]
    end
    
    subgraph "AngryGhidra Python Components"
        D["angryghidra.py"]
    end
    
    subgraph "Angr Components"
        E["Project"]
        F["SimulationManager"]
        G["Explorer Technique"]
        H["claripy Solver"]
    end
    
    A --> C
    A --> B
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [angryghidra_script/angryghidra.py:28-126]()

### Angr Explorer Technique

The core of symbolic execution in AngryGhidra is Angr's Explorer technique, which:

1. Uses a simulation manager to maintain different execution states
2. Explores paths systematically to find the target address
3. Avoids specified addresses
4. Leverages constraint solving to determine input values

Sources: [angryghidra_script/angryghidra.py:121-126]()

## Conclusion

Symbolic execution with AngryGhidra provides an intuitive interface for leveraging Angr's powerful symbolic analysis capabilities. By properly configuring addresses, symbolic values, and constraints, you can automatically discover inputs that reach specific code locations, making it valuable for reverse engineering, vulnerability research, and CTF challenges.

For more details on how to configure specific aspects of symbolic execution, refer to the following pages:
- [Setting Execution Targets](#4.1)
- [Configuring Symbolic Memory and Registers](#4.2)
- [Analyzing Results](#4.3)

---

# Page: Setting Execution Targets

# Setting Execution Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/AngryGhidraPopupMenu.java](src/main/java/angryghidra/AngryGhidraPopupMenu.java)
- [src/main/java/angryghidra/LocalColorizingService.java](src/main/java/angryghidra/LocalColorizingService.java)
- [src/main/java/angryghidra/UserAddressStorage.java](src/main/java/angryghidra/UserAddressStorage.java)

</details>



## Purpose and Overview

This document explains how to set and manage execution targets for symbolic execution in AngryGhidra. Execution targets define where symbolic execution starts from, which code paths to find, and which addresses to avoid. Setting these targets correctly is essential for effective symbolic execution analysis.

For information about configuring symbolic memory and registers once targets are set, see [Configuring Symbolic Memory and Registers](#4.2).

## Types of Execution Targets

AngryGhidra supports three types of execution targets that control how symbolic execution behaves:

| Target Type | Purpose | Default Color | Hotkey |
|-------------|---------|---------------|--------|
| Destination Address | Specifies the target address to find a path to | Green | Z |
| Blank State Address | Defines the starting point for symbolic execution | Cyan | X |
| Avoid Addresses | Marks addresses that symbolic execution should avoid | Red | J |

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:62-128](), [src/main/java/angryghidra/LocalColorizingService.java:18-28]()

## Setting Execution Targets Workflow

```mermaid
graph TD
    A["Select Address in Listing"] --> B{"Which Target Type?"}
    B -->|"Destination" Z Key| C["Set as Destination Address"]
    B -->|"Start Point" X Key| D["Set as Blank State Address"]
    B -->|"Avoid" J Key| E["Add to Avoid Addresses"]
    
    C --> F["Address Highlighted Green"]
    D --> G["Address Highlighted Cyan"]
    E --> H["Address Highlighted Red"]
    
    F --> I["Ready for Symbolic Execution"]
    G --> I
    H --> I
```

Title: Execution Target Setting Workflow

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:62-128]()

## Setting Targets with Context Menu

AngryGhidra provides a context menu to set execution targets:

1. Right-click on an address in the Ghidra listing
2. Navigate to the AngryGhidraPlugin menu
3. Select Set → Address to Find (for destination)
4. Select Set → Blank State Address (for starting point)
5. Select Set → Avoid Address (for addresses to avoid)

```mermaid
graph LR
    A["Right-click Address"] --> B["AngryGhidraPlugin Menu"]
    B --> C["Set Submenu"]
    C --> D["Address to Find"]
    C --> E["Blank State Address"]
    C --> F["Avoid Address"]
    
    D --> G["UserAddressStorage"]
    E --> G
    F --> G
    
    G --> H["LocalColorizingService"]
    
    subgraph "System Components"
        G
        H
    end
```

Title: Context Menu and System Components Interaction

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:56-128](), [src/main/java/angryghidra/UserAddressStorage.java:18-48]()

## Setting Targets with Hotkeys

For faster operation, AngryGhidra provides hotkeys to set execution targets:

| Action | Hotkey | Code Reference |
|--------|--------|----------------|
| Set destination address | Z | [AngryGhidraPopupMenu.java:75]() |
| Set blank state address | X | [AngryGhidraPopupMenu.java:97]() |
| Add avoid address | J | [AngryGhidraPopupMenu.java:122]() |
| Unset destination address | K | [AngryGhidraPopupMenu.java:144]() |
| Unset blank state address | T | [AngryGhidraPopupMenu.java:167]() |
| Unset avoid address | P | [AngryGhidraPopupMenu.java:200]() |

To use a hotkey:
1. Select an address in the Ghidra listing
2. Press the corresponding hotkey
3. The address will be highlighted with the appropriate color

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:75-206]()

## Address Storage and Visualization System

```mermaid
classDiagram
    class AngryGhidraPopupMenu {
        -UserAddressStorage mAddressStorage
        -LocalColorizingService mColorService
        +setupActions()
    }
    
    class UserAddressStorage {
        -Address currentDestAddr
        -Address currentBlankStateAddr
        -List~Address~ currentAvoidAddresses
        +getDestinationAddress()
        +getBlankStateAddress()
        +getAvoidAddresses()
        +setDestinationAddress(Address)
        +setBlankStateAddress(Address)
        +addAvoidAddress(Address)
        +removeAvoidAddress(Address)
    }
    
    class LocalColorizingService {
        -ColorizingService mCService
        -Program mProgram
        +setColor(Address, Color)
        +resetColor(Address)
    }
    
    AngryGhidraPopupMenu --> UserAddressStorage: uses
    AngryGhidraPopupMenu --> LocalColorizingService: uses
```

Title: Address Management System Components

Sources: [src/main/java/angryghidra/UserAddressStorage.java:7-61](), [src/main/java/angryghidra/LocalColorizingService.java:9-29](), [src/main/java/angryghidra/AngryGhidraPopupMenu.java:32-33]()

## Address Targeting Process Flow

```mermaid
sequenceDiagram
    actor User
    participant Menu as "AngryGhidraPopupMenu"
    participant Storage as "UserAddressStorage"
    participant Color as "LocalColorizingService"
    participant GUI as "AngryGhidraProvider"
    
    User->>Menu: Select address and press Z
    Menu->>Storage: getDestinationAddress()
    Menu->>Color: resetColor(oldAddress)
    Menu->>Storage: setDestinationAddress(newAddress)
    Menu->>Color: setColor(newAddress, GREEN)
    Menu->>GUI: Update findAddressField
    
    User->>Menu: Select address and press X
    Menu->>Storage: getBlankStateAddress()
    Menu->>Color: resetColor(oldAddress)
    Menu->>Storage: setBlankStateAddress(newAddress)
    Menu->>Color: setColor(newAddress, CYAN)
    Menu->>GUI: Update blankStateAddressField and checkbox
    
    User->>Menu: Select address and press J
    Menu->>Storage: addAvoidAddress(address)
    Menu->>Color: setColor(address, RED)
    Menu->>GUI: Update textArea with address
```

Title: Execution Target Setting Process

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:62-128](), [src/main/java/angryghidra/UserAddressStorage.java:18-48]()

## Managing Execution Targets

### Unsetting Targets

To unset or remove execution targets:

1. **Destination Address**: Select the destination address and press `K` or use the context menu path AngryGhidraPlugin → Unset → Address to Find
2. **Blank State Address**: Select the blank state address and press `T` or use the context menu path AngryGhidraPlugin → Unset → Blank State Address
3. **Avoid Addresses**: Select an avoid address and press `P` or use the context menu path AngryGhidraPlugin → Unset → Avoid Address

When an address is unset:
- Its color highlighting is removed
- The corresponding storage fields are cleared
- Related UI elements are updated

```mermaid
graph TD
    A["Select Address to Unset"] -->|"Destination Address (K)"| B["Check if Selected Address is Current Destination"]
    A -->|"Blank State Address (T)"| C["Check if Selected Address is Current Blank State"]
    A -->|"Avoid Address (P)"| D["Check if Selected Address is in Avoid List"]
    
    B -->|"Yes"| E["Reset Color + Clear Storage + Update UI"]
    C -->|"Yes"| F["Reset Color + Clear Storage + Update UI"]
    D -->|"Yes"| G["Reset Color + Remove from List + Update UI"]
    
    B -->|"No"| H["No Action"]
    C -->|"No"| H
    D -->|"No"| H
```

Title: Target Unsetting Decision Flow

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:130-206]()

## Common Problems and Solutions

| Problem | Possible Cause | Solution |
|---------|----------------|----------|
| No path found | Destination unreachable | Try a different destination address |
| Symbolic execution hangs | Too many execution paths | Add more avoid addresses to prune paths |
| Wrong path found | Not enough constraints | Set specific avoid addresses to guide execution |
| Can't unset address | Attempting to unset at wrong location | Select the highlighted address before unsetting |

## Best Practices

1. **Start Small**: Begin with a simple path before attempting complex analyses
2. **Strategic Avoids**: Use avoid addresses to prune uninteresting paths
3. **Visual Verification**: Always confirm addresses are correctly highlighted before running
4. **Single Destination**: Set only one destination address at a time
5. **Logical Progression**: Set addresses in order: start point, destination, then avoids

Sources: [src/main/java/angryghidra/AngryGhidraPopupMenu.java:56-206]()

---

# Page: Configuring Symbolic Memory and Registers

# Configuring Symbolic Memory and Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angryghidra_script/angryghidra.py](angryghidra_script/angryghidra.py)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



This document explains how to configure symbolic memory regions and register values in AngryGhidra. These configurations are essential for effective symbolic execution, allowing you to create symbolic values that can take on any possible value during analysis. For information about setting execution targets (start, destination, and avoid addresses), see [Setting Execution Targets](#4.1).

## Overview of Symbolic Configuration in AngryGhidra

AngryGhidra provides a flexible interface for configuring symbolic memory and registers through its GUI. These configurations allow you to:

1. Create symbolic vectors (regions of memory that can take any value)
2. Write concrete values to specific memory addresses
3. Set register values (both concrete and symbolic)

The configured values are passed to the Angr backend for symbolic execution.

```mermaid
flowchart LR
    User([User]) --> GUI["AngryGhidra GUI"]
    
    subgraph "Configuration Phase"
        GUI --> SymbVectors["Configure Symbolic Vectors"]
        GUI --> MemWrites["Configure Memory Writes"]
        GUI --> RegValues["Configure Register Values"]
        SymbVectors --> JSONConfig["JSON Configuration"]
        MemWrites --> JSONConfig
        RegValues --> JSONConfig
    end
    
    subgraph "Execution Phase"
        JSONConfig --> PyScript["angryghidra.py"]
        PyScript --> AngrMem["Angr Memory Model"]
        PyScript --> AngrRegs["Angr Register Model"]
        AngrMem --> SymbExec["Symbolic Execution"]
        AngrRegs --> SymbExec
    end
    
    SymbExec --> SolDisplay["Solution Display"]
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336](), [angryghidra_script/angryghidra.py:77-107]()

## Configuring Symbolic Memory

AngryGhidra provides two ways to configure memory:

1. **Symbolic Vectors**: Create regions of memory with symbolic values
2. **Memory Writes**: Write concrete values to specific memory addresses

### Symbolic Vectors

Symbolic vectors are regions of memory that can take any possible value during symbolic execution. To configure symbolic vectors:

1. In the "Store symbolic vector" section, enter:
   - **Address**: The memory address where the symbolic vector should start (in hexadecimal)
   - **Length**: The length of the symbolic vector in bytes
2. Click the "+" button to add more symbolic vectors if needed

When you run the analysis, Angr will create a symbolic bitvector for each configured vector and store it at the specified address.

```mermaid
flowchart TB
    subgraph "GUI Configuration"
        VectorAddr["Address Input (Hex)"]
        VectorLen["Length Input (Decimal)"]
        AddBtn["+ Button"]
        VectorAddr --> JSON["vectors JSON"]
        VectorLen --> JSON
    end
    
    subgraph "Angr Processing"
        JSON --> CreateBVS["Create Symbolic Bitvector\nclaripy.BVS('input', length*8)"]
        CreateBVS --> StoreMem["Store in Memory\nstate.memory.store(addr, vector)"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:874-1009](), [angryghidra_script/angryghidra.py:77-84]()

### Memory Writes

Memory writes allow you to set concrete values at specific memory addresses. To configure memory writes:

1. In the "Write to memory" section, enter:
   - **Address**: The memory address to write to (in hexadecimal)
   - **Value**: The value to write (in hexadecimal)
2. Click the "+" button to add more memory writes if needed

When you run the analysis, Angr will write the specified values to the specified addresses in memory.

```mermaid
flowchart TB
    subgraph "GUI Configuration"
        StoreAddr["Address Input (Hex)"]
        StoreVal["Value Input (Hex)"]
        AddBtn["+ Button"]
        StoreAddr --> JSON["mem_store JSON"]
        StoreVal --> JSON
    end
    
    subgraph "Angr Processing"
        JSON --> CreateBVV["Create Concrete Bitvector\nstate.solver.BVV(value, bits)"]
        CreateBVV --> StoreMem["Store in Memory\nstate.memory.store(addr, value)"]
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:546-689](), [angryghidra_script/angryghidra.py:87-92]()

## Configuring Symbolic Registers

Registers can be set to either concrete values or symbolic values. To configure registers:

1. In the "Registers" section, enter:
   - **Register**: The name of the register (e.g., "rax", "eax", "r0")
   - **Value**: The value to set the register to, which can be:
     - A hexadecimal number (e.g., "0x1234")
     - A decimal number (e.g., "1234")
     - A symbolic vector, specified as "sv{length}" (e.g., "sv16" for a 16-byte symbolic vector)
2. Click the "+" button to add more register configurations if needed

When you run the analysis, Angr will set the registers to the specified values. If a value is specified as a symbolic vector, Angr will create a symbolic bitvector and set the register to that value.

```mermaid
flowchart TB
    subgraph "GUI Configuration"
        RegInput["Register Input (e.g., 'rax')"]
        ValInput["Value Input (e.g., '0x1234' or 'sv16')"]
        AddBtn["+ Button"]
        RegInput --> JSON["regs_vals JSON"]
        ValInput --> JSON
    end
    
    subgraph "Angr Processing"
        JSON --> IsSymbolic{"Is value symbolic?\n(starts with 'sv')"}
        IsSymbolic -->|Yes| CreateBVS["Create Symbolic Bitvector\nclaripy.BVS('symvector', length*8)"]
        IsSymbolic -->|No| CreateInt["Convert to Integer\nint(value, 0)"]
        CreateBVS --> SetReg["Set Register\nsetattr(state.regs, reg, value)"]
        CreateInt --> SetReg
    end
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:737-873](), [angryghidra_script/angryghidra.py:95-107]()

## GUI Components for Symbolic Configuration

The AngryGhidra GUI provides dedicated panels for configuring symbolic memory and registers:

```mermaid
classDiagram
    class AngryGhidraProvider {
        -vectorsPanel: JPanel
        -writeMemoryPanel: JPanel
        -regPanel: JPanel
        -vectors: HashMap
        -memStore: HashMap
        -presetRegs: HashMap
        +buildPanel()
        +symbolicVectorInputCheck()
    }
    
    class VectorsPanel {
        -vectorAddressTF: IntegerTextField
        -vectorLenTF: IntegerTextField
        -btnAddMem: JButton
    }
    
    class WriteMemoryPanel {
        -memStoreAddrTF: IntegerTextField
        -memStoreValueTF: IntegerTextField
        -btnAddWM: JButton
    }
    
    class RegPanel {
        -registerTF: JTextField
        -valueTF: JTextField
        -btnAddButton: JButton
    }
    
    AngryGhidraProvider --> VectorsPanel : contains
    AngryGhidraProvider --> WriteMemoryPanel : contains
    AngryGhidraProvider --> RegPanel : contains
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:55-113]()

## JSON Configuration Format

When you run an analysis, AngryGhidra collects all your symbolic configurations and creates a JSON file that is passed to the Angr backend. The fields related to symbolic memory and registers are:

- `vectors`: A mapping of memory addresses to vector lengths for symbolic memory regions
- `mem_store`: A mapping of memory addresses to values for concrete memory writes
- `regs_vals`: A mapping of register names to values (concrete or symbolic)

Example JSON configuration:

```json
{
  "vectors": {
    "0x1000": "16",
    "0x2000": "32"
  },
  "mem_store": {
    "0x3000": "0x41414141",
    "0x3004": "0x42424242"
  },
  "regs_vals": {
    "rax": "0x1234",
    "rbx": "sv8",
    "rcx": "42"
  }
}
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1252-1290]()

## Symbolic Vector Processing in Angr

The Angr backend processes symbolic configurations as follows:

1. **Symbolic Vectors in Memory**:
   - For each entry in the `vectors` field, create a symbolic bitvector (`claripy.BVS('input', length*8)`)
   - Store the bitvector in memory at the specified address (`state.memory.store(addr, bitvector)`)

2. **Memory Writes**:
   - For each entry in the `mem_store` field, create a concrete bitvector (`state.solver.BVV(value, bits)`)
   - Store the value in memory at the specified address (`state.memory.store(addr, value)`)

3. **Register Values**:
   - For each entry in the `regs_vals` field:
     - If the value starts with "sv", create a symbolic bitvector (`claripy.BVS('symvector', length*8)`)
     - Otherwise, convert the value to an integer
     - Set the register to the value (`setattr(state.regs, register, value)`)

Sources: [angryghidra_script/angryghidra.py:77-107]()

## Using Symbolic Vectors Effectively

Symbolic vectors are powerful tools for binary analysis, but using them effectively requires some understanding of how they work. Here are some tips:

- Use symbolic vectors for input data that you want Angr to find a solution for
- Use concrete values for data that you know should have specific values
- The length of a symbolic vector should match the expected input length
- Register symbolic vectors (e.g., "sv8" for an 8-byte vector) are useful for setting up function arguments
- Memory symbolic vectors are useful for setting up data structures or buffers

When analysis completes, AngryGhidra will display the concrete values for any symbolic vectors that were part of a solution path. For more information on analyzing results, see [Analyzing Results](#4.3).

Sources: [angryghidra_script/angryghidra.py:146-159]()

## Common Use Cases

Here are some common scenarios where you might use symbolic memory and registers:

| Scenario | Configuration Approach |
|----------|------------------------|
| Finding a password | Create a symbolic vector at the address where the password is stored |
| Solving a crackme | Set relevant registers to symbolic values to find input constraints |
| Bypassing input validation | Create symbolic vectors for user inputs and find values that bypass checks |
| Exploiting a buffer overflow | Create a symbolic vector for the input buffer and find values that cause desired program flow |
| Reversing an algorithm | Set memory or registers to symbolic values and analyze the constraints in the solution |

Sources: [angryghidra_script/angryghidra.py:146-167]()

---

# Page: Analyzing Results

# Analyzing Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/AngrProcessing.java](src/main/java/angryghidra/AngrProcessing.java)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



This page explains how to interpret and work with the results generated by AngryGhidra after performing symbolic execution. It covers understanding solution outputs, analyzing execution traces, and troubleshooting common issues. For information about configuring symbolic execution parameters, see [Configuring Symbolic Memory and Registers](#4.2).

## Result Components

After running symbolic execution with AngryGhidra, the plugin provides two main types of results:

1. **Solution Output** - Text representation of the solution found by Angr, including concrete values that satisfy the constraints.
2. **Execution Trace Visualization** - Highlighting of the executed code path in the Ghidra listing.

```mermaid
flowchart TD
    A["Symbolic Execution Completes"] --> B{"Solution Found?"}
    B -->|"Yes"| C["Display Solution Text"]
    B -->|"No"| D["Display 'No Solution' Message"]
    C --> E["Highlight Execution Trace"]
    E --> F["Analyze Highlighted Path"]
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:87-109]()

## Understanding the Solution Output

When AngryGhidra successfully finds a solution, it displays the result in the solution text area at the bottom of the interface. The solution text typically includes:

- Input values that satisfy all constraints
- Register state at the target address
- Memory values at key addresses

The format of the solution depends on the analysis type but generally represents what inputs are needed to reach the destination address from the start address while avoiding any specified avoid addresses.

```mermaid
classDiagram
    class "AngrProcessing" {
        -String solution
        -List~String~ traceList
        +setSolutionExternal(String)
        +preparetoRun(File)
        +clearTraceList(boolean)
    }
    
    class "AngryGhidraProvider" {
        -JTextArea solutionTextArea
        -JLabel statusLabelFound
        -JScrollPane scrollSolutionTextArea
        +getSolutionTextArea()
        +getStatusLabelFound()
        +getScrollSolutionTextArea()
    }
    
    "AngrProcessing" --> "AngryGhidraProvider" : displays results in
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:93-97](), [src/main/java/angryghidra/AngryGhidraProvider.java:1026-1032]()

### Example Solution Format

Solution outputs typically appear in this format:

```
[+] Found a solution!
[+] Solution for stdin: b'input_string_here'
[+] Additional concrete values:
    memAddress1: value1
    memAddress2: value2
[+] Register values:
    rax: 0x12345678
    rbx: 0x00000001
    ...
```

The solution text provides concrete values that can be used as inputs to the program to reach the specified destination address.

Sources: [src/main/java/angryghidra/AngrProcessing.java:164-165]()

## Trace Visualization

One of the most powerful features of AngryGhidra is the visualization of the execution trace directly in the Ghidra code listing. This trace shows the path that the symbolic execution engine followed to reach the destination address.

```mermaid
sequenceDiagram
    participant Python as "angryghidra.py"
    participant Processing as "AngrProcessing"
    participant Color as "LocalColorizingService"
    participant Listing as "Ghidra Code Listing"
    
    Python->>Processing: Provide trace addresses
    Note over Python,Processing: Prefixed with "t:" in output
    Processing->>Processing: Store in traceList
    Processing->>Color: setColor(address, color)
    Color->>Listing: Highlight address in listing
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:97-105](), [src/main/java/angryghidra/AngrProcessing.java:161-163]()

### Interpreting the Trace

When analysis completes, addresses in the execution path are highlighted in the Ghidra code listing with a light yellow color (HSB: 247, 224, 98). The trace visualizes:

- Instructions executed from start to destination
- Path taken by the symbolic execution engine
- Branches that were followed to reach the destination

The addresses in the trace are those that were printed with the prefix "t:" in the output from the Python script.

Sources: [src/main/java/angryghidra/AngrProcessing.java:101-102](), [src/main/java/angryghidra/AngrProcessing.java:161-163]()

## Working with Results

### Distinguishing Types of Addresses

The visualization system is careful to preserve special address highlighting:

| Address Type | Display Behavior |
|--------------|------------------|
| Execution trace | Highlighted in light yellow |
| Start address | Maintains its original highlight color |
| Destination address | Maintains its original highlight color |
| Avoid addresses | Maintain their original highlight color (typically red) |

Sources: [src/main/java/angryghidra/AngrProcessing.java:216-228]()

### Clearing the Trace

You can clear the execution trace visualization in two ways:

1. **Partial Clear** - Running a new analysis will automatically clear previous trace highlights while preserving start/destination/avoid address highlighting
2. **Full Reset** - Clicking the "Reset" button will clear all highlighting, including start/destination/avoid addresses

The `clearTraceList` method handles removing the trace highlighting, with the `fullReset` parameter determining whether to preserve special addresses.

Sources: [src/main/java/angryghidra/AngrProcessing.java:230-248](), [src/main/java/angryghidra/AngryGhidraProvider.java:1339-1464]()

```mermaid
flowchart TD
    Reset["Reset Button Click"] -->|"fullReset=true"| FullReset["Clear All Highlights\nReset All Options"]
    NewRun["New Run Button Click"] -->|"fullReset=false"| PartialReset["Clear Only Trace Highlights\nPreserve Special Addresses"]
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:230-248](), [src/main/java/angryghidra/AngryGhidraProvider.java:1051-1055]()

## Troubleshooting Results

### Common Issues

1. **No Solution Found**
   - If the analysis completes but no solution is found, you'll see the message "[–] No Solution!"
   - This means Angr couldn't find a path from the start to the destination address that satisfies all constraints

2. **Execution Taking Too Long**
   - You can stop a long-running analysis by clicking the "Stop" button
   - This will terminate the symbolic execution and reset the status

3. **Unexpected Solution Values**
   - If the solution contains unexpected values, check if your constraints correctly model the program behavior
   - Consider adding additional hooks or modifying memory/register values

Sources: [src/main/java/angryghidra/AngrProcessing.java:106-108](), [src/main/java/angryghidra/AngryGhidraProvider.java:1034-1044]()

### Analyzing Failed Results

If your analysis doesn't produce the expected result:

1. Verify the start and destination addresses are correctly set
2. Check if avoid addresses might be blocking valid paths
3. Ensure registers and memory are properly initialized
4. Consider if the program might be using features unsupported by Angr (certain system calls, complex floating-point operations, etc.)
5. Try simplifying the problem by analyzing smaller portions of the code

## Example Analysis Workflow

A typical workflow for analyzing results includes:

1. Run the symbolic execution
2. Check the status label to confirm if a solution was found
3. Examine the solution text to understand the required inputs
4. Study the highlighted trace in the code listing to understand the path
5. Use the solution values as inputs to the program to verify the result
6. If needed, refine your constraints and rerun the analysis

Sources: [src/main/java/angryghidra/AngrProcessing.java:87-109](), [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1336]()

## Integration with Ghidra

The results analysis system in AngryGhidra tightly integrates with Ghidra's native code display. This allows you to seamlessly switch between:

- Examining the symbolic execution results
- Looking at the decompiled C pseudocode
- Investigating the assembly listing
- Using Ghidra's other analysis features alongside AngryGhidra results

This integration enables powerful workflows combining traditional reverse engineering with symbolic execution techniques.

Sources: [src/main/java/angryghidra/AngrProcessing.java:97-105]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/AngryGhidraPlugin.java](src/main/java/angryghidra/AngryGhidraPlugin.java)
- [src/main/java/angryghidra/AngryGhidraProvider.java](src/main/java/angryghidra/AngryGhidraProvider.java)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the AngryGhidra architecture, explaining the internal components and their interactions. It is intended for developers and advanced users who need to understand how AngryGhidra integrates with Ghidra and Angr under the hood. For information about using AngryGhidra, see [Overview](#1), and for installation instructions, see [Installation and Setup](#2).

## High-Level Architecture

AngryGhidra follows a layered architecture that bridges Ghidra (Java) with Angr (Python), enabling symbolic execution within the Ghidra interface.

```mermaid
graph TD
    subgraph "Ghidra Framework"
        GhidraUI["Ghidra UI"]
        GhidraProgramAPI["Ghidra Program API"]
    end
    
    subgraph "AngryGhidra Plugin Architecture"
        AGPlugin["AngryGhidraPlugin"]
        AGProvider["AngryGhidraProvider"]
        AGPopup["AngryGhidraPopupMenu"]
        UserAddrStorage["UserAddressStorage"]
        ColorService["LocalColorizingService"]
        Processing["AngrProcessing"]
        HookHandler["HookHandler"]
    end
    
    subgraph "External Components"
        PythonScript["angryghidra.py"]
        AngrFramework["Angr Symbolic Execution"]
        ClaripySolver["Claripy Solver"]
    end
    
    GhidraUI --> AGPlugin
    GhidraProgramAPI --> AGPlugin
    
    AGPlugin --> AGProvider
    AGPlugin --> AGPopup
    AGPlugin --> UserAddrStorage
    AGPopup --> UserAddrStorage
    AGProvider --> HookHandler
    AGProvider --> Processing
    Processing --> ColorService
    Processing --> PythonScript
    PythonScript --> AngrFramework
    AngrFramework --> ClaripySolver
```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-55](), [src/main/java/angryghidra/AngryGhidraProvider.java:47-129]()

## Core Component Architecture

AngryGhidra is built around several key Java components that handle different aspects of the system.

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
        +getAddressStorage()
        +getProvider()
    }
    
    class AngryGhidraProvider {
        -Program thisProgram
        -LocalColorizingService mColorService
        -HookHandler hookHandler
        -AngrProcessing angrProcessing
        -UserAddressStorage addressStorage
        -HashMap hooks
        +setColorService()
        +resetState()
        +buildPanel()
        +symbolicVectorInputCheck()
    }
    
    class UserAddressStorage {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
        +getDestinationAddress()
        +setDestinationAddress()
        +getBlankStateAddress()
        +setBlankStateAddress()
        +getAvoidAddresses()
        +addAvoidAddress()
        +removeAvoidAddress()
        +clearAvoidAddresses()
    }
    
    class LocalColorizingService {
        +setDefaultColor()
        +resetColor()
        +colorDestination()
        +colorBlankState()
        +colorAvoid()
    }
    
    class AngrProcessing {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +preparetoRun(File)
        +runAngr(String, String, String)
        +clearTraceList(boolean)
    }
    
    AngryGhidraPlugin --> AngryGhidraProvider : creates
    AngryGhidraPlugin --> AngryGhidraPopupMenu : creates
    AngryGhidraPlugin --> UserAddressStorage : creates
    AngryGhidraPlugin --> LocalColorizingService : creates
    AngryGhidraProvider ..> UserAddressStorage : uses
    AngryGhidraProvider ..> LocalColorizingService : uses
    AngryGhidraProvider --> AngrProcessing : creates
    AngryGhidraProvider --> HookHandler : creates
    AngrProcessing ..> UserAddressStorage : uses
    AngrProcessing ..> LocalColorizingService : uses
    AngryGhidraPopupMenu ..> UserAddressStorage : uses
    AngryGhidraPopupMenu ..> LocalColorizingService : uses
```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-55](), [src/main/java/angryghidra/AngryGhidraProvider.java:47-129]()

## Component Descriptions

### 1. AngryGhidraPlugin

This is the main plugin class that integrates with Ghidra's plugin framework. It:
- Initializes core components
- Handles program activation events
- Creates and manages the provider, popup menu, and address storage

The plugin is the entry point for the AngryGhidra integration and orchestrates the core components.

```
@PluginInfo(
    status = PluginStatus.STABLE,
    packageName = MiscellaneousPluginPackage.NAME,
    category = PluginCategoryNames.ANALYSIS,
    shortDescription = "Use angr in Ghidra",
    description = "One-click symbolic execution using angr in Ghidra"
)
```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:11-55]()

### 2. AngryGhidraProvider

The provider is responsible for creating and managing the main user interface components. It:
- Builds the GUI panels
- Handles user input and configuration
- Manages GUI state
- Coordinates execution of symbolic analysis
- Processes and displays results

The provider contains a significant amount of UI code and manages several panels:
- Main options panel
- Custom symbolic options
- Arguments panel
- Hook options panel
- Status panel

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:47-1605]()

### 3. UserAddressStorage

This component stores and manages the addresses used in symbolic execution:
- Destination address (where we want execution to reach)
- Blank state address (starting point)
- Avoid addresses (paths to avoid)

The storage serves as a central repository for addresses that are shared between different components.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:62](), [src/main/java/angryghidra/AngryGhidraPlugin.java:23]()

### 4. LocalColorizingService

Responsible for highlighting addresses in the Ghidra interface, this service:
- Colors destination addresses
- Colors starting addresses
- Colors addresses to avoid
- Resets colors when configuration changes

This visual feedback helps users understand the symbolic execution parameters.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:59](), [src/main/java/angryghidra/AngryGhidraPlugin.java:24]()

### 5. AngrProcessing

This component bridges the Java and Python parts of the system. It:
- Prepares execution configuration
- Invokes the Python script
- Processes results from Angr
- Updates the UI with execution traces and solutions

AngrProcessing is created by the AngryGhidraProvider and uses both the UserAddressStorage and LocalColorizingService.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:61](), [src/main/java/angryghidra/AngryGhidraProvider.java:129]()

### 6. HookHandler

Manages hooks that modify program execution during symbolic analysis. Hooks allow users to:
- Skip portions of code
- Specify register values at specific addresses
- Modify memory during execution

The hook handler provides a separate window for configuring hooks.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:60](), [src/main/java/angryghidra/AngryGhidraProvider.java:1159-1167]()

## Execution Flow

The following sequence diagram illustrates the typical execution flow when using AngryGhidra:

```mermaid
sequenceDiagram
    participant User
    participant AGPlugin as "AngryGhidraPlugin"
    participant AGProvider as "AngryGhidraProvider"
    participant AddrStorage as "UserAddressStorage"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr as "Angr Framework"
    
    User->>AGPlugin: Activate plugin
    AGPlugin->>AGProvider: Create provider
    AGPlugin->>AddrStorage: Create address storage
    
    User->>AGProvider: Configure execution options
    User->>AGProvider: Set registers/memory
    User->>AGProvider: Configure hooks (optional)
    
    User->>AGProvider: Click Run
    AGProvider->>AGProvider: Generate JSON configuration
    AGProvider->>Processing: preparetoRun(angrFile)
    Processing->>Python: Execute script with config
    Python->>Angr: Perform symbolic execution
    Angr->>Python: Return execution paths and solutions
    Python->>Processing: Return results
    Processing->>AGProvider: Update UI with results
    Processing->>AddrStorage: Update addresses
    AGProvider->>User: Display solution and traces
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1200-1337]()

## Configuration and Data Exchange

AngryGhidra uses JSON for configuration data exchange between the Java and Python components. The configuration includes:

| Configuration Category | Description | JSON Field |
|------------------------|-------------|------------|
| Binary Information | Path to binary file and base address | `binary_file`, `base_address` |
| Execution Targets | Addresses to find, avoid, and start from | `find_address`, `avoid_address`, `blank_state` |
| Arguments | Program arguments for execution | `arguments` |
| Memory | Symbolic memory regions | `vectors` |
| Register Values | Register states to set | `regs_vals` |
| Memory Values | Memory values to set | `mem_store` |
| Hooks | Code hook definitions | `hooks` |
| Options | General options like auto loading libraries | `auto_load_libs` |

The configuration is written to a temporary JSON file that is read by the Python script:

```json
{
  "auto_load_libs": false,
  "find_address": "0x401234",
  "avoid_address": "0x401240,0x401245",
  "binary_file": "/path/to/binary",
  "base_address": "0x400000",
  "vectors": {"0x500000": "16"},
  "regs_vals": {"rax": "sv16"},
  "hooks": [...]
}
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1206-1317](), [src/main/java/angryghidra/AngryGhidraProvider.java:1328-1334]()

## Technical Workflows

### Address Management Workflow

```mermaid
flowchart TD
    Start["User sets address"] --> Check{"Is address\nalready set?"}
    Check -->|Yes| ResetOld["Reset old address color"]
    Check -->|No| SetNew["Set new address"]
    ResetOld --> SetNew
    SetNew --> Store["Store in UserAddressStorage"]
    Store --> Highlight["Highlight in Ghidra UI"]
    
    UserInput["User input methods"] --> PopupMenu["Popup Menu (context menu)"]
    UserInput --> HotKey["Hotkeys (X, Z, J)"]
    UserInput --> Manual["Manual input in form"]
    
    PopupMenu --> Start
    HotKey --> Start
    Manual --> Start
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:368-405](), [src/main/java/angryghidra/AngryGhidraProvider.java:417-439]()

### Symbolic Execution Configuration Workflow

```mermaid
flowchart TD
    User["User configures options"] --> ValidateInputs["Validate input fields"]
    ValidateInputs --> CreateJSON["Create JSON configuration"]
    CreateJSON --> WriteFile["Write to temporary file"]
    WriteFile --> Execution["Execute angryghidra.py"]
    Execution --> ProcessResults["Process execution results"]
    ProcessResults --> DisplayResults["Display results in UI"]
    
    subgraph "Configuration Options"
        MainOptions["Main options\n- Auto load libs\n- Find address\n- Avoid addresses\n- Blank state"]
        SymbolicOptions["Symbolic options\n- Memory vectors\n- Memory values\n- Register values"]
        HookOptions["Hook options\n- Skip functions\n- Replace functionality"]
        ArgumentsOptions["Program arguments"]
    end
    
    User --> MainOptions
    User --> SymbolicOptions
    User --> HookOptions
    User --> ArgumentsOptions
    
    MainOptions --> ValidateInputs
    SymbolicOptions --> ValidateInputs
    HookOptions --> ValidateInputs
    ArgumentsOptions --> ValidateInputs
```

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1206-1335]()

## Integration with Ghidra

AngryGhidra integrates with Ghidra through the plugin architecture. Key integration points include:

1. **Plugin Registration** - Uses the `@PluginInfo` annotation to register with Ghidra
2. **Program Navigation** - Accesses the current program being analyzed
3. **UI Integration** - Creates components in Ghidra's UI
4. **Address Handling** - Works with Ghidra's addressing system
5. **Visualization** - Highlights addresses in Ghidra's code browser

The plugin extends `ProgramPlugin` which gives it access to program activation events and the current program being analyzed.

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:11-19](), [src/main/java/angryghidra/AngryGhidraPlugin.java:36-40]()

## Integration with Angr

AngryGhidra communicates with Angr through a Python script that acts as a bridge:

1. **Configuration Passing** - Creates JSON configuration file with execution parameters
2. **Script Execution** - Launches the Python script with the configuration
3. **Result Processing** - Processes the execution results returned by the script

The AngrProcessing component is responsible for handling this integration and manages the execution of the Python script.

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:1328-1334](), [src/main/java/angryghidra/AngryGhidraProvider.java:1334]()

## Technical Limitations and Considerations

1. **Platform Differences** - The code handles Windows vs. non-Windows path differences
2. **Temporary Files** - Uses the system's temporary directory for file exchange
3. **Process Communication** - Communication between Java and Python is file-based
4. **UI Dependencies** - Heavy reliance on Swing components for the interface
5. **State Management** - Complex state handling for the UI components

Sources: [src/main/java/angryghidra/AngryGhidraProvider.java:155-159](), [src/main/java/angryghidra/AngryGhidraProvider.java:1311-1316]()

---

# Page: Plugin Integration

# Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/AngryGhidraPlugin.java](src/main/java/angryghidra/AngryGhidraPlugin.java)
- [src/main/java/angryghidra/LocalColorizingService.java](src/main/java/angryghidra/LocalColorizingService.java)

</details>



This document explains how AngryGhidra integrates with the Ghidra platform as a plugin. It covers the plugin registration, component architecture, and key integration points with Ghidra's framework. For information about how AngryGhidra communicates with the Angr symbolic execution engine, see [Angr Backend](#5.2).

## Plugin Registration and Initialization

AngryGhidra registers with Ghidra using the standard plugin architecture by extending the `ProgramPlugin` class and using the `@PluginInfo` annotation. This approach provides the foundation for integrating with Ghidra's services and lifecycle.

```mermaid
classDiagram
    class ProgramPlugin {
        +ProgramPlugin(PluginTool tool)
        #programActivated(Program)
        #programDeactivated(Program)
    }
    
    class AngryGhidraPlugin {
        -PluginTool mTool
        -Program mProgram
        -AngryGhidraProvider provider
        -AngryGhidraPopupMenu popup
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +AngryGhidraPlugin(PluginTool tool)
        #programActivated(Program)
        +provideColorService()
        +getProvider()
        +getAddressStorage()
    }
    
    ProgramPlugin <|-- AngryGhidraPlugin : "extends"
```

The plugin initialization follows a two-phase process:

1. **Plugin Construction**: When Ghidra loads the plugin, it instantiates the `AngryGhidraPlugin` class, initializing core components like `UserAddressStorage`, `AngryGhidraProvider`, and `AngryGhidraPopupMenu`.

2. **Program Activation**: When a program (binary) is loaded in Ghidra, the `programActivated()` method is called, which initializes program-specific components and services like `LocalColorizingService`.

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:27-33](), [src/main/java/angryghidra/AngryGhidraPlugin.java:35-40]()

## Component Architecture

AngryGhidra's integration with Ghidra is structured around several key components that interact with different parts of Ghidra's framework:

```mermaid
graph TD
    A["AngryGhidraPlugin"] --> B["AngryGhidraProvider"]
    A --> C["AngryGhidraPopupMenu"]
    A --> D["UserAddressStorage"]
    A --> E["LocalColorizingService"]
    B --> F["AngrProcessing"]
    B --> G["HookHandler"]
```

Each component serves a specific role in the plugin integration:

| Component | Role | Integration Point |
|-----------|------|------------------|
| `AngryGhidraPlugin` | Main plugin class | Extends `ProgramPlugin` to hook into Ghidra |
| `AngryGhidraProvider` | Provides the UI panel | Integrates with Ghidra's window system |
| `AngryGhidraPopupMenu` | Adds context menu actions | Extends Ghidra's popup menu system |
| `UserAddressStorage` | Stores address information | Works with Ghidra's Address objects |
| `LocalColorizingService` | Highlights addresses | Uses Ghidra's `ColorizingService` |
| `AngrProcessing` | Processes symbolic execution | Bridges Ghidra and the Python backend |
| `HookHandler` | Manages execution hooks | Modifies analysis behavior |

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:19-25]()

## Integration with Ghidra Services

AngryGhidra integrates with Ghidra's service architecture to access platform capabilities. A key example is the integration with the `ColorizingService`:

```mermaid
sequenceDiagram
    participant Plugin as "AngryGhidraPlugin"
    participant LCS as "LocalColorizingService"
    participant Tool as "PluginTool"
    participant CS as "ColorizingService"
    participant Prog as "Program"
    
    Plugin->>LCS: new LocalColorizingService(tool, program)
    LCS->>Tool: tool.getService(ColorizingService.class)
    Tool-->>LCS: ColorizingService instance
    
    Note over LCS,CS: When setting colors
    LCS->>Prog: startTransaction("setColor")
    Prog-->>LCS: transactionID
    LCS->>CS: setBackgroundColor(address, address, color)
    LCS->>Prog: endTransaction(transactionID, true)
```

The `LocalColorizingService` wraps Ghidra's `ColorizingService`, providing a simplified interface for highlighting addresses in the program listing. It handles program transactions to ensure thread safety and proper undo/redo functionality.

Sources: [src/main/java/angryghidra/LocalColorizingService.java:13-16](), [src/main/java/angryghidra/LocalColorizingService.java:24-28]()

## Plugin Lifecycle Management

AngryGhidra follows Ghidra's plugin lifecycle management patterns:

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Initialized
    Initialized --> Inactive
    Inactive --> Initialized
    Inactive --> [*]
    
    note right of Created: "Plugin loaded"
    note right of Created-->Initialized: "Program activated"
    note right of Initialized-->Inactive: "Program deactivated"
    note right of Inactive-->Initialized: "Program activated"
    note right of Inactive-->[*]: "Plugin unloaded"
```

The lifecycle is managed through several key methods:

1. **Constructor**: Initializes core components that exist regardless of whether a program is loaded.
   ```java
   public AngryGhidraPlugin(PluginTool tool) {
       super(tool);
       mTool = tool;
       addressStorage = new UserAddressStorage();
       provider = new AngryGhidraProvider(this, getName(), mProgram);
       popup = new AngryGhidraPopupMenu(this);
   }
   ```

2. **programActivated**: Called when a program is loaded, initializes program-specific components.
   ```java
   @Override
   protected void programActivated(Program program) {
       mProgram = program;
       provider.setProgram(program);
       provideColorService();
   }
   ```

3. **provideColorService**: Initializes the coloring service and connects it to other components.
   ```java
   public void provideColorService() {
       colorService = new LocalColorizingService(mTool, mProgram);
       popup.setColorService(colorService);
       provider.setColorService(colorService);
   }
   ```

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:27-33](), [src/main/java/angryghidra/AngryGhidraPlugin.java:35-40](), [src/main/java/angryghidra/AngryGhidraPlugin.java:42-46]()

## Integration with Ghidra's UI

AngryGhidra integrates with Ghidra's user interface in two primary ways:

1. **Tool Window**: The `AngryGhidraProvider` creates a tool window in Ghidra's interface where users can configure and run symbolic execution.

2. **Context Menu**: The `AngryGhidraPopupMenu` adds custom actions to Ghidra's context menu, allowing users to set addresses and trigger functions directly from the listing or decompiler views.

This integration allows AngryGhidra to provide a seamless user experience within Ghidra's existing interface.

## Component Communication

The components of AngryGhidra communicate through a combination of direct references and shared data structures:

```mermaid
graph TD
    A["AngryGhidraPlugin"] -->|"provides"| B["UserAddressStorage"]
    C["AngryGhidraPopupMenu"] -->|"uses"| B
    D["AngryGhidraProvider"] -->|"uses through AngrProcessing"| B
    A -->|"creates"| E["LocalColorizingService"]
    A -->|"passes to"| C
    A -->|"passes to"| D
```

This communication pattern allows components to share data while maintaining separation of concerns:

- `AngryGhidraPlugin` acts as the central coordinator
- `UserAddressStorage` serves as a shared data repository
- `LocalColorizingService` provides a common service for all components

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:42-46](), [src/main/java/angryghidra/AngryGhidraPlugin.java:48-54]()

## Plugin Metadata and Registration

The plugin provides metadata to Ghidra through the `@PluginInfo` annotation:

```java
@PluginInfo(
    status = PluginStatus.STABLE,
    packageName = MiscellaneousPluginPackage.NAME,
    category = PluginCategoryNames.ANALYSIS,
    shortDescription = "Use angr in Ghidra",
    description = "One-click symbolic execution using angr in Ghidra"
)
```

This metadata:
- Categorizes AngryGhidra as an analysis plugin
- Places it in the Miscellaneous package
- Provides descriptions for the Ghidra plugin browser

Sources: [src/main/java/angryghidra/AngryGhidraPlugin.java:11-17]()

## Summary

AngryGhidra's integration with Ghidra follows standard plugin architecture patterns:

1. It extends `ProgramPlugin` to hook into Ghidra's plugin system
2. It uses annotations to register with Ghidra
3. It leverages Ghidra's services (particularly the `ColorizingService`)
4. It integrates with Ghidra's UI through providers and popup menus
5. It follows Ghidra's lifecycle management patterns

This architecture allows AngryGhidra to provide symbolic execution capabilities while maintaining seamless integration with Ghidra's existing features and user interface.

---

# Page: Angr Backend

# Angr Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angryghidra_script/angryghidra.py](angryghidra_script/angryghidra.py)
- [src/main/java/angryghidra/AngrProcessing.java](src/main/java/angryghidra/AngrProcessing.java)

</details>



## Purpose and Scope

This document details how AngryGhidra communicates with and leverages the angr symbolic execution engine. It explains the internal mechanisms that bridge between Ghidra (Java) and angr (Python), including configuration transmission, execution management, and result processing. For information about the user interface aspects, see [User Interface](#3), and for details about how addresses are managed visually, see [Address Management System](#5.3).

## Architecture Overview

The Angr Backend consists of two primary components that work together to enable symbolic execution within Ghidra:

1. **Java Component** (`AngrProcessing.java`): Responsible for preparing execution configuration, launching the Python script, processing results, and updating the GUI.
  
2. **Python Component** (`angryghidra.py`): Interfaces directly with the angr framework, performing the actual symbolic execution based on the configuration provided.

```mermaid
flowchart TB
    subgraph "AngryGhidra Plugin (Java)"
        Provider["AngryGhidraProvider"]
        AddressStorage["UserAddressStorage"]
        ColorService["LocalColorizingService"]
        Processing["AngrProcessing"]
    end
    
    subgraph "Angr Backend (Python)"
        Script["angryghidra.py"]
        AngrFramework["angr Framework"]
        Claripy["claripy Solver"]
    end
    
    Provider -- "Pass configuration\nand initiate execution" --> Processing
    AddressStorage -- "Supply addresses" --> Processing
    Processing -- "Write JSON config\nExecute Python script" --> Script
    Script -- "Parse JSON\nConfigure execution" --> AngrFramework
    AngrFramework -- "Create solver constraints" --> Claripy
    Claripy -- "Return solutions" --> AngrFramework
    AngrFramework -- "Return execution paths" --> Script
    Script -- "Output solution & trace" --> Processing
    Processing -- "Update UI" --> Provider
    Processing -- "Highlight trace" --> ColorService
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:19-249](), [angryghidra_script/angryghidra.py:1-177]()

## Communication Flow

The communication between AngryGhidra and the angr framework follows a specific sequence:

```mermaid
sequenceDiagram
    participant Provider as "AngryGhidraProvider"
    participant Processing as "AngrProcessing"
    participant File as "JSON Config File"
    participant Script as "angryghidra.py"
    participant Angr as "angr Framework"
    
    Provider->>Processing: preparetoRun(angrFile)
    Processing->>File: Write configuration
    Processing->>Script: Execute (Python interpreter)
    Script->>File: Read JSON config
    Script->>Angr: Configure Project
    Script->>Angr: Set up symbolic memory/registers
    Script->>Angr: Configure hooks
    Script->>Angr: Create SimulationManager
    Script->>Angr: Run Explorer technique
    Angr-->>Script: Return execution results
    Script-->>Processing: Output solution and trace
    Processing-->>Provider: Update UI with results
    Processing->>File: Delete temporary file
```

Sources: [src/main/java/angryghidra/AngrProcessing.java:46-119](), [angryghidra_script/angryghidra.py:28-170]()

## Configuration Transfer

Configuration data is transferred from the Java component to the Python script via a JSON file. This file contains all settings required for symbolic execution.

```mermaid
classDiagram
    class "JSON Configuration" {
        binary_file: string
        find_address: string
        blank_state: string (optional)
        avoid_address: string (optional)
        arguments: map~string,string~ (optional)
        base_address: string (optional)
        raw_binary_arch: string (optional)
        auto_load_libs: boolean
        vectors: map~string,string~ (optional)
        mem_store: map~string,string~ (optional)
        regs_vals: map~string,string~ (optional)
        hooks: array~object~ (optional)
    }
```

Sources: [angryghidra_script/angryghidra.py:28-46](), [angryghidra_script/angryghidra.py:37-38]()

## Python Script Execution

The Java component manages the execution of the Python script through several steps:

1. **Script Path Resolution**: Locates the Python script relative to the plugin's JAR file
2. **Python Interpreter Selection**: Attempts to run with `python3` first, falls back to `python` if needed
3. **Process Management**: Handles execution, output capture, and potential termination
4. **Result Processing**: Parses output to separate trace information from solution data

Key components in this process:

| Component | Purpose |
|-----------|---------|
| `preparetoRun()` | Main orchestration method that initiates the execution process |
| `runAngr()` | Handles the execution of the Python script with the correct interpreter |
| `Reader` | Inner class that captures and processes the output from the Python script |
| `SwingWorker` | Background thread that prevents UI freezing during execution |

Sources: [src/main/java/angryghidra/AngrProcessing.java:46-85](), [src/main/java/angryghidra/AngrProcessing.java:121-214]()

## Python-side Angr Integration

The Python script (`angryghidra.py`) interfaces directly with the angr framework to perform symbolic execution.

```mermaid
flowchart TD
    Config["JSON Configuration"] --> LoadConfig["Load Configuration"]
    LoadConfig --> ProjectSetup["angr Project Setup"]
    ProjectSetup --> StateConfig["State Configuration"]
    StateConfig --> HookSetup["Hook Configuration"]
    StateConfig --> MemorySetup["Symbolic Memory Setup"]
    StateConfig --> RegisterSetup["Symbolic Register Setup"]
    HookSetup --> SimManager["Create SimulationManager"]
    MemorySetup --> SimManager
    RegisterSetup --> SimManager
    SimManager --> Explorer["Apply Explorer Technique"]
    Explorer --> RunExploration["Run Exploration"]
    RunExploration --> ProcessResults["Process Results"]
    ProcessResults --> OutputTraces["Output Instruction Traces"]
    ProcessResults --> OutputSolutions["Output Solutions"]
```

Key operations performed by the Python script:

1. **Configuration Parsing**: Reads and parses the JSON configuration file
2. **Project Initialization**: Creates an angr Project with the appropriate settings
3. **State Configuration**: Sets up the initial state with symbolic memory, registers, and arguments
4. **Hook Management**: Configures function hooks to modify program execution
5. **Symbolic Execution**: Runs the symbolic execution with the Explorer technique
6. **Result Processing**: Extracts solutions and execution traces

Sources: [angryghidra_script/angryghidra.py:28-170]()

## Symbolic Value Handling

The angr backend supports several types of symbolic values:

1. **Command-line Arguments**: Configured as symbolic vectors through `claripy.BVS`
2. **Memory Regions**: Arbitrary memory locations that can be made symbolic
3. **Registers**: Individual register values that can be made symbolic
4. **Hooks**: Dynamic modifications to program behavior at specific addresses

```mermaid
classDiagram
    class "Symbolic Value Types" {
        <<interface>>
    }
    
    class "Command-line Arguments" {
        argv1, argv2, ...
        claripy.BVS("argvX", length*8)
    }
    
    class "Memory Regions" {
        address: memory location
        length: size in bytes
        claripy.BVS('input', length*8)
    }
    
    class "Registers" {
        register_name: register to make symbolic
        symbolic_value: claripy.BVS or concrete value
    }
    
    class "Hook Functions" {
        hook_address: where to hook
        hook_length: size of hook
        Dynamically modify execution state
    }
    
    "Symbolic Value Types" <|-- "Command-line Arguments"
    "Symbolic Value Types" <|-- "Memory Regions"
    "Symbolic Value Types" <|-- "Registers"
    "Symbolic Value Types" <|-- "Hook Functions"
```

Sources: [angryghidra_script/angryghidra.py:49-119]()

## Result Processing and Visualization

After symbolic execution completes, the results are processed and returned to the Java component for visualization.

```mermaid
flowchart LR
    subgraph "Python (angryghidra.py)"
        Results["Execution Results"] --> ExtractTrace["Extract Instruction Trace"]
        ExtractTrace --> FormatTrace["Format as 't:0xADDRESS'"]
        Results --> ExtractSolution["Extract Solution Values"]
        ExtractSolution --> FormatSolution["Format Solution Strings"]
        FormatTrace --> StdOut["Standard Output"]
        FormatSolution --> StdOut
    end
    
    subgraph "Java (AngrProcessing)"
        StdOut --> ParseOutput["Parse Output"]
        ParseOutput --> TraceList["Store Trace Addresses"]
        ParseOutput --> SolutionText["Store Solution Text"]
        TraceList --> HighlightAddresses["Highlight Addresses"]
        SolutionText --> UpdateUI["Update Solution Display"]
    end
```

Key aspects of result processing:

1. **Trace Collection**: Execution traces are prefixed with `t:` and collected separately
2. **Solution Formatting**: Solutions for symbolic values are formatted as strings
3. **Visualization**: Trace addresses are highlighted in Ghidra's code browser
4. **UI Updates**: Solution text is displayed in the AngryGhidra provider panel

Sources: [angryghidra_script/angryghidra.py:128-167](), [src/main/java/angryghidra/AngrProcessing.java:136-179](), [src/main/java/angryghidra/AngrProcessing.java:87-109]()

## Error Handling and Termination

The Angr Backend includes mechanisms for handling errors and allowing user termination of long-running analyses.

| Scenario | Handling Mechanism |
|----------|-------------------|
| Python interpreter not found | Attempts fallback from `python3` to `python` |
| Python version incompatible | Checks version and adapts command |
| User cancels execution | Thread interruption and process termination |
| Execution finishes with no solution | Clear status message indicating no solution found |
| Script execution error | Capture and log error information |

Sources: [src/main/java/angryghidra/AngrProcessing.java:63-82](), [src/main/java/angryghidra/AngrProcessing.java:136-188]()

## Cleanup and Reset

The Angr Backend includes mechanisms for cleaning up resources and resetting state:

1. **Temporary File Deletion**: Removes the JSON configuration file after execution
2. **Trace Highlighting Cleanup**: Provides methods to clear highlighted instructions
3. **State Reset**: Allows for complete or selective reset of execution state

Sources: [src/main/java/angryghidra/AngrProcessing.java:83-84](), [src/main/java/angryghidra/AngrProcessing.java:230-248]()

---

# Page: Address Management System

# Address Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/angryghidra/LocalColorizingService.java](src/main/java/angryghidra/LocalColorizingService.java)
- [src/main/java/angryghidra/UserAddressStorage.java](src/main/java/angryghidra/UserAddressStorage.java)

</details>



## Purpose and Scope

The Address Management System in AngryGhidra is responsible for tracking, storing, and visually representing the critical addresses used during symbolic execution. This system maintains references to start addresses, destination addresses, and avoid addresses that guide the symbolic execution process. It also handles the visual highlighting of these addresses in the Ghidra interface to provide feedback to users about execution paths.

For information about setting execution targets through the user interface, see [Setting Execution Targets](#4.1).

## Architecture Overview

The Address Management System consists of two primary components: the address storage mechanism and the address visualization service. These components work together to maintain address references and provide visual feedback in the Ghidra interface.

```mermaid
flowchart TD
    subgraph "Address Management System"
        UserAddressStorage["UserAddressStorage\n(Address Data Structure)"]
        LocalColorizingService["LocalColorizingService\n(Visual Representation)"]
    end
    
    User["User"] -->|"Sets addresses via\nhotkeys/context menu"| AngryGhidraPopupMenu["AngryGhidraPopupMenu"]
    AngryGhidraPopupMenu -->|"Updates addresses"| UserAddressStorage
    AngryGhidraProvider["AngryGhidraProvider"] -->|"References"| UserAddressStorage
    AngrProcessing["AngrProcessing"] -->|"Uses addresses for\nsymbolic execution"| UserAddressStorage
    AngrProcessing -->|"Colors execution path"| LocalColorizingService
    LocalColorizingService -->|"Highlights addresses"| GhidraListingView["Ghidra Listing View"]
```

**Component Interactions Diagram**

Sources: [src/main/java/angryghidra/UserAddressStorage.java](), [src/main/java/angryghidra/LocalColorizingService.java]()

## Address Storage Component

The Address Storage component is implemented by the `UserAddressStorage` class, which serves as a centralized repository for all user-defined addresses used in symbolic execution.

### UserAddressStorage Class Structure

```mermaid
classDiagram
    class UserAddressStorage {
        -Address currentDestAddr
        -Address currentBlankStateAddr
        -List~Address~ currentAvoidAddresses
        +getDestinationAddress()
        +getBlankStateAddress()
        +getAvoidAddresses()
        +getAvoidAddress(int)
        +setDestinationAddress(Address)
        +setBlankStateAddress(Address)
        +setAvoidAddresses(List~Address~)
        +addAvoidAddress(Address)
        +removeAvoidAddress(Address)
        +removeAvoidAddress(int)
        +clearAvoidAddresses()
    }
```

**UserAddressStorage Class Diagram**

Sources: [src/main/java/angryghidra/UserAddressStorage.java:7-61]()

### Address Types and Their Purposes

The `UserAddressStorage` class manages three types of addresses:

| Address Type | Field Name | Purpose |
|--------------|------------|---------|
| Destination Address | `currentDestAddr` | Target address that symbolic execution aims to reach |
| Blank State Address | `currentBlankStateAddr` | Starting point for symbolic execution (also called start address) |
| Avoid Addresses | `currentAvoidAddresses` | List of addresses that symbolic execution should not traverse |

Sources: [src/main/java/angryghidra/UserAddressStorage.java:8-10]()

### Address Management Methods

The `UserAddressStorage` class provides methods for:

1. **Retrieving addresses**:
   - `getDestinationAddress()` - Returns the current destination address
   - `getBlankStateAddress()` - Returns the current blank state (start) address
   - `getAvoidAddresses()` - Returns the list of avoid addresses
   - `getAvoidAddress(int index)` - Returns a specific avoid address by index

2. **Setting addresses**:
   - `setDestinationAddress(Address)` - Sets the destination address
   - `setBlankStateAddress(Address)` - Sets the blank state (start) address
   - `setAvoidAddresses(List<Address>)` - Sets the entire list of avoid addresses

3. **Modifying avoid addresses**:
   - `addAvoidAddress(Address)` - Adds an address to the avoid list
   - `removeAvoidAddress(Address)` - Removes a specific address from the avoid list
   - `removeAvoidAddress(int)` - Removes an address at a specific index from the avoid list
   - `clearAvoidAddresses()` - Clears all avoid addresses

Sources: [src/main/java/angryghidra/UserAddressStorage.java:18-60]()

## Address Visualization Component

The Address Visualization component is implemented by the `LocalColorizingService` class, which handles the visual representation of addresses in the Ghidra interface by applying background colors.

### LocalColorizingService Class Structure

```mermaid
classDiagram
    class LocalColorizingService {
        -ColorizingService mCService
        -Program mProgram
        +LocalColorizingService(PluginTool, Program)
        +resetColor(Address)
        +setColor(Address, Color)
    }

    class ColorizingService {
        +setBackgroundColor(Address, Address, Color)
        +clearBackgroundColor(Address, Address)
    }

    LocalColorizingService --> ColorizingService : uses
```

**LocalColorizingService Class Diagram**

Sources: [src/main/java/angryghidra/LocalColorizingService.java:9-29]()

### Color Management Methods

The `LocalColorizingService` class provides two main methods:

1. **`setColor(Address address, Color color)`** - Sets a background color for a specific address in the Ghidra listing view, which is used to highlight:
   - Destination addresses
   - Start addresses
   - Avoid addresses
   - Execution trace addresses

2. **`resetColor(Address address)`** - Clears the background color for a specific address, restoring it to the default appearance

Both methods manage Ghidra program transactions to ensure proper synchronization with the Ghidra database.

Sources: [src/main/java/angryghidra/LocalColorizingService.java:18-28]()

## Address Type Visualization

AngryGhidra uses different colors to visually distinguish between address types in the Ghidra interface:

```mermaid
graph LR
    subgraph "Address Visualization Schema"
        A["Start Address"] --- C["Color: Green"]
        B["Destination Address"] --- D["Color: Red"]
        E["Avoid Address"] --- F["Color: Dark Gray"]
        G["Executed Address"] --- H["Color: Cyan"]
    end
```

**Address Visualization Schema**

Sources: [src/main/java/angryghidra/LocalColorizingService.java]()

## Workflow: Address Setting and Visualization

The following sequence diagram illustrates how addresses are set and visualized in AngryGhidra:

```mermaid
sequenceDiagram
    actor User
    participant PopupMenu as "AngryGhidraPopupMenu"
    participant Storage as "UserAddressStorage"
    participant Provider as "AngryGhidraProvider"
    participant ColorService as "LocalColorizingService"
    participant GhidraView as "Ghidra Listing View"
    
    User->>PopupMenu: Set start address (X hotkey)
    PopupMenu->>Storage: setBlankStateAddress(addr)
    PopupMenu->>ColorService: setColor(addr, GREEN)
    ColorService->>GhidraView: Highlight start address
    
    User->>PopupMenu: Set destination address (Z hotkey)
    PopupMenu->>Storage: setDestinationAddress(addr)
    PopupMenu->>ColorService: setColor(addr, RED)
    ColorService->>GhidraView: Highlight destination address
    
    User->>PopupMenu: Set avoid address (J hotkey)
    PopupMenu->>Storage: addAvoidAddress(addr)
    PopupMenu->>ColorService: setColor(addr, DARK_GRAY)
    ColorService->>GhidraView: Highlight avoid address
    
    User->>Provider: Run symbolic execution
    Provider->>Storage: getAddresses()
    note right of Storage: Provides addresses for angr
    
    Provider->>ColorService: setColor(traceAddrs, CYAN)
    ColorService->>GhidraView: Highlight execution trace
```

**Address Management Workflow**

Sources: [src/main/java/angryghidra/UserAddressStorage.java](), [src/main/java/angryghidra/LocalColorizingService.java]()

## Integration with Other Components

The Address Management System integrates with other AngryGhidra components:

| Component | Integration |
|-----------|-------------|
| AngryGhidraPopupMenu | Sets addresses through hotkeys and context menu options |
| AngryGhidraProvider | References addresses during GUI operations |
| AngrProcessing | Uses addresses as parameters for symbolic execution |
| angryghidra.py | Receives addresses through JSON configuration |

Sources: [src/main/java/angryghidra/UserAddressStorage.java](), [src/main/java/angryghidra/LocalColorizingService.java]()

## Technical Considerations

1. **Thread Safety**: Address updates occur in the Swing UI thread, while color updates may happen in both the UI thread and background threads.

2. **Program Transactions**: All color operations are wrapped in Ghidra program transactions to ensure database consistency.

3. **Address Persistence**: Addresses are stored in memory and not persisted between Ghidra sessions. Users must re-establish addresses when restarting Ghidra.

Sources: [src/main/java/angryghidra/LocalColorizingService.java:18-28]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



This document provides technical information for developers who want to contribute to or modify the AngryGhidra plugin. It covers environment setup, project structure, architecture, build process, and common development tasks. For user-oriented documentation, see [Overview](#1) and [Installation and Setup](#2).

## Development Environment Setup

To develop AngryGhidra, you need:

1. Ghidra installation
2. Python 3.x with angr package installed
3. Java Development Kit (JDK) compatible with your Ghidra version
4. Gradle build tool

```bash
# Install Python dependencies
pip3 install angr

# Set Ghidra installation directory
export GHIDRA_INSTALL_DIR=/path/to/ghidra

# Build the extension
gradle
```

The `GHIDRA_INSTALL_DIR` environment variable is required by the build script to locate Ghidra resources.

Sources: [README.md:37-40](), [build.gradle:17-32]()

## Project Structure

The following diagram illustrates the project structure:

```mermaid
graph TD
    root["AngryGhidra Repository"]
    src["src/ - Java Source"]
    ghidra["ghidra/ - Plugin Package"]
    angryghidra["angryghidra/ - Plugin Classes"]
    python["python/ - Python Scripts"]
    angrpy["angryghidra.py - Angr Interface"]
    gradle["build.gradle - Build Config"]
    readme["README.md - Documentation"]
    images["images/ - Documentation Images"]
    
    root --> src
    root --> python
    root --> gradle
    root --> readme
    root --> images
    src --> ghidra
    ghidra --> angryghidra
    python --> angrpy
```

| Directory/File | Purpose |
|----------------|---------|
| src/ | Java source code for the Ghidra plugin |
| python/ | Python scripts for interfacing with angr |
| build.gradle | Defines the build process and dependencies |
| README.md | Basic documentation |
| images/ | Documentation images |

### Build Output Directories

The following directories are generated during build and excluded from version control (as specified in .gitignore):

- **dist/**: Contains the built extension (ZIP file)
- **lib/**: Contains external dependencies
- **build/**: Contains build artifacts

Sources: [build.gradle](), [.gitignore]()

## System Architecture

### Component Architecture

AngryGhidra combines Java components (for Ghidra integration) with Python components (for symbolic execution):

```mermaid
graph TD
    subgraph "Java Components"
        plugin["AngryGhidraPlugin - Main Plugin Class"]
        provider["AngryGhidraProvider - UI Provider"]
        popup["AngryGhidraPopupMenu - Context Menu"]
        processing["AngrProcessing - Execution Handler"]
        storage["UserAddressStorage - Address Management"]
        hooks["HookHandler - Hook Management"]
        color["LocalColorizingService - Highlighting"]
    end
    
    subgraph "Python Components"
        script["angryghidra.py - Angr Interface"]
        angr["angr Framework - Symbolic Execution"]
    end
    
    plugin --> provider
    plugin --> popup
    plugin --> storage
    provider --> processing
    provider --> hooks
    popup --> storage
    processing --> storage
    processing --> color
    processing --"JSON Configuration"--> script
    script --"Execution Results"--> processing
    script --> angr
```

Sources: High-Level Architecture Overview diagram from prompt

### Java Components

The following class diagram shows the key Java classes and their relationships:

```mermaid
classDiagram
    class AngryGhidraPlugin {
        -PluginTool tool
        -Program program
        -UserAddressStorage addressStorage
        -AngryGhidraProvider provider
        -AngryGhidraPopupMenu popup
        +init()
        +programActivated(Program)
    }
    
    class AngryGhidraProvider {
        -Program program
        -LocalColorizingService colorService
        -AngrProcessing angrProcessing
        +buildPanel()
        +resetState()
    }
    
    class AngrProcessing {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +preparetoRun(File)
        +runAngr(String, String, String)
    }
    
    class UserAddressStorage {
        -Address destinationAddress
        -Address blankStateAddress
        -List~Address~ avoidAddresses
        +getDestinationAddress()
        +setDestinationAddress(Address)
    }
    
    class AngryGhidraPopupMenu {
        -UserAddressStorage addressStorage
        -LocalColorizingService colorService
        +setupActions()
    }
    
    class HookHandler {
        -AngryGhidraProvider provider
        +showWindow()
        +initializeGui()
    }
    
    AngryGhidraPlugin --|> Plugin : implements
    AngryGhidraPlugin --> AngryGhidraProvider : creates
    AngryGhidraPlugin --> AngryGhidraPopupMenu : creates
    AngryGhidraPlugin --> UserAddressStorage : creates
    AngryGhidraProvider --> AngrProcessing : creates
    AngryGhidraProvider --> HookHandler : creates
    AngrProcessing --> UserAddressStorage : uses
    AngrProcessing --> LocalColorizingService : uses
    AngryGhidraPopupMenu --> UserAddressStorage : uses
    AngryGhidraPopupMenu --> LocalColorizingService : uses
```

Key Java classes and their responsibilities:

| Class | Responsibility |
|-------|----------------|
| AngryGhidraPlugin | Main plugin class that implements Ghidra's Plugin interface |
| AngryGhidraProvider | Creates and manages the plugin's user interface |
| AngrProcessing | Orchestrates the symbolic execution process |
| UserAddressStorage | Stores addresses for symbolic execution |
| AngryGhidraPopupMenu | Implements context menu actions and hotkeys |
| HookHandler | Manages hook creation and configuration |
| LocalColorizingService | Handles address highlighting in Ghidra |

Sources: Plugin Architecture diagram from prompt

### Python Components

The Python side primarily consists of `angryghidra.py`, which interfaces with the angr framework:

1. Parses JSON configuration from the Java side
2. Sets up the angr project with the binary
3. Configures symbolic execution parameters
4. Performs the symbolic execution
5. Returns results as JSON

Key functions in angryghidra.py:
- Creating an angr Project
- Setting up symbolic memory and registers
- Configuring execution targets (start, destination, avoid)
- Managing hooks
- Finding and processing solution paths

Sources: Component Interaction Diagram, Data Flow Diagram from prompt

## Communication Between Java and Python

AngryGhidra uses JSON for communication between Java and Python:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Provider as "AngryGhidraProvider"
    participant Processing as "AngrProcessing"
    participant Python as "angryghidra.py"
    participant Angr as "angr Framework"
    
    User->>Provider: Configure settings
    User->>Provider: Run analysis
    Provider->>Processing: preparetoRun(angrFile)
    Processing->>Processing: Create JSON configuration
    Processing->>Python: Execute with config
    Python->>Python: Parse JSON config
    Python->>Angr: Create Project
    Python->>Angr: Configure symbolic execution
    Python->>Angr: Run exploration
    Angr->>Python: Return paths
    Python->>Python: Format results as JSON
    Python->>Processing: Return results
    Processing->>Provider: Update UI with results
    Processing->>Processing: Highlight addresses in listing
```

### JSON Configuration Format

The JSON configuration sent from Java to Python includes:

- Binary file information
- Address settings (start, destination, avoid)
- Symbolic memory configuration
- Hook definitions
- Execution options

### Results Format

The results returned from Python to Java include:

- Solution paths
- Constraints
- Memory and register values
- Execution traces

Sources: Component Interaction Diagram, Data Flow Diagram from prompt

## Build System

AngryGhidra uses Gradle for building. The build.gradle file defines the build process and dependencies.

### Key Gradle Configuration

```groovy
// Defining Ghidra installation directory
def ghidraInstallDir

if (System.env.GHIDRA_INSTALL_DIR) {
    ghidraInstallDir = System.env.GHIDRA_INSTALL_DIR
}
else if (project.hasProperty("GHIDRA_INSTALL_DIR")) {
    ghidraInstallDir = project.getProperty("GHIDRA_INSTALL_DIR")
}

// Dependencies
dependencies {
   implementation 'org.json:json:20200518'
}

// Copy dependencies to lib directory
task copyLib(type: Copy) {
    from configurations.runtimeOnly
    into "lib"
}
```

Dependencies:
- org.json:json:20200518 (Java JSON library)
- angr (Python symbolic execution framework)

The build process:
1. Verifies Ghidra installation directory
2. Applies Ghidra extension build configuration
3. Adds dependencies
4. Copies libraries to lib directory
5. Creates the extension ZIP file

Sources: [build.gradle:17-50]()

## Common Development Tasks

### Extending the UI

To add new UI elements:
1. Modify `AngryGhidraProvider` class to add components
2. Update event handlers
3. Connect to backend processing in `AngrProcessing`

### Enhancing angr Integration

To extend symbolic execution capabilities:
1. Modify `angryghidra.py` to add functionality
2. Update JSON configuration handling
3. Add corresponding UI elements in Java if needed

### Adding Hotkeys

AngryGhidra uses hotkeys for efficient operation:

| Hotkey | Function |
|--------|----------|
| Z | Set destination address |
| X | Set start address |
| J | Set avoid address |
| K | Reset destination address |
| T | Reset start address |
| P | Reset avoid address |
| U | Apply patched bytes |

To add new hotkeys:
1. Add actions to `AngryGhidraPopupMenu`
2. Register key bindings
3. Implement action handlers

Sources: [README.md:11-24]()

## Plugin Registration Process

AngryGhidra follows Ghidra's plugin registration flow:

1. Plugin class is discovered through extension points
2. Plugin is initialized when Ghidra starts
3. Plugin activates when a program is opened
4. Plugin creates UI components and registers actions

## Testing and Debugging

### Testing Extensions

1. Build the extension with Gradle
2. Install the extension in Ghidra using "File → Install Extensions..."
3. Enable the plugin in your project by checking the box in "New Plugins Found" or via "File → Configure → Miscellaneous → AngryGhidraPlugin"
4. Test with sample binaries

### Debugging Techniques

- Use Ghidra's Console for Java-side logging
- Add print statements to angryghidra.py for Python-side debugging
- Inspect JSON configuration for correctness
- Test component parts in isolation

Sources: [README.md:41-42]()

## Creating a Pull Request

When contributing to AngryGhidra:

1. Fork the repository
2. Create a branch for your feature
3. Make your changes following the project structure
4. Test thoroughly with different binaries
5. Submit a pull request with a clear description of changes

When modifying code, ensure you maintain compatibility with both Ghidra and angr interfaces, as changes to either dependency may affect the plugin.