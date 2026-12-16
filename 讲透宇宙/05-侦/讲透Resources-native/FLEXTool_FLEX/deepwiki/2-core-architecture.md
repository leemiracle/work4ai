<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Classes/Info.plist](Classes/Info.plist)
- [FLEX.xcodeproj/project.pbxproj](FLEX.xcodeproj/project.pbxproj)
- [FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata](FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme](FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme)
- [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme](FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme)

</details>



This document describes the core architecture of FLEX (Flipboard Explorer), focusing on the central components that enable the in-app debugging tool to function. It explains the primary classes, their relationships, and how they work together to provide the foundation upon which all other FLEX functionality is built. For details on specific subsystems like object exploration, see [Object Exploration](#3) or network monitoring, see [Network Monitoring](#4).

## Overview

FLEX's core architecture is built around a central manager that controls a custom window which hosts the debugging interface. This setup allows FLEX to overlay the debugging interface on top of your application without interfering with the app's normal operation.

```mermaid
graph TD
    subgraph "Core Components"
        FLEXManager["FLEXManager"] -->|"owns"| FLEXWindow["FLEXWindow"]
        FLEXWindow -->|"hosts"| FLEXExplorerVC["FLEXExplorerViewController"]
        FLEXExplorerVC -->|"contains"| FLEXExplorerToolbar["FLEXExplorerToolbar"]
    end
    
    FLEXManager -->|"delegates window events to"| FLEXExplorerVC
    FLEXExplorerVC -->|"notifies on finish"| FLEXManager
    
    subgraph "User Interface States"
        ExplorerModes["Explorer Modes"]
        SelectMode["Select Mode"]
        MoveMode["Move Mode"]
        DefaultMode["Default Mode"]
        
        ExplorerModes --- SelectMode
        ExplorerModes --- MoveMode
        ExplorerModes --- DefaultMode
    end
    
    FLEXExplorerVC --->|"switches between"| ExplorerModes
    
    subgraph "Integration Points"
        FLEXManager --->|"presents"| GlobalTools["Global Tools"]
        FLEXExplorerVC --->|"shows"| ObjectExplorer["Object Explorer"]
    end
```

Sources: 
- [Classes/Manager/FLEXManager.m:29-160]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:78-197]()

## Primary Components

### FLEXManager

`FLEXManager` serves as the primary entry point and controller for all FLEX functionality. Implemented as a singleton, it provides the public API for showing, hiding, and toggling the FLEX debugging interface.

Key responsibilities:
- Creating and managing the `FLEXWindow`
- Showing/hiding the explorer interface
- Handling window and explorer events
- Presenting debugging tools programmatically

```mermaid
classDiagram
    class FLEXManager {
        -FLEXWindow explorerWindow
        -FLEXExplorerViewController explorerVC
        -NSMutableArray userGlobalEntries
        -NSMutableDictionary customContentTypeViewers
        +sharedManager() FLEXManager
        +showExplorer()
        +hideExplorer()
        +toggleExplorer()
        +presentTool(future, completion)
        +presentObjectExplorer(object, completion)
    }
    
    class FLEXWindowEventDelegate {
        <<interface>>
        +shouldHandleTouchAtPoint(point) bool
        +canBecomeKeyWindow() bool
    }
    
    class FLEXExplorerViewControllerDelegate {
        <<interface>>
        +explorerViewControllerDidFinish(controller)
    }
    
    FLEXManager ..|> FLEXWindowEventDelegate
    FLEXManager ..|> FLEXExplorerViewControllerDelegate
```

Sources:
- [Classes/Manager/FLEXManager.h:13-57]()
- [Classes/Manager/FLEXManager.m:17-158]()

### FLEXWindow

`FLEXWindow` is a custom `UIWindow` subclass that hosts the FLEX debugging interface. It overlays the app's interface and delegates touch events to `FLEXExplorerViewController` to determine whether FLEX should handle them or pass them through to the underlying app.

Key responsibilities:
- Hosting the explorer view controller
- Delegating touch events
- Managing key window status

Sources:
- [Classes/Manager/FLEXManager.m:49-59]()

### FLEXExplorerViewController

`FLEXExplorerViewController` is the main controller for the FLEX debugging interface. It handles user interactions, manages the toolbar, and coordinates view selection and exploration.

