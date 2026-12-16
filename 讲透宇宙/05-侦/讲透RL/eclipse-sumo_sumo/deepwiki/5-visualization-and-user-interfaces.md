<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-sumo/sumo · page 5 Visualization and User Interfaces · fetched 2026-11-13 -->

# Visualization and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/GUIApplicationWindow.cpp](src/gui/GUIApplicationWindow.cpp)
- [src/gui/GUIApplicationWindow.h](src/gui/GUIApplicationWindow.h)
- [src/gui/GUIViewTraffic.cpp](src/gui/GUIViewTraffic.cpp)
- [src/gui/GUIViewTraffic.h](src/gui/GUIViewTraffic.h)
- [src/guisim_main.cpp](src/guisim_main.cpp)
- [src/netedit/GNEApplicationWindow.cpp](src/netedit/GNEApplicationWindow.cpp)
- [src/netedit/GNEApplicationWindow.h](src/netedit/GNEApplicationWindow.h)
- [src/netedit/GNEApplicationWindowHelper.cpp](src/netedit/GNEApplicationWindowHelper.cpp)
- [src/netedit/GNEApplicationWindowHelper.h](src/netedit/GNEApplicationWindowHelper.h)
- [src/netedit/GNELoadThread.cpp](src/netedit/GNELoadThread.cpp)
- [src/netedit/GNELoadThread.h](src/netedit/GNELoadThread.h)
- [src/netedit/GNENet.cpp](src/netedit/GNENet.cpp)
- [src/netedit/GNENet.h](src/netedit/GNENet.h)
- [src/netedit/GNENetHelper.cpp](src/netedit/GNENetHelper.cpp)
- [src/netedit/GNENetHelper.h](src/netedit/GNENetHelper.h)
- [src/netedit/GNEViewNet.cpp](src/netedit/GNEViewNet.cpp)
- [src/netedit/GNEViewNet.h](src/netedit/GNEViewNet.h)
- [src/netedit/GNEViewNetHelper.cpp](src/netedit/GNEViewNetHelper.cpp)
- [src/netedit/GNEViewNetHelper.h](src/netedit/GNEViewNetHelper.h)
- [src/osgview/CMakeLists.txt](src/osgview/CMakeLists.txt)
- [src/osgview/GUIOSGBuilder.cpp](src/osgview/GUIOSGBuilder.cpp)
- [src/osgview/GUIOSGBuilder.h](src/osgview/GUIOSGBuilder.h)
- [src/osgview/GUIOSGHeader.h](src/osgview/GUIOSGHeader.h)
- [src/osgview/GUIOSGManipulator.cpp](src/osgview/GUIOSGManipulator.cpp)
- [src/osgview/GUIOSGManipulator.h](src/osgview/GUIOSGManipulator.h)
- [src/osgview/GUIOSGPerspectiveChanger.cpp](src/osgview/GUIOSGPerspectiveChanger.cpp)
- [src/osgview/GUIOSGPerspectiveChanger.h](src/osgview/GUIOSGPerspectiveChanger.h)
- [src/osgview/GUIOSGView.cpp](src/osgview/GUIOSGView.cpp)
- [src/osgview/GUIOSGView.h](src/osgview/GUIOSGView.h)
- [src/utils/foxtools/MFXButtonTooltip.cpp](src/utils/foxtools/MFXButtonTooltip.cpp)
- [src/utils/foxtools/MFXButtonTooltip.h](src/utils/foxtools/MFXButtonTooltip.h)
- [src/utils/foxtools/MFXCheckableButton.cpp](src/utils/foxtools/MFXCheckableButton.cpp)
- [src/utils/foxtools/MFXCheckableButton.h](src/utils/foxtools/MFXCheckableButton.h)
- [src/utils/foxtools/MFXLCDLabel.cpp](src/utils/foxtools/MFXLCDLabel.cpp)
- [src/utils/foxtools/MFXLCDLabel.h](src/utils/foxtools/MFXLCDLabel.h)
- [src/utils/foxtools/MFXLabelTooltip.cpp](src/utils/foxtools/MFXLabelTooltip.cpp)
- [src/utils/foxtools/MFXLabelTooltip.h](src/utils/foxtools/MFXLabelTooltip.h)
- [src/utils/foxtools/MFXMenuButtonTooltip.cpp](src/utils/foxtools/MFXMenuButtonTooltip.cpp)
- [src/utils/foxtools/MFXMenuButtonTooltip.h](src/utils/foxtools/MFXMenuButtonTooltip.h)
- [src/utils/foxtools/MFXSevenSegment.cpp](src/utils/foxtools/MFXSevenSegment.cpp)
- [src/utils/foxtools/MFXSevenSegment.h](src/utils/foxtools/MFXSevenSegment.h)
- [src/utils/foxtools/MFXStaticToolTip.cpp](src/utils/foxtools/MFXStaticToolTip.cpp)
- [src/utils/foxtools/MFXStaticToolTip.h](src/utils/foxtools/MFXStaticToolTip.h)
- [src/utils/foxtools/MFXTextFieldTooltip.cpp](src/utils/foxtools/MFXTextFieldTooltip.cpp)
- [src/utils/foxtools/MFXTextFieldTooltip.h](src/utils/foxtools/MFXTextFieldTooltip.h)
- [src/utils/foxtools/MFXToggleButtonTooltip.cpp](src/utils/foxtools/MFXToggleButtonTooltip.cpp)
- [src/utils/foxtools/MFXToggleButtonTooltip.h](src/utils/foxtools/MFXToggleButtonTooltip.h)
- [src/utils/gui/cursors/GUICursorSubSys.cpp](src/utils/gui/cursors/GUICursorSubSys.cpp)
- [src/utils/gui/globjects/CMakeLists.txt](src/utils/gui/globjects/CMakeLists.txt)
- [src/utils/gui/globjects/GUICursorDialog.cpp](src/utils/gui/globjects/GUICursorDialog.cpp)
- [src/utils/gui/globjects/GUICursorDialog.h](src/utils/gui/globjects/GUICursorDialog.h)
- [src/utils/gui/globjects/GUISaveDialog.cpp](src/utils/gui/globjects/GUISaveDialog.cpp)
- [src/utils/gui/globjects/GUISaveDialog.h](src/utils/gui/globjects/GUISaveDialog.h)
- [src/utils/gui/settings/GUISettingsHandler.cpp](src/utils/gui/settings/GUISettingsHandler.cpp)
- [src/utils/gui/settings/GUISettingsHandler.h](src/utils/gui/settings/GUISettingsHandler.h)
- [src/utils/gui/settings/GUIVisualizationSettings.cpp](src/utils/gui/settings/GUIVisualizationSettings.cpp)
- [src/utils/gui/settings/GUIVisualizationSettings.h](src/utils/gui/settings/GUIVisualizationSettings.h)
- [src/utils/gui/shortcuts/GUIShortcuts.h](src/utils/gui/shortcuts/GUIShortcuts.h)
- [src/utils/gui/shortcuts/GUIShortcutsSubSys.cpp](src/utils/gui/shortcuts/GUIShortcutsSubSys.cpp)
- [src/utils/gui/shortcuts/GUIShortcutsSubSys.h](src/utils/gui/shortcuts/GUIShortcutsSubSys.h)
- [src/utils/gui/windows/GUIAppEnum.h](src/utils/gui/windows/GUIAppEnum.h)
- [src/utils/gui/windows/GUIDanielPerspectiveChanger.cpp](src/utils/gui/windows/GUIDanielPerspectiveChanger.cpp)
- [src/utils/gui/windows/GUIDanielPerspectiveChanger.h](src/utils/gui/windows/GUIDanielPerspectiveChanger.h)
- [src/utils/gui/windows/GUIDialog_ViewSettings.cpp](src/utils/gui/windows/GUIDialog_ViewSettings.cpp)
- [src/utils/gui/windows/GUIDialog_ViewSettings.h](src/utils/gui/windows/GUIDialog_ViewSettings.h)
- [src/utils/gui/windows/GUIMainWindow.cpp](src/utils/gui/windows/GUIMainWindow.cpp)
- [src/utils/gui/windows/GUIMainWindow.h](src/utils/gui/windows/GUIMainWindow.h)
- [src/utils/gui/windows/GUIPerspectiveChanger.cpp](src/utils/gui/windows/GUIPerspectiveChanger.cpp)
- [src/utils/gui/windows/GUIPerspectiveChanger.h](src/utils/gui/windows/GUIPerspectiveChanger.h)
- [src/utils/gui/windows/GUISUMOAbstractView.cpp](src/utils/gui/windows/GUISUMOAbstractView.cpp)
- [src/utils/gui/windows/GUISUMOAbstractView.h](src/utils/gui/windows/GUISUMOAbstractView.h)

