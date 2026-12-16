<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 3 User Interface · fetched 2026-11-16 -->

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

