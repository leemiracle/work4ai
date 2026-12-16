<!-- source: DeepWiki mcp.deepwiki.com · repo Nalen98/AngryGhidra · page 5 Technical Architecture · fetched 2026-11-16 -->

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