</details>



This document provides an overview of the visualization systems and user interfaces in SUMO (Simulation of Urban MObility). It covers the architecture of the GUI components, visualization mechanisms, view types, and how user interface elements interact with the simulation and network editing functionality.

## Architecture Overview

SUMO's visualization system is built on FOX toolkit for UI components and OpenGL for rendering. The architecture follows a modular design with specialized views for different applications (simulation view, network editor view, and 3D view).

```mermaid
graph TD
    subgraph "Core UI Components"
        GUIMainWindow["GUIMainWindow<br/>Base application window"]
        GUISUMOAbstractView["GUISUMOAbstractView<br/>Abstract view base class"]
        GUIGlChildWindow["GUIGlChildWindow<br/>OpenGL container"]
    end
    
    subgraph "Specialized Views"
        GUIViewTraffic["GUIViewTraffic<br/>Simulation view in SUMO-GUI"]
        GNEViewNet["GNEViewNet<br/>Network editor view in netedit"]
        GUIOSGView["GUIOSGView<br/>3D OpenSceneGraph view"]
    end
    
    subgraph "Visualization Control"
        GUIVisualizationSettings["GUIVisualizationSettings<br/>View settings"]
        GUIDialog_ViewSettings["GUIDialog_ViewSettings<br/>Settings dialog"]
        GUIPerspectiveChanger["GUIPerspectiveChanger<br/>View navigation"]
    end
    
    GUIMainWindow --> GUIGlChildWindow
    GUIGlChildWindow --> GUISUMOAbstractView
    GUISUMOAbstractView --> GUIViewTraffic
    GUISUMOAbstractView --> GNEViewNet
    GUISUMOAbstractView --> GUIOSGView
    GUISUMOAbstractView --> GUIVisualizationSettings
    GUISUMOAbstractView --> GUIPerspectiveChanger
    GUIVisualizationSettings <--> GUIDialog_ViewSettings
```

