# Page: Overview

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

# Page: Core Application Architecture

# Core Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/commandsdlg.py
- trelby/config.py
- trelby/globaldata.py
- trelby/ids.py
- trelby/misc.py
- trelby/trelby.py
- trelby/trelbyframe.py
- trelby/trelbypanel.py
- trelby/util.py

</details>



This document describes the high-level architecture of Trelby, a screenwriting application written in Python using wxWidgets (wxPython) for its graphical user interface. It focuses on the core components and their interactions that form the foundation of the application. For specific information about import/export functionality, see [Import System](#3) and [Export and Rendering](#4).

## Application Structure Overview

Trelby follows a traditional desktop application architecture with a main application class that initializes the program, a main window that contains the user interface, and various components that handle screenplay data and user interaction.

### High-Level Component Diagram

```mermaid
graph TD
    subgraph "Application Entry" 
        Main["main()"]
        MyApp["MyApp"]
    end
    
    subgraph "Core Data Management"
        GlobalData["GlobalData"]
        ConfigGlobal["ConfigGlobal"]
        ConfigGui["ConfigGui"]
    end
    
    subgraph "User Interface"
        MyFrame["MyFrame"]
        MyPanel["MyPanel"]
        MyCtrl["MyCtrl"]
        MyTabCtrl["MyTabCtrl"]
        MyStatus["MyStatus"]
    end
    
    subgraph "Script Data Model"
        Screenplay["Screenplay"]
        Config["Script Config"]
    end
    
    Main --> MyApp
    MyApp --> GlobalData
    MyApp --> MyFrame
    GlobalData --> ConfigGlobal
    GlobalData --> ConfigGui
    GlobalData --> ViewMode["View Mode System"]
    MyFrame --> MyPanel
    MyFrame --> MyTabCtrl
    MyFrame --> MyStatus
    MyPanel --> MyCtrl
    MyCtrl --> Screenplay
    Screenplay --> Config
```

Sources: [trelby/trelby.py:1-140](), [trelby/trelbyframe.py:1-140](), [trelby/trelbypanel.py:1-37](), [trelby/globaldata.py:1-130]()

## Application Initialization Flow

The following diagram illustrates the initialization sequence when Trelby starts:

```mermaid
sequenceDiagram
    participant main as "main()"
    participant app as "MyApp"
    participant gd as "GlobalData"
    participant frame as "MyFrame"
    participant panel as "MyPanel"
    participant ctrl as "MyCtrl"
    
    main->>app: opts.init()
    main->>app: MyApp(0)
    main->>app: MainLoop()
    app->>app: OnInit()
    app->>+gd: create GlobalData
    gd->>gd: loadConfFile()
    gd-->>-app: return
    app->>+frame: MyFrame(gd, app)
    frame->>frame: init()
    frame->>+panel: createNewPanel()
    panel->>+ctrl: create MyCtrl(gd)
    ctrl-->>-panel: return
    panel-->>-frame: return
    frame-->>-app: return
    app->>frame: Show(True)
    app->>app: SetTopWindow(frame)
```

Sources: [trelby/trelby.py:32-140](), [trelby/trelbyframe.py:383-421]()

## Core Component Details

### Application Class (MyApp)

`MyApp` is the main wxPython application class that handles application initialization and startup. It:

1. Validates the wxWidgets version
2. Initializes utility modules
3. Creates the global data object
4. Loads configuration
5. Creates the main application window
6. Shows the splash screen (if enabled)

```python
# Simplified representation of the application flow
def main():
    opts.init()
    myApp = MyApp(0)
    myApp.MainLoop()
```

Sources: [trelby/trelby.py:32-131](), [trelby/trelby.py:134-139]()

### Global Data Management (GlobalData)

The `GlobalData` class acts as a centralized repository for application-wide data, including:

- Configuration files paths
- Configuration objects
- View mode settings
- Most recently used files list
- Spell checker dictionary

It also handles the initialization of the correct view mode (Draft, Layout, or Side-by-Side).

Sources: [trelby/globaldata.py:16-130]()

### Main Window (MyFrame)

`MyFrame` is the main application window that:

1. Creates and manages the UI components (menu, toolbar, tab control, panels)
2. Handles user commands
3. Manages multiple open scripts through the tab control
4. Contains methods for file operations (open, save, import, export)

Sources: [trelby/trelbyframe.py:29-140]()

### Panel Component (MyPanel)

`MyPanel` is a container for the script editor control and scroll bar. It creates and manages:

1. The `MyCtrl` script editing component
2. The scroll bar for navigating the script

```mermaid
graph LR
    MyPanel --> MyCtrl
    MyPanel --> ScrollBar["wx.ScrollBar"]
    ScrollBar -->|events| MyCtrl
```

Sources: [trelby/trelbypanel.py:7-37]()

### Script Editor Control (MyCtrl)

The `MyCtrl` class is the core editing component that:

1. Handles user input (keyboard, mouse)
2. Renders the screenplay on screen
3. Interfaces with the `Screenplay` data model
4. Manages cursor position and selection
5. Implements undo/redo functionality

Though not part of the provided code snippets, this is a central component mentioned in several places.

### Screenplay Data Model

The `Screenplay` class represents the actual screenplay content and structure:

1. Stores the script as a collection of lines with type information
2. Handles text insertion, deletion, and formatting
3. Implements pagination
4. Manages element type conversion
5. Contains script-specific configuration (margins, fonts, etc.)

## Configuration System

Trelby uses a three-tiered configuration system:

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigGlobal["ConfigGlobal (Application-wide settings)"]
        ConfigGui["ConfigGui (GUI appearance)"]
        Config["Config (Script-specific settings)"]
    end
    
    subgraph "Settings Categories"
        Commands["Keyboard Commands"]
        ElementTypes["Element Types"]
        ViewSettings["View Settings"]
        FormatSettings["Formatting Settings"]
        PDFSettings["PDF Settings"]
    end
    
    ConfigGlobal --> Commands
    ConfigGlobal --> ElementTypes
    ConfigGlobal --> ViewSettings
    ConfigGui --> ViewSettings
    Config --> FormatSettings
    Config --> PDFSettings
```

Sources: [trelby/config.py:83-607](), [trelby/config.py:608-1106]()

### Global Configuration (ConfigGlobal)

`ConfigGlobal` manages application-wide settings:

1. Keyboard commands and shortcuts
2. Element type behavior (what happens when Enter/Tab is pressed)
3. View settings (font sizes, etc.)
4. Auto-capitalization settings

### GUI Configuration (ConfigGui)

`ConfigGui` handles the visual appearance of the application:

1. Font information
2. Colors for different UI elements
3. Tab appearance

### Script Configuration (Config)

`Config` contains script-specific settings:

1. Element types (Scene, Action, Character, etc.) and their formatting
2. Margins and paper size
3. Page break rules
4. PDF output settings

## View Mode System

Trelby supports three view modes, each implementing different ways to render the screenplay:

```mermaid
graph TD
    ViewMode["View Mode System"]
    
    ViewMode -->|"VIEWMODE_DRAFT"| Draft["ViewModeDraft"]
    ViewMode -->|"VIEWMODE_LAYOUT"| Layout["ViewModeLayout"]
    ViewMode -->|"VIEWMODE_SIDE_BY_SIDE"| SideBySide["ViewModeSideBySide"]
    
    Draft --> Render["Render to screen"]
    Layout --> Render
    SideBySide --> Render
```

Sources: [trelby/globaldata.py:24-114]()

1. **Draft Mode**: Shows the screenplay as a continuous document without page breaks
2. **Layout Mode**: Shows the screenplay with page breaks as it would appear when printed
3. **Side-by-Side Mode**: Shows the screenplay in a two-column view

The active view mode is stored in the `GlobalData` object and is used to determine how the screenplay is rendered on screen.

## Tab Control System

Trelby uses a custom tab control to handle multiple open scripts:

```mermaid
graph TD
    MyFrame["MyFrame"]
    MyTabCtrl["MyTabCtrl"]
    MyTabCtrl2["MyTabCtrl2 (container)"]
    
    MyFrame --> MyTabCtrl
    MyFrame --> MyTabCtrl2
    
    subgraph "Script Tabs"
        Panel1["MyPanel 1"]
        Panel2["MyPanel 2"]
        PanelN["MyPanel n"]
    end
    
    MyTabCtrl --> Panel1
    MyTabCtrl --> Panel2
    MyTabCtrl --> PanelN
    
    MyTabCtrl2 -.contains.-> Panel1
    MyTabCtrl2 -.contains.-> Panel2
    MyTabCtrl2 -.contains.-> PanelN
```

Sources: [trelby/misc.py:248-621]()

The tab control system consists of:

1. `MyTabCtrl`: Manages tab headers and selection
2. `MyTabCtrl2`: Container for the actual panel content
3. Each tab contains a `MyPanel` with a `MyCtrl` for editing

## Command Handling System

Trelby uses a flexible command system for handling user actions:

```mermaid
graph TD
    Command["Command"]
    
    Command -->|"attributes"| Name["name (e.g., 'MoveLeft')"]
    Command -->|"attributes"| Desc["description"]
    Command -->|"attributes"| Keys["keyboard shortcuts"]
    Command -->|"attributes"| Flags["flags (isMovement, isMenu, etc)"]
    
    MyCtrl -->|"calls"| CmdProcessor["Command Processor"]
    CmdProcessor -->|"maps key to"| Command
    Command -->|"executes"| Action["Action in MyCtrl"]
```

Sources: [trelby/config.py:205-296](), [trelby/commandsdlg.py:9-101]()

The command system:

1. Defines commands with their descriptions and default key bindings
2. Maps keyboard input to command objects
3. Allows customization of key bindings
4. Supports fixed commands (Tab, Enter) that can't be rebound

## Data Flow

The data flow in Trelby follows this pattern:

```mermaid
graph LR
    subgraph "Input"
        User["User Input"]
        Files["Files (Open/Import)"]
    end
    
    subgraph "Processing"
        MyCtrl["MyCtrl"]
        Commands["Command System"]
        Screenplay["Screenplay Model"]
        Undo["Undo System"]
        Formatter["Formatter"]
    end
    
    subgraph "Output"
        Screen["Screen Display"]
        Export["Export/Print"]
    end
    
    User -->|"keyboard/mouse"| MyCtrl
    Files --> MyCtrl
    MyCtrl -->|"interprets"| Commands
    Commands -->|"modifies"| Screenplay
    Screenplay --> Undo
    Screenplay -->|"formats"| Formatter
    Formatter --> Screenplay
    Screenplay -->|"renders to"| Screen
    Screenplay -->|"outputs to"| Export
```

Sources: [trelby/trelby.py:32-131](), [trelby/trelbypanel.py:7-37](), [TODO:1-27]()

## UI Component Relationships

The UI components in Trelby are organized in this hierarchy:

```mermaid
graph TD
    MyFrame["MyFrame (Main Window)"]
    MenuBar["Menu Bar"]
    ToolBar["Tool Bar"]
    TabBar["Tab Bar (MyTabCtrl)"]
    StatusBar["Status Bar (MyStatus)"]
    TabContent["Tab Content (MyTabCtrl2)"]
    Panel["Script Panel (MyPanel)"]
    Ctrl["Script Control (MyCtrl)"]
    ScrollBar["Scroll Bar"]
    
    MyFrame --> MenuBar
    MyFrame --> ToolBar
    MyFrame --> TabBar
    MyFrame --> StatusBar
    MyFrame --> TabContent
    
    TabContent --> Panel
    Panel --> Ctrl
    Panel --> ScrollBar
```

Sources: [trelby/trelbyframe.py:29-140](), [trelby/trelbypanel.py:7-37](), [trelby/misc.py:109-242]()

## Conclusion

Trelby's architecture follows a standard desktop application design with clean separation between data model (Screenplay), view (various view modes), and controller (MyCtrl). The application uses a custom configuration system that allows for both global and script-specific settings, and it supports multiple open scripts through a tab control system.

This modular design makes it possible to extend the application with new features while maintaining a clean separation of concerns between the different components.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- media/splash.svg.gz
- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/commandsdlg.py
- trelby/config.py
- trelby/globaldata.py
- trelby/ids.py
- trelby/misc.py
- trelby/trelby.py
- trelby/trelbyframe.py
- trelby/trelbypanel.py
- trelby/util.py

</details>



This page documents the user interface components of Trelby, how they fit together in the application architecture, and their key functionality. This focuses on the visual UI elements and their implementation, not the screenplay data model itself (for that, see [Screenplay Data Model](#2.2)).

## UI Architecture Overview

Trelby follows a traditional desktop application architecture using wxPython as its GUI framework. The application has a hierarchical structure of components:

```mermaid
graph TD
    subgraph "Application Structure"
        MyApp["MyApp"] --> MyFrame["MyFrame"]
        MyFrame --> TabBar["Custom Tab Bar (MyTabCtrl)"]
        MyFrame --> StatusBar["Status Control (MyStatus)"]
        MyFrame --> TabContent["Tab Content (MyTabCtrl2)"] 
        TabContent --> MyPanel["MyPanel"]
        MyPanel --> MyCtrl["MyCtrl"]
        MyPanel --> ScrollBar["ScrollBar"]
        MyCtrl --> ScreenplayModel["Screenplay Model"]
    end
```

The application is built around several custom UI components that extend wxPython's base classes to provide screenplay-specific functionality. The main UI is contained within `MyFrame`, which hosts the tab control and status control. Each tab contains a `MyPanel` with the screenplay editor (`MyCtrl`) and a scrollbar.

Sources: [trelby/trelby.py:32-131](), [trelby/misc.py:248-594](), [trelby/trelbypanel.py:7-36](), [trelby/trelbyframe.py:29-131]()

## Custom UI Components

### MyApp

`MyApp` is the main application class derived from `wx.App`. It initializes the global application state, loads configuration, and creates the main frame.

Key responsibilities:
- Initialize the application environment
- Load configuration and state from files
- Create the main frame (MyFrame)
- Set up splashscreen if enabled
- Validate font configuration

Sources: [trelby/trelby.py:32-131]()

### MyFrame

`MyFrame` is the main application window that contains all UI elements. It creates and manages:
- Menu bar with all application commands
- Toolbar with commonly used functions
- Tab control for multiple open scripts
- Status bar showing script information

```mermaid
classDiagram
    class MyFrame {
        +gd: GlobalData
        +clipboard
        +showFormatting: bool
        +panel: MyPanel
        +tabCtrl: MyTabCtrl
        +statusCtrl: MyStatus
        +init()
        +createNewPanel()
        +openScript(filename)
        +OnPageChange(page)
        +setTitle(text)
        +setTabText(panel, text)
    }
```

The main frame handles events from menus and the toolbar, manages multiple open documents, and coordinates between different parts of the application.

Sources: [trelby/trelbyframe.py:29-131](), [trelby/trelbyframe.py:383-396]()

### Custom Tab Control

Trelby implements a custom tab control split into two classes:
- `MyTabCtrl`: Manages the tab headers with script names
- `MyTabCtrl2`: Manages the content area where the script panels are displayed

```mermaid
classDiagram
    class MyTabCtrl {
        +pages: list
        +selected: int
        +firstTab: int
        +tabWidth: int
        +addPage(page, name)
        +selectPage(page)
        +deletePage(i)
        +setTabText(i, s)
        +getTabParent()
        +getPage(i)
    }
    
    class MyTabCtrl2 {
        +tabCtrl: MyTabCtrl
        +OnSize(event)
    }
    
    MyTabCtrl --> MyTabCtrl2: references
    MyTabCtrl2 --> MyTabCtrl: references
```

The tab control provides functionality for:
- Displaying multiple open scripts in tabs
- Switching between scripts
- Closing scripts
- Navigation between tabs (including scroll buttons for many tabs)
- Custom drawing of tab headers

Sources: [trelby/misc.py:248-621]()

### Status Control

`MyStatus` is a custom status bar that displays information about the current script:
- Current page number and total pages
- Current element type (e.g., Action, Character, Dialogue)
- What element Tab and Enter keys will create

```mermaid
graph LR
    subgraph "MyStatus Components"
        ElemType["Element Type"] --- PageCounter["Page Counter"]
        ElemType --- NextElements["Next Element Types"]
        NextElements --- TabNext["Tab: Next Element"]
        NextElements --- EnterNext["Enter: Next Element"]
    end
```

The status control helps users navigate the screenplay format by showing contextual information about their current position.

Sources: [trelby/misc.py:156-240]()

### MyPanel

`MyPanel` is a container for the script editor control and its scrollbar. It creates and manages:
- Main editor control (`MyCtrl`)
- Vertical scrollbar
- Keyboard focus handling between components

```mermaid
classDiagram
    class MyPanel {
        +ctrl: MyCtrl
        +scrollBar: wx.ScrollBar
        +OnScrollbarFocus(event)
    }
```

Sources: [trelby/trelbypanel.py:7-36]()

### Fullscreen Button

`MyFSButton` is a custom button displayed when the application is in fullscreen mode to allow returning to windowed mode.

```mermaid
classDiagram
    class MyFSButton {
        +getCfgGui
        +fsImage
        +OnPaint(event)
        +OnMouseDown(event)
    }
```

Sources: [trelby/misc.py:126-152]()

## Dialog Boxes

Trelby implements several specialized dialog boxes for screenplay-specific functionality:

### ScriptChooserDlg

Used for selecting two scripts to compare, this dialog presents two dropdown lists of open scripts.

Sources: [trelby/misc.py:626-691]()

### CheckBoxDlg

A configurable dialog with one or two checklist boxes, used for selecting options in various parts of the application.

Sources: [trelby/misc.py:722-860]()

### TextDlg

A simple dialog displaying scrollable text, used for showing reports and messages.

Sources: [trelby/misc.py:863-892]()

### TextInputDlg

A dialog for single-line text input with validation function support.

Sources: [trelby/misc.py:903-980]()

### CommandsDlg

Displays a list of all keyboard commands configured in the application.

```mermaid
graph TD
    subgraph "CommandsDlg Structure"
        Dialog["CommandsDlg"] --> HtmlWindow["wx.html.HtmlWindow"]
        Dialog --> MenuBar["Menu Bar"]
        HtmlWindow --> CommandsTable["Commands Table"]
        HtmlWindow --> MouseHelp["Mouse Instructions"]
    end
```

Sources: [trelby/commandsdlg.py:9-100]()

## View Modes

Trelby supports three different view modes for screenplay editing:

1. **Draft Mode** - Focus on content with simplified layout
2. **Layout Mode** - Shows pagination and formatting as it would appear in export
3. **Side-by-Side Mode** - Shows both draft and layout views simultaneously

The view mode affects how the screenplay is displayed in the editor but doesn't change the underlying data. The view mode can be changed through the View menu or toolbar.

```mermaid
graph TD
    subgraph "View Mode Management"
        GlobalData["GlobalData"] --> ViewMode["Current ViewMode"]
        ViewMode --> vmDraft["ViewModeDraft"]
        ViewMode --> vmLayout["ViewModeLayout"]
        ViewMode --> vmSideBySide["ViewModeSideBySide"]
        ViewMode -.-> MyCtrl["Editor Control"]
    end
```

Sources: [trelby/globaldata.py:24-114](), [trelby/trelbyframe.py:114-125]()

## UI Component Relationships and Data Flow

The UI components interact in a specific way to handle user input and display screenplay data:

```mermaid
sequenceDiagram
    participant User
    participant MyFrame
    participant MyTabCtrl
    participant MyPanel
    participant MyCtrl
    participant Screenplay
    participant MyStatus
    
    User->>MyFrame: Keyboard/mouse input
    MyFrame->>MyTabCtrl: Find active tab
    MyTabCtrl->>MyPanel: Forward input
    MyPanel->>MyCtrl: Process input
    MyCtrl->>Screenplay: Modify screenplay data
    Screenplay-->>MyCtrl: Update view
    MyCtrl-->>MyStatus: Update status (page, element)
    MyCtrl-->>MyPanel: Update scrollbar
    MyPanel-->>MyTabCtrl: Update display
    MyTabCtrl-->>MyFrame: Update tab text if needed
```

This flow represents the typical path of user input through the application. The main editor control (`MyCtrl`) acts as the controller between user input and the screenplay data model.

Sources: [trelby/trelby.py:32-131](), [trelby/misc.py:248-594](), [trelby/trelbypanel.py:7-36](), [trelby/trelbyframe.py:383-448]()

## Most Recently Used (MRU) Files

Trelby maintains a list of recently used files in the File menu:

```mermaid
classDiagram
    class MRUFiles {
        +maxCount: int
        +items: list
        +firstId: int
        +lastId: int
        +menu: wx.Menu
        +menuPos: int
        +add(s)
        +useMenu(menu, menuPos)
        +getCount()
        +get(i)
    }
```

The MRU list is stored persistently between application sessions and provides quick access to recently edited scripts.

Sources: [trelby/misc.py:1022-1095]()

## Global Configuration Impact on UI

The application's UI appearance and behavior is controlled by several configuration classes:

- `ConfigGlobal`: Global application settings
- `ConfigGui`: GUI-specific settings (colors, fonts)
- `Config`: Script-specific settings that affect the UI (formatting, etc.)

These configuration objects are stored in `GlobalData` and are accessible throughout the application.

```mermaid
graph TD
    subgraph "Configuration Impact on UI"
        GlobalData["GlobalData"] --> ConfigGlobal["cfgGl: ConfigGlobal"]
        GlobalData --> ConfigGui["cfgGui: ConfigGui"]
        
        ConfigGlobal --> Commands["Keyboard Commands"]
        ConfigGlobal --> ElementTypes["Element Behaviors"]
        
        ConfigGui --> Fonts["Fonts"]
        ConfigGui --> Colors["Colors"]
        ConfigGui --> UISettings["UI Settings"]
        
        ConfigGlobal -.-> MyFrame["UI Components"]
        ConfigGui -.-> MyFrame
    end
```

The UI components use these configuration objects to determine their appearance and behavior, such as fonts, colors, key bindings, and element formatting.

Sources: [trelby/globaldata.py:17-130](), [trelby/config.py:608-1149]()

## Keyboard Command Handling

Trelby has an extensive keyboard command system defined in `ConfigGlobal.commands`. These commands are used throughout the UI to handle user input.

| Component | Role in Command Handling |
|-----------|--------------------------|
| `ConfigGlobal` | Defines available commands and their default key bindings |
| `MyFrame` | Maps menu items to commands and updates command bindings |
| `MyCtrl` | Processes keyboard input and executes corresponding commands |
| `CommandsDlg` | Displays all available commands and their key bindings |

```mermaid
graph TD
    subgraph "Keyboard Command Flow"
        KeyEvent["Keyboard Event"] --> KeyCheck["Check key against bindings"]
        KeyCheck --> FindCommand["Find matching command"]
        FindCommand --> Execute["Execute command function"]
        Execute --> UpdateUI["Update UI state"]
    end
```

Sources: [trelby/config.py:206-295](), [trelby/trelbyframe.py:465-483](), [trelby/commandsdlg.py:9-100]()

---

# Page: Screenplay Data Model

# Screenplay Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- trelby/screenplay.py
- trelby/trelbyctrl.py

</details>



## Purpose and Scope

The Screenplay Data Model is the core data structure of Trelby, responsible for representing and manipulating screenplay content. This document explains how screenplay text is stored, formatted, and manipulated in the application. It covers the internal representation of screenplays, element types, line management, pagination, and various operations that can be performed on the screenplay content.

For information about how the data model interacts with the user interface, see [UI Components](#2.1). For details on the undo/redo functionality, see [Undo/Redo System](#2.3).

## Core Data Structures

### Line and Element Structure

The screenplay is represented as a sequence of `Line` objects, which are the fundamental unit of the data model. Multiple lines with the same type are grouped conceptually into elements (e.g., a scene heading, an action paragraph, or dialogue).

**Line Object Structure:**
- **Text**: The actual content of the line
- **Line Type**: What kind of element the line belongs to (e.g., SCENE, ACTION, CHARACTER)  
- **Line Break**: How this line connects to the next line

Sources: [trelby/screenplay.py:1-48](), [trelby/screenplay.py:52-60]()

### Line Types

Line types define the formatting and behavior of screenplay elements:

| Line Type Constant | Value | Description | Formatting |
|-------------------|-------|-------------|------------|
| SCENE | 1 | Scene heading | Usually all caps, may have numbers |
| ACTION | 2 | Action paragraph | Normal text describing action |
| CHARACTER | 3 | Character name | All caps, centered above dialogue |
| DIALOGUE | 4 | Character speech | Indented from both sides |
| PAREN | 5 | Parenthetical | In parentheses, below character or dialogue |
| TRANSITION | 6 | Transition | Right-aligned, often ends with "TO:" |
| SHOT | 7 | Camera shot | Similar to scene heading, but for shots |
| NOTE | 8 | Note | Not included in final output |
| ACTBREAK | 9 | Act break | Marks division between acts |

Sources: [trelby/screenplay.py:16-26]()

### Line Break Types

Line breaks determine how lines connect to form elements:

| Line Break Constant | Value | Description |
|---------------------|-------|-------------|
| LB_SPACE | 1 | Line continues with a space |
| LB_SPACE2 | 2 | Legacy, not used (kept for backward compatibility) |
| LB_NONE | 3 | Line continues without a space |
| LB_FORCED | 4 | Forced line break within an element |
| LB_LAST | 5 | End of element |

Sources: [trelby/screenplay.py:4-14]()

```mermaid
classDiagram
    class "Screenplay" {
        +List~Line~ lines
        +Config cfg
        +Config cfgGl
        +int line
        +int column
        +Mark mark
        +List~int~ pages
        +rewrapPara()
        +paginate()
        +convertTypeTo()
        +getElementsAsList()
        +generateText()
        +save()
        +load()
    }
    
    class "Line" {
        +string text
        +int lt
        +int lb
    }
    
    class "LineType" {
        +SCENE
        +ACTION
        +CHARACTER
        +DIALOGUE
        +PAREN
        +TRANSITION
        +SHOT
        +NOTE
        +ACTBREAK
    }
    
    class "LineBreak" {
        +LB_SPACE
        +LB_NONE
        +LB_FORCED
        +LB_LAST
    }
    
    "Screenplay" *-- "Line" : contains
    "Line" --> "LineType" : has
    "Line" --> "LineBreak" : has
```

Sources: [trelby/screenplay.py:52-60](), [trelby/screenplay.py:16-26](), [trelby/screenplay.py:4-14]()

## Screenplay Class Structure

The `Screenplay` class serves as the central data structure of Trelby. It manages all screenplay content and provides methods for manipulating, formatting, and exporting the script.

### Main Attributes

- **`lines`**: List of `Line` objects containing the actual screenplay content
- **`cfg`**: Script-specific configuration (margins, fonts, element formatting)
- **`cfgGl`**: Global application configuration
- **`line`** and **`column`**: Current cursor position
- **`_topLine`**: First line shown on screen
- **`mark`**: Object for text selection
- **`pages`**: Pagination information
- **`autoCompletion`**, **`headers`**, **`locations`**, **`titles`**, **`scDict`**: Supporting components
- **`firstUndo`**, **`lastUndo`**, **`currentUndo`**, **`undoMemoryUsed`**: Undo system components

```mermaid
graph TD
    subgraph "Screenplay Data Model"
        lines["lines[]"]
        cursor["cursor position\n(line, column)"]
        pages["pages[]"]
        mark["mark (selection)"]
        formatting["formatting & pagination"]
        
        subgraph "Supporting Components"
            autoComp["autoCompletion"]
            headers["headers"]
            locations["locations"]
            titles["titles"]
            scDict["spell checker dict"]
        end
        
        subgraph "Configuration"
            cfg["script-specific config"]
            cfgGl["global config"]
        end
        
        subgraph "Undo System"
            firstUndo["firstUndo"]
            lastUndo["lastUndo"]
            currentUndo["currentUndo"]
        end
    end
    
    lines --> formatting
    cfg --> formatting
    formatting --> pages
    firstUndo --- lastUndo
    lastUndo --- currentUndo
```

Sources: [trelby/screenplay.py:52-109]()

## Element Management

Elements (paragraphs, scene headings, dialogue blocks, etc.) are represented as sequences of `Line` objects with the same type, terminated by a line with `LB_LAST` line break.

### Element Operations

1. **Element Creation**: When a new element is created (via Tab, Enter, or other commands), the appropriate line type is set and a new line is added to the `lines` array.

2. **Element Conversion**: The `convertTypeTo` method changes the type of an element:

```mermaid
flowchart TD
    start["convertTypeTo(lt, saveUndo)"] --> saveState["Save state if saveUndo=True"]
    saveState --> getRange["Get range of lines to convert\n(selected elements or current element)"]
    getRange --> convert["Convert each line's type to lt"]
    convert --> specialParen{"Is element PAREN\nand empty?"}
    specialParen -- Yes --> addParens["Add () to text"]
    specialParen -- No --> reformat["Reformat affected elements"]
    addParens --> reformat
    reformat --> saveAfter["Save after-state if needed"]
```

3. **Element Formatting**: The `rewrapPara` and `rewrapElem` methods handle text wrapping and formatting based on element types:

Sources: [trelby/screenplay.py:1717-1830](), [trelby/screenplay.py:1733-1802](), [trelby/screenplay.py:1142-1323]()

### Element Navigation

The Screenplay class provides various methods to navigate between elements:

- **`getElemFirstIndex`/`getElemLastIndex`**: Find the first/last line of the current element
- **`getElemIndexes`**: Get both first and last line of an element
- **`getSceneIndexes`**: Find the range of the current scene (all elements between scene headings)
- **`isFirstLineOfElem`/`isLastLineOfElem`/`isOnlyLineOfElem`**: Check line position within element

Sources: [trelby/screenplay.py:1324-1484]()

## Text Manipulation and Formatting

### Text Wrapping

The screenplay automatically wraps text based on the width defined for each element type in the configuration. The core of this functionality is in the `wrapLine` method:

```mermaid
flowchart TD
    start["wrapLine(line)"] --> getWidth["Get width for line's type"]
    getWidth --> checkParen{"Is line PAREN\nand not first?"}
    checkParen -- Yes --> reduceWidth["Reduce width by 1"]
    checkParen -- No --> useFullWidth["Use full width"]
    reduceWidth --> loop["While text remains"]
    useFullWidth --> loop
    loop --> textFits{"Text fits in width?"}
    textFits -- Yes --> addLine["Add remaining text as line"]
    textFits -- No --> findBreak["Find space to break at"]
    findBreak --> hasSpace{"Found space?"}
    hasSpace -- Yes --> splitAtSpace["Split at space"]
    hasSpace -- No --> hardBreak["Hard break at width"]
    splitAtSpace --> addChunk["Add chunk as line with LB_SPACE"]
    hardBreak --> addChunkHard["Add chunk as line with LB_NONE"]
    addChunk --> loop
    addChunkHard --> loop
    addLine --> return["Return list of wrapped lines"]
```

When text is inserted or modified, the paragraph is rewrapped using the `rewrapPara` method, which:
1. Extracts the entire paragraph text
2. Creates a temporary line with that text
3. Calls `wrapLine` to break it into properly wrapped lines
4. Replaces the original paragraph lines with these new lines

Sources: [trelby/screenplay.py:1182-1240](), [trelby/screenplay.py:1242-1298]()

### Cursor and Selection

- **Cursor Position**: Tracked by `line` and `column` attributes
- **Text Selection**: Implemented using the `mark` attribute (a Mark object with line and column)
- **Selection Methods**: `getMarkedLines`, `getMarkedColumns`, `isLineMarked` 

The `maybeMark` method sets a mark at the current position when Shift is held and navigation commands are used, enabling text selection.

Sources: [trelby/screenplay.py:2111-2188](), [trelby/screenplay.py:2759-2771]()

## Pagination System

The pagination process divides the screenplay into pages for printing and display. This is handled by the `paginate` method.

### Pagination Process

```mermaid
flowchart TD
    start["paginate()"] --> initPages["Initialize pages array"]
    initPages --> startLoop["Start iterating through lines"]
    startLoop --> calcSpace["Calculate lines per page"]
    calcSpace --> adjustForHeaders["Adjust for headers if needed"]
    adjustForHeaders --> fillPage["Add lines to current page"]
    fillPage --> adjustElement{"Need to adjust element\nbreaks across pages?"}
    adjustElement -- Yes --> elementRules["Apply element-specific\npagination rules"]
    adjustElement -- No --> nextPage["Move to next page"]
    elementRules --> nextPage
    nextPage --> morePage{"More lines\nto paginate?"}
    morePage -- Yes --> startLoop
    morePage -- No --> finish["Update lastPaginated timestamp"]
```

The pagination system follows screenplay conventions for page breaks:
1. Keeps scene headings with the following line
2. Avoids orphaned dialogue lines (carries CHARACTER to next page)
3. Adds "(MORE)" and "(CONT'D)" for dialogue that spans pages
4. Inserts "CONTINUED:" headers as needed

Sources: [trelby/screenplay.py:1552-1706]()

## Import/Export System

The Screenplay class supports multiple import and export formats.

### Export Formats

1. **Plain Text**: `generateText` creates a plain text representation
2. **HTML**: `generateHtml` creates HTML with proper formatting
3. **PDF**: `generatePDF` and `generatePML` create printable documents
4. **Final Draft XML (FDX)**: `generateFDX` exports to industry-standard format
5. **RTF**: `generateRTF` creates rich text documents
6. **Fountain**: `generateFountain` exports to the Fountain plain text format

The export process generally follows this pattern:

```mermaid
flowchart TD
    start["Export Request"] --> getFormat["Get export format"]
    getFormat --> prepareData["Transform screenplay data to format"]
    prepareData --> formatSpecific["Apply format-specific transformations"]
    formatSpecific --> generateOutput["Generate formatted output"]
    generateOutput --> returnData["Return formatted data"]
```

For PDF generation, the process is more complex, involving:
1. Generating a PML (Page Markup Language) document
2. Creating pages with proper margins and formatting
3. Adding text operations for each line
4. Converting the PML document to PDF

Sources: [trelby/screenplay.py:450-746](), [trelby/screenplay.py:847-1114]()

### Save and Load

The screenplay can be saved to and loaded from Trelby's native format (.trelby):

- **`save`**: Serializes the screenplay to a UTF-8 encoded string
- **`load`**: Static method that deserializes a string into a Screenplay object

The file format includes:
1. Version information
2. Auto-completion data
3. Configuration
4. Locations data
5. Spell-checker dictionary
6. Title pages
7. Headers
8. The actual screenplay lines

Sources: [trelby/screenplay.py:172-396]()

## Integration with UI

The Screenplay Data Model is designed to be independent of the UI, but it provides several methods that the UI components use:

1. **`isLineVisible`/`makeLineVisible`**: Check if a line is visible on screen and adjust view if needed
2. **`getTopLine`/`setTopLine`**: Access and modify the first line shown on screen
3. **`clearAutoComp`/`fillAutoComp`**: Handle auto-completion functionality
4. **Command State Pattern**: Methods like `addCharCmd`, `moveLeftCmd`, etc. modify the screenplay in response to user input

These methods are called by the `MyCtrl` class in `trelbyctrl.py`, which serves as the controller between the UI and the screenplay model.

```mermaid
graph TD
    subgraph "UI Layer"
        trelbyctrl["MyCtrl (Controller)"]
        keyboard["Keyboard Events"]
        mouse["Mouse Events"]
        screen["Screen Rendering"]
    end
    
    subgraph "Data Model"
        screenplay["Screenplay"]
        commands["Command Methods"]
        state["Script State"]
        formatting["Formatting & Pagination"]
    end
    
    keyboard --> trelbyctrl
    mouse --> trelbyctrl
    trelbyctrl --> commands
    commands --> state
    state --> formatting
    formatting --> screenplay
    screenplay --> screen
```

The controller translates user actions into commands on the screenplay model and updates the display accordingly.

Sources: [trelby/trelbyctrl.py:49-344](), [trelby/trelbyctrl.py:1268-1330]()

## Summary

The Screenplay Data Model is the core component of Trelby, handling all aspects of screenplay content management. It provides:

1. A structured representation of screenplay elements
2. Text formatting and pagination according to industry standards
3. Import and export capabilities for various formats
4. Cursor navigation and text selection
5. An interface for the UI to interact with screenplay content

The model is designed to be independent of the UI but provides all the functionality needed to support user interactions through the controller.

---

# Page: Undo/Redo System

# Undo/Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- tests/test_copypaste.py
- tests/test_ismodified.py
- tests/test_myimport.py
- trelby/importdlg.py
- trelby/indent.py
- trelby/line.py
- trelby/myimport.py
- trelby/screenplay.py
- trelby/trelbyctrl.py
- trelby/undo.py

</details>



The Undo/Redo System in Trelby allows users to reverse (undo) and reapply (redo) changes to their screenplays. This page documents the architecture, components, and operations of this system, which efficiently tracks screenplay modifications while minimizing memory usage.

## Architecture Overview

The Undo/Redo System is built around specialized undo objects that capture screenplay state before and after operations. These objects are stored in a doubly-linked list to track the editing history, allowing users to navigate through previous states.

```mermaid
graph TD
    subgraph "User Interface"
        UI["MyCtrl"]
        UICommands["UI Commands\n(OnUndo, OnRedo)"]
    end
    
    subgraph "Core"
        Screenplay["Screenplay"]
        Command["Command System"]
    end
    
    subgraph "Undo Objects"
        UndoBase["Base"]
        FullCopy["FullCopy"]
        SinglePara["SinglePara"]
        ManyElems["ManyElems"]
        AnyDifference["AnyDifference"]
    end
    
    subgraph "Memory Management"
        Compression["Zlib Compression"]
        MemoryTracking["Memory Usage Tracking"]
    end
    
    UI --> UICommands
    UICommands --> Command
    Command --> Screenplay
    Screenplay --> UndoBase
    UndoBase --> |"Extends"| FullCopy
    UndoBase --> |"Extends"| SinglePara
    UndoBase --> |"Extends"| ManyElems
    UndoBase --> |"Extends"| AnyDifference
    UndoBase --> Compression
    FullCopy & SinglePara & ManyElems & AnyDifference --> MemoryTracking
```

Sources: [trelby/undo.py:32-102](), [trelby/screenplay.py:97-106](), [trelby/trelbyctrl.py:703-713]()

## Undo History Management

The Screenplay class maintains a doubly-linked list of undo objects, which allows for efficient navigation through the editing history. The system tracks three main pointers:

- `firstUndo`: The first (oldest) undo object in the history
- `lastUndo`: The most recent undo object
- `currentUndo`: The currently active undo object (relevant during undo/redo operations)

```mermaid
graph LR
    subgraph "Screenplay"
        firstUndo["firstUndo"]
        lastUndo["lastUndo"]
        currentUndo["currentUndo"]
    end
    
    subgraph "Undo Objects (Linked List)"
        Undo1["Undo\nObject 1"]
        Undo2["Undo\nObject 2"]
        Undo3["Undo\nObject 3"]
        Undo4["Undo\nObject 4"]
    end
    
    firstUndo --> Undo1
    Undo1 --> |"next"| Undo2
    Undo2 --> |"next"| Undo3
    Undo3 --> |"next"| Undo4
    Undo4 --> |"prev"| Undo3
    Undo3 --> |"prev"| Undo2
    Undo2 --> |"prev"| Undo1
    lastUndo --> Undo4
    currentUndo --> Undo3
```

Sources: [trelby/screenplay.py:97-106](), [trelby/undo.py:106-117]()

## Undo Object Types

The system defines several types of undo objects, each specialized for different kinds of operations. All derive from the `Base` class but capture different amounts of screenplay state:

| Undo Object Type | Purpose | Used For |
|------------------|---------|----------|
| `FullCopy` | Stores complete screenplay before/after states | Global operations like `removeElementTypes` |
| `SinglePara` | Stores a single modified paragraph | Character additions, spell checking, find/replace |
| `ManyElems` | Stores N modified consecutive elements | Tab operations, line breaks, deletions |
| `AnyDifference` | Stores diffs between arbitrary regions | Cut, paste operations |

Each undo object tracks:
- Position information (cursor before/after)
- The affected lines before modification
- The affected lines after modification
- Memory usage statistics

Sources: [trelby/undo.py:46-102](), [trelby/undo.py:154-268]()

## Command Integration and Flow

The undo/redo operations integrate with Trelby's command system. When operations are performed on the screenplay, appropriate undo objects are created and linked into the history.

```mermaid
sequenceDiagram
    participant User
    participant UI as "MyCtrl"
    participant Script as "Screenplay"
    participant Undo as "Undo Object"
    
    User->>UI: Edit operation
    UI->>Script: cmd("operation")
    Script->>Undo: Create undo object
    Undo->>Script: Capture state before
    Script->>Script: Perform operation
    Script->>Undo: setAfter/setEndPos
    Script->>Script: Add to undo history
    
    User->>UI: Request undo
    UI->>Script: cmd("undo")
    Script->>Undo: Get currentUndo
    Script->>Undo: undo()
    Undo->>Script: Restore previous state
    Script->>Script: Update currentUndo
    Script->>UI: updateScreen()
    UI->>User: Display restored state
```

Sources: [trelby/trelbyctrl.py:703-713](), [trelby/undo.py:136-150]()

## Memory Management

To conserve memory, the undo system employs several optimization techniques:

1. **Compression:** Text is compressed using zlib when beneficial (if compressed size < uncompressed size)
2. **Memory Tracking:** Each undo object estimates its memory usage
3. **Efficient Storage:** Lines are converted to compact string representations rather than storing full objects

Additionally, when consecutive character additions or deletions occur, they can be merged into a single undo object to further reduce memory usage.

Sources: [trelby/undo.py:32-45](), [trelby/undo.py:61-101]()

## Command Types and Merging

Trelby defines specific command types for the undo system:

```python
(CMD_ADD_CHAR, CMD_ADD_CHAR_SPACE, CMD_DEL_FORWARD, CMD_DEL_BACKWARD, CMD_MISC) = list(range(5))
```

These command types allow the system to potentially merge consecutive editing operations of the same type (like typing multiple characters in a row) into a single undo operation, improving both memory efficiency and user experience.

Sources: [trelby/undo.py:42-45]()

## Conversion Between Storage and Lines

The undo system uses specialized functions to convert between `Line` objects and compact storage formats:

```mermaid
graph LR
    LineObjects["Line Objects\n(Memory-intensive)"]
    Storage["Compact Storage\n(Memory-efficient)"]
    
    LineObjects --> |"lines2storage()"| Storage
    Storage --> |"storage2lines()"| LineObjects
    
    subgraph "Storage Optimizations"
        Compression["zlib compression\nfor larger blocks"]
        StringJoin["Join with '\\n'\ncharacter"]
    end
```

This conversion significantly reduces memory usage:
- Line objects: ~1,737 KB (for a 120-page screenplay)
- Compressed text: ~109 KB (16x smaller)

Sources: [trelby/undo.py:50-101](), [trelby/undo.py:155-167]()

## Using Custom Diffing for Maximum Efficiency

For more complex operations like cut and paste, Trelby uses its own optimized implementation of sequence matching (`mySequenceMatcher`), rather than Python's standard `difflib.SequenceMatcher`. This custom implementation is tailored for screenplay operations and offers better performance.

Sources: [trelby/undo.py:270-327]()

## Integration with User Interface

The undo/redo operations are exposed to users through multiple interfaces:

1. **Menu Items:** Standard "Undo" and "Redo" menu entries
2. **Toolbar Buttons:** UI buttons for quick access
3. **Keyboard Shortcuts:** Standard Ctrl+Z and Ctrl+Y shortcuts

The UI updates the enabled/disabled state of these controls based on whether undo/redo operations are available:

```python
self.gd.mainFrame.menuBar.Enable(ID_EDIT_UNDO, canUndo)
self.gd.mainFrame.menuBar.Enable(ID_EDIT_REDO, canRedo)
self.gd.mainFrame.toolBar.EnableTool(ID_EDIT_UNDO, canUndo)
self.gd.mainFrame.toolBar.EnableTool(ID_EDIT_REDO, canRedo)
```

Sources: [trelby/trelbyctrl.py:339-345](), [trelby/trelbyctrl.py:703-713]()

## Operation-to-Undo-Type Mapping

The system maps different types of operations to specific undo object types for optimal handling:

| Command | Undo Object Type | Notes |
|---------|------------------|-------|
| `removeElementTypes` | `FullCopy` | Global operation requiring full copy |
| `addChar` | `SinglePara` | Can be merged with consecutive character additions |
| `spellCheck`, `findAndReplace` | `SinglePara` | Modifies within a paragraph |
| `NewElement` | `ManyElems(1, 2)` | Creates a new element from one |
| `Tab` (end of element) | `ManyElems(1, 2)` | Can split an element |
| `Tab` (middle of element) | `ManyElems(1, 1)` | Preserves element count |
| `insertForcedLineBreak` | `ManyElems(1, 1)` | Stays within one element |
| `deleteForward` (not at end) | `ManyElems(1, 1)` | Can be merged with consecutive deletions |
| `deleteForward` (at end) | `ManyElems(2, 1)` | Joins two elements |
| `cut`, `paste` | `AnyDifference` | Arbitrary changes requiring diffing |

Sources: [trelby/undo.py:6-31]()

## Future Development

The TODO list indicates several areas for improvement:
- Adding more unit tests for undo/redo operations
- Testing that each operation can be correctly undone/redone
- Testing random sequences of undo/redo operations

Sources: [TODO:18-26]()

---

# Page: Import System

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/test_copypaste.py
- tests/test_ismodified.py
- tests/test_myimport.py
- trelby/importdlg.py
- trelby/indent.py
- trelby/line.py
- trelby/myimport.py
- trelby/undo.py

</details>



The Import System in Trelby is responsible for converting external screenplay formats into Trelby's internal representation. This system enables users to work with screenplays created in other applications by providing parsers for various industry-standard formats.

For information about exporting to different formats, see [Export and Rendering](#4).

## Overview

The Import System provides format-specific importers that convert screenplay content from different file formats into Trelby's internal `Line` objects. Each importer handles the unique characteristics of its target format, whether it's XML-based (like Final Draft), markdown-based (like Fountain), or plain text files that require indentation analysis.

```mermaid
graph TD
    subgraph "External Formats"
        PlainText["Plain Text (.txt)"]
        FDX["Final Draft (.fdx)"]
        Fountain["Fountain (.fountain)"]
        Celtx["Celtx (.celtx)"]
        FadeIn["Fade In (.fadein)"]
        ASTX["Adobe Story (.astx)"]
    end
    
    subgraph "Import System"
        ImportText["importTextFile()"]
        ImportFDX["importFDX()"]
        ImportFountain["importFountain()"]
        ImportCeltx["importCeltx()"]
        ImportFadeIn["importFadein()"]
        ImportASTX["importAstx()"]
    end
    
    subgraph "Internal Representation"
        LineObjects["Line Objects"]
        Screenplay["Screenplay Model"]
    end
    
    PlainText --> ImportText
    FDX --> ImportFDX
    Fountain --> ImportFountain
    Celtx --> ImportCeltx
    FadeIn --> ImportFadeIn
    ASTX --> ImportASTX
    
    ImportText --> LineObjects
    ImportFDX --> LineObjects
    ImportFountain --> LineObjects
    ImportCeltx --> LineObjects
    ImportFadeIn --> LineObjects
    ImportASTX --> LineObjects
    
    LineObjects --> Screenplay
```

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:293-384](), [trelby/myimport.py:387-753](), [trelby/myimport.py:216-290](), [trelby/myimport.py:98-213](), [trelby/myimport.py:28-95]()

## Supported Import Formats

Trelby supports importing the following screenplay formats:

| Format | File Extension | Import Function | Description |
|--------|---------------|-----------------|-------------|
| Plain Text | .txt | `importTextFile()` | Uses indentation analysis to infer element types |
| Final Draft XML | .fdx | `importFDX()` | Industry standard screenplay format |
| Fountain | .fountain | `importFountain()` | Markdown-like plain text format |
| Celtx | .celtx | `importCeltx()` | Screenplay writing tool format (ZIP archive containing HTML) |
| Fade In | .fadein | `importFadein()` | Fade In Pro screenplay editor format (ZIP archive with XML) |
| Adobe Story | .astx | `importAstx()` | Adobe's screenplay editor format (XML-based) |

Sources: [trelby/myimport.py:1-14]()

## Import Process Architecture

The general flow of the import process follows these steps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MyCtrl as "MyCtrl"
    participant Importer as "Format-specific Importer"
    participant Dialog as "ImportDlg (for text)"
    participant LineCreation as "Line Creation"
    participant Screenplay as "Screenplay"
    
    User->>MyCtrl: Select file to import
    MyCtrl->>Importer: Call format-specific import function
    Importer->>Importer: Load file
    
    alt Plain Text Format
        Importer->>Importer: Analyze indentation
        Importer->>Dialog: Create ImportDlg
        Dialog->>User: Present element type choices
        User->>Dialog: Adjust element types
        Dialog->>Importer: Return adjusted mappings
    else XML/Structured Format
        Importer->>Importer: Parse format-specific structure
        Importer->>Importer: Map elements to line types
    end
    
    Importer->>LineCreation: Create Line objects
    LineCreation->>MyCtrl: Return list of Lines
    MyCtrl->>Screenplay: Add imported lines
    Screenplay->>User: Display imported screenplay
```

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:293-384](), [trelby/myimport.py:387-753]()

