<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 3 UI System · fetched 2026-11-12 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/WindowManager.cpp
- src/openrct2-ui/input/MouseInput.cpp
- src/openrct2-ui/interface/Widget.cpp
- src/openrct2-ui/interface/Window.cpp
- src/openrct2-ui/interface/Window.h
- src/openrct2-ui/scripting/CustomListView.cpp
- src/openrct2-ui/scripting/CustomListView.h
- src/openrct2-ui/scripting/CustomMenu.cpp
- src/openrct2-ui/scripting/CustomMenu.h
- src/openrct2-ui/scripting/CustomWindow.cpp
- src/openrct2-ui/scripting/CustomWindow.h
- src/openrct2-ui/scripting/ScUi.hpp
- src/openrct2-ui/scripting/ScWidget.hpp
- src/openrct2-ui/scripting/ScWindow.hpp
- src/openrct2-ui/scripting/UiExtensions.cpp
- src/openrct2-ui/windows/Cheats.cpp
- src/openrct2-ui/windows/EditorInventionsList.cpp
- src/openrct2-ui/windows/EditorObjectSelection.cpp
- src/openrct2-ui/windows/Finances.cpp
- src/openrct2-ui/windows/Footpath.cpp
- src/openrct2-ui/windows/Guest.cpp
- src/openrct2-ui/windows/GuestList.cpp
- src/openrct2-ui/windows/InstallTrack.cpp
- src/openrct2-ui/windows/LoadSave.cpp
- src/openrct2-ui/windows/Map.cpp
- src/openrct2-ui/windows/Multiplayer.cpp
- src/openrct2-ui/windows/NewCampaign.cpp
- src/openrct2-ui/windows/NewRide.cpp
- src/openrct2-ui/windows/Park.cpp
- src/openrct2-ui/windows/Player.cpp
- src/openrct2-ui/windows/Research.cpp
- src/openrct2-ui/windows/Ride.cpp
- src/openrct2-ui/windows/RideList.cpp
- src/openrct2-ui/windows/Scenery.cpp
- src/openrct2-ui/windows/ShortcutKeys.cpp
- src/openrct2-ui/windows/Staff.cpp
- src/openrct2-ui/windows/StaffList.cpp
- src/openrct2-ui/windows/Themes.cpp
- src/openrct2-ui/windows/TileInspector.cpp
- src/openrct2-ui/windows/TopToolbar.cpp
- src/openrct2-ui/windows/TrackDesignPlace.cpp
- src/openrct2-ui/windows/TrackList.cpp
- src/openrct2-ui/windows/Viewport.cpp
- src/openrct2/actions/TrackDesignAction.cpp
- src/openrct2/drawing/LightFX.cpp
- src/openrct2/drawing/LightFX.h
- src/openrct2/interface/Viewport.cpp
- src/openrct2/interface/Viewport.h
- src/openrct2/interface/Widget.h
- src/openrct2/interface/Window.cpp
- src/openrct2/interface/Window.h
- src/openrct2/management/Research.cpp
- src/openrct2/management/Research.h
- src/openrct2/rct1/T4Importer.cpp
- src/openrct2/rct2/T6Exporter.cpp
- src/openrct2/rct2/T6Importer.cpp
- src/openrct2/ride/TrackDesign.cpp
- src/openrct2/ride/TrackDesign.h
- src/openrct2/ride/TrackDesignSave.cpp
- src/openrct2/ui/DummyWindowManager.cpp
- src/openrct2/ui/WindowManager.h
- src/openrct2/windows/Intent.cpp
- src/openrct2/windows/Intent.h

</details>



The UI System in OpenRCT2 provides the complete user interface infrastructure for the game, including window management, user input handling, 3D viewport rendering, and interactive widgets. This system manages everything from the main toolbar and individual windows to the complex viewport that displays the 3D game world.