Key responsibilities:
- Managing the explorer toolbar
- Handling different operation modes (select, move)
- Creating view overlays for selected views
- Providing tools for exploring selected views

```mermaid
stateDiagram-v2
    [*] --> Default
    
    Default --> Select: "Select button tapped"
    Select --> Default: "Close button tapped"
    Select --> Move: "Move button tapped (when view selected)"
    Move --> Select: "Select button tapped"
    Move --> Default: "Close button tapped"
    
    Default --> GlobalsMenu: "Globals button tapped"
    GlobalsMenu --> Default: "Dismiss presented view"
    
    state Select {
        [*] --> Browsing
        Browsing --> ViewSelected: "Tap on screen view"
        ViewSelected --> ObjectExplorer: "Tap on selected view details"
    }
```

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.h:15-61]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:25-29]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:285-316]()

## Explorer Interface Initialization

When FLEX is first activated, the following initialization process occurs:

1. The client code calls `[FLEXManager.sharedManager showExplorer]`
2. `FLEXManager` creates the `FLEXWindow` if it doesn't already exist
3. `FLEXWindow` creates and hosts the `FLEXExplorerViewController`
4. `FLEXExplorerViewController` sets up its toolbar and gesture recognizers
5. The explorer interface becomes visible and ready for interaction

```mermaid
sequenceDiagram
    participant App as "App Code"
    participant Manager as "FLEXManager"
    participant Window as "FLEXWindow"
    participant ExplorerVC as "FLEXExplorerViewController"
    participant Toolbar as "FLEXExplorerToolbar"
    
    App->>Manager: showExplorer()
    
    alt Window doesn't exist
        Manager->>Window: alloc/init
        Manager->>ExplorerVC: alloc/init
        Manager->>Window: rootViewController = explorerViewController
    end
    
    alt ExplorerVC not initialized
        ExplorerVC->>Toolbar: alloc/init
        ExplorerVC->>ExplorerVC: setupToolbarActions()
        ExplorerVC->>ExplorerVC: setupToolbarGestures()
    end
    
    Manager->>Window: hidden = NO
```

Sources:
- [Classes/Manager/FLEXManager.m:70-79]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:94-139]()

## Operation Modes

`FLEXExplorerViewController` operates in three distinct modes, each offering different functionality:

1. **Default Mode**: Basic mode showing just the toolbar
2. **Select Mode**: Allows selecting UI elements in the app by tapping
3. **Move Mode**: Allows repositioning UI elements (only available after selection)

Mode transitions are triggered by toolbar button taps and affect which gestures are active and how the interface behaves.

```mermaid
graph TD
    subgraph "FLEXExplorerViewController Modes"
        Default["Default Mode"]
        Select["Select Mode"]
        Move["Move Mode"]
    end
    
    Default -->|"Select button"| Select
    Select -->|"Select button"| Default
    Select -->|"Move button\n(when view selected)"| Move
    Move -->|"Select button"| Select
    Move -->|"Close button"| Default
    
    subgraph "Mode Features"
        Select --->|"enables"| ViewOutlines["View Outlines"]
        Select --->|"enables"| TapSelection["Tap to Select Views"]
        Move --->|"enables"| DragGesture["Drag to Move Views"]
        Move --->|"disables"| ViewOutlines
    end
```

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:285-316]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:423-456]()

## View Selection System

One of the core capabilities of FLEX is selecting and examining UI elements. The selection system works as follows:

1. The user taps on the screen in Select mode
2. `FLEXExplorerViewController` identifies all views at the tap point
3. It creates outline views to highlight each view in the hierarchy
4. The user can then select a specific view to examine
5. The selected view is highlighted with an overlay
6. The toolbar shows information about the selected view

```mermaid
flowchart TD
    TapGesture["Tap Gesture Recognizer"] -->|"triggers"| HandleSelectionTap
    HandleSelectionTap["handleSelectionTap:"] -->|"calls"| UpdateOutlineViews["updateOutlineViewsForSelectionPoint:"]
    UpdateOutlineViews -->|"calls"| ViewsAtPoint["viewsAtPoint:skipHiddenViews:"]
    ViewsAtPoint -->|"returns"| ViewArray["Array of Views at Point"]
    UpdateOutlineViews -->|"creates"| OutlineViews["Outline Views for Each View"]
    OutlineViews -->|"displayed in"| ExplorerView["Explorer View Hierarchy"]
    
    PanGesture["Pan Gesture on Selection"] -->|"triggers"| ChangeViewGesture["handleChangeViewAtPointGesture:"]
    ChangeViewGesture -->|"changes"| SelectedView["Selected View"]
    
    SelectedView -->|"updates"| ViewOverlay["Selected View Overlay"]
    SelectedView -->|"updates"| ToolbarDescription["Toolbar View Description"]
```

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:627-689]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:227-268]()

