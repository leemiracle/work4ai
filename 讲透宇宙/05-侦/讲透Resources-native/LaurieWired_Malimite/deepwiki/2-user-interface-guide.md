<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 2 User Interface Guide · fetched 2026-11-16 -->

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java](src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java)

</details>



This guide provides a comprehensive overview of Malimite's user interface, explaining the main components and how to use them effectively. It covers the main window layout, file navigation, code viewing capabilities, and specialized panels for analysis tasks.

For installation instructions, please see [Installation Guide](#1.1). For information on decompilation processes, see [Decompilation System](#3).

## Main Window Layout

Malimite's interface is designed to provide efficient navigation and analysis of iOS and macOS application binaries. The main window is managed by the `AnalysisWindow` class [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:93-93]().

The interface is divided into several key areas using nested `JSplitPane` components:

```mermaid
graph TD
    subgraph "AnalysisWindow (JFrame)"
        direction TB
        MenuBar["ApplicationMenu (JMenuBar)"]
        
        subgraph "mainSplitPane (JSplitPane)"
            direction LR
            LeftPanel["Left Panel (JPanel)"]
            
            subgraph "rightSplitPane (JSplitPane)"
                direction LR
                CenterPanel["Center Panel (JPanel)"]
                
                subgraph "rightVerticalSplitPane (JSplitPane)"
                    direction TB
                    FunctionAssist["functionAssistPanel (JPanel)"]
                    Strings["stringsPanel / resourceStringsPanel"]
                end
            end
        end
        
        StatusBar["statusPanel (JPanel)"]
    end

    %% Code Entity Mapping
    LeftPanel --- fileTree["fileTree (JTree)"]
    CenterPanel --- fileContentArea["fileContentArea (RSyntaxTextArea)"]
    FunctionAssist --- actionSelector["actionSelector (JComboBox)"]
    Strings --- stringsTable["stringsTable (JTable)"]
```

The interface is organized into a three-panel layout:

1.  **Left Panel**: Navigation and project overview. Contains the `fileTree` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]() and `infoDisplay` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:128-128]().
2.  **Center Panel**: Code viewing and editing. Uses `RSyntaxTextArea` for syntax-highlighted code display [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98-98]().
3.  **Right Panel**: Analysis tools. Includes `functionAssistPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115-115]() for AI tasks and `stringsPanel` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:116-116]() for binary string exploration.

For details, see [Main Window Layout](#2.1).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:112-130](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:245-757]()

## Menu System

The `ApplicationMenu` class [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:17-17]() constructs the top-level menu bar. It provides access to global configurations, view toggles, and advanced analysis windows.

```mermaid
mindmap
  root((ApplicationMenu))
    File
      PreferencesDialog
      LibraryConfigDialog
      EditFunction
    View
      Expand_Collapse_Tree
      Line_Wrap
      Zoom_Controls
    Windows
      Search_In_File
      Search_In_Code
      Xrefs_ReferenceHandler
      EntrypointsDialog
    Help
      About
```

Key menu functionalities include:
*   **Preferences**: Managed via `PreferencesDialog` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-43]().
*   **Xrefs**: Invokes the `ReferenceHandler` to find cross-references for the current selection [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:154-166]().
*   **Search**: Toggles the in-file `searchPanel` or opens the global `SearchResultsDialog` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:126-144]().

For details, see [Menu System](#2.2).

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:28-189]()

## File Tree and Navigation

The `fileTree` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]() is the primary navigation component. It is a `JTree` populated with nodes representing classes, files, and decompiled output.

*   **Classes Node**: Organized by class name, containing individual methods/functions.
*   **Files Node**: Reflects the physical structure of the analyzed IPA or APP bundle.
*   **Decompiled Node**: Populated during the `DynamicDecompile` process.

Navigation interactions are handled via `TreeSelectionListener` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:31-31](). Selecting a node triggers `updateFileContent`, which retrieves data from the `SQLiteDBHandler` or the file system.

For details, see [File Navigation](#2.3).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:256-364](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:100-100]()

## Code Display and Analysis

The central `fileContentArea` is an `RSyntaxTextArea` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:98-98](). It provides:
*   **Syntax Highlighting**: Configured via `SyntaxConstants.SYNTAX_STYLE_CPLUSPLUS` for decompiled code [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:62-62]().
*   **Function Editing**: Enabled via `AnalysisWindow.startEditing(path)` [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:55-66]().

### AI-Assisted Analysis
The `functionAssistPanel` allows users to select an `AIBackend.Model` and an action (e.g., "Auto Fix", "Summarize") from the `actionSelector` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159-159](). This bridges the UI to the AI analysis logic.

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:369-390](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:518-597]()

## Configuration and Preferences

User settings are managed through the `Config` class and the `PreferencesDialog`. These settings persist in `malimite.properties`.

Key configurable items:
*   **Ghidra Path**: Required for the `DecompilerBridge`.
*   **AI API Keys**: For OpenAI, Claude, and local models.
*   **Theme**: Support for Light and Dark modes.

For details, see [Configuration and Preferences](#2.4).

Sources: [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:110-110](), [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-43]()

## Keyboard Shortcuts Reference

| Action | Shortcut | Code Reference |
|--------|----------|----------------|
| **Search in File** | `Ctrl+F` (or `Meta+F` on Mac) | [ApplicationMenu.java:126-131]() |
| **Search in Code** | `Ctrl+H` | [ApplicationMenu.java:133-144]() |
| **Show Xrefs** | `Ctrl+X` | [ApplicationMenu.java:154-166]() |
| **Edit Function** | `Ctrl+E` | [ApplicationMenu.java:55-66]() |
| **Toggle Right Panel** | `Ctrl+L` | [ApplicationMenu.java:146-150]() |
| **Zoom In/Out** | `Ctrl+Plus` / `Ctrl+Minus` | [ApplicationMenu.java:104-112]() |

Sources: [src/main/java/com/lauriewired/malimite/ui/ApplicationMenu.java:41-166]()

---