Sources: [src/utils/gui/windows/GUISUMOAbstractView.h](), [src/netedit/GNEViewNet.h](), [src/osgview/GUIOSGView.h](), [src/utils/gui/settings/GUIVisualizationSettings.h]()

## Application Windows

SUMO provides two main application windows:

1. **SUMO-GUI Application Window** - For running and visualizing simulations
2. **netedit Application Window** - For creating and editing networks, traffic demand, and data

```mermaid
classDiagram
    class GUIMainWindow {
        +buildToolBars()
        +getGLVisual()
        +addChild()
        +create()
    }
    
    class GUIApplicationWindow {
        -MFXRecentNetworks myRecentNets
        -GUILoadThread* myLoadThread
        -GUIRunThread* myRunThread
        +loadNetwork()
        +runSimulation()
        +handleEvent_SimulationLoaded()
    }
    
    class GNEApplicationWindow {
        -ToolbarsGrip myToolbarsGrip
        -MenuBarFile myMenuBarFile
        -FileMenuCommands myFileMenuCommands
        -GNEViewParent* myViewParent
        +loadOptionOnStartup()
        +createNewNetwork()
        +loadNetwork()
    }
    
    GUIMainWindow <|-- GUIApplicationWindow
    GUIMainWindow <|-- GNEApplicationWindow
```

