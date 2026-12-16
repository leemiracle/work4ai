<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 3 User Interface System · fetched 2026-11-12 -->

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/display/display-enums.c
- app/display/display-enums.h
- app/display/gimpdisplay-foreach.c
- app/display/gimpdisplay-foreach.h
- app/display/gimpdisplayshell-grab.c
- app/display/gimpdisplayshell-grab.h
- app/display/gimpdisplayshell-tool-events.c
- app/display/gimpdisplayshell-tool-events.h
- app/display/gimpdisplayshell.c
- app/display/gimpdisplayshell.h
- app/display/gimpimagewindow.c
- app/display/gimpmodifiersmanager.c
- app/display/gimpmodifiersmanager.h
- app/gui/gui-unique.c
- app/gui/gui.c
- app/gui/meson.build
- app/gui/splash.c
- app/gui/themes.c
- app/gui/themes.h
- app/widgets/gimpcriticaldialog.c
- app/widgets/gimpwidgets-utils.c
- app/widgets/gimpwidgets-utils.h
- libgimpwidgets/gimpdialog.c

</details>



This document provides an overview of GIMP's User Interface (UI) system, detailing the core components that enable the creation, management, and interaction with GIMP's graphical interface. This page focuses on the framework that powers menus, actions, windows, and theme integration.

## Overview

GIMP's UI system is built on GTK (GIMP Toolkit) and consists of several interconnected subsystems:

