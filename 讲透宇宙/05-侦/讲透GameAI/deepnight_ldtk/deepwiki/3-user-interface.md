<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 3 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/help.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- doc.hxml
- docs/CHANGELOG.md
- src/electron.renderer/App.hx
- src/electron.renderer/EditorTypes.hx
- src/electron.renderer/data/DataTypes.hx
- src/electron.renderer/data/def/LayerDef.hx
- src/electron.renderer/data/inst/LayerInstance.hx
- src/electron.renderer/display/LevelRender.hx
- src/electron.renderer/misc/JsTools.hx
- src/electron.renderer/page/Editor.hx
- src/electron.renderer/page/Home.hx
- src/electron.renderer/ui/CommandPalette.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx
- src/electron.renderer/ui/modal/panel/Help.hx

</details>



This document provides an overview of the LDtk user interface system, explaining its architecture, core components, and interaction patterns. It covers the high-level UI organization and relationships between major UI subsystems. For more specific information about the editor interface, see [Editor UI](#3.1), for details about forms and panels see [Forms and Panels](#3.2), and for the tool system see [Tool System](#3.3).

## UI Architecture Overview

LDtk's user interface is built on an event-driven architecture with several key layers of components that work together to create a responsive editing experience.

```mermaid
flowchart TD
    subgraph "Application Structure"
        App["App (Main Application)"]
        Page["Page (Base UI Container)"]
        Editor["Editor (Main Editor Page)"]
        Home["Home (Start Page)"]
        CrashReport["CrashReport (Error Page)"]
        
        App --> Page
        Page --> Editor
        Page --> Home
        Page --> CrashReport
    end

    subgraph "UI Components"
        MainPanel["Main Panel"]
        ToolPalette["Tool Palette"]
        InstancePanel["Instance Panel"]
        LayerList["Layer List"]
        
        Modal["Modal System"]
        ContextMenu["Context Menus"]
        Forms["Forms & Inputs"]
        CommandPalette["Command Palette"]
        
        Editor --> MainPanel
        Editor --> ToolPalette
        Editor --> InstancePanel
        Editor --> LayerList
        Editor --> Modal
        Editor --> ContextMenu
        Editor --> CommandPalette
    end

    subgraph "Rendering System"
        LevelRender["Level Renderer"]
        WorldRender["World Renderer"]
        Camera["Camera"]
        Rulers["Rulers"]
        
        Editor --> LevelRender
        Editor --> WorldRender
        Editor --> Camera
        Editor --> Rulers
    end

    subgraph "Event System"
        GlobalEventDispatcher["Global Event Dispatcher"]
        Editor <--> GlobalEventDispatcher
        LevelRender <-- "Updates" --> GlobalEventDispatcher
        WorldRender <-- "Updates" --> GlobalEventDispatcher
        MainPanel <-- "Updates" --> GlobalEventDispatcher
    end
```

Sources: [src/electron.renderer/page/Editor.hx:1-596](), [src/electron.renderer/App.hx:1-189](), [src/electron.renderer/display/LevelRender.hx:1-67]()

## Page and Window Structure

LDtk is built with Electron and follows a multi-page application structure, with distinct pages for different application states:

1. **Home** - The start page showing recent projects and samples
2. **Editor** - The main editor interface for working with projects
3. **CrashReport** - Error reporting interface when problems occur

Each page has a specific layout and set of components, with the Editor being the most complex.

```mermaid
flowchart TD
    subgraph "Window Structure"
        direction TB
        AppWindow["Electron Window"]
        AppBody["Body (DOM Root)"]
        PageContainer["Page Container"]
        
        AppWindow --> AppBody
        AppBody --> PageContainer
        
        PageContainer --> HomeContent["Home Content"]
        PageContainer --> EditorContent["Editor Content"]
        PageContainer --> CrashContent["Crash Report Content"]
    end
    
    subgraph "Editor Structure"
        direction TB
        EditorContent --> Canvas["WebGL Canvas"]
        EditorContent --> MainPanel["Main Panel (Left)"]
        EditorContent --> EditOptions["Editing Options (Top)"]
        EditorContent --> InstancePanel["Instance Panel (Right)"]
        
        MainPanel --> LayerList["Layer List"]
        MainPanel --> ToolPalette["Tool Palette"]
        
        Canvas --> LevelView["Level View"]
        Canvas --> WorldView["World View"]
    end
```

Sources: [app/assets/tpl/pages/editor.html:1-19](), [app/assets/tpl/pages/home.html:1-16](), [src/electron.renderer/page/Home.hx:1-85](), [src/electron.renderer/page/Editor.hx:1-96]()

## Event System

LDtk uses a global event system to coordinate UI updates and respond to user actions and data changes. This event-driven architecture enables loose coupling between components.

```mermaid
flowchart LR
    subgraph "Event Sources"
        UserInput["User Input\n(Mouse/Keyboard)"]
        DataChanges["Data Changes\n(Project/Level/Layer)"]
        ToolActions["Tool Actions"]
        SystemEvents["System Events"]
    end
    
    subgraph "Event Dispatcher"
        GlobalEvents["GlobalEventDispatcher"]
    end
    
    subgraph "Event Handlers"
        Editor["Editor"]
        LevelRender["LevelRender"]
        WorldRender["WorldRender"]
        Panels["UI Panels"]
        Tools["Tool System"]
    end
    
    UserInput --> GlobalEvents
    DataChanges --> GlobalEvents
    ToolActions --> GlobalEvents
    SystemEvents --> GlobalEvents
    
    GlobalEvents --> Editor
    GlobalEvents --> LevelRender
    GlobalEvents --> WorldRender
    GlobalEvents --> Panels
    GlobalEvents --> Tools
```

Key event types include:
- **ViewportChanged** - Camera movement/zoom
- **ProjectSelected/Changed** - Project data updates
- **LevelSelected/Changed** - Level editing events
- **LayerEvents** - Layer definition and instance changes
- **EntityEvents** - Entity definition and instance changes
- **ToolEvents** - Tool selection and option changes

Sources: [src/electron.renderer/EditorTypes.hx:1-96](), [src/electron.renderer/page/Editor.hx:27-34](), [src/electron.renderer/display/LevelRender.hx:73-234]()

## Modal and Dialog System

LDtk has a comprehensive modal dialog system for displaying forms, panels, menus, and other UI elements. The modal system is designed to be stackable, allowing multiple modals to be open simultaneously.

```mermaid
classDiagram
    class Modal {
        +jModalAndMask: jQuery
        +jContent: jQuery
        +jFooter: jQuery
        +open()
        +close()
    }
    
    class Panel {
        +jPanel: jQuery
        +linkToButton()
    }
    
    class ContextMenu {
        +addAction()
        +addSeparator()
        +addTitle()
    }
    
    class Dialog {
        +buttons: Array
        +setAnchor()
    }
    
    class CommandPalette {
        +searchElements: Array
        +onSelect()
    }
    
    Modal <|-- Panel
    Modal <|-- ContextMenu
    Modal <|-- Dialog
    Modal <|-- CommandPalette
    
    class EditLayerDefs {
        +updateList()
        +select()
    }
    
    class EditAllAutoLayerRules {
        +updateFullPanel()
        +onCreateRule()
    }
    
    Panel <|-- EditLayerDefs
    Panel <|-- EditAllAutoLayerRules
```

The modal system provides:
- **Panels** - Non-modal interface panels for editing
- **ContextMenus** - Right-click menus for context-specific actions
- **Dialogs** - Confirmation and input dialogs
- **CommandPalette** - Global search and command interface

Sources: [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx:1-68](), [src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx:1-86](), [src/electron.renderer/ui/modal/ContextMenu.hx:1-26](), [src/electron.renderer/ui/CommandPalette.hx:1-19]()

## Main Editor UI Components

The editor interface consists of several key UI regions:

1. **Main Panel** (left side) - Contains the layer list and tool palette
2. **Editing Options** (top) - Contextual options for the current tool
3. **Instance Panel** (right side) - For editing selected instances
4. **Canvas** - The main editing area with level or world view

```mermaid
flowchart TD
    subgraph "Editor UI Structure"
        direction LR
        MainPanel["Main Panel\n(Left)"]
        EditOptions["Editing Options\n(Top)"]
        Canvas["Canvas\n(Center)"]
        InstancePanel["Instance Panel\n(Right)"]
        
        subgraph "Main Panel Components"
            MainButtons["Main Buttons"]
            LayerList["Layer List"]
            ToolPalette["Tool Palette"]
            
            MainPanel --> MainButtons
            MainPanel --> LayerList
            MainPanel --> ToolPalette
        end
        
        subgraph "Canvas Components"
            LevelView["Level View"]
            WorldView["World View"]
            
            Canvas --> LevelView
            Canvas --> WorldView
        end
        
        subgraph "Instance Panel Components"
            EntityEditor["Entity Editor"]
            LevelEditor["Level Editor"]
            LayerEditor["Layer Editor"]
            
            InstancePanel --> EntityEditor
            InstancePanel --> LevelEditor
            InstancePanel --> LayerEditor
        end
    end
```

The main panel can be toggled between normal and "zen" modes (using the TAB key), allowing for more canvas space when needed.

Sources: [app/assets/tpl/pages/editor.html:1-19](), [src/electron.renderer/page/Editor.hx:14-66]()

## Rendering System

LDtk's UI includes a sophisticated rendering system for displaying levels and worlds. The rendering system consists of multiple layers:

```mermaid
flowchart TD
    subgraph "Rendering Hierarchy"
        direction TB
        Root["Root Container"]
        
        Root --> BgLayer["Background Layer"]
        Root --> MainLayer["Main Layer"]
        Root --> UILayer["UI Layer"]
        Root --> TopLayer["Top Layer"]
        
        BgLayer --> BgColor["Background Color"]
        BgLayer --> BgImage["Background Image"]
        
        MainLayer --> LayersWrapper["Layers Wrapper"]
        LayersWrapper --> LayerRenders["Layer Renders"]
        
        UILayer --> Bounds["Level Bounds"]
        UILayer --> Grid["Grid"]
        UILayer --> Rulers["Rulers"]
        
        TopLayer --> Cursor["Cursor"]
        TopLayer --> Temp["Temporary Graphics"]
    end
```

The rendering system is optimized with an invalidation mechanism that only redraws parts of the UI that have changed.

Sources: [src/electron.renderer/display/LevelRender.hx:40-66](), [src/electron.renderer/page/Editor.hx:49-102]()

## UI Styling System

LDtk has a comprehensive CSS-based styling system that defines the visual appearance of all UI components. The styling is organized in the `app.scss` file and includes definitions for:

- **Colors and themes** - Base colors and visual theme
- **Typography** - Fonts and text styles
- **Components** - Buttons, inputs, lists, etc.
- **Icons** - Vector icons for UI elements
- **Animations** - Visual feedback and transitions

A notable feature is the icon system, which provides a large set of built-in icons that are used throughout the interface.

Sources: [app/assets/css/app.scss:1-200]()

## UI Interaction Patterns

LDtk's UI is designed around several consistent interaction patterns:

1. **Tool-based editing** - Select a tool, then interact with the canvas
2. **Context menus** - Right-click for context-specific actions
3. **Command palette** - Global search and commands (CTRL+F)
4. **Keyboard shortcuts** - For common actions
5. **Drag and drop** - For arranging UI elements and level content

```mermaid
flowchart LR
    subgraph "User Input Flow"
        direction LR
        Input["User Input"]
        
        Input --> MouseInput["Mouse Input"]
        Input --> KeyboardInput["Keyboard Input"]
        
        MouseInput --> ClickHandling["Click Handling"]
        MouseInput --> DragHandling["Drag Handling"]
        MouseInput --> WheelHandling["Wheel Handling"]
        
        KeyboardInput --> ShortcutHandling["Shortcut Handling"]
        KeyboardInput --> ToolNavigation["Tool Navigation"]
        
        ClickHandling --> ToolAction["Tool Action"]
        ClickHandling --> UIInteraction["UI Interaction"]
        
        DragHandling --> CanvasPanning["Canvas Panning"]
        DragHandling --> ElementMoving["Element Moving"]
        
        WheelHandling --> Zooming["Zooming"]
        
        ShortcutHandling --> CommandExecution["Command Execution"]
        ToolNavigation --> ToolCycling["Tool Cycling (WASD)"]
    end
```

Sources: [src/electron.renderer/App.hx:192-230](), [src/electron.renderer/page/Editor.hx:518-594]()

## Help System

LDtk includes an integrated help system accessible from various parts of the UI:

1. **Tooltips** - Hover tooltips for UI elements
2. **Contextual help** - Help buttons in panels
3. **Help page** - Comprehensive help reference
4. **Online documentation links** - Links to web documentation

```mermaid
flowchart TD
    subgraph "Help System Components"
        direction TB
        HelpButton["Help Button"]
        HelpPage["Help Page"]
        Tooltips["Tooltips"]
        ContextualHelp["Contextual Help"]
        OnlineLinks["Online Documentation Links"]
        
        HelpButton --> HelpPage
        HelpPage --> OnlineLinks
        ContextualHelp --> OnlineLinks
    end
```

The help page includes keyboard shortcut references, video tutorials, and links to external resources.

Sources: [app/assets/tpl/help.html:1-39]()

## UI Adaptability

LDtk's UI can adapt to different workflows and preferences:

1. **Zen Mode** - Toggle with TAB to hide panels for more canvas space
2. **Customizable panels** - Resize and adjust panels
3. **Tool options** - Configure tool behavior
4. **View options** - Control grid, opacity, and other visual settings

These adaptability features allow users to optimize the interface for their specific workflows.

Sources: [src/electron.renderer/page/Editor.hx:160-226]()

## Conclusion

LDtk's user interface is a comprehensive system built on a flexible, event-driven architecture. It combines efficient rendering with responsive interaction patterns to create a powerful level editing experience. The modular design with loosely coupled components allows the system to scale while maintaining good performance.

For more detailed information on specific UI subsystems, refer to the following pages:
- [Editor UI](#3.1) - Details on the main editor interface
- [Forms and Panels](#3.2) - In-depth look at the form system
- [Tool System](#3.3) - Explanation of the tool interaction model
- [Help System](#3.4) - Documentation on the help and tooltips

---