Sources: [src/gui/GUIApplicationWindow.h](), [src/netedit/GNEApplicationWindow.h](), [src/netedit/GNEApplicationWindowHelper.h]()

### netedit User Interface Components

netedit has a comprehensive set of UI elements organized into toolbars, menus, and frames:

```mermaid
graph TD
    subgraph "Toolbars"
        MenuBar["Menu Bar<br/>File, Edit, Processing"]
        SupermodesBar["Supermodes Bar<br/>Network, Demand, Data"]
        NavBar["Navigation Bar<br/>Zoom, Location"]
        EditModeBar["Edit Mode Bar<br/>Inspect, Delete, Select..."]
    end
    
    subgraph "View Components"
        GNEViewNet["GNEViewNet<br/>Main editing canvas"]
        ViewOptions["View Options<br/>Grid, Junction Shapes, etc."]
        ModeOptions["Mode Options<br/>Mode-specific controls"]
    end
    
    subgraph "Frames"
        InspectorFrame["Inspector Frame<br/>View/edit attributes"]
        SelectorFrame["Selector Frame<br/>Select by attributes"]
        ConnectorFrame["Connector Frame<br/>Create connections"]
        TLSFrame["TLS Editor Frame<br/>Edit traffic lights"]
    end
    
    MenuBar --> GNEViewNet
    SupermodesBar --> EditModeBar
    EditModeBar --> GNEViewNet
    NavBar --> GNEViewNet
    GNEViewNet --> InspectorFrame
    GNEViewNet --> SelectorFrame
    GNEViewNet --> ConnectorFrame
    GNEViewNet --> TLSFrame
    GNEViewNet --> ViewOptions
    GNEViewNet --> ModeOptions
```

Sources: [src/netedit/GNEApplicationWindowHelper.cpp](), [src/netedit/GNEViewNet.cpp](), [src/netedit/GNEViewNetHelper.cpp]()

## View Types

### Abstract View

The `GUISUMOAbstractView` provides the foundation for all view implementations, handling:

- OpenGL rendering setup
- Mouse and keyboard event handling
- Object selection and manipulation
- Viewport management

Key methods include:
- `paintGL()` - Main rendering method
- `onLeftBtnPress()`, `onRightBtnPress()` - Mouse interaction
- `onKeyPress()` - Keyboard shortcuts

Sources: [src/utils/gui/windows/GUISUMOAbstractView.cpp:100-358]()

### netedit View (GNEViewNet)

The network editor view extends the abstract view with specialized editing capabilities, organized into three "supermodes":

1. **Network Mode** - Edit junctions, edges, connections, traffic lights
2. **Demand Mode** - Create vehicles, routes, persons, and their plans
3. **Data Mode** - Edit data elements like edge data and TAZ data

Each mode has its own set of edit operations (inspect, delete, select, move, create, etc.).