1.  **Action and Menu System**: Framework for defining commands (GimpAction) and presenting them via XML-defined menus. For details, see [Action and Menu System](#3.1).
2.  **Widget System**: A library of custom widgets (libgimpwidgets) and specialized tree views for layers/channels. For details, see [Widget System](#3.2).
3.  **Theming System**: CSS-based styling mechanism for consistent visual appearance across light and dark variants. For details, see [Theming System](#3.3).
4.  **Preferences System**: Management of runtime configuration (gimprc) and the preferences dialog. For details, see [Preferences System](#3.4).
5.  **Display and Canvas**: The `GimpDisplayShell` which handles image rendering, tool events, and rulers. For details, see [Display and Canvas](#3.5).

## Architecture

### Component Hierarchy

```mermaid
graph TD
    subgraph "UI Framework"
        UIManager["GimpUIManager"]
        MenuModel["GimpMenuModel"]
        ActionGroups["GimpActionGroup"]
        Action["GimpAction"]
        
        subgraph "Menu Components"
            MenuShell["GimpMenuShell"]
            Menu["GimpMenu"]
            MenuBar["GimpMenuBar"]
        end
        
        subgraph "Action Types"
            ToggleAction["GimpToggleAction"]
            RadioAction["GimpRadioAction"]
            EnumAction["GimpEnumAction"]
        end
        
        subgraph "Window Components"
            ImageWindow["GimpImageWindow"]
            DisplayShell["GimpDisplayShell"]
            StatusBar["GimpStatusbar"]
        end
    end
    
    UIManager --> MenuModel
    UIManager --> ActionGroups
    ActionGroups --> Action
    
    Action --> ToggleAction
    Action --> EnumAction
    ToggleAction --> RadioAction
    
    MenuShell --> Menu
    MenuShell --> MenuBar
    
    MenuModel --> MenuShell
    
    UIManager --> ImageWindow
    ImageWindow --> DisplayShell
    DisplayShell --> StatusBar
```

Sources:
- [app/widgets/gimpuimanager.c:50-90]()
- [app/display/gimpimagewindow.c:118-150]()
- [app/display/gimpdisplayshell.h:48-118]()
- [app/widgets/gimpaction.c:50-80]()

### Information Flow: Input to Execution

```mermaid
sequenceDiagram
    participant User
    participant Shell as "GimpDisplayShell"
    participant Tool as "ToolManager"
    participant Action as "GimpAction"
    participant PDB as "ProcedureDB"
    
    User->>Shell: Mouse/Keyboard Event
    Shell->>Shell: gimp_display_shell_canvas_tool_events()
    Shell->>Tool: tool_manager_button_press_active()
    User->>Action: Menu/Shortcut Activation
    Action->>PDB: gimp_pdb_execute_procedure()
    PDB-->>Action: Result
    Action-->>User: UI Update
```

Sources:
- [app/display/gimpdisplayshell-tool-events.c:141-160]()
- [app/display/gimpdisplayshell-tool-events.c:450-500]()
- [app/widgets/gimpuimanager.c:750-780]()

## Action and Menu System

The action system provides the foundation for all user commands. Actions are organized into `GimpActionGroup` objects and managed by a `GimpUIManager`. GIMP uses an XML-based UI definition system to map these actions into `GimpMenuModel` structures.

- **GimpAction**: Represents a command with a label, icon, and sensitive state. [app/widgets/gimpaction.c:53-100]()
- **GimpUIManager**: The central hub for UI construction and action lookup. [app/widgets/gimpuimanager.c:70-100]()

For details, see [Action and Menu System](#3.1).

## Widget System

GIMP utilizes a specialized set of widgets beyond standard GTK controls to handle image-specific data.

- **libgimpwidgets**: A shared library containing color selectors, unit menus, and specialized dialogs like `GimpDialog`. [libgimpwidgets/gimpdialog.c:103-120]()
- **GimpDisplayShell**: The most complex widget, providing the canvas, rulers, and scrollbars. [app/display/gimpdisplayshell.c:120-160]()
- **GimpImageWindow**: The top-level window that manages the notebook of image displays and dockable areas. [app/display/gimpimagewindow.c:118-150]()

For details, see [Widget System](#3.2).

## Theming System

GIMP's theme engine is based on GTK's CSS infrastructure. It supports dynamic switching between light and dark variants and provides specific overrides for platform-specific behaviors (e.g., Windows immersive dark mode).

- **Theme Management**: Handled in `app/gui/themes.c`, which loads CSS providers for the screen. [app/gui/themes.c:101-108]()
- **Platform Integration**: Specialized code for Windows (`DWMWA_USE_IMMERSIVE_DARK_MODE`) and macOS title bar colors. [app/widgets/gimpwidgets-utils.c:28-48]()

For details, see [Theming System](#3.3).

## Preferences System

The preferences system manages user configuration via the `gimprc` file and provides a GUI for modifying `GimpCoreConfig` and `GimpGuiConfig`.

- **Initialization**: Preferences are loaded during the GUI startup sequence. [app/gui/gui.c:123-140]()
- **Configuration**: The `GimpGuiConfig` object tracks UI-specific settings like theme names and icon sizes. [app/gui/themes.c:93-100]()

For details, see [Preferences System](#3.4).

## Display and Canvas

The display system is responsible for rendering the image projectable onto the screen and handling user interaction via tools.

- **GimpDisplayShell**: Manages the viewport, zoom levels (`GimpZoomModel`), and coordinate transformations (image-to-display). [app/display/gimpdisplayshell.h:64-88]()
- **Event Handling**: `gimp_display_shell_tool_events.c` processes proximity, button, and motion events, delegating them to the active tool. [app/display/gimpdisplayshell-tool-events.c:94-115]()
- **Canvas Rendering**: Uses GEGL and Cairo to draw the image, selection (marching ants), and canvas items (guides, grids). [app/display/gimpdisplayshell.h:120-132]()

For details, see [Display and Canvas](#3.5).

## Multi-Instance Management

GIMP provides a "unique" GUI system to handle single-instance behavior, allowing files opened via the command line to be redirected to an already running GIMP process.

- **Win32**: Uses a hidden proxy window and `WM_COPYDATA`. [app/gui/gui-unique.c:170-185]()
- **Linux/DBus**: Uses a `GDBusObjectManagerServer`. [app/gui/gui-unique.c:82-88]()
- **macOS**: Uses `NSApplicationDelegate`. [app/gui/gui-unique.c:67-73]()

Sources:
- [app/gui/gui-unique.c:91-114]()

---

