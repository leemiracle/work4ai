<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [main_portable.cc](main_portable.cc)

</details>



This page provides an overview of the different ways users can interact with BinDiff. BinDiff offers three distinct user interfaces, each designed for different workflows and usage scenarios. For information about the core diffing engine used by these interfaces, see [Core Components](#2).

## Overview of User Interfaces

BinDiff provides three primary user interfaces:

1. **IDA Pro Plugin**: An integrated plugin for IDA Pro that allows binary diffing directly within the IDA environment
2. **Standalone Java UI**: A rich graphical interface for visualizing and exploring diff results
3. **Command-line Interface**: A non-interactive interface for batch processing and automation

These interfaces work together to provide a comprehensive binary diffing solution for different use cases.

### Interface Architecture

```mermaid
flowchart TB
    subgraph "User Interfaces"
        IDA["IDA Pro Plugin<br>(ida/main_plugin.cc)"]
        CLI["Command Line Interface<br>(main_portable.cc)"]
        JavaUI["Java UI<br>(java/ui/src/main/java/com/google/security/zynamics/bindiff)"]
    end

    subgraph "Core Diffing Engine"
        Differ["BinDiff Engine<br>(differ.cc)"]
        Database["Database Writer<br>(database_writer.cc)"]
    end

    IDA -- "Invokes" --> Differ
    CLI -- "Invokes" --> Differ
    
    IDA -- "Sends results<br>via TCP socket" --> JavaUI
    CLI -- "Can launch" --> JavaUI
    
    Differ -- "Writes results to" --> Database
    JavaUI -- "Reads from" --> Database
```

Sources: 
- [ida/main_plugin.cc:262-309]()
- [main_portable.cc:566-572]()
- [ida/visual_diff.cc:122-150]()

## IDA Pro Plugin Interface

The IDA Pro plugin allows users to perform binary diffing directly within the IDA Pro disassembler environment. It provides a seamless integration with IDA's interface and workflows.

### Plugin Functionality

The IDA plugin provides the following key capabilities:

- Diff the currently loaded binary against another one
- Load and save diff results
- Port comments and symbols between binaries
- Visualize matches through the Java UI
- Manage function matches

### Plugin Structure

```mermaid
classDiagram
    class Plugin {
        +Results* results()
        +ShowResults(ResultFlags)
        +VisualDiff(index, call_graph_diff)
        +DiscardResults(DiscardResultsKind)
        +ClearResults()
        +LoadResults()
        +Init()
        +Run()
    }

    class Results {
        +StatisticDescription GetStatisticDescription()
        +MatchDescription GetMatchDescription()
        +UnmatchedDescription GetUnmatchedDescription()
        +PrepareVisualDiff()
        +PortComments()
        +IncrementalDiff()
    }

    class ChooserInterfaces {
        +MatchedFunctionsChooser
        +UnmatchedFunctionsChooserPrimary 
        +UnmatchedFunctionsChooserSecondary
        +StatisticsChooser
    }

    Plugin --> Results : owns
    Plugin --> ChooserInterfaces : displays
```

Sources:
- [ida/main_plugin.h:27-74]()
- [ida/main_plugin.cc:278-404]()
- [ida/results.h:44-201]()

### UI Components

The plugin adds multiple views to IDA Pro to display diff results:

| Component | Purpose |
|-----------|---------|
| Matched Functions View | Shows functions that match between the two binaries |
| Unmatched Functions View (Primary) | Shows functions in the primary binary without matches |
| Unmatched Functions View (Secondary) | Shows functions in the secondary binary without matches |
| Statistics View | Shows statistical information about the diff |

The plugin also integrates with IDA's menu system, adding entries under a "BinDiff" menu.

Sources:
- [ida/main_plugin.cc:385-404]()
- [ida/matched_functions_chooser.cc]()
- [ida/unmatched_functions_chooser.cc]()
- [ida/statistics_chooser.cc]()

### Visual Diffing

When performing a visual diff, the plugin communicates with the Java UI through a TCP socket:

1. The plugin prepares the diff data
2. It sends a message to the Java UI (or launches it if not running)
3. The Java UI loads the diff database and displays the visual diff

```mermaid
sequenceDiagram
    participant User
    participant IDAPlugin as "IDA Plugin<br>(ida/main_plugin.cc)"
    participant Socket as "Socket Communication<br>(ida/visual_diff.cc)"
    participant JavaUI as "Java UI<br>(BinDiff.java)"
    
    User->>IDAPlugin: Request Visual Diff
    IDAPlugin->>IDAPlugin: PrepareVisualDiff()
    IDAPlugin->>Socket: SendGuiMessage()
    
    alt Java UI running
        Socket->>JavaUI: Send diff request via TCP
    else Java UI not running
        Socket->>JavaUI: Launch Java UI
        Socket->>JavaUI: Send diff request via TCP
    end
    
    JavaUI->>JavaUI: Load and display diff
    JavaUI-->>User: Show visual diff view
```

Sources:
- [ida/main_plugin.cc:278-309]()
- [ida/visual_diff.cc:61-150]()

## Standalone Java UI

The Java UI provides rich visualization capabilities for exploring binary diffs. It can be launched independently or through the IDA plugin.

### UI Architecture

```mermaid
classDiagram
    class BinDiff {
        +main()
        +isDesktopIntegrationDone()
        +applyLoggingChanges()
    }
    
    class MainWindow {
        +Controller controller
        +updateTitle()
        +getController()
    }
    
    class SocketServer {
        +listenForConnections()
        +processRequest()
    }
    
    class WorkspaceTabPanel {
        +showDiffResults()
        +manageDiffs()
    }
    
    class ViewTabPanel {
        +displayGraphicalDiff()
        +navigateFunctions()
    }
    
    BinDiff --> MainWindow : creates
    MainWindow --> WorkspaceTabPanel : contains
    MainWindow --> ViewTabPanel : contains
    BinDiff --> SocketServer : initializes
    SocketServer --> WorkspaceTabPanel : sends requests to
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-91]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

### Key Components

The Java UI consists of several key components:

1. **Main Window**: The primary application window
2. **Workspace Panel**: For managing diff workspaces and results
3. **View Panel**: For visualizing the differences between functions
4. **Socket Server**: For receiving requests from the IDA plugin

### Menu Structure

The UI includes several menus:

| Menu | Purpose |
|------|---------|
| File/Workspace | Managing workspaces and diff results |
| Edit | Copy, paste, and editing operations |
| View | Control view options and layouts |
| Help | Access documentation and support |

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java:42-183]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java:30-91]()

### Configuration Options

The Java UI offers extensive configuration options, including:

- General settings (IDA directory, workspace directory)
- Theme settings (UI font, code font)
- Logging options (log to file, log to console)

```mermaid
flowchart TD
    subgraph "Java UI Configuration System"
        Config["Config Class<br>(loads/saves settings)"]
        BinDiffConfig["BinDiffConfig<br>(access to settings)"]
        Settings["Settings Dialog<br>(UI for changing settings)"]
    end
    
    subgraph "Configuration Categories"
        General["General Settings<br>(directories, UI behavior)"]
        Theme["Theme Settings<br>(fonts, colors)"]
        Logging["Logging Settings<br>(verbosity, destinations)"]
    end
    
    Config --> BinDiffConfig : provides
    BinDiffConfig --> General : contains
    BinDiffConfig --> Theme : contains
    BinDiffConfig --> Logging : contains
    Settings --> BinDiffConfig : modifies
    
    User --> Settings : interacts with
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java:36-152]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java:31-127]()