```mermaid
graph TB
    subgraph "GNEViewNet Components"
        ViewObjectsSelector["ViewObjectsSelector<br/>Object selection"]
        EditModes["EditModes<br/>Mode management"]
        NetworkCheckableButtons["NetworkCheckableButtons<br/>Network options"]
        DemandCheckableButtons["DemandCheckableButtons<br/>Demand options"]
        DataCheckableButtons["DataCheckableButtons<br/>Data options"]
        ViewOptions["ViewOptions<br/>View settings"]
        IntervalBar["IntervalBar<br/>Data filtering"]
    end
    
    subgraph "UI Elements"
        PopupMenus["Popup Menus<br/>Context commands"]
        EditFrames["Edit Frames<br/>Specialized editors"]
        MoveOperations["MoveOperations<br/>Drag handling"]
        SelectingArea["SelectingArea<br/>Rectangle selection"]
    end
    
    GNEViewNet --> ViewObjectsSelector
    GNEViewNet --> EditModes
    GNEViewNet --> NetworkCheckableButtons
    GNEViewNet --> DemandCheckableButtons
    GNEViewNet --> DataCheckableButtons
    GNEViewNet --> ViewOptions
    GNEViewNet --> IntervalBar
    
    GNEViewNet --> PopupMenus
    GNEViewNet --> EditFrames
    GNEViewNet --> MoveOperations
    GNEViewNet --> SelectingArea
```

Sources: [src/netedit/GNEViewNet.cpp:261-307](), [src/netedit/GNEViewNetHelper.cpp]()

### 3D OSG View

When SUMO is compiled with OpenSceneGraph support, `GUIOSGView` provides a 3D visualization:

- 3D models of network elements
- Realistic lighting and shadows
- Specialized camera navigation
- Traffic light visualization with 3D models

Sources: [src/osgview/GUIOSGView.cpp](), [src/osgview/GUIOSGBuilder.cpp]()

## Visualization Settings

The visualization system uses a comprehensive settings framework to control how network elements are rendered:

```mermaid
classDiagram
    class GUIVisualizationSettings {
        +string name
        +bool showGrid
        +bool drawJunctionShape
        +bool drawLinkDecals
        +bool showLane2Lane
        +Color backgroundColor
        +Color selectionColor
        +GUIVisualizationTextSettings edgeNameSettings
        +GUIVisualizationSizeSettings junctionSizeSettings
        +GUIColorScheme laneColorScheme
        +apply()
    }
    
    class GUIColorScheme {
        +string name
        +vector~threshold_color_pair~ thresholds
        +getColor()
        +setColor()
    }
    
    class GUICompleteSchemeStorage {
        +vector~GUIVisualizationSettings~ settings
        +createSetting()
        +saveSettings()
        +loadSettings()
    }
    
    GUIVisualizationSettings o-- GUIColorScheme
    GUICompleteSchemeStorage o-- GUIVisualizationSettings
```

The settings control various aspects of visualization:

- Color schemes for different network elements
- Size settings (with exaggeration factors)
- Visibility options (what elements to show)
- Text display options (labels, IDs)

These settings can be customized through the View Settings dialog (`GUIDialog_ViewSettings`).

Sources: [src/utils/gui/settings/GUIVisualizationSettings.cpp](), [src/utils/gui/windows/GUIDialog_ViewSettings.cpp]()

## User Interaction and Controls

### Mouse Interaction

Views handle mouse interaction for various operations:

- **Left Click**: Select objects
- **Right Click**: Context menus
- **Left Drag**: Move objects or pan view
- **Right Drag**: Zoom
- **Middle Button/Wheel**: Additional zoom controls

Sources: [src/utils/gui/windows/GUISUMOAbstractView.cpp:800-950]()

### Keyboard Shortcuts

SUMO implements an extensive keyboard shortcut system managed by `GUIShortcutsSubSys`:

| Key Combination | Function |
|-----------------|----------|
| F1-F4 | View help, switch between supermodes |
| F5-F8 | Process network operations |
| F9 | Open view settings |
| Ctrl+Z/Y | Undo/Redo |
| Ctrl+S | Save network |
| Ctrl+O | Open network |
| Ctrl+N | New network |
| Alt+1-9 | Toggle view options |

Sources: [src/utils/gui/windows/GUIAppEnum.h:39-293](), [src/utils/gui/shortcuts/GUIShortcutsSubSys.cpp]()

## View Settings Dialog

The view settings dialog (`GUIDialog_ViewSettings`) allows users to customize visualization:

