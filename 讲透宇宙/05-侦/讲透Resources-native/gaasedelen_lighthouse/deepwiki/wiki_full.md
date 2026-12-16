# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to Lighthouse, a code coverage explorer plugin designed for reverse engineers working with IDA Pro and Binary Ninja. It explains the purpose, architecture, and core features of Lighthouse, serving as a gateway to more detailed documentation about specific components of the system.

For installation instructions, see [Installation](#1.2). For information about the user interface, see [User Interface](#2).

## What is Lighthouse?

Lighthouse is a powerful code coverage explorer that enables software researchers to interactively analyze execution maps for native applications without requiring symbols or source code. It integrates seamlessly with IDA Pro and Binary Ninja disassemblers, providing visual representation of code coverage data through "painting" executed instructions in the disassembly views.

The plugin placed 2nd in IDA's 2017 Plug-In Contest and was nominated in the 2021 Pwnie Awards for its contributions to the security research industry.

Sources: [README.md:7-13]()

## Key Features

- **Coverage visualization**: Paints executed code across linear disassembly, graph, and decompiler views
- **Multi-file support**: Load and analyze multiple coverage files simultaneously
- **Coverage composition**: Perform logical operations between coverage sets using an interactive shell
- **Function-level analysis**: Explore coverage statistics at the function level
- **Cross-references**: Identify which coverage sets executed specific blocks of code
- **HTML reporting**: Generate shareable HTML coverage reports
- **Theme support**: Light and dark themes that adapt to your disassembler configuration

Sources: [README.md:15-25](), [README.md:59-67](), [README.md:107-149](), [README.md:171-180](), [README.md:98-104](), [README.md:181-191]()

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Core Components"
        LC["LighthouseCore"]
        CD["CoverageDirector"]
        DM["DatabaseMetadata"]
        DC["DatabaseCoverage"]
        DP["DatabasePainter"]
    end
    
    subgraph "User Interface"
        UIC["UI Components"]
        CO["CoverageOverview"]
        CS["CoverageShell"]
        CX["CoverageXref"]
        CCB["CoverageComboBox"]
    end
    
    subgraph "Disassembler Integration"
        DI["Disassembler API"]
        IDA["IDA Pro Integration"]
        BN["Binary Ninja Integration"]
    end
    
    subgraph "Coverage Sources"
        PIN["Intel PIN Tool"]
        FRIDA["Frida Tool"]
        DRCOV["DynamoRIO drcov"]
    end
    
    LC --> CD
    LC --> UIC
    LC --> DP
    LC --> DI
    
    CD --> DM
    CD --> DC
    
    UIC --> CO
    UIC --> CS
    UIC --> CX
    UIC --> CCB
    
    DI --> IDA
    DI --> BN
    
    PIN --> CD
    FRIDA --> CD
    DRCOV --> CD
    
    DP --> IDA
    DP --> BN
```

The architecture diagram above shows the main components of Lighthouse. The `LighthouseCore` serves as the central integration point, connecting to the `CoverageDirector` for managing coverage data, the UI components for user interaction, the `DatabasePainter` for visualizing coverage, and the disassembler-specific APIs. The system is designed to work with multiple disassemblers while sharing most of its core functionality.

Sources: Core System Architecture diagram from the provided material

## User Workflow

```mermaid
sequenceDiagram
    actor User
    participant Disassembler as "IDA Pro/Binary Ninja"
    participant Lighthouse as "LighthouseCore"
    participant Director as "CoverageDirector"
    participant Painter as "DatabasePainter"
    participant Overview as "CoverageOverview"
    
    User->>Disassembler: Load binary
    User->>Disassembler: Select "Load Coverage File(s)"
    Disassembler->>Lighthouse: interactive_load_file()
    Lighthouse->>Director: load_coverage_files()
    Director->>Director: Process coverage data
    Director->>Lighthouse: coverage_switched signal
    Lighthouse->>Painter: repaint()
    Painter->>Disassembler: Color executed instructions
    Lighthouse->>Overview: Open coverage overview window
    
    User->>Overview: View function coverage statistics
    User->>Overview: Use composing shell (A & B)
    Overview->>Director: create_composition()
    Director->>Director: Compute composition
    Director->>Lighthouse: coverage_created signal
    Lighthouse->>Painter: repaint()
    Painter->>Disassembler: Update coverage visualization
```

This sequence diagram illustrates the typical workflow when using Lighthouse. A user loads a binary in their disassembler, then loads coverage data through Lighthouse. The plugin processes this data, visualizes it in the disassembler views, and opens the Coverage Overview window for detailed analysis. Users can then interact with the plugin to explore, filter, and compose coverage data.

Sources: User Interaction Flow diagram from the provided material, [README.md:49-58]()

## Core Components

### LighthouseCore

The central component that initializes and coordinates all other components. It handles the integration with the disassembler, manages coverage settings, and processes user interactions.

### CoverageDirector

Manages all coverage data operations including:
- Loading coverage files
- Mapping coverage data to functions and basic blocks
- Managing coverage compositions
- Handling coverage metadata

### DatabaseMetadata

Extracts and manages metadata from the disassembler's database, including function information, basic block details, and module information.

### DatabasePainter

Responsible for visualizing coverage data in the disassembler's various views, such as:
- Graph view
- Linear disassembly view
- Decompiler view (where supported)

### UI Components

| Component | Purpose |
|-----------|---------|
| CoverageOverview | Main widget showing function-level coverage statistics |
| CoverageShell | Interactive shell for coverage composition using logical operations |
| CoverageXref | Dialog showing which coverage sets executed a specific block |
| CoverageComboBox | Dropdown for selecting and managing coverage sets |

Sources: Core System Architecture diagram, [README.md:70-76](), [README.md:107-111](), [README.md:171-180](), [README.md:90-96]()

## Coverage Visualization

Lighthouse enhances the disassembler's interface by painting executed code in different views:

- **Graph view**: Highlights executed basic blocks
- **Linear view**: Shows executed instructions in the linear disassembly
- **Decompiler view**: Colors executed code in the decompiler output (IDA Pro only; coming soon for Binary Ninja)

The visualization uses different background colors to distinguish between executed and non-executed code, with a consistent theme system that adapts to the disassembler's color scheme.

```mermaid
graph TD
    subgraph "Coverage Visualization Flow"
        CD["CoverageDirector"]
        DP["DatabasePainter"]
        IDP["IDAPainter"]
        BNP["BinjaPainter"]
        GV["Graph View"]
        LV["Linear View"]
        DV["Decompiler View"]
    end
    
    CD --> |"coverage data"| DP
    DP --> |"IDA implementation"| IDP
    DP --> |"Binja implementation"| BNP
    
    IDP --> |"paint blocks"| GV
    IDP --> |"paint instructions"| LV
    IDP --> |"paint text"| DV
    
    BNP --> |"paint blocks"| GV
    BNP --> |"paint instructions"| LV
```

The diagram above illustrates how coverage data flows from the `CoverageDirector` to the appropriate painter implementation, which then applies the visualization to different views in the disassembler.

Sources: [README.md:59-67](), Coverage Data Flow diagram from the provided material

## Coverage Analysis Tools

Lighthouse provides several tools for analyzing coverage data:

### Coverage Overview

The main interface for analyzing function-level coverage statistics. It displays a table of functions with coverage metrics and provides access to other Lighthouse features.

### Coverage Shell

An interactive command-line interface for composing coverage sets using logical operations:
- `A & B`: Shows code executed in both coverage sets A and B
- `A - B`: Shows code executed in A but not in B
- `A | B`: Shows code executed in either A or B
- `A ^ B`: Shows code executed in either A or B, but not both

### Coverage Xref

Allows users to see which coverage sets include a specific block or instruction, providing insight into which execution paths hit particular code.

### Search and Filtering

Users can search and filter functions in the coverage overview using queries prefixed with `/`, making it easier to focus on specific parts of the codebase.

Sources: [README.md:70-76](), [README.md:107-149](), [README.md:171-180](), [README.md:153-159]()

## Supported Coverage Collection Methods

Lighthouse supports coverage data from multiple sources:

- **Intel PIN Tool**: A bundled PIN tool for collecting coverage on Windows/Linux
- **Frida Tool**: A script for collecting coverage from mobile and desktop applications
- **DynamoRIO drcov**: Coverage files in drcov format from DynamoRIO
- **Custom formats**: Support for additional coverage file formats

For more information on coverage collection, see [Coverage Collection](#5).

Sources: [README.md:57-58](), Coverage Data Flow diagram

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lighthouse/integration/core.py](plugins/lighthouse/integration/core.py)
- [plugins/lighthouse/integration/ida_loader.py](plugins/lighthouse/integration/ida_loader.py)

</details>



This page documents the high-level architecture of Lighthouse, explaining its major components and how they interact with each other. It focuses on providing a clear understanding of the system design to aid developers in navigating and extending the codebase. For information about specific user interface components, see [User Interface](#2), and for details about the coverage collection tools, see [Coverage Collection](#5).

## Core Architecture Overview

Lighthouse is built with a layered, modular architecture that separates concerns between coverage management, disassembler integration, and user interface components. This design allows Lighthouse to support multiple disassemblers (IDA Pro and Binary Ninja) while sharing core functionality.

```mermaid
graph TB
    subgraph "Core Components"
        LHCore["LighthouseCore"] -- "manages" --> LHContext["LighthouseContext"]
        LHContext -- "contains" --> Director["CoverageDirector"]
        LHContext -- "contains" --> Metadata["DatabaseMetadata"]
        LHContext -- "contains" --> Painter["DatabasePainter"]
        LHContext -- "contains" --> Overview["CoverageOverview"]
    end
    
    subgraph "Disassembler Integration"
        LHCore -- "extended by" --> LHIDA["LighthouseIDA"]
        LHCore -- "extended by" --> LHBinja["LighthouseBinja"]
        Painter -- "extended by" --> IDAPainter["IDAPainter"]
        Painter -- "extended by" --> BinjaPainter["BinjaPainter"]
    end
    
    subgraph "Coverage Management"
        Director -- "manages" --> CovData["Coverage Data"]
        Director -- "creates" --> Compositions["Coverage Compositions"]
        Metadata -- "provides" --> FuncInfo["Function/Block Info"]
    end
    
    subgraph "User Interface"
        Overview -- "contains" --> CovTable["Coverage Table"]
        Overview -- "contains" --> CovShell["Composing Shell"]
        Overview -- "contains" --> CovCombo["Coverage ComboBox"]
    end
```

Sources: [plugins/lighthouse/integration/core.py:21-182]()

## Context Management

Lighthouse uses a context-based architecture to manage different database sessions. The `LighthouseCore` serves as the central controller that creates and manages contexts for each database.

```mermaid
graph LR
    subgraph "Context Management"
        Core["LighthouseCore"] -- "manages" --> Contexts["lighthouse_contexts{}"]
        User[/"User Actions"/] -- "invokes" --> Core
        Core -- "get_context()" --> LCtx["LighthouseContext"]
    end
    
    subgraph "Context Contents"
        LCtx -- "contains" --> Dir["director"]
        LCtx -- "contains" --> Meta["metadata"]
        LCtx -- "contains" --> Paint["painter"]
        LCtx -- "contains" --> UI["coverage_overview"]
        LCtx -- "contains" --> DCtx["dctx (database context)"]
    end
```

Each `LighthouseContext` encapsulates all the data and functionality needed for a specific database session, including:

- The database context reference (`dctx`)
- A `CoverageDirector` instance that manages coverage data
- A `DatabaseMetadata` instance with information about the binary
- A `DatabasePainter` instance for visualizing coverage
- UI components like the `CoverageOverview`

The context-based design allows Lighthouse to support multiple database sessions simultaneously, a key feature for disassemblers that can have multiple databases open.

Sources: [plugins/lighthouse/integration/core.py:32-65](), [plugins/lighthouse/integration/core.py:98-103]()

## Component Responsibilities

### Core Components

1. **LighthouseCore**
   - Abstract base class that defines the plugin interface
   - Manages lighthouse contexts for different database sessions
   - Handles UI integration with the disassembler
   - Provides entry points for user actions

2. **CoverageDirector**
   - Manages all coverage data
   - Handles loading coverage files from disk
   - Creates and evaluates coverage compositions
   - Maps raw coverage data to functions and basic blocks
   - Signals changes in coverage selection

3. **DatabaseMetadata**
   - Extracts and caches metadata from the disassembler's database
   - Provides information about functions, basic blocks, and modules
   - Supports asynchronous metadata refreshing

4. **DatabaseCoverage**
   - Represents a coverage set mapped to the binary
   - Contains statistics about covered functions and blocks
   - Supports operations for coverage composition (union, intersection, etc.)

5. **DatabasePainter**
   - Abstract base class for visualizing coverage in the disassembler
   - Paints coverage information in different views (graph, linear, decompiler)
   - Implemented by disassembler-specific subclasses

Sources: [plugins/lighthouse/integration/core.py:21-182](), [README.md:11-24]()

### Disassembler Integration

Lighthouse uses an abstraction layer to support multiple disassemblers. The abstract `LighthouseCore` class is extended by disassembler-specific implementations:

```mermaid
classDiagram
    class LighthouseCore {
        <<abstract>>
        +load()
        +unload()
        +get_context(dctx)
        #_install_ui()
        #_uninstall_ui()
        #_install_load_file()
        #_install_load_batch()
        #_install_open_coverage_xref()
        #_install_open_coverage_overview()
    }
    
    class LighthouseIDA {
        +get_context(dctx)
        #_install_load_file()
        #_install_load_batch()
        #_install_open_coverage_xref()
        #_install_open_coverage_overview()
    }
    
    class LighthouseBinja {
        +get_context(dctx)
        #_install_load_file()
        #_install_load_batch()
        #_install_open_coverage_xref()
        #_install_open_coverage_overview()
    }
    
    LighthouseCore <|-- LighthouseIDA
    LighthouseCore <|-- LighthouseBinja
```

Similarly, the `DatabasePainter` class is extended by disassembler-specific implementations (`IDAPainter` and `BinjaPainter`). This architecture allows Lighthouse to maintain a consistent interface while accommodating the differences between disassemblers.

Sources: [plugins/lighthouse/integration/core.py:21-182](), [plugins/lighthouse/integration/ida_loader.py:31-94]()

## Data Flow

The following diagram illustrates how data flows through the Lighthouse system, from loading coverage files to visualizing coverage in the disassembler:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "LighthouseCore"
    participant Director as "CoverageDirector"
    participant Metadata as "DatabaseMetadata"
    participant Painter as "DatabasePainter"
    participant UI as "UI Components"
    
    User->>Core: interactive_load_file()
    Core->>Metadata: refresh_async()
    Core->>User: File selection dialog
    User->>Core: Select coverage files
    Core->>Metadata: wait for completion
    Core->>Director: load_coverage_files()
    Director->>Metadata: get function/block info
    Director->>Director: map coverage to database
    Director->>Core: coverage_created signal
    Core->>Director: select_coverage()
    Director->>Core: coverage_switched signal
    Core->>Painter: repaint()
    Painter->>Disassembler: update views
    Core->>UI: open_coverage_overview()
    UI->>User: show coverage results
```

1. The user initiates loading coverage files
2. The metadata is refreshed asynchronously while the user selects files
3. The coverage director loads and maps the coverage data
4. Signals are sent to update the UI and painter
5. The painter updates the disassembler views
6. The coverage overview is shown to the user

This design separates the concerns of data loading, processing, and visualization, making the system more maintainable and extensible.

Sources: [plugins/lighthouse/integration/core.py:245-397]()

## UI Architecture

Lighthouse uses Qt for its user interface components. The main UI component is the Coverage Overview, which contains several sub-components:

```mermaid
graph TB
    subgraph "Coverage Overview"
        Overview["CoverageOverview"]
        Overview --> TableModel["CoverageTableModel"]
        Overview --> TableView["CoverageTableView"]
        Overview --> TableController["CoverageTableController"]
        Overview --> Shell["ComposingShell"]
        Overview --> ComboBox["CoverageComboBox"]
    end
    
    subgraph "Other UI Components"
        Overview -.-> Xref["CoverageXref"]
        Core["LighthouseCore"] --> Xref
    end
    
    subgraph "Threading Support"
        UI["UI Components"] --> QMainthread["QMainthread"]
        UI --> WaitBox["WaitBox"]
    end
```

The UI components communicate with the `CoverageDirector` to retrieve coverage data and update the visualizations. Special attention is paid to threading, as UI operations must be executed on the main thread to maintain Qt's thread safety requirements.

Sources: [plugins/lighthouse/integration/core.py:52-211](), [README.md:68-152]()

## Plugin Initialization and Loading

The plugin initialization process follows these steps:

1. The disassembler loads the plugin (via `LighthouseIDAPlugin` for IDA or equivalent for Binary Ninja)
2. The plugin creates a `LighthouseIDA`/`LighthouseBinja` instance
3. The `load()` method sets up the UI integrations and prepares the plugin
4. When a database is opened, a new `LighthouseContext` is created
5. The context initializes all required components

```mermaid
sequenceDiagram
    participant Disassembler as "Disassembler"
    participant Plugin as "LighthouseIDAPlugin"
    participant Core as "LighthouseIDA/Binja"
    participant Context as "LighthouseContext"
    
    Disassembler->>Plugin: init()
    Plugin->>Core: LighthouseIDA()
    Plugin->>Core: load()
    Core->>Core: _install_ui()
    Core->>Disassembler: register UI hooks
    
    Note over Disassembler,Context: When a database is opened
    
    Disassembler->>Core: Action triggered
    Core->>Core: get_context(dctx)
    Core->>Context: create new context if needed
    Context->>Context: initialize components
```

When the plugin is unloaded, the reverse process occurs, cleaning up all UI integrations and terminating active contexts.

Sources: [plugins/lighthouse/integration/ida_loader.py:31-94](), [plugins/lighthouse/integration/core.py:32-81]()

## Summary

Lighthouse employs a modular, extensible architecture that separates concerns between:

1. **Core functionality** - Provided by `LighthouseCore` and context management
2. **Coverage management** - Handled by the `CoverageDirector` and related components
3. **Disassembler integration** - Implemented through abstract interfaces
4. **User interface** - Built with Qt components centered around the Coverage Overview

This architecture allows Lighthouse to support multiple disassemblers while sharing most of its core functionality, making it a powerful and flexible code coverage explorer for reverse engineers.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dev_scripts/reload_IDA_71_ida.bat](dev_scripts/reload_IDA_71_ida.bat)

</details>



This document provides detailed instructions for installing Lighthouse, a code coverage explorer plugin, in both IDA Pro and Binary Ninja disassemblers. Lighthouse is designed to work seamlessly across multiple platforms without requiring third-party dependencies, making it straightforward to set up and use in your reverse engineering environment.

