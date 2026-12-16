<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · extra page UI Components · fetched 2026-11-16 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/matched_functions_chooser.cc](ida/matched_functions_chooser.cc)
- [ida/matched_functions_chooser.h](ida/matched_functions_chooser.h)
- [ida/statistics_chooser.cc](ida/statistics_chooser.cc)
- [ida/statistics_chooser.h](ida/statistics_chooser.h)
- [ida/unmatched_functions_chooser.cc](ida/unmatched_functions_chooser.cc)
- [ida/unmatched_functions_chooser.h](ida/unmatched_functions_chooser.h)
- [match_colors.cc](match_colors.cc)
- [start_ui.cc](start_ui.cc)
- [start_ui.h](start_ui.h)
- [statistics.h](statistics.h)

</details>



This document describes the user interface components of the BinDiff IDA Pro plugin. It covers the various UI elements that allow users to interact with BinDiff functionality from within IDA Pro, including the different chooser views, available actions, and visual elements. For information about the standalone Java UI, see [Java UI](#3.2).

## Overview of UI Components

The BinDiff IDA Pro plugin provides several UI components to visualize and interact with binary diffing results. These components are integrated into IDA Pro's interface and follow IDA's UI conventions.

```mermaid
graph TD
    subgraph "BinDiff IDA Plugin UI Components"
        Plugin["Plugin<br>(Main Controller)"]
        MatchedChooser["MatchedFunctionsChooser<br>(Display matched functions)"]
        UnmatchedPrimary["UnmatchedFunctionsChooserPrimary<br>(Functions only in primary)"]
        UnmatchedSecondary["UnmatchedFunctionsChooserSecondary<br>(Functions only in secondary)"]
        Statistics["StatisticsChooser<br>(Diff statistics)"]
        VisualDiff["Visual Diff<br>(Flow graph comparison)"]
    end

    Plugin --> MatchedChooser
    Plugin --> UnmatchedPrimary
    Plugin --> UnmatchedSecondary
    Plugin --> Statistics
    Plugin --> VisualDiff

    subgraph "Actions"
        Delete["DeleteMatchesAction"]
        ViewCall["ViewCallGraphAction"]
        ViewFlow["ViewFlowGraphsAction"]
        Import["ImportSymbolsCommentsAction"]
        ImportExt["ImportSymbolsCommentsExternalAction"]
        Confirm["ConfirmMatchesAction"]
        CopyPrimary["CopyPrimaryAddressAction"]
        CopySecondary["CopySecondaryAddressAction"]
    end

    MatchedChooser --> Delete
    MatchedChooser --> ViewCall
    MatchedChooser --> ViewFlow
    MatchedChooser --> Import
    MatchedChooser --> ImportExt
    MatchedChooser --> Confirm
    MatchedChooser --> CopyPrimary
    MatchedChooser --> CopySecondary
```

Sources: [ida/main_plugin.h:26-74](), [ida/matched_functions_chooser.h:31-90](), [ida/unmatched_functions_chooser.h:99-142](), [ida/statistics_chooser.h:27-42]()

## Core UI Choosers

The BinDiff IDA plugin primarily uses IDA's chooser interface (list views) to display diffing results. There are four main chooser types:

1. **Matched Functions Chooser**: Displays functions that match between the primary and secondary binaries
2. **Primary Unmatched Functions Chooser**: Shows functions in the primary binary without matches
3. **Secondary Unmatched Functions Chooser**: Shows functions in the secondary binary without matches
4. **Statistics Chooser**: Displays statistical information about the binary comparison

These choosers are instantiated when a BinDiff result is loaded and provide the main interface for users to explore diffing results.

```mermaid
classDiagram
    class Plugin {
        +results_: Results*
        +Init()
        +Run(size_t)
        +ClearResults()
        +LoadResults()
        +ShowResults(ResultFlags)
        +VisualDiff(uint32_t, bool)
    }
    
    class Results {
        +GetNumMatches()
        +GetMatchDescription(size_t)
        +GetNumUnmatchedPrimary()
        +GetNumUnmatchedSecondary()
        +GetNumStatistics()
        +GetStatisticDescription(size_t)
    }
    
    class MatchedFunctionsChooser {
        +get_count()
        +get_row()
        +get_ea(size_t)
        +Refresh()
        +Close()
    }
    
    class UnmatchedFunctionsChooserPrimary {
        +get_count()
        +get_row()
        +get_ea(size_t)
        +Refresh()
        +Close()
    }
    
    class UnmatchedFunctionsChooserSecondary {
        +get_count()
        +get_row()
        +Refresh()
        +Close()
    }
    
    class StatisticsChooser {
        +get_count()
        +get_row()
        +Refresh()
        +Close()
    }
    
    Plugin "1" -- "1" Results : contains
    Plugin "1" -- "1" MatchedFunctionsChooser : displays
    Plugin "1" -- "1" UnmatchedFunctionsChooserPrimary : displays
    Plugin "1" -- "1" UnmatchedFunctionsChooserSecondary : displays
    Plugin "1" -- "1" StatisticsChooser : displays
    Results -- MatchedFunctionsChooser : provides data
    Results -- UnmatchedFunctionsChooserPrimary : provides data
    Results -- UnmatchedFunctionsChooserSecondary : provides data
    Results -- StatisticsChooser : provides data
```

Sources: [ida/main_plugin.h:47-56](), [ida/matched_functions_chooser.cc:66-172](), [ida/unmatched_functions_chooser.cc:45-86](), [ida/statistics_chooser.cc:25-42]()

## Matched Functions Chooser

The Matched Functions Chooser displays functions that have been matched between the primary and secondary binaries. It is the main UI component where users can see similarities between two binaries.

### Columns and Data Display

The Matched Functions Chooser displays the following columns:

| Column | Description |
|--------|-------------|
| Similarity | The similarity score (0.0-1.0) between the matched functions |
| Confidence | The confidence level (0.0-1.0) of the match |
| Change | The type of change detected (IDENTICAL, CHANGED, etc.) |
| EA Primary | Address of the function in the primary binary |
| Name Primary | Name of the function in the primary binary |
| EA Secondary | Address of the function in the secondary binary |
| Name Secondary | Name of the function in the secondary binary |
| Comments Ported | Indicator if comments have been ported ("X" if yes) |
| Algorithm | The algorithm that determined the match |
| Matched Basic Blocks | Number of matched basic blocks |
| Basic Blocks Primary | Total basic blocks in primary function |
| Basic Blocks Secondary | Total basic blocks in secondary function |
| Matched Instructions | Number of matched instructions |
| Instructions Primary | Total instructions in primary function |
| Instructions Secondary | Total instructions in secondary function |
| Matched Edges | Number of matched control flow edges |
| Edges Primary | Total edges in primary function |
| Edges Secondary | Total edges in secondary function |

Each row represents one function match. Matched functions are color-coded based on their similarity score, making it easy to identify high-confidence matches at a glance.

Sources: [ida/matched_functions_chooser.h:49-76](), [ida/matched_functions_chooser.cc:120-147]()

### Color Coding

The Matched Functions Chooser uses color coding to visually represent match similarity:

- High similarity matches appear in green shades
- Medium similarity matches appear in yellow/orange shades
- Low similarity matches appear in red shades
- Manual matches have a distinct color (typically purple)

The color scheme comes from the configured theme and uses a color ramp to represent the similarity spectrum from 0.0 to 1.0.

```mermaid
flowchart LR
    subgraph "Similarity Color Coding"
        direction LR
        S0["0.0<br>Low Similarity"] --- S3["0.3"] --- S5["0.5"] --- S7["0.7"] --- S10["1.0<br>High Similarity"]
        M["Manual Match"]
    end
```

Sources: [match_colors.cc:57-90]()

### Available Actions

The Matched Functions Chooser provides several contextual actions through its popup menu:

| Action | Description |
|--------|-------------|
| Delete match(es) | Removes the selected match(es) |
| View context in call graphs | Shows the selected functions in their call graph context |
| View flow graphs | Opens the visual diff view to compare function flow graphs |
| Import symbols/comments | Imports symbols and comments from secondary to primary |
| Import symbols/comments as external library | Imports as external library references |
| Confirm match(es) | Marks selected matches as manually confirmed |
| Copy primary address | Copies the primary function address to clipboard |
| Copy secondary address | Copies the secondary function address to clipboard |

Double-clicking on a row navigates to the primary function's address in the IDA view.

Sources: [ida/matched_functions_chooser.h:91-186](), [ida/matched_functions_chooser.cc:91-108]()

## Unmatched Functions Choosers

BinDiff provides two separate choosers for displaying unmatched functions:

1. **Primary Unmatched Functions Chooser**: Shows functions in the primary binary that don't have matches in the secondary binary
2. **Secondary Unmatched Functions Chooser**: Shows functions in the secondary binary that don't have matches in the primary binary

### Columns and Data Display

Both unmatched functions choosers display the following columns:

| Column | Description |
|--------|-------------|
| EA | Address of the function |
| Name | Name of the function |
| Basic Blocks | Number of basic blocks in the function |
| Instructions | Number of instructions in the function |
| Edges | Number of control flow edges in the function |

Sources: [ida/unmatched_functions_chooser.h:29-38](), [ida/unmatched_functions_chooser.cc:33-41]()

### Available Actions

The unmatched functions choosers provide the following actions:

- **Copy address**: Copies the function address to clipboard
- **Add match**: Opens a dialog to manually create a match with a function from the other binary

There are also modal versions of these choosers (`UnmatchedFunctionsAddMatchChooserPrimary` and `UnmatchedFunctionsAddMatchChooserSecondary`) that appear when a user wants to create a manual match.

Sources: [ida/unmatched_functions_chooser.h:103-107](), [ida/unmatched_functions_chooser.h:127-130]()

## Statistics Chooser

The Statistics Chooser provides a simple two-column view displaying various metrics about the binary comparison:

| Column | Description |
|--------|-------------|
| Name | The name of the statistic |
| Value | The numerical value |

The statistics include metrics such as:
- Function match counts (library vs. non-library)
- Basic block match counts
- Instruction match counts
- Edge match counts
- Counts for primary and secondary binaries

Sources: [ida/statistics_chooser.h:40-45](), [ida/statistics_chooser.cc:30-42](), [statistics.h:27-162]()

## User Interaction Flow

The following diagram illustrates how users typically interact with the BinDiff IDA plugin UI components:

```mermaid
sequenceDiagram
    actor User
    participant Plugin as "Plugin<br>(Main Controller)"
    participant MatchedChooser as "MatchedFunctionsChooser"
    participant UnmatchedChooser as "UnmatchedFunctionsChooser"
    participant VisualDiff as "Visual Diff"
    participant Results as "Results"
    
    User->>Plugin: Start BinDiff (Ctrl+6)
    activate Plugin
    Plugin->>Results: Load BinDiff results
    activate Results
    Results-->>Plugin: Return results data
    deactivate Results
    
    Plugin->>MatchedChooser: Show matched functions
    Plugin->>UnmatchedChooser: Show unmatched functions
    Plugin->>Plugin: Show statistics
    deactivate Plugin
    
    User->>MatchedChooser: Select function(s)
    activate MatchedChooser
    User->>MatchedChooser: Right-click for context menu
    MatchedChooser-->>User: Show available actions
    User->>MatchedChooser: Choose "View flow graphs"
    MatchedChooser->>Plugin: Request visual diff
    deactivate MatchedChooser
    
    activate Plugin
    Plugin->>VisualDiff: Open visual diff for selected function(s)
    deactivate Plugin
    
    activate VisualDiff
    VisualDiff-->>User: Display flow graph comparison
    deactivate VisualDiff
    
    User->>MatchedChooser: Select function(s)
    activate MatchedChooser
    User->>MatchedChooser: Choose "Import symbols/comments"
    MatchedChooser->>Plugin: Request import
    deactivate MatchedChooser
    
    activate Plugin
    Plugin->>Results: Import symbols/comments
    Plugin->>MatchedChooser: Refresh display
    deactivate Plugin
```

Sources: [ida/main_plugin.h:52-56](), [ida/matched_functions_chooser.cc:91-108]()

## Visual Diff Interface

The Visual Diff interface is launched when a user selects the "View flow graphs" action from the Matched Functions Chooser. It provides a side-by-side comparison of the control flow graphs for matched functions, showing:

1. Matched basic blocks and their similarities
2. Control flow differences
3. Instruction-level differences

The Visual Diff can be launched in two modes:
- Function flow graph comparison
- Call graph context view

The interface is initiated through the `VisualDiff` method in the Plugin class, which communicates with the standalone Java UI to display the graphical comparison.

Sources: [ida/main_plugin.h:56]()

## Launching the Standalone UI

The BinDiff IDA plugin can launch the standalone Java UI for more advanced visualization and comparison features. This is handled by the `StartUiWithOptions` function, which:

1. Locates the Java runtime
2. Sets appropriate memory limits based on system resources
3. Launches the Java UI with the correct parameters for the current diff

```mermaid
flowchart TD
    subgraph "Java UI Launch Process"
        StartUI["StartUiWithOptions()"]
        JavaHome["GetJavaHomeDir()"]
        MemSize["GetPhysicalMemSize()"]
        Launcher["Create Java Process"]
        JavaUI["Java UI"]
        
        StartUI --> JavaHome
        StartUI --> MemSize
        StartUI --> Launcher
        Launcher --> JavaUI
    end
```

Sources: [start_ui.cc:85-174](), [start_ui.h:25-58]()

## Relationship to Other Components

The UI components of the IDA plugin interact closely with other parts of the BinDiff system:

```mermaid
flowchart TD
    subgraph "UI Components"
        Plugin["Plugin"]
        MatchedChooser["MatchedFunctionsChooser"]
        UnmatchedPrimaryChooser["UnmatchedFunctionsChooserPrimary"]
        UnmatchedSecondaryChooser["UnmatchedFunctionsChooserSecondary"]
        StatisticsChooser["StatisticsChooser"]
    end
    
    subgraph "Core Components"
        Results["Results"]
        Differ["Differ Engine"]
        Database["Database"]
    end
    
    subgraph "External Components"
        JavaUI["Java UI"]
        IDA["IDA Pro"]
    end
    
    Plugin --> Results
    Results --> Differ
    Results --> Database
    Results --> MatchedChooser
    Results --> UnmatchedPrimaryChooser
    Results --> UnmatchedSecondaryChooser
    Results --> StatisticsChooser
    Plugin --> JavaUI
    IDA --> Plugin
```

Sources: [ida/main_plugin.h:47-56](), [start_ui.h:56-58]()

---