## Command-Line Interface

The command-line interface (CLI) provides a non-interactive way to use BinDiff, suitable for batch processing and automation.

### Usage and Options

The CLI accepts various options and arguments:

```
Usage: bindiff [OPTION] DIRECTORY
  or:  bindiff [OPTION] PRIMARY SECONDARY
  or:  bindiff [OPTION] --primary=PRIMARY [--secondary=SECONDARY]
  or:  bindiff --ui [UIOPTION...]
```

Key options include:

| Option | Description |
|--------|-------------|
| `--primary` | Primary input file or directory for batch mode |
| `--secondary` | Secondary input file (optional) |
| `--output_dir` | Output directory (defaults to current directory) |
| `--output_format` | Output format(s): log, bin[ary], or none |
| `--ui` | Launch the BinDiff UI |
| `--config` | Specify config file name |

Sources:
- [main_portable.cc:508-518]()
- [main_portable.cc:72-89]()

### Batch Processing

The CLI supports batch processing of multiple files:

```mermaid
flowchart TD
    Input["Input Directory<br>(--primary)"] --> FileCollection["Collect Input Files<br>(BinExport or IDB files)"]
    
    FileCollection --> ExportIDBs["Export IDB files<br>(if present)"]
    FileCollection --> CreatePairs["Create Diff Pairs"]
    
    ExportIDBs --> DiffThreads["Create Diff Threads<br>(parallel processing)"]
    CreatePairs --> DiffThreads
    
    DiffThreads --> WriteResults["Write Results<br>(based on output_format)"]
    
    WriteResults --> LogOutput["Log Output<br>(results.log)"]
    WriteResults --> BinaryOutput["Binary Output<br>(*.BinDiff)"]
```

