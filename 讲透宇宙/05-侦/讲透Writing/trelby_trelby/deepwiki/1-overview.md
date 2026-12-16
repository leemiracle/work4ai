<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TODO
- trelby/commandsdlg.py
- trelby/globaldata.py
- trelby/ids.py
- trelby/trelby.py
- trelby/trelbyframe.py
- trelby/trelbypanel.py

</details>



Trelby is an open-source screenplay writing application written in Python that uses wxWidgets (wxPython) for its graphical user interface. This document provides a high-level overview of Trelby's architecture, core components, and data flow to help developers understand the codebase.

For detailed information about specific subsystems, see the respective pages:
- [Core Application Architecture](#2)
- [Import System](#3)
- [Export and Rendering](#4)
- [Configuration System](#5)

## Application Purpose and Features

Trelby provides screenwriters with tools for creating, editing, and formatting screenplays according to industry standards. Key features include:

- Screenplay formatting with automatic pagination
- Multiple view modes (Draft, Layout, Side-by-Side)
- Import from various formats (Final Draft, Fountain, Celtx, etc.)
- Export to multiple formats (PDF, Final Draft XML, Fountain, HTML, RTF)
- Spell checking and auto-completion
- Character, scene, and location reports
- Script comparison tools

Sources: [README.md:1-35](), [trelby/trelbyframe.py:1-100]()

## Application Architecture

Trelby follows a classical desktop application structure with clear separation between data model, UI components, and utility services.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Application Layer"
        MyApp["MyApp - Application Entry"]
    end
    
    subgraph "UI Layer"
        MyFrame["MyFrame - Main Window"]
        MyPanel["MyPanel - Editor Container"]
        MyCtrl["MyCtrl - Text Editor"]
        TabCtrl["MyTabCtrl - Document Tabs"]
    end
    
    subgraph "Data Layer"
        Screenplay["Screenplay - Data Model"]
        Config["Config - Script Settings"]
        ConfigGlobal["ConfigGlobal - App Settings"]
        Undo["Undo/Redo System"]
    end
    
    subgraph "Services"
        Import["Import System"]
        Export["Export System"]
        SpellCheck["Spell Checker"]
        Reports["Reports Generator"]
    end
    
    MyApp --> MyFrame
    MyFrame --> MyPanel
    MyFrame --> TabCtrl
    MyPanel --> MyCtrl
    MyCtrl --> Screenplay
    MyCtrl --> Import
    MyCtrl --> Export
    MyCtrl --> SpellCheck
    MyCtrl --> Reports
    Screenplay --> Config
    Screenplay --> Undo
    MyApp --> ConfigGlobal
    Config --> ConfigGlobal
```

Sources: [trelby/trelby.py:32-131](), [trelby/trelbyframe.py:29-456](), [trelby/trelbypanel.py:7-36]()

## Initialization Flow

When Trelby starts, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as MyApp
    participant GD as GlobalData
    participant Frame as MyFrame
    participant Panel as MyPanel
    participant Ctrl as MyCtrl
    
    Main->>App: Create and initialize
    App->>GD: Create GlobalData
    GD->>GD: Initialize defaults
    App->>GD: Load configuration
    App->>GD: Load application state
    App->>Frame: Create main window
    Frame->>Panel: Create editor panel
    Panel->>Ctrl: Create editor control
    Frame->>Frame: Initialize UI (menus, toolbar)
    App->>App: Process command line args
    App->>Frame: Show window
```

Sources: [trelby/trelby.py:134-139](), [trelby/trelby.py:32-131](), [trelby/globaldata.py:17-129]()

## Core Components

### UI Hierarchy

Trelby's UI is built on wxPython with a hierarchical component structure:

```mermaid
graph TD
    MyApp["MyApp - Application Entry"]
    MyFrame["MyFrame - Main Window"]
    MenuBar["MenuBar"]
    ToolBar["ToolBar"]
    TabCtrl["MyTabCtrl - Document Tabs"]
    MyPanel["MyPanel - Editor Panel"]
    MyCtrl["MyCtrl - Text Editor"]
    ScrollBar["ScrollBar"]
    StatusCtrl["Status Control"]
    
    MyApp --> MyFrame
    MyFrame --> MenuBar
    MyFrame --> ToolBar
    MyFrame --> TabCtrl
    MyFrame --> StatusCtrl
    TabCtrl --> MyPanel
    MyPanel --> MyCtrl
    MyPanel --> ScrollBar
```

Sources: [trelby/trelby.py:32-131](), [trelby/trelbyframe.py:222-245](), [trelby/trelbypanel.py:7-36]()

### Main Classes and Responsibilities

| Class | Responsibility | File |
|-------|---------------|------|
| `MyApp` | Application initialization and main loop | [trelby/trelby.py] |
| `GlobalData` | Manages global state and configuration | [trelby/globaldata.py] |
| `MyFrame` | Main window, menus, and command handling | [trelby/trelbyframe.py] |
| `MyPanel` | Container for editor and scrollbar | [trelby/trelbypanel.py] |
| `MyCtrl` | Text editor and screenplay manipulation | [trelby/trelbyctrl.py] |
| `Screenplay` | Core data model for screenplay content | - |
| `ConfigGlobal` | Application-wide settings | [trelby/config.py] |
| `Config` | Script-specific settings | [trelby/config.py] |

Sources: [trelby/trelby.py:32-131](), [trelby/globaldata.py:17-129](), [trelby/trelbyframe.py:29-456](), [trelby/trelbypanel.py:7-36]()

## Data Flow and State Management

### Document Management

Trelby supports multiple open documents through a tab-based interface. Each tab contains a `MyPanel` with its own `MyCtrl` and `Screenplay` instance.

```mermaid
graph TD
    MyFrame["MyFrame"]
    TabCtrl["MyTabCtrl"]
    Panel1["MyPanel 1"]
    Panel2["MyPanel 2"]
    Ctrl1["MyCtrl 1"]
    Ctrl2["MyCtrl 2"]
    Screenplay1["Screenplay 1"]
    Screenplay2["Screenplay 2"]
    
    MyFrame --> TabCtrl
    TabCtrl --> Panel1
    TabCtrl --> Panel2
    Panel1 --> Ctrl1
    Panel2 --> Ctrl2
    Ctrl1 --> Screenplay1
    Ctrl2 --> Screenplay2
```

Sources: [trelby/trelbyframe.py:414-456]()

### View Modes

Trelby supports three view modes managed by the `GlobalData` class:

1. **Draft Mode**: Shows the screenplay as a continuous document without page breaks
2. **Layout Mode**: Shows the screenplay as it would appear when printed with page breaks
3. **Side-by-Side Mode**: Shows two pages side-by-side as in a printed screenplay

```mermaid
graph TD
    GlobalData["GlobalData"]
    vmDraft["ViewModeDraft"]
    vmLayout["ViewModeLayout"]
    vmSideBySide["ViewModeSideBySide"]
    MyCtrl["MyCtrl"]
    
    GlobalData --> vmDraft
    GlobalData --> vmLayout
    GlobalData --> vmSideBySide
    GlobalData -- "current vm" --> MyCtrl
```

Sources: [trelby/globaldata.py:79-113](), [trelby/trelbyframe.py:731-766]()

## Configuration System

Trelby uses a hierarchical configuration system with global and per-script settings.

```mermaid
graph TD
    subgraph "Configuration Files"
        GlobalConf["default.conf - Global settings"]
        StateFile["state - Application state"]
        ScriptConf["*.sconf - Per-script settings"]
    end
    
    subgraph "Configuration Classes"
        ConfigGlobal["ConfigGlobal - App settings"]
        ConfigGui["ConfigGui - UI settings"]
        Config["Config - Script settings"]
    end
    
    GlobalConf --> ConfigGlobal
    StateFile --> GlobalData
    ScriptConf --> Config
    ConfigGlobal --> ConfigGui
    ConfigGlobal -- "influences" --> Config
```

Sources: [trelby/globaldata.py:33-35](), [trelby/trelby.py:73-89](), [trelby/trelbyframe.py:630-840]()

## Command Handling

Trelby implements commands through a combination of menu items, toolbar buttons, and keyboard shortcuts. Command IDs are defined in `ids.py` and bound to handler functions in `MyFrame`.

```mermaid
flowchart TD
    UI["User Interface\n(Menu/Toolbar/Keyboard)"]
    IDs["Command IDs\n(ids.py)"]
    Frame["Event Handlers\n(MyFrame)"]
    Ctrl["Command Implementation\n(MyCtrl)"]
    
    UI -- "generates event" --> IDs
    IDs -- "maps to handler" --> Frame
    Frame -- "delegates to" --> Ctrl
```

Sources: [trelby/ids.py:1-91](), [trelby/trelbyframe.py:280-376](), [trelby/commandsdlg.py:1-101]()

## File and Project Management

Trelby handles screenplay files with a `.trelby` extension. It also maintains a Most Recently Used (MRU) file list for quick access to previously opened scripts.

```mermaid
flowchart TD
    Open["Open Script\nMyFrame.OnOpen()"]
    Save["Save Script\nMyFrame.OnSave()"]
    Import["Import Script\nMyFrame.OnImportScript()"]
    Export["Export Script\nMyFrame.OnExportScript()"]
    MRU["MRU Files List\nGlobalData.mru"]
    
    Open -- "loads" --> Screenplay
    Save -- "saves" --> Screenplay
    Import -- "converts" --> Screenplay
    Screenplay -- "converts" --> Export
    Open -- "updates" --> MRU
    Save -- "updates" --> MRU
```

Sources: [trelby/trelbyframe.py:487-612](), [trelby/globaldata.py:44-44]()

## Summary

Trelby has a well-defined architecture with clear separation between the UI layer, data model, and services. The application is built using wxPython for the UI, with a custom text editor control (`MyCtrl`) handling the screenplay editing functions. The configuration system provides both global and per-script settings, and the application supports multiple open documents through a tabbed interface.

Understanding these core components and their relationships provides a foundation for exploring the more detailed aspects of the codebase covered in subsequent wiki pages.

---