## Line Type Mapping

Each import function maps the source format's elements to Trelby's line types through element mappings defined for each format:

```mermaid
graph LR
    subgraph "Celtx Element Names"
        CeltxAction["action"]
        CeltxCharacter["character"]
        CeltxDialog["dialog"]
        CeltxParen["parenthetical"]
        CeltxScene["sceneheading"]
        CeltxShot["shot"]
        CeltxTransition["transition"]
        CeltxAct["act"]
    end
    
    subgraph "Trelby Line Types"
        ACTION
        CHARACTER
        DIALOGUE
        PAREN
        SCENE
        SHOT
        TRANSITION
        ACTBREAK
    end
    
    CeltxAction --> ACTION
    CeltxCharacter --> CHARACTER
    CeltxDialog --> DIALOGUE
    CeltxParen --> PAREN
    CeltxScene --> SCENE
    CeltxShot --> SHOT
    CeltxTransition --> TRANSITION
    CeltxAct --> ACTBREAK
```

Sources: [trelby/myimport.py:243-252](), [trelby/myimport.py:119-127](), [trelby/myimport.py:296-302](), [trelby/myimport.py:45-52]()

## Plain Text Import

The plain text import process is the most complex, as it relies on indentation analysis to infer screenplay element types:

```mermaid
graph TD
    TextFile["Text File"] --> LoadFile["Load File"]
    LoadFile --> SplitLines["Split into Lines"]
    SplitLines --> ProcessLines["Expand Tabs & Identify Empty Lines"]
    ProcessLines --> IndentAnalysis["Analyze Indentation Levels"]
    
    IndentAnalysis --> SceneAction["Detect SCENE_ACTION (-2)"]
    IndentAnalysis --> Dialogue["Detect DIALOGUE"]
    IndentAnalysis --> Character["Detect CHARACTER"]
    IndentAnalysis --> Transition["Detect TRANSITION"]
    IndentAnalysis --> Parenthetical["Detect PAREN"]
    
    SceneAction --> ImportDlg["Show ImportDlg"]
    Dialogue --> ImportDlg
    Character --> ImportDlg
    Transition --> ImportDlg
    Parenthetical --> ImportDlg
    
    ImportDlg --> UserAdjustment["User Adjusts Line Types"]
    UserAdjustment --> CreateLines["Create Line Objects"]
    CreateLines --> FinalProcessing["Final Line Processing"]
    FinalProcessing --> ReturnLines["Return Line List"]
```