```mermaid
graph TD
    subgraph "View Settings Dialog"
        BackgroundSettings["Background Settings<br/>Color and visibility"]
        EdgeSettings["Edge Settings<br/>Color schemes, widths"]
        VehicleSettings["Vehicle Settings<br/>Shapes, colors, sizes"]
        JunctionSettings["Junction Settings<br/>Shapes and sizes"]
        AdditionalSettings["Additional Settings<br/>POIs, detectors"]
        ColorSchemes["Color Schemes<br/>Range-based coloring"]
    end
    
    subgraph "Color Schemes"
        UniformColor["Uniform Color<br/>Single color"]
        RangeColor["Range Based<br/>Value-to-color mapping"]
        MultiColor["Multi Color<br/>Type-based coloring"]
    end
    
    ViewSettings --> BackgroundSettings
    ViewSettings --> EdgeSettings
    ViewSettings --> VehicleSettings
    ViewSettings --> JunctionSettings
    ViewSettings --> AdditionalSettings
    
    EdgeSettings --> ColorSchemes
    VehicleSettings --> ColorSchemes
    ColorSchemes --> UniformColor
    ColorSchemes --> RangeColor
    ColorSchemes --> MultiColor
```

Sources: [src/utils/gui/windows/GUIDialog_ViewSettings.cpp:345-700]()

## Rendering Pipeline

The visualization system follows a structured rendering pipeline:

```mermaid
graph LR
    subgraph "Pre-rendering"
        Init["Initialize OpenGL"]
        ViewSetup["Setup viewport & projection"]
        ApplySettings["Apply visualization settings"]
    end
    
    subgraph "Main Rendering"
        RenderNetwork["Render network elements<br/>(lanes, junctions, connections)"]
        RenderAddl["Render additional elements<br/>(POIs, detectors)"]
        RenderVehicles["Render vehicles & persons"]
        RenderTLS["Render traffic lights"]
    end
    
    subgraph "Post-rendering"
        RenderLabels["Render labels & IDs"]
        RenderSelection["Render selection highlights"]
        RenderOverlays["Render front elements & dialogs"]
    end
    
    Init --> ViewSetup --> ApplySettings
    ApplySettings --> RenderNetwork --> RenderAddl --> RenderVehicles --> RenderTLS
    RenderTLS --> RenderLabels --> RenderSelection --> RenderOverlays
```

Sources: [src/utils/gui/windows/GUISUMOAbstractView.cpp:1200-1500]()

## Object Selection and Manipulation

The system implements advanced object selection and manipulation:

1. **Selection**: Objects can be selected by clicking, rectangle selection, or selection dialogs
2. **Inspection**: Attributes of selected objects can be viewed and edited
3. **Movement**: Selected objects can be moved via drag operations
4. **Multi-object editing**: Multiple selected objects can be edited simultaneously

The selection system uses the following components:
- `GUIGlobalSelection` - Manages global object selection
- `gViewObjectsHandler` - Identifies objects under cursor
- `GNEViewNetHelper::ViewObjectsSelector` - Specialized selector for netedit

Sources: [src/netedit/GNEViewNetHelper.cpp:369-630]()

## Visualization Schemes and Customization

Users can create, save, and load custom visualization schemes. These schemes store all visualization settings, including:

- Color schemes for different element types
- Size settings and exaggeration factors
- Visibility options
- Background colors

The scheme system provides a flexible way to switch between different visualization styles for different tasks.

Sources: [src/utils/gui/settings/GUICompleteSchemeStorage.cpp](), [src/utils/gui/settings/GUISettingsHandler.cpp]()

## Conclusion

SUMO's visualization system provides a powerful and flexible way to visualize transportation networks and simulations. The modular architecture allows specialized views for different tasks, and the comprehensive settings system enables fine-grained control of the visual appearance. The user interface components provide intuitive access to the various features and editing operations.

---