For information about the core application lifecycle and context management, see [Application Context and Lifecycle](#1.2). For details about game logic that the UI displays, see [Game Logic](#4).

## Window Management Architecture

The UI system is built around a hierarchical window management architecture where `WindowManager` serves as the central coordinator for all UI operations.

### Core Window Management Flow

```mermaid
graph TB
    subgraph "Window Management Core"
        WM["WindowManager"]
        WB["WindowBase"]
        WINDOW["Window"]
        INTENT["Intent System"]
    end
    
    subgraph "Window Lifecycle"
        OPEN["Window Creation"]
        UPDATE["Update Loop"]
        EVENT["Event Handling"]
        CLOSE["Window Destruction"]
    end
    
    subgraph "UI Components"
        WIDGET["Widget System"]
        VIEWPORT["Viewport"]
        TOOLBAR["TopToolbar"]
        SCROLL["ScrollWidget"]
    end
    
    subgraph "Input Processing"
        MOUSE["MouseInput"]
        KEYBOARD["KeyboardInput"]
        TOOL["Tool System"]
    end
    
    WM --> WB
    WB --> WINDOW
    WM --> INTENT
    
    OPEN --> UPDATE
    UPDATE --> EVENT
    EVENT --> CLOSE
    
    WM --> OPEN
    WM --> UPDATE
    WM --> CLOSE
    
    WINDOW --> WIDGET
    WINDOW --> VIEWPORT
    WINDOW --> TOOLBAR
    
    MOUSE --> EVENT
    KEYBOARD --> EVENT
    TOOL --> EVENT
    
    INTENT --> EVENT
```

The `WindowManager` class serves as the primary interface for creating, managing, and coordinating all windows in the system. It maintains the global window list and handles window lifecycle events.

Sources: [src/openrct2-ui/WindowManager.cpp:52-59](), [src/openrct2/interface/Window.cpp:39-48](), [src/openrct2/interface/Window.h:36-98]()

### Window Class Hierarchy

```mermaid
graph TB
    WB["WindowBase"]
    WINDOW["Window"]
    
    subgraph "Specific Window Types"
        RIDE["RideWindow"]
        GUEST["GuestWindow"]
        PARK["ParkWindow"]
        TOOLBAR["TopToolbar"]
        SCENERY["SceneryWindow"]
        MAP["MapWindow"]
        CUSTOM["CustomWindow"]
    end
    
    WB --> WINDOW
    WINDOW --> RIDE
    WINDOW --> GUEST
    WINDOW --> PARK
    WINDOW --> TOOLBAR
    WINDOW --> SCENERY
    WINDOW --> MAP
    WINDOW --> CUSTOM
```

The window system uses inheritance where `WindowBase` provides core functionality and `Window` adds additional features. Specific window types inherit from `Window` and implement their own specialized behavior.

Sources: [src/openrct2/interface/Window.h:35-133](), [src/openrct2-ui/windows/Ride.cpp:644-678](), [src/openrct2-ui/windows/Guest.cpp:202-210]()

## Widget System

The widget system provides the building blocks for all UI components within windows. Widgets handle user interaction, drawing, and layout management.

### Widget Types and Structure

```mermaid
graph LR
    subgraph "Core Widget Types"
        EMPTY["WidgetType::empty"]
        PANEL["WidgetType::panel"]
        BUTTON["WidgetType::button"]
        FLATBTN["WidgetType::flatBtn"]
    end
    
    subgraph "Input Widgets"
        TEXTBOX["WidgetType::textBox"]
        SPINNER["WidgetType::spinner"]
        DROPDOWN["WidgetType::dropdownMenu"]
        CHECKBOX["WidgetType::checkbox"]
    end
    
    subgraph "Display Widgets"
        LABEL["WidgetType::label"]
        SCROLL["WidgetType::scroll"]
        VIEWPORT["WidgetType::viewport"]
        TAB["WidgetType::tab"]
    end
    
    subgraph "Specialized Widgets"
        HEADER["WidgetType::tableHeader"]
        PROGRESS["WidgetType::progressBar"]
        COLORBTN["WidgetType::colourBtn"]
        RESIZE["WidgetType::resize"]
    end
```

Each widget type serves a specific purpose in the UI, from basic display elements to complex interactive components. The widget system includes helper functions for creating common widget combinations.

Sources: [src/openrct2-ui/interface/Widget.cpp:1-54](), [src/openrct2-ui/windows/Ride.cpp:245-277]()

### Widget Creation and Layout

```mermaid
graph TB
    MAKE["makeWidgets()"]
    WIDGET["Widget Definition"]
    LAYOUT["Layout Calculation"]
    RENDER["Widget Rendering"]
    INTERACT["User Interaction"]
    
    MAKE --> WIDGET
    WIDGET --> LAYOUT
    LAYOUT --> RENDER
    RENDER --> INTERACT
    INTERACT --> LAYOUT
    
    subgraph "Widget Helpers"
        SPINNER["makeSpinnerWidgets()"]
        DROPDOWN["makeDropdownWidgets()"]
        TAB["makeTab()"]
        BUTTON["makeWidget()"]
    end
    
    MAKE --> SPINNER
    MAKE --> DROPDOWN
    MAKE --> TAB
    MAKE --> BUTTON
```

Widgets are typically defined using helper functions that create consistent layouts and handle common widget combinations like spinners (which include increase/decrease buttons) and dropdowns.

Sources: [src/openrct2-ui/windows/Ride.cpp:287-289](), [src/openrct2-ui/interface/Widget.cpp:1-200]()

## Viewport System

The viewport system manages the 3D display of the game world, handling camera positioning, zoom levels, and rendering coordination.

### Viewport Architecture

```mermaid
graph TB
    subgraph "Viewport Management"
        VP["Viewport"]
        VPMGR["ViewportManager"]
        FOCUS["Focus System"]
        CAMERA["Camera Controls"]
    end
    
    subgraph "Rendering Pipeline"
        PAINT["Paint System"]
        DRAW["Drawing Engine"]
        RT["RenderTarget"]
        SPRITE["Sprite Rendering"]
    end
    
    subgraph "World Coordinates"
        WORLD["World Coordinates"]
        SCREEN["Screen Coordinates"]
        TRANSFORM["Coordinate Transform"]
        ZOOM["Zoom System"]
    end
    
    VP --> VPMGR
    VP --> FOCUS
    VP --> CAMERA
    
    VP --> PAINT
    PAINT --> DRAW
    DRAW --> RT
    DRAW --> SPRITE
    
    WORLD --> TRANSFORM
    TRANSFORM --> SCREEN
    ZOOM --> TRANSFORM
    
    VP --> WORLD
    VP --> ZOOM
```

The viewport system translates 3D world coordinates to 2D screen coordinates and manages the rendering pipeline that draws the game world.

Sources: [src/openrct2/interface/Viewport.cpp:95-227](), [src/openrct2/interface/Viewport.h:1-341]()

### Viewport Creation and Focus

```mermaid
graph LR
    CREATE["ViewportCreate()"]
    WINDOW["WindowBase"]
    VP["Viewport"]
    FOCUS["Focus::GetPos()"]
    
    subgraph "Focus Types"
        COORD["CoordinateFocus"]
        ENTITY["EntityFocus"]
    end
    
    CREATE --> WINDOW
    WINDOW --> VP
    VP --> FOCUS
    FOCUS --> COORD
    FOCUS --> ENTITY
    
    VP --> RENDER["Viewport Rendering"]
    RENDER --> PAINT["Paint Operations"]
```

Viewports can focus on either fixed coordinates or dynamic entities, allowing the camera to follow moving objects or stay fixed on specific locations.

Sources: [src/openrct2/interface/Viewport.cpp:182-227](), [src/openrct2/interface/Viewport.cpp:141-163]()

## Input and Interaction System

The UI system handles various forms of user input including mouse interactions, keyboard input, and tool operations.

### Input Processing Flow

```mermaid
graph TB
    subgraph "Input Sources"
        MOUSE["Mouse Events"]
        KEYBOARD["Keyboard Events"]
        TOOL["Tool Events"]
    end
    
    subgraph "Input Manager"
        INPUTMGR["InputManager"]
        MOUSEINPUT["MouseInput"]
        SHORTCUT["ShortcutManager"]
    end
    
    subgraph "Window Events"
        ONCLICK["OnMouseUp()"]
        ONDOWN["OnMouseDown()"]
        ONDRAG["OnMouseDrag()"]
        ONKEY["OnKeyDown()"]
        ONTOOL["OnToolUpdate()"]
    end
    
    subgraph "Widget Events"
        WCLICK["Widget Click"]
        WDRAG["Widget Drag"]
        WHOVER["Widget Hover"]
        WFOCUS["Widget Focus"]
    end
    
    MOUSE --> INPUTMGR
    KEYBOARD --> INPUTMGR
    TOOL --> INPUTMGR
    
    INPUTMGR --> MOUSEINPUT
    INPUTMGR --> SHORTCUT
    
    MOUSEINPUT --> ONCLICK
    MOUSEINPUT --> ONDOWN
    MOUSEINPUT --> ONDRAG
    SHORTCUT --> ONKEY
    TOOL --> ONTOOL
    
    ONCLICK --> WCLICK
    ONDRAG --> WDRAG
    MOUSEINPUT --> WHOVER
    ONKEY --> WFOCUS
```

Input events flow from the operating system through the input manager to specific window and widget event handlers.

Sources: [src/openrct2-ui/input/MouseInput.cpp:10-71](), [src/openrct2-ui/windows/TopToolbar.cpp:302-383]()

### Tool System

```mermaid
graph TB
    TOOLSET["ToolSet()"]
    CURRENT["gCurrentToolId"]
    WIDGET["gCurrentToolWidget"]
    
    subgraph "Tool Types"
        ARROW["Tool::arrow"]
        PICKER["Tool::picker"]
        CROSSHAIR["Tool::crosshair"]
        BULLDOZER["Tool::bulldozer"]
        PAINT["Tool::paintDown"]
    end
    
    subgraph "Tool Events"
        UPDATE["OnToolUpdate()"]
        DOWN["OnToolDown()"]
        DRAG["OnToolDrag()"]
        UP["OnToolUp()"]
        ABORT["OnToolAbort()"]
    end
    
    TOOLSET --> CURRENT
    TOOLSET --> WIDGET
    
    CURRENT --> ARROW
    CURRENT --> PICKER
    CURRENT --> CROSSHAIR
    CURRENT --> BULLDOZER
    CURRENT --> PAINT
    
    CURRENT --> UPDATE
    CURRENT --> DOWN
    CURRENT --> DRAG
    CURRENT --> UP
    CURRENT --> ABORT
```

The tool system manages different interaction modes, allowing users to perform various operations like placing objects, demolishing structures, or picking colors.

Sources: [src/openrct2/interface/Window.h:249-263](), [src/openrct2-ui/windows/TopToolbar.cpp:541-585]()

## Window Types and Functionality

OpenRCT2 includes numerous specialized window types, each serving specific game functions.

### Major Window Categories

```mermaid
graph TB
    subgraph "Main Interface"
        MAIN["MainWindow"]
        TOOLBAR["TopToolbar"]
        BOTTOM["BottomToolbar"]
    end
    
    subgraph "Game Management"
        RIDE["RideWindow"]
        PARK["ParkWindow"]
        FINANCE["FinancesWindow"]
        RESEARCH["ResearchWindow"]
    end
    
    subgraph "Entity Management"
        GUEST["GuestWindow"]
        STAFF["StaffWindow"]
        GUESTLIST["GuestListWindow"]
        STAFFLIST["StaffListWindow"]
    end
    
    subgraph "Construction"
        NEWRIDE["NewRideWindow"]
        CONSTRUCTION["RideConstructionWindow"]
        SCENERY["SceneryWindow"]
        FOOTPATH["FootpathWindow"]
    end
    
    subgraph "Tools and Utilities"
        MAP["MapWindow"]
        TILE["TileInspectorWindow"]
        LOADSAVE["LoadSaveWindow"]
        OPTIONS["OptionsWindow"]
    end
    
    MAIN --> TOOLBAR
    MAIN --> BOTTOM
```

Each window type implements specific functionality for managing different aspects of the game, from individual rides to park-wide finances.

Sources: [src/openrct2-ui/WindowManager.cpp:61-150](), [src/openrct2-ui/windows/Ride.cpp:80-101]()

### Window Communication via Intent System

```mermaid
graph LR
    SENDER["Source Window"]
    INTENT["Intent"]
    BROADCAST["ContextBroadcastIntent()"]
    RECEIVER["Target Window"]
    
    subgraph "Intent Types"
        REFRESH["INTENT_ACTION_REFRESH"]
        UPDATE["INTENT_ACTION_UPDATE"]
        CLOSE["INTENT_ACTION_CLOSE"]
        NAVIGATE["INTENT_ACTION_NAVIGATE"]
    end
    
    SENDER --> INTENT
    INTENT --> BROADCAST
    BROADCAST --> RECEIVER
    
    INTENT --> REFRESH
    INTENT --> UPDATE
    INTENT --> CLOSE
    INTENT --> NAVIGATE
    
    RECEIVER --> ACTION["Action Handler"]
```

The Intent system provides a decoupled communication mechanism between windows, allowing them to trigger actions in other parts of the UI without direct references.

Sources: [src/openrct2-ui/windows/EditorObjectSelection.cpp:333-339](), [src/openrct2/windows/Intent.h:1-50]()

## Rendering and Drawing

The UI system includes sophisticated rendering capabilities for both 2D UI elements and 3D world display.

### Drawing System Architecture

```mermaid
graph TB
    subgraph "Drawing Engine"
        ENGINE["IDrawingEngine"]
        CONTEXT["DrawingContext"]
        TARGET["RenderTarget"]
    end
    
    subgraph "Paint System"
        PAINT["Paint Session"]
        PAINTJOB["Paint Job"]
        COLUMNS["Paint Columns"]
        POOL["JobPool"]
    end
    
    subgraph "Rendering Elements"
        SPRITE["Sprite Rendering"]
        TEXT["Text Rendering"]
        SHAPE["Shape Drawing"]
        CLIP["Clipping"]
    end
    
    ENGINE --> CONTEXT
    CONTEXT --> TARGET
    
    TARGET --> PAINT
    PAINT --> PAINTJOB
    PAINTJOB --> COLUMNS
    COLUMNS --> POOL
    
    PAINT --> SPRITE
    PAINT --> TEXT
    PAINT --> SHAPE
    PAINT --> CLIP
```

The drawing system uses a multi-threaded paint system for complex 3D rendering while providing simpler 2D drawing functions for UI elements.

Sources: [src/openrct2/interface/Viewport.cpp:71-83](), [src/openrct2/interface/Viewport.cpp:82-88]()

### UI-Specific Window Management

```mermaid
graph TB
    WM["WindowManager::UpdateMouseWheel()"]
    INPUT["Input Processing"]
    WINDOW["Window Focus"]
    SCROLL["Scroll Handling"]
    
    subgraph "Window State Management"
        VISIBLE["Window Visibility"]
        ZORDER["Z-Order Management"]
        OVERLAP["Overlap Detection"]
        DIRTY["Dirty Region Tracking"]
    end
    
    WM --> INPUT
    INPUT --> WINDOW
    WINDOW --> SCROLL
    
    WINDOW --> VISIBLE
    WINDOW --> ZORDER
    VISIBLE --> OVERLAP
    OVERLAP --> DIRTY
```

The window manager maintains window state including visibility, z-ordering, and dirty region tracking for efficient rendering.

Sources: [src/openrct2/interface/Window.cpp:125-197](), [src/openrct2-ui/WindowManager.cpp:193-195]()

---

