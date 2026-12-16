<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 2 Core Application Architecture · fetched 2026-11-12 -->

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

