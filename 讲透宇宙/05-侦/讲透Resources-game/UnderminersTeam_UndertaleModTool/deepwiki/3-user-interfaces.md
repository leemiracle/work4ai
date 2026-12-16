<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTool/MainWindow.xaml](UndertaleModTool/MainWindow.xaml)
- [UndertaleModTool/MainWindow.xaml.cs](UndertaleModTool/MainWindow.xaml.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)

</details>



This document covers the different user interfaces through which users can interact with the UndertaleModTool system. It focuses on the graphical user interface (GUI) application and command-line interface (CLI), along with their shared programming interfaces for scripting and automation.

For information about the underlying data processing and file format handling that these interfaces operate on, see [Core Architecture](#2).

## Overview

UndertaleModTool provides two primary user interfaces:

- **Main GUI Application** (`UndertaleModTool`) - A WPF-based Windows application providing visual editing capabilities.
- **Command Line Interface** (`UndertaleModCli`) - A cross-platform console application for batch processing and automation.

Both interfaces implement the `IScriptInterface` contract, enabling them to execute the same C# scripts for GameMaker data manipulation.

## Interface Architecture

The following diagram illustrates how the different UI implementations relate to the core scripting interface and the underlying data model.

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        GUI["MainWindow<br/>(WPF Application)"]
        CLI["Program<br/>(Console Application)"]
    end
    
    subgraph "Shared_Interface_Contract"
        IScriptInterface["IScriptInterface<br/>Scripting API"]
    end
    
    subgraph "GUI_Components"
        TabController["Tab Management"]
        DataEditor["Content Editors"]
        ResourceTree["Resource Navigation"]
        MenuSystem["Menu & Commands"]
    end
    
    subgraph "CLI_Components"
        CommandParser["Command Parser"]
        InteractiveMenu["Interactive Menu"]
        BatchProcessor["Batch Operations"]
    end
    
    subgraph "Core_Data_Layer"
        UndertaleData["UndertaleData<br/>Game Data Model"]
        ScriptEngine["C# Script Engine"]
    end
    
    GUI -- "implements" --> IScriptInterface
    CLI -- "implements" --> IScriptInterface
    
    GUI --> TabController
    GUI --> DataEditor
    GUI --> ResourceTree
    GUI --> MenuSystem
    
    CLI --> CommandParser
    CLI --> InteractiveMenu
    CLI --> BatchProcessor
    
    IScriptInterface --> UndertaleData
    IScriptInterface --> ScriptEngine
```

Sources: [UndertaleModTool/MainWindow.xaml.cs:57-58](), [UndertaleModCli/Program.cs:30-31](), [UndertaleModLib/Scripting/IScriptInterface.cs:64-65]()

## Main GUI Application

The GUI application is built using WPF and provides a comprehensive visual interface for editing GameMaker data files. The main window (`MainWindow`) serves as the central orchestrator for all user interactions, managing the lifecycle of loaded data and coordinating between various specialized editors.

### Window Structure and Components

The `MainWindow` uses a tabbed interface to allow multiple assets to be edited simultaneously. It features a searchable resource tree for navigation and a dynamic content area that swaps templates based on the selected asset type.

```mermaid
graph TB
    MainWindow["MainWindow<br/>(UndertaleModTool.MainWindow)"]
    
    subgraph "Navigation_and_Content"
        MainTree["MainTree<br/>(TreeView)"]
        DataEditor["DataEditor<br/>(ContentControl)"]
        Tabs["Tabs<br/>(ObservableCollection&lt;Tab&gt;)"]
    end
    
    subgraph "Logic_and_State"
        Data["Data<br/>(UndertaleData)"]
        Project["Project<br/>(ProjectContext)"]
        Dispatcher["Dispatcher<br/>(UI Thread Sync)"]
    end

    MainWindow --> MainTree
    MainWindow --> DataEditor
    MainWindow --> Tabs
    MainWindow --> Data
    MainWindow --> Project
    MainWindow --> Dispatcher
```

For details on the GUI lifecycle, thread coordination, and dark mode integration, see [Main GUI Application](#3.1).

Sources: [UndertaleModTool/MainWindow.xaml.cs:65-84](), [UndertaleModTool/MainWindow.xaml.cs:136-136](), [UndertaleModTool/MainWindow.xaml:75-120]()

## Command Line Interface

The CLI application (`UndertaleModCli`) provides a robust environment for automation and batch processing. It supports a verb-based command structure using `System.CommandLine` and includes an interactive mode for terminal-based workflows.

### CLI Command Structure

The CLI is organized around specific commands that define the operation to be performed on the game data.

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `new` | Generates a blank data file | `-o`, `--output`, `-f`, `--overwrite` |
| `load` | Loads a data file for modification | `-s`, `--scripts`, `-i`, `--interactive` |
| `dump` | Exports assets from a data file | (Handled via specific sub-options) |
| `replace` | Replaces assets in a data file | (Handled via specific sub-options) |

For details on the CLI verbs, piped input handling, and cross-platform support, see [Command Line Interface](#3.2).

Sources: [UndertaleModCli/Program.cs:139-188](), [UndertaleModCli/Program.cs:30-31]()

## Specialized Editors

The tool includes a wide array of specialized editing interfaces tailored to specific GameMaker asset types. These range from high-level GML code editors to visual room and sprite editors.

- **Code Editor**: Integrated via `AvalonEdit`, providing syntax highlighting and clickable references for GML.
- **Visual Editors**: Specialized UI for rooms, sprites, textures, and fonts (glyph rectangle editing).
- **Asset Editors**: Form-based editors for game objects, sounds, shaders, paths, and extensions.

For details on each specialized editor implementation, see [Specialized Editors](#3.3).

Sources: [UndertaleModTool/MainWindow.xaml.cs:158-170](), [UndertaleModTool/MainWindow.xaml:107-130]()

## Reference Finding and Navigation

To manage the complex relationships within GameMaker data, the UI provides tools for finding where assets are used and navigating between them.

- **Find References**: A system that maps resource types to their usage locations using `UndertaleResourceReferenceMap`.
- **Search In Code**: A specialized window for performing global text searches across all GML scripts and code blocks.
- **Clickable Navigation**: The ability to click on asset names within the code editor or reference results to jump directly to that asset's editor.

For details on the navigation logic and reference mapping, see [Reference Finding and Navigation](#3.4).

Sources: [UndertaleModTool/MainWindow.xaml.cs:72-82](), [UndertaleModTool/MainWindow.xaml:51-56]()

## Shared Interface Contract (`IScriptInterface`)

Both the GUI and CLI implement the `IScriptInterface`. This shared contract ensures that scripts written for the tool can function regardless of the host environment.

```mermaid
classDiagram
    class IScriptInterface {
        <<interface>>
        +UndertaleData Data
        +ProjectContext Project
        +string FilePath
        +object Selected
        +Action~Action~ MainThreadAction
        +ScriptMessage(string message)
        +ScriptQuestion(string message) bool
        +RunUMTScript(string path) bool
    }
    class MainWindow {
        +RunScript(string path) Task
        +Dispatcher Dispatcher
    }
    class Program {
        +RunCSharpFile(string path)
        +bool IsInteractive
    }
    IScriptInterface <|.. MainWindow
    IScriptInterface <|.. Program
```

Sources: [UndertaleModLib/Scripting/IScriptInterface.cs:64-137](), [UndertaleModTool/MainWindow.xaml.cs:57-58](), [UndertaleModCli/Program.UMTLibInherited.cs:25-30]()

---