For information about the high-level architecture of Lighthouse, see [Architecture](#1.1).

## System Requirements

Lighthouse is compatible with:

- **Operating Systems**: Windows, macOS, Linux
- **Python Support**: Both Python 2.7+ and Python 3.x
- **Disassemblers**:
  - IDA Pro (multiple versions)
  - Binary Ninja (v3.5+)

The plugin requires no external Python dependencies, making it highly portable across different environments.

Sources: [README.md:27-29]()

## Installation Process Overview

The installation process differs slightly depending on which disassembler you're using. The following diagram illustrates the general installation flow for both supported platforms:

```mermaid
flowchart TD
    A["Select Disassembler"] --> B{"IDA Pro or Binary Ninja?"}
    
    B -- "IDA Pro" --> C["Locate IDA Plugin Directory"]
    C --> D["Copy Plugin Files"]
    D --> E["Restart IDA Pro"]
    
    B -- "Binary Ninja" --> F["Open Plugin Manager"]
    F --> G["Search for and Enable Lighthouse"]
    G --> H["Restart Binary Ninja"]
    
    E --> I["Verify Installation (New Menu Entries)"]
    H --> I
```

Sources: [README.md:32-47]()

## IDA Pro Installation

To install Lighthouse in IDA Pro:

1. **Find your IDA Pro plugin directory**:
   - Launch IDA Pro
   - Open the Python console (View > Python console or Shift+F2)
   - Run the following command to identify your plugin directory:
     ```python
     import idaapi, os
     print(os.path.join(idaapi.get_user_idadir(), "plugins"))
     ```

2. **Install the plugin files**:
   - Download the Lighthouse repository from GitHub
   - Copy all contents from the repository's `/plugins/` directory to the IDA Pro plugin directory identified in step 1

3. **Restart IDA Pro** to load the plugin

Sources: [README.md:33-38]()

## Binary Ninja Installation

For Binary Ninja (v3.5 and newer), installation is managed through the built-in plugin manager:

1. **Access the Plugin Manager**:
   - Navigate to Edit > Preferences > Manage Plugins

2. **Install Lighthouse**:
   - Search for "Lighthouse" in the plugin manager
   - Click the "Enable" button in the bottom right corner

3. **Restart Binary Ninja** to activate the plugin

Sources: [README.md:40-47]()

## Plugin Component Integration

The following diagram shows how the installed Lighthouse components integrate with your chosen disassembler:

```mermaid
graph TB
    subgraph "Lighthouse Components"
        Core["LighthouseCore"]
        Director["CoverageDirector"]
        Painter["DatabasePainter"] 
        UI["UI Components"]
    end
    
    subgraph "Disassembler Integration"
        IDA["IDA Pro API"]
        BN["Binary Ninja API"]
        IDAImpl["LighthouseIDA"]
        BNImpl["LighthouseBinja"]
        IDAPaint["IDAPainter"]
        BNPaint["BinjaPainter"]
    end
    
    Core --- Director
    Core --- Painter
    Core --- UI
    
    Core --- IDAImpl
    Core --- BNImpl
    IDAImpl --- IDA
    BNImpl --- BN
    Painter --- IDAPaint
    Painter --- BNPaint
    IDAPaint --- IDA
    BNPaint --- BN
```

Sources: [README.md:27-29]()

## Verifying Installation

After installation and restarting your disassembler, you should see new Lighthouse-related menu entries:

| Disassembler | Verification Method |
|--------------|---------------------|
| IDA Pro | Look for "Lighthouse" entries in the top menu bar |
| Binary Ninja | Check the plugins menu for Lighthouse entries |

When properly installed, you'll have access to options for loading coverage data and opening the Coverage Overview window.

Sources: [README.md:49-57]()

## Troubleshooting

If you encounter issues during installation:

### Common Problems and Solutions

| Problem | Possible Solution |
|---------|------------------|
| Plugin not appearing in menus | - Verify all files were copied to the correct plugin directory<br>- Check console output for error messages during startup |
| Python compatibility issues | - Ensure you're using a compatible Python version<br>- Look for specific error messages related to Python in the console |
| Installation directory issues | - Manually create the plugin directory if it doesn't exist<br>- Ensure proper file permissions for the plugin files |

### Developer Installation

For development purposes, you can use scripts to quickly reload the plugin. The general process involves:

1. Closing any running instances of the disassembler
2. Removing old plugin files
3. Copying new plugin files to the correct directory
4. Launching the disassembler

An example script structure is shown in [dev_scripts/reload_IDA_71_ida.bat:1-19]().

Sources: [dev_scripts/reload_IDA_71_ida.bat:1-19]()

## Next Steps

After successfully installing Lighthouse, you can proceed to load coverage data and begin exploring your binary. For details on using the Coverage Overview widget, see [Coverage Overview Widget](#2.1).

---

# Page: License & Updates

# License & Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [plugins/lighthouse/util/update.py](plugins/lighthouse/util/update.py)

</details>



This page documents the licensing details of Lighthouse and the update checking system that allows users to stay current with the latest releases. For information about installing Lighthouse, see [Installation](#1.2).

## License Information

Lighthouse is distributed under the MIT License, a permissive open-source license that grants users extensive freedoms while requiring minimal obligations.

### MIT License Terms

The MIT License grants the following permissions:
- Use the software commercially
- Modify the source code
- Distribute the software
- Use and modify the software privately

The only requirements are:
- Include the original copyright notice
- Include the permission notice in all copies or substantial portions of the software

The license explicitly disclaims any warranty or liability on the part of the authors or copyright holders.

```mermaid
graph TD
    subgraph "Lighthouse MIT License"
        A["Copyright © 2017-2024 Markus Gaasedelen"]
        B["Permission to use, copy, modify, merge, \npublish, distribute, sublicense, and/or sell"]
        C["Include copyright and permission notice"]
        D["No Warranty Provided"]
        
        A --> B
        B --> C
        B --> D
    end
```

Sources: [LICENSE:1-21]()

## Update System

Lighthouse includes an automatic update checking system that periodically verifies if a newer version is available. This system operates asynchronously to avoid interfering with the user's workflow.

### Update Checking Process

The update system works by comparing the current version of Lighthouse with the latest version available on GitHub's release API.

```mermaid
sequenceDiagram
    participant "User Interface" as UI
    participant "check_for_update()" as Check
    participant "Update Thread" as Thread
    participant "GitHub API" as GitHub
    
    UI->>Check: Initialize update check
    Check->>Thread: Create and start async thread
    Thread->>GitHub: Request latest release info
    GitHub-->>Thread: Return release data
    Thread->>Thread: Compare versions
    alt Update Available
        Thread->>UI: Notify user via callback
    else No Update Needed
        Thread->>Thread: Return silently
    end
```

Sources: [plugins/lighthouse/util/update.py:19-29](), [plugins/lighthouse/util/update.py:30-61]()

### Version Comparison Logic

Lighthouse uses a simple version comparison mechanism that extracts numerical digits from the version strings and compares them as integers.

```mermaid
graph TD
    A["Get Remote Version from GitHub API"]
    B["Convert Versions to Integers"]
    C["Compare Version Numbers"]
    D{"Is Local Version\n>= Remote Version?"}
    E["No Action Required"]
    F["Show Update Notification"]
    
    A --> B
    B --> C
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
    
    style D shape:rhombus
```

When an update is available, the user is presented with a notification message that includes:
- Latest version number
- Current version number
- Instructions to download from GitHub

Sources: [plugins/lighthouse/util/update.py:45-61]()

## Technical Implementation

The update system is implemented in the `update.py` module and consists of two primary functions:

1. `check_for_update(current_version, callback)`: The entry point that creates and starts a background thread for the update check
2. `async_update_check(current_version, callback)`: The worker function that runs in the background thread

### API Interaction

The update checker queries the GitHub API at:
```
https://api.github.com/repos/gaasedelen/lighthouse/releases/latest
```

This endpoint returns JSON data containing information about the latest release, including the tag name which is used as the version identifier.

```mermaid
graph TD
    subgraph "Update Checker Components"
        A["update.py"]
        B["check_for_update()"]
        C["async_update_check()"]
        D["GitHub API"]
        E["Version Parser"]
        F["Callback Function"]
        
        A -->|"Contains"| B
        A -->|"Contains"| C
        B -->|"Calls"| C
        C -->|"Requests"| D
        C -->|"Uses"| E
        C -->|"Invokes"| F
    end
```

Sources: [plugins/lighthouse/util/update.py:17-61]()

## Manual Updates

While the automatic update checker notifies users about available updates, the actual update process must be performed manually. To update Lighthouse:

1. Download the latest release from the GitHub repository
2. Extract the new version
3. Replace the existing installation following the instructions in the [Installation](#1.2) page

The manual update approach ensures users have full control over when and how updates are applied to their environment.

Sources: [plugins/lighthouse/util/update.py:56-59]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lighthouse/ui/coverage_overview.py](plugins/lighthouse/ui/coverage_overview.py)
- [plugins/lighthouse/util/qt/util.py](plugins/lighthouse/util/qt/util.py)
- [plugins/lighthouse/util/qt/waitbox.py](plugins/lighthouse/util/qt/waitbox.py)

</details>



This document provides a comprehensive overview of the user interface components in Lighthouse, a code coverage exploration plugin. It explains the architecture of the UI system, key components, their relationships, and how they work together to visualize and manage coverage data. For details about specific UI components like the Coverage Overview Widget or Composing Shell, see their dedicated pages ([Coverage Overview Widget](#2.1), [Composing Shell](#2.3)).

## UI Architecture

The Lighthouse user interface is built using Qt and is designed to provide an intuitive way to explore and analyze code coverage data in disassemblers. The UI integrates with the core Lighthouse engine to visualize coverage information.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Overview["CoverageOverview"]
        TableView["CoverageTableView"]
        TableModel["CoverageTableModel"]
        TableController["CoverageTableController"]
        Shell["ComposingShell"]
        ComboBox["CoverageComboBox"]
        Xref["CoverageXref"]
        Settings["TableSettingsMenu"]
    end
    
    subgraph "Core Layer"
        Core["LighthouseCore"]
        Director["CoverageDirector"]
        Painter["DatabasePainter"]
    end
    
    Overview --> TableView
    Overview --> TableModel
    Overview --> TableController
    Overview --> Shell
    Overview --> ComboBox
    Overview --> Settings
    
    TableView --> TableModel
    TableController --> TableModel
    
    Overview --> Core
    Shell --> Director
    ComboBox --> Director
    
    Core --> Director
    Core --> Painter
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:1-365](). [README.md:1-213]().

### Component Hierarchy

The UI system has a hierarchical structure with the Coverage Overview serving as the main container for other UI components.

```mermaid
graph TD
    subgraph "Coverage Overview Widget"
        Overview["CoverageOverview"]
        Toolbar["QToolBar"]
        TableArea["Table Area"]
    end
    
    subgraph "Toolbar Components"
        Shell["ComposingShell"]
        ComboBox["CoverageComboBox"]
        SettingsBtn["Settings Button"]
    end
    
    subgraph "Table Components"
        TableView["CoverageTableView"]
        TableModel["CoverageTableModel"]
        TableController["CoverageTableController"]
    end
    
    Overview --> Toolbar
    Overview --> TableArea
    
    Toolbar --> Shell
    Toolbar --> ComboBox
    Toolbar --> SettingsBtn
    
    TableArea --> TableView
    TableView --> TableModel
    TableController --> TableModel
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:78-203]().

## Key UI Components

### Coverage Overview

The Coverage Overview is the main UI widget that provides a function-level view of the loaded coverage data. It contains and manages all other UI components, including the coverage table, composing shell, and coverage combo box.

The Overview is responsible for:
- Initializing all UI components
- Laying out the interface elements
- Handling UI events
- Refreshing the display when coverage data changes

The Coverage Overview is implemented in the `CoverageOverview` class, which initializes and manages the other UI components. It connects to the `CoverageDirector` to receive updates when coverage data changes.

Sources: [plugins/lighthouse/ui/coverage_overview.py:20-77]().

### Coverage Table System

The coverage table system consists of three main components:

1. **CoverageTableModel**: Manages the data to be displayed in the table
2. **CoverageTableView**: Visualizes the table data
3. **CoverageTableController**: Handles user interactions with the table

The table displays function-level coverage information, including function names, coverage percentages, and metadata. The table model fetches data from the `CoverageDirector` and formats it for display.

Sources: [plugins/lighthouse/ui/coverage_overview.py:91-97](), [README.md:70-75]().

### Toolbar Components

The toolbar at the bottom of the Coverage Overview contains:

1. **ComposingShell**: A command-line interface for creating coverage compositions using logical operations
2. **CoverageComboBox**: A dropdown for selecting active coverage sets
3. **Settings Button**: Provides access to table settings and preferences

The toolbar elements are laid out horizontally with a splitter between the shell and combobox, allowing users to resize these components as needed.

Sources: [plugins/lighthouse/ui/coverage_overview.py:99-169](), [README.md:105-151]().

## UI Initialization and Lifecycle

The initialization of the UI occurs in several stages, as shown below:

```mermaid
sequenceDiagram
    participant LighthouseCore as "LighthouseCore"
    participant Overview as "CoverageOverview"
    participant UI as "UI Components"
    participant Director as "CoverageDirector"
    
    LighthouseCore->>Overview: create(widget)
    Overview->>Overview: _ui_init()
    Overview->>UI: initialize table, toolbar, signals
    Overview->>Overview: _ui_layout()
    Overview->>Overview: refresh()
    Overview->>Director: register for refreshed signal
    
    Note over Overview: Widget shown to user
    
    Director->>Overview: refreshed signal
    Overview->>UI: refresh()
    
    Note over Overview: Widget being destroyed
    
    Overview->>Overview: terminate()
    Overview->>UI: cleanup references
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:78-203](), [plugins/lighthouse/ui/coverage_overview.py:246-364]().

The UI initialization process involves:

1. Creating the table model, controller, and view
2. Setting up the toolbar with the shell, combobox, and settings button
3. Connecting signals between components
4. Laying out the UI elements using a grid layout
5. Registering for updates from the CoverageDirector

The UI component lifecycle is managed through an event filter that handles events like widget destruction and updates. When the widget is destroyed, the `terminate()` method is called to clean up references to prevent memory leaks.

Sources: [plugins/lighthouse/ui/coverage_overview.py:246-364]().

## UI Utilities

Lighthouse includes several Qt utilities to support the UI components:

### Wait Box

The `WaitBox` is a modal dialog that displays a message to the user while a long operation is in progress. It can optionally include an abort button.

Sources: [plugins/lighthouse/util/qt/waitbox.py:11-103]().

### QMainthread

The `QMainthread` utility ensures that UI operations are executed on the main thread, which is necessary for thread safety in Qt applications. It provides methods to execute functions on the main thread either synchronously or asynchronously.

Sources: [plugins/lighthouse/util/qt/util.py:291-368]().

### Qt Helper Functions

Lighthouse includes various helper functions for common Qt operations:

- **MonospaceFont()**: Creates a monospace font for use in the UI
- **color_text()**: Creates colorized HTML text
- **copy_to_clipboard()**: Copies text to the system clipboard
- **get_qt_icon()**: Retrieves standard Qt icons
- **get_dpi_scale()**: Gets a DPI scaling factor for consistent UI sizing
- **prompt_string()**: Shows a dialog to prompt the user for input

Sources: [plugins/lighthouse/util/qt/util.py:16-133]().

## UI Refresh and Theming

The UI components support theme changes and data refreshes through dedicated methods:

### Refresh

The `refresh()` method updates the UI to reflect the current state of coverage data:

```python
@disassembler.execute_ui
def refresh(self):
    self._table_model.refresh()
    self._shell.refresh()
    self._combobox.refresh()
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:227-234]().

### Theme Refresh

The `refresh_theme()` method updates visual elements when the theme changes:

```python
@disassembler.execute_ui
def refresh_theme(self):
    self._table_view.refresh_theme()
    self._table_model.refresh_theme()
    self._shell.refresh_theme()
    self._combobox.refresh_theme()
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:236-244]().

The UI system supports two default themes (light and dark), with the ability to create custom themes using JSON configuration files.

Sources: [README.md:182-191]().

## Integration with Disassemblers

The UI system is designed to work with both IDA Pro and Binary Ninja. It uses an abstraction layer to handle differences between these disassemblers.

```mermaid
graph TB
    subgraph "UI Components"
        Overview["CoverageOverview"]
        UI["Other UI Components"]
    end
    
    subgraph "Integration Layer"
        Core["LighthouseCore"]
        IDACore["LighthouseIDA"]
        BNCore["LighthouseBinja"]
    end
    
    subgraph "Disassemblers"
        IDA["IDA Pro API"]
        BN["Binary Ninja API"]
    end
    
    Overview --> Core
    UI --> Core
    
    Core --> IDACore
    Core --> BNCore
    
    IDACore --> IDA
    BNCore --> BN
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:287-294](), [README.md:32-47]().

The UI handles disassembler-specific concerns through special cases in the event filter, such as managing widget visibility when switching between reversing and debugging modes in IDA Pro.

Sources: [plugins/lighthouse/ui/coverage_overview.py:287-364]().

---

# Page: Coverage Overview Widget

# Coverage Overview Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/composer/shell.py](plugins/lighthouse/composer/shell.py)
- [plugins/lighthouse/ui/coverage_combobox.py](plugins/lighthouse/ui/coverage_combobox.py)
- [plugins/lighthouse/ui/coverage_overview.py](plugins/lighthouse/ui/coverage_overview.py)
- [plugins/lighthouse/ui/coverage_table.py](plugins/lighthouse/ui/coverage_table.py)
- [plugins/lighthouse/util/qt/util.py](plugins/lighthouse/util/qt/util.py)
- [plugins/lighthouse/util/qt/waitbox.py](plugins/lighthouse/util/qt/waitbox.py)

</details>



## Purpose and Overview

The Coverage Overview Widget is the primary user interface component in Lighthouse for visualizing and interacting with code coverage data. It provides a tabular view of functions with their coverage statistics, tools for creating and manipulating coverage compositions, and mechanisms for selecting between different coverage datasets.

This document describes the Coverage Overview Widget's components, their relationships, and how users interact with them. For information about the underlying coverage data management, see [Core Engine](#3) and [Coverage Director](#3.1).

## Architecture and Components

The Coverage Overview Widget integrates several specialized components to provide a comprehensive interface for code coverage analysis and visualization.

### Component Structure

```mermaid
graph TB
    CovOverview["CoverageOverview"]
    TableView["CoverageTableView"]
    TableModel["CoverageTableModel"]
    TableController["CoverageTableController"]
    Toolbar["Toolbar"]
    Shell["ComposingShell"]
    ComboBox["CoverageComboBox"]
    Settings["Settings Button"]
    Director["CoverageDirector"]
    
    CovOverview --> TableView
    CovOverview --> TableModel
    CovOverview --> TableController
    CovOverview --> Toolbar
    
    TableView --> TableModel
    TableView --> TableController
    
    Toolbar --> Shell
    Toolbar --> ComboBox
    Toolbar --> Settings
    
    TableModel <-.-> Director
    Shell <-.-> Director
    ComboBox <-.-> Director
    TableController <-.-> Director
```

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:20-102]()
- [plugins/lighthouse/ui/coverage_table.py:20-102]()

### Component Initialization

The `CoverageOverview` class serves as the container for all UI elements and manages their creation and lifecycle:

```mermaid
sequenceDiagram
    participant CovOverview as "CoverageOverview"
    participant TableModel as "CoverageTableModel"
    participant TableController as "CoverageTableController"
    participant TableView as "CoverageTableView"
    participant Shell as "ComposingShell"
    participant ComboBox as "CoverageComboBox"
    participant Director as "CoverageDirector"
    
    CovOverview->>CovOverview: __init__(lctx, widget)
    CovOverview->>CovOverview: _ui_init()
    CovOverview->>CovOverview: _ui_init_table()
    CovOverview->>TableModel: Create(lctx, widget)
    CovOverview->>TableController: Create(lctx, model)
    CovOverview->>TableView: Create(controller, model, widget)
    CovOverview->>CovOverview: _ui_init_toolbar()
    CovOverview->>Shell: Create(lctx, table_model, table_view)
    CovOverview->>ComboBox: Create(director)
    CovOverview->>CovOverview: _ui_layout()
    CovOverview->>Director: Register for signals
    CovOverview->>CovOverview: refresh()
```

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:25-47]()
- [plugins/lighthouse/ui/coverage_overview.py:78-102]()

## Coverage Table

The coverage table is the central component of the widget, displaying function-level coverage information and enabling user interaction with this data.

### Table Components and Data Flow

```mermaid
graph TB
    Director["CoverageDirector"]
    TableModel["CoverageTableModel"]
    TableView["CoverageTableView"]
    TableController["CoverageTableController"]
    Metadata["DatabaseMetadata"]
    User["User"]
    
    Director --"coverage data"--> TableModel
    Metadata --"function info"--> TableModel
    TableModel --"data"-->TableView
    TableView --"user actions"-->TableController
    TableController --"actions"-->Director
    User --"interacts with"-->TableView
    Director --"signals"-->TableModel
```

Sources:
- [plugins/lighthouse/ui/coverage_table.py:20-102]()
- [plugins/lighthouse/ui/coverage_table.py:713-777]()

### Table Columns and Structure

The table presents function coverage data in the following columns:

| Column | ID | Description |
|--------|------|-------------|
| Cov % | COV_PERCENT | Percentage of instructions executed in the function |
| Func Name | FUNC_NAME | Name of the function |
| Address | FUNC_ADDR | Memory address of the function |
| Blocks Hit | BLOCKS_HIT | Number of basic blocks executed out of total |
| Instr. Hit | INST_HIT | Number of instructions executed out of total |
| Func Size | FUNC_SIZE | Size of function in bytes |
| CC | COMPLEXITY | Cyclomatic complexity of the function |

These column constants are defined in `CoverageTableModel` and used for data access and formatting:

```python
COV_PERCENT  = 0
FUNC_NAME    = 1
FUNC_ADDR    = 2
BLOCKS_HIT   = 3
INST_HIT     = 4
FUNC_SIZE    = 5
COMPLEXITY   = 6
```

Sources:
- [plugins/lighthouse/ui/coverage_table.py:713-777]()

### User Interactions with the Table

The table supports several user interactions:

1. **Navigation**: Double-clicking a function navigates to it in the disassembler
2. **Context Menu**: Right-clicking provides function-specific actions:
   - Renaming functions
   - Copying function names/addresses
   - Adding/clearing prefixes
   - Exporting to HTML
3. **Sorting**: Clicking column headers sorts the table by that column
4. **Keyboard Navigation**: Both arrow keys and Vi-style bindings (h/j/k/l)

```mermaid
sequenceDiagram
    participant User
    participant TableView as "CoverageTableView"
    participant TableController as "CoverageTableController"
    participant Disassembler
    
    User->>TableView: Double-click function
    TableView->>TableController: navigate_to_function(row)
    TableController->>Disassembler: Navigate to function address
    
    User->>TableView: Right-click function
    TableView->>TableView: Show context menu
    User->>TableView: Select menu action
    TableView->>TableController: Process action
    
    User->>TableView: Click column header
    TableView->>TableView: Sort by column
```

Sources:
- [plugins/lighthouse/ui/coverage_table.py:247-302]()
- [plugins/lighthouse/ui/coverage_table.py:364-411]()
- [plugins/lighthouse/ui/coverage_table.py:602-633]()

## Toolbar Components

The toolbar at the bottom of the Coverage Overview Widget contains tools for manipulating coverage data.

### Composing Shell

The `ComposingShell` is a text input component that allows users to create custom coverage compositions using logical expressions.

```mermaid
graph TB
    Shell["ComposingShell"]
    Line["ComposingLine (TextInput)"]
    Parser["CompositionParser"]
    Completer["QCompleter"]
    Director["CoverageDirector"]
    
    Shell-->Line
    Shell-->Parser
    Shell-->Completer
    
    Line--"text changed"-->Shell
    Shell--"parse text"-->Parser
    Parser--"AST/tokens"-->Shell
    Shell--"cache composition"-->Director
    Director--"coverage data"-->Shell
```

The shell supports various types of input:

1. **Coverage Compositions**: Logical expressions combining coverage sets
   - Example: `(A & B) | C`
   
2. **Search Commands**: Filter the function table by name
   - Example: `/parse_dns`
   
3. **Jump Commands**: Navigate to functions by address or name
   - Example: `0x804010a` or `sub_1400016F0`

Sources:
- [plugins/lighthouse/composer/shell.py:10-102]()
- [plugins/lighthouse/composer/shell.py:597-683]()
- [plugins/lighthouse/composer/shell.py:339-518]()

### Coverage ComboBox

The `CoverageComboBox` provides a dropdown list for selecting and managing coverage sets.

```mermaid
graph TB
    ComboBox["CoverageComboBox"]
    View["CoverageComboBoxView (Table)"]
    Model["CoverageComboBoxModel"]
    Director["CoverageDirector"]
    
    ComboBox-->View
    ComboBox-->Model
    
    Model--"coverage entries"-->View
    Director--"coverage data"-->Model
    ComboBox--"selection changed"-->Director
    Director--"signals"-->ComboBox
```

The ComboBox displays:
- Special entries (Hot Shell, Aggregate)
- A separator line
- User-created coverage sets with delete options (X icon)
- Coverage statistics and filenames

Sources:
- [plugins/lighthouse/ui/coverage_combobox.py:27-142]()
- [plugins/lighthouse/ui/coverage_combobox.py:294-507]()
- [plugins/lighthouse/ui/coverage_combobox.py:512-748]()

## Data Flow and Signal Connections

The Coverage Overview Widget components communicate through a network of Qt signals and slots to maintain synchronized state.

```mermaid
sequenceDiagram
    participant Director as "CoverageDirector"
    participant Overview as "CoverageOverview"
    participant TableModel as "CoverageTableModel"
    participant Shell as "ComposingShell"
    participant ComboBox as "CoverageComboBox"
    
    Director->>TableModel: coverage_switched signal
    Director->>TableModel: coverage_modified signal
    Director->>TableModel: function_renamed signal
    
    Director->>Shell: coverage_switched signal
    Director->>Shell: coverage_created signal
    Director->>Shell: coverage_deleted signal
    Director->>Shell: coverage_modified signal
    
    Director->>ComboBox: coverage_switched signal
    Director->>ComboBox: coverage_modified signal
    Director->>ComboBox: coverage_created signal
    Director->>ComboBox: coverage_deleted signal
    
    Director->>Overview: refreshed signal
```

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:42-47]()
- [plugins/lighthouse/ui/coverage_table.py:836-842]()
- [plugins/lighthouse/ui/coverage_combobox.py:141-142]()
- [plugins/lighthouse/composer/shell.py:126-130]()

## Creating Coverage Compositions

The Composing Shell enables users to create new coverage sets by combining existing ones with logical operations:

1. **Enter an expression** in the shell (e.g., `(A & B) | C`)
2. **Real-time validation** occurs with syntax highlighting
3. **Press Enter** to save the composition
4. **Name the composition** in the dialog prompt
5. **New composition** is created and added to the ComboBox

```mermaid
sequenceDiagram
    participant User
    participant Shell as "ComposingShell"
    participant Parser as "CompositionParser"
    participant Director as "CoverageDirector"
    
    User->>Shell: Type expression
    Shell->>Parser: parse(text, shorthand)
    Parser-->>Shell: Return tokens and AST
    
    Shell->>Director: cache_composition(ast)
    
    User->>Shell: Press Enter
    Shell->>User: Prompt for name
    User->>Shell: Enter name
    Shell->>Director: add_composition(name, ast)
    Director->>Shell: coverage_created signal
```

Sources:
- [plugins/lighthouse/composer/shell.py:560-683]()

## Search and Filter

The Composing Shell also acts as a search interface for the coverage table:

1. **Type `/` followed by search term**
2. **Table filters** to show only matching functions
3. **Coverage percentage** of matching functions is displayed in the shell label

```mermaid
sequenceDiagram
    participant User
    participant Shell as "ComposingShell"
    participant TableModel as "CoverageTableModel"
    
    User->>Shell: Type "/function_name"
    Shell->>Shell: is_search(text) == true
    Shell->>Shell: _execute_search(text)
    Shell->>TableModel: filter_string(search_text)
    TableModel->>TableModel: Apply filter
    Shell->>Shell: Update label with coverage %
```

Sources:
- [plugins/lighthouse/composer/shell.py:336-406]()

## Theme and Visual Styling

The Coverage Overview Widget supports themable UI elements with each component implementing a `refresh_theme()` method:

```mermaid
graph TB
    Overview["CoverageOverview.refresh_theme()"]
    TableView["CoverageTableView.refresh_theme()"]
    TableModel["CoverageTableModel.refresh_theme()"]
    Shell["ComposingShell.refresh_theme()"]
    ComboBox["CoverageComboBox.refresh_theme()"]
    
    Overview-->TableView
    Overview-->TableModel
    Overview-->Shell
    Overview-->ComboBox
```

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:236-244]()
- [plugins/lighthouse/ui/coverage_table.py:40-61]()
- [plugins/lighthouse/ui/coverage_combobox.py:232-264]()
- [plugins/lighthouse/composer/shell.py:165-194]()

## Event Handling and Lifecycle

The Coverage Overview Widget uses an `EventProxy` class to handle Qt events related to widget lifecycle:

```mermaid
graph TB
    Widget["CoverageOverview Widget"]
    EventProxy["EventProxy"]
    Events["Qt Events"]
    
    Widget--"installEventFilter"-->EventProxy
    Events--"eventFilter(source, event)"-->EventProxy
    
    subgraph "Handled Events"
        Destroy["EventDestroy - Cleanup resources"]
        Layout["EventLayoutRequest - Initialize"]
        Update["EventUpdateLater - Cache metadata"]
    end
    
    EventProxy-->Destroy
    EventProxy-->Layout
    EventProxy-->Update
```

This event proxy ensures proper initialization and cleanup of the widget resources.

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:252-364]()

## Practical Usage

The Coverage Overview Widget provides several key workflows for analyzing code coverage:

1. **Function Analysis**:
   - View coverage statistics per function
   - Sort by coverage percentage to find poorly covered areas
   - Navigate to functions for detailed analysis

2. **Coverage Set Management**:
   - Switch between different coverage datasets using the ComboBox
   - Delete unused coverage sets
   - Create new compositions of existing coverage

3. **Targeted Analysis**:
   - Search for specific functions using the `/` prefix
   - Filter the table to focus on areas of interest
   - Jump directly to functions using addresses or names

The integration of table view, composition tools, and selection mechanisms creates a powerful interface for understanding and manipulating code coverage data.

Sources:
- [plugins/lighthouse/ui/coverage_overview.py:227-235]()
- [plugins/lighthouse/ui/coverage_table.py:356-442]()
- [plugins/lighthouse/composer/shell.py:336-518]()

---

# Page: Coverage Table

# Coverage Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/composer/shell.py](plugins/lighthouse/composer/shell.py)
- [plugins/lighthouse/ui/coverage_combobox.py](plugins/lighthouse/ui/coverage_combobox.py)
- [plugins/lighthouse/ui/coverage_table.py](plugins/lighthouse/ui/coverage_table.py)

</details>



The Coverage Table is a core UI component in Lighthouse that displays detailed function coverage information in a structured tabular format. It follows the Model-View-Controller (MVC) pattern and provides users with interactive capabilities to explore, sort, filter, and manipulate coverage data. This page explains the architecture, components, and functionality of the Coverage Table system.

For information about how to interact with the coverage table through the composing shell, see [Composing Shell](#2.3). For cross-referencing specific coverage information, see [Coverage XRef](#2.4).

## Architecture Overview

The Coverage Table implements a classic MVC architecture consisting of three main components:

1. **Model (`CoverageTableModel`)**: Manages the data, including coverage metrics and function information
2. **View (`CoverageTableView`)**: Handles the visual display of the table, including rows, columns, and styling
3. **Controller (`CoverageTableController`)**: Processes user actions and coordinates between the model and view

```mermaid
classDiagram
    direction TB
    class CoverageTableView {
        +QTableView
        -_controller: CoverageTableController
        -_model: CoverageTableModel
        +refresh_theme()
        +_ui_init()
        +_ui_entry_double_click()
    }
    class CoverageTableController {
        -lctx: LighthouseContext
        -_model: CoverageTableModel
        +rename_table_function()
        +copy_name()
        +copy_address()
        +navigate_to_function()
        +export_to_html()
    }
    class CoverageTableModel {
        -lctx: LighthouseContext
        -_director: CoverageDirector
        -row2func: dict
        -_visible_metadata: dict
        -_visible_coverage: dict
        +data()
        +rowCount()
        +sort()
        +filter_zero_coverage()
        +filter_string()
    }
    
    CoverageTableView --> CoverageTableController : uses
    CoverageTableView --> CoverageTableModel : displays data from
    CoverageTableController --> CoverageTableModel : manipulates
```

Sources: [plugins/lighthouse/ui/coverage_table.py:17-451](), [plugins/lighthouse/ui/coverage_table.py:440-707](), [plugins/lighthouse/ui/coverage_table.py:708-1452]()

## Table Model

The `CoverageTableModel` class ([plugins/lighthouse/ui/coverage_table.py:712-1452]()) manages all the data that appears in the coverage table. It extends `QAbstractTableModel` to integrate with Qt's model-view architecture.

### Table Columns and Data

The model defines seven columns that display different aspects of function coverage:

```
| Column Name    | Description                               | Column Constant |
|----------------|-------------------------------------------|-----------------|
| Coverage %     | Percentage of instructions executed       | COV_PERCENT     |
| Function Name  | Name of the function                      | FUNC_NAME       |
| Address        | Function address                          | FUNC_ADDR       |
| Blocks Hit     | Number/ratio of basic blocks executed     | BLOCKS_HIT      |
| Instructions   | Number/ratio of instructions executed     | INST_HIT        |
| Function Size  | Size of function in bytes                 | FUNC_SIZE       |
| CC             | Cyclomatic Complexity                     | COMPLEXITY      |
```

Sources: [plugins/lighthouse/ui/coverage_table.py:716-751]()

### Data Management

The model maintains multiple internal data structures:

1. `row2func`: Maps row numbers to function addresses for quick lookups
2. `func2row`: Maps function addresses to row numbers (inverse of row2func)
3. `_visible_metadata`: Dictionary of function metadata for displayed functions
4. `_visible_coverage`: Dictionary of coverage data for displayed functions 
5. `_no_coverage`: List of functions with no coverage data

The model receives coverage data from the `CoverageDirector` component and maintains this mapping to efficiently display and manipulate the data.

```mermaid
flowchart TB
    subgraph "Data Sources"
        director["CoverageDirector"]
        metadata["DatabaseMetadata"]
    end
    
    subgraph "CoverageTableModel"
        data["Internal Data Structures"]
        filters["Filtering System"]
        sorting["Sorting System"]
    end
    
    director -->|"coverage data"| data
    metadata -->|"function metadata"| data
    data -->|"powers"| filters
    data -->|"powers"| sorting
    
    subgraph "UI Outputs"
        view["CoverageTableView"]
        html["HTML Export"]
    end
    
    data -->|"display data"| view
    data -->|"export data"| html
```

Sources: [plugins/lighthouse/ui/coverage_table.py:777-794](), [plugins/lighthouse/ui/coverage_table.py:1346-1433]()

### Filtering and Sorting

The model supports two types of filtering:

1. **Zero coverage filtering**: Can hide functions with 0% coverage
2. **String filtering**: Can filter functions by name substring

The table can be sorted by any column, with special handling for coverage metrics versus function metadata.

Sources: [plugins/lighthouse/ui/coverage_table.py:1034-1120](), [plugins/lighthouse/ui/coverage_table.py:1310-1335]()

## Table View

The `CoverageTableView` ([plugins/lighthouse/ui/coverage_table.py:20-138]()) handles the visual display of coverage data and user interaction with the table.

### UI Initialization and Styling

The view configures several visual aspects of the table:
- Column widths based on content
- Row heights for optimal readability
- Text alignment (customizable per column)
- Sorting indicators
- Selection behavior (selects entire rows)

The view responds to theme changes by updating colors for:
- Table background
- Text color
- Selection highlighting
- Grid lines

Sources: [plugins/lighthouse/ui/coverage_table.py:97-194]()

### Context Menu Handling

The view provides two distinct context menus:

1. **Row context menu**: Appears when right-clicking on a table row, offering options like:
   - Rename function
   - Copy function name/address
   - Prefix selected functions
   - Clear prefixes

2. **Header context menu**: Appears when right-clicking on column headers, allowing:
   - Toggle column alignment

```mermaid
sequenceDiagram
    actor User
    participant TableView as "CoverageTableView"
    participant Controller as "CoverageTableController"
    participant Director as "CoverageDirector"
    participant Disassembler as "Disassembler"

    User->>TableView: Double-click row
    TableView->>Controller: _ui_entry_double_click()
    Controller->>Director: Get coverage for function
    Controller->>Disassembler: navigate_to_function()
    
    User->>TableView: Right-click row
    TableView->>TableView: _populate_table_ctx_menu()
    TableView-->>User: Display context menu
    User->>TableView: Select "Rename"
    TableView->>Controller: rename_table_function()
    Controller->>Disassembler: Set function name
```

Sources: [plugins/lighthouse/ui/coverage_table.py:196-437]()

## Table Controller

The `CoverageTableController` ([plugins/lighthouse/ui/coverage_table.py:443-707]()) serves as the logical bridge between the UI and data model, handling user interactions and executing commands.

### Key Functionality

The controller implements various actions that can be triggered from the UI:

1. **Navigation**: Jump to specific functions in the disassembler
2. **Function renaming**: Rename functions from the coverage table
3. **Copy operations**: Copy function names, addresses, or both
4. **Function prefixing**: Add or clear prefixes to function names
5. **Data export**: Export the coverage table to HTML report
6. **Developer operations**: Dump orphan or internal addresses

Sources: [plugins/lighthouse/ui/coverage_table.py:453-691]()

### HTML Export

The controller provides functionality to export the coverage table to an HTML report, preserving the table structure, colors, and data. This report includes:
- Coverage summary information
- Binary details
- Complete function coverage table

Sources: [plugins/lighthouse/ui/coverage_table.py:651-691](), [plugins/lighthouse/ui/coverage_table.py:1154-1305]()

## Integration with Other Components

The Coverage Table integrates with several other Lighthouse components:

```mermaid
flowchart TB
    subgraph "Core Components"
        director["CoverageDirector"]
        metadata["DatabaseMetadata"]
    end
    
    subgraph "UI Components"
        coverageTable["Coverage Table"]
        shell["Composing Shell"]
        comboBox["Coverage ComboBox"]
        overview["Coverage Overview"]
    end
    
    director -->|"provides coverage data"| coverageTable
    metadata -->|"provides function info"| coverageTable
    coverageTable -->|"displays in"| overview
    shell -->|"filters"| coverageTable
    comboBox -->|"switches coverage"| director
    
    subgraph "Disassembler Integration"
        painter["DatabasePainter"]
        disasm["Disassembler API"]
    end
    
    coverageTable -->|"navigates to"| disasm
```

Sources: [plugins/lighthouse/ui/coverage_table.py:25-34](), [plugins/lighthouse/composer/shell.py:24-33](), [plugins/lighthouse/ui/coverage_combobox.py:39-47]()

### Interaction with Composing Shell

The Coverage Table model is connected to the Composing Shell, allowing for:
- Dynamic filtering based on user input in the shell
- Real-time updates when coverage compositions are created
- Jumping to specific functions by typing addresses or names

Sources: [plugins/lighthouse/composer/shell.py:133-134](), [plugins/lighthouse/composer/shell.py:300-330]()

### Connection with Coverage ComboBox

When users select a different coverage set from the ComboBox:
1. The director switches the active coverage
2. The table model receives a notification
3. The table refreshes to show the new coverage data

Sources: [plugins/lighthouse/ui/coverage_combobox.py:208-220]()

## Key Features

### Sorting and Filtering

Users can:
- Sort the table by any column (ascending or descending)
- Filter out functions with 0% coverage
- Filter functions by name using a search query
- Get specific coverage percentages for subsets of functions

Sources: [plugins/lighthouse/ui/coverage_table.py:1034-1120](), [plugins/lighthouse/ui/coverage_table.py:1310-1335]()

### Navigation and Selection

The table supports:
- Double-clicking to jump to a function in the disassembler
- VIM-style key bindings (h/j/k/l) for navigation
- Visual selection of multiple functions for batch operations

Sources: [plugins/lighthouse/ui/coverage_table.py:67-95](), [plugins/lighthouse/ui/coverage_table.py:248-255]()

### Customization and Theme Support

The table adapts to the user's environment:
- Scales properly with different DPI settings
- Supports light and dark themes
- Allows toggling column alignment

Sources: [plugins/lighthouse/ui/coverage_table.py:40-61](), [plugins/lighthouse/ui/coverage_table.py:635-649]()

### Data Import and Export

- Import coverage data from various sources via the director
- Export table data to HTML reports for external analysis
- Copy function information to clipboard in various formats

Sources: [plugins/lighthouse/ui/coverage_table.py:521-563](), [plugins/lighthouse/ui/coverage_table.py:651-691]()

### Special Handling

- Support for orphan coverage (addresses that don't map to known functions)
- Debug features for analyzing unmapped coverage addresses
- Convenient function prefixing for organizing functions

Sources: [plugins/lighthouse/ui/coverage_table.py:404-410](), [plugins/lighthouse/ui/coverage_table.py:489-515](), [plugins/lighthouse/ui/coverage_table.py:570-597]()

## Table Customization

The Coverage Table provides several customization options:

1. **Column Alignment**: Toggle between center-aligned and left-aligned columns
2. **Filtering Options**: Hide or show functions with zero coverage
3. **Theme Integration**: Automatically adapts to the current Lighthouse theme
4. **Keyboard Navigation**: Supports VIM-style key bindings

Sources: [plugins/lighthouse/ui/coverage_table.py:635-649](), [plugins/lighthouse/ui/coverage_table.py:67-95]()

---

# Page: Composing Shell

# Composing Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lighthouse/composer/shell.py](plugins/lighthouse/composer/shell.py)
- [plugins/lighthouse/ui/coverage_combobox.py](plugins/lighthouse/ui/coverage_combobox.py)
- [plugins/lighthouse/ui/coverage_table.py](plugins/lighthouse/ui/coverage_table.py)

</details>



The Composing Shell is an interactive component of Lighthouse that enables users to create and manipulate coverage data through logical expressions. It provides a powerful command-line interface for combining coverage sets, searching for functions, and navigating within the disassembly.

This document explains the Composing Shell's architecture, syntax, and usage. For information about the Coverage Cross-reference feature, see [Coverage XRef](#2.4).

## 1. Overview and Architecture

The Composing Shell allows users to perform logical operations on coverage data sets, creating new compositions that reveal execution relationships across multiple runs. This feature helps researchers explore code coverage patterns that might otherwise be obscured within individual coverage sets.

```mermaid
graph TB
    subgraph "UI Components"
        Shell["ComposingShell"]
        Line["ComposingLine"]
        Label["Line Label"]
        Completer["QCompleter"]
    end
    
    subgraph "Parsing System"
        Parser["CompositionParser"]
        AST["Abstract Syntax Tree"]
        Tokens["Parsed Tokens"]
    end
    
    subgraph "Lighthouse Core"
        Director["CoverageDirector"]
        Coverage["DatabaseCoverage"]
    end
    
    Shell --> Line
    Shell --> Label
    Shell --> Completer
    Shell --> Parser
    
    Parser --> AST
    Parser --> Tokens
    
    Shell --> Director
    Director --> Coverage
    
    User["User Input"] --> Line
    Line --> Parser
    AST --> Director
    Director --> |"New Coverage"| Coverage
```

Sources: [plugins/lighthouse/composer/shell.py:10-30](), [README.md:105-115]()

The Composing Shell is located at the bottom of the Coverage Overview window, providing a command-line interface for users to input composition expressions, search queries, and jump commands.

## 2. UI Components

The Composing Shell consists of several UI components that work together to provide a responsive and informative interface:

```mermaid
graph LR
    subgraph "ComposingShell Widget"
        Label["Line Label\n(Shows mode/status)"]
        Line["ComposingLine\n(Text input)"]
        Hint["Coverage Hint\n(Dropdown)"]
    end
    
    User["User"] --> |"Types expression"| Line
    Line --> |"Text changed"| Parser["Parser"]
    Parser --> |"Syntax highlighting"| Line
    Parser --> |"Valid AST"| Director["CoverageDirector"]
    Line --> |"Cursor position"| Hint
    Label --> |"Shows mode or coverage %"| User
```

Sources: [plugins/lighthouse/composer/shell.py:64-154]()

### 2.1 Label

The label at the start of the shell changes based on the current mode of operation:
- "Composer" - Default mode for coverage composition
- "Search" - When entering a search query
- "Jump" - When entering a jump target
- "XX.XX%" - When displaying coverage percentage for search results

Sources: [plugins/lighthouse/composer/shell.py:87-92]()

### 2.2 ComposingLine

The ComposingLine is a customized text input field that behaves like a command-line shell. It's implemented as a `QPlainTextEdit` that's been modified to function more like a single-line input box with added features such as:

- Syntax highlighting
- Error indication
- Signal handling for the Enter/Return key

Sources: [plugins/lighthouse/composer/shell.py:990-1086]()

### 2.3 Coverage Hint System

The shell includes an auto-completion system that shows coverage information when typing. It displays a dropdown with details about available coverage sets, helping users compose expressions more easily.

Sources: [plugins/lighthouse/composer/shell.py:97-111](), [plugins/lighthouse/composer/shell.py:689-813]()

## 3. Operation Modes

The Composing Shell supports three distinct operation modes:

| Mode | Prefix | Description | Example |
|------|--------|-------------|---------|
| Composition | none | Creates logical compositions of coverage sets | `A & B` |
| Search | `/` | Filters functions by name in the coverage table | `/DnsParse_` |
| Jump | address/name | Navigates to a function by address or name | `0x804010a` or `sub_1400016F0` |

Sources: [plugins/lighthouse/composer/shell.py:338-387](), [plugins/lighthouse/composer/shell.py:434-534]()

### 3.1 Composition Mode

The default mode of the shell, where users can create logical compositions of coverage sets. The syntax allows for combining coverage sets using logical operators.

```mermaid
flowchart TD
    User["User"] -->|"Types expression"| Shell["ComposingShell"]
    Shell -->|"Parses expression"| Parser["CompositionParser"]
    Parser -->|"Valid AST"| Director["CoverageDirector"]
    Parser -->|"Invalid expression"| Error["Error Highlighting"]
    Director -->|"Creates composition"| NewCoverage["New Coverage Set"]
    User -->|"Enters/Return Key"| Save["Save Composition"]
    Save -->|"User provides name"| Director
```

Sources: [plugins/lighthouse/composer/shell.py:557-684]()

### 3.2 Search Mode

Activated by typing a `/` character, this mode filters the functions displayed in the coverage table based on the substring that follows.

```mermaid
flowchart TD
    User["User"] -->|"Types /search_string"| Shell["ComposingShell"]
    Shell -->|"Detects search prefix"| SearchMode["Search Mode"]
    SearchMode -->|"Filters function table"| TableModel["CoverageTableModel"]
    TableModel -->|"Updates visible functions"| TableView["CoverageTableView"] 
    TableModel -->|"Computes filtered coverage %"| Shell
    Shell -->|"Updates label with %"| Label["Line Label"]
```

Sources: [plugins/lighthouse/composer/shell.py:338-392]()

### 3.3 Jump Mode

Activated by typing a function address or name, this mode navigates to the specified function in the coverage table.

```mermaid
flowchart TD
    User["User"] -->|"Types address/name"| Shell["ComposingShell"]
    Shell -->|"Detects jump target"| JumpMode["Jump Mode"]
    JumpMode -->|"Computes function address"| Address["Function Address"]
    Address -->|"Scrolls to function"| TableView["CoverageTableView"]
    TableView -->|"Selects row"| Function["Function Entry"]
```

Sources: [plugins/lighthouse/composer/shell.py:434-534]()

## 4. Composition Syntax

The Composing Shell supports a simple yet powerful expression grammar for combining coverage data:

### 4.1 Grammar Tokens

| Token Type | Symbols | Description |
|------------|---------|-------------|
| Logical Operators | `\|, &, ^, -` | OR, AND, XOR, SUBTRACT |
| Coverage Symbol | `A-Z, *` | Shorthand for coverage sets |
| Parenthesis | `(...)` | Group expressions |

Sources: [README.md:120-123]()

### 4.2 Example Compositions

1. Shared execution between coverage A and B:
   ```
   A & B
   ```

2. Execution unique to coverage A:
   ```
   A - B
   ```

3. Execution unique to A or B, but not C:
   ```
   (A | B) - C
   ```

Sources: [README.md:125-140]()

### 4.3 Parsing Process

When a user types a composition expression in the shell, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant Shell as ComposingShell
    participant Parser as CompositionParser
    participant Director as CoverageDirector
    
    User->>Shell: Types expression
    Shell->>Parser: Parse text
    
    alt Valid Expression
        Parser->>Shell: Return AST
        Shell->>Director: Cache composition
        
        opt User presses Enter
            Shell->>User: Prompt for name
            User->>Shell: Provides composition name
            Shell->>Director: add_composition()
            Director->>Director: Create new coverage set
        end
    else Invalid Expression
        Parser->>Shell: Return parse error
        Shell->>Shell: Highlight error
    end
```

Sources: [plugins/lighthouse/composer/shell.py:557-684]()

## 5. Hot Shell

The "Hot Shell" is a special mode that evaluates and caches user compositions in real-time, allowing for immediate feedback as expressions are typed.

```mermaid
flowchart TD
    User["User"] -->|"Selects Hot Shell"| Director["CoverageDirector"]
    Director -->|"Sets active coverage"| HotShell["Hot Shell Mode"]
    User -->|"Types expression"| Shell["ComposingShell"]
    Shell -->|"Expression changed"| Parser["Parser"]
    Parser -->|"Valid AST"| Director
    Director -->|"Evaluates expression"| Result["Coverage Result"]
    Result -->|"Updates visualization"| Painter["DatabasePainter"]
```

Sources: [README.md:143-151]()

When using the Hot Shell mode, the Composing Shell will automatically:
1. Parse the expression as you type
2. Cache and evaluate valid expressions
3. Update the coverage visualization in real-time
4. Provide immediate visual feedback on composition effects

This mode allows for exploratory analysis of coverage relationships without needing to save each composition.

## 6. Integration with Other Components

The Composing Shell integrates with several other components of Lighthouse:

### 6.1 Coverage Table Integration

```mermaid
flowchart LR
    Shell["ComposingShell"] -->|"Search query"| TableModel["CoverageTableModel"]
    Shell -->|"Jump command"| TableView["CoverageTableView"]
    Shell -->|"Create composition"| Director["CoverageDirector"]
    Director -->|"New coverage"| TableModel
    TableModel -->|"Coverage metrics"| Shell
```

Sources: [plugins/lighthouse/ui/coverage_table.py:133-134](), [plugins/lighthouse/composer/shell.py:31-33]()

### 6.2 Coverage ComboBox Integration

```mermaid
flowchart TD
    ComboBox["CoverageComboBox"] -->|"List coverage sets"| Shell["ComposingShell"]
    Shell -->|"Creates composition"| Director["CoverageDirector"]
    Director -->|"New coverage"| ComboBox
    ComboBox -->|"Select coverage"| Director
```

Sources: [plugins/lighthouse/ui/coverage_combobox.py:46-47]()

## 7. Implementation Details

The Composing Shell consists of several key classes that work together to provide its functionality:

| Class | Purpose | File Path |
|-------|---------|-----------|
| `ComposingShell` | Main widget that contains shell interface components | [plugins/lighthouse/composer/shell.py]() |
| `ComposingLine` | Customized text input field for entering commands | [plugins/lighthouse/composer/shell.py]() |
| `CompositionParser` | Parses composition expressions into abstract syntax trees | [plugins/lighthouse/composer/parser.py]() |
| `CoverageDirector` | Manages coverage data and handles composition evaluation | [plugins/lighthouse/core/director.py]() |

### 7.1 Syntax Highlighting

The shell implements syntax highlighting to provide visual feedback on the validity of the entered expression:

1. Valid tokens are highlighted in different colors based on their type:
   - Coverage tokens (e.g., "A", "B") in one color
   - Logical operators in another color
   - Parentheses in another color

2. Invalid text is highlighted with a background color to indicate parse errors.

Sources: [plugins/lighthouse/composer/shell.py:600-932]()

### 7.2 Error Handling

When the user enters an invalid expression, the shell:
1. Highlights the invalid portion of the text
2. Shows a tooltip with error information when the cursor is at the error position
3. Prevents the creation of invalid compositions

Sources: [plugins/lighthouse/composer/shell.py:244-276](), [plugins/lighthouse/composer/shell.py:610-637]()

## 8. Usage Examples

### 8.1 Basic Composition Example

To find code executed in both coverage A and B:
1. Type `A & B` in the shell
2. Press Enter
3. Enter a name for the composition when prompted
4. The new composition will be created and selected

### 8.2 Complex Composition Example

To find code that is unique to coverage A or B, but not executed in C:
1. Type `(A | B) - C` in the shell
2. Press Enter
3. Enter a name for the composition when prompted
4. The new composition will be created and selected

### 8.3 Using Hot Shell

To explore different compositions without saving them:
1. Select "Hot Shell" from the coverage combobox
2. Type different expressions in the shell
3. The coverage visualization will update in real-time
4. When you find a useful composition, press Enter to save it

Sources: [README.md:105-152]()

## 9. Best Practices

1. **Use parentheses for complex expressions** - Although the shell evaluates expressions from right to left, using parentheses makes the intent clear and prevents ambiguity.

2. **Leverage Hot Shell for exploration** - Use the Hot Shell mode to experiment with different compositions before saving them.

3. **Name compositions descriptively** - When saving compositions, use names that describe their purpose for easier reference later.

4. **Combine with Coverage XRef** - Use compositions in conjunction with the Coverage XRef feature to better understand how specific blocks are executed across different coverage sets.

Sources: [README.md:140-142]()

---

# Page: Coverage XRef

# Coverage XRef

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lighthouse/ui/coverage_xref.py](plugins/lighthouse/ui/coverage_xref.py)
- [plugins/lighthouse/ui/module_selector.py](plugins/lighthouse/ui/module_selector.py)

</details>



The Coverage XRef (Cross-reference) feature allows users to discover which coverage sets include a specific instruction or basic block. This feature is particularly valuable when analyzing multiple coverage files to identify which specific test cases or execution scenarios have executed particular code paths.

For information about the Coverage Overview and general coverage visualization, see [Coverage Overview Widget](#2.1).

## Purpose and Function

Coverage XRef serves as a navigational tool that helps reverse engineers trace execution paths across multiple coverage runs. When analyzing a specific instruction or basic block, users can quickly determine:

1. Which loaded coverage sets include the selected code
2. Which coverage files on disk contain the selected code (even if not currently loaded)
3. The coverage percentage of each set
4. When each coverage set was created or modified

This feature is especially useful when combined with the Coverage Batch feature, allowing users to quickly find specific relevant coverage sets from a large collection.

Sources: [plugins/lighthouse/ui/coverage_xref.py:15-32](), [README.md:174-179]()

## User Interface

The Coverage XRef dialog appears when a user requests to see coverage cross-references for a specific address. It displays a table with all coverage sets and files that include the selected address.

### Dialog Components

The Coverage XRef dialog consists of a table with four columns:

| Column | Description |
|--------|-------------|
| Sym | Shorthand symbol (A-Z) assigned to the coverage set |
| Cov % | Overall coverage percentage of the set |
| Coverage Name | Name of the coverage set or filename |
| Timestamp | When the coverage data was created/modified |

The table can display two types of entries:
1. **Loaded coverage sets** that include the address (with symbol and coverage percentage)
2. **Coverage files on disk** that contain the address but aren't loaded (marked with "-" in the Sym and Cov % columns)

Sources: [plugins/lighthouse/ui/coverage_xref.py:40-93](), [plugins/lighthouse/ui/coverage_xref.py:95-145]()

## User Interaction Flow

### Coverage XRef Dialog Interaction

```mermaid
sequenceDiagram
    actor "User" as User
    participant "Disassembler" as Disassembler
    participant "LighthouseCore" as Core
    participant "CoverageXref Dialog" as XrefDialog
    participant "CoverageDirector" as Director
    
    User->>Disassembler: Right-click on instruction
    Disassembler->>Core: open_coverage_xref(address)
    Core->>XrefDialog: create(director, address)
    XrefDialog->>Director: get_address_coverage(address)
    Director-->>XrefDialog: List of coverage objects
    XrefDialog->>Director: get_address_file(address)
    Director-->>XrefDialog: List of file paths
    XrefDialog->>XrefDialog: populate_table()
    XrefDialog-->>User: Display dialog
    
    User->>XrefDialog: Double-click entry
    alt Coverage set selected
        XrefDialog-->>Core: selected_coverage = name
    else File selected
        XrefDialog-->>Core: selected_filepath = path
    end
    XrefDialog-->>Core: accept()
    Core->>Director: Switch to coverage or load file
    Director->>Disassembler: Update visualization
```

Sources: [plugins/lighthouse/ui/coverage_xref.py:168-176](), [README.md:174-179]()

## Using Coverage XRef

To access the Coverage XRef feature:

1. In the disassembler view (IDA Pro or Binary Ninja), right-click on a basic block or instruction
2. Select the "Coverage Xref" option from the context menu
3. Review the list of coverage sets that include the selected address
4. Double-click on any entry to:
   - Switch to that coverage set (if it's already loaded)
   - Load the coverage file (if it's not loaded yet)

This feature helps you quickly find which specific test cases or execution scenarios triggered the code you're examining, making it easier to understand program behavior under different conditions.

Sources: [README.md:174-179]()

## System Architecture

The Coverage XRef feature integrates with the rest of the Lighthouse system as shown in the diagram below:

### Coverage XRef in System Context

```mermaid
graph TD
    subgraph "User Interface Components"
        CoverageXref["CoverageXref Dialog"]
        ContextMenu["Disassembler Context Menu"]
    end
    
    subgraph "Core Components"
        LighthouseCore["LighthouseCore"]
        CoverageDirector["CoverageDirector"]
        DatabaseCoverage["DatabaseCoverage Objects"]
    end
    
    subgraph "Data Sources"
        LoadedCoverage["Loaded Coverage Sets"]
        DiskCoverage["Coverage Files on Disk"]
    end
    
    ContextMenu --> LighthouseCore
    LighthouseCore --> CoverageXref
    CoverageXref --> CoverageDirector
    CoverageDirector --> |"get_address_coverage()"| LoadedCoverage
    CoverageDirector --> |"get_address_file()"| DiskCoverage
    CoverageDirector --> DatabaseCoverage
```

Sources: [plugins/lighthouse/ui/coverage_xref.py:24-35](), [plugins/lighthouse/ui/coverage_xref.py:95-101]()

## Implementation Details

### CoverageXref Class Structure

The Coverage XRef feature is implemented by the `CoverageXref` class in `plugins/lighthouse/ui/coverage_xref.py`. This class creates and manages the dialog that shows coverage cross-references.

```mermaid
classDiagram
    class CoverageXref {
        +address: int
        +selected_coverage: str
        +selected_filepath: str
        +__init__(director, address)
        -_ui_init()
        -_ui_init_table()
        -_populate_table()
        -_ui_layout()
        -_ui_cell_double_click(row, column)
    }
```

The key components and methods of this class include:

- `__init__(director, address)`: Initializes the dialog with a reference to the CoverageDirector and the address to cross-reference
- `_ui_init()`: Sets up the dialog UI elements and window properties
- `_ui_init_table()`: Creates and configures the table widget that displays coverage information
- `_populate_table()`: Queries the CoverageDirector for coverage data and populates the table
- `_ui_cell_double_click(row, column)`: Handles double-click events on the table rows

Sources: [plugins/lighthouse/ui/coverage_xref.py:15-176]()

### Data Population Process

When populating the table, the CoverageXref dialog:

1. Retrieves coverage objects that include the address via `get_address_coverage(address)`
2. Retrieves file paths that contain the address via `get_address_file(address)`
3. Deduplicates entries that appear in both lists
4. Populates the table with coverage objects:
   - Symbol: The shorthand symbol (A-Z) from the CoverageDirector
   - Coverage %: The instruction coverage percentage
   - Name: The coverage set name (with file path as tooltip)
   - Timestamp: The coverage set timestamp
5. Populates the table with file paths:
   - Symbol: "-"
   - Coverage %: "-"
   - Name: The file basename (with full path as tooltip)
   - Timestamp: The file modification time

Sources: [plugins/lighthouse/ui/coverage_xref.py:95-145]()

## Related Features

The Coverage XRef feature works best when used alongside other Lighthouse features:

- **Coverage Batch**: Allows loading and aggregating thousands of coverage files, which can then be explored using XRef
- **Coverage Painting**: After switching to a coverage set via XRef, the visualization in the disassembler is updated
- **Coverage Shell**: Create custom compositions based on insights gained from XRef analysis

For more information on these related features, see:
- [Coverage Overview Widget](#2.1)
- [Coverage Table](#2.2)
- [Composing Shell](#2.3)

Sources: [README.md:174-179]()

---

# Page: UI Utilities

# UI Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/reload_IDA_71_ida.bat](dev_scripts/reload_IDA_71_ida.bat)
- [plugins/lighthouse/ui/coverage_overview.py](plugins/lighthouse/ui/coverage_overview.py)
- [plugins/lighthouse/util/qt/util.py](plugins/lighthouse/util/qt/util.py)
- [plugins/lighthouse/util/qt/waitbox.py](plugins/lighthouse/util/qt/waitbox.py)

</details>



This document covers the Qt-based utility functions and classes that provide essential support for Lighthouse's user interface components. These utilities handle tasks like thread management, UI scaling, event handling, and dialogs, forming the foundation that enables the main UI components (such as the [Coverage Overview Widget](#2.1) or [Coverage Table](#2.2)) to function properly.

## Overview of UI Utilities

The Lighthouse UI Utilities provide a collection of reusable functions and classes that handle common UI operations that would otherwise require repetitive boilerplate code throughout the plugin. They address several key challenges:

1. Thread safety in Qt operations
2. DPI scaling for consistent UI across different displays
3. Common UI operations like colorizing text and clipboard management
4. Non-blocking dialogs and wait indicators
5. Qt event handling

```mermaid
graph TD
    subgraph "UI Utilities"
        QtUtil["Qt Utilities"]
        AsyncUtil["Async Utilities"]
        WaitBox["WaitBox Dialog"]
    end
    
    subgraph "Qt Utilities"
        FontUtil["Font Utilities"]
        VisualUtil["Visual Utilities"]
        DPIUtil["DPI Scaling"]
        EventUtil["Event Handling"]
        DialogUtil["Dialog Utilities"]
    end
    
    subgraph "Async Utilities"
        ThreadSafe["Thread-Safe Execution"]
        NonBlocking["Non-Blocking Operations"]
        QMainthread["QMainthread"]
    end
    
    QtUtil --> FontUtil
    QtUtil --> VisualUtil
    QtUtil --> DPIUtil
    QtUtil --> EventUtil
    QtUtil --> DialogUtil
    
    AsyncUtil --> ThreadSafe
    AsyncUtil --> NonBlocking
    AsyncUtil --> QMainthread
```

Sources: [plugins/lighthouse/util/qt/util.py:1-369]()

## Qt Visual and Font Utilities

The Qt utilities provide helper functions for common UI operations, including font management, color manipulation, and DPI scaling.

### Font Utilities

```mermaid
classDiagram
    class "MonospaceFont()" {
        +Creates monospace QFont
        +Uses Courier New
        +Sets monospace style hint
    }
```

The `MonospaceFont()` function creates a standard monospace font using "Courier New" with appropriate styling hints, which is used throughout the UI for code and text that needs fixed width alignment.

Sources: [plugins/lighthouse/util/qt/util.py:17-23]()

### Visual Utilities

```mermaid
classDiagram
    class "color_text()" {
        +text: The text to color
        +color: QColor to apply
        +Returns HTML formatted text
    }
    
    class "compute_color_on_gradient()" {
        +percent: Position on gradient (0-1)
        +color1: Start color
        +color2: End color
        +Returns intermediate QColor
    }
    
    class "get_qt_icon()" {
        +name: Icon identifier
        +Returns standard QIcon
    }
```

Visual utilities provide functions for:

- `color_text()`: Converting text to HTML with applied color
- `compute_color_on_gradient()`: Computing a color at a specific point between two colors
- `get_qt_icon()`: Retrieving standard Qt icons by name

These functions are used throughout the UI to create visual indicators and consistent styling.

Sources: [plugins/lighthouse/util/qt/util.py:29-55](), [plugins/lighthouse/util/qt/util.py:74-87]()

### DPI Scaling Utilities

```mermaid
flowchart TD
    A["get_dpi_scale()"] --> B["Calculate DPI scale factor"]
    B --> C["Return scaling value"]
    
    D["normalize_to_dpi()"] --> E["Platform-specific adjustment"]
    E --> F["Return adjusted font size"]
```

DPI scaling utilities are crucial for ensuring the UI looks consistent across different display resolutions:

- `get_dpi_scale()`: Returns a scaling factor based on system DPI
- `normalize_to_dpi()`: Adjusts a font size based on the system DPI with platform-specific handling

These functions are used throughout the UI to ensure that UI elements are sized appropriately for the user's display. For example, the Coverage Overview widget uses `get_dpi_scale()` to set appropriate spacing in its layout.

Sources: [plugins/lighthouse/util/qt/util.py:57-72](), [plugins/lighthouse/util/qt/util.py:102-108](), [plugins/lighthouse/ui/coverage_overview.py:197-197]()

### Event Handling Utilities

```mermaid
classDiagram
    class "move_mouse_event()" {
        +mouse_event: Original event
        +position: New position
        +Returns repositioned QMouseEvent
    }
    
    class "remap_key_event()" {
        +event: Original key event
        +new_key: Key to change to
        +Returns modified QKeyEvent
    }
    
    class "EventProxy" {
        +eventFilter()
        +Handles widget lifecycle events
    }
```

Event handling utilities help manipulate and process Qt events:

- `move_mouse_event()`: Creates a new mouse event at a different position
- `remap_key_event()`: Changes the key in a key event
- `EventProxy`: A special class that can be attached to widgets to handle their lifecycle events

The `EventProxy` class is particularly important as it's used in the Coverage Overview to manage widget creation and destruction events, ensuring proper cleanup when widgets are closed.

Sources: [plugins/lighthouse/util/qt/util.py:89-100](), [plugins/lighthouse/util/qt/util.py:179-190](), [plugins/lighthouse/ui/coverage_overview.py:250-364]()

### Dialog Utilities

```mermaid
classDiagram
    class "prompt_string()" {
        +label: Dialog label
        +title: Dialog title
        +default: Default text
        +Returns user input
    }
```

Dialog utilities provide helper functions for common dialog operations:

- `prompt_string()`: Displays a non-blocking dialog to get string input from the user

This function is particularly useful as it provides a non-blocking alternative to built-in input dialogs, ensuring the UI remains responsive.

Sources: [plugins/lighthouse/util/qt/util.py:110-132]()

## Thread Management Utilities

One of the most important aspects of the UI utilities is thread management. Lighthouse needs to perform operations that could block the UI, and these utilities ensure the UI remains responsive.

```mermaid
classDiagram
    class "QMainthread" {
        +execute(): Run function on mainthread
        +execute_fast(): Run without waiting
        -_lock: Threading lock
        -_fast_refs: Function references
        -_result_queue: Result queue
        -_execute_with_result(): Internal handler
        -_execute_fast(): Internal handler
    }
    
    class "await_future()" {
        +future: Future to wait for
        +Returns future result
        +Non-blocking wait
    }
    
    class "await_lock()" {
        +lock: Lock to acquire
        +Non-blocking lock acquisition
    }
```

Thread management utilities include:

- `QMainthread`: A class that safely executes code on the main thread from any other thread
- `await_future()`: Waits for a future result without blocking the UI
- `await_lock()`: Waits for a lock without blocking the UI
- `flush_qt_events()`: Processes pending Qt events to keep the UI responsive

The `QMainthread` class is particularly important and is instantiated as a global `qt_mainthread` object that can be used throughout the codebase to safely execute code on the main thread.

Sources: [plugins/lighthouse/util/qt/util.py:206-367](), [plugins/lighthouse/util/qt/util.py:43-48]()

## WaitBox Dialog

The WaitBox is a special dialog that displays a "Please wait" message to the user, with optional abort functionality.

```mermaid
classDiagram
    class "WaitBox" {
        +__init__(text, title, abort)
        +set_text(text): Update displayed text
        +show(modal): Display the dialog
        -_ui_init(): Initialize UI
        -_ui_layout(): Layout UI elements
        -_text: Dialog text
        -_title: Dialog title
        -_abort: Optional abort function
    }
```

Key features of the WaitBox include:

1. Customizable title and message
2. Optional abort button with custom callback
3. Dynamic text updates
4. DPI-aware sizing and layout

The WaitBox is designed to be simple to use while providing essential functionality for long-running operations:

```python
# Example usage
wait_box = WaitBox("Loading coverage data...", "Please wait", abort_function)
wait_box.show()
# ... perform operation ...
wait_box.set_text("Processing results...")
# ... continue operation ...
wait_box.close()
```

Sources: [plugins/lighthouse/util/qt/waitbox.py:11-103]()

## Integration with UI Components

The UI utilities are used throughout Lighthouse's interface components. Here's how they integrate with other UI systems:

```mermaid
graph TD
    subgraph "UI Components"
        Overview["Coverage Overview"]
        Table["Coverage Table"]
        Shell["Composing Shell"]
        Xref["Coverage Xref"]
        ComboBox["Coverage ComboBox"]
    end
    
    subgraph "UI Utilities"
        QtUtil["Qt Utilities"]
        AsyncUtil["Async Utilities"]
        WaitBox["WaitBox Dialog"]
    end
    
    Overview --> QtUtil
    Overview --> AsyncUtil
    Table --> QtUtil
    Shell --> QtUtil
    Xref --> QtUtil
    ComboBox --> QtUtil
    
    Overview --- EventProxy
    Overview --> WaitBox
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:1-364]()

### Usage Examples

Here are some examples of how UI utilities are used in Lighthouse:

1. **DPI Scaling in Layouts**:
   The Coverage Overview uses `get_dpi_scale()` to set appropriate spacing in its layout:
   ```python
   layout.setSpacing(int(get_dpi_scale()*5))
   ```

2. **Event Handling**:
   The Coverage Overview uses `EventProxy` to handle widget lifecycle events:
   ```python
   self._events = EventProxy(self)
   self.widget.installEventFilter(self._events)
   ```

3. **Icon Retrieval**:
   The settings button uses `get_qt_icon()` to get a standard Qt icon:
   ```python
   self._settings_button.setIcon(get_qt_icon("SP_DialogResetButton"))
   ```

Sources: [plugins/lighthouse/ui/coverage_overview.py:197-197](), [plugins/lighthouse/ui/coverage_overview.py:34-35](), [plugins/lighthouse/ui/coverage_overview.py:177-177]()

## Clipboard and System Integration

The UI Utilities also provide functions for integrating with system features like the clipboard:

```mermaid
classDiagram
    class "copy_to_clipboard()" {
        +data: String to copy
        +Copies to system clipboard
    }
    
    class "flush_qt_events()" {
        +Processes pending Qt events
        +Keeps UI responsive
    }
```

These utilities help integrate Lighthouse with system features and ensure the UI remains responsive during operations.

Sources: [plugins/lighthouse/util/qt/util.py:35-41](), [plugins/lighthouse/util/qt/util.py:43-48]()

## Summary

The UI Utilities in Lighthouse provide the essential foundation that enables the plugin's user interface to function smoothly. They address key challenges in UI development including thread safety, scaling, event handling, and common operations. By encapsulating these functions in reusable utilities, the rest of the codebase can focus on higher-level functionality while maintaining a consistent and responsive user experience.

The utilities are categorized into:

1. **Qt Visual and Font Utilities** - For consistent appearance and styling
2. **Thread Management Utilities** - For responsive UI during long operations
3. **WaitBox Dialog** - For user feedback during processing
4. **Event Handling** - For lifecycle management of UI components
5. **System Integration** - For clipboard and other system features

These utilities work together to provide a foundation for the higher-level UI components covered in other sections of this documentation.

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/coverage.py](plugins/lighthouse/coverage.py)
- [plugins/lighthouse/director.py](plugins/lighthouse/director.py)
- [plugins/lighthouse/exceptions.py](plugins/lighthouse/exceptions.py)
- [plugins/lighthouse/metadata.py](plugins/lighthouse/metadata.py)
- [plugins/lighthouse/painting/painter.py](plugins/lighthouse/painting/painter.py)

</details>



The Core Engine is the central component of Lighthouse that manages code coverage data, maps it to the disassembler's database, and enables operations like coverage composition and visualization. It provides the foundation that enables Lighthouse to function as a code coverage explorer for both IDA Pro and Binary Ninja.

For information about how the core engine integrates with specific disassemblers, see [Disassembler Integration](#4). For details on collecting coverage data, see [Coverage Collection](#5).

## Architecture Overview

The Core Engine consists of four primary components that work together to provide Lighthouse's functionality:

1. **CoverageDirector** - The "brain" of Lighthouse that manages all loaded coverage data
2. **DatabaseMetadata** - A cache of the disassembler's database structure
3. **DatabaseCoverage** - Maps raw coverage data onto the database structure
4. **DatabasePainter** - Visualizes coverage in the disassembler views

### Core Engine Component Diagram

```mermaid
flowchart TB
    subgraph "Core Engine"
        Director["CoverageDirector"]
        Metadata["DatabaseMetadata"]
        Coverage["DatabaseCoverage"]
        Painter["DatabasePainter"]
        
        Director -- "maintains" --> Metadata
        Director -- "creates/manages" --> Coverage
        Director -- "signals changes" --> Painter
        Coverage -- "maps using" --> Metadata
        Painter -- "visualizes" --> Coverage
    end
    
    subgraph "External Components"
        CoverageFile["Coverage Files"]
        Disassembler["Disassembler API"]
        UI["UI Components"]
    end
    
    CoverageFile -- "loaded by" --> Director
    Disassembler -- "provides database info" --> Metadata
    Painter -- "paints using" --> Disassembler
    Director -- "notifies" --> UI
```

Sources: [plugins/lighthouse/director.py:42-235](), [plugins/lighthouse/metadata.py:63-150](), [plugins/lighthouse/coverage.py:39-109](), [plugins/lighthouse/painting/painter.py:12-116]()

## Coverage Director

The CoverageDirector is the central manager of all coverage-related functionality in Lighthouse. It loads coverage files, creates mappings between coverage data and the database structure, and provides interfaces for other components to access and manipulate coverage data.

### Key Responsibilities

- Loading and parsing coverage files
- Mapping coverage data to database structures
- Managing multiple coverage sets and their composition
- Maintaining an aggregate view of all coverage
- Providing callback mechanisms for notifying UI components of changes

### Coverage Management Flow

```mermaid
sequenceDiagram
    participant User
    participant Director as CoverageDirector
    participant Reader as CoverageReader
    participant Metadata as DatabaseMetadata
    participant Coverage as DatabaseCoverage
    
    User->>Director: Load coverage file
    Director->>Reader: Parse file
    Reader-->>Director: Return raw coverage data
    Director->>Director: Extract module coverage
    Director->>Coverage: Create new coverage mapping
    Coverage->>Metadata: Map coverage using metadata
    Coverage-->>Director: Return mapped coverage
    Director->>Director: Update aggregate coverage
    Director-->>User: Notify UI components
```

Sources: [plugins/lighthouse/director.py:434-517](), [plugins/lighthouse/director.py:521-620]()

### Coverage Director Data Model

The CoverageDirector maintains several important data structures:

```mermaid
classDiagram
    class CoverageDirector {
        +metadata: DatabaseMetadata
        +coverage_name: String
        +_database_coverage: OrderedDict
        +_special_coverage: OrderedDict
        +owners: Dict~address, Set~filepath~~
        +_alias2name: Dict
        +_name2alias: Dict
        +load_coverage_files()
        +select_coverage()
        +create_coverage()
        +delete_coverage()
        +add_composition()
    }
    
    class DatabaseCoverage {
        +name: String
        +filepath: String
        +nodes: Dict~address, NodeCoverage~
        +functions: Dict~address, FunctionCoverage~
        +data: Dict~address, count~
        +coverage: Set~address~
    }
    
    CoverageDirector "1" --> "many" DatabaseCoverage: manages
```

Sources: [plugins/lighthouse/director.py:53-170](), [plugins/lighthouse/coverage.py:39-83]()

### Coverage Composition

One of the most powerful features of Lighthouse is the ability to compose coverage sets using logical operations (AND, OR, SUB, XOR). This allows researchers to explore relationships between different coverage sets, such as finding code executed in one test but not another.

The CoverageDirector processes coverage composition requests asynchronously:

```mermaid
flowchart TD
    A["User Input (A|B)&C"] --> Parser["CompositionParser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Queue["AST Queue"]
    Queue --> Worker["Composition Worker Thread"]
    Worker --> Evaluate["Evaluate Expression"]
    Evaluate --> Result["New Coverage Set"]
    Result --> Notify["Notify UI Components"]
```

Sources: [plugins/lighthouse/director.py:184-192](), [plugins/lighthouse/director.py:753-848]()

## Database Metadata

The DatabaseMetadata component creates and maintains a cache of the disassembler's database structure. This cached representation allows Lighthouse to operate independently of the disassembler API for most operations, which significantly improves performance, especially for coverage mapping and composition.

### Metadata Structure

```mermaid
classDiagram
    class DatabaseMetadata {
        +filename: String
        +imagebase: Address
        +nodes: Dict~address, NodeMetadata~
        +functions: Dict~address, FunctionMetadata~
        +instructions: Set~address~
        +refresh()
        +refresh_async()
        +get_node()
        +get_function()
        +get_functions_containing()
    }
    
    class FunctionMetadata {
        +address: Address
        +name: String
        +nodes: Dict~address, NodeMetadata~
        +edges: Dict~source, List~destination~~
        +size: Integer
        +node_count: Integer
        +instruction_count: Integer
        +cyclomatic_complexity: Integer
    }
    
    class NodeMetadata {
        +address: Address
        +size: Integer
        +instructions: Dict~address, size~
        +instruction_count: Integer
        +edge_out: Address
    }
    
    DatabaseMetadata "1" --> "many" FunctionMetadata: contains
    FunctionMetadata "1" --> "many" NodeMetadata: contains
```

Sources: [plugins/lighthouse/metadata.py:63-150](), [plugins/lighthouse/metadata.py:788-1031](), [plugins/lighthouse/metadata.py:1038-1099]()

### Metadata Collection Process

Collecting metadata is an upfront cost that occurs when Lighthouse is first loaded or when refreshed by the user. This process can be time-consuming for large databases, so it's performed asynchronously:

```mermaid
sequenceDiagram
    participant UI
    participant Metadata as DatabaseMetadata
    participant Disassembler
    
    UI->>Metadata: refresh_async()
    Metadata->>Metadata: Start worker thread
    activate Metadata
    Metadata->>Disassembler: Get function addresses
    Disassembler-->>Metadata: Return function addresses
    loop For each function
        Metadata->>Disassembler: Get function data
        Disassembler-->>Metadata: Return function data
        Metadata->>Metadata: Create FunctionMetadata
        loop For each node in function
            Metadata->>Disassembler: Get node data
            Disassembler-->>Metadata: Return node data
            Metadata->>Metadata: Create NodeMetadata
        end
    end
    Metadata->>Metadata: Cache all instructions
    Metadata->>Metadata: Build lookup indexes
    deactivate Metadata
    Metadata-->>UI: Metadata collection complete
```

Sources: [plugins/lighthouse/metadata.py:313-374](), [plugins/lighthouse/metadata.py:461-597]()

## Coverage Mapping

The DatabaseCoverage component is responsible for mapping raw coverage data (collected by external tools) onto the database structure represented by the metadata cache. This mapping enables Lighthouse to show function-level and basic block-level coverage information.

### Coverage Hierarchy

```mermaid
classDiagram
    class DatabaseCoverage {
        +name: String
        +filepath: String
        +_hitmap: Counter~address, count~
        +unmapped_addresses: Set~address~
        +nodes: Dict~address, NodeCoverage~
        +functions: Dict~address, FunctionCoverage~
        +instruction_percent: Float
        +update_metadata()
        +refresh()
        +add_data()
        +subtract_data()
    }
    
    class FunctionCoverage {
        +address: Address
        +nodes: Dict~address, NodeCoverage~
        +instruction_percent: Float
        +node_percent: Float
        +coverage_color: Color
        +hits: Integer
        +nodes_executed: Integer
        +instructions_executed: Integer
    }
    
    class NodeCoverage {
        +address: Address
        +executed_instructions: Dict~address, count~
        +instructions_executed: Integer
        +hits: Integer
        +executions: Float
    }
    
    DatabaseCoverage "1" --> "many" FunctionCoverage: contains
    FunctionCoverage "1" --> "many" NodeCoverage: contains
```

Sources: [plugins/lighthouse/coverage.py:39-173](), [plugins/lighthouse/coverage.py:720-805](), [plugins/lighthouse/coverage.py:811-848]()

### Coverage Mapping Process

The mapping process takes raw coverage data (addresses that were executed) and maps it to the database structure (functions and basic blocks):

```mermaid
flowchart TD
    A["Raw Coverage Data\n(Address Hit Counts)"] --> B["Map to Nodes (Basic Blocks)"]
    B --> C["Map Nodes to Functions"]
    C --> D["Calculate Coverage Statistics"]
    D --> E["Ready for Visualization"]
    
    subgraph "NodeCoverage"
        B1["Find Node for Address"] --> B2["Create/Update NodeCoverage"]
        B2 --> B3["Track Executed Instructions"]
    end
    
    subgraph "FunctionCoverage"
        C1["Find Functions for Node"] --> C2["Create/Update FunctionCoverage"]
        C2 --> C3["Link Node to Function"]
    end
    
    B --> B1
    C --> C1
```

Sources: [plugins/lighthouse/coverage.py:525-697]()

## Painting System

The DatabasePainter component is responsible for visualizing coverage data in the disassembler views. It uses an asynchronous painting mechanism to avoid freezing the UI during painting operations.

### Painting Architecture

```mermaid
classDiagram
    class DatabasePainter {
        <<abstract>>
        +palette: ColorPalette
        +director: CoverageDirector
        +_painted_nodes: Set~address~
        +_painted_instructions: Set~address~
        +start()
        +repaint()
        +force_repaint()
        +force_clear()
        +_paint_database()
        +_clear_database()
    }
    
    class IDAPainter {
        +_paint_instructions()
        +_clear_instructions()
        +_paint_nodes()
        +_clear_nodes()
        +_refresh_ui()
    }
    
    class BinjaPainter {
        +_paint_instructions()
        +_clear_instructions()
        +_paint_nodes()
        +_clear_nodes()
        +_refresh_ui()
    }
    
    DatabasePainter <|-- IDAPainter
    DatabasePainter <|-- BinjaPainter
```

Sources: [plugins/lighthouse/painting/painter.py:12-210]()

### Asynchronous Painting Process

The painting process is designed to be interruptible and asynchronous to maintain UI responsiveness:

```mermaid
sequenceDiagram
    participant UI
    participant Director as CoverageDirector
    participant Painter as DatabasePainter
    participant Worker as PaintingWorker
    participant Disassembler
    
    UI->>Director: Select coverage
    Director->>Director: Switch active coverage
    Director->>Painter: Notify coverage switched
    Painter->>Worker: Queue repaint message
    activate Worker
    Worker->>Worker: Priority paint visible areas
    Worker->>Disassembler: Paint instructions
    Worker->>Disassembler: Paint nodes
    Worker->>Disassembler: Refresh UI
    deactivate Worker
    Disassembler->>UI: Update display
```

Sources: [plugins/lighthouse/painting/painter.py:561-611](), [plugins/lighthouse/painting/painter.py:268-348]()

## Error Handling

The Core Engine includes a robust error handling system to deal with issues that may arise during coverage loading and mapping:

```mermaid
classDiagram
    class LighthouseError {
        <<Exception>>
    }
    
    class CoverageException {
        +name: String
        +description: String
        +filepath: String
        +verbose: String
    }
    
    class CoverageParsingError {
        +tracebacks: List
    }
    
    class CoverageMissingError
    
    class CoverageMappingAbsent {
        +coverage: DatabaseCoverage
    }
    
    class CoverageMappingSuspicious {
        +coverage: DatabaseCoverage
    }
    
    LighthouseError <|-- CoverageException
    CoverageException <|-- CoverageParsingError
    CoverageException <|-- CoverageMissingError
    CoverageException <|-- CoverageMappingAbsent
    CoverageException <|-- CoverageMappingSuspicious
```

Sources: [plugins/lighthouse/exceptions.py:9-109]()

## Summary

The Core Engine of Lighthouse is designed to efficiently manage, map, and visualize code coverage data. Its modular architecture allows for extensibility and integration with multiple disassemblers, while the asynchronous design ensures a responsive user interface even when working with large databases or complex coverage operations.

The four main components (CoverageDirector, DatabaseMetadata, DatabaseCoverage, and DatabasePainter) work together to provide a seamless experience for exploring and analyzing code coverage, enabling reverse engineers and security researchers to better understand program execution flow and identify areas of interest in their targets.

Sources: [plugins/lighthouse/director.py](), [plugins/lighthouse/metadata.py](), [plugins/lighthouse/coverage.py](), [plugins/lighthouse/painting/painter.py]()

---

# Page: Coverage Director

# Coverage Director

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/director.py](plugins/lighthouse/director.py)
- [plugins/lighthouse/exceptions.py](plugins/lighthouse/exceptions.py)

</details>



The Coverage Director is the central "brain" of Lighthouse, responsible for managing all aspects of code coverage data. It serves as the primary data source for the rest of the Lighthouse plugin, maintaining loaded coverage files, creating compositions between coverage sets, and tracking which code blocks are covered by which coverage files.

For information about how coverage is mapped to database elements, see [Coverage Mapping](#3.3). For information about how coverage is visually displayed, see [Painting System](#3.4).

## 1. Overview

The Coverage Director centralizes loaded coverage data and provides operations to manipulate and analyze it. Its responsibilities include:

- Loading and managing coverage data from files
- Creating compositions through set operations (union, intersection, difference)
- Maintaining aliases for coverage sets, including shorthand A-Z symbols
- Tracking which coverage sets contain specific code blocks
- Computing and caching coverage compositions asynchronously
- Notifying other components when coverage data changes

```mermaid
graph TD
    subgraph "Coverage Director System"
        CovDir["CoverageDirector"]
        Reader["CoverageReader"]
        Composers["Composition System"]
        Data["Coverage Data Store"]
        Cache["Composition Cache"]
        Notifier["Event Notifications"]
    end

    subgraph "Input Sources"
        CovFiles["Coverage Files"]
        CompExpr["Composition Expressions"]
    end

    subgraph "Consumers"
        Painter["DatabasePainter"]
        Overview["Coverage Overview"]
        CompositionShell["Composing Shell"]
        ComboBox["Coverage ComboBox"]
    end

    CovFiles --> Reader
    Reader --> CovDir
    CompExpr --> Composers
    Composers --> CovDir
    
    CovDir --> Data
    CovDir --> Cache
    CovDir --> Notifier
    
    Notifier --> |"coverage_switched"| Painter
    Notifier --> |"coverage_created"| Overview
    Notifier --> |"coverage_modified"| Overview
    Notifier --> |"coverage_deleted"| ComboBox
    
    Data --> Painter
    Data --> Overview
    Data --> CompositionShell
```

Sources: [plugins/lighthouse/director.py:42-102](), [plugins/lighthouse/director.py:207-215]()

## 2. Core Components

The Coverage Director manages several key data structures to maintain the state of coverage information:

### 2.1 Coverage Data Storage

The director maintains multiple collections of coverage data:

- **User Coverage**: Loaded from files or created through compositions, stored in `_database_coverage`
- **Special Coverage**: System-managed coverage sets like:
  - **Hot Shell**: Real-time evaluation of composition expressions
  - **New Composition**: Empty coverage set for new compositions
  - **Aggregate**: Union of all loaded coverage sets

```mermaid
graph LR
    subgraph "Coverage Director"
        subgraph "User Coverage"
            UC1["Coverage A"]
            UC2["Coverage B"]
            UC3["Coverage C..."]
        end
        
        subgraph "Special Coverage"
            SC1["Hot Shell"]
            SC2["New Composition"]
            SC3["Aggregate"]
        end
        
        ActiveCov["Active Coverage"]
    end
    
    UC1 -.-> |"can be selected as"| ActiveCov
    UC2 -.-> |"can be selected as"| ActiveCov
    SC1 -.-> |"can be selected as"| ActiveCov
    SC2 -.-> |"can be selected as"| ActiveCov
    SC3 -.-> |"can be selected as"| ActiveCov
```

Sources: [plugins/lighthouse/director.py:62-104](), [plugins/lighthouse/director.py:249-282]()

### 2.2 Alias System

The director maintains alias mappings for coverage sets to provide convenient references, particularly:

- **Shorthand Aliases**: Single-letter (A-Z) aliases automatically assigned to loaded coverage
- **Custom Aliases**: User-defined aliases for coverage sets
- **Special Aliases**: Reserved aliases like '*' for the aggregate coverage

```mermaid
graph TB
    subgraph "Alias System"
        A2N["alias2name Map"]
        N2A["name2alias Map"]
        Shorthand["Shorthand Pool A-Z"]
    end
    
    subgraph "Example Mappings"
        A["'A'"] --> |"points to"| CovA["'coverage_file1.log'"]
        B["'B'"] --> |"points to"| CovB["'coverage_file2.log'"]
        Star["'*'"] --> |"points to"| Agg["'Aggregate'"]
        Custom["'my_alias'"] --> |"points to"| CovC["'coverage_file3.log'"]
        
        CovA --> |"has aliases"| AliasesA["{'A', 'other_alias'}"]
        CovB --> |"has aliases"| AliasesB["{'B'}"]
    end
```

Sources: [plugins/lighthouse/director.py:107-163](), [plugins/lighthouse/director.py:977-1087]()

### 2.3 Owner Tracking

The director maintains a reverse mapping of what coverage sets "own" (cover) each code block, enabling:

- Determining which coverage files hit a specific code block
- Generating cross-references for coverage data
- Supporting "blame" operations to identify coverage sources

```mermaid
graph LR
    subgraph "Owners Map"
        Node1["Block Address 0x1000"] --> |"covered by"| Files1["{'file1.log', 'file3.log'}"]
        Node2["Block Address 0x2000"] --> |"covered by"| Files2["{'file2.log'}"]
        Node3["Block Address 0x3000"] --> |"covered by"| Files3["{'file1.log', 'file2.log', 'file3.log'}"]
    end
```

Sources: [plugins/lighthouse/director.py:77-85](), [plugins/lighthouse/director.py:754-773]()

## 3. Coverage Loading Process

The Coverage Director provides methods to load coverage files and extract coverage data:

### 3.1 Single and Batch Loading

The director supports loading individual files or batches of files, with the key steps:

1. Parse the coverage file using `CoverageReader`
2. Extract coverage data (addresses) from the file
3. Create a `DatabaseCoverage` object to map the data to the database
4. Assign an alias to the new coverage
5. Update the aggregate coverage
6. Notify subscribers about the new coverage

```mermaid
sequenceDiagram
    participant User
    participant Director as CoverageDirector
    participant Reader as CoverageReader
    participant Metadata as DatabaseMetadata
    participant Coverage as DatabaseCoverage
    
    User->>Director: load_coverage_files(filepaths)
    Director->>Director: suspend_aggregation()
    
    loop For each file
        Director->>Reader: open(filepath)
        Reader-->>Director: coverage_file
        Director->>Director: _extract_coverage_data(coverage_file)
        Director->>Director: _suggest_coverage_name(filepath)
        Director->>Coverage: create(name, addresses, filepath)
        Coverage->>Metadata: update_metadata()
        Coverage-->>Director: coverage object
        Director->>Director: Update owners map
    end
    
    Director->>Director: resume_aggregation()
    Director->>Director: _notify_coverage_created()
    Director-->>User: (created_coverage, errors)
```

Sources: [plugins/lighthouse/director.py:374-619](), [plugins/lighthouse/director.py:435-519]()

### 3.2 Module Name Resolution

The director includes sophisticated logic to match coverage data to the correct module:

1. First attempts exact module name matching
2. Falls back to fuzzy matching with cleaned names
3. Offers a UI dialog for user selection when automatic matching fails
4. Supports saving module name aliases for future loads

```mermaid
flowchart TD
    Start["Extract Coverage Data"] --> Exact["Try Exact Module Name Match"]
    Exact --> ExactCheck{Match found?}
    ExactCheck -->|Yes| Extract["Extract Coverage Data"]
    ExactCheck -->|No| Fuzzy["Try Fuzzy Matching"]
    Fuzzy --> FuzzyCheck{Match found?}
    FuzzyCheck -->|Yes| Extract
    FuzzyCheck -->|No| UI["Show Module Selection Dialog"]
    UI --> UICheck{User selected?}
    UICheck -->|Yes| Remember{"Remember alias?"}
    Remember -->|Yes| SaveAlias["Save to whitelist"]
    Remember -->|No| Extract
    SaveAlias --> Extract
    UICheck -->|No| Empty["Return Empty Data"]
    Extract --> End["Return Coverage Addresses"]
    Empty --> End
```

Sources: [plugins/lighthouse/director.py:521-619](), [plugins/lighthouse/director.py:662-748]()

## 4. Composition System

The Coverage Director includes a sophisticated system for composing coverage sets through logical operations:

### 4.1 Composition Evaluation

Compositions are created through expressions using coverage set aliases and operators:
- Set operations: Union (`|`), Intersection (`&`), Difference (`-`), Symmetric Difference (`^`)
- Shorthand aliases make compositions more concise: `(A | B) - C`

The evaluation process:
1. Parse the expression into an Abstract Syntax Tree (AST)
2. Recursively evaluate the AST nodes
3. Apply set operations to create new coverage sets
4. Cache intermediate results for efficiency

```mermaid
graph TD
    subgraph "Composition Evaluation"
        Input["Expression: (A | B) - C"]
        Parser["AST Parser"]
        AST["AST Root"]
        Eval["Recursive Evaluation"]
        Result["New Coverage Set"]
        
        Input --> Parser
        Parser --> AST
        AST --> Eval
        Eval --> Result
    end
    
    subgraph "Example AST"
        Root["Op: Subtract (-)"]
        Union["Op: Union (|)"]
        CovA["Coverage 'A'"]
        CovB["Coverage 'B'"]
        CovC["Coverage 'C'"]
        
        Root --> Union
        Root --> CovC
        Union --> CovA
        Union --> CovB
    end
    
    AST --> Root
```

Sources: [plugins/lighthouse/director.py:1088-1166](), [plugins/lighthouse/director.py:1167-1203](), [plugins/lighthouse/director.py:1204-1335]()

### 4.2 Asynchronous Composition

The director uses a background thread for composition evaluation to keep the UI responsive:

1. Composition expressions are added to a queue
2. A worker thread evaluates expressions asynchronously
3. Results are cached in the composition cache (LRU)
4. The "Hot Shell" is updated with the most recent evaluation

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant Director as "CoverageDirector"
    participant Queue as "AST Queue"
    participant Worker as "Composition Worker"
    participant Cache as "Composition Cache"
    
    UI->>Director: cache_composition(ast)
    Director->>Queue: put(ast)
    Note over Queue: Queues AST for evaluation
    
    Worker->>Queue: get()
    Queue-->>Worker: ast
    Worker->>Worker: _evaluate_composition(ast)
    
    Worker->>Cache: Check for cached result
    Cache-->>Worker: Hit or miss
    
    alt Cache Miss
        Worker->>Worker: Compute composition
        Worker->>Cache: Store result
    end
    
    Worker->>Director: Update Hot Shell
    
    alt Hot Shell is active
        Director->>UI: _notify_coverage_modified()
    end
```

Sources: [plugins/lighthouse/director.py:172-191](), [plugins/lighthouse/director.py:1092-1166](), [plugins/lighthouse/director.py:1129-1336]()

### 4.3 Composition Cache

To improve performance, the director maintains an LRU cache of previous composition results:

- Cache entries are indexed by a hash derived from the operation and operands
- Most recently used compositions are kept in the cache
- Oldest entries are evicted when the cache reaches capacity

```mermaid
classDiagram
    class CompositionCache {
        -OrderedDict _cache
        -int _capacity
        +__getitem__(key)
        +__setitem__(key, value)
    }
```

Sources: [plugins/lighthouse/director.py:1425-1469]()

## 5. Event Notification System

The Coverage Director implements an observer pattern to notify UI components and other subsystems about coverage changes:

### 5.1 Notification Types

- **coverage_switched**: When the active coverage changes
- **coverage_modified**: When coverage data is updated
- **coverage_created**: When new coverage is added
- **coverage_deleted**: When coverage is removed
- **refreshed**: When a full refresh is performed

```mermaid
graph LR
    Director["CoverageDirector"]
    
    subgraph "Event Sources"
        Switch["select_coverage()"]
        Update["update_coverage()"]
        Create["create_coverage()"]
        Delete["delete_coverage()"]
        Refresh["refresh()"]
    end
    
    subgraph "Callbacks Lists"
        SwitchCB["_coverage_switched_callbacks"]
        ModCB["_coverage_modified_callbacks"]
        CreateCB["_coverage_created_callbacks"]
        DeleteCB["_coverage_deleted_callbacks"]
        RefreshCB["_refreshed_callbacks"]
    end
    
    Switch --> Director
    Update --> Director
    Create --> Director
    Delete --> Director
    Refresh --> Director
    
    Director --> SwitchCB
    Director --> ModCB
    Director --> CreateCB
    Director --> DeleteCB
    Director --> RefreshCB
    
    SwitchCB -.-> |"notify"| Listeners1["UI Components"]
    ModCB -.-> |"notify"| Listeners2["UI Components"]
    CreateCB -.-> |"notify"| Listeners3["UI Components"]
    DeleteCB -.-> |"notify"| Listeners4["UI Components"]
    RefreshCB -.-> |"notify"| Listeners5["UI Components"]
```

Sources: [plugins/lighthouse/director.py:207-215](), [plugins/lighthouse/director.py:288-346]()

### 5.2 Subscription and Notification

Components register for notifications using callback registration methods:

```mermaid
sequenceDiagram
    participant Component as "UI Component"
    participant Director as "CoverageDirector"
    
    Component->>Director: coverage_switched(callback)
    Note over Director: Registers callback function
    
    Director->>Director: select_coverage(name)
    Director->>Director: _notify_coverage_switched()
    Director->>Component: callback()
```

Sources: [plugins/lighthouse/director.py:288-346](), [plugins/lighthouse/director.py:775-804]()

## 6. Error Handling

The Coverage Director deals with various error conditions when loading and mapping coverage:

### 6.1 Coverage Error Types

- **CoverageParsingError**: Failure to parse a coverage file
- **CoverageMissingError**: No coverage data extracted from a file
- **CoverageMappingAbsent**: Coverage data loaded but cannot be mapped
- **CoverageMappingSuspicious**: Coverage data appears to be badly mapped

```mermaid
classDiagram
    LighthouseError <|-- CoverageException
    CoverageException <|-- CoverageParsingError
    CoverageException <|-- CoverageMissingError
    CoverageException <|-- CoverageMappingAbsent
    CoverageException <|-- CoverageMappingSuspicious
    
    class CoverageException {
        +String name
        +String description
        +String filepath
        +verbose()
    }
```

Sources: [plugins/lighthouse/exceptions.py:8-109](), [plugins/lighthouse/director.py:374-519]()

## 7. Integration with Other Components

The Coverage Director interacts with several other components in the Lighthouse system:

### 7.1 Database Metadata

The director relies on `DatabaseMetadata` to map coverage data to database elements:
- Metadata provides information about functions, blocks, and instructions
- Used to map raw addresses to meaningful code elements
- Required for coverage visualization and analysis

### 7.2 Database Coverage

The `DatabaseCoverage` class is used to store mapped coverage information:
- Contains both raw coverage data and metadata-mapped information
- Provides statistics and visualization data
- Created by the director for each loaded coverage file or composition

### 7.3 UI Components

The Coverage Director provides data to several UI components:
- **Coverage Overview**: Displays function-level coverage statistics
- **Coverage ComboBox**: Shows list of available coverage sets
- **Coverage Shell**: Provides composition functionality
- **Coverage Xref**: Shows cross-references for specific blocks

```mermaid
graph TD
    subgraph "Core System"
        Director["CoverageDirector"]
        Metadata["DatabaseMetadata"]
        Coverage["DatabaseCoverage"]
    end
    
    subgraph "UI Components"
        Overview["Coverage Overview"]
        ComboBox["Coverage ComboBox"]
        Shell["Composing Shell"]
        Xref["Coverage Xref"]
    end
    
    Director <--> Metadata
    Director --> |"creates/manages"| Coverage
    Director --> |"provides data"| Overview
    Director --> |"provides list"| ComboBox
    Director <-- |"receives expressions"| Shell
    Director --> |"provides block owners"| Xref
```

Sources: [plugins/lighthouse/director.py:42-54](), [plugins/lighthouse/director.py:62-104]()

## 8. Performance Considerations

Several optimizations in the Coverage Director improve performance:

### 8.1 Aggregate Suspension

When loading multiple coverage files, the director can suspend aggregation updates:
- Prevents recalculating the aggregate after each file load
- Only recalculates once after all files are loaded
- Significantly improves performance for batch loading

### 8.2 Composition Caching

The composition cache improves performance for repeated operations:
- Stores recently computed compositions
- Uses LRU policy to manage cache size
- Avoids redundant computation of complex expressions

### 8.3 Asynchronous Processing

Background processing keeps the UI responsive:
- Composition evaluations run in a separate thread
- UI updates occur only when evaluation completes
- Lock mechanisms prevent race conditions

Sources: [plugins/lighthouse/director.py:352-370](), [plugins/lighthouse/director.py:1425-1469](), [plugins/lighthouse/director.py:172-191]()

---

# Page: Database Metadata

# Database Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/coverage.py](plugins/lighthouse/coverage.py)
- [plugins/lighthouse/metadata.py](plugins/lighthouse/metadata.py)
- [plugins/lighthouse/painting/painter.py](plugins/lighthouse/painting/painter.py)

</details>



The Database Metadata system in Lighthouse provides a critical performance optimization layer between the disassembler (IDA Pro or Binary Ninja) and the rest of the Lighthouse codebase. It creates and maintains an in-memory representation of the disassembler's database structure, including functions, basic blocks (nodes), and instructions.

For information about how coverage data is mapped to this metadata, see [Coverage Mapping](#3.3).

## Purpose and Benefits

The metadata cache serves several key purposes:

1. **Performance Optimization**: By caching database structure, Lighthouse can perform coverage operations without repeatedly querying the slow disassembler API
2. **Thread Safety**: Enables asynchronous processing of coverage data in separate Python threads without disrupting the user experience
3. **Disassembler Abstraction**: Provides a unified interface for accessing database information regardless of the underlying disassembler

As noted in the code comments:

```
Once built, the lifted metadata cache stands completely independent of
the disassembler. This effectively eliminates the need for Lighthouse to
communicate with the underlying disassembler / API (which is slow) when
mapping coverage, or doing coverage composition logic.
```

Sources: [plugins/lighthouse/metadata.py:22-35]()

## Metadata Structure

The metadata cache consists of three main classes that form a hierarchical structure:

### Metadata Class Hierarchy

```mermaid
classDiagram
    class DatabaseMetadata {
        -nodes dict
        -functions dict
        -instructions set
        -_node_addresses list
        -_function_addresses list
        -_name2func dict
        -_node2func dict
        +get_node(address)
        +get_function(address)
        +get_functions_containing(address)
        +refresh()
        +refresh_async()
    }
    
    class FunctionMetadata {
        -address int
        -name string
        -nodes dict
        -edges dict
        -size int
        -node_count int
        -edge_count int
        -instruction_count int
        -cyclomatic_complexity int
        +instructions property
        +_cache_function()
        +_refresh_nodes()
        +_finalize()
    }
    
    class NodeMetadata {
        -address int
        -size int
        -instruction_count int
        -edge_out int
        -instructions dict
        +_cache_node()
    }
    
    DatabaseMetadata "1" --> "*" FunctionMetadata : contains
    DatabaseMetadata "1" --> "*" NodeMetadata : contains
    FunctionMetadata "1" --> "*" NodeMetadata : contains
```

Sources: [plugins/lighthouse/metadata.py:63-67](), [plugins/lighthouse/metadata.py:788-795](), [plugins/lighthouse/metadata.py:1038-1044]()

### DatabaseMetadata

The `DatabaseMetadata` class is the top-level container for all metadata:

- **Primary Storage**:
  - `nodes`: Dictionary mapping node addresses to `NodeMetadata` objects
  - `functions`: Dictionary mapping function addresses to `FunctionMetadata` objects
  - `instructions`: Set of all instruction addresses in the database

- **Lookup Indices**:
  - `_name2func`: Maps function names to function addresses
  - `_node2func`: Maps node addresses to containing function(s)
  - `_node_addresses`: Sorted list of node addresses for binary search
  - `_function_addresses`: Sorted list of function addresses for binary search

- **Key Methods**:
  - `get_node(address)`: Get the node containing a given address
  - `get_function(address)`: Get the function starting at a given address
  - `get_functions_containing(address)`: Get functions containing an address

Sources: [plugins/lighthouse/metadata.py:63-117]()

### FunctionMetadata

The `FunctionMetadata` class represents individual functions:

- **Function Structure**:
  - `address`: Function entry point address
  - `name`: Function name
  - `nodes`: Dictionary of contained nodes (basic blocks)
  - `edges`: Control flow graph edges between nodes

- **Metrics**:
  - `size`: Size of the function in bytes
  - `node_count`: Number of basic blocks
  - `edge_count`: Number of edges between blocks
  - `instruction_count`: Number of instructions
  - `cyclomatic_complexity`: Computed complexity measure

Sources: [plugins/lighthouse/metadata.py:788-831]()

### NodeMetadata

The `NodeMetadata` class represents individual basic blocks:

- **Node Structure**:
  - `address`: Starting address of the node
  - `size`: Size of the node in bytes
  - `instructions`: Dictionary mapping instruction addresses to their sizes
  - `edge_out`: Address of the last instruction (source of outward edges)
  - `instruction_count`: Number of instructions in the node

Sources: [plugins/lighthouse/metadata.py:1038-1060]()

## Metadata Collection Process

Metadata collection scans the disassembler's database and builds the in-memory structure. The process can be run either synchronously (blocking) or asynchronously (non-blocking).

### Collection Sequence

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Director as "CoverageDirector"
    participant Metadata as "DatabaseMetadata"
    participant Disassembler as "Disassembler API"
    
    UI->>Director: refresh_metadata()
    Director->>Metadata: refresh() or refresh_async()
    
    alt Synchronous Collection
        Metadata->>Metadata: _refresh()
    else Asynchronous Collection
        Metadata->>Metadata: _refresh_worker thread
        Metadata-->>UI: Return future queue
        Note over UI,Metadata: UI can continue while collection happens
    end
    
    activate Metadata
    Metadata->>Metadata: _clear_cache()
    Metadata->>Disassembler: get_function_addresses()
    Disassembler-->>Metadata: function_addresses
    
    loop For each function chunk
        Metadata->>Disassembler: Read function data
        Disassembler-->>Metadata: function data
        Metadata->>Metadata: _cache_functions()
        Note over Metadata: Create FunctionMetadata objects
        
        loop For each function
            Metadata->>Metadata: _refresh_nodes()
            Note over Metadata: Create NodeMetadata objects
        end
    end
    
    Metadata->>Metadata: _cache_instructions()
    Metadata->>Metadata: _refresh_lookup()
    
    deactivate Metadata
    
    alt Synchronous Collection
        Metadata-->>Director: Collection complete
    else Asynchronous Collection
        Metadata->>UI: Send result to future queue
    end
```

Sources: [plugins/lighthouse/metadata.py:313-371](), [plugins/lighthouse/metadata.py:433-447](), [plugins/lighthouse/metadata.py:461-518]()

### Synchronous vs. Asynchronous Collection

The metadata cache can be built in two ways:

- **Synchronous Collection** (`refresh()`)
  - Blocks the UI until collection is complete
  - Suitable for smaller databases or when immediate results are needed
  
- **Asynchronous Collection** (`refresh_async()`)
  - Runs in a background thread, allowing the user to continue working
  - Returns a future (Queue) that will carry completion message
  - Can be interrupted or switched to synchronous mode if needed
  - Preferred for larger databases

The asynchronous collection can be controlled with:
- `abort_refresh()`: Cancel an ongoing collection
- `go_synchronous()`: Switch an async collection to synchronous mode for faster completion

Sources: [plugins/lighthouse/metadata.py:313-371](), [plugins/lighthouse/metadata.py:421-427]()

## Disassembler-Specific Implementation

One of the key design features of the metadata system is its ability to adapt to different disassemblers while maintaining the same interface. This is achieved through runtime "monkey patching" of the metadata collection functions.

### Disassembler Detection and Function Replacement

```mermaid
flowchart TD
    MetadataModule["metadata.py"] --> DetectionLogic["Disassembler Detection Logic"]
    
    DetectionLogic -->|"if disassembler.NAME == IDA"| IDAPatching["Monkey Patch with IDA Functions"]
    DetectionLogic -->|"if disassembler.NAME == BINJA"| BinjaPatching["Monkey Patch with Binja Functions"]
    
    IDAPatching --> ReplaceInstructions1["Replace _cache_instructions with _ida_cache_instructions"]
    IDAPatching --> ReplaceNodes1["Replace _refresh_nodes with _ida_refresh_nodes"]
    IDAPatching --> ReplaceNode1["Replace _cache_node with _ida_cache_node"]
    
    BinjaPatching --> ReplaceInstructions2["Replace _cache_instructions with _binja_cache_instructions"]
    BinjaPatching --> ReplaceNodes2["Replace _refresh_nodes with _binja_refresh_nodes"]
    BinjaPatching --> ReplaceNode2["Replace _cache_node with _binja_cache_node"]
```

Sources: [plugins/lighthouse/metadata.py:1178-1214]()

The metadata module detects which disassembler is being used and replaces generic methods with optimized disassembler-specific implementations:

- **For IDA Pro**:
  - Uses `idaapi` and `idautils` modules to access database
  - Implements functions like `_ida_cache_instructions`, `_ida_refresh_nodes`, etc.

- **For Binary Ninja**:
  - Uses `binaryninja` and `core` modules to access database
  - Implements functions like `_binja_cache_instructions`, `_binja_refresh_nodes`, etc.

This approach provides highly optimized database access while maintaining a consistent interface.

Sources: [plugins/lighthouse/metadata.py:644-645](), [plugins/lighthouse/metadata.py:845-849](), [plugins/lighthouse/metadata.py:1066-1072]()

## Internal Indexing and Fast Lookup

The metadata system employs several techniques to enable fast lookup of information:

### Lookup Optimization

```mermaid
flowchart LR
    subgraph "Address Lookup Process"
        direction TB
        Address["Input Address"] --> SortedAddressList["Binary Search on Sorted Address List"]
        SortedAddressList --> NodeLookup["Node Lookup via _node_addresses"]
        SortedAddressList --> FunctionLookup["Function Lookup via _function_addresses"]
        NodeLookup --> NodeMetadata["Get NodeMetadata"]
        FunctionLookup --> FunctionMetadata["Get FunctionMetadata"]
    end
    
    subgraph "Name Lookup Process"
        direction TB
        FunctionName["Function Name"] --> NameDictionary["Direct Dictionary Lookup"]
        NameDictionary --> FunctionAddress["Get Function Address"]
        FunctionAddress --> FunctionMetadata2["Get FunctionMetadata"]
    end
```

Sources: [plugins/lighthouse/metadata.py:398-416](), [plugins/lighthouse/metadata.py:182-226]()

- **Binary Search**: The system maintains sorted lists of node and function addresses (`_node_addresses` and `_function_addresses`) to enable efficient binary search using Python's `bisect` module

- **Dictionary Lookups**: For name-based lookups, dictionaries provide O(1) access time

- **LRU Cache**: The `get_node()` method implements a simple "last recently used" cache of size 1 to optimize consecutive lookups in the same node

- **Fast Path Optimization**: The method is carefully optimized to handle the common case (where consecutive lookups are in the same node) as quickly as possible

Sources: [plugins/lighthouse/metadata.py:182-226]()

## Integration with Coverage Mapping

The metadata cache provides the foundation for mapping coverage data to database structures. The `DatabaseCoverage` class uses metadata to:

1. Map addresses in coverage data to nodes (basic blocks)
2. Map nodes to their containing functions
3. Calculate coverage statistics at the node and function level

```mermaid
sequenceDiagram
    participant Coverage as "DatabaseCoverage"
    participant Metadata as "DatabaseMetadata"
    
    Note over Coverage: Raw coverage data in hitmap
    
    Coverage->>Coverage: _map_coverage()
    
    Coverage->>Coverage: _map_nodes()
    loop For each address in hitmap
        Coverage->>Metadata: get_node(address)
        Metadata-->>Coverage: node_metadata
        alt Address is in a defined node
            Coverage->>Coverage: Create/update NodeCoverage
            Coverage->>Coverage: Mark address as mapped
        else Address not in any node
            Coverage->>Coverage: Add to orphan_addresses
        end
    end
    
    Coverage->>Coverage: _map_functions()
    loop For each mapped node
        Coverage->>Metadata: get_functions_by_node(node_address)
        Metadata-->>Coverage: List of function_metadata
        loop For each function containing node
            Coverage->>Coverage: Create/update FunctionCoverage
            Coverage->>Coverage: Associate node with function
        end
    end
    
    Coverage->>Coverage: _finalize()
    Note over Coverage: Calculate coverage statistics
```

Sources: [plugins/lighthouse/coverage.py:525-700]()

## Performance Considerations

The metadata cache involves an upfront cost but provides significant performance benefits for all subsequent operations:

- **Collection Cost**: For a larger database with ~25k functions, ~725k nodes, and ~3.4m instructions, metadata collection takes ~27 seconds
- **Usage Benefits**: Once collected, operations like coverage mapping and composition can run without querying the disassembler API

### Caveats

There are two main limitations of this approach:

1. **Staleness**: The cached metadata doesn't automatically reflect changes to the database (e.g., defining/undefining functions)
   - A refresh can be triggered manually when needed
   - Lighthouse watches for some changes (like rebasing) and auto-refreshes

2. **Initial Cost**: Large databases have a noticeable upfront collection cost
   - Asynchronous collection helps mitigate this
   - The `go_synchronous()` method allows switching from async to sync mode for faster completion

Sources: [plugins/lighthouse/metadata.py:36-56]()

## Database Change Detection

The metadata system includes mechanisms to detect and handle certain types of database changes:

- **Function Renames**: Uses disassembler hooks to capture function rename events and update the metadata cache
- **Rebasing**: Periodically checks for database rebase events and triggers metadata refresh
- **Other Changes**: Users can manually refresh metadata when other structural changes occur

Sources: [plugins/lighthouse/metadata.py:93-98](), [plugins/lighthouse/metadata.py:696-742](), [plugins/lighthouse/metadata.py:762-782]()

## Summary

The Database Metadata system is a critical optimization that allows Lighthouse to operate efficiently on top of disassembler databases. By creating an in-memory representation of the database structure, it enables:

1. Fast and thread-safe access to database information
2. Efficient mapping of coverage data to database structures
3. Common interface across different disassemblers
4. Responsive user experience even with large databases

Despite the upfront cost of metadata collection, the performance benefits make it an essential component of the Lighthouse architecture.

Sources: [plugins/lighthouse/metadata.py:22-57]()

---

# Page: Coverage Mapping

# Coverage Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/coverage.py](plugins/lighthouse/coverage.py)
- [plugins/lighthouse/director.py](plugins/lighthouse/director.py)
- [plugins/lighthouse/exceptions.py](plugins/lighthouse/exceptions.py)
- [plugins/lighthouse/metadata.py](plugins/lighthouse/metadata.py)
- [plugins/lighthouse/painting/painter.py](plugins/lighthouse/painting/painter.py)

</details>



This page documents the coverage mapping system in Lighthouse, which is responsible for transforming raw coverage data (collected during program execution) into meaningful representations aligned with the static database structure in your disassembler. Coverage mapping is a core part of Lighthouse that bridges the gap between dynamic runtime information and static binary analysis.

For information about how coverage is collected, see [Coverage Collection](#5). For details about the database metadata that coverage is mapped onto, see [Database Metadata](#3.2).

## Overview

Coverage mapping in Lighthouse is the process that takes raw instruction address information from coverage files and maps it to database structures such as basic blocks (nodes) and functions. This mapping enables Lighthouse to:

1. Generate statistics about code coverage at various levels (database, function, basic block)
2. Visually highlight executed code in the disassembler
3. Support logical operations on coverage sets (union, intersection, etc.)

### Coverage Data Flow

```mermaid
flowchart LR
    subgraph "Raw Coverage"
        A["Coverage Files"] --> B["CoverageReader"]
        B --> C["Raw Address\nCollection"]
    end

    subgraph "Mapping Process"
        C --> D["_extract_coverage_data()"]
        D --> E["Hitmap\nCreation"]
        E --> F["DatabaseCoverage\nObject"]
        F --> G["_map_coverage()"]
        G --> H1["_map_nodes()"]
        H1 --> H2["_map_functions()"]
        H2 --> I["_finalize()"]
    end

    subgraph "Mapped Coverage"
        I --> J1["Node Coverage"]
        I --> J2["Function Coverage"]
        I --> J3["Database Statistics"]
    end
```

Sources: [plugins/lighthouse/coverage.py:524-531](), [plugins/lighthouse/director.py:434-519]()

## Coverage Data Representation

Lighthouse uses a multi-level representation of coverage data, organized hierarchically from fine-grained instruction addresses to higher-level function and database coverage.

### The Hitmap

At the lowest level, coverage is stored in a "hitmap" - a dictionary that maps instruction addresses to the number of times each address was executed:

```
hitmap = {
    0x8040100: 1,
    0x8040102: 1,
    0x8040105: 3,  # This instruction was executed 3 times
    0x8040108: 3,
    ...
}
```

This representation preserves the richness of the original trace data, allowing for heatmap-style visualizations and detailed execution frequency analysis.

Sources: [plugins/lighthouse/coverage.py:77-99]()

### Coverage Hierarchy

```mermaid
classDiagram
    DatabaseCoverage --> FunctionCoverage : contains
    FunctionCoverage --> NodeCoverage : contains
    
    class DatabaseCoverage {
        +name: str
        +filepath: str
        +_hitmap: Counter
        +nodes: dict
        +functions: dict
        +unmapped_addresses: set
        +orphan_addresses: set
        +partial_nodes: set
        +instruction_percent: float
        +map_coverage()
        +add_data()
        +subtract_data()
        +mask_data()
    }
    
    class FunctionCoverage {
        +address: int
        +nodes: dict
        +instruction_percent: float
        +node_percent: float
        +coverage_color: int
        +executions: float
        +mark_node()
        +finalize()
    }
    
    class NodeCoverage {
        +address: int
        +executed_instructions: dict
        +instructions_executed: int
        +executions: float
        +finalize()
    }
```

Sources: [plugins/lighthouse/coverage.py:39-812]()

## The Mapping Process

The mapping process transforms the raw coverage data into a structured representation aligned with the database's functions and basic blocks. This involves several steps:

### 1. Initializing the Coverage Object

When coverage data is loaded, Lighthouse creates a `DatabaseCoverage` object to hold the data. This object initially stores addresses in the unmapped state, meaning they haven't yet been correlated with functions and basic blocks in the database.

```mermaid
flowchart TD
    A["Load Coverage Files"] --> B["create DatabaseCoverage"]
    B --> C["Store addresses in hitmap"]
    C --> D["Mark all addresses as unmapped"]
    D --> E["Update coverage hash"]
```

Sources: [plugins/lighthouse/director.py:775-835](), [plugins/lighthouse/coverage.py:44-181]()

### 2. Normalizing Coverage Data

Before mapping, Lighthouse attempts to normalize the coverage data, particularly if it detects that the coverage contains basic block addresses rather than instruction addresses. This process expands basic block addresses into their constituent instruction addresses.

```mermaid
flowchart TD
    A["_normalize_coverage()"] --> B{"Is coverage mostly basic blocks?"}
    B -->|Yes| C["Expand basic blocks into instruction addresses"]
    B -->|No| D["Keep as is (likely instruction trace)"]
    C --> E["Update hitmap with expanded instructions"]
```

Sources: [plugins/lighthouse/coverage.py:471-523]()

### 3. Mapping to Nodes and Functions

The core of the mapping process takes place in the `_map_coverage()` method, which calls:

1. `_map_nodes()` - Maps raw addresses to basic blocks (nodes)
2. `_map_functions()` - Associates the mapped nodes with their parent functions

```mermaid
flowchart TD
    A["_map_coverage()"] --> B["_map_nodes()"]
    B --> C["_map_functions()"]
    
    subgraph "_map_nodes()"
        N1["Process each address from unmapped_addresses"] --> N2{"Address in a known node?"}
        N2 -->|Yes| N3["Get/create NodeCoverage"]
        N2 -->|No| N4["Mark as orphan_address"]
        N3 --> N5["Add address to node's executed_instructions"]
        N5 --> N6["Remove from unmapped_addresses"]
    end
    
    subgraph "_map_functions()"
        F1["Process each modified NodeCoverage"] --> F2["Find functions containing node"]
        F2 --> F3["Get/create FunctionCoverage"]
        F3 --> F4["Add NodeCoverage to function"]
    end
```

Sources: [plugins/lighthouse/coverage.py:525-696]()

### 4. Finalizing the Mapping

After the initial mapping, several finalization steps are performed:

1. Node statistics are finalized (coverage percentage, executions)
2. Function statistics are calculated (node coverage, instruction coverage)
3. Database-level statistics are computed (total instruction coverage)

```mermaid
flowchart TD
    A["_finalize()"] --> B["_finalize_nodes()"]
    B --> C["_finalize_functions()"]
    C --> D["_finalize_instruction_percent()"]
    
    B --> B1["Compute node execution stats"]
    B --> B2["Identify partially executed nodes"]
    
    C --> C1["Compute function coverage percentage"]
    C --> C2["Compute function execution count"]
    C --> C3["Set coverage color"]
    
    D --> D1["Calculate % of all instructions executed"]
```

Sources: [plugins/lighthouse/coverage.py:320-370]()

## Special Cases in Coverage Mapping

### Unmapped Data

Not all addresses from coverage data may map to known functions or nodes in the database. Lighthouse handles these cases by:

1. **Orphan Addresses**: Addresses that don't fall within any known node are marked as orphan addresses
2. **Unmapped Addresses**: Addresses that remain unmapped after the mapping process (may include addresses that fall within instructions)

Sources: [plugins/lighthouse/coverage.py:142-143](), [plugins/lighthouse/coverage.py:574-580]()

### Partial Node Coverage

Lighthouse tracks nodes that have been partially executed (i.e., not all instructions in the basic block were executed). This can happen in cases of exceptions or crashes within a basic block.

```mermaid
flowchart TD
    A["_finalize_nodes()"] --> B{"node.instructions_executed != node_metadata.instruction_count?"}
    B -->|Yes| C["Add to partial_nodes set"]
    B -->|No| D["Remove from partial_nodes if present"]
    C --> E["Collect all instructions in partial nodes"]
    E --> F["Store in partial_instructions set"]
```

Sources: [plugins/lighthouse/coverage.py:328-346]()

### Rebasing

When the imagebase of the database changes (due to rebasing), the coverage data needs to be adjusted accordingly. Lighthouse handles this by recalculating the addresses in the hitmap:

```mermaid
flowchart TD
    A["update_metadata()"] --> B{"Has imagebase changed?"}
    B -->|Yes| C["Compute rebase_offset"]
    C --> D["Adjust hitmap addresses"]
    D --> E["Set new imagebase"]
    B -->|No| F["No adjustment needed"]
```

Sources: [plugins/lighthouse/coverage.py:243-292]()

## Integration with Other Lighthouse Components

The coverage mapping system integrates with several other components in Lighthouse:

### 1. Director Integration

The `CoverageDirector` uses mapped coverage for:
- Tracking all loaded coverage data
- Computing coverage composition operations (union, intersection, etc.)
- Providing a central access point for UI components

```mermaid
flowchart LR
    A["CoverageDirector"] --> B["load_coverage_files()"]
    B --> C["process raw data"]
    C --> D["create_coverage()"]
    D --> E["update_coverage()"]
    E --> F["DatabaseCoverage.update_metadata()"]
    F --> G["DatabaseCoverage.refresh()"]
    G --> H["Coverage Mapping"]
```

Sources: [plugins/lighthouse/director.py:775-835](), [plugins/lighthouse/director.py:434-519]()

### 2. Painting Integration

The `DatabasePainter` uses mapped coverage to visualize execution in the disassembler views:

```mermaid
flowchart TD
    A["DatabasePainter._paint_database()"] --> B["Get active coverage from director"]
    B --> C["Identify what to paint"]
    C --> D["Process nodes and instructions"]
    D --> E1["Paint executed instructions"]
    D --> E2["Paint executed nodes"]
```

Sources: [plugins/lighthouse/painting/painter.py:352-418]()

### 3. Error Handling

Lighthouse provides detailed error reporting for coverage mapping issues:

1. `CoverageMappingAbsent` - When no coverage data could be mapped
2. `CoverageMappingSuspicious` - When coverage mapping looks suspicious (e.g., block start addresses not executed)

```mermaid
flowchart TD
    A["load_coverage_files()"] --> B{"Coverage successfully mapped?"}
    B -->|No| C["CoverageMappingAbsent"]
    B -->|Yes| D{"Mapping looks suspicious?"}
    D -->|Yes| E["CoverageMappingSuspicious"]
    D -->|No| F["Coverage successfully loaded"]
```

Sources: [plugins/lighthouse/director.py:420-428](), [plugins/lighthouse/exceptions.py:72-106]()

## Limitations and Technical Considerations

1. **Unmapped Coverage**: Lighthouse primarily focuses on coverage within defined functions. Code outside defined functions may not be properly visualized.

2. **Accuracy Challenges**: In cases of obfuscation, abnormal control flow, or self-modifying code, coverage mapping may not be fully accurate.

3. **Rebase Handling**: Special care is taken to handle database rebasing, but there may be edge cases where manual refreshing is required.

4. **Suspicious Mappings**: Lighthouse attempts to detect when coverage data seems misaligned with the database structure (e.g., when the first instruction of basic blocks isn't marked as executed).

Sources: [plugins/lighthouse/coverage.py:127-139](), [plugins/lighthouse/coverage.py:200-237]()

## Conclusion

The coverage mapping system is a fundamental component of Lighthouse that bridges dynamic execution data with static binary analysis. By organizing coverage data into a hierarchical structure aligned with the database, it enables meaningful statistics, visualizations, and operations that make code coverage exploration intuitive and powerful.

---

# Page: Painting System

# Painting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/coverage.py](plugins/lighthouse/coverage.py)
- [plugins/lighthouse/metadata.py](plugins/lighthouse/metadata.py)
- [plugins/lighthouse/painting/ida_painter.py](plugins/lighthouse/painting/ida_painter.py)
- [plugins/lighthouse/painting/painter.py](plugins/lighthouse/painting/painter.py)
- [plugins/lighthouse/util/disassembler/ida_api.py](plugins/lighthouse/util/disassembler/ida_api.py)

</details>



The Painting System is responsible for visualizing code coverage data within the disassembler views. It provides an asynchronous framework that renders coverage information as color annotations on assembly instructions, basic blocks in function graphs, and decompiled code.

For information about how coverage data is mapped to database elements, see [Coverage Mapping](#3.3).

## System Architecture

The Painting System is built around an abstract `DatabasePainter` class with disassembler-specific implementations. It works asynchronously to keep the UI responsive even when painting large databases.

```mermaid
graph TB
    subgraph "Painting System"
        DBPainter["DatabasePainter (abstract)"]
        IDAPainter["IDAPainter"]
        BinjaPainter["BinjaPainter"]
        
        DBPainter --> IDAPainter
        DBPainter --> BinjaPainter
        
        IDAPainter --> InstrHooks["InstructionPaintHooks"]
        IDAPainter --> HexRaysHook["_hxe_callback"]
    end
    
    subgraph "Core Components"
        Director["CoverageDirector"]
        Coverage["DatabaseCoverage"]
        Metadata["DatabaseMetadata"] 
    end
    
    Director -- "coverage events" --> DBPainter
    Coverage -- "provides data" --> DBPainter
    Metadata -- "provides mapping" --> DBPainter
```

Sources: [plugins/lighthouse/painting/painter.py](), [plugins/lighthouse/painting/ida_painter.py]()

## Paint Types and Techniques

The Painting System supports three main types of visual coverage indicators:

1. **Instruction Painting**: Highlights individual instructions that have been executed
2. **Node Painting**: Colors basic blocks (nodes) in function graphs
3. **Decompiled Code Painting**: Highlights lines in decompiled output that correspond to executed code

```mermaid
graph TB
    subgraph "Paint Types"
        Instr["Instruction\nPainting"]
        Node["Node\nPainting"]
        Decompile["Decompiled Code\nPainting"]
    end
    
    subgraph "Painting Techniques"
        Explicit["Explicit\nPainting"]
        Streaming["Streaming\nPainting"]
    end
    
    Instr --> Explicit
    Instr --> Streaming
    Node --> Explicit
    Decompile --> Explicit
    
    subgraph "Painter State"
        Tracked["Tracked State:
        - _painted_nodes
        - _painted_instructions
        - _imagebase"]
    end
    
    Explicit --> Tracked
    Streaming -.- Tracked
```

Sources: [plugins/lighthouse/painting/painter.py:45-66]()

### Streaming vs. Explicit Painting

The system supports two painting approaches:

- **Streaming Mode**: Hooks into the disassembler's rendering process to paint instructions and nodes on-the-fly as they are displayed. This is more efficient as it doesn't require tracking all painted elements.
- **Explicit Painting**: Directly modifies the database to set colors for specific elements. This approach requires tracking all painted elements to efficiently update them later.

Sources: [plugins/lighthouse/painting/painter.py:64-66](), [plugins/lighthouse/painting/ida_painter.py:459-474]()

## Asynchronous Painting Engine

The Painting System uses a dedicated thread to process painting commands asynchronously, allowing the UI to remain responsive during painting operations.

```mermaid
sequenceDiagram
    participant User
    participant Director as "CoverageDirector"
    participant Painter as "DatabasePainter"
    participant Thread as "Painting Thread"
    participant Disasm as "Disassembler"
    
    User->>Director: Load coverage file
    Director->>Painter: coverage_switched event
    Painter->>Thread: MSG_REPAINT
    Thread->>Thread: _paint_database()
    Thread->>Thread: _priority_paint()
    Thread->>Disasm: Paint visible regions
    Thread->>Disasm: Paint remaining regions
    Disasm-->>User: Show colored display
```

The painter processes several message types:
- `MSG_REPAINT`: Update paint based on current coverage
- `MSG_FORCE_REPAINT`: Discard current paint state and repaint everything
- `MSG_CLEAR`: Remove all current paint
- `MSG_FORCE_CLEAR`: Remove all possible paint from database
- `MSG_REBASE`: Adjust paint addresses after a database rebase

Sources: [plugins/lighthouse/painting/painter.py:18-24](), [plugins/lighthouse/painting/painter.py:560-614]()

## IDA Pro Implementation

The `IDAPainter` class provides IDA-specific implementation of the Painting System.

### Instruction Painting

For instruction-level painting, `IDAPainter` uses IDA's processor hooks to implement streaming mode via the `InstructionPaintHooks` class, which intercepts the `ev_get_bg_color` callback:

```python
def ev_get_bg_color(self, pcolor, ea):
    if ea not in self.director.coverage.coverage:
        return 0
    bgcolor = ctypes.cast(int(pcolor), ctypes.POINTER(ctypes.c_int))
    bgcolor[0] = self.palette.coverage_paint
    return 1
```

For explicit instruction painting, it uses IDA's `set_abits` and `netnode` APIs:

```python
@execute_paint
def _paint_instructions(self, instructions):
    color = struct.pack("I", self.palette.coverage_paint+1)
    for address in instructions:
        set_abits(address, 0x40000)
        nn = netnode(address)
        nn.supset(20, color, 'A')
    self._painted_instructions |= set(instructions)
    self._action_complete.set()
```

Sources: [plugins/lighthouse/painting/ida_painter.py:459-474](), [plugins/lighthouse/painting/ida_painter.py:170-184]()

### Node Painting

Basic blocks in function graphs are painted using IDA's `set_node_info` API:

```python
@execute_paint
def _paint_nodes(self, node_addresses):
    # create a node info object as our vehicle for setting the node color
    node_info = idaapi.node_info_t()
    node_info.bg_color = self.palette.coverage_paint
    node_flags = idaapi.NIF_BG_COLOR | idaapi.NIF_FRAME_COLOR
    
    # ... Paint each node ...
```

Sources: [plugins/lighthouse/painting/ida_painter.py:198-276]()

### HexRays Decompiler Integration

`IDAPainter` integrates with the HexRays decompiler to paint decompiled code. This involves:

1. Hooking HexRays events with `_hxe_callback`
2. Building mappings between decompilation lines and citems via `map_line2citem`
3. Building mappings between citems and basic blocks via `map_line2node`
4. Coloring lines that correspond to executed blocks

```mermaid
graph LR
    subgraph "HexRays Painting Process"
        DecompText["Decompilation\nText"] --> LineToItem["map_line2citem()"]
        LineToItem --> LineToNode["map_line2node()"]
        LineToNode --> ColorLines["Paint Lines"]
    end
    
    subgraph "Key Components"
        Citems["HexRays\nCitems"]
        Nodes["Basic\nBlocks"]
    end
    
    LineToItem --> Citems
    LineToNode --> Nodes
```

Sources: [plugins/lighthouse/painting/ida_painter.py:348-426](), [plugins/lighthouse/util/disassembler/ida_api.py:438-594]()

## Threading and Synchronization

The Painting System uses a carefully designed threading model to ensure responsiveness while avoiding deadlocks.

### MFF_NOWAIT Workaround

A particular challenge in IDA integration is that using `execute_sync()` with `MFF_WRITE` from a thread can cause deadlocks when IDA is closing. The solution uses `MFF_NOWAIT` flag, but this can cause crashes in IDA versions before 7.0 SP1. The `execute_paint` decorator handles these cases safely:

```python
def execute_paint(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        ida_painter = args[0]
        ff = functools.partial(function, *args, **kwargs)
        
        if idaapi.IDA_SDK_VERSION < 710:
            fff = functools.partial(idaapi.execute_sync, ff, idaapi.MFF_WRITE)
            ida_painter._signal.mainthread.emit(fff)
            return idaapi.BADADDR
            
        return idaapi.execute_sync(ff, idaapi.MFF_NOWAIT | idaapi.MFF_WRITE)
    return wrapper
```

Sources: [plugins/lighthouse/painting/ida_painter.py:18-46](), [plugins/lighthouse/painting/ida_painter.py:70-112]()

## Priority Painting

To ensure responsiveness, the Painting System implements priority painting that immediately paints regions visible to the user before painting the rest of the database:

```python
def _priority_paint(self):
    """Immediately repaint regions of the database visible to the user."""
    # Get the function currently being viewed
    cursor_address = disassembler[self.lctx].get_current_address()
    
    # Paint this function and its neighbors first
    result = self._priority_paint_functions(cursor_address)
    
    # Force a refresh immediately
    self._refresh_ui()
    
    return result
```

Sources: [plugins/lighthouse/painting/painter.py:268-287]()

## Rebase Handling

When a database is rebased (its imagebase address changes), the Painting System adjusts all its painted addresses:

```python
def _rebase_database(self):
    db_metadata = self.director.metadata
    
    # Check if a rebase occurred
    if not db_metadata.cached or (db_metadata.imagebase == self._imagebase):
        return False
        
    # Calculate the offset
    rebase_offset = db_metadata.imagebase - self._imagebase
    
    # Rebase all painted addresses
    self._painted_nodes = set([address+rebase_offset for address in self._painted_nodes])
    self._painted_instructions = set([address+rebase_offset for address in self._painted_instructions])
    self._imagebase = db_metadata.imagebase
    
    return True
```

Sources: [plugins/lighthouse/painting/painter.py:532-554]()

## Binary Ninja Implementation

While the provided code snippets don't detail the Binary Ninja implementation, the architecture supports it through the `BinjaPainter` class that would extend `DatabasePainter` with Binary Ninja-specific painting code.

## Summary

The Painting System is a sophisticated component that visualizes coverage data using various painting techniques, providing users with an immediate visual understanding of what code has been executed. Its asynchronous design ensures UI responsiveness while handling large databases, and the disassembler-specific implementations allow it to work seamlessly with different platforms.

Sources: [plugins/lighthouse/painting/painter.py](), [plugins/lighthouse/painting/ida_painter.py](), [plugins/lighthouse/coverage.py](), [plugins/lighthouse/metadata.py]()

---

# Page: Disassembler Integration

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

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/integration/core.py](plugins/lighthouse/integration/core.py)
- [plugins/lighthouse/integration/ida_loader.py](plugins/lighthouse/integration/ida_loader.py)
- [plugins/lighthouse/painting/ida_painter.py](plugins/lighthouse/painting/ida_painter.py)
- [plugins/lighthouse/util/disassembler/ida_api.py](plugins/lighthouse/util/disassembler/ida_api.py)

</details>



This document details how Lighthouse integrates with IDA Pro to provide code coverage visualization and analysis capabilities. It explains the architecture, plugin loading process, database interaction mechanisms, UI integration, and painting system used to visualize coverage data within IDA's interface.

For information about Binary Ninja integration, see [Binary Ninja Integration](#4.2).

## 1. Integration Architecture

Lighthouse integrates with IDA Pro through a specialized implementation of the abstract `LighthouseCore` class. This architecture allows Lighthouse to maintain disassembler-agnostic core functionality while providing IDA-specific implementations.

```mermaid
classDiagram
    class LighthouseCore {
        <<abstract>>
        +load()
        +unload()
        +get_context()
        #_install_ui()
        #_uninstall_ui()
    }
    
    class LighthouseIDA {
        +get_context()
        #_install_load_file()
        #_install_load_batch()
        #_install_open_coverage_xref()
        #_install_open_coverage_overview()
    }
    
    class IDACoreAPI {
        +execute_read()
        +execute_write()
        +execute_ui()
        +register_dockable()
        +show_dockable()
    }
    
    class IDAContextAPI {
        +get_current_address()
        +get_function_addresses()
        +navigate()
    }
    
    class DatabasePainter {
        <<abstract>>
        +paint()
        +clear()
    }
    
    class IDAPainter {
        +_paint_instructions()
        +_paint_nodes()
        +paint_hexrays()
    }
    
    LighthouseCore <|-- LighthouseIDA
    IDACoreAPI <-- LighthouseIDA : uses
    IDAContextAPI <-- LighthouseIDA : uses
    DatabasePainter <|-- IDAPainter
```

The `LighthouseIDA` class implements IDA-specific versions of the abstract methods defined in `LighthouseCore`. It utilizes the `IDACoreAPI` and `IDAContextAPI` classes to interact with IDA's API in a consistent manner.

Sources: [plugins/lighthouse/integration/core.py:21-78](), [plugins/lighthouse/painting/ida_painter.py:118-166](), [plugins/lighthouse/util/disassembler/ida_api.py:60-185]()

## 2. Plugin Loading Process

The integration begins with the IDA plugin loading process. When IDA starts, it searches for plugins in its plugins directory and calls the `PLUGIN_ENTRY()` function to register them.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Loader as "LighthouseIDAPlugin"
    participant Integration as "LighthouseIDA"
    participant Core as "LighthouseCore"
    
    IDA->>Loader: PLUGIN_ENTRY()
    Loader->>IDA: Return LighthouseIDAPlugin
    IDA->>Loader: init()
    Loader->>Integration: Create LighthouseIDA
    Loader->>Integration: load()
    Integration->>Core: Inherits load()
    Core->>Integration: _install_ui()
    Integration->>IDA: Register menu entries
    Integration->>IDA: Register context menus
    Integration->>IDA: Register dockable widgets
    IDA->>Loader: run() (if launched as script)
    IDA->>Loader: term() (when closing)
    Loader->>Integration: unload()
    Integration->>Core: Inherits unload()
    Core->>Integration: _uninstall_ui()
```

The `LighthouseIDAPlugin` class serves as the entry point for IDA, conforming to IDA's plugin_t interface. It's configured with specific flags:

- `PLUGIN_MOD`: Indicates Lighthouse may modify the database
- `PLUGIN_PROC`: Ensures Lighthouse loads/unloads with database open/close operations
- `PLUGIN_HIDE`: Hides Lighthouse from IDA's plugin menu to avoid redundant entries

During initialization, the plugin creates an instance of `LighthouseIDA` and calls its `load()` method, which sets up the UI integration and other required components.

Sources: [plugins/lighthouse/integration/ida_loader.py:31-93](), [plugins/lighthouse/integration/core.py:36-81]()

## 3. Database Interaction

Lighthouse uses IDA's synchronization mechanisms to safely interact with the database from multiple threads. This is critical as Lighthouse performs many operations asynchronously.

### 3.1 Synchronization Decorators

The `IDACoreAPI` class provides three important decorator methods for synchronizing access to IDA's database:

1. `execute_read` - For read-only operations using `MFF_READ`
2. `execute_write` - For database-modifying operations using `MFF_WRITE`
3. `execute_ui` - For UI operations using `MFF_FAST`

These decorators ensure that operations are executed in the correct thread context, preventing crashes and data corruption.

```mermaid
flowchart TB
    subgraph "Thread Synchronization"
        A["Background Thread"]
        B["execute_sync()"]
        C["IDA Main Thread"]
        
        A -->|"Function call"| B
        B -->|"MFF_READ/MFF_WRITE/MFF_FAST"| C
        C -->|"Result"| B
        B -->|"Return"| A
    end
```

Sources: [plugins/lighthouse/util/disassembler/ida_api.py:26-54](), [plugins/lighthouse/util/disassembler/ida_api.py:91-102]()

### 3.2 MFF_NOWAIT Workaround

A significant challenge in the IDA integration is handling the `MFF_NOWAIT` flag for non-blocking database operations. Prior to IDA 7.0 SP1, there was a bug that could cause IDA to crash when using this flag.

Lighthouse implements a careful workaround using Qt's signal/slot mechanism to safely execute operations on the main thread:

1. For IDA versions prior to 7.1, a `ToMainthread` Qt object is used to emit signals that are connected to slots in the main thread
2. For IDA 7.1+, the `MFF_NOWAIT` flag is used directly with `execute_sync`

This mechanism is particularly important for the painting system that needs to modify the database while avoiding UI deadlocks.

Sources: [plugins/lighthouse/painting/ida_painter.py:18-112]()

## 4. UI Integration

Lighthouse integrates with IDA's UI by adding menu entries, context menus, and dockable widgets. The core of this integration is defined in the abstract methods of `LighthouseCore` and implemented in `LighthouseIDA`.

### 4.1 Menu Entries

Lighthouse adds the following menu entries to IDA's interface:

- `File->Load->Code coverage file...` - For loading individual coverage files
- `File->Load->Code coverage batch...` - For loading multiple coverage files as a batch
- `View->Open subviews->Coverage Overview` - For opening the main coverage analysis widget

### 4.2 Context Menus

Lighthouse adds a context menu entry for "Coverage Xref" that allows users to examine which coverage sets include a specific instruction.

### 4.3 Dockable Widgets

The primary UI component is the "Coverage Overview" widget, which is registered as a dockable panel in IDA. When shown, it automatically attempts to dock to the right of the "IDA View-A" or "Pseudocode-A" widgets.

```mermaid
flowchart TB
    subgraph "Lighthouse UI Integration"
        Core["LighthouseCore"]
        UI["IDA UI"]
        Dockable["Coverage Overview Widget"]
        
        Core -->|"register_dockable()"| UI
        Core -->|"create_dockable_widget()"| Dockable
        Core -->|"show_dockable()"| UI
        UI -->|"display_widget()"| Dockable
    end
```

Sources: [plugins/lighthouse/integration/core.py:109-181](), [plugins/lighthouse/util/disassembler/ida_api.py:146-196]()

## 5. Painting System

The painting system is responsible for visualizing coverage data in IDA's disassembly views. It's implemented through the `IDAPainter` class, which extends the abstract `DatabasePainter`.

### 5.1 Painting Components

Lighthouse uses several mechanisms to paint coverage information in IDA:

1. **Instruction Painting** - Colorizes individual instructions that have been executed
2. **Node Painting** - Colorizes entire basic blocks in the graph view
3. **HexRays Decompilation Painting** - Colorizes lines in the decompiler output

```mermaid
flowchart TB
    subgraph "Coverage Painting System"
        Director["CoverageDirector"]
        Painter["IDAPainter"]
        IDAHooks["InstructionPaintHooks"]
        HexRays["HexRays Callback"]
        
        Director -->|"Coverage Data"| Painter
        Painter -->|"Register"| IDAHooks
        Painter -->|"Register"| HexRays
        IDAHooks -->|"ev_get_bg_color()"| IDA["IDA Disassembly View"]
        HexRays -->|"hxe_text_ready"| Decompiler["Decompiler View"]
    end
```

Sources: [plugins/lighthouse/painting/ida_painter.py:118-184](), [plugins/lighthouse/painting/ida_painter.py:348-453]()

### 5.2 Instruction Painting

For instruction-level painting, Lighthouse uses two approaches:

1. **Direct Painting** - Sets address bits and node colors directly for instructions
2. **Streaming Painting** - Uses IDA processor hooks to color instructions on-the-fly as they're displayed

The streaming approach is preferred as it's more efficient, implemented through the `InstructionPaintHooks` class which hooks into IDA's `ev_get_bg_color` event.

Sources: [plugins/lighthouse/painting/ida_painter.py:169-196](), [plugins/lighthouse/painting/ida_painter.py:459-474]()

### 5.3 Node Painting

For node-level painting (basic blocks in the graph view), Lighthouse sets node info attributes to colorize entire blocks at once. This requires careful handling of shared nodes between functions.

Sources: [plugins/lighthouse/painting/ida_painter.py:198-326]()

### 5.4 HexRays Decompilation Painting

Lighthouse also provides colorization in the HexRays decompiler output. This is particularly challenging as there's no direct API mapping between decompiled lines and coverage data. Lighthouse builds these relationships by:

1. Extracting citem indexes from the decompilation text
2. Mapping these citems to their originating nodes
3. Colorizing lines based on whether their corresponding nodes were executed

Sources: [plugins/lighthouse/painting/ida_painter.py:348-453](), [plugins/lighthouse/util/disassembler/ida_api.py:428-594]()

## 6. Version Compatibility

Lighthouse maintains compatibility with different versions of IDA, implementing workarounds for known issues.

### 6.1 IDA Version Detection

The `IDACoreAPI` class initializes by detecting the running IDA version:

```python
def _init_version(self):
    # retrieve IDA's version #
    disassembler_version = idaapi.get_kernel_version()
    major, minor = map(int, disassembler_version.split("."))

    # save the version number components for later use
    self._version_major = major
    self._version_minor = minor
    self._version_patch = 0
```

This version information is used throughout the code to conditionally apply workarounds and ensure compatibility.

Sources: [plugins/lighthouse/util/disassembler/ida_api.py:69-78]()

### 6.2 Version-Specific Workarounds

Key version-specific accommodations include:

1. The MFF_NOWAIT workaround for IDA versions prior to 7.1
2. Different approaches to detecting the UI background color for theme compatibility
3. Handling differences in the HexRays API

Lighthouse explicitly warns users if they attempt to use it with IDA 6.x, which is no longer supported:

```python
if int(idaapi.get_kernel_version()[0]) < 7:
    idaapi.warning("Lighthouse has deprecated support for IDA 6, please upgrade.")
    raise ImportError
```

Sources: [plugins/lighthouse/util/disassembler/ida_api.py:12-14](), [plugins/lighthouse/painting/ida_painter.py:101-111]()

## 7. Summary

Lighthouse's IDA Pro integration provides a comprehensive system for visualizing and analyzing code coverage within IDA. Key components include:

1. The plugin architecture that conforms to IDA's requirements
2. Synchronization mechanisms for safely interacting with IDA's database
3. UI integration that adds menu entries and dockable widgets
4. A sophisticated painting system that visualizes coverage at instruction, node, and decompiler levels
5. Version-specific workarounds to ensure compatibility with different IDA releases

This integration enables users to load, analyze, and visualize code coverage data directly within their IDA Pro disassembly environment, enhancing their reverse engineering and vulnerability analysis workflows.

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/painting/binja_painter.py](plugins/lighthouse/painting/binja_painter.py)
- [plugins/lighthouse/util/disassembler/binja_api.py](plugins/lighthouse/util/disassembler/binja_api.py)
- [plugins/lighthouse/util/qt/shim.py](plugins/lighthouse/util/qt/shim.py)

</details>



This document explains how Lighthouse integrates with Binary Ninja to provide code coverage visualization capabilities. The Binary Ninja integration implements disassembler-specific functionality required by Lighthouse to interact with Binary Ninja's API, manage UI widgets, and visualize coverage data in the disassembly views. For information about the IDA Pro integration, see [IDA Pro Integration](#4.1).

## Integration Architecture

The Binary Ninja integration follows Lighthouse's abstraction model, implementing disassembler-specific interfaces to provide consistent functionality across supported platforms. The integration consists of several key components that bridge Lighthouse's core functionality with Binary Ninja's API.

```mermaid
graph TB
    subgraph "Lighthouse Core"
        Core["LighthouseCore"]
        Director["CoverageDirector"]
        Painter["DatabasePainter"]
    end
    
    subgraph "Binary Ninja Integration"
        BNCore["BinjaCoreAPI"] --> Core
        BNContext["BinjaContextAPI"] --> BNCore
        BNPainter["BinjaPainter"] --> Painter
        RenameHooks["RenameHooks"]
        DockableWidget["DockableWidget"]
    end
    
    subgraph "Binary Ninja API"
        BNAPI["Binary Ninja API"]
        BNCore --> BNAPI
        BNContext --> BNAPI
        BNPainter --> BNAPI
        RenameHooks --> BNAPI
        DockableWidget --> BNAPI
    end
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:78-192](), [plugins/lighthouse/painting/binja_painter.py:16-23]()

The Binary Ninja integration consists of these primary components:

1. **BinjaCoreAPI** - The core API interface that implements disassembler-agnostic operations for Binary Ninja
2. **BinjaContextAPI** - Provides context-specific operations for the active Binary Ninja view
3. **BinjaPainter** - Implements coverage painting functionality specific to Binary Ninja
4. **RenameHooks** - Provides notification hooks for detecting symbol changes
5. **DockableWidget** - Implements UI docking capabilities for Lighthouse widgets

## API and Threading Model

Binary Ninja has specific requirements for thread safety when accessing the database. Lighthouse's integration handles this through synchronization decorators that ensure operations are executed in the correct thread context.

```mermaid
sequenceDiagram
    participant MainThread as "Main Thread (UI)"
    participant BackgroundThread as "Background Thread"
    participant BN as "Binary Ninja Database"
    
    MainThread->>+BackgroundThread: execute_sync(function)
    Note over BackgroundThread: Safe database access
    BackgroundThread->>+BN: Perform database operation
    BN-->>-BackgroundThread: Result
    BackgroundThread-->>-MainThread: Return result
    
    MainThread->>MainThread: execute_ui(function)
    Note over MainThread: UI operations run directly in main thread
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:23-72](), [plugins/lighthouse/util/disassembler/binja_api.py:113-136]()

### Database Access Synchronization

Binary Ninja requires database operations to be performed in a background thread for safety. The `execute_sync` decorator ensures this by:

1. Checking if the function is already executing in a background thread
2. If in the main thread, creating a background task to safely execute the function
3. Waiting for the background task to complete and returning the result

```
def execute_sync(function):
    """
    Synchronize with the disassembler for safe database access.
    """
    # Implementation details in binja_api.py
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:23-72]()

### UI Operations Synchronization

Conversely, UI operations must be executed in the main thread. The `execute_ui` decorator ensures this by:

1. Checking if the function is already executing in the main thread
2. If in a background thread, scheduling the function to be executed in the main thread using Binary Ninja's API

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:113-136]()

## Qt Framework Compatibility

Binary Ninja has moved from PySide2 to PySide6 in newer versions. Lighthouse handles this compatibility through its Qt shim system, which automatically detects and adapts to the version of Qt used by Binary Ninja.

```mermaid
graph TB
    subgraph "Qt Compatibility Detection"
        Check["Version Check"]
        Check --> PySide2["PySide2 (Older Binary Ninja)"]
        Check --> PySide6["PySide6 (Newer Binary Ninja)"]
    end
    
    subgraph "Lighthouse UI"
        DockableWidget["DockableWidget"]
        QtWidgets["Qt Widgets"]
    end
    
    PySide2 --> DockableWidget
    PySide6 --> DockableWidget
    DockableWidget --> QtWidgets
```

Sources: [plugins/lighthouse/util/qt/shim.py:71-113]()

The Qt shim system:
1. Detects which version of Qt Binary Ninja is using
2. Imports the appropriate Qt bindings
3. Creates aliases and shims to ensure consistent API access throughout Lighthouse

## UI Integration

Lighthouse integrates with Binary Ninja's UI through dockable widgets and context handlers.

### Dockable Widgets

The `DockableWidget` class combines Qt's `QWidget` with Binary Ninja's `DockContextHandler` to create widgets that can be docked in the Binary Ninja interface.

```mermaid
graph TD
    subgraph "Lighthouse Dockable Widget"
        DockableWidget["DockableWidget"]
        QtWidget["QtWidgets.QWidget"]
        DockCtxHandler["DockContextHandler"]
        UIActionHandler["UIActionHandler"]
        
        QtWidget --> DockableWidget
        DockCtxHandler --> DockableWidget
        DockableWidget --> UIActionHandler
    end
    
    subgraph "Binary Ninja UI"
        DockHandler["DockHandler"]
        ViewFrame["ViewFrame"]
    end
    
    DockableWidget --> DockHandler
    DockableWidget --> ViewFrame
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:371-424]()

Key features of the dockable widget implementation:
- Tracks visibility per view frame
- Responds to visibility and view change notifications
- Manages Binary Ninja action handlers

## Coverage Visualization

The Binary Ninja-specific painting is implemented in the `BinjaPainter` class, which extends Lighthouse's abstract `DatabasePainter`.

```mermaid
graph TD
    subgraph "Coverage Visualization"
        Director["CoverageDirector"]
        DatabasePainter["DatabasePainter"]
        BinjaPainter["BinjaPainter"]
        
        DatabasePainter --> BinjaPainter
        Director --> BinjaPainter
    end
    
    subgraph "Binary Ninja API"
        HighlightColor["HighlightColor"]
        BasicBlock["Basic Block API"]
        Instruction["Instruction API"]
    end
    
    BinjaPainter --> HighlightColor
    BinjaPainter --> BasicBlock
    BinjaPainter --> Instruction
```

Sources: [plugins/lighthouse/painting/binja_painter.py:16-131]()

### Node Painting

The Binary Ninja painter uses Binary Ninja's API to highlight basic blocks (nodes) and instructions:

1. **Full Node Painting**: When an entire node is covered, the whole basic block is highlighted using Binary Ninja's node highlighting API
2. **Partial Node Painting**: When only some instructions in a node are covered, individual instructions are highlighted instead

```python
# For fully covered nodes
node.highlight = color

# For partially covered instructions
func.set_auto_instr_highlight(address, color)
```

Sources: [plugins/lighthouse/painting/binja_painter.py:62-98](), [plugins/lighthouse/painting/binja_painter.py:55-60]()

### Instruction Handling

Unlike IDA Pro, Binary Ninja's highlighting implementation makes individual instruction painting largely unnecessary. The `_paint_instructions` method is mostly a no-op, relying instead on node-level painting and partial instruction painting when needed.

Sources: [plugins/lighthouse/painting/binja_painter.py:36-38]()

## Context Information and Navigation

Binary Ninja integration provides context-aware functionality through the `BinjaContextAPI` class, including:

1. **Current Address Detection**: Retrieving the current address in the disassembly view
2. **Database Information**: Getting file paths, function information, and binary metadata
3. **Navigation**: Moving the view to specific addresses and functions
4. **Symbol Handling**: Managing function names and symbols

```mermaid
graph TD
    subgraph "Binary Ninja Context"
        BinjaContextAPI["BinjaContextAPI"]
        BinaryView["Binary View (bv)"]
        UIContext["UI Context"]
        ActionContext["Action Context"]
    end
    
    subgraph "Binary Ninja Functions"
        Navigate["navigate()"]
        GetFunctions["get_functions_containing()"]
        SetName["set_function_name()"]
    end
    
    BinjaContextAPI --> BinaryView
    BinjaContextAPI --> UIContext
    UIContext --> ActionContext
    BinjaContextAPI --> Navigate
    BinjaContextAPI --> GetFunctions
    BinjaContextAPI --> SetName
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:192-292](), [plugins/lighthouse/util/disassembler/binja_api.py:209-227]()

## Symbol Change Tracking

Lighthouse monitors function name changes through the `RenameHooks` class, which inherits from Binary Ninja's `BinaryDataNotification`.

```mermaid
graph TD
    subgraph "Symbol Change Tracking"
        RenameHooks["RenameHooks"]
        BinaryDataNotification["BinaryDataNotification"]
        SymbolAdded["symbol_added()"]
        SymbolUpdated["symbol_updated()"]
        SymbolRemoved["symbol_removed()"]
        NameChanged["name_changed()"]
    end
    
    BinaryDataNotification --> RenameHooks
    RenameHooks --> SymbolAdded
    RenameHooks --> SymbolUpdated
    RenameHooks --> SymbolRemoved
    SymbolAdded --> NameChanged
    SymbolUpdated --> NameChanged
    SymbolRemoved --> NameChanged
```

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:322-360]()

The hook system:
1. Registers for Binary Ninja symbol notifications
2. Detects when symbols are added, updated, or removed
3. Identifies when these changes relate to function symbols
4. Provides a callback mechanism for Lighthouse to update its coverage data accordingly

## Version Compatibility

The Binary Ninja integration includes version detection code to ensure compatibility with different versions of Binary Ninja. It extracts version information from Binary Ninja's API and maintains version components for compatibility checks.

Sources: [plugins/lighthouse/util/disassembler/binja_api.py:85-99]()

Binary Ninja has undergone significant changes in its Qt framework (from PySide2 to PySide6), which Lighthouse handles through its Qt compatibility layer.

Sources: [plugins/lighthouse/util/qt/shim.py:71-113]()

## Summary

The Binary Ninja integration provides a complete bridge between Lighthouse's core functionality and Binary Ninja's API. It handles:

1. Database access through thread-safe decorators
2. UI integration through dockable widgets
3. Coverage visualization using Binary Ninja's highlighting API
4. Context information and navigation
5. Symbol change tracking for coverage updates
6. Version compatibility across different Binary Ninja releases

The integration follows Lighthouse's abstract interfaces, allowing the core functionality to remain disassembler-agnostic while providing all the necessary Binary Ninja-specific implementations.

---

# Page: Coverage Collection

# Coverage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coverage/README.md](coverage/README.md)
- [screenshots/overview.gif](screenshots/overview.gif)
- [screenshots/themes.png](screenshots/themes.png)
- [screenshots/xref.gif](screenshots/xref.gif)

</details>



This page provides an overview of the different methods for collecting code coverage data that can be used with Lighthouse. Coverage collection is the process of generating data that records which parts of a program were executed during runtime, which Lighthouse then visualizes in your disassembler.

For information about how Lighthouse processes and maps this coverage data to your binary, see [Coverage Mapping](#3.3).

## Coverage Collection Workflow

Coverage collection is typically performed outside of the Lighthouse plugin. The general workflow involves:

1. Selecting a coverage collection tool (DynamoRIO, Intel PIN, Frida)
2. Executing your target application with the instrumentation tool
3. Collecting the resulting coverage data file
4. Loading the coverage file into Lighthouse for visualization and analysis

```mermaid
flowchart TB
    subgraph "Target Application"
        BinaryExec["Executable Binary"]
    end
    
    subgraph "Coverage Collection Tools"
        DRcov["DynamoRIO drcov"]
        PinTool["Intel PIN Tool"]
        FridaTool["Frida Script"]
    end
    
    subgraph "Coverage Files"
        DrcovFile["drcov.log File"]
        ModoffFile["Module+Offset File"]
        AddrFile["Address Trace File"]
    end
    
    subgraph "Lighthouse Plugin"
        CoverageReader["CoverageReader"]
        Director["CoverageDirector"]
    end
    
    BinaryExec --> DRcov
    BinaryExec --> PinTool
    BinaryExec --> FridaTool
    
    DRcov --> DrcovFile
    PinTool --> DrcovFile
    FridaTool --> DrcovFile
    
    DrcovFile --> CoverageReader
    ModoffFile --> CoverageReader
    AddrFile --> CoverageReader
    
    CoverageReader --> Director
```

Sources: [coverage/README.md:1-39]()

## Coverage Collection Tools

Lighthouse supports multiple methods for collecting code coverage data. Each method has its own advantages and is suitable for different scenarios.

### DynamoRIO

DynamoRIO is a powerful runtime code manipulation system that can be used to collect code coverage using its `drcov` module.

**Example usage:**
```
..\DynamoRIO-Windows-7.0.0-RC1\bin64\drrun.exe -t drcov -- boombox.exe
```

This command will execute `boombox.exe` with DynamoRIO's coverage tool, producing a `.log` file that can be loaded into Lighthouse.

Sources: [coverage/README.md:7-15]()

### Intel PIN Tool

Intel PIN is a dynamic binary instrumentation framework that allows for collecting coverage data. Lighthouse includes a custom pintool contributed by Agustin Gianni.

**Example usage:**
```
pin.exe -t CodeCoverage64.dll -- boombox.exe
```

Pre-compiled binaries for Windows are available on the project's releases page. For macOS and Linux, users need to compile the pintool themselves following the instructions provided with the tool.

Sources: [coverage/README.md:17-27]()

### Frida (Experimental)

Frida provides a dynamic instrumentation toolkit that works across multiple platforms, including mobile devices. Lighthouse offers experimental support for Frida-based code coverage via a custom script.

**Example usage:**
```
sudo python frida-drcov.py bb-bench
```

This approach is particularly useful for mobile applications or cases where other instrumentation methods may not be applicable.

Sources: [coverage/README.md:29-37]()

## Supported Coverage Formats

Lighthouse can load coverage data in several formats, offering flexibility in how you collect and process coverage information.

```mermaid
flowchart TB
    subgraph "Coverage File Formats"
        Drcov["drcov Format"]
        ModOff["Module+Offset Format"]
        AddrTrace["Address Trace Format"]
        Custom["Custom Format"]
    end
    
    subgraph "Parser Components"
        DrcovParser["DrcovParser"]
        ModOffParser["ModOffParser"]
        AddrParser["AddrParser"]
        CustomParser["Custom Parser"]
    end
    
    subgraph "Lighthouse Core"
        CoverageFile["CoverageFile Base Class"]
        Reader["CoverageReader"]
        Director["CoverageDirector"]
    end
    
    Drcov --> DrcovParser
    ModOff --> ModOffParser
    AddrTrace --> AddrParser
    Custom --> CustomParser
    
    DrcovParser --> CoverageFile
    ModOffParser --> CoverageFile
    AddrParser --> CoverageFile
    CustomParser --> CoverageFile
    
    CoverageFile --> Reader
    Reader --> Director
```

### drcov Format

This is the native format produced by DynamoRIO's drcov module, Intel PIN tool, and the Frida script included with Lighthouse. It's a binary format that efficiently stores coverage information.

### Module+Offset Format

A simple, human-readable text format that specifies coverage by module name and offset:

```
boombox+3a06
boombox+3a09
boombox+3a0f
boombox+3a15
...
```

Each line represents an executed instruction or basic block, naming the module (e.g., `boombox.exe`) and a relative offset from the image base. This format is recommended for its simplicity and readability.

### Address Trace Format

A straightforward format that lists absolute addresses:

```
0x14000419c
0x1400041a0
0x1400045dc
0x1400045e1
0x1400045e2
...
```

These can be either instruction addresses or basic block addresses. The main requirement is that addresses in the trace must match the address space within the disassembler database. Addresses that cannot be mapped to a function in the database are discarded.

### Custom Trace Formats

For specialized needs, you can create a custom coverage format by subclassing Lighthouse's `CoverageFile` parser interface and placing your parser in the `parsers` folder.

Sources: [coverage/README.md:39-80]()

## Coverage Data Processing Flow

When a coverage file is loaded into Lighthouse, it goes through several stages of processing before being visualized in the disassembler.

```mermaid
sequenceDiagram
    participant User
    participant CoverageReader as "CoverageReader"
    participant CoverageDirector as "CoverageDirector"
    participant DatabaseMetadata as "DatabaseMetadata"
    participant Painter as "DatabasePainter"
    
    User->>CoverageReader: Load coverage file
    CoverageReader->>CoverageReader: Parse coverage data
    CoverageReader->>CoverageDirector: Forward parsed data
    CoverageDirector->>DatabaseMetadata: Get binary metadata
    DatabaseMetadata->>CoverageDirector: Return function/block info
    CoverageDirector->>CoverageDirector: Map coverage to binary
    CoverageDirector->>Painter: Signal coverage ready
    Painter->>User: Visualize coverage in disassembler
```

The process involves:

1. **Loading**: The user loads a coverage file into Lighthouse.
2. **Parsing**: The `CoverageReader` parses the file according to its format.
3. **Mapping**: The `CoverageDirector` maps the coverage data to functions and basic blocks in the binary using `DatabaseMetadata`.
4. **Visualization**: The `DatabasePainter` component visualizes the coverage in the disassembler.

This integration allows you to see exactly which parts of your binary were executed during the coverage collection process.

Sources: [coverage/README.md:1-80]()

## Integration with Lighthouse

The coverage data collection tools output files that are directly compatible with Lighthouse. After collecting coverage data, you can:

1. Open your binary in IDA Pro or Binary Ninja
2. Use Lighthouse to load the coverage file(s)
3. Analyze the coverage data through Lighthouse's various visualization and analysis features

This integration provides a seamless workflow from coverage collection to analysis, helping you understand your binary's runtime behavior.

Sources: [coverage/README.md:3-5]()

## Best Practices

When collecting coverage data for use with Lighthouse:

- Choose the appropriate collection tool based on your target platform and requirements
- For simple scenarios, DynamoRIO is often the easiest starting point
- Use the Module+Offset format when creating custom coverage collection tools, as it's the most readable and flexible
- Ensure that the binary being analyzed in the disassembler is the same one that was executed during coverage collection
- For complex or custom scenarios, consider extending Lighthouse's parser system

Following these practices will help ensure that your coverage data is correctly collected and interpreted by Lighthouse.

Sources: [coverage/README.md:1-80]()

---

# Page: Coverage File Formats

# Coverage File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coverage/README.md](coverage/README.md)
- [screenshots/overview.gif](screenshots/overview.gif)
- [screenshots/themes.png](screenshots/themes.png)
- [screenshots/xref.gif](screenshots/xref.gif)

</details>



This page documents the various code coverage file formats supported by Lighthouse, explaining how they are structured and how coverage data is parsed from these formats. For information on how to collect coverage data using specific tools, see [Coverage Collection](#5).

## Overview of Coverage Formats

Lighthouse supports several coverage file formats, providing flexibility in how coverage data can be collected and imported. These formats serve as the interface between external instrumentation tools that collect coverage data and the Lighthouse plugin that visualizes and analyzes it.

The following diagram shows how coverage data flows from collection tools to the Lighthouse plugin:

```mermaid
graph LR
    subgraph "Coverage Collection Tools"
        drcov["DynamoRIO drcov"]
        pin["Intel PIN Tool"]
        frida["Frida Tool"]
        custom["Custom Tools"]
    end
    
    subgraph "Coverage Files"
        drcovFile["drcov Format (.log)"]
        modoffFile["Module+Offset Format (.log)"]
        addrFile["Address Trace Format (.log)"]
        customFile["Custom Format (.log)"]
    end
    
    subgraph "Lighthouse Parser System"
        CoverageFile["CoverageFile (Base Class)"]
        DrcovData["DrcovData"]
        ModoffData["ModoffData"]
        FlatData["FlatData"]
        CustomData["Custom Parser"]
    end
    
    drcov --> drcovFile
    pin --> drcovFile
    frida --> drcovFile
    custom --> modoffFile
    custom --> addrFile
    custom --> customFile
    
    drcovFile --> DrcovData
    modoffFile --> ModoffData
    addrFile --> FlatData
    customFile --> CustomData
    
    DrcovData --> CoverageFile
    ModoffData --> CoverageFile
    FlatData --> CoverageFile
    CustomData --> CoverageFile
```

Sources: [coverage/README.md:3-6]()

## Supported Coverage Formats

Lighthouse supports the following coverage file formats:

### DynamoRIO drcov Format

The drcov format is produced by DynamoRIO's code coverage module. It's a binary format that contains module information and basic block execution data. This is the primary format supported by Lighthouse and can be generated by DynamoRIO, Intel PIN (using the custom pintool), and Frida (using the provided script).

```mermaid
graph TB
    subgraph "drcov Format Structure"
        header["Header Section"]
        modules["Module Table"]
        bbs["Basic Block Table"]
    end
    
    header --> modules
    modules --> bbs
    
    subgraph "Header Details"
        version["Version Information"]
        flavor["Flavor (e.g., 'drcov')"]
        modulecount["Module Count"]
        bbcount["Basic Block Count"]
    end
    
    subgraph "Module Table Entry"
        modid["Module ID"]
        modsize["Module Size"]
        modpath["Module Path"]
        modbase["Module Base Address"]
        modchecksum["Module Checksum"]
    end
    
    subgraph "Basic Block Entry"
        bbstart["Start Address"]
        bbsize["Size"]
        bbmodid["Module ID"]
    end
    
    header --> version
    header --> flavor
    header --> modulecount
    header --> bbcount
    
    modules --> modid
    modules --> modsize
    modules --> modpath
    modules --> modbase
    modules --> modchecksum
    
    bbs --> bbstart
    bbs --> bbsize
    bbs --> bbmodid
```

Sources: [coverage/README.md:7-15]()

### Module + Offset (modoff) Format

The Module + Offset format is a simple, human-readable text format. Each line represents an executed instruction or basic block and contains the module name and a relative offset from the module's base address.

Example:
```
boombox+3a06
boombox+3a09
boombox+3a0f
boombox+3a15
```

This format is particularly useful due to its simplicity and readability. It can easily be generated by custom instrumentation tools.

Sources: [coverage/README.md:43-57]()

### Address Trace Format

The Address Trace format is the most primitive coverage format supported by Lighthouse. It consists of a list of absolute addresses that were executed during program execution.

Example:
```
0x14000419c
0x1400041a0
0x1400045dc
0x1400045e1
0x1400045e2
```

These addresses can represent either instruction addresses or basic block addresses. The main limitation of this format is that the addresses must match the address space within the disassembler database. If an address cannot be mapped to a function in the database, it will be discarded.

Sources: [coverage/README.md:59-74]()

## Parser Hierarchy

Lighthouse implements a parser system to handle these different coverage formats. The following diagram shows the relationship between the different parser classes:

```mermaid
classDiagram
    class CoverageFile {
        <<abstract>>
        +Symbol name
        +Metadata metadata
        +Coverage coverage
        +parse()
        +get_addresses()
        +get_coverage_stats()
    }
    
    class DrcovData {
        +parse_drcov_header()
        +parse_drcov_modules()
        +parse_drcov_bbs()
        +map_drcov_bbs_to_coverage()
    }
    
    class ModoffData {
        +parse_modoff_lines()
        +map_modoff_to_coverage()
    }
    
    class FlatData {
        +parse_address_lines()
        +map_addresses_to_coverage()
    }
    
    CoverageFile <|-- DrcovData
    CoverageFile <|-- ModoffData
    CoverageFile <|-- FlatData
```

Sources: [coverage/README.md:76-79]()

## Custom Coverage Formats

Lighthouse allows users to implement support for custom coverage formats by subclassing the `CoverageFile` parser interface. To add a custom parser:

1. Create a new class that inherits from `CoverageFile`
2. Implement the required parsing methods
3. Place the parser in the `parsers` folder

This flexibility enables users to integrate Lighthouse with any coverage collection tool, regardless of the output format.

The following table summarizes the key aspects of each supported format:

| Format | Description | Pros | Cons |
|--------|-------------|------|------|
| DynamoRIO drcov | Binary format with module info and basic blocks | Comprehensive, widely supported | More complex |
| Module + Offset | Text format with module name and offset | Simple, human-readable | Less detailed |
| Address Trace | Raw list of absolute addresses | Simplest format | Addresses must match DB exactly |
| Custom | User-defined format | Flexible, adaptable | Requires parser implementation |

Sources: [coverage/README.md:76-79]()

## Coverage Data Flow

The following diagram illustrates how coverage data flows through the Lighthouse system, from the coverage file to visualization in the disassembler:

```mermaid
sequenceDiagram
    participant User
    participant CoverageFile as "CoverageFile Parser"
    participant Director as "CoverageDirector"
    participant Metadata as "DatabaseMetadata"
    participant Coverage as "DatabaseCoverage"
    participant Painter as "DatabasePainter"
    participant Disassembler as "Disassembler View"
    
    User->>CoverageFile: Load coverage file
    CoverageFile->>CoverageFile: Parse coverage format
    CoverageFile->>Director: Provide parsed coverage data
    Director->>Metadata: Request database metadata
    Metadata->>Director: Return function/block info
    Director->>Director: Map coverage to database
    Director->>Coverage: Create database coverage object
    Director->>Painter: Signal coverage switched
    Painter->>Disassembler: Paint coverage visualization
```

This diagram shows the process from loading a coverage file to visualizing the coverage in the disassembler. The `CoverageFile` parser is responsible for reading and interpreting the coverage data from the file. The `CoverageDirector` then maps this data to the database using metadata from the disassembler, creating a `DatabaseCoverage` object. Finally, the `DatabasePainter` visualizes the coverage in the disassembler view.

Sources: [coverage/README.md:3-6]()

## Coverage File Selection and Loading

When loading coverage files, Lighthouse automatically detects the appropriate parser based on the file's content. Users can load coverage files through the Lighthouse UI or programmatically through the API.

The typical workflow for using coverage files with Lighthouse is:

1. Collect coverage data using DynamoRIO, Intel PIN, Frida, or a custom tool
2. Save the coverage data in one of the supported formats
3. Load the coverage file into Lighthouse
4. Analyze and visualize the coverage in the disassembler

For detailed information on collecting coverage using specific tools, refer to:
- [Intel PIN Tool](#5.2)
- [Frida Coverage Tool](#5.3)

Sources: [coverage/README.md:3-6](), [coverage/README.md:17-37]()

---

# Page: Intel PIN Tool

# Intel PIN Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coverage/pin/CodeCoverage.cpp](coverage/pin/CodeCoverage.cpp)
- [coverage/pin/ImageManager.cpp](coverage/pin/ImageManager.cpp)
- [coverage/pin/README.md](coverage/pin/README.md)

</details>



## Purpose and Scope

This document describes the Intel PIN Tool included in the Lighthouse repository, which is used to collect code coverage data from binaries. The tool runs on top of the Intel PIN Dynamic Binary Instrumentation (DBI) framework and generates coverage data in a format compatible with Lighthouse. For information about other coverage collection methods, see [Coverage Collection](#5) and [Coverage File Formats](#5.1).

## Overview

The CodeCoverage pintool is specifically designed to instrument binaries at runtime and record which basic blocks are executed. It produces output in the drcov format, which can be directly loaded into Lighthouse for visualization and analysis.

```mermaid
graph TD
    subgraph "CodeCoverage PIN Tool"
        PIN["Intel PIN Framework"]
        Tool["CodeCoverage Pintool"]
        ImgMgr["ImageManager"]
        ThreadData["ThreadData Storage"]
        TraceFile["TraceFile"]
    end
    
    subgraph "Runtime Process"
        TargetBinary["Target Binary"]
        Modules["Loaded Modules"]
    end
    
    subgraph "Output"
        CoverageFile["trace.log (drcov format)"]
    end
    
    PIN --> Tool
    Tool --> ImgMgr
    Tool --> ThreadData
    Tool --> TraceFile
    
    TargetBinary --> Modules
    PIN --> |"Instruments"| TargetBinary
    Tool --> |"Collects coverage from"| Modules
    TraceFile --> |"Writes"| CoverageFile
    CoverageFile --> |"Import into"| Lighthouse["Lighthouse Plugin"]
```

Sources: [coverage/pin/README.md:1-5](), [coverage/pin/CodeCoverage.cpp:261-309]()

## Architecture

The CodeCoverage pintool consists of several key components that work together to collect and record code coverage data:

```mermaid
classDiagram
    class ToolContext {
        +ImageManager* m_images
        +TraceFile* m_trace
        +vector~LoadedImage~ m_loaded_images
        +set~THREADID~ m_seen_threads
        +vector~ThreadData*~ m_terminated_threads
        +bool m_tracing_enabled
        +TLS_KEY m_tls_key
        +GetThreadLocalData()
        +setThreadLocalData()
    }
    
    class ThreadData {
        +unordered_map~ADDRINT, uint16_t~ m_blocks
    }
    
    class ImageManager {
        +set~LoadedImage~ images
        +set~string~ whitelist
        +addImage()
        +removeImage()
        +addWhiteListedImage()
        +isWhiteListed()
        +isInterestingAddress()
    }
    
    class LoadedImage {
        +string name_
        +ADDRINT low_
        +ADDRINT high_
    }
    
    class TraceFile {
        +write_string()
        +write_binary()
    }
    
    ToolContext "1" -- "1" ImageManager: contains
    ToolContext "1" -- "1" TraceFile: contains
    ToolContext "1" -- "*" ThreadData: manages
    ImageManager "1" -- "*" LoadedImage: tracks
```

Sources: [coverage/pin/CodeCoverage.cpp:47-92](), [coverage/pin/ImageManager.cpp:1-75]()

### Key Components

1. **ToolContext**: The central component that holds all the pintool's state, including references to the image manager, trace file, and thread data.

2. **ThreadData**: Per-thread storage of executed basic blocks to avoid locking overhead.

3. **ImageManager**: Manages information about loaded modules and determines which ones to instrument based on the whitelist.

4. **TraceFile**: Handles writing the coverage data to the output file in drcov format.

Sources: [coverage/pin/CodeCoverage.cpp:47-92]()

## Compilation

The pintool must be compiled for the specific platform and architecture on which it will be used.

### MacOS and Linux

```bash
# Location of this repo / pintool source
cd ~/lighthouse/coverage/pin

# Location where you extracted Pin
export PIN_ROOT=~/pin
export PATH=$PATH:$PIN_ROOT
make
make TARGET=ia32
```

The compiled binaries will be placed in:
- `obj-intel32/CodeCoverage.so` (Linux) or `obj-intel32/CodeCoverage.dylib` (MacOS)
- `obj-intel64/CodeCoverage.so` (Linux) or `obj-intel64/CodeCoverage.dylib` (MacOS)

### Windows

For Windows, you must have Visual Studio installed (2015 or newer).

**32-bit Pintool:**
```batch
REM Set up environment for 32-bit compilation
"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsall.bat" x86

REM Navigate to pintool source
cd C:\Users\user\lighthouse\coverage\pin

REM Set PIN_ROOT to your Pin installation
set PIN_ROOT=C:\pin
set PATH=%PATH%;%PIN_ROOT%
build-x86.bat
```

**64-bit Pintool:**
```batch
REM Set up environment for 64-bit compilation
"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsall.bat" x86_amd64

REM Navigate to pintool source
cd C:\Users\user\lighthouse\coverage\pin

REM Set PIN_ROOT to your Pin installation
set PIN_ROOT=C:\pin
set PATH=%PATH%;%PIN_ROOT%
build-x64.bat
```

The resulting binaries will be:
- `CodeCoverage.dll` (32-bit)
- `CodeCoverage64.dll` (64-bit)

Sources: [coverage/pin/README.md:8-80]()

## Usage

Using the pintool involves supplying it to the PIN framework when launching the target binary:

```bash
pin -t obj-intel64/CodeCoverage.dylib -- ./target_binary
```

This command will:
1. Launch PIN with the CodeCoverage pintool
2. Instrument and run the specified target binary
3. Create a `trace.log` file in the current directory when the binary completes execution

Sources: [coverage/pin/README.md:82-102]()

## Module Whitelisting

By default, the pintool instruments all loaded modules, which can lead to performance issues and excessive data collection. To focus on specific modules, you can use the `-w` flag to whitelist modules:

```bash
pin -t obj-intel64/CodeCoverage.dylib -w module_name -- ./target_binary
```

You can specify multiple modules by providing multiple `-w` arguments:

```bash
pin -t obj-intel64/CodeCoverage.dylib -w module1 -w module2 -- ./target_binary
```

When modules are whitelisted, the pintool only instruments and collects coverage data for those specific modules, improving performance and reducing the output file size.

Sources: [coverage/pin/README.md:104-129](), [coverage/pin/CodeCoverage.cpp:275-288]()

## Internal Operation

The following diagram shows the execution flow of the CodeCoverage pintool:

```mermaid
sequenceDiagram
    participant User
    participant PIN as "Intel PIN"
    participant Tool as "CodeCoverage Tool"
    participant Target as "Target Binary"
    participant TLS as "Thread-Local Storage"
    participant Trace as "Trace File"
    
    User->>PIN: Launch with pintool
    PIN->>Tool: Initialize
    Tool->>Tool: Register event handlers
    PIN->>Target: Load and begin execution
    
    alt Module Loading
        Target->>PIN: Load module
        PIN->>Tool: OnImageLoad()
        Tool->>Tool: Track loaded module
        alt Module is whitelisted
            Tool->>Tool: Enable tracing for module
        end
    end
    
    alt Thread Creation
        Target->>PIN: Create new thread
        PIN->>Tool: OnThreadStart()
        Tool->>TLS: Create new ThreadData
    end
    
    alt Basic Block Execution
        Target->>PIN: Execute basic block
        PIN->>Tool: OnTrace()
        alt Block in whitelisted module
            Tool->>TLS: Record block in thread's m_blocks
        end
    end
    
    alt Thread Termination
        Target->>PIN: Terminate thread
        PIN->>Tool: OnThreadFini()
        Tool->>Tool: Save thread's coverage data
    end
    
    Target->>PIN: Program exit
    PIN->>Tool: OnFini()
    Tool->>Trace: Write module table
    Tool->>Trace: Write basic block table
    Tool->>User: Return with trace.log file
```

Sources: [coverage/pin/CodeCoverage.cpp:94-262]()

### Key Event Handlers

The pintool registers several event handlers with PIN to intercept key events:

1. **OnThreadStart**: Creates a new `ThreadData` structure for each thread to store its executed basic blocks.
   [coverage/pin/CodeCoverage.cpp:94-107]()

2. **OnThreadFini**: Handles thread termination by saving the thread's coverage data.
   [coverage/pin/CodeCoverage.cpp:109-123]()

3. **OnImageLoad**: Tracks loaded modules and determines if they should be instrumented based on whitelisting.
   [coverage/pin/CodeCoverage.cpp:125-151]()

4. **OnImageUnload**: Removes modules from tracking when they are unloaded.
   [coverage/pin/CodeCoverage.cpp:153-158]()

5. **OnBasicBlockHit**: Records when a basic block is executed and removes its instrumentation to avoid overhead on subsequent executions.
   [coverage/pin/CodeCoverage.cpp:160-167]()

6. **OnTrace**: Instruments traces (sequences of basic blocks) that haven't been executed yet.
   [coverage/pin/CodeCoverage.cpp:169-205]()

7. **OnFini**: Writes all the collected coverage data to the trace file when the program exits.
   [coverage/pin/CodeCoverage.cpp:207-262]()

Sources: [coverage/pin/CodeCoverage.cpp:94-262]()

## Output Format

The pintool generates output in the drcov format (version 2), which consists of:

1. A header section with version information
2. A module table listing all loaded modules
3. A basic block table containing all executed basic blocks

Example header:
```
DRCOV VERSION: 2
DRCOV FLAVOR: drcov
Module Table: version 2, count <number_of_modules>
Columns: id, base, end, entry, checksum, timestamp, path
```

Example module table entry:
```
0, 0x10000000, 0x10001000, 0x0000000000000000, 0x00000000, 0x00000000, module_name.exe
```

The basic block table is binary data with the following structure for each entry:

| Field | Type | Description |
|-------|------|-------------|
| start | uint32_t | Offset from module base address |
| size | uint16_t | Size of the basic block |
| id | uint16_t | Module ID (index in module table) |

Sources: [coverage/pin/CodeCoverage.cpp:207-262]()

## Integration with Lighthouse

The generated trace.log file can be directly loaded into Lighthouse through the "Load Coverage File(s)" option in IDA Pro or Binary Ninja. Lighthouse will parse the drcov format and map the coverage data to the loaded binary, allowing you to visualize and analyze which functions and basic blocks were executed.

Sources: [coverage/pin/README.md:1-5]()

---

# Page: Frida Coverage Tool

# Frida Coverage Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coverage/frida/README.md](coverage/frida/README.md)
- [coverage/frida/frida-drcov.py](coverage/frida/frida-drcov.py)
- [screenshots/context_menu.gif](screenshots/context_menu.gif)

</details>



## Purpose and Scope

The Frida Coverage Tool is a specialized utility for collecting code coverage data from running applications using the [Frida](https://www.frida.re/) Dynamic Binary Instrumentation toolkit. This document explains how to use the Frida-based coverage collector to generate coverage data in a format compatible with Lighthouse. The tool is particularly effective for mobile platforms such as iOS and Android, where other coverage collection methods may not be available. For information about other coverage collection methods, see [Intel PIN Tool](#5.2) and [Coverage File Formats](#5.1).

Sources: [coverage/frida/README.md:1-5]()

## Architecture

The Frida Coverage Tool consists of a Python script (`frida-drcov.py`) that injects a JavaScript payload into a target process. The system works by tracking basic block execution and converting that data into the DRcov format that Lighthouse understands.

```mermaid
graph TB
    subgraph "User Environment"
        User["User"]
        Script["frida-drcov.py"]
        CoverageFile["DRcov Coverage File"]
    end
    
    subgraph "Target Device"
        Process["Target Process"]
        subgraph "Frida Components"
            JSPayload["JavaScript Payload"]
            Stalker["Frida Stalker API"]
        end
    end
    
    User --> |"Run with process name/PID"| Script
    Script --> |"Attach via Frida API"| Process
    Script --> |"Inject"| JSPayload
    JSPayload --> |"Use"| Stalker
    Stalker --> |"Trace execution"| Process
    JSPayload --> |"Send module map\nand block data"| Script
    Script --> |"Write"| CoverageFile
    CoverageFile --> |"Import into"| Lighthouse["Lighthouse Plugin"]
```

The responsibilities are divided between the Python script and the JavaScript payload:

**Python Script:**
- Attaches to the target process
- Manages module information
- Deduplicates coverage blocks
- Formats and writes the final DRcov file

**JavaScript Payload:**
- Enumerates process modules and sends the module map
- Sets up the Frida Stalker to trace thread execution
- Collects and parses basic block execution events
- Converts execution events to DRcov format
- Sends block data back to Python

Sources: [coverage/frida/frida-drcov.py:12-27](), [coverage/frida/frida-drcov.py:30-167]()

## Installation

To use the Frida Coverage Tool, you must first install Frida:

```
sudo pip install frida
```

No additional installation is needed for the `frida-drcov.py` script itself as it's bundled with Lighthouse.

Sources: [coverage/frida/README.md:9-15]()

## Usage

### Basic Usage

The basic command to collect coverage from a process:

```
python frida-drcov.py <process name | pid>
```

By default, coverage data is written to `frida-cov.log` in the current directory. The process can be targeted either by name or process ID.

Sources: [coverage/frida/README.md:17-23](), [coverage/frida/frida-drcov.py:263-279]()

### Example Workflow

```
$ sudo python frida-drcov.py bb-bench
[+] Got module info
Starting to stalk threads...
Stalking thread 775
Done stalking threads.
[*] Now collecting info, control-D to terminate....
[*] Detaching, this might take a second... # ^d
[+] Detached. Got 320 basic blocks.
[*] Formatting coverage and saving...
[!] Done
$ ls -lh frida-cov.log  # This file can be loaded into Lighthouse
```

Sources: [coverage/frida/README.md:25-40]()

### Command Line Options

The script provides several command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| `target` | Target process name or PID (required) | - |
| `-o, --outfile` | Output coverage file path | `frida-cov.log` |
| `-w, --whitelist-modules` | Module(s) to trace (can be specified multiple times) | All modules |
| `-t, --thread-id` | Thread ID(s) to trace (can be specified multiple times) | All threads |
| `-D, --device` | Select a device by ID | `local` |

Sources: [coverage/frida/frida-drcov.py:263-279](), [coverage/frida/README.md:42-46]()

## Advanced Features

### Module Whitelisting

To reduce overhead and focus on specific modules of interest, you can use the `-w` flag:

```
python frida-drcov.py -w libfoo -w libbaz foo
```

This example traces only the modules `libfoo` and `libbaz` within the process named `foo`.

Sources: [coverage/frida/README.md:48-56](), [coverage/frida/frida-drcov.py:305-307]()

### Thread Targeting

For multi-threaded applications, tracing all threads can significantly impact performance. You can target specific threads using the `-t` flag:

```
python frida-drcov.py -t 543 -t 678 foo
```

This traces only threads with IDs `543` and `678` in the process named `foo`.

Sources: [coverage/frida/README.md:58-68](), [coverage/frida/frida-drcov.py:309-312]()

## Data Flow and Processing

The following diagram shows how coverage data flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant PythonScript as "frida-drcov.py"
    participant FridaAPI as "Frida API"
    participant JS as "JS Payload"
    participant Process as "Target Process"
    
    User->>PythonScript: Execute with target process
    PythonScript->>FridaAPI: Attach to target
    FridaAPI->>Process: Inject JS payload
    
    JS->>JS: Make module maps
    JS->>PythonScript: Send module information
    PythonScript->>PythonScript: populate_modules()
    
    JS->>JS: Set up Stalker.follow()
    JS->>Process: Instrument threads
    Process->>JS: Execute code, generate events
    JS->>JS: Parse events with Stalker.parse()
    JS->>JS: Convert to DRcov with drcov_bbs()
    JS->>PythonScript: Send block data
    PythonScript->>PythonScript: populate_bbs()
    
    User->>PythonScript: Terminate (Ctrl+C/D)
    PythonScript->>PythonScript: create_header()
    PythonScript->>PythonScript: create_coverage()
    PythonScript->>PythonScript: save_coverage()
    PythonScript->>User: Write DRcov file
```

1. When launched, the script attaches to the specified process and injects the JavaScript payload
2. The JS payload enumerates process modules and applies any specified filtering
3. It sets up Frida's Stalker API to trace execution on specified threads
4. As code executes, the Stalker collects basic block events
5. These events are processed into DRcov-compatible format and sent to Python
6. Python deduplicates blocks and accumulates them in memory
7. Upon termination, Python formats the module map and blocks into a DRcov file

Sources: [coverage/frida/frida-drcov.py:168-262](), [coverage/frida/frida-drcov.py:30-167]()

## DRcov Format Details

The coverage data is saved in the DRcov format compatible with Lighthouse. The format consists of:

1. A header with version information
2. A module table listing all modules with their base addresses
3. A basic block table containing all the traced blocks

Example of the DRcov header format:

```
DRCOV VERSION: 2
DRCOV FLAVOR: frida
Module Table: version 2, count <number_of_modules>
Columns: id, base, end, entry, checksum, timestamp, path
...module entries...
BB Table: <number_of_blocks> bbs
...binary block data...
```

Each basic block entry in the DRcov format is a binary 8-byte structure:
- 4 bytes: block start offset from module base
- 2 bytes: block size
- 2 bytes: module ID

Sources: [coverage/frida/frida-drcov.py:210-235](), [coverage/frida/frida-drcov.py:79-86]()

## Limitations

- The tool is labeled as a prototype and may have limitations or bugs
- Thread creation after attaching is not captured (only existing threads are instrumented)
- Performance can be affected significantly when tracing many modules or threads
- Self-modifying code is not handled well (as noted in the code comments)

Sources: [coverage/frida/README.md:5-7](), [coverage/frida/frida-drcov.py:130-132](), [coverage/frida/frida-drcov.py:135-142]()

## Integration with Lighthouse

The output of the Frida Coverage Tool (`frida-cov.log` by default) can be directly loaded into Lighthouse using the "Load Coverage File(s)" option. Once loaded, Lighthouse will map the coverage data onto the disassembled binary, allowing you to visualize which parts of the code were executed.

This tool complements the other coverage collection methods in Lighthouse, providing an option particularly suited for mobile platforms such as iOS and Android.

Sources: [coverage/frida/README.md:1-4]()

---

# Page: Thread Management

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/ui/coverage_overview.py](plugins/lighthouse/ui/coverage_overview.py)
- [plugins/lighthouse/util/qt/util.py](plugins/lighthouse/util/qt/util.py)
- [plugins/lighthouse/util/qt/waitbox.py](plugins/lighthouse/util/qt/waitbox.py)

</details>



## Purpose and Scope

This document explains how Lighthouse manages threading, particularly focusing on UI operations that require special handling to maintain responsiveness while performing potentially time-consuming operations. The thread management system ensures that the plugin operates smoothly within IDA Pro and Binary Ninja without blocking the UI or causing instability.

## Overview

Lighthouse operates in a multi-threaded environment where both background operations and UI interactions must coexist without interfering with each other. Since both IDA Pro and Binary Ninja have specific requirements for thread safety, especially regarding UI operations, Lighthouse implements a robust thread management system that ensures operations execute on the appropriate thread.

```mermaid
graph TD
    subgraph "Thread Management System"
        QMainthread["QMainthread"]
        ThreadUtilities["Thread Utilities"]
        UIDecorators["UI Decorators"]
        WaitBox["WaitBox"]
    end
    
    subgraph "Application Components"
        CoverageDirector["CoverageDirector"]
        UI["UI Components"]
        Painters["Database Painters"]
    end
    
    QMainthread -->|"execute()/execute_fast()"| UI
    ThreadUtilities -->|"await_future()/await_lock()"| CoverageDirector
    UIDecorators -->|"@disassembler.execute_ui"| UI
    WaitBox -->|"User feedback"| UI
    
    UI -->|"Requests"| QMainthread
    CoverageDirector -->|"Long operations"| ThreadUtilities
```

**Thread Management System Overview**

Sources: [plugins/lighthouse/util/qt/util.py:291-368](), [plugins/lighthouse/util/qt/util.py:206-289]()

## Main Thread Communication

At the core of Lighthouse's thread management is the `QMainthread` class, which provides safe execution of code on the main Qt thread.

### QMainthread Architecture

```mermaid
classDiagram
    class QMainthread {
        -_lock: threading.Lock
        -_fast_refs: list
        -_result_queue: queue.Queue
        +toMainthread: pyqtSignal
        +toMainthreadFast: pyqtSignal
        +execute(function)
        +execute_fast(function)
        -_execute_with_result(function)
        -_execute_fast(function)
    }
    
    QMainthread --> "QtCore.QObject"
    
    note for QMainthread "Singleton instance created at\nmodule initialization"
```

**QMainthread Class Architecture**

Sources: [plugins/lighthouse/util/qt/util.py:291-368]()

### Main Thread Execution Flow

The QMainthread class provides two primary methods for executing code on the main thread:

1. `execute()`: Runs a function on the main thread and waits for its return value
2. `execute_fast()`: Runs a function on the main thread without waiting for completion

```mermaid
sequenceDiagram
    participant BG as Background Thread
    participant QM as QMainthread
    participant MT as Main Thread
    
    BG->>QM: execute(function)
    
    alt is_mainthread()
        QM->>QM: Execute function directly
        QM-->>BG: Return result
    else background thread
        QM->>QM: Acquire lock
        QM->>MT: toMainthread.emit(function)
        MT->>MT: _execute_with_result(function)
        MT->>QM: Put result in queue
        QM->>QM: Get result from queue
        QM-->>BG: Return result
    end
    
    BG->>QM: execute_fast(function)
    QM->>QM: Store function reference
    QM->>MT: toMainthreadFast.emit(function)
    MT->>MT: _execute_fast(function)
    MT->>MT: Execute function
    MT->>QM: Remove function reference
    Note over BG: Continues execution<br>without waiting
```

**QMainthread Execution Flow**

Sources: [plugins/lighthouse/util/qt/util.py:301-366]()

## Asynchronous Utilities

Lighthouse provides utility functions to handle asynchronous operations without blocking the main thread, which is crucial for maintaining UI responsiveness.

### await_future and await_lock

These functions allow waiting for thread results or locks without completely blocking the UI:

- `await_future()`: Waits for a queue (future) message to arrive
- `await_lock()`: Waits for a lock to become available

Both functions periodically yield execution to allow other events (including UI updates) to be processed.

```mermaid
flowchart TD
    Start["Wait for result/lock"] --> CheckA["Check if available"]
    CheckA --> |"Available"| End["Return result/lock"]
    CheckA --> |"Not available"| Sleep["Sleep briefly"]
    Sleep --> CheckB["Is main thread?"]
    CheckB --> |"Yes"| FlushEvents["flush_qt_events()"]
    FlushEvents --> CheckA
    CheckB --> |"No"| CheckA
    
    subgraph "Main Thread Safety"
        FlushEvents
    end
```

**Asynchronous Wait Pattern**

Sources: [plugins/lighthouse/util/qt/util.py:206-289]()

## UI Thread Execution

To ensure UI operations happen on the main thread, Lighthouse uses the `@disassembler.execute_ui` decorator on methods that update UI components.

### UI Update Pattern

```mermaid
sequenceDiagram
    participant Director as CoverageDirector
    participant Overview as CoverageOverview
    participant Model as CoverageTableModel
    participant Shell as ComposingShell
    participant ComboBox as CoverageComboBox
    
    Director->>Overview: refreshed signal
    activate Overview
    Note over Overview: @disassembler.execute_ui<br>decorator ensures<br>execution on UI thread
    Overview->>Model: refresh()
    Overview->>Shell: refresh()
    Overview->>ComboBox: refresh()
    deactivate Overview
```

**UI Update Execution Flow**

Sources: [plugins/lighthouse/ui/coverage_overview.py:226-244]()

## User Feedback During Operations

For operations that might take time to complete, Lighthouse provides the `WaitBox` class to give users visual feedback.

### WaitBox Components

```mermaid
classDiagram
    class WaitBox {
        -_text: str
        -_title: str
        -_abort: function
        +set_text(text)
        +show(modal)
        -_ui_init()
        -_ui_layout()
    }
    
    WaitBox --> "QtWidgets.QDialog"
```

**WaitBox Class Architecture**

Sources: [plugins/lighthouse/util/qt/waitbox.py:11-102]()

### Event Pipeline Flushing

During operations, the Qt event pipeline needs to be flushed to maintain UI responsiveness:

```mermaid
sequenceDiagram
    participant Op as Operation
    participant WB as WaitBox
    participant QApp as QtCoreApplication
    
    Op->>WB: set_text(new_status)
    WB->>WB: Update text label
    WB->>QApp: processEvents()
    Note over QApp: Processes pending UI events<br>to keep interface responsive
```

**Event Processing During Operations**

Sources: [plugins/lighthouse/util/qt/waitbox.py:29-36](), [plugins/lighthouse/util/qt/util.py:43-48]()

## Thread Safety in Widget Lifecycle

Lighthouse uses event filters to ensure thread safety during widget lifecycle events, particularly when widgets are created, destroyed, or shown.

```mermaid
classDiagram
    class EventProxy {
        -_target: weakref.proxy
        -_first_hit: bool
        +eventFilter(source, event)
    }
    
    EventProxy --> "QtCore.QObject"
    EventProxy -- "CoverageOverview"
    
    note for EventProxy "Handles widget lifecycle events\nsuch as creation, destruction, and visibility"
```

**Widget Event Lifecycle Management**

Sources: [plugins/lighthouse/ui/coverage_overview.py:252-364]()

## Integration with Coverage Overview

The thread management system is particularly important for the Coverage Overview widget, which needs to refresh data without freezing the UI.

```mermaid
sequenceDiagram
    participant Director as CoverageDirector
    participant Overview as CoverageOverview
    participant UI as "UI Thread"
    participant BG as "Background Thread"
    
    Director->>Overview: refreshed signal
    Overview->>UI: @disassembler.execute_ui
    UI->>Overview: refresh()
    Overview->>BG: Potentially heavy operations
    BG->>UI: QMainthread.execute()
    UI->>Overview: UI updates
```

**Coverage Overview Thread Interaction**

Sources: [plugins/lighthouse/ui/coverage_overview.py:226-244]()

## Best Practices for Thread Management

When working with the Lighthouse codebase, follow these thread management best practices:

1. Use `QMainthread.execute()` for operations that need to run on the main thread
2. Use `QMainthread.execute_fast()` for fire-and-forget operations on the main thread
3. Use `await_future()` and `await_lock()` when waiting for thread results without blocking the UI
4. Apply the `@disassembler.execute_ui` decorator to methods that update UI components
5. Use `WaitBox` for providing user feedback during long-running operations
6. Call `flush_qt_events()` periodically during long operations to keep the UI responsive

Sources: [plugins/lighthouse/util/qt/util.py:291-368](), [plugins/lighthouse/util/qt/util.py:206-289](), [plugins/lighthouse/ui/coverage_overview.py:226-244]()