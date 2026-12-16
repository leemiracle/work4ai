<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · extra page Plugin Structure · fetched 2026-11-16 -->

# Plugin Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/names.cc](ida/names.cc)
- [ida/names.h](ida/names.h)
- [start_ui.cc](start_ui.cc)
- [start_ui.h](start_ui.h)

</details>



This page describes the internal structure of the BinDiff IDA Pro plugin, detailing its components and their interactions. The plugin integrates BinDiff's binary diffing capabilities into IDA Pro, allowing users to perform binary comparisons directly from the IDA interface. For information about the UI components of the plugin, see [UI Components](#3.1.2).

## Overview

The BinDiff IDA Pro plugin consists of a main plugin class that handles initialization, user commands, and interaction with both IDA Pro and the Java-based UI. The plugin provides functionality to compare the currently loaded binary with another binary, visualize differences, and manage diffing results.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        IDAPlugins["IDA Plugin Interface"]
    end
    
    subgraph "BinDiff IDA Plugin"
        Plugin["Plugin Class<br>(main_plugin.h)"]
        Results["Results Class<br>(results.h)"]
        Names["Names Module<br>(names.h)"]
    end
    
    subgraph "External Components"
        JavaUI["Java UI<br>(bindiff.jar)"]
        BinExport["BinExport Format"]
        DiffEngine["BinDiff Core Engine"]
    end
    
    IDA --> IDAPlugins
    IDAPlugins --> Plugin
    Plugin --> Results
    Plugin --> Names
    Plugin --> JavaUI
    Plugin --> BinExport
    Plugin --> DiffEngine
```

Sources: [ida/main_plugin.h:27-74](), [ida/names.h:15-32]()

## Plugin Class Structure

The core of the IDA Pro plugin is the `Plugin` class, which inherits from `binexport::IdaPlugin<Plugin>` template class. This class encapsulates all the functionality needed to interact with IDA Pro and the BinDiff system.

```mermaid
classDiagram
    class IdaPlugin {
        +virtual bool Init()
        +virtual bool Run(size_t argument)
        +virtual void Terminate()
    }
    
    class Plugin {
        -bool init_done_
        -bool alsologtostderr_
        -std::string log_filename_
        -std::unique_ptr~Results~ results_
        
        +Results* results()
        +bool alsologtostderr()
        +const std::string& log_filename()
        
        +absl::Status ClearResults()
        +bool LoadResults()
        +void ShowResults(ResultFlags flags)
        +void VisualDiff(uint32_t index, bool call_graph_diff)
        +bool DiscardResults(DiscardResultsKind kind)
        
        +bool Init()
        +void InitActions()
        +void InitMenus()
        +bool Run(size_t argument)
        +void Terminate()
        +void TermMenus()
    }
    
    IdaPlugin <|-- Plugin
```

Sources: [ida/main_plugin.h:27-74]()

### Key Plugin Components

The Plugin class contains the following key components and methods:

1. **Results Management**:
   - `results_`: A member variable holding a pointer to the current diffing results
   - `ClearResults()`: Clears the current results 
   - `LoadResults()`: Loads diffing results from a file
   - `ShowResults()`: Displays diffing results in the UI
   - `DiscardResults()`: Handles discarding results with optional save prompt

2. **UI Interaction**:
   - `InitActions()`: Initializes plugin actions
   - `InitMenus()`: Initializes plugin menus
   - `TermMenus()`: Cleans up menus on termination

3. **Diffing Operations**:
   - `VisualDiff()`: Launches visual diffing for a specific function

4. **Plugin Lifecycle**:
   - `Init()`: Initializes the plugin
   - `Run()`: Executes the plugin with a given argument
   - `Terminate()`: Cleans up resources when the plugin terminates

Sources: [ida/main_plugin.h:27-74]()

## Plugin Initialization and Execution Flow

The plugin follows a standard IDA Pro plugin lifecycle with initialization, execution, and termination phases.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "Plugin Class"
    participant Menus as "IDA Menus"
    participant DiffEngine as "BinDiff Engine"
    participant JavaUI as "Java UI"
    
    IDA->>Plugin: Load Plugin
    Plugin->>Plugin: Init()
    Plugin->>Menus: InitMenus()
    Plugin->>Plugin: InitActions()
    
    IDA->>Plugin: User Action (Run)
    Plugin->>DiffEngine: Perform Diff
    DiffEngine-->>Plugin: Return Results
    Plugin->>Plugin: Store Results
    
    IDA->>Plugin: Show Results
    Plugin->>JavaUI: StartUiWithOptions()
    
    IDA->>Plugin: Unload Plugin
    Plugin->>Plugin: Terminate()
    Plugin->>Menus: TermMenus()
```