The plain text import uses several heuristics to determine line types:
- Lines starting with "EXT." or "INT." are likely scene headings
- Lines containing "CUT TO:" or "DISSOLVE TO:" are likely transitions
- Lines matching the pattern "^ +\(.*\)$" are likely parentheticals
- The indent level with most lines is likely dialogue
- The next most common indent level is likely character names

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:905-934](), [trelby/indent.py:1-23]()

### Special Line Types

The import system uses two special line types for processing:

| Constant | Value | Description |
|----------|-------|-------------|
| `SCENE_ACTION` | -2 | Indicates indent contains both action and scene lines |
| `IGNORE` | -3 | Lines that should not be imported (e.g., page numbers) |

Sources: [trelby/myimport.py:19-25]()

### Indent Class

The `Indent` class is used during plain text import to track information about each indentation level:

```mermaid
classDiagram
    class Indent {
        +int indent
        +List~str~ lines
        +int lt
        +int sceneStart
        +int trans
        +int paren
        +__init__(indent)
    }
```

The `Indent` class stores:
- The indentation level (number of spaces)
- A list of lines at this indentation (with leading spaces removed)
- The assigned line type (initially -1, unassigned)
- Counts of scene heading indicators, transitions, and parentheticals

Sources: [trelby/indent.py:1-23]()

## Import Dialog

The `ImportDlg` class provides a user interface for adjusting detected line types during plain text import:

```mermaid
graph TD
    ImportDlg["ImportDlg Class"] --> InputList["Input List (indentation levels)"]
    ImportDlg --> StyleCombo["Style Combo Box (line types)"]
    ImportDlg --> LinesPreview["Lines Preview"]
    ImportDlg --> OKCancel["OK/Cancel Buttons"]
    
    InputList -- "Select" --> StyleCombo
    InputList -- "Select" --> LinesPreview
    StyleCombo -- "Change" --> UpdateLineType["Update Line Type"]
    OKCancel -- "OK" --> ReturnDialog["Return to Import Process"]
```

The dialog shows:
- A list of indentation levels found in the document with line counts
- A dropdown to select the screenplay element type for each level
- A preview of lines with the selected indentation
- OK/Cancel buttons to confirm or abort the import

Sources: [trelby/importdlg.py:8-90]()

## XML-based Import

For XML-based formats (FDX, ASTX), the import process follows this pattern:

```mermaid
graph TD
    XMLFile["XML File"] --> LoadFile["Load File"]
    LoadFile --> ParseXML["Parse XML with etree"]
    ParseXML --> ElementMap["Apply Element Map"]
    
    ElementMap --> IterateElements["Iterate Over Elements"]
    IterateElements --> ExtractText["Extract Text"]
    ExtractText --> ProcessSpecial["Process Special Cases"]
    ProcessSpecial --> CreateLines["Create Line Objects"]
    CreateLines --> ReturnLines["Return Line List"]
    
    subgraph "Special Cases"
        Notes["Script Notes"]
        Cont["(CONT'D) Handling"]
        DualDialogue["Dual Dialogue"]
    end
```

The XML importers extract text from the appropriate XML elements and map them to Trelby's line types. They also handle special cases like script notes, continued dialogue, and formatting.

Sources: [trelby/myimport.py:293-384](), [trelby/myimport.py:28-95]()

## Zip-based Import

For formats stored as ZIP archives (Celtx, Fade In), the import process involves:

```mermaid
graph TD
    ZipFile["ZIP File"] --> ExtractContent["Extract Content File"]
    ExtractContent --> ParseContent["Parse Content"]
    ParseContent --> ElementMap["Apply Element Map"]
    ElementMap --> CreateLines["Create Line Objects"]
    CreateLines --> ReturnLines["Return Line List"]
    
    subgraph "Celtx"
        FindScript["Find script-*.html"]
        ParseHTML["Parse HTML"]
    end
    
    subgraph "Fade In"
        ExtractXML["Extract document.xml"]
        ParseXML["Parse XML"]
    end
```

Sources: [trelby/myimport.py:216-290](), [trelby/myimport.py:98-213]()

## Fountain Import

The Fountain importer handles the markdown-like Fountain format with these steps:

```mermaid
graph TD
    FountainFile["Fountain File"] --> LoadFile["Load File"]
    LoadFile --> ImportOptions["Show Import Options"]
    ImportOptions --> PreProcess["Pre-process (fix newlines, remove boneyard)"]
    PreProcess --> CheckTitles["Check for Title Page"]
    CheckTitles --> ProcessLines["Process Lines"]
    
    ProcessLines --> IdentifyLineTypes["Identify Line Types"]
    IdentifyLineTypes --> ApplyMarkdown["Apply/Remove Markdown"]
    ApplyMarkdown --> FixLineBreaks["Fix Line Breaks"]
    FixLineBreaks --> ReturnLines["Return Line List and Titles"]
    
    subgraph "Line Type Detection"
        SceneLine["Scene Headings (. or INT/EXT)"]
        Character["Character (all caps + dialogue)"]
        Transition["Transitions (TO:)"]
        Centered["Centered (> <)"]
        Parenthetical["Parentheticals (())"]
        Note["Notes ([[]])"]
        Section["Sections (#)"]
        Synopsis["Synopsis (=)"]
    end
```

The Fountain importer has the most complex parsing logic, as it needs to identify various elements based on Fountain's markdown-like syntax rules.

Sources: [trelby/myimport.py:387-753]()

## Line Class

The `Line` class is the fundamental data structure used in the import process:

```mermaid
classDiagram
    class Line {
        +int lb
        +int lt
        +str text
        +__init__(lb, lt, text)
        +__str__()
        +__eq__(other)
        +__ne__(other)
        +fromStr(s) static
    }
```

Each import function creates a list of `Line` objects representing the screenplay:
- `lb`: Line break type (e.g., `LB_LAST`, `LB_FORCED`)
- `lt`: Line type (e.g., `ACTION`, `CHARACTER`, `DIALOGUE`)
- `text`: The text content of the line

Sources: [trelby/line.py:9-41]()

## Integration with Screenplay

The import system returns a list of `Line` objects that are integrated into the `Screenplay` data model. From there, the screenplay can be reformatted, edited, and saved in Trelby's native format or exported to other formats.

## Error Handling

The import system includes error handling for various scenarios:
- Empty files
- Invalid file formats
- XML parsing errors
- ZIP extraction failures

Each importer returns `None` if an error occurs, allowing the calling code to handle the failure gracefully.

Sources: [trelby/myimport.py:107-110](), [trelby/myimport.py:382-383](), [trelby/myimport.py:439-441]()

## Testing

The import system includes unit tests that verify the functionality of each importer against test fixtures:
- `testImportCeltx()`: Tests the Celtx importer
- `testImportTextFile()`: Tests the plain text importer with a custom matcher to account for known limitations

Sources: [tests/test_myimport.py:19-79]()

## Known Limitations

Plain text import has some inherent limitations due to the unstructured nature of the source material:
- Case preservation may be unreliable depending on the original export configuration
- Line break types cannot always be reliably detected
- Distinguishing ACTION from SCENE elements may be imperfect

The `TextImportMatcher` class in the tests accounts for these limitations when comparing imported lines to expected results.

Sources: [tests/test_myimport.py:57-76]()

---

# Page: Supported Import Formats

# Supported Import Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/test_copypaste.py
- tests/test_ismodified.py
- tests/test_myimport.py
- trelby/importdlg.py
- trelby/indent.py
- trelby/line.py
- trelby/myimport.py
- trelby/undo.py

</details>



## Purpose and Scope