## Toolbar Interaction

The FLEX toolbar provides access to all debugging tools and controls the current operation mode. It can be dragged around the screen to avoid obscuring app content.

Key features:
- Mode control buttons (Select, Move)
- Access to global tools
- Information about the selected view
- Draggable position

```mermaid
graph TD
    subgraph "FLEXExplorerToolbar"
        DragHandle["Drag Handle"]
        SelectButton["Select Item"]
        HierarchyButton["Hierarchy Item"]
        RecentButton["Recent Item"]
        MoveButton["Move Item"]
        GlobalsButton["Globals Item"]
        CloseButton["Close Item"]
        ViewDescription["Selected View Description"]
    end
    
    DragHandle -->|"Pan gesture"| DragToolbar["Move Toolbar Position"]
    SelectButton -->|"Tap"| ToggleSelect["Toggle Select Mode"]
    HierarchyButton -->|"Tap"| ViewsModal["Show Views Hierarchy"]
    RecentButton -->|"Tap"| RecentTab["Show Recent Tab"]
    MoveButton -->|"Tap"| ToggleMove["Toggle Move Mode"]
    GlobalsButton -->|"Tap"| GlobalsModal["Show Globals Menu"]
    CloseButton -->|"Tap"| HideExplorer["Hide Explorer"]
    ViewDescription -->|"Tap"| ShowDetails["Show Object Details"]
    
    HierarchyButton -->|"Long press"| ShowVC["Show View Controllers"]
    GlobalsButton -->|"Long press"| ShowTabs["Show Tabs Manager"]
    SelectButton -->|"Long press"| WindowManager["Show Window Manager"]
```

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:406-474]()
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:477-518]()

## Tool Presentation System

FLEX provides a mechanism for presenting modal tools on top of the explorer interface. This is used for more detailed inspections and global tools.

```mermaid
flowchart TD
    User["User"] -->|"taps tool button"| ToolbarButton["Toolbar Button\n(e.g. Globals)"]
    ToolbarButton -->|"triggers"| MethodCall["Button method\n(e.g. globalsButtonTapped:)"]
    MethodCall -->|"calls"| ToggleMethod["toggleMenuTool"]
    ToggleMethod -->|"calls"| PresentTool["presentTool:completion:"]
    PresentTool -->|"presents"| VC["UINavigationController\nwith tool"]
    
    User -->|"selects object"| ViewDetails["View Details"]
    ViewDetails -->|"presents"| ObjectExplorer["Object Explorer"]
    ObjectExplorer -->|"explores"| Properties["Properties, Methods, etc."]
```

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:580-623]()
- [Classes/Manager/FLEXManager.m:105-122]()

## Integration with Other Subsystems

The Core Architecture provides integration points with other FLEX subsystems:

| Subsystem | Integration Point | Description |
|-----------|-------------------|-------------|
| Object Exploration | Selected view details | When a view is selected, tapping its details presents an object explorer |
| Network Monitoring | Globals menu | The network inspector is accessible from the globals menu |
| File Browser | Globals menu | The file browser is accessible from the globals menu |
| Runtime Inspection | Globals menu | Runtime tools like heap browser are accessible from the globals menu |
| Tab System | Recent button | Provides access to recently used tools |

Sources:
- [Classes/ExplorerInterface/FLEXExplorerViewController.m:440-451]()
- [Classes/Manager/FLEXManager.m:105-122]()

## Conclusion

The FLEX Core Architecture provides a solid foundation for the entire debugging toolkit. It manages the overlay window, handles user interaction, and coordinates between different subsystems. The architecture is designed to be minimally invasive to the host application while providing powerful debugging capabilities.

By understanding the Core Architecture, developers can effectively use FLEX's capabilities and extend it with custom functionality when needed.

---