Sources: [ida/main_plugin.h:60-68](), [start_ui.h:54-58](), [start_ui.cc:85-174]()

## Integration with Java UI

The plugin communicates with the Java-based UI component of BinDiff through the `StartUiWithOptions` function, which launches the Java UI with specific parameters.

```mermaid
graph TD
    subgraph "IDA Plugin"
        Plugin["Plugin Class"]
        VisualDiff["VisualDiff Method"]
        ShowResults["ShowResults Method"]
    end
    
    subgraph "UI Launcher"
        StartUI["StartUiWithOptions"]
        JavaHome["GetJavaHomeDir"]
        MemSize["GetPhysicalMemSize"]
    end
    
    subgraph "Java UI"
        JavaBinary["Java Binary (java/javaw)"]
        BindiffJar["bindiff.jar"]
    end
    
    Plugin --> VisualDiff
    Plugin --> ShowResults
    VisualDiff --> StartUI
    ShowResults --> StartUI
    StartUI --> JavaHome
    StartUI --> MemSize
    StartUI --> JavaBinary
    JavaBinary --> BindiffJar
```

Sources: [start_ui.h:26-52](), [start_ui.cc:85-174]()

### UI Launch Configuration

The `StartUiOptions` structure allows configuration of several parameters for the Java UI:

| Parameter | Description |
|-----------|-------------|
| `java_binary` | Path to the Java executable |
| `java_vm_options` | Additional Java VM options |
| `max_heap_size_mb` | Maximum heap size in MB (defaults to 75% of physical memory) |
| `bindiff_dir` | Directory where BinDiff is installed |

Sources: [start_ui.h:26-52](), [start_ui.cc:85-174]()

## Name and Comment Handling

The plugin includes functionality for retrieving line comments from IDA Pro through the `names.h` and `names.cc` modules. This is used for transferring comments between binaries during diffing operations.

```mermaid
graph TD
    subgraph "Name Handling Module"
        GetLineComment["GetLineComment"]
        GetLineComments["GetLineComments"]
        LineComment["LineComment Enum<br>(kAnterior, kPosterior)"]
    end
    
    subgraph "IDA SDK"
        GetExtraCmt["get_extra_cmt"]
    end
    
    GetLineComments --> GetLineComment
    GetLineComment --> GetExtraCmt
```

Sources: [ida/names.h:24-28](), [ida/names.cc:32-59]()

## Plugin Results Handling

The plugin maintains a `Results` object that contains information about the current diffing session. This includes:

- Matched functions between the primary and secondary binaries
- Statistical information about the matching process
- References to unmatched functions in both binaries

The `ResultFlags` enum controls what elements are displayed when showing results:

```
kResultsShowMatched = 1 << 0
kResultsShowStatistics = 1 << 1
kResultsShowPrimaryUnmatched = 1 << 2
kResultsShowSecondaryUnmatched = 1 << 3
kResultsShowAll = 0xffffffff
```

Sources: [ida/main_plugin.h:29-35]()

## Plugin Lifecycle Integration with IDA Pro

The plugin integrates with IDA Pro through the standard plugin interface, implementing the required lifecycle methods:

1. **Init**: Called when IDA Pro loads the plugin. The plugin initializes its internal state, registers menus and actions.
2. **Run**: Called when the user activates the plugin. Handles the actual diffing operations.
3. **Terminate**: Called when IDA Pro unloads the plugin. Cleans up resources.

This standard interface is implemented through the `binexport::IdaPlugin<Plugin>` template class, which provides the base functionality for IDA Pro plugins.

Sources: [ida/main_plugin.h:60-68]()

---