Sources:
- [main_portable.cc:346-430]()
- [main_portable.cc:169-319]()

### Output Formats

The CLI supports multiple output formats:

1. **Binary format** (`bin`): Creates a BinDiff database file (default)
2. **Log format** (`log`): Creates a human-readable text log
3. **None**: Performs the diff without writing to disk

The binary format can be loaded by the IDA plugin or Java UI for further analysis.

Sources:
- [main_portable.cc:75-81]()
- [main_portable.cc:273-297]()

## Interface Integration

The three interfaces are designed to work together, forming an integrated system for binary diffing and analysis.

### Integration Workflow

```mermaid
flowchart LR
    subgraph "Starting Points"
        IDA["IDA Pro Plugin"]
        CLI["Command Line"]
        Java["Java UI Standalone"]
    end

    subgraph "Processing"
        CoreEngine["BinDiff Engine<br>(differ.cc)"]
        Database["BinDiff Database<br>(*.BinDiff file)"]
    end

    subgraph "Visualization"
        JavaUI["Java UI<br>(Visual Diff View)"]
    end

    IDA -- "Direct diffing" --> CoreEngine
    CLI -- "Batch diffing" --> CoreEngine
    
    CoreEngine -- "Writes results" --> Database
    
    IDA -- "Visual diff request" --> JavaUI
    CLI -- "Launch with --ui" --> JavaUI
    Java -- "Open diff file" --> JavaUI
    
    Database -- "Load diff" --> JavaUI
```

Sources:
- [ida/main_plugin.cc:278-309]()
- [main_portable.cc:566-572]()
- [ida/visual_diff.cc:122-150]()

### Communication Mechanisms

The interfaces communicate through several mechanisms:

1. **File-based communication**: Through the BinDiff database files
2. **Socket communication**: Between the IDA plugin and Java UI
3. **Process launch**: The CLI or IDA plugin can launch the Java UI

Sources:
- [ida/visual_diff.cc:61-150]()
- [main_portable.cc:566-572]()

### Typical Workflows

Common workflows include:

1. **IDA-centric**: Use the IDA plugin to diff binaries, then visualize in the Java UI
2. **Batch processing**: Use the CLI to process multiple binaries, then review in the Java UI
3. **Standalone analysis**: Use the Java UI to open previously created diff files

Each interface serves a specific purpose while integrating with the others to provide a complete binary diffing solution.

Sources:
- [ida/main_plugin.cc:142-877]()
- [main_portable.cc:506-777]()

---