This document details the various screenplay formats that Trelby can import and convert to its internal screenplay representation. It covers the technical implementation of each import format, how screenplay elements are mapped between formats, and the specific file parsing approaches used. For information about the import dialog and text analysis process used with plain text imports, see [Import Dialog and Text Analysis](#3.2).

## Overview of Import System

Trelby supports importing screenplays from multiple industry-standard formats. Each format has a dedicated import function in the codebase that handles the parsing and conversion to Trelby's internal line-based screenplay representation.

```mermaid
graph TD
    subgraph "Input Formats"
        FDX["Final Draft XML (.fdx)"]
        Fountain["Fountain (.fountain)"]
        Celtx["Celtx (.celtx)"]
        FadeIn["Fade In (.fadein)"]
        ASTX["Adobe Story (.astx)"]
        PlainText["Plain Text (.txt)"]
    end
    
    subgraph "Import Process"
        FileLoad["File Loading\nutl.loadFile()"]
        Parsing["Format-specific Parsing"]
        ElementMapping["Element Type Mapping"]
        LineCreation["Line Object Creation"]
    end
    
    subgraph "Internal Representation"
        Lines["List of Line Objects"]
        Screenplay["Screenplay Object"]
    end
    
    FDX --> importFDX
    Fountain --> importFountain
    Celtx --> importCeltx
    FadeIn --> importFadein
    ASTX --> importAstx
    PlainText --> importTextFile
    
    importFDX["importFDX()"] --> FileLoad
    importFountain["importFountain()"] --> FileLoad
    importCeltx["importCeltx()"] --> FileLoad
    importFadein["importFadein()"] --> FileLoad
    importAstx["importAstx()"] --> FileLoad
    importTextFile["importTextFile()"] --> FileLoad
    
    FileLoad --> Parsing
    Parsing --> ElementMapping
    ElementMapping --> LineCreation
    LineCreation --> Lines
    Lines --> Screenplay
```

Sources: [trelby/myimport.py:29-903]()

## Common Element Mapping

All import functions map the source format's screenplay elements to Trelby's internal line types. The following table shows the common element mappings:

| Source Element | Trelby Line Type | Internal Constant |
|----------------|------------------|-------------------|
| Scene Heading  | SCENE            | screenplay.SCENE  |
| Action         | ACTION           | screenplay.ACTION |
| Character Name | CHARACTER        | screenplay.CHARACTER |
| Dialogue       | DIALOGUE         | screenplay.DIALOGUE |
| Parenthetical  | PAREN            | screenplay.PAREN  |
| Transition     | TRANSITION       | screenplay.TRANSITION |
| Shot           | SHOT             | screenplay.SHOT   |
| Note           | NOTE             | screenplay.NOTE   |

Sources: [trelby/myimport.py:45-52](), [trelby/myimport.py:119-127](), [trelby/myimport.py:244-252](), [trelby/myimport.py:295-303]()

## Supported Formats

### Final Draft XML (.fdx)

Final Draft is an industry-standard screenwriting software. Its XML format (.fdx) stores screenplay content in a structured XML document with elements corresponding to screenplay formatting.

```mermaid
flowchart TD
    subgraph "importFDX Process"
        LoadFDX["Load FDX file"]
        ParseXML["Parse XML with etree"]
        ExtractContent["Extract content from Paragraph elements"]
        MapElements["Map element types via elemMap dictionary"]
        CreateLines["Create Line objects"]
        ProcessNotes["Process ScriptNote elements"]
    end
    
    LoadFDX --> ParseXML
    ParseXML --> ExtractContent
    ExtractContent --> MapElements
    MapElements --> CreateLines
    ParseXML --> ProcessNotes
    ProcessNotes --> CreateLines
```

The import process:
1. Loads the FDX file content
2. Parses the XML using lxml.etree
3. Extracts screenplay content from Paragraph elements
4. Maps Final Draft element types to Trelby line types
5. Processes script notes as separate NOTE elements
6. Handles special cases like dual dialogue

Special features:
- Imports script notes (comments) as NOTE line type
- Handles newline character replacement (U+2028 to \n)
- Extracts text from nested Text elements

Sources: [trelby/myimport.py:294-384]()

### Fountain (.fountain)

Fountain is a plain text markup syntax for screenplays. It's designed to be readable and writable in any text editor, with simple markup for screenplay elements.

```mermaid
flowchart TD
    subgraph "importFountain Process"
        LoadFountain["Load Fountain file"]
        ImportOptions["Show import options dialog"]
        PreProcess["Pre-process data\n(fix newlines, remove boneyard)"]
        FirstPass["First pass: identify line types"]
        SecondPass["Second pass: fix line breaks"]
        HandleTitles["Process title page elements"]
        MarkdownCleanup["Remove markdown formatting if requested"]
    end
    
    LoadFountain --> ImportOptions
    ImportOptions --> PreProcess
    PreProcess --> FirstPass
    FirstPass --> MarkdownCleanup
    MarkdownCleanup --> SecondPass
    PreProcess --> HandleTitles
    HandleTitles --> FirstPass
```

The import process:
1. Loads the Fountain file content
2. Shows an options dialog for handling titles, formatting, etc.
3. Pre-processes the data to fix newlines and remove boneyard (comment) sections
4. Performs a first pass to identify line types based on Fountain syntax
5. Optionally removes markdown formatting
6. Performs a second pass to fix line breaks between elements
7. Optionally processes title page elements

Special features:
- Can import title page information to Trelby's title page system
- Option to remove or preserve markdown formatting
- Handles section headings and synopses as notes
- Supports centered text by adding appropriate indentation

Sources: [trelby/myimport.py:387-753]()

### Celtx (.celtx)

Celtx is a collaborative screenwriting tool. Its file format (.celtx) is a ZIP archive containing HTML screenplay content.

```mermaid
flowchart TD
    subgraph "importCeltx Process"
        LoadCeltx["Open Celtx zipfile"]
        FindScript["Find script-*.html file"]
        ExtractHTML["Extract HTML content"]
        ParseHTML["Parse HTML with etree HTMLParser"]
        ExtractParagraphs["Extract paragraphs from body"]
        MapElements["Map element types via class attribute"]
        CreateLines["Create Line objects"]
    end
    
    LoadCeltx --> FindScript
    FindScript --> ExtractHTML
    ExtractHTML --> ParseHTML
    ParseHTML --> ExtractParagraphs
    ExtractParagraphs --> MapElements
    MapElements --> CreateLines
```

The import process:
1. Opens the Celtx file as a ZIP archive
2. Finds the script HTML file (starts with "script")
3. Extracts and parses the HTML content
4. Extracts paragraphs and their text content
5. Maps Celtx paragraph classes to Trelby line types
6. Creates Line objects for the screenplay

Sources: [trelby/myimport.py:216-290]()

### Fade In (.fadein)

Fade In is a modern screenwriting application. Its file format (.fadein) is a ZIP archive containing an XML document in Open Screenplay Format.

```mermaid
flowchart TD
    subgraph "importFadein Process"
        LoadFadein["Open Fadein zipfile"]
        ExtractXML["Extract document.xml"]
        ParseXML["Parse XML with etree"]
        ExtractParagraphs["Extract paragraphs"]
        ProcessNotes["Process notes and synopsis"]
        ProcessStyle["Process style and text"]
        SanitizeText["Sanitize HTML-formatted text"]
        MapElements["Map element types"]
        CreateLines["Create Line objects"]
    end
    
    LoadFadein --> ExtractXML
    ExtractXML --> ParseXML
    ParseXML --> ExtractParagraphs
    ExtractParagraphs --> ProcessNotes
    ExtractParagraphs --> ProcessStyle
    ProcessStyle --> SanitizeText
    SanitizeText --> MapElements
    ProcessNotes --> MapElements
    MapElements --> CreateLines
```

The import process:
1. Opens the Fadein file as a ZIP archive
2. Extracts the document.xml file
3. Parses the XML content
4. Extracts paragraphs and their style and text content
5. Processes notes and synopses
6. Sanitizes HTML-formatted text (removes formatting tags)
7. Maps Fade In element types to Trelby line types
8. Creates Line objects for the screenplay

Special features:
- Handles notes and synopses
- Removes HTML formatting from text
- Automatically adds parentheses to parenthetical elements if missing

Sources: [trelby/myimport.py:98-213]()

### Adobe Story (.astx)

Adobe Story was a screenwriting application by Adobe. Its file format (.astx) is an XML document with a specific structure for screenplay elements.

```mermaid
flowchart TD
    subgraph "importAstx Process"
        LoadAstx["Load ASTX file"]
        ParseXML["Parse XML with etree"]
        ExtractParagraphs["Extract paragraphs"]
        CombineTextRuns["Combine textRun elements"]
        ProcessBreaks["Process break elements"]
        MapElements["Map element types"]
        CreateLines["Create Line objects"]
    end
    
    LoadAstx --> ParseXML
    ParseXML --> ExtractParagraphs
    ExtractParagraphs --> CombineTextRuns
    ExtractParagraphs --> ProcessBreaks
    CombineTextRuns --> MapElements
    ProcessBreaks --> MapElements
    MapElements --> CreateLines
```

The import process:
1. Loads the ASTX file content
2. Parses the XML using lxml.etree
3. Extracts paragraphs from the document structure
4. Combines textRun elements into a single text string
5. Processes break elements as line breaks
6. Maps Adobe Story element attributes to Trelby line types
7. Creates Line objects for the screenplay

Sources: [trelby/myimport.py:29-95]()

### Plain Text (.txt)

Plain text import is more complex than other formats since it needs to analyze the text structure to infer screenplay elements.

```mermaid
flowchart TD
    subgraph "importTextFile Process"
        LoadText["Load text file"]
        FixNewlines["Fix newlines"]
        AnalyzeIndents["Analyze indentation patterns"]
        BuildIndentDict["Build indent dictionary"]
        DetectSceneAction["Detect scene/action indent"]
        DetectDialogue["Detect dialogue indent"]
        DetectCharacter["Detect character indent"]
        DetectTransition["Detect transition indent"]
        DetectParen["Detect parenthetical indent"]
        ShowImportDlg["Show ImportDlg for user adjustment"]
        ProcessLines["Process lines with detected types"]
        CreateLines["Create Line objects"]
    end
    
    LoadText --> FixNewlines
    FixNewlines --> AnalyzeIndents
    AnalyzeIndents --> BuildIndentDict
    BuildIndentDict --> DetectSceneAction
    DetectSceneAction --> DetectDialogue
    DetectDialogue --> DetectCharacter
    DetectCharacter --> DetectTransition
    DetectTransition --> DetectParen
    DetectParen --> ShowImportDlg
    ShowImportDlg --> ProcessLines
    ProcessLines --> CreateLines
```

The import process:
1. Loads the text file content
2. Fixes newlines for consistency
3. Analyzes indentation patterns to create an indent dictionary
4. Uses statistical analysis to determine:
   - Scene headings/action (based on "INT." or "EXT." prefixes)
   - Dialogue (based on number of lines)
   - Character names (based on number of lines)
   - Transitions (based on "CUT TO:" or "DISSOLVE TO:")
   - Parentheticals (based on parenthesis patterns)
5. Shows an interactive dialog that allows users to adjust the detected line types
6. Processes lines according to the assigned types
7. Creates Line objects for the screenplay

Special handling:
- Detects continuing character names ending with "(CONT'D)"
- Removes empty "continuing" parentheticals
- Uses a special SCENE_ACTION type that distinguishes scene headings from action based on "INT." or "EXT." at the start

Sources: [trelby/myimport.py:756-903](), [trelby/importdlg.py:8-89](), [trelby/indent.py:1-23]()

## Line Object Creation

All import functions ultimately create a list of `Line` objects, which is Trelby's internal representation of screenplay content. Each `Line` object has three main properties:

```mermaid
classDiagram
    class Line {
        +lb: int (Line break type)
        +lt: int (Line type)
        +text: str (Line text content)
        +__init__(lb, lt, text)
        +__str__()
        +fromStr(s)
    }
```

Line break types:
- LB_LAST: Ends an element
- LB_FORCED: Forces a line break within the same element
- LB_SPACE: Adds space between lines

Line types:
- ACTION, CHARACTER, DIALOGUE, PAREN, SCENE, SHOT, TRANSITION, NOTE, etc.

Sources: [trelby/line.py:10-41]()

## Import System Integration

The import functions are part of Trelby's larger document management system. The general flow of screenplay import is:

```mermaid
sequenceDiagram
    participant User
    participant UI as UI (MyFrame)
    participant ImportSystem as Import System
    participant FormatParser as Format Parser
    participant LineCreation as Line Creation
    participant Screenplay as Screenplay Object
    
    User->>UI: Select Import File
    UI->>ImportSystem: Call appropriate import function
    ImportSystem->>FormatParser: Parse file format
    FormatParser-->>ImportSystem: Return parsed content
    ImportSystem->>LineCreation: Map elements to Line objects
    LineCreation-->>ImportSystem: Return Line objects list
    ImportSystem-->>UI: Return Line objects
    UI->>Screenplay: Set screenplay lines
    Screenplay->>Screenplay: Reformat and validate
    Screenplay-->>UI: Update display
    UI-->>User: Show imported screenplay
```

Testing of the import system is handled through unit tests that compare imported screenplays with expected results.

Sources: [tests/test_myimport.py:19-76]()

---

# Page: Import Dialog and Text Analysis

# Import Dialog and Text Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/test_copypaste.py
- tests/test_ismodified.py
- tests/test_myimport.py
- trelby/importdlg.py
- trelby/indent.py
- trelby/line.py
- trelby/myimport.py
- trelby/undo.py

</details>



This page documents the text analysis system used when importing plain text files into Trelby and the import dialog that allows users to adjust the automatically detected screenplay elements. For information about other import formats (FDX, Fountain, Celtx, etc.), see [Supported Import Formats](#3.1).

## Purpose and Overview

When importing plain text files, Trelby needs to determine what screenplay element (Action, Character, Dialogue, etc.) each line represents. Unlike structured formats like Final Draft XML which contain explicit markup, plain text files rely on indentation patterns to indicate element types. The import dialog and text analysis system:

1. Analyzes indentation patterns in text files
2. Makes educated guesses about what each indentation level represents
3. Presents a dialog where users can review and adjust these automatic detections
4. Applies these settings to create properly formatted screenplay elements

## Text Analysis System

The text analysis process is primarily handled by the `importTextFile()` function in `myimport.py`. It analyzes the indentation patterns and line characteristics to determine the most likely screenplay element type for each indentation level.

```mermaid
flowchart TD
    subgraph "Text Analysis Process"
        A["Load Plain Text File"] --> B["Split into Lines"]
        B --> C["Analyze Indentation Patterns"]
        C --> D["Create Indent Objects"]
        D --> E["Infer Element Types"]
        E --> F["Show Import Dialog"]
        F --> G["Apply User Adjustments"]
        G --> H["Create Line Objects"]
        H --> I["Return Screenplay Lines"]
    end
```

Sources: [trelby/myimport.py:756-903]()

### Indentation Analysis

The system identifies different indentation levels in the text and analyzes each to determine what screenplay element it likely represents. For each indentation level found, an `Indent` object is created which tracks:

- The number of spaces at the beginning of the line
- All lines at this indentation level (with leading spaces removed)
- Statistics such as how many lines start with "EXT." or "INT." (likely scene headings)
- How many lines contain transition phrases like "CUT TO:" or "DISSOLVE TO:"
- How many lines match parenthetical patterns (enclosed in parentheses)

```mermaid
classDiagram
    class Indent {
        +int indent
        +list lines
        +int lt
        +int sceneStart
        +int trans
        +int paren
    }
```

Sources: [trelby/indent.py:1-23](), [trelby/myimport.py:774-805]()

### Element Type Inference

The system uses the following logic to infer element types from indentation patterns:

| Rule | Description |
|------|-------------|
| SCENE_ACTION | Indentation level with most lines starting with "EXT." or "INT." |
| DIALOGUE | Indentation level with the most lines (in non-pure-action scripts) |
| CHARACTER | Remaining indentation level with significant number of lines |
| TRANSITION | Indentation level with lines containing "CUT TO:" or "DISSOLVE TO:" |
| PAREN | Indentation level with lines matching parenthetical patterns |

Special line types used during analysis:

- `SCENE_ACTION` (-2): A special type indicating this indent contains both scene headings and action lines
- `IGNORE` (-3): A special type indicating lines at this indentation should not be imported

Sources: [trelby/myimport.py:815-848](), [trelby/myimport.py:19-25]()

## Import Dialog

The `ImportDlg` class provides a user interface for reviewing and adjusting the automatically detected element types. It allows users to see all detected indentation levels and select the appropriate screenplay element type for each.

```mermaid
graph TB
    subgraph "Import Dialog Components"
        InputLb["Input ListBox<br>Shows indentation levels"] --> StyleCombo["Style ComboBox<br>Element type selection"]
        StyleCombo --> LinesEntry["Lines TextCtrl<br>Shows sample lines"]
        LinesEntry --> Buttons["OK/Cancel<br>Buttons"]
    end
```

Sources: [trelby/importdlg.py:8-90]()

### User Interface Components

The dialog consists of:

1. **Input List** - Shows all detected indentation levels with the number of lines and indentation amount
2. **Style Combo Box** - Allows changing the screenplay element type for the selected indentation
3. **Lines Preview** - Shows sample lines at the selected indentation level
4. **OK/Cancel Buttons** - Confirm or cancel the import operation

When users select an indentation level from the list, they can see the lines with that indentation and choose the appropriate screenplay element type for those lines.

Sources: [trelby/importdlg.py:15-74]()

### How the Dialog Modifies Element Types

When a user selects an indentation level and changes its element type, the `OnStyleCombo` method updates the `lt` (line type) property of the corresponding `Indent` object:

```python
def OnStyleCombo(self, event):
    self.selected.lt = self.styleCombo.GetClientData(self.styleCombo.GetSelection())
```

This change is reflected in the dialog immediately but only applied to the actual imported screenplay when the user clicks OK.

Sources: [trelby/importdlg.py:88-89]()

## Integration with Import System

The Import Dialog is integrated into the overall import workflow by the `importTextFile` function, which processes the file, creates the `Indent` objects, shows the dialog, and then creates the final `Line` objects based on user selections.

```mermaid
sequenceDiagram
    participant User
    participant importTextFile as "importTextFile()"
    participant Indent as "Indent Objects"
    participant ImportDlg as "Import Dialog"
    participant Line as "Line Objects"
    
    User->>importTextFile: Import text file
    importTextFile->>importTextFile: Load and parse file
    
    loop For each indentation level
        importTextFile->>Indent: Create and analyze
    end
    
    importTextFile->>importTextFile: Infer element types
    importTextFile->>ImportDlg: Create dialog with indents
    
    ImportDlg->>User: Display dialog
    User->>ImportDlg: Adjust element types
    ImportDlg->>importTextFile: Return updated types
    
    loop For each line in file
        importTextFile->>Line: Create with correct type
    end
    
    importTextFile->>User: Return screenplay lines
```

Sources: [trelby/myimport.py:756-903](), [trelby/importdlg.py:8-90]()

## Special Line Type Handling

After the dialog returns, the system processes each line according to its assigned type:

```mermaid
flowchart TD
    A["Process Line"] --> B{"Line Type?"}
    B -->|"IGNORE"| C["Skip Line"]
    B -->|"SCENE_ACTION"| D{"Starts with<br>EXT. or INT.?"}
    D -->|"Yes"| E["Create SCENE Line"]
    D -->|"No"| F["Create ACTION Line"]
    B -->|"Other Types"| G["Create Line with<br>Assigned Type"]
```

For lines with the special `SCENE_ACTION` type, the system examines each line to determine if it should be treated as a scene heading (starts with "EXT." or "INT.") or as action text.

Sources: [trelby/myimport.py:866-886]()

## Line Object Creation

The final step in the import process is creating `Line` objects for the screenplay model. Each `Line` object contains:

- `lt` (line type) - The screenplay element type (ACTION, CHARACTER, DIALOGUE, etc.)
- `lb` (line break) - The type of line break (LB_SPACE, LB_LAST, LB_FORCED)
- `text` - The actual text content of the line

The import system carefully handles line breaks to ensure proper element formatting, setting the last line of each element to have `LB_LAST` to properly separate screenplay elements.

Sources: [trelby/myimport.py:895-902](), [trelby/line.py:9-41]()

## Relationship with Other Import Systems

While the text analysis system uses indentation patterns to infer element types, other import formats (FDX, Fountain, etc.) directly map their specific elements to Trelby's internal format:

```mermaid
graph LR
    subgraph "Import Methods"
        TextImport["Text Import<br>(Indentation Analysis)"] --> ImportDialog["Import Dialog"]
        FDXImport["FDX Import<br>(XML Parsing)"] --> DirectMapping["Direct Element Mapping"]
        FountainImport["Fountain Import<br>(Markdown Parsing)"] --> DirectMapping
        CeltxImport["Celtx Import<br>(HTML/ZIP Parsing)"] --> DirectMapping
        FadeInImport["FadeIn Import<br>(XML/ZIP Parsing)"] --> DirectMapping
        ASTXImport["ASTX Import<br>(XML Parsing)"] --> DirectMapping
    end
    
    ImportDialog --> Lines["Line Objects"]
    DirectMapping --> Lines
    Lines --> Screenplay["Screenplay Model"]
```

Sources: [trelby/myimport.py:28-754]()

The common goal of all import systems is to create a list of `Line` objects with the correct element types and line breaks, which can then be used by the screenplay model to display and format the screenplay correctly.

---

# Page: Export and Rendering

# Export and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py
- trelby/screenplay.py
- trelby/trelbyctrl.py

</details>



This document outlines the export and rendering system in Trelby, which converts screenplays from the internal data format to various output formats. This system is responsible for generating properly formatted screenplay documents that can be shared, printed, or imported into other screenwriting applications.

For information about importing screenplays into Trelby, see [Import System](#3).

## Table of Contents
- [Overview](#overview)
- [Export Formats](#export-formats)
- [Export Process](#export-process)
- [PDF Generation](#pdf-generation)
- [Custom Font Support](#custom-font-support)
- [UI Integration](#ui-integration)

## Overview

Trelby's export system transforms the internal screenplay representation (the `Screenplay` class) into various industry-standard formats. The system provides consistent formatting across all output formats while respecting screenplay-specific conventions.

### Export Format Diagram

```mermaid
flowchart TD
    subgraph "Internal Format"
        screenplay["Screenplay Object"]
    end
    
    subgraph "Export Formats"
        pdf["PDF (.pdf)"]
        rtf["RTF (.rtf)"]
        fdx["Final Draft XML (.fdx)"]
        html["HTML (.html)"]
        fountain["Fountain (.fountain)"]
        text["Formatted Text (.txt)"]
    end
    
    screenplay --> pdf
    screenplay --> rtf
    screenplay --> fdx
    screenplay --> html
    screenplay --> fountain
    screenplay --> text
```

Sources: [trelby/screenplay.py:444-746](), [trelby/trelbyctrl.py:1033-1090]()

## Export Formats

Trelby supports the following export formats:

| Format | File Extension | Description | Method |
|--------|---------------|-------------|--------|
| PDF | .pdf | Portable Document Format for high-quality print and on-screen viewing | `generatePDF()` |
| RTF | .rtf | Rich Text Format for word processors | `generateRTF()` |
| Final Draft XML | .fdx | XML format compatible with Final Draft | `generateFDX()` |
| HTML | .html | Web page format | `generateHtml()` |
| Fountain | .fountain | Plain text markup format for screenplays | `generateFountain()` |
| Formatted Text | .txt | Simple text with formatting | `generateText()` |

Sources: [trelby/screenplay.py:450-746](), [trelby/trelbyctrl.py:1040-1074]()

### Export Process Flow

```mermaid
sequenceDiagram
    participant UI as "TrelbyCtrl"
    participant SP as "Screenplay"
    participant FM as "Format Methods"
    participant FS as "File System"
    
    UI->>SP: getExportable("export")
    Note over SP: Validate script<br>Remove notes if needed<br>Paginate
    SP-->>UI: Validated Screenplay
    UI->>UI: Show export dialog
    UI->>FM: Call format-specific method
    
    alt PDF Export
        FM->>SP: generatePDF(isExport=True)
        SP->>SP: generatePML(isExport=True)
    else RTF Export
        FM->>SP: generateRTF()
    else FDX Export
        FM->>SP: generateFDX()
    else HTML Export
        FM->>SP: generateHtml(includeNotes)
    else Fountain Export
        FM->>SP: generateFountain()
    else Text Export
        FM->>SP: generateText(doPages)
    end
    
    FM-->>UI: Formatted data
    UI->>FS: writeToFile(fileName, data)
```

Sources: [trelby/trelbyctrl.py:394-426](), [trelby/trelbyctrl.py:1033-1082]()

## PDF Generation

PDF generation is the most complex export process in Trelby. It uses an intermediate format called PML (PDF Markup Language) to define the document structure before final PDF rendering.

### PDF Generation Process

```mermaid
flowchart TD
    subgraph "PDF Generation Flow"
        screenplay["Screenplay"] --> genPML["generatePML()"]
        genPML --> pmlDoc["PML Document"]
        pmlDoc --> pdf["pdf.generate()"]
        pdf --> pdfOutput["PDF Binary Data"]
    end
    
    subgraph "PML Document Structure"
        pmlDoc2["PML Document"] --> titlePages["Title Pages"]
        pmlDoc2 --> scriptPages["Script Pages"]
        scriptPages --> header["Headers"]
        scriptPages --> content["Page Content"]
        scriptPages --> sceneCont["Scene Continueds"]
        scriptPages --> dialogueCont["Dialogue Continueds"]
        scriptPages --> pageNum["Page Numbers"]
    end
    
    subgraph "Page Elements"
        content --> textOps["TextOp Objects"]
        content --> lineOps["LineOp Objects"]
        content --> specialOps["Special Ops (Notes, etc.)"]
    end
```

Sources: [trelby/screenplay.py:851-854](), [trelby/screenplay.py:855-879](), [trelby/screenplay.py:894-1134]()

The PDF generation process involves several key steps:

1. The `generatePDF()` method calls `generatePML()` to create a PML document
2. The PML document is populated with:
   - Title pages
   - Script pages with proper formatting
   - Headers and page numbers
   - Special elements like scene continueds and dialogue continueds
3. The PML document is then passed to `pdf.generate()` to produce the final PDF

Each screenplay element type (scene heading, action, dialogue, etc.) is formatted according to the screenplay configuration, with proper capitalization, indentation, and spacing.

Sources: [trelby/screenplay.py:851-879](), [trelby/screenplay.py:894-1134]()

## Custom Font Support

Trelby supports custom fonts in PDF exports, allowing screenwriters to use specific fonts for their documents.

```mermaid
flowchart LR
    subgraph "Custom Font Configuration"
        cfg["script.cfg"] --> pdfFonts["PDF Font Settings"]
        pdfFonts --> fontInfo["Font Info"]
        fontInfo --> pdfName["PDF Font Name"]
        fontInfo --> filename["Font File Path"]
    end
    
    subgraph "PDF Generation"
        screenplay["Screenplay"] --> generatePML["generatePML()"]
        generatePML --> doc["PML Document"]
        pdfFonts --> doc
        doc --> addFont["addFont(style, PDFFontInfo)"]
        addFont --> generate["pdf.generate()"]
        generate --> pdf["PDF Output"]
    end
```

Custom fonts are implemented by:

1. Storing font information in the script configuration
2. For each configured PDF font, adding it to the PML document with `addFont()`
3. Embedding the font in the generated PDF

The test file demonstrates how to set a custom font for PDF generation:

```python
def testRenderScreenplayWithCustomFont() -> None:
    sp = u.load()
    for pfi in sp.cfg.getPDFFontIds():
        pf = sp.cfg.getPDFFont(pfi)
        pf.pdfName = "Jost"
        pf.filename = u.fixtureFilePath("custom-font/Jost-400-Book.ttf")

    data = sp.generatePDF(True)

    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

Sources: [trelby/screenplay.py:872-876](), [tests/test_renderscreenplay.py:13-23]()

## UI Integration

The export system is integrated with Trelby's user interface through several methods in the `MyCtrl` class.

### Export UI Flow

```mermaid
flowchart TD
    subgraph "Export User Interface Flow"
        OnExportScript["OnExportScript()"] --> getExportable["getExportable('export')"]
        getExportable --> ShowFileDialog["Show File Dialog"]
        ShowFileDialog --> SelectFormat["User Selects Format"]
        SelectFormat --> GenerateData["Generate Format Data"]
        GenerateData --> SaveFile["Save File"]
    end
    
    subgraph "Format Specific Methods"
        GenerateData --> |PDF| genPDF["generatePDF(true)"]
        GenerateData --> |RTF| genRTF["generateRTF()"]
        GenerateData --> |FDX| genFDX["generateFDX()"]
        GenerateData --> |HTML| getExportHtml["getExportHtml()"]
        GenerateData --> |Fountain| genFountain["generateFountain()"]
        GenerateData --> |Text| getExportText["getExportText()"]
    end
    
    subgraph "Export Options Dialogs"
        getExportHtml --> HTMLOptions["Include Notes?"]
        getExportText --> TextOptions["Include Page Markers?"]
    end
```

The UI integration provides:

1. An export dialog accessible via the `OnExportScript()` method
2. Format-specific options where applicable:
   - For HTML: Option to include or exclude notes
   - For plain text: Option to include or exclude page markers
3. Before export, a script validation check (if enabled in preferences)
4. Option to remove notes from the exported document

Sources: [trelby/trelbyctrl.py:194-222](), [trelby/trelbyctrl.py:394-426](), [trelby/trelbyctrl.py:1033-1082]()

### Print Functionality

Printing in Trelby is implemented as a special case of PDF export:

1. The `OnPrint()` method calls `getExportable("print")` to get a printable screenplay
2. It generates a PDF with `generatePDF(False)` (the `False` parameter indicates it's not an export operation)
3. The resulting PDF is displayed using a temporary file and the system's PDF viewer via `gutil.showTempPDF()`

This approach ensures that printed output matches what would be seen in an exported PDF.

Sources: [trelby/trelbyctrl.py:1083-1090]()

## Element Type Formatting

Each screenplay element type has specific formatting rules for export, defined in the script configuration:

```mermaid
flowchart TD
    subgraph "Element Type Export Configuration"
        cfg["script.cfg"] --> types["Element Types"]
        types --> export["Export Formatting"]
        export --> isCaps["CAPS?"]
        export --> isBold["Bold?"]
        export --> isItalic["Italic?"]
        export --> isUnderlined["Underlined?"]
    end
    
    subgraph "Format-Specific Rendering"
        screenplay["Screenplay"] --> TextGeneration["Text Generation"]
        Element["Element Type"] --> Formatting["Apply Formatting"]
        Formatting --> |PDF| PDFFormatting["PDF Formatting"]
        Formatting --> |RTF| RTFFormatting["RTF Formatting"]
        Formatting --> |HTML| HTMLFormatting["HTML Formatting"]
        Formatting --> |FDX| FDXFormatting["XML Formatting"]
    end
```

When rendering elements to each format, the export system:

1. Gets the element type configuration from the script's config
2. Applies the appropriate formatting (capitalization, bold, italic, etc.)
3. Handles indentation and spacing according to the format-specific requirements

For example, in HTML export, a mapping is created to convert Trelby's element types to HTML classes:

```python
# We save space by shorter class names in html.
htmlMap = {
    ACTION: "ac",
    CHARACTER: "ch",
    DIALOGUE: "di",
    PAREN: "pa",
    SCENE: "sc",
    SHOT: "sh",
    TRANSITION: "tr",
    NOTE: "nt",
    ACTBREAK: "ab",
}
```

A similar mapping exists for Final Draft XML export:

```python
xmlMap = {
    ACTION: "Action",
    CHARACTER: "Character",
    DIALOGUE: "Dialogue",
    PAREN: "Parenthetical",
    SCENE: "Scene Heading",
    SHOT: "Shot",
    TRANSITION: "Transition",
    NOTE: "Action",
    ACTBREAK: "New Act",
}
```

Sources: [trelby/screenplay.py:488-498](), [trelby/screenplay.py:609-618]()

---

# Page: PDF Generation

# PDF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py
- trelby/screenplay.py
- trelby/trelbyctrl.py

</details>



This document describes the PDF generation system in Trelby, which converts screenplays to industry-standard PDF files. The PDF generation system is used for both exporting scripts to PDF files and previewing scripts for printing. For information about other export formats, see [Other Export Formats](#4.2).

## Overview

The PDF generation system in Trelby transforms screenplay documents into properly formatted PDF files that adhere to industry standards. It handles all formatting aspects including pagination, element styling, headers, footers, and special features like scene numbers and watermarks.

The system uses a two-step process:
1. Convert the screenplay to an intermediate PML (Portable Markup Language) document
2. Generate the final PDF from this PML document

Sources: [trelby/screenplay.py:851-852]()

## Architecture

```mermaid
graph TD
    subgraph "Screenplay Model"
        Screenplay["Screenplay"]
        Lines["Script Lines"]
        Config["Script Config"]
        Titles["Title Pages"]
        Headers["Headers"]
    end

    subgraph "Intermediate Format"
        PML["PML Document"]
        Pages["PML Pages"]
        TextOps["Text Operations"]
        LineOps["Graphical Operations"]
        Fonts["Custom Fonts"]
    end

    subgraph "Output"
        PDF["PDF Output"]
    end

    Screenplay -- "generatePDF()" --> PDF
    Screenplay -- "generatePML()" --> PML
    PML -- "pdf.generate()" --> PDF
    
    Lines --> PML
    Config --> PML
    Titles --> PML
    Headers --> PML
    
    PML --> Pages
    Pages --> TextOps
    Pages --> LineOps
    PML --> Fonts
```

The diagram shows how the screenplay model is converted to PDF through the PML intermediate format.

Sources: [trelby/screenplay.py:851-878](), [trelby/trelbyctrl.py:1057-1059](), [trelby/trelbyctrl.py:1087-1089]()

## PDF Generation Process

The generation process consists of several steps that transform the screenplay's internal representation into a PDF document:

```mermaid
sequenceDiagram
    participant SC as "Screenplay"
    participant PG as "mypager.Pager"
    participant PML as "pml.Document"
    participant PDF as "pdf module"
    
    SC->>SC: generatePDF(isExport)
    SC->>SC: generatePML(isExport)
    SC->>PG: Create Pager(cfg)
    SC->>PML: titles.generatePages(pager.doc)
    Note over SC,PML: Add title pages to document
    
    alt not isExport and pdfOpenOnCurrentPage
        SC->>PML: Set defPage to current page
        Note over SC,PML: Opens PDF at current page when printing
    end
    
    loop For each page
        SC->>SC: generatePMLPage(pager, i, true, true)
        SC->>PML: doc.add(page)
        Note over SC,PML: Create and add each screenplay page
    end
    
    loop For custom fonts
        SC->>PML: doc.addFont(style, fontInfo)
        Note over SC,PML: Add any custom fonts to document
    end
    
    SC->>PDF: pdf.generate(pml_doc)
    PDF-->>SC: Return PDF bytes
```

### Key Components in the Process:

1. **Screenplay Model**: Contains the script content and formatting rules
2. **Pager**: Handles pagination and layout
3. **PML Document**: Intermediate representation with precise positioning
4. **PDF Generator**: Converts PML to PDF format

Sources: [trelby/screenplay.py:855-878](), [trelby/screenplay.py:894-1114]()

## PML Intermediate Format

PML (Portable Markup Language) is Trelby's internal format that represents the formatted screenplay with precise positioning information. This serves as an intermediate step between the screenplay model and PDF output.

```mermaid
graph TD
    subgraph "PML Document Structure"
        Doc["pml.Document"]
        Page["pml.Page"]
        TextOp["TextOp: Text with formatting"]
        LineOp["LineOp: Lines and shapes"]
        QuarterCircleOp["QuarterCircleOp: For notes"]
        TOCItem["TOCItem: Table of contents entry"]
        PDFFontInfo["PDFFontInfo: Custom font info"]
    end
    
    Doc --> Page
    Page --> TextOp
    Page --> LineOp
    Page --> QuarterCircleOp
    TextOp --> TOCItem
    Doc --> PDFFontInfo
```

### PML Components:

- **Document**: The root container for all content
- **Page**: Individual pages with fixed dimensions
- **Text Operations**: Text with precise positioning, style, and formatting
- **Line Operations**: Lines, borders, and other graphical elements
- **TOC Items**: Entries for the table of contents
- **Font Information**: Definitions for custom fonts

Sources: [trelby/screenplay.py:855-878](), [trelby/screenplay.py:894-1114]()

## Page Generation

The most complex part of the PDF generation process is creating each individual page, handled by the `generatePMLPage` method:

```mermaid
graph TD
    subgraph "Page Generation Process"
        Start["Start generatePMLPage()"]
        Init["Initialize page parameters"]
        Headers["Add headers if not first page"]
        SceneCont["Add scene continued text if needed"]
        MoreDialog["Add dialogue continued if needed"]
        
        Elements["Process screenplay elements"]
        
        ProcessElement["For each element:"]
        ApplyStyle["Apply text style/formatting"]
        AddText["Add text operation to page"]
        SceneNumber["Add scene numbers if enabled"]

        Continued["Add (CONTINUED) if scene continues"]
        Margins["Add margin indicators if enabled"]
        Complete["Return completed PML page"]
    end
    
    Start --> Init
    Init --> Headers
    Headers --> SceneCont
    SceneCont --> MoreDialog
    MoreDialog --> Elements
    
    Elements --> ProcessElement
    ProcessElement --> ApplyStyle
    ApplyStyle --> AddText
    AddText --> SceneNumber
    
    ProcessElement -.-> Elements
    
    Elements --> Continued
    Continued --> Margins
    Margins --> Complete
```

### Special Features During Page Generation:

1. **Headers**: Added to all pages except the first
2. **Scene Continueds**: Indicate continued scenes after page breaks
3. **Dialogue Continueds**: Show continued dialogue after page breaks
4. **Scene Numbers**: Display scene numbers in margins if enabled
5. **Margin Indicators**: Visual markers for page margins if enabled
6. **Notes**: Special formatting for note elements

Sources: [trelby/screenplay.py:894-1114]()

## Customization Options

Trelby offers extensive customization options for PDF output through the screenplay configuration:

| Option | Description | Configuration Setting |
|--------|-------------|----------------------|
| Custom Fonts | Use custom fonts in the PDF | `getPDFFont()` and `addFont()` |
| Page Margins | Control page margins | `marginLeft`, `marginRight`, etc. |
| Headers | Add headers to pages | `headers` object |
| Page Numbers | Show page numbers | Always enabled |
| Scene Numbers | Show scene numbers in margins | `pdfShowSceneNumbers` |
| Table of Contents | Include a table of contents | `pdfShowTOC` |
| Notes | Include screenplay notes | `pdfRemoveNotes` |
| Current Page | Open PDF at current page | `pdfOpenOnCurrentPage` |
| Outline Notes | Add visual outline to notes | `pdfOutlineNotes` |
| Line Numbers | Show line numbers | `pdfShowLineNumbers` |
| Show Margins | Show margin indicators | `pdfShowMargins` |

Sources: [trelby/screenplay.py:855-878](), [trelby/screenplay.py:894-1114](), [tests/test_renderscreenplay.py:13-23]()

## Usage in the Application

PDF generation is used in two primary contexts within Trelby:

```mermaid
graph TD
    UserAction["User Action"] --> Export["Export Script to PDF"]
    UserAction --> Print["Print Script"]
    
    Export -- "isExport = true" --> Generate["Screenplay.generatePDF()"]
    Print -- "isExport = false" --> Generate
    
    Generate --> PDFOutput["PDF Output"]
    
    Export -- "Save to file" --> FileSystem["File System"]
    Print -- "Open in viewer" --> TempPDF["Temporary PDF"]
    
    PDFOutput --> FileSystem
    PDFOutput --> TempPDF
```

### Export vs. Print Differences:

1. **Export to PDF (`isExport=true`)**: 
   - Called from `OnExportScript` in TrelbyCtrl
   - Saves the PDF to a user-specified file
   - Doesn't set a default page

2. **Print Script (`isExport=false`)**:
   - Called from `OnPrint` in TrelbyCtrl
   - Creates a temporary PDF and opens it in a viewer
   - Sets the default page to the current screenplay page
   - Enables easier previewing for printing

Sources: [trelby/trelbyctrl.py:1035-1080](), [trelby/trelbyctrl.py:1083-1089]()

## Font Handling

Trelby supports using custom fonts in PDF output through a specific mechanism:

```mermaid
graph TD
    Config["Script Config"] --> PDFFontIds["getPDFFontIds()"]
    PDFFontIds --> PDFFont["getPDFFont(id)"]
    PDFFont --> PMLDoc["PML Document"]
    
    PMLDoc -- "Add font if file exists" --> FontInfo["PDFFontInfo"]
    FontInfo --> EmbeddedFont["Embedded Font in PDF"]
```

Custom fonts are specified in the script configuration with a font name and filename. When generating the PDF, these fonts are added to the PML document and embedded in the final PDF.

Sources: [trelby/screenplay.py:873-876](), [tests/test_renderscreenplay.py:13-23]()

## Error Checking Before Export

Before exporting a screenplay to PDF, Trelby can optionally check for errors in the script:

```mermaid
graph TD
    ExportRequest["Export Request"] --> CheckEnabled{"Check on Export\nEnabled?"}
    
    CheckEnabled -- "Yes" --> FindError["Find Script Errors"]
    CheckEnabled -- "No" --> GeneratePDF["Generate PDF"]
    
    FindError -- "Errors found" --> PromptUser["Prompt User"]
    FindError -- "No errors" --> GeneratePDF
    
    PromptUser -- "Continue anyway" --> GeneratePDF
    PromptUser -- "Cancel" --> CancelExport["Cancel Export"]
```

This validation step helps ensure that exported PDFs represent correctly formatted screenplays.

Sources: [trelby/trelbyctrl.py:402-426]()

---

# Page: Other Export Formats

# Other Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- trelby/screenplay.py
- trelby/trelbyctrl.py

</details>



This page documents the various export formats supported by Trelby, excluding PDF generation which is covered in [PDF Generation](#4.1). Trelby supports exporting to several industry-standard and common formats, enabling compatibility with other screenwriting software and publishing workflows.

## Overview of Export Formats

Trelby can export screenplays to the following formats:

1. **Plain Text** - Simple formatted text with optional page markers
2. **RTF** (Rich Text Format) - Formatted text that can be opened in most word processors
3. **HTML** - Web-compatible format with CSS styling
4. **FDX** (Final Draft XML) - Industry-standard format for Final Draft software
5. **Fountain** - Plain text markup language for screenplays

All export formats are implemented as methods within the `Screenplay` class and are accessible through the export dialog in the application.

Sources: [trelby/screenplay.py:447-508](), [trelby/screenplay.py:482-572](), [trelby/trelbyctrl.py:1034-1081]()

## Export Process Flow

The following diagram illustrates how the export functionality works in Trelby:

```mermaid
flowchart TD
    subgraph "User Interface"
        ExportMenu["Export Menu Option"]
        FileDialog["File Dialog"]
        ExportOptions["Export Options Dialog"]
    end

    subgraph "Core Export Logic"
        GetExportable["getExportable()"]
        ExportFormats["Export Format Selection"]
        GenerateData["Generate Format-Specific Data"]
    end

    subgraph "Format Generators"
        GenText["generateText()"]
        GenHTML["generateHtml()"]
        GenRTF["generateRTF()"]
        GenFDX["generateFDX()"]
        GenFountain["generateFountain()"]
    end

    ExportMenu --> FileDialog
    FileDialog --> GetExportable
    GetExportable --> ExportFormats
    
    ExportFormats -->|"Plain Text"| ExportOptions
    ExportOptions -->|"With Page Markers"| GenText
    
    ExportFormats -->|"HTML"| ExportOptions
    ExportOptions -->|"Include Notes"| GenHTML
    
    ExportFormats -->|"RTF"| GenRTF
    ExportFormats -->|"FDX"| GenFDX
    ExportFormats -->|"Fountain"| GenFountain
    
    GenText --> WriteToFile
    GenHTML --> WriteToFile
    GenRTF --> WriteToFile
    GenFDX --> WriteToFile
    GenFountain --> WriteToFile
    
    WriteToFile["Write to File"]
```

Sources: [trelby/trelbyctrl.py:1034-1081](), [trelby/screenplay.py:851-879]()

## Plain Text Export

The plain text export creates a simple text representation of the screenplay with proper indentation and formatting. It supports including page markers that indicate page breaks.

### Implementation Details

The `generateText()` method loops through all pages and lines in the screenplay, applying the appropriate spacing and indentation for each line type. Page markers can be optionally included to indicate page breaks in the output.

```mermaid
flowchart TD
    Start["Start generateText()"]
    Loop["Loop through pages"]
    CheckPageMarker["Check if page markers needed"]
    AddPageMarker["Add page marker"]
    ProcessLines["Process lines on page"]
    ApplySpacing["Apply spacing before line"]
    ApplyIndent["Apply indentation"]
    ApplyCase["Apply uppercase if needed"]
    Return["Return formatted text"]
    
    Start --> Loop
    Loop --> CheckPageMarker
    CheckPageMarker -->|"Yes"| AddPageMarker
    CheckPageMarker -->|"No"| ProcessLines
    AddPageMarker --> ProcessLines
    ProcessLines --> ApplySpacing
    ApplySpacing --> ApplyIndent
    ApplyIndent --> ApplyCase
    ApplyCase --> Loop
    Loop -->|"Complete"| Return
```

Sources: [trelby/screenplay.py:450-480](), [trelby/trelbyctrl.py:194-207]()

## HTML Export

The HTML export creates a web-compatible version of the screenplay with CSS styling for different element types. It can optionally include notes.

### Implementation Details

The `generateHtml()` method generates an HTML document with embedded CSS styles for formatting. Each line in the screenplay is converted to a styled HTML element, with classes corresponding to the line type (action, character, dialogue, etc.).

```mermaid
flowchart TD
    Start["Start generateHtml()"]
    CreateHTML["Create HTML header with CSS"]
    CreateContent["Create content div"]
    ProcessTitlePages["Process title pages"]
    ProcessLines["Process screenplay lines"]
    CheckIncludeNotes["Check if notes should be included"]
    SkipNote["Skip note"]
    ProcessLine["Process line"]
    ApplyClass["Apply CSS class based on line type"]
    ApplySpacing["Add spacing elements"]
    AddFooter["Add footer"]
    Return["Return HTML document"]
    
    Start --> CreateHTML
    CreateHTML --> CreateContent
    CreateContent --> ProcessTitlePages
    ProcessTitlePages --> ProcessLines
    ProcessLines --> CheckIncludeNotes
    CheckIncludeNotes -->|"No & line is note"| SkipNote
    CheckIncludeNotes -->|"Yes or line not note"| ProcessLine
    SkipNote --> ProcessLines
    ProcessLine --> ApplyClass
    ApplyClass --> ApplySpacing
    ApplySpacing --> ProcessLines
    ProcessLines -->|"Complete"| AddFooter
    AddFooter --> Return
```

The HTML output uses short class names to save space:
- "ac" for ACTION
- "ch" for CHARACTER
- "di" for DIALOGUE
- "pa" for PAREN
- "sc" for SCENE
- "sh" for SHOT
- "tr" for TRANSITION
- "nt" for NOTE
- "ab" for ACTBREAK

Sources: [trelby/screenplay.py:482-572](), [trelby/trelbyctrl.py:209-222]()

## RTF Export

The RTF (Rich Text Format) export creates a document that can be opened in most word processors while preserving screenplay formatting.

### Implementation Details

The `generateRTF()` method creates an RTF document with proper styling for each element type, including font settings, margins, indentation, and line spacing. The method handles complex RTF formatting instructions to ensure proper rendering in RTF-compatible applications.

Key aspects of RTF generation:
- Font definitions in the header
- Style definitions for each element type
- Precise control over indentation and margins
- Proper handling of line breaks

```mermaid
flowchart TD
    Start["Start generateRTF()"]
    RTFHeader["Create RTF header"]
    CreateFontTable["Create font table"]
    CreateStyleSheet["Create stylesheet"]
    AddTypeStyles["Add styles for each line type"]
    SetPageFormatting["Set page formatting"]
    ProcessTitles["Process title pages"]
    ProcessLines["Process screenplay lines"]
    HandleLineBreaks["Handle line break types"]
    ApplyLineStyle["Apply style based on line type"]
    EscapeText["Escape special characters"]
    Return["Return RTF document"]
    
    Start --> RTFHeader
    RTFHeader --> CreateFontTable
    CreateFontTable --> CreateStyleSheet
    CreateStyleSheet --> AddTypeStyles
    AddTypeStyles --> SetPageFormatting
    SetPageFormatting --> ProcessTitles
    ProcessTitles --> ProcessLines
    ProcessLines --> HandleLineBreaks
    HandleLineBreaks --> ApplyLineStyle
    ApplyLineStyle --> EscapeText
    EscapeText --> ProcessLines
    ProcessLines -->|"Complete"| Return
```

Sources: [trelby/screenplay.py:746-845]()

## FDX (Final Draft XML) Export

The FDX export creates a Final Draft XML file that can be opened in Final Draft software, the industry-standard application for screenwriting.

### Implementation Details

The `generateFDX()` method converts the screenplay to Final Draft's XML format. Each element in the screenplay is mapped to the appropriate Final Draft element type.

```mermaid
flowchart TD
    Start["Start generateFDX()"]
    GetElements["Get elements as list"]
    CreateFDXRoot["Create FinalDraft XML root"]
    SetAttributes["Set document attributes"]
    CreateContent["Create Content element"]
    MapElements["Map Trelby elements to FDX elements"]
    ProcessElements["Process elements"]
    CheckNote["Check if element is a note"]
    CreateScriptNote["Create ScriptNote element"]
    CreateParagraph["Create Paragraph element"]
    SetType["Set paragraph Type attribute"]
    AddText["Add Text element with content"]
    AddElementSettings["Add ElementSettings for custom types"]
    Return["Return XML document"]
    
    Start --> GetElements
    GetElements --> CreateFDXRoot
    CreateFDXRoot --> SetAttributes
    SetAttributes --> CreateContent
    CreateContent --> MapElements
    MapElements --> ProcessElements
    ProcessElements --> CheckNote
    CheckNote -->|"Yes"| CreateScriptNote
    CheckNote -->|"No"| CreateParagraph
    CreateScriptNote --> AddText
    CreateParagraph --> SetType
    SetType --> AddText
    AddText --> ProcessElements
    ProcessElements -->|"Complete"| AddElementSettings
    AddElementSettings --> Return
```

The element mapping from Trelby to FDX:
- ACTION → Action
- CHARACTER → Character
- DIALOGUE → Dialogue
- PAREN → Parenthetical
- SCENE → Scene Heading
- SHOT → Shot
- TRANSITION → Transition
- NOTE → Action (wrapped in ScriptNote)
- ACTBREAK → New Act (with custom ElementSettings)

Sources: [trelby/screenplay.py:600-647]()

## Fountain Export

The Fountain export creates a document in the Fountain format, a plain text markup language for screenplays that can be imported into various screenwriting applications.

### Implementation Details

The `generateFountain()` method converts the screenplay to the Fountain format. Fountain uses a set of simple markup rules to indicate different screenplay elements.

```mermaid
flowchart TD
    Start["Start generateFountain()"]
    GetElements["Get elements as list"]
    GenerateTitlePage["Generate title page content"]
    ProcessElements["Process elements"]
    CheckElementType["Check element type"]
    FormatScene["Format scene heading"]
    FormatAction["Format action"]
    FormatCharacter["Format character"]
    FormatDialogue["Format dialogue"]
    FormatTransition["Format transition"]
    FormatNote["Format note"]
    FormatActBreak["Format act break"]
    FormatShot["Format shot"]
    Join["Join lines"]
    Return["Return Fountain document"]
    
    Start --> GetElements
    GetElements --> GenerateTitlePage
    GenerateTitlePage --> ProcessElements
    ProcessElements --> CheckElementType
    CheckElementType -->|"SCENE"| FormatScene
    CheckElementType -->|"ACTION"| FormatAction
    CheckElementType -->|"CHARACTER"| FormatCharacter
    CheckElementType -->|"DIALOGUE"| FormatDialogue
    CheckElementType -->|"TRANSITION"| FormatTransition
    CheckElementType -->|"NOTE"| FormatNote
    CheckElementType -->|"ACTBREAK"| FormatActBreak
    CheckElementType -->|"SHOT"| FormatShot
    FormatScene --> ProcessElements
    FormatAction --> ProcessElements
    FormatCharacter --> ProcessElements
    FormatDialogue --> ProcessElements
    FormatTransition --> ProcessElements
    FormatNote --> ProcessElements
    FormatActBreak --> ProcessElements
    FormatShot --> ProcessElements
    ProcessElements -->|"Complete"| Join
    Join --> Return
```

Fountain-specific formatting:
- Scene headings may be prefixed with a "." if they don't match standard scene heading patterns
- Transitions that don't end with "TO:" are prefixed with ">"
- Notes are wrapped in "[[ ]]"
- Act breaks are wrapped in ">" and "<"
- Forced line breaks in dialogue are handled with two spaces at the end of a line

Sources: [trelby/screenplay.py:649-744]()

## Export Dialog and User Interface

The export functionality is accessible through the "Export Script" option in the application. The export dialog allows the user to select the format and destination file.

### Implementation Details

The export process is handled by the `OnExportScript()` method in the `MyCtrl` class. The method shows a file dialog with all available export formats, then generates the appropriate data based on the selected format.

```mermaid
flowchart TD
    Start["Start OnExportScript()"]
    GetExportable["Get exportable screenplay"]
    ShowFileDialog["Show file dialog with format options"]
    UserSelect["User selects format and file"]
    CheckFormat["Check selected format"]
    FormatPDF["PDF selected"]
    FormatRTF["RTF selected"]
    FormatFDX["FDX selected"]
    FormatHTML["HTML selected"]
    FormatFountain["Fountain selected"]
    FormatText["Text selected"]
    CallGenerator["Call appropriate generator"]
    AddFileSuffix["Add file extension"]
    WriteFile["Write data to file"]
    Return["Return to main interface"]
    
    Start --> GetExportable
    GetExportable -->|"Success"| ShowFileDialog
    GetExportable -->|"Cancelled"| Return
    ShowFileDialog --> UserSelect
    UserSelect -->|"OK"| CheckFormat
    UserSelect -->|"Cancel"| Return
    CheckFormat --> FormatPDF
    CheckFormat --> FormatRTF
    CheckFormat --> FormatFDX
    CheckFormat --> FormatHTML
    CheckFormat --> FormatFountain
    CheckFormat --> FormatText
    FormatPDF --> CallGenerator
    FormatRTF --> CallGenerator
    FormatFDX --> CallGenerator
    FormatHTML --> CallGenerator
    FormatFountain --> CallGenerator
    FormatText --> CallGenerator
    CallGenerator --> AddFileSuffix
    AddFileSuffix --> WriteFile
    WriteFile --> Return
```

Sources: [trelby/trelbyctrl.py:1034-1081]()

## Common Elements Across Export Formats

All export formats share some common processing patterns:

1. **Element Type Handling**: Each export format maps Trelby's internal element types to format-specific representations.
2. **Text Capitalization**: Elements that should be capitalized according to screenplay format (like scene headings) are handled consistently.
3. **Indentation and Spacing**: Each format implements appropriate indentation and spacing for screenplay elements.
4. **Line Break Handling**: Different types of line breaks (space, forced, none, last) are handled appropriately for each format.

The following table summarizes the key differences between export formats:

| Format | File Extension | Special Features | Implementation Method |
|--------|---------------|------------------|----------------------|
| Plain Text | .txt | Optional page markers | `generateText()` |
| HTML | .html | CSS styling, optional notes | `generateHtml()` |
| RTF | .rtf | Full formatting control, style definitions | `generateRTF()` |
| FDX | .fdx | Compatible with Final Draft, script notes | `generateFDX()` |
| Fountain | .fountain | Simple markup language, title page support | `generateFountain()` |

Sources: [trelby/screenplay.py:450-845](), [trelby/trelbyctrl.py:1034-1081]()

## Export Data Flow

The following diagram shows the data flow during the export process, from the internal screenplay representation to the exported file:

```mermaid
flowchart TD
    subgraph "Internal Data"
        Lines["Screenplay Lines"]
        Config["Script Configuration"]
        Titles["Title Pages"]
        Headers["Headers"]
    end
    
    subgraph "Processing Functions"
        GetExportable["getExportable()"]
        CheckErrors["Check for errors"]
        RemoveNotes["Remove notes if configured"]
        Paginate["Paginate screenplay"]
        ElementsList["getElementsAsList()"]
    end
    
    subgraph "Format Generation"
        GenerateText["generateText()"]
        GenerateHTML["generateHtml()"]
        GenerateRTF["generateRTF()"]
        GenerateFDX["generateFDX()"]
        GenerateFountain["generateFountain()"]
    end
    
    subgraph "Output"
        TextFile["Plain Text File"]
        HTMLFile["HTML File"]
        RTFFile["RTF File"]
        FDXFile["FDX File"]
        FountainFile["Fountain File"]
    end
    
    Lines --> GetExportable
    Config --> GetExportable
    Titles --> GetExportable
    Headers --> GetExportable
    
    GetExportable --> CheckErrors
    CheckErrors --> RemoveNotes
    RemoveNotes --> Paginate
    
    Paginate --> ElementsList
    Paginate --> GenerateText
    Paginate --> GenerateHTML
    Paginate --> GenerateRTF
    
    ElementsList --> GenerateFDX
    ElementsList --> GenerateFountain
    
    GenerateText --> TextFile
    GenerateHTML --> HTMLFile
    GenerateRTF --> RTFFile
    GenerateFDX --> FDXFile
    GenerateFountain --> FountainFile
```

Sources: [trelby/screenplay.py:450-845](), [trelby/trelbyctrl.py:399-425](), [trelby/trelbyctrl.py:1034-1081]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- debian/changelog
- doc/version.xml
- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/config.py
- trelby/misc.py
- trelby/util.py

</details>



This document describes Trelby's configuration system, which manages both global application settings and script-specific settings. The configuration system provides a framework for storing, loading, saving, and applying various settings that control the behavior and appearance of the application.

## Configuration Architecture

The Trelby configuration system is built around several core classes that manage different aspects of the application's settings. These classes form a hierarchy that allows both global and script-specific settings to coexist.

```mermaid
classDiagram
    class "ConfigGlobal" {
        +types: dict
        +commands: list
        +load(string)
        +save(): string
        +recalc()
        +getType(lineType)
    }
    
    class "Config" {
        +types: dict
        +pdfFonts: dict
        +load(string)
        +save(): string
        +recalc()
        +getType(lineType)
    }
    
    class "ConfigGui" {
        +fonts: list
        +tt2fi(TextType)
        +lt2textColor(lineType)
    }
    
    class "TypeGlobal" {
        +lt: lineType
        +ti: TypeInfo
        +newTypeEnter
        +newTypeTab
        +nextTypeTab
        +prevTypeTab
    }
    
    class "Type" {
        +lt: lineType
        +ti: TypeInfo
        +screen: TextType
        +export: TextType
        +beforeSpacing
        +intraSpacing
        +indent
        +width
    }
    
    class "TextType" {
        +isCaps: bool
        +isBold: bool
        +isItalic: bool
        +isUnderlined: bool
    }
    
    class "Command" {
        +name: string
        +desc: string
        +keys: list
        +isMovement: bool
        +isFixed: bool
        +isMenu: bool
    }
    
    ConfigGlobal "1" -- "*" TypeGlobal: contains
    ConfigGlobal "1" -- "*" Command: contains
    Config "1" -- "*" Type: contains
    Config "1" -- "*" PDFFontInfo: contains
    Type "1" -- "2" TextType: contains
```

**Diagram: Configuration System Classes**

Sources: [trelby/config.py:372-605](), [trelby/config.py:608-1106](), [trelby/config.py:1357-1483]()

The configuration system consists of three main components:

1. **ConfigGlobal** - Manages application-wide settings that apply regardless of which script is open
2. **Config** - Manages script-specific settings that are stored with each screenplay file
3. **ConfigGui** - Handles GUI-specific settings, particularly fonts and colors that need wxWidgets objects

Each script element type (Scene, Action, Character, etc.) has its configuration managed through **Type** objects (for script-specific settings) and **TypeGlobal** objects (for global behavior).

## Configuration Data Flow

This diagram illustrates how configuration data flows through the Trelby application:

```mermaid
flowchart TD
    subgraph "Storage"
        ConfigFiles["Config Files"]
        ScriptFiles["Script Files"]
    end
    
    subgraph "Configuration Objects"
        ConfigGlobal["ConfigGlobal\n(Global settings)"]
        Config["Config\n(Script-specific settings)"]
        ConfigGui["ConfigGui\n(UI rendering settings)"]
    end
    
    subgraph "Application Components"
        MyApp["MyApp"]
        MyFrame["MyFrame"]
        MyCtrl["MyCtrl\n(Editor component)"]
        Screenplay["Screenplay\n(Data model)"]
    end
    
    ConfigFiles --> ConfigGlobal
    ScriptFiles --> Config
    ConfigGlobal --> ConfigGui
    ConfigGlobal --> MyApp
    ConfigGlobal --> MyFrame
    Config --> Screenplay
    ConfigGui --> MyCtrl
    Config --> MyCtrl
```

**Diagram: Configuration Data Flow**

Sources: [trelby/config.py:372-605](), [trelby/config.py:608-1106](), [trelby/misc.py:15-75]()

Configuration settings flow from storage files into the appropriate configuration objects, which are then used by various components of the application. The `ConfigGlobal` object influences application-wide behavior, while the `Config` object controls script-specific formatting and behavior.

## Configuration File Locations

Trelby stores its configuration in platform-specific locations:

| Platform | Configuration Path |
|----------|-------------------|
| Unix/Linux | `~/.config/trelby` or `~/.trelby` |
| Windows | `%USERPROFILE%\Trelby\conf` |

The file path is determined during application initialization in `misc.init()`:

Sources: [trelby/misc.py:23-73]()

## Script-Specific Configuration (Config)

The `Config` class manages script-specific settings that control how a particular screenplay is formatted and behaves. These settings are stored within the screenplay file itself.

### Key Script-Specific Settings

- **Element formatting**: Indent, width, spacing for each element type (Action, Character, Dialogue, etc.)
- **Font settings**: Font size, styles (bold, italic, etc.) for screen display and export
- **Page settings**: Margins, paper size, pagination rules
- **PDF generation options**: TOC settings, scene numbers, notes handling

```mermaid
flowchart TD
    subgraph "Config"
        ScriptSettings["Script Settings"]
        ElementTypes["Element Types"]
        PDFSettings["PDF Settings"]
    end
    
    subgraph "Element Types"
        Scene["Scene"]
        Action["Action"]
        Character["Character"]
        Dialogue["Dialogue"]
        Paren["Parenthetical"]
        Transition["Transition"]
        Shot["Shot"]
        Note["Note"]
    end
    
    subgraph "Settings Per Element"
        Formatting["Formatting\n- beforeSpacing\n- intraSpacing\n- indent\n- width"]
        ScreenStyle["Screen Display\n- isCaps\n- isBold\n- isItalic\n- isUnderlined"]
        ExportStyle["Export Format\n- isCaps\n- isBold\n- isItalic\n- isUnderlined"]
    end
    
    ScriptSettings --> ElementTypes
    ElementTypes --> Scene & Action & Character & Dialogue & Paren & Transition & Shot & Note
    Scene --> Formatting & ScreenStyle & ExportStyle
```

**Diagram: Script-Specific Configuration Structure**

Sources: [trelby/config.py:372-605](), [tests/fixtures/test.trelby:1-134]()

The `Config` class stores each element type's formatting in a dictionary called `types`, where the keys are line types (constants like `screenplay.ACTION`, `screenplay.CHARACTER`) and values are `Type` objects containing all formatting parameters.

### Configuration in Script Files

Script-specific configuration is stored at the beginning of each screenplay file, within a section marked by `#Begin-Config` and `#End-Config` tags. This can be seen in the sample script file:

Sources: [tests/fixtures/test.trelby:1-134]()

## Global Configuration (ConfigGlobal)

The `ConfigGlobal` class manages application-wide settings that apply to all scripts and affect general application behavior.

### Key Global Settings

- **Keyboard shortcuts**: Mapping of keys to commands
- **Element type behavior**: What happens when pressing Enter/Tab in each element type
- **Colors**: Default colors for the UI elements
- **Fonts**: Font specifications for normal, bold, italic, and bold-italic text
- **Application behavior**: Capitalization rules, auto-pagination, mouse wheel behavior

```mermaid
flowchart TD
    subgraph "ConfigGlobal"
        GeneralSettings["General Settings"]
        TypeBehaviors["Element Type Behaviors"]
        Commands["Commands/Keyboard Shortcuts"]
        Colors["Colors"]
    end
    
    subgraph "Element Type Behaviors"
        EnterBehavior["New Type on Enter"]
        TabBehavior["New Type on Tab"]
        NextTabBehavior["Next Type on Tab"]
        PrevTabBehavior["Prev Type on Shift+Tab"]
    end
    
    GeneralSettings --> Settings["- capitalize\n- capitalizeI\n- recenterOnScroll\n- paginateInterval\n- splashTime"]
    TypeBehaviors --> EnterBehavior & TabBehavior & NextTabBehavior & PrevTabBehavior
    Commands --> KeyboardShortcuts["Keyboard Shortcuts\n(e.g., Ctrl+S for save)"]
```

**Diagram: Global Configuration Structure**

Sources: [trelby/config.py:608-1106]()

The most extensive part of the global configuration is the command system, which maps keyboard shortcuts to specific functions in the application. Each command has properties like:
- Name and description
- Default key combinations 
- Flags for special behavior (movement commands, fixed commands, menu-related commands)

### ElementType Navigation Flow

A key aspect of the global configuration is controlling how elements transition to other element types when using Tab and Enter:

```mermaid
flowchart LR
    Scene --> |"Enter"| Action
    Scene --> |"Tab"| Character
    
    Action --> |"Enter"| Action
    Action --> |"Tab"| Character
    
    Character --> |"Enter"| Dialogue
    Character --> |"Tab"| Parenthetical
    
    Dialogue --> |"Enter"| Character
    Dialogue --> |"Tab"| Action
    
    Parenthetical --> |"Enter"| Dialogue
    Parenthetical --> |"Tab"| Action
    
    Transition --> |"Enter"| Scene
    
    Note --> |"Enter"| Action
```

**Diagram: Element Type Navigation Flow**

Sources: [trelby/config.py:622-684](), [tests/test_changetype.py:1-68]()

## GUI Configuration (ConfigGui)

The `ConfigGui` class handles GUI-specific settings, particularly those that involve wxWidgets objects that cannot be directly serialized. It translates color and font settings from `ConfigGlobal` into actual wxWidgets objects:

- **Fonts**: Converts font specifications to wxFont objects
- **Colors**: Converts color values to wxColour objects
- **Pens and Brushes**: Creates wxPen and wxBrush objects for drawing

Sources: [trelby/config.py:1357-1483]()

## Configuration System Initialization

The configuration system is initialized when Trelby starts up:

1. Default paths are determined based on platform in `misc.init()`
2. Default configuration objects are created with sensible defaults
3. Configuration files are loaded if they exist
4. Platform-specific adjustments are made (like setting appropriate default fonts)

```mermaid
sequenceDiagram
    participant App as "Trelby Application"
    participant Misc as "misc.py"
    participant ConfigGl as "ConfigGlobal"
    participant ConfigObj as "Config"
    participant ConfigGuiObj as "ConfigGui"
    
    App->>Misc: init()
    Misc->>Misc: Determine platform
    Misc->>Misc: Set confPath
    App->>ConfigGl: Create instance
    ConfigGl->>ConfigGl: setupVars()
    ConfigGl->>ConfigGl: Set defaults
    App->>ConfigGl: load(config_str)
    ConfigGl->>ConfigGl: Parse and apply settings
    App->>ConfigGl: setDefaults()
    ConfigGl->>ConfigGl: setDefaultFonts()
    ConfigGl->>ConfigGl: findPDFViewer()
    App->>ConfigGuiObj: Create instance(ConfigGl)
    ConfigGuiObj->>ConfigGuiObj: Convert colors to wxColours
    ConfigGuiObj->>ConfigGuiObj: Create fonts, pens, brushes
    App->>ConfigObj: Create instance for script
    ConfigObj->>ConfigObj: Set default element types
    App->>ConfigObj: load(script_config)
```

**Diagram: Configuration Initialization Process**

Sources: [trelby/misc.py:23-73](), [trelby/config.py:372-467](), [trelby/config.py:608-1106](), [trelby/config.py:1357-1483]()

## Saving and Loading Configuration

### Configuration Loading

Configuration is loaded from string format using the `load()` methods of the respective configuration classes. For example, when loading a screenplay file, the configuration section is extracted and passed to `Config.load()`:

Sources: [trelby/config.py:538-549](), [trelby/config.py:1211-1224]()

### Configuration Saving

When saving configuration, the `save()` methods convert the settings to string format:

Sources: [trelby/config.py:551-561](), [trelby/config.py:1226-1236]()

## Example: Element Type Configuration

The following table shows some of the default settings for different element types as defined in the `Config` class:

| Element Type | Indent | Width | Before Spacing | Screen Caps | Export Caps |
|--------------|--------|-------|---------------|------------|------------|
| Scene        | 0      | 60    | 10            | Yes        | Yes        |
| Action       | 0      | 60    | 10            | No         | No         |
| Character    | 22     | 38    | 10            | Yes        | Yes        |
| Dialogue     | 10     | 35    | 0             | No         | No         |
| Parenthetical| 16     | 25    | 0             | No         | No         |
| Transition   | 45     | 20    | 10            | Yes        | Yes        |
| Shot         | 0      | 60    | 10            | Yes        | Yes        |
| Note         | 5      | 55    | 10            | No         | No         |

Sources: [trelby/config.py:387-453](), [tests/fixtures/test.trelby:16-133]()

## Related Pages

For more information about how screenplay formatting works with the configuration system, see the [Screenplay Data Model](#2.2).

For details on the editor components that use this configuration, see [UI Components](#2.1).

For information on import and export systems that interact with configuration, see [Export and Rendering](#4).

---

# Page: Global Configuration

# Global Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/config.py
- trelby/misc.py
- trelby/util.py

</details>



The Global Configuration system in Trelby manages application-wide settings that affect all scripts and the overall behavior of the application. It handles everything from keyboard shortcuts and UI appearance to element type behaviors and application preferences. For script-specific configuration settings that control formatting and appearance of individual scripts, see [Script-Specific Configuration](#5.2).

## Configuration Storage and Location

Trelby stores global configuration data in a platform-specific location determined during application initialization:

```mermaid
flowchart TD
    subgraph "Platform Detection"
        init["misc.init()"]
        isWin{"Is Windows?"}
        isUnix{"Is Unix/Linux?"}
    end
    
    subgraph "Configuration Path"
        winPath["USERPROFILE\Trelby\conf"]
        unixXDG["XDG_CONFIG_HOME/trelby"]
        unixHome["HOME/.trelby"]
        unixFallback["HOME/.config/trelby"]
    end
    
    init --> isWin
    isWin -- Yes --> winPath
    isWin -- No --> isUnix
    isUnix -- Yes --> xdgCheck{"XDG_CONFIG_HOME\ndefined?"}
    xdgCheck -- Yes --> unixXDG
    xdgCheck -- No --> homeCheck{"~/.trelby\nexists?"}
    homeCheck -- Yes --> unixHome
    homeCheck -- No --> unixFallback
```

Sources: [trelby/misc.py:11-73]()

The configuration path is determined in `misc.init()` based on the operating system:
- On Windows: `%USERPROFILE%\Trelby\conf`
- On Unix/Linux:
  - `$XDG_CONFIG_HOME/trelby` if XDG_CONFIG_HOME is defined
  - `$HOME/.trelby` if it already exists
  - `$HOME/.config/trelby` otherwise

## Key Components of Global Configuration

### ConfigGlobal Class

The `ConfigGlobal` class is the central component of the global configuration system. It contains all application-wide settings and provides methods for loading, saving, and manipulating these settings.

```mermaid
classDiagram
    class ConfigGlobal {
        +types: dict
        +commands: list
        +load(string)
        +save(): string
        +recalc()
        +getType(lineType)
        +setDefaults()
        +addShiftKeys()
        +removeKey(cmd, key)
        +getConflictingKeys()
    }
    
    class TypeGlobal {
        +lt: int
        +ti: TypeInfo
        +newTypeEnter: int
        +newTypeTab: int
        +nextTypeTab: int
        +prevTypeTab: int
        +save(prefix): string
        +load(vals, prefix)
    }
    
    class Command {
        +name: string
        +desc: string
        +keys: list
        +isMovement: bool
        +isFixed: bool
        +isMenu: bool
        +scrollDirection: int
        +save(prefix): string
        +load(vals, prefix)
    }
    
    ConfigGlobal "1" --> "many" TypeGlobal: contains
    ConfigGlobal "1" --> "many" Command: contains
```

Sources: [trelby/config.py:608-1301]()

### Element Type Behaviors

The global configuration defines how different element types (Scene, Character, Dialogue, etc.) behave, particularly what happens when users press Enter or Tab:

| Element Type | Enter Creates | Tab Creates | Next Tab | Previous Tab |
|--------------|---------------|-------------|----------|--------------|
| Scene        | Action        | Character   | Action   | Transition   |
| Action       | Action        | Character   | Character| Character    |
| Character    | Dialogue      | Parenthetical | Action | Action       |
| Dialogue     | Character     | Action      | Parenthetical | Action  |
| Parenthetical| Dialogue      | Action      | Character| Dialogue     |
| Transition   | Scene         | Transition  | Scene    | Character    |
| Shot         | Action        | Character   | Action   | Scene        |
| Act Break    | Scene         | Action      | Scene    | Scene        |
| Note         | Action        | Character   | Action   | Character    |

Sources: [trelby/config.py:622-684]()

### Keyboard Commands

The global configuration manages all keyboard shortcuts in the application through the `Command` class. Each command has:

- A unique name
- A description
- A list of key bindings (which can be modified by the user)
- Various flags (isMovement, isFixed, isMenu)
- A scroll direction (for movement commands)

Some important aspects of keyboard commands:

1. **Fixed Commands**: Some commands have fixed key bindings that cannot be changed (Tab, Enter, Quit, etc.)
2. **Movement Commands**: Commands that move the cursor have special handling to support selection when combined with the Shift key
3. **Conflict Detection**: The system can detect and report conflicts where multiple commands share the same key binding

Sources: [trelby/config.py:687-1102](), [trelby/config.py:205-296]()

```mermaid
flowchart TD
    subgraph "Command Processing"
        keyEvent["Key Event"]
        findCmd["Find matching command"]
        isFixed{"Is Fixed\nCommand?"}
        execute["Execute command"]
    end
    
    subgraph "Command Storage"
        cmdList["Commands List"]
        fixedCmds["Fixed commands:\n- Tab\n- Enter\n- Escape\n- etc."]
        movementCmds["Movement commands:\n- MoveLeft\n- MoveRight\n- etc."]
        menuCmds["Menu commands:\n- NewScript\n- OpenScript\n- etc."]
    end
    
    keyEvent --> findCmd
    findCmd --> isFixed
    isFixed -- Yes --> execute
    isFixed -- No --> checkConflict{"Check for\nconflicts"}
    checkConflict --> execute
    
    cmdList --- fixedCmds
    cmdList --- movementCmds
    cmdList --- menuCmds
```

Sources: [trelby/config.py:687-1102]()

### UI Settings

The global configuration stores various UI-related settings:

1. **Fonts**: Default fonts for normal, bold, italic, and bold-italic text
2. **Colors**: Color settings for various UI elements (text, workspace, page border, selection, cursor, etc.)
3. **Display Options**: Settings for showing page breaks, margins, etc.

These settings are defined in the `ConfigGlobal` class but are converted to wxPython-specific objects in the `ConfigGui` class for actual use in the UI.

Sources: [trelby/config.py:1107-1208](), [trelby/config.py:1357-1483]()

## Configuration Loading and Saving

The configuration system uses a custom serialization system through the `mypickle` module to load and save settings:

```mermaid
sequenceDiagram
    participant Application
    participant ConfigGlobal
    participant mypickle.Vars
    participant Storage
    
    Application->>ConfigGlobal: load(configString)
    ConfigGlobal->>mypickle.Vars: makeVals(configString)
    mypickle.Vars-->>ConfigGlobal: returns parsed values
    ConfigGlobal->>ConfigGlobal: load values into attributes
    ConfigGlobal->>ConfigGlobal: recalc()
    
    Application->>ConfigGlobal: save()
    ConfigGlobal->>mypickle.Vars: save("", self)
    mypickle.Vars-->>ConfigGlobal: returns serialized attributes
    ConfigGlobal->>ConfigGlobal: save TypeGlobal and Command data
    ConfigGlobal-->>Application: returns complete config string
    Application->>Storage: write config file
```

Sources: [trelby/config.py:1211-1236]()

The configuration can be loaded from a string using the `load` method and saved to a string using the `save` method. The `recalc` method is called after loading to ensure all values are valid and to calculate any derived values.

## Integration with the Application

The global configuration is integrated with the main application through several mechanisms:

```mermaid
flowchart LR
    subgraph "Configuration System"
        direction TB
        ConfigGlobal["ConfigGlobal"]
        ConfigGui["ConfigGui"]
        TypeGlobal["TypeGlobal"]
        Command["Command"]
    end
    
    subgraph "Application Components"
        direction TB
        MyApp["MyApp"]
        MyFrame["MyFrame"]
        MyCtrl["MyCtrl"]
        KeyHandling["Key Event Handling"]
        ElementTypes["Element Type Management"]
    end
    
    ConfigGlobal --> ConfigGui: "provides data for"
    ConfigGlobal --> TypeGlobal: "contains"
    ConfigGlobal --> Command: "contains"
    
    ConfigGlobal --> MyApp: "influences startup"
    ConfigGui --> MyFrame: "defines appearance"
    TypeGlobal --> ElementTypes: "defines behavior"
    Command --> KeyHandling: "defines mappings"
```

Sources: [trelby/config.py:608-1301](), [trelby/config.py:1357-1483]()

## Default Settings Management

The global configuration includes mechanisms for setting appropriate defaults based on the platform:

1. **Default Fonts**: The `setDefaultFonts` method sets appropriate default fonts for the current platform
2. **PDF Viewer**: The `findPDFViewer` method attempts to find an appropriate PDF viewer on the system
3. **Platform-Specific Settings**: Various other settings have platform-specific defaults

Sources: [trelby/config.py:1304-1352]()

## Validation and Error Handling

The global configuration includes several mechanisms to ensure valid configuration:

1. **Value Clamping**: Numeric values are clamped to their allowed ranges
2. **Command Order Validation**: Checks that commands are listed in alphabetical order
3. **Font Validation**: Ensures that font settings are valid, with fallbacks for invalid fonts
4. **Conflict Detection**: Provides a method to detect conflicting key bindings

Sources: [trelby/config.py:1237-1244](), [trelby/config.py:1304-1352]()

## Inter-Config Relationships

The global configuration system interacts with other configuration components in Trelby:

```mermaid
flowchart TD
    subgraph "Configuration Components"
        ConfigGlobal["ConfigGlobal\n(Application-wide settings)"]
        Config["Config\n(Script-specific settings)"]
        ConfigGui["ConfigGui\n(GUI-specific settings)"]
    end
    
    subgraph "Element Type Information"
        TypeInfo["TypeInfo\n(Static element type info)"]
        TypeGlobal["TypeGlobal\n(Global element type settings)"]
        Type["Type\n(Script-specific element settings)"]
    end
    
    ConfigGlobal --> ConfigGui: "provides data for"
    ConfigGlobal --> TypeGlobal: "contains"
    Config --> Type: "contains"
    
    TypeInfo --> TypeGlobal: "referenced by"
    TypeInfo --> Type: "referenced by"
    
    ConfigGlobal -.-> Config: "influences defaults"
```

Sources: [trelby/config.py:82-167](), [trelby/config.py:608-1301](), [trelby/config.py:372-605]()

The global configuration provides the foundation for script-specific configuration, but script-specific settings can override many of the global defaults to customize the appearance and behavior for individual scripts.

---

# Page: Script-Specific Configuration

# Script-Specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- setup.cfg
- tests/fixtures/test.trelby
- tests/test_changetype.py
- tests/test_movement.py
- trelby/config.py
- trelby/misc.py
- trelby/screenplay.py
- trelby/trelbyctrl.py
- trelby/util.py

</details>



Script-specific configuration in Trelby allows each screenplay to have its own formatting settings that control how the text appears on screen, how it's exported to PDF, and other script-specific behaviors. This is separate from the global configuration, which applies across all scripts in the application. For information about global settings, see [Global Configuration](#5.1).

## Overview

Script-specific configuration controls various aspects of screenplay formatting, including:
- Element types (Scene, Action, Character, etc.)
- Page dimensions and margins
- Font sizes
- Page break rules
- PDF export settings

These settings are stored within each screenplay file and loaded when the script is opened.

```mermaid
graph TD
    subgraph "Script-Specific Configuration"
        Config["Config"]
        Type["Type (Element Formatting)"]
        PDFFontInfo["PDFFontInfo"]
        TextType["TextType"]
    end
    
    subgraph "Script File"
        Screenplay["Screenplay"]
        Lines["Lines (Script Content)"]
        SavedConfig["Saved Configuration"]
    end
    
    Config --> |"contains"| Type
    Type --> |"has"| TextType
    Config --> |"contains"| PDFFontInfo
    Screenplay --> |"has"| Config
    Screenplay --> |"has"| Lines
    Screenplay --> |"saves/loads"| SavedConfig
```

Sources: [trelby/config.py:372-447](), [trelby/screenplay.py:51-66](), [trelby/screenplay.py:172-187]()

## Configuration Structure

### Configuration Classes

The script-specific configuration is primarily managed through the `Config` class, which contains settings specific to each script.

```mermaid
classDiagram
    class Config {
        +fontSize: int
        +paperWidth: float
        +paperHeight: float
        +margins: float
        +types: dict
        +pdfFonts: dict
        +load(string)
        +save()
        +recalc()
        +getType(lineType)
        +getPDFFont(fontType)
    }
    
    class Type {
        +lt: int
        +indent: int
        +width: int
        +beforeSpacing: int
        +intraSpacing: int
        +screen: TextType
        +export: TextType
        +load()
        +save()
    }
    
    class TextType {
        +isCaps: bool
        +isBold: bool
        +isItalic: bool
        +isUnderlined: bool
        +load()
        +save()
    }
    
    class PDFFontInfo {
        +name: string
        +style: int
        +pdfName: string
        +filename: string
        +load()
        +save()
        +refresh()
    }
    
    Config "1" --> "*" Type: contains
    Type "1" --> "2" TextType: has
    Config "1" --> "*" PDFFontInfo: contains
```

Sources: [trelby/config.py:372-565](), [trelby/config.py:97-116](), [trelby/config.py:119-166](), [trelby/config.py:308-370]()

## Element Types Configuration

Each script contains configuration for different element types (Scene, Character, Dialogue, etc.). This determines how these elements are formatted both on screen and when exported.

### Element Type Settings

For each element type, the following settings can be configured:

| Setting | Description |
|---------|-------------|
| beforeSpacing | Space before this element (in 1/10 lines) |
| intraSpacing | Space between lines within this element (in 1/10 lines) |
| indent | Left indent in characters |
| width | Maximum width in characters |
| Screen formatting | Caps, bold, italic, underline for on-screen display |
| Export formatting | Caps, bold, italic, underline for exported files |

Sources: [trelby/config.py:119-166](), [trelby/config.py:387-453]()

### Default Element Types

Trelby provides default configurations for the following element types:

| Element Type | Description | Default Indent | Default Width |
|--------------|-------------|---------------|--------------|
| Scene | Scene headings | 0 | 60 |
| Action | Action descriptions | 0 | 60 |
| Character | Character names | 22 | 38 |
| Dialogue | Character dialogue | 10 | 35 |
| Parenthetical | Parenthetical directions | 16 | 25 |
| Transition | Scene transitions | 45 | 20 |
| Shot | Camera shots | 0 | 60 |
| Note | Script notes | 5 | 55 |
| Act Break | Act breaks | 25 | 10 |

Sources: [trelby/config.py:387-453](), [tests/fixtures/test.trelby:16-133]()

## Page and Text Settings

Script-specific configuration also includes settings related to page dimensions, text size, and page formatting.

### Page Settings

| Setting | Description | Default Value |
|---------|-------------|---------------|
| fontSize | Font size in points | 12 |
| paperWidth | Paper width in mm | 210.0 |
| paperHeight | Paper height in mm | 297.0 |
| marginTop | Top margin in mm | 12.7 |
| marginBottom | Bottom margin in mm | 25.4 |
| marginLeft | Left margin in mm | 38.1 |
| marginRight | Right margin in mm | 25.4 |

Sources: [trelby/config.py:471-482](), [tests/fixtures/test.trelby:3-9]()

### Page Break Settings

Page breaks are controlled by the following settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| pbActionLines | Minimum action lines to keep together at page end | 2 |
| pbDialogueLines | Minimum dialogue lines to keep together at page end | 2 |
| sceneContinueds | Whether to add "CONTINUED" notes for scenes spanning pages | False |
| sceneContinuedIndent | Indent for scene continued text | 45 |

Sources: [trelby/config.py:485-494](), [tests/fixtures/test.trelby:10-13]()

## PDF Export Settings

Script-specific configuration includes several settings related to PDF generation:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| pdfShowSceneNumbers | Whether to show scene numbers in PDF | False |
| pdfIncludeTOC | Whether to include a table of contents | True |
| pdfShowTOC | Whether to show TOC by default when PDF opens | True |
| pdfOpenOnCurrentPage | Whether to open PDF at current editing position | True |
| pdfRemoveNotes | Whether to remove Note elements in PDF output | False |
| pdfOutlineNotes | Whether to draw rectangles around Note elements | True |
| pdfShowMargins | Whether to show margin guides | False |
| pdfShowLineNumbers | Whether to show line numbers | False |

Sources: [trelby/config.py:497-518](), [tests/fixtures/test.trelby:14-15]()

### PDF Font Configuration

Each script can have custom font settings for PDFs:

```mermaid
graph TD
    subgraph "PDF Fonts"
        Normal["Normal Font"]
        Bold["Bold Font"]
        Italic["Italic Font"]
        BoldItalic["Bold-Italic Font"]
    end
    
    subgraph "Font Settings"
        PdfName["PDF Font Name"]
        Embed["Embed Font File"]
    end
    
    Normal --> PdfName
    Normal --> Embed
    Bold --> PdfName
    Bold --> Embed
    Italic --> PdfName
    Italic --> Embed
    BoldItalic --> PdfName
    BoldItalic --> Embed
```

Sources: [trelby/config.py:308-370](), [trelby/config.py:456-465]()

## Saving and Loading Configuration

Script-specific configuration is saved as part of the screenplay file itself. When saving a screenplay, the configuration is included at the beginning of the file.

### Configuration in Script Files

A screenplay file includes configuration sections, including script-specific configuration:

```
#Version 3
#Begin-Config 
FontSize:12
Margin/Bottom:25.40
...
Element/Action/Export/Underlined:False
#End-Config 
```

Sources: [trelby/screenplay.py:172-215](), [tests/fixtures/test.trelby:1-134]()

### Loading Configuration

When loading a screenplay, the script-specific configuration is extracted and applied to the script:

```mermaid
sequenceDiagram
    participant File as "Script File"
    participant SP as "Screenplay"
    participant Cfg as "Config"
    
    File->>SP: load(string)
    SP->>Cfg: load(configString)
    Note over Cfg: Parse configuration values
    Cfg->>Cfg: Load element types
    Cfg->>Cfg: Load PDF fonts
    Cfg->>Cfg: recalc()
    SP->>SP: reformatAll()
    SP->>SP: paginate()
```

Sources: [trelby/screenplay.py:222-396](), [trelby/config.py:538-550]()

## Applying Configuration Changes

When configuration changes are made, they need to be applied to update the screenplay appearance.

### Configuration Application Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Ctrl as "MyCtrl"
    participant SP as "Screenplay"
    participant Cfg as "Config"
    
    UI->>Ctrl: applyCfg(newCfg)
    Ctrl->>SP: applyCfg(newCfg)
    SP->>SP: deepcopy config
    SP->>Cfg: recalc()
    SP->>SP: reformatAll()
    SP->>SP: paginate()
    SP->>SP: markChanged()
    Ctrl->>Ctrl: refreshCache()
    Ctrl->>Ctrl: makeLineVisible()
    Ctrl->>Ctrl: updateScreen()
```

Sources: [trelby/trelbyctrl.py:347-354](), [trelby/screenplay.py:430-443]()

## Effects of Configuration on Screenplay Display

Script-specific configuration directly affects how the screenplay appears both on screen and when exported to PDF or other formats.

### Screen and Export Formatting

Each element type can have different formatting settings for screen display and export:

```mermaid
graph TD
    subgraph "Element Type (e.g., Scene)"
        ScreenFormat["Screen Format"]
        ExportFormat["Export Format"]
    end
    
    subgraph "Screen Format Settings"
        SCaps["All Caps"]
        SBold["Bold"]
        SItalic["Italic"]
        SUnderline["Underlined"]
    end
    
    subgraph "Export Format Settings"
        ECaps["All Caps"]
        EBold["Bold"]
        EItalic["Italic"]
        EUnderline["Underlined"]
    end
    
    ScreenFormat --> SCaps
    ScreenFormat --> SBold
    ScreenFormat --> SItalic
    ScreenFormat --> SUnderline
    
    ExportFormat --> ECaps
    ExportFormat --> EBold
    ExportFormat --> EItalic
    ExportFormat --> EUnderline
```

Sources: [trelby/config.py:97-116](), [trelby/screenplay.py:452-478]()

## Relationship to Other Configuration Components

Script-specific configuration works alongside global configuration to control the complete behavior of the application.

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Configuration System"
        GlobalCfg["ConfigGlobal"]
        ScriptCfg["Config (Script-specific)"]
    end
    
    subgraph "Global Components"
        KeyBindings["Key Bindings"]
        ElementBehavior["Element Type Behavior"]
        AppSettings["Application Settings"]
    end
    
    subgraph "Script-specific Components"
        ElementFormat["Element Type Formatting"]
        PageSettings["Page Settings"]
        PDFSettings["PDF Export Settings"]
    end
    
    GlobalCfg --> KeyBindings
    GlobalCfg --> ElementBehavior
    GlobalCfg --> AppSettings
    
    ScriptCfg --> ElementFormat
    ScriptCfg --> PageSettings
    ScriptCfg --> PDFSettings
    
    GlobalCfg --> |"influences"| ScriptCfg
```

Sources: [trelby/config.py:372-607](), [trelby/config.py:608-1346](), [trelby/screenplay.py:51-66]()

## Programmatic Access to Script-Specific Configuration

Developers working with Trelby can access script-specific configuration through the following interfaces:

### Key Configuration Access Methods

| Method | Purpose |
|--------|---------|
| `screenplay.cfg` | Access the script's Config object |
| `screenplay.applyCfg(newCfg)` | Apply a new configuration |
| `screenplay.saveCfg()` | Generate configuration as string |
| `config.getType(lineType)` | Get configuration for specific element type |
| `config.getPDFFont(fontType)` | Get PDF font configuration |
| `config.recalc()` | Recalculate dependent configuration values |

Sources: [trelby/screenplay.py:430-446](), [trelby/config.py:564-606]()

In summary, script-specific configuration in Trelby provides a comprehensive system for controlling the appearance and behavior of individual screenplays, allowing writers to customize formatting while maintaining standard screenplay structures.

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- debian/compat
- debian/control
- debian/copyright
- debian/source/format

</details>



## Purpose and Scope

This document explains the build system and packaging mechanisms used in Trelby, covering how the application is built from source code, compiled, and packaged for distribution. For information on the internal version management system, see [Version Management](#6.3).

## Build System Overview

Trelby uses a Makefile-based build system to prepare source files for distribution. The build process primarily involves:

1. Compressing data files to reduce package size
2. Generating documentation (HTML manual and man pages)
3. Running tests before packaging
4. Preparing files for Debian packaging

```mermaid
graph TD
    subgraph "Source Files"
        PySrc["Python Source Files"]
        DataFiles["Data Files\n- names.txt\n- dict_en.dat"]
        DocFiles["Documentation Files"]
    end
    
    subgraph "Build Process (Makefile)"
        CompressData["Data Compression"]
        DocGeneration["Documentation Generation"]
        TestSuite["Test Suite (pytest)"]
    end
    
    subgraph "Build Outputs"
        CompressedData["Compressed Data Files\n- names.txt.gz\n- dict_en.dat.gz"]
        HTMLManual["manual.html"]
        ManPage["trelby.1.gz"]
    end
    
    PySrc --> TestSuite
    DataFiles --> CompressData
    DocFiles --> DocGeneration
    
    CompressData --> CompressedData
    DocGeneration --> HTMLManual
    DocGeneration --> ManPage
    
    CompressedData --> Package["Packaging"]
    HTMLManual --> Package
    ManPage --> Package
    TestSuite --> Package
```

Sources: [Makefile:1-24]()

## Makefile Targets

The Makefile defines several key targets for building and packaging Trelby:

| Target | Purpose | Command |
|--------|---------|---------|
| `dist` | Main target to prepare all files for distribution | `make dist` |
| `clean` | Remove all generated files and build artifacts | `make clean` |
| `test` | Run the test suite using pytest | `make test` |

### Data File Compression

Data files are compressed using gzip to reduce the package size:

```mermaid
graph LR
    names["names.txt"] --> gzip1["gzip compression"]
    dict["dict_en.dat"] --> gzip2["gzip compression"]
    
    gzip1 --> namesGz["names.txt.gz"]
    gzip2 --> dictGz["dict_en.dat.gz"]
```

Sources: [Makefile:6-10]()

### Documentation Generation

Documentation is generated in both HTML and man page formats:

```mermaid
graph TD
    docDir["doc/ directory"] --> makeDoc["make -C doc html"]
    docDir --> makeMan["make -C doc manpage"]
    
    makeDoc --> htmlManual["manual.html"]
    makeMan --> manPage["trelby.1.gz"]
    
    htmlManual --> moveHTML["Move to trelby/"]
    manPage --> moveMan["Move to trelby/"]
```

Sources: [Makefile:12-16]()

### Cleaning Build Artifacts

The `clean` target removes all generated files and build directories:

```mermaid
graph LR
    clean["make clean"] --> removePyc["Remove .pyc files"]
    clean --> removeGz["Remove compressed files"]
    clean --> removeDoc["Remove generated docs"]
    clean --> removeBuild["Remove build directories"]
```

Sources: [Makefile:18-20]()

## Debian Packaging

Trelby is packaged for Debian-based Linux distributions using the standard Debian packaging infrastructure.

### Debian Package Configuration

```mermaid
graph TD
    subgraph "debian/"
        control["control\n- Package metadata\n- Dependencies"]
        compat["compat\n- Debhelper compatibility level"]
        copyright["copyright\n- License information"]
        format["source/format\n- 3.0 (native)"]
    end
    
    subgraph "Build System"
        debuild["debuild command"]
    end
    
    control --> debuild
    compat --> debuild
    copyright --> debuild
    format --> debuild
    
    debuild --> deb[".deb package"]
```

Sources: [debian/control:1-39](), [debian/compat:1-2](), [debian/copyright:1-54](), [debian/source/format:1-2]()

### Dependencies

#### Build Dependencies

The `debian/control` file specifies the following build dependencies:

- `debhelper (>= 8)` - Helper scripts for Debian packaging
- `python3-all (>= 3.7)` - For supporting multiple Python versions
- `xsltproc, docbook-xsl` - For documentation generation
- `devscripts, fakeroot` - For package building
- `python3-mock` - For testing
- `dh-python, pybuild-plugin-pyproject` - For Python packaging
- `python3-wxgtk4.0` - wxPython library
- `sgml-base, sgml-data, docbook-xml` - For documentation
- `python3-reportlab, python3-lxml` - For PDF generation and XML processing

#### Runtime Dependencies

The package has the following runtime dependencies:

- `python3-wxgtk4.0` - For the graphical user interface
- `python3-cryptography` - For security features
- `python3-lxml` - For XML processing (imports/exports)

Sources: [debian/control:5-12]()

### Package Description

The Debian package includes a detailed description of Trelby's features, including:

- Screenplay editing with correct format and pagination
- Multi-platform compatibility
- Multiple viewing modes
- Name database with over 200,000 names
- Reporting capabilities
- Script comparison tools
- Import/export functionality
- PDF generation

Sources: [debian/control:13-38]()

## Building from Source

To build Trelby from source, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/trelby/trelby.git
   cd trelby
   ```

2. Install build dependencies (on Debian/Ubuntu):
   ```
   sudo apt-get install python3-wxgtk4.0 python3-lxml python3-reportlab python3-cryptography xsltproc docbook-xsl
   ```

3. Build the project:
   ```
   make dist
   ```

4. To build a Debian package:
   ```
   debuild -us -uc
   ```

5. To run tests:
   ```
   make test
   ```

## Build and Test Workflow

The complete build and test workflow for Trelby is illustrated below:

```mermaid
graph TD
    checkout["Checkout Code"] --> installDeps["Install Dependencies"]
    installDeps --> makeDist["make dist"]
    makeDist --> runTests["make test"]
    
    runTests -- "Pass" --> packaging["Packaging"]
    runTests -- "Fail" --> fixIssues["Fix Issues"]
    fixIssues --> makeDist
    
    packaging --> debianPkg["Debian Package"]
    
    subgraph "Build Artifacts"
        deb["trelby_X.X.X_all.deb"]
    end
    
    debianPkg --> deb
```

Sources: [Makefile:22-23]()

## Conclusion

Trelby uses a straightforward Makefile-based build system combined with standard Debian packaging tools to create distributable packages. The primary build steps involve compressing data files, generating documentation, and running tests before packaging. The Debian packaging configuration handles dependencies and package metadata.

For developers looking to contribute to Trelby, understanding this build system is essential for testing changes and preparing new releases.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- doc/.gitignore
- doc/Makefile
- doc/html-stylesheet-deb.xsl
- doc/html-stylesheet.xsl

</details>



## Purpose and Scope

This document describes the build system used by Trelby to prepare the application for distribution and development. The build system is responsible for compressing data files, generating documentation, running tests, and cleaning generated files. This page focuses on the Makefile-based build process and its components.

For information about Debian packaging specifically, see [Debian Packaging](#6.2).
For information about version management, see [Version Management](#6.3).

## Build System Overview

Trelby uses a Makefile-based build system with two primary Makefiles:

1. The main Makefile in the project root
2. A secondary Makefile in the `doc` directory for documentation generation

The build system performs several key functions:

| Function | Description |
|----------|-------------|
| Data file compression | Compresses dictionary and names database files |
| Documentation generation | Creates HTML manual and man page from DocBook XML sources |
| Test execution | Runs pytest against the codebase |
| Cleanup | Removes generated files and directories |

```mermaid
graph TD
    A["Main Makefile"] --> B["Data Compression"]
    A --> C["Documentation Generation"]
    A --> D["Test Execution"]
    A --> E["Cleanup"]
    
    B --> B1["names.txt.gz"]
    B --> B2["dict_en.dat.gz"]
    
    C --> C1["doc/Makefile"]
    C1 --> C2["HTML Manual"]
    C1 --> C3["Man Page"]
    
    D --> D1["pytest"]
```
**Title: Trelby Build System Overview**

Sources: [Makefile:1-24]()

## Main Makefile Targets

The main Makefile defines several targets that control the build process:

| Target | Purpose |
|--------|---------|
| `dist` | Creates all distribution artifacts (compressed files and documentation) |
| `clean` | Removes all generated files and directories |
| `test` | Executes the test suite using pytest |

### Data File Compression

Two key data files are compressed during the build process:

1. `trelby/names.txt` → `trelby/names.txt.gz` - Contains the database of names for autocompletion
2. `trelby/dict_en.dat` → `trelby/dict_en.dat.gz` - English dictionary for spell checking

The compression is done using the gzip utility with output redirection:

```
gzip -c trelby/names.txt > trelby/names.txt.gz
gzip -c trelby/dict_en.dat > trelby/dict_en.dat.gz
```

Sources: [Makefile:6-10]()

### Documentation Generation

The main Makefile delegates documentation generation to the documentation Makefile:

```
make -C doc html && mv doc/manual.html trelby/
make -C doc manpage && mv doc/trelby.1.gz trelby/
```

The generated files are then moved from the `doc` directory to the `trelby` directory.

Sources: [Makefile:12-16]()

## Documentation Build System

The documentation is built from DocBook XML sources using XSLT processing.

```mermaid
graph TD
    A["doc/Makefile"] --> B["XSLT Processing"]
    
    B --> C["XML Sources"]
    C --> C1["manual.xml"]
    C --> C2["refentry.xml"]
    C --> C3["version.xml"]
    
    B --> D["XSL Stylesheets"]
    D --> D1["html-stylesheet.xsl"]
    D --> D2["html-stylesheet-deb.xsl"]
    
    B --> E["Output"]
    E --> E1["manual.html"]
    E --> E2["trelby.1.gz"]
```
**Title: Documentation Generation Architecture**

Sources: [doc/Makefile:1-49](), [doc/html-stylesheet.xsl:1-12](), [doc/html-stylesheet-deb.xsl:1-12]()

### Documentation Makefile Targets

The documentation Makefile (`doc/Makefile`) defines several targets:

| Target | Purpose |
|--------|---------|
| `all` | Builds both HTML and man page documentation |
| `html` | Generates only the HTML manual |
| `manpage` | Generates only the man page |
| `clean` | Removes all generated documentation files |

Sources: [doc/Makefile:28-34]()

### XSL Stylesheet Selection

The documentation Makefile checks the system configuration to determine which XSL stylesheets to use:

```
ifneq ($(wildcard /usr/share/sgml/docbook/stylesheet/xsl/),)
  XSL_MANPAGE = /usr/share/sgml/docbook/stylesheet/xsl/docbook-xsl/manpages/docbook.xsl
  XSL_HTML = html-stylesheet-deb.xsl
else
  XSL_MANPAGE = /usr/share/sgml/docbook/xsl-stylesheets/manpages/docbook.xsl
  XSL_HTML = html-stylesheet.xsl
endif
```

This conditional logic enables compatibility with different Linux distributions that may store DocBook XSL stylesheets in different locations.

Sources: [doc/Makefile:14-20]()

### XSLT Processing

The documentation is generated using the `xsltproc` tool, which transforms XML sources using XSL stylesheets:

```
$(XSLTPROC) $(BOOK_HTML_XSLTPROC_OPTS) --output $(BOOK_HTML_TARGET) $(XSL_HTML) $(BOOK_XML_SOURCE)
```

For the man page, an additional step compresses the output with gzip:

```
$(XSLTPROC) --output $(MANPAGE) $(XSL_MANPAGE) $(MANPAGE_SOURCE)
$(GZIP) $(MANPAGE)
```

Sources: [doc/Makefile:36-42]()

## Build Process Flow

The complete build process typically follows this sequence:

```mermaid
graph TD
    A["make dist"] --> B["Check dependencies"]
    
    B --> C["Compress data files"]
    C --> C1["names.txt.gz"]
    C --> C2["dict_en.dat.gz"]
    
    B --> D["Generate documentation"]
    D --> D1["Invoke doc/Makefile (html)"]
    D1 --> D2["manual.html"]
    
    D --> D3["Invoke doc/Makefile (manpage)"]
    D3 --> D4["trelby.1.gz"]
    
    F["make test"] --> G["Run pytest"]
    
    H["make clean"] --> I["Remove generated files"]
    I --> I1["Remove compressed files"]
    I --> I2["Remove documentation"]
    I --> I3["Remove Python cache files"]
    I --> I4["Remove build artifacts"]
```
**Title: Trelby Build Process Flow**

Sources: [Makefile:1-24](), [doc/Makefile:1-49]()

## Clean Target

The `clean` target removes all generated files to ensure a clean build environment:

```
rm -f trelby/*.pyc tests/*.pyc trelby/names.txt.gz trelby/dict_en.dat.gz trelby/manual.html trelby/trelby.1.gz doc/trelby.1.gz
rm -rf build dist *.egg-info trelby/*.egg-info tests/__pycache__ trelby/__pycache__
```

This removes:

1. Compressed data files (`.gz`)
2. Generated documentation files
3. Python compiled files (`.pyc`)
4. Python packaging artifacts (build, dist, egg-info)
5. Python cache directories (`__pycache__`)

Sources: [Makefile:18-20]()

## Test System

The test system is straightforward, using the Python pytest framework:

```
pytest
```

When executed, pytest automatically discovers and runs all test files in the project.

Sources: [Makefile:22-23]()

## Summary

Trelby's build system is a relatively simple yet effective Makefile-based system that:

1. Compresses essential data files to reduce distribution size
2. Generates user and developer documentation from DocBook XML sources
3. Provides a convenient way to run tests
4. Maintains a clean development environment

The system is designed with a clear separation of concerns between the main build process and documentation generation, making it maintainable and easy to understand.

---

# Page: Debian Packaging

# Debian Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- debian/compat
- debian/control
- debian/copyright
- debian/install
- debian/rules
- debian/source/format

</details>



## Purpose and Scope

This document details the Debian packaging configuration and build process for Trelby. It explains how the application is packaged for Debian-based Linux distributions, including the package structure, dependencies, build process, and installation configuration. For information about the general build system, see [Build System](#6.1), and for version management, see [Version Management](#6.3).

## Package Structure

The Debian packaging configuration resides in the `debian/` directory at the repository root. This directory contains several configuration files that collectively define how the Trelby package is built and installed on Debian-based systems.

```mermaid
graph TD
    debian["debian/"]
    control["control - Package metadata"]
    rules["rules - Build instructions"]
    install["install - File mappings"]
    copyright["copyright - License info"]
    compat["compat - Compatibility level"]
    source["source/"]
    format["format - Package format"]
    
    debian --> control
    debian --> rules
    debian --> install
    debian --> copyright
    debian --> compat
    debian --> source
    source --> format
```

Sources: [debian/control](). [debian/rules](). [debian/install](). [debian/copyright](). [debian/compat](). [debian/source/format]()

## Package Metadata and Dependencies

The `debian/control` file defines the package metadata and dependencies, which is crucial for package management tools.

### Source Package Configuration

```
Source: trelby
Section: python
Priority: extra
Maintainer: Anil Gulecha <anil.verve@gmail.com>
Build-Depends: debhelper (>= 8), python3-all (>= 3.7), xsltproc, docbook-xsl, 
               devscripts, fakeroot, python3-mock, dh-python, 
               pybuild-plugin-pyproject, python3-wxgtk4.0, sgml-base, 
               sgml-data, docbook-xml, python3-reportlab, python3-lxml
XS-Python-Version: >= 3.7
Standards-Version: 3.9.4
Homepage: http://www.trelby.org/
```

### Binary Package Configuration

```
Package: trelby
Architecture: all
Depends: ${misc:Depends}, ${python:Depends}, python3-wxgtk4.0, 
         python3-cryptography, python3-lxml
```

The `${python:Depends}` variable is automatically populated with Python dependencies during the build process.

Sources: [debian/control:1-12]()

## Build Process

The build process is orchestrated by the `debian/rules` file, which is a Makefile that defines how the package is built.

```mermaid
graph TD
    source["Source Code"]
    debuild["debuild command"]
    rules["debian/rules"]
    pybuild["pybuild build system"]
    docgen["Document Generation"]
    install["Installation"]
    deb["Debian Package (.deb)"]
    
    source --> debuild
    debuild --> rules
    rules --> pybuild
    rules --> docgen
    pybuild --> install
    docgen --> install
    install --> deb
    
    subgraph "Build Process Flow"
        debuild
        rules
        pybuild
        docgen
        install
    end
```

### Build System Configuration

The `debian/rules` file specifies:

1. The use of `pybuild` as the build system
2. Environment variables that control the build:
   - `PYBUILD_NAME=trelby` - Specifies the package name
   - `PYBUILD_INSTALL_ARGS="--install-lib=/usr/share/trelby/ --install-scripts=/usr/bin"` - Defines installation paths

3. An override for the `dh_auto_install` step to generate documentation:
   ```
   override_dh_auto_install:
       make -C doc manpage html
       dh_auto_install --buildsystem=pybuild
   ```

Sources: [debian/rules:1-11]()

## Installation Configuration

The `debian/install` file specifies additional files to be installed and their target locations in the filesystem:

| Source File | Target Location |
|-------------|----------------|
| trelby/resources/icon256.png | /usr/share/resources |
| trelby/resources/trelby.desktop | /usr/share/applications |
| doc/trelby.1.gz | /usr/share/man/man1 |

This ensures that system integration files like the application icon, desktop entry, and manual page are correctly installed.

Sources: [debian/install:1-4]()

## Debhelper Compatibility

The `debian/compat` file contains a single value (`10`), which specifies the debhelper compatibility level. This determines the behavior of the debhelper tools during the build process.

Sources: [debian/compat:1-2]()

## Source Package Format

The `debian/source/format` file specifies the source package format as `3.0 (native)`. This indicates that Trelby is a Debian-native package, meaning there is no distinction between upstream source and Debian packaging files.

Sources: [debian/source/format:1-2]()

## Copyright and Licensing

The `debian/copyright` file follows the machine-readable [DEP-5 format](http://www.debian.org/doc/packaging-manuals/copyright-format/1.0/) and documents:

1. Copyright holders for different components of the application
2. License information (primarily GPL-2 and GPL-3+)
3. File mappings to specific copyright holders and licenses

```mermaid
graph LR
    copyright["debian/copyright"]
    
    copyright --> sourceFiles["Source Files"]
    copyright --> resourceFiles["Resource Files"]
    copyright --> iconFiles["Icon Files"]
    copyright --> debianFiles["Debian Files"]
    
    sourceFiles --> gpl2["GPL-2"]
    resourceFiles --> gpl3["GPL-3+"]
    iconFiles --> gpl2
    debianFiles --> gpl2
    
    subgraph "Copyright Mapping"
        sourceFiles
        resourceFiles
        iconFiles
        debianFiles
    end
```

Sources: [debian/copyright:1-54]()

## Building the Debian Package

To build the Debian package locally, the following steps are used:

1. Ensure all build dependencies are installed:
   ```bash
   sudo apt-get build-dep trelby
   ```

2. Build the package using `debuild`:
   ```bash
   debuild -us -uc
   ```

The `-us -uc` options skip GPG signing of the changes and source files, which is useful for local builds.

## Package Verification

After building, you can verify the package contents using:

```bash
dpkg --contents ../trelby_*.deb
```

And check the package metadata with:

```bash
dpkg --info ../trelby_*.deb
```

Sources: [debian/rules](), [debian/control]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- debian/changelog
- doc/version.xml

</details>



## Purpose and Scope

This document describes the version management system used in Trelby, including how version information is defined, stored, maintained across releases, and accessed throughout the application. The primary focus is on the technical mechanisms used to manage version numbering and tracking changes between releases.

For information about the build system that uses this version information, see [Build System](#6.1). For details on the Debian packaging process, see [Debian Packaging](#6.2).

## Version Definition

Trelby uses a centralized approach to version management, defining the version in a single location that serves as the source of truth for the entire application.

### Version Source File

The primary version information is stored in a single XML file:

```xml
<!ENTITY trelby.version "2.4.15">
```

Sources: [doc/version.xml:1-2]()

This XML entity definition allows the version to be referenced and included in other files, ensuring consistency across the application.

## Version History Management

Trelby maintains a detailed changelog that records all version updates. This changelog follows the Debian package changelog format and includes:

- Version number
- Urgency level
- List of changes
- Author information
- Date of release

### Changelog Structure

Each version entry in the changelog follows this format:

```
trelby (version) unstable; urgency=low

  * Change 1
  * Change 2
  * ...

 -- Author Name <email> Date
```

Sources: [debian/changelog:1-121]()

### Version Numbering Scheme

Trelby follows a versioning scheme consisting of three numerical components:

```
MAJOR.MINOR.PATCH
```

For example, in version 2.4.15:
- 2 = Major version (significant rewrites or architectural changes)
- 4 = Minor version (feature additions)
- 15 = Patch version (bug fixes and minor improvements)

This schema follows semantic versioning principles, although not strictly adhering to semver specifications.

## Version Information Flow

The following diagram illustrates how version information is defined and propagated throughout the Trelby application:

```mermaid
graph TD
    subgraph "Version Definition"
        A["doc/version.xml"] --> |"defines"| B["&trelby.version entity"]
    end
    
    subgraph "Version History"
        C["debian/changelog"] --> |"records"| D["Version history & changes"]
    end
    
    subgraph "Build Process"
        B --> |"referenced by"| E["Build system"]
        D --> |"included in"| F["Debian package"]
    end
    
    subgraph "Application"
        B --> |"used by"| G["About dialog"]
        B --> |"included in"| H["Documentation"]
        B --> |"embedded in"| I["File formats"]
    end
```

Sources: [doc/version.xml:1-2](), [debian/changelog:1-121]()

## Version History Timeline

The following diagram shows the timeline of major Trelby versions:

```mermaid
timeline
    title Trelby Version Timeline
    section Python 2 Era
        2.0 : Initial release
        2.1 : March 2012
        2.2 : September 2012
        2.3 : Development version
    section Python 3 Era
        2.4 : January 2021 : Python 3 port
        2.4.9 : September 2023 : ReportLab PDF generation
        2.4.15 : May 2025 : Latest version
```

Sources: [debian/changelog:1-121]()

## Major Version Milestones

The following table summarizes key milestones in Trelby's version history:

| Version | Release Date | Key Changes |
|---------|--------------|-------------|
| 2.0     | Jan 2, 2012  | Initial release |
| 2.4     | Jan 8, 2021  | Python 3 port |
| 2.4.9   | Sep 21, 2023 | Moved PDF generation to ReportLab, added support for non-Latin1 characters |
| 2.4.10  | Sep 21, 2023 | Added horizontal scrolling support, MacOS improvements |
| 2.4.15  | May 6, 2025  | Fixed Ctrl+Left/Right for word movement |

Sources: [debian/changelog:1-121]()

## Integration with Development Workflow

The version management system integrates with the development workflow as shown in the following diagram:

```mermaid
graph LR
    subgraph "Development Cycle"
        A["Implement features/fixes"] --> B["Update version.xml"]
        B --> C["Update changelog"]
        C --> D["Build/package application"]
        D --> E["Release"]
        E --> A
    end
    
    subgraph "Version Files"
        F["doc/version.xml"] --- B
        G["debian/changelog"] --- C
    end
```

Sources: [doc/version.xml:1-2](), [debian/changelog:1-121]()

## Updating Version Information

When preparing a new release, developers need to update version information in two places:

1. Update the version number in `doc/version.xml`
2. Add a new entry at the top of `debian/changelog` with:
   - New version number
   - List of changes
   - Author name and email
   - Release date

### Example Version Update Process

```mermaid
sequenceDiagram
    participant D as Developer
    participant V as doc/version.xml
    participant C as debian/changelog
    participant B as Build System
    
    Note over D,B: Version update process
    
    D->>V: Update version from 2.4.14 to 2.4.15
    D->>C: Add entry for 2.4.15 with changes
    D->>B: Run build process
    B->>B: Incorporates version from version.xml
    Note over B: Version propagates to all components
```

Sources: [doc/version.xml:1-2](), [debian/changelog:1-121]()

## Best Practices for Version Management

When working with Trelby's version management system:

1. Always update both `version.xml` and `changelog` when preparing a release
2. Follow the established format for changelog entries
3. Use meaningful version increments:
   - Increment PATCH for bug fixes
   - Increment MINOR for new features
   - Increment MAJOR for significant architectural changes
4. Ensure version numbers are consistent across all references in the codebase

Sources: [doc/version.xml:1-2](), [debian/changelog:1-121]()

## Conclusion

Trelby's version management system is simple but effective, using a centralized version definition in `doc/version.xml` and maintaining history in `debian/changelog`. This approach ensures version consistency across the application while providing a clear record of changes between releases.

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- README.dev
- debian/links
- doc/refentry.xml
- t.bat
- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py

</details>



This page documents the test framework, development workflow, and continuous integration processes for the Trelby codebase. It provides guidelines for developers who want to contribute to Trelby by explaining how to set up a development environment, run and write tests, and understand the testing infrastructure.

For information about the build system and packaging, see [Build and Packaging](#6).

## Test Utilities

Trelby includes a comprehensive set of test utilities in the `tests/u.py` module that simplify the creation of test cases for the application. These utilities provide functions for initializing test environments, creating screenplay objects, and loading test fixtures.

```mermaid
graph TD
    subgraph "Test Utilities (tests/u.py)"
        init["init()"]
        new["new()"]
        fixturePath["fixtureFilePath()"]
        load["load()"]
        loadString["loadString()"]
    end
    
    subgraph "Core Components"
        screenplay["trelby.screenplay.Screenplay"]
        config["trelby.config.ConfigGlobal"]
        misc["trelby.misc"]
        util["trelby.util"]
    end
    
    init --> misc
    init --> util
    new --> init
    new --> screenplay
    new --> config
    load --> init
    load --> fixturePath
    load --> screenplay
    load --> config
    loadString --> init
    loadString --> screenplay
    loadString --> config
```

The key test utility functions include:

- `init()`: Initializes the miscellaneous and utility modules for testing
- `new()`: Creates a new, empty Screenplay object
- `fixtureFilePath()`: Returns the absolute path to a test fixture file
- `load()`: Loads a script from a test fixture file
- `loadString()`: Loads a script from a string

These utilities streamline test creation by handling the initialization and setup of screenplay objects, allowing tests to focus on the functionality being tested.

Sources: [tests/u.py:1-49]()

## Running Tests

Trelby uses pytest as its testing framework. Tests can be run both locally during development and automatically through continuous integration.

### Local Testing

To run the tests locally:

```
pytest
```

For Windows users, there is a simple batch file `t.bat` that runs Trelby in test mode with a sample screenplay:

```
python3 trelby.py --test trelby/sample.trelby
```

### Test Mode

The `--test` command-line argument runs Trelby in test mode, which has several differences from normal operation:

1. No splash window is displayed on startup
2. Configuration and state files are stored in `.trelby` in the current directory instead of global locations
3. Special characters activate debugging functions:
   - "§": Load "sample.trelby"
   - "½": Call function MyCtrl.cmdTest
   - "°": Run speed tests

Test mode is intended for development and debugging purposes, making it easier to test changes without affecting the normal user experience.

Sources: [README.dev:71-105](), [t.bat:1-2]()

## Writing Tests

Tests for Trelby are located in the `tests` directory and follow the pytest convention. Here's an example of how tests are structured:

```python
# Example test from tests/test_renderscreenplay.py
import tests.u as u
import trelby.util as util

def testRenderScreenplay() -> None:
    sp = u.load()
    data = sp.generatePDF(True)

    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

When writing tests:

1. Import the test utilities module with `import tests.u as u`
2. Use the utilities to set up test conditions (e.g., `u.load()` to load a test screenplay)
3. Call the functions you want to test
4. Use assertion statements to verify the expected behavior

Custom fixtures, such as fonts for testing PDF generation, are stored in the `tests/fixtures` directory and can be accessed using the `u.fixtureFilePath()` function.

Sources: [tests/test_renderscreenplay.py:1-24]()

## Development Setup

To run Trelby from source code for development purposes, you'll need to set up a development environment.

```mermaid
flowchart TD
    subgraph "Development Setup"
        install["Install Dependencies"]
        prepare["Prepare Data Files"]
        run["Run in Test Mode"]
        modify["Modify Code"]
        test["Run Tests"]
    end
    
    install --> prepare
    prepare --> run
    run --> modify
    modify --> test
    test --> modify
```

### Requirements

Trelby development requires:

- Python 3.x
- wxWidgets (3.x) with Python bindings (wxPython)
- lxml Python library
- mock Python library
- xsltproc (for building the manual)

### Preparing Data Files

Before running Trelby from source, you need to prepare several data files:

1. Name list:
   ```
   make names.txt.gz
   ```

2. Dictionary:
   ```
   make dict_en.dat.gz
   ```

3. Manual:
   ```
   make manual.html
   ```

4. Manpage:
   ```
   make trelby.1.gz
   ```

You can prepare all files at once with:
```
make dist
```

This command also generates a Linux distribution package, which you can ignore for development purposes.

Sources: [README.dev:1-38]()

## Continuous Integration

Trelby uses GitHub Actions for continuous integration to automatically test code changes across multiple Python versions.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        push["Push to main or PR"]
        setup["Setup Python Matrix"]
        installDeps["Install Dependencies"]
        cache["Cache Dependencies"]
        runTests["Run pytest"]
    end
    
    push --> setup
    setup --> installDeps
    installDeps --> cache
    cache --> runTests
```

The workflow defined in `.github/workflows/main.yml`:

1. Triggers on pushes to the main branch and pull requests
2. Runs tests on multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13)
3. Sets up the appropriate Python version
4. Installs Linux dependencies (libgtk-3-dev, libsdl2-2.0, libwxgtk3.2-dev)
5. Installs Python dependencies from requirements.txt
6. Runs pytest to execute all tests

The CI pipeline helps maintain code quality by ensuring that changes don't break functionality across different Python versions and environments.

Sources: [.github/workflows/main.yml:1-54]()

### Python Version Support

Trelby supports multiple Python versions, as defined in the CI configuration:

| Python Version | Status |
|----------------|--------|
| 3.9            | Tested |
| 3.10           | Tested |
| 3.11           | Tested |
| 3.12           | Tested |
| 3.13           | Tested |

This ensures that Trelby remains compatible with a range of Python versions, making it more accessible to users and developers.

Sources: [.github/workflows/main.yml:14-15]()

## Test Structure

The test framework follows a hierarchical structure with utilities, test cases, and fixtures.

```mermaid
graph TD
    subgraph "Test Framework Structure"
        pytest["pytest"]
        testUtils["tests/u.py"]
        testCases["Test Cases (tests/*.py)"]
        fixtures["Test Fixtures (tests/fixtures/*)"]
        conftest["conftest.py (if present)"]
    end
    
    pytest --> testCases
    testCases --> testUtils
    testUtils --> fixtures
    pytest --> conftest
```

### Test Fixtures

Fixtures are predefined test data used to create consistent test environments. Trelby test fixtures include:

1. Sample screenplays (e.g., `test.trelby`)
2. Custom fonts for testing PDF generation
3. Other resources needed for tests

These fixtures are stored in the `tests/fixtures` directory and can be accessed using the `u.fixtureFilePath()` function in the test utilities.

Sources: [tests/u.py:29-32](), [tests/fixtures/custom-font/LICENSE.md:1-80]()

## Best Practices for Development

When developing features or fixing bugs for Trelby, consider these best practices:

1. **Run in test mode**: Use the `--test` flag to develop and debug without affecting your normal configuration
2. **Write tests**: Create tests for new features and bug fixes to ensure they work as expected
3. **Verify multiple Python versions**: If possible, test with multiple Python versions locally before submitting changes
4. **Prepare data files**: Always run the appropriate `make` commands when working with changes that affect the name list, dictionary, manual, or manpage
5. **Check CI results**: After pushing changes, verify that the GitHub Actions workflow passes for all Python versions

Following these practices helps maintain code quality and ensures that Trelby continues to work reliably across different environments.

Sources: [README.dev:71-105]()

## Debugging

When debugging Trelby, the test mode provides several special functions that can be helpful:

1. Loading a sample screenplay quickly with the "§" key
2. Running test commands with the "½" key
3. Performing speed tests with the "°" key

Additionally, you can examine how the screenplay model represents and formats content by using the utilities in `tests/u.py` to load and manipulate screenplays programmatically.

Sources: [README.dev:95-105]()

## Documentation

Trelby's documentation is built from XML sources using DocBook. The manual is available in HTML format and is linked to the application's help system.

Development-related documentation includes:

1. `README.dev` - Instructions for developers
2. DocBook XML files in the `doc` directory
3. Man page (generated from XML)

When making changes that affect user-facing functionality, be sure to update the relevant documentation to reflect the changes.

Sources: [doc/refentry.xml:1-130](), [debian/links:1-2]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py

</details>



## Purpose and Scope

This document describes the test utilities, framework, and processes used for testing the Trelby screenwriting application. It covers how to write, run, and manage tests for the codebase, as well as explaining the continuous integration setup. The test framework primarily focuses on ensuring the core screenplay handling and rendering capabilities work correctly.

## Test Directory Structure

Trelby's test framework is organized in a straightforward directory structure:

```
tests/
├── fixtures/    # Test data used by tests
│   └── custom-font/  # Custom fonts for testing PDF rendering
├── u.py         # Test utilities and helper functions
└── test_*.py    # Individual test files (e.g., test_renderscreenplay.py)
```

The tests follow the pytest convention where test files are named with the `test_` prefix and test functions also begin with `test_`.

Sources: [tests/u.py](), [tests/test_renderscreenplay.py]()

## Test Utilities Module

The central component of the test framework is the utilities module (`tests/u.py`), which provides helper functions for test setup and test data handling.

### Test Utility Architecture

```mermaid
graph TD
    subgraph "tests/u.py"
        init["init()"]
        new["new()"]
        load["load(filename)"]
        loadString["loadString(s)"]
        fixturePath["fixtureFilePath(path)"]
    end
    
    subgraph "Core Classes Used"
        screenplay["trelby.screenplay.Screenplay"]
        configGlobal["trelby.config.ConfigGlobal"]
        miscInit["trelby.misc.init()"]
        utilInit["trelby.util.init()"]
    end
    
    init --> miscInit
    init --> utilInit
    
    new --> init
    new --> screenplay
    new --> configGlobal
    
    load --> init
    load --> fixturePath
    load --> screenplay
    load --> configGlobal
    
    loadString --> init
    loadString --> screenplay
    loadString --> configGlobal
```

This diagram illustrates how the test utilities connect to Trelby's core components.

Sources: [tests/u.py:1-50]()

### Key Utility Functions

The test utilities module provides several key functions:

| Function | Description |
|----------|-------------|
| `init()` | Initializes the test environment by configuring Trelby's global state |
| `new()` | Creates and returns a new, empty Screenplay object with default configuration |
| `load(filename)` | Loads a screenplay from a fixture file in the tests/fixtures directory |
| `loadString(s)` | Loads a screenplay from a provided string |
| `fixtureFilePath(path)` | Resolves paths to test fixture files relative to the fixtures directory |

These utilities simplify test setup and provide consistent access to test fixtures.

Sources: [tests/u.py:11-49]()

## Writing Tests

Trelby uses pytest for its testing framework. When writing tests, follow these patterns:

### Test Structure Flow

```mermaid
flowchart TD
    testStart["Test Function Begins"] --> importUtilities["Import tests.u utilities"]
    importUtilities --> setupData["Set up test data\n(u.new() or u.load())"]
    setupData --> performOperations["Perform operations\non Screenplay object"]
    performOperations --> assertResults["Assert expected results"]
```

This flow represents the typical structure of a test function in Trelby.

Sources: [tests/test_renderscreenplay.py:5-23]()

### Example Test: Screenplay Rendering

The following example demonstrates how to test PDF rendering functionality:

```python
import tests.u as u
import trelby.util as util

def testRenderScreenplay():
    # Load a test screenplay
    sp = u.load()
    
    # Generate PDF data
    data = sp.generatePDF(True)
    
    # Assert PDF was generated correctly
    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

This test loads a test screenplay using the utility function `u.load()`, generates a PDF, and then verifies that the PDF was correctly generated.

Sources: [tests/test_renderscreenplay.py:5-10]()

### Testing with Custom Fonts

You can also test with custom fonts by modifying the screenplay configuration:

```python
def testRenderScreenplayWithCustomFont():
    sp = u.load()
    for pfi in sp.cfg.getPDFFontIds():
        pf = sp.cfg.getPDFFont(pfi)
        pf.pdfName = "Jost"
        pf.filename = u.fixtureFilePath("custom-font/Jost-400-Book.ttf")

    data = sp.generatePDF(True)

    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

This test demonstrates how to use the `fixtureFilePath()` utility to reference test fixture files and how to modify the screenplay configuration for testing specific features.

Sources: [tests/test_renderscreenplay.py:13-23](), [tests/fixtures/custom-font/LICENSE.md]()

## Running Tests

### Local Test Execution

To run Trelby's tests locally:

1. Ensure you have pytest installed:
   ```
   pip install pytest
   ```

2. Run all tests from the project root:
   ```
   pytest
   ```

3. Run a specific test file:
   ```
   pytest tests/test_renderscreenplay.py
   ```

4. Run a specific test function:
   ```
   pytest tests/test_renderscreenplay.py::testRenderScreenplay
   ```

5. Enable verbose output:
   ```
   pytest -v
   ```

## Continuous Integration

Trelby uses GitHub Actions to automatically run tests on code changes.

### CI Test Workflow

```mermaid
flowchart TD
    triggerEvent["Code Push or Pull Request"] --> workflowFile["GitHub Actions Workflow\n.github/workflows/main.yml"]
    
    workflowFile --> setupMatrix["Setup Python Version Matrix\n3.9, 3.10, 3.11, 3.12, 3.13"]
    setupMatrix --> checkout["Checkout Code"]
    checkout --> setupPython["Setup Python Environment"]
    setupPython --> installDeps["Install Dependencies\n- System: libgtk-3-dev, etc.\n- Python: From requirements.txt"]
    installDeps --> runTests["Run Tests\npytest"]
    
    runTests --> testResults["Test Results\nPass/Fail"]
```

This diagram illustrates how tests are executed in the CI environment.

Sources: [.github/workflows/main.yml:1-54]()

### CI Configuration Details

The GitHub Actions workflow:

1. Runs on both pushes to the main branch and pull requests
2. Tests across multiple Python versions (3.9-3.13)
3. Installs necessary system dependencies (GTK, SDL, wxWidgets)
4. Installs Python dependencies
5. Runs the test suite using pytest

This configuration ensures that code changes work consistently across all supported Python versions.

Sources: [.github/workflows/main.yml:1-17](), [.github/workflows/main.yml:31-54]()

## Best Practices for Testing Trelby

When writing tests for Trelby, follow these best practices:

1. Use the utility functions in `tests/u.py` for consistent test setup
2. Place test fixtures in the `tests/fixtures/` directory
3. Keep tests focused on specific functionality
4. Use meaningful test function names that describe what is being tested
5. Use assertions to verify expected behavior
6. Ensure tests are independent and do not rely on state from other tests
7. Test both normal and edge cases
8. For complex screenplay operations, create small, focused test screenplays rather than using large examples

## Integration with Development Workflow

For information about the broader development workflow and how testing fits into it, see [Development Guide](#7.2) and [Continuous Integration](#7.3).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.dev
- TODO
- debian/links
- doc/refentry.xml
- t.bat

</details>



## Purpose and Scope

This guide provides instructions and best practices for developers who want to contribute to Trelby. It covers setting up a development environment, understanding the project structure, testing procedures, and contribution workflow. For information about the testing framework specifically, see [Test Framework](#7.1). For continuous integration details, see [Continuous Integration](#7.3).

## Development Environment Setup

### Prerequisites

Before you can start developing Trelby, you need to install several dependencies:

```mermaid
graph TD
    A["Development Prerequisites"] --> B["Python 3.x"]
    A --> C["wxWidgets 3.x with Python Bindings"]
    A --> D["lxml Python Library"]
    A --> E["mock Python Library"]
    A --> F["xsltproc (for building manual)"]
```

Sources: [README.dev:1-12]()

### Preparing Data Files

Trelby requires special preparation for its data files. Without this preparation, certain features won't work:

1. **Name list**: `make names.txt.gz`
2. **Dictionary**: `make dict_en.dat.gz`  
3. **Manual**: `make manual.html`
4. **Manpage**: `make trelby.1.gz`

You can also run `make dist` to prepare all files at once (this also generates a Linux distribution package which you can ignore if you're just developing).

Sources: [README.dev:14-37]()

### Running Trelby in Development Mode

To run Trelby in development mode, use the `--test` flag:

**On Linux:**
```
$ cd ~/trelby/
$ bin/trelby --test
```

**On Windows:**
```
$ cd \trelby
$ python3 bin/trelby --test sample.trelby
```

A Windows batch file `t.bat` is provided to simplify this command.

Sources: [README.dev:71-85](), [t.bat:1-2]()

## Development Mode Features

The `--test` argument makes Trelby operate differently from normal execution:

- No splash window is displayed on startup
- Configuration and state files are stored in `.trelby` in the current directory instead of global locations 
- Special test characters activate debugging features:
  - `�`: Load "sample.trelby"
  - `�`: Call function MyCtrl.cmdTest
  - `�`: Run speed tests

Sources: [README.dev:86-105]()

## Project Structure and Architecture

### Key Components

The Trelby application consists of several key components that developers should understand:

```mermaid
graph TD
    A["Trelby Application"] --> B["UI Components"]
    A --> C["Screenplay Data Model"]
    A --> D["Import/Export System"]
    A --> E["Configuration System"]
    A --> F["Utilities"]
    
    B --> B1["MyApp (Main Application)"]
    B --> B2["MyFrame (Main Window)"]
    B --> B3["MyPanel (Editing Panel)"]
    B --> B4["MyCtrl (Script Control)"]
    
    C --> C1["Screenplay Class"]
    C --> C2["Line Objects"]
    C --> C3["Undo/Redo System"]
    
    D --> D1["Import Parsers"]
    D --> D2["Export Formatters"]
    D --> D3["PDF Generation"]
    
    E --> E1["ConfigGlobal"]
    E --> E2["ConfigGui"]
    E --> E3["Script Config"]
    
    F --> F1["Name Database"]
    F --> F2["Spell Checker"]
    F --> F3["Version Management"]
```

### Code Organization

One of the planned improvements is to move components out of the main `trelby.py` file:

```mermaid
flowchart TD
    A["Current Structure"] --> B["trelby.py (contains many components)"]
    A --> C["Specialized modules"]
    
    D["Planned Structure"] --> E["trelby.py (minimal)"]
    D --> F["ui/ (UI components)"]
    D --> G["model/ (Data model)"]
    D --> H["util/ (Utilities)"]
    
    B --> |"Refactor"| E
    B --> |"Move MyPanel"| F
    B --> |"Move MyCtrl"| F
    B --> |"Move GlobalData"| H
    B --> |"Move Screenplay"| G
```

Sources: [TODO:3]()

## Development Workflow

### Making Changes

When developing for Trelby, follow these guidelines:

1. **Code Organization**: Work toward moving components out of the main file
2. **Version Management**: Currently, version information must be updated in multiple places:
   - misc.py
   - install.nsi
   - debian/changelog
   - doc/version.xml

Sources: [TODO:3-12]()

### Testing

Thorough testing is crucial for maintaining Trelby's stability. The project needs more unit tests, particularly for the undo/redo system:

1. Modify `t_random.py` to test that each operation can be undone/redone
2. Verify script contents remain exactly the same after undo/redo
3. Add tests that randomly perform undo/redo operations

Sources: [TODO:18-27]()

## Building and Packaging

### Linux Package

For Linux development and packaging:

1. Use `make dist` to prepare all necessary files
2. The Debian packaging configuration is in the `debian/` directory

Sources: [README.dev:36-37]()

### Windows Package

Windows package building is currently out of date according to the documentation, but the general process involves:

1. Installing required Windows dependencies
2. Running the build script
3. Creating the installer using NSIS

Sources: [README.dev:39-68]()

## Development Tools

### Build System Tools

```mermaid
graph LR
    A["Development Tools"] --> B["make (Build System)"]
    A --> C["xsltproc (Documentation)"]
    A --> D["Python Testing Tools"]
    
    B --> B1["Preparing Data Files"]
    B --> B2["Building Documentation"]
    B --> B3["Creating Distribution"]
    
    D --> D1["Unit Testing"]
    D --> D2["Performance Testing"]
```

### Version Management

Version information currently needs to be updated in multiple locations. This is identified as an area for improvement.

```mermaid
graph TD
    A["Version Information"] --> B["misc.py"]
    A --> C["install.nsi"]
    A --> D["debian/changelog"]
    A --> E["doc/version.xml"]
    
    F["Future Improvement"] --> G["Single Version Source"]
    G --> B
    G --> C
    G --> D
    G --> E
```

Sources: [TODO:5-12]()

## Known Issues and TODOs

The Trelby codebase has several areas identified for improvement:

1. **Code Organization**: Moving components out of the main file
2. **Version Management**: Centralizing version information
3. **UI Improvements**: Using graphics contexts for tab control drawing to get anti-aliased lines
4. **Testing**: Improving test coverage, especially for undo/redo

Sources: [TODO:1-27]()

## Contributing to Trelby

Trelby is open-source software and welcomes contributions from developers. When contributing:

1. Set up your development environment as described in this guide
2. Run tests to ensure your changes don't break existing functionality
3. Follow the code style of the existing codebase
4. Document your changes
5. Submit your contribution via GitHub

### Code and Documentation Standards

When contributing to Trelby, maintain consistency with the existing codebase:

| Aspect | Standard |
|--------|----------|
| Code Style | Follow the style of the existing Python code |
| Documentation | Update relevant documentation when changing functionality |
| Commit Messages | Use clear, descriptive commit messages |
| Testing | Add tests for new functionality |

## Conclusion

Trelby's architecture provides a solid foundation for development. By following this guide, you should be able to set up your environment, understand the codebase, and make meaningful contributions to the project. Remember to test thoroughly and document your changes to maintain the quality and usability of the application.

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml

</details>



## Purpose and Scope

This document describes the Continuous Integration (CI) system for the Trelby project, which automatically runs tests to ensure code quality whenever changes are submitted. The CI workflow is implemented using GitHub Actions and enforces compatibility across multiple Python versions. For information about the test framework itself, see [Test Framework](#7.1), and for development guidelines, see [Development Guide](#7.2).

## Overview of CI Configuration

Trelby's continuous integration is configured through a GitHub Actions workflow that automatically executes the test suite on code changes. This ensures that new contributions maintain compatibility and don't introduce regressions.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        Push["Push to main branch"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Workflow"
        Workflow["main.yml workflow"]
    end
    
    subgraph "Test Execution"
        Matrix["Python Version Matrix"]
        Tests["Pytest Execution"]
    end

    Push --> Workflow
    PR --> Workflow
    Workflow --> Matrix
    Matrix --> Tests
```

Sources: [.github/workflows/main.yml:1-7]()

## Test Matrix Configuration

Trelby's CI is configured to run tests across multiple Python versions to ensure broad compatibility. The workflow uses a matrix strategy to test against Python 3.9, 3.10, 3.11, 3.12, and 3.13 simultaneously.

```mermaid
flowchart TD
    subgraph "Test Matrix Strategy"
        Strategy["Matrix Strategy"]
        FailFast["fail-fast: false"]
        
        subgraph "Python Versions"
            PY39["Python 3.9"]
            PY310["Python 3.10"]
            PY311["Python 3.11"]
            PY312["Python 3.12"]
            PY313["Python 3.13"]
        end
    end
    
    Strategy --> FailFast
    Strategy --> PY39
    Strategy --> PY310
    Strategy --> PY311
    Strategy --> PY312
    Strategy --> PY313
```

Setting `fail-fast: false` ensures that even if one version of Python fails tests, the workflow continues testing other versions.

Sources: [.github/workflows/main.yml:11-15]()

## CI Pipeline Steps

The CI pipeline consists of several sequential steps that set up the environment, install dependencies, and run tests.

```mermaid
flowchart TD
    Checkout["actions/checkout@v3"] --> SetupPython["Setup Python"]
    SetupPython --> RestoreCache["Restore Dependency Cache"]
    RestoreCache --> LinuxDeps["Install Linux Dependencies"]
    LinuxDeps --> PythonDeps["Install Python Dependencies"]
    PythonDeps --> SaveCache["Save Dependency Cache"]
    SaveCache --> RunTests["Run Tests with pytest"]
```

Sources: [.github/workflows/main.yml:17-54]()

## Dependency Installation

The workflow installs both Linux system dependencies and Python package dependencies needed for testing.

### Linux Dependencies

```
sudo apt-get update
sudo apt-get install libgtk-3-dev libsdl2-2.0 libwxgtk3.2-dev
```

These packages provide the necessary GTK and wxWidgets libraries for Trelby's GUI functionality.

### Python Dependencies

The workflow installs Python dependencies from the requirements.txt file, with special handling for wxPython:

```
python -m pip install --upgrade pip wheel
python -m pip install attrdict3
pip install -f https://extras.wxpython.org/wxPython4/extras/linux/gtk3/ubuntu-24.04 -r requirements.txt
```

Sources: [.github/workflows/main.yml:31-44]()

## Dependency Caching

To improve CI performance, the workflow implements caching for Python dependencies. This significantly reduces execution time for subsequent runs by reusing previously installed packages.

| Component | Cache Key | Path |
|-----------|-----------|------|
| Python dependencies | `${{ runner.os }}-python-${{ matrix.python-version }}-${{ hashFiles('**/requirements.txt') }}` | `${{ env.pythonLocation }}` |

The cache key incorporates:
- Operating system
- Python version
- Hash of requirements.txt

This ensures the cache is invalidated when dependencies change.

Sources: [.github/workflows/main.yml:25-30](), [.github/workflows/main.yml:47-51]()

## Test Execution

The final step in the workflow runs the test suite using pytest:

```
pytest
```

This command executes all tests in the project, and the workflow will fail if any tests fail.

Sources: [.github/workflows/main.yml:53-54]()

## CI Workflow in Detail

The following diagram illustrates the complete CI workflow, from triggers to test execution:

```mermaid
flowchart TD
    subgraph "Triggers"
        Push["Push to main branch"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Job: tests"
        Runner["Ubuntu Latest Runner"]
        
        subgraph "Matrix"
            PY39["Python 3.9"]
            PY310["Python 3.10"]
            PY311["Python 3.11"]
            PY312["Python 3.12"]
            PY313["Python 3.13"]
        end
        
        subgraph "Steps"
            Checkout["actions/checkout@v3"]
            SetupPython["actions/setup-python@v4"]
            RestoreCache["actions/cache/restore@v3"]
            InstallLinuxDeps["Install libgtk-3-dev, libsdl2-2.0, libwxgtk3.2-dev"]
            InstallPythonDeps["Install pip, wheel, attrdict3, and requirements.txt"]
            SaveCache["actions/cache/save@v3"]
            RunPytest["pytest"]
        end
    end
    
    Push --> Runner
    PR --> Runner
    Runner --> Matrix
    Matrix --> Checkout
    Checkout --> SetupPython
    SetupPython --> RestoreCache
    RestoreCache --> InstallLinuxDeps
    InstallLinuxDeps --> InstallPythonDeps
    InstallPythonDeps --> SaveCache
    SaveCache --> RunPytest
```

Sources: [.github/workflows/main.yml:1-54]()

## Working with CI

### Viewing CI Results

CI results can be viewed directly on GitHub:
1. Navigate to the GitHub repository
2. Go to the "Actions" tab
3. Select the workflow run you want to review

For pull requests, CI status is also displayed at the bottom of the PR page.

### Troubleshooting CI Failures

When CI tests fail, check:

1. The specific Python version(s) where failures occur
2. The step where the failure happened
3. Test output for specific error messages
4. Whether the failure is related to dependency installation or actual test failures

Common issues include:
- Compatibility issues with specific Python versions
- Missing dependencies
- Platform-specific code behavior

### Extending the CI Configuration

To extend the CI workflow:

1. Modify `.github/workflows/main.yml`
2. Consider adding:
   - Additional Python versions
   - More test types (e.g., linting, coverage)
   - Different operating systems for testing
   - Deployment steps

When adding new dependencies, make sure to update `requirements.txt` to ensure CI installs them.

Sources: [.github/workflows/main.yml]()