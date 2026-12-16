# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document provides an introduction to FLEX (Flipboard Explorer), its purpose as an in-app debugging and exploration toolkit for iOS development, key features, and high-level architecture. For detailed information about specific subsystems, see [Core Architecture](#2), [Object Exploration](#3), [Network Monitoring](#4), [Runtime Inspection](#5), and [Global State Explorers](#6).

## What is FLEX

FLEX is a comprehensive in-app debugging and exploration toolkit that runs entirely within iOS applications. Unlike traditional debugging tools that require external connections to Xcode or LLDB, FLEX provides a complete debugging interface that overlays directly on top of your running application.

The system presents a toolbar interface through `FLEXWindow` that floats above your application's UI, providing access to runtime inspection, object exploration, network monitoring, and file system browsing capabilities. FLEX leverages the Objective-C runtime extensively to provide deep introspection into application state without requiring source code modifications.

**Core Design Principles:**
- **Self-contained**: Runs entirely within the target application process
- **Runtime-driven**: Uses Objective-C runtime APIs for object introspection
- **Non-invasive**: Minimal impact on application performance when inactive
- **Comprehensive**: Covers UI inspection, networking, file system, databases, and heap analysis

Sources: [README.md:9-30]()

## Key Debugging Capabilities

FLEX provides several major categories of debugging functionality:

| Category | Capabilities | Primary Components |
|----------|-------------|-------------------|
| **Object Inspection** | View/modify properties and ivars, call methods dynamically | `FLEXObjectExplorer*`, `FLEXRuntimeUtility` |
| **Network Monitoring** | Intercept and record HTTP requests, view headers and responses | `FLEXNetworkObserver`, `FLEXNetworkRecorder` |
| **View Hierarchy** | Inspect UI elements, modify properties, 3D visualization | `FHSViewController`, hierarchy inspectors |
| **File System** | Browse sandbox, view/edit files, share content | `FLEXFileBrowserController` |
| **Database Access** | Browse SQLite and Realm databases, execute queries | `FLEXDatabaseManager` implementations |
| **Heap Analysis** | Scan for live objects, explore memory addresses | `FLEXHeapEnumerator`, `FLEXLiveObjectsController` |
| **System State** | View logs, explore loaded classes, access global objects | Various `FLEXGlobalsEntry` implementations |

Sources: [README.md:14-28]()

## System Architecture Overview

The following diagram shows the high-level architecture and relationships between FLEX's major components:

### FLEX System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        FLEXManager["FLEXManager<br/>sharedManager"]
        API["Public API<br/>showExplorer()"]
    end
    
    subgraph "Core UI Layer"
        FLEXWindow["FLEXWindow<br/>Overlay Window"]
        FLEXExplorerViewController["FLEXExplorerViewController<br/>Main Interface"]
        FLEXNavigationController["FLEXNavigationController<br/>Custom Navigation"]
    end
    
    subgraph "Feature Systems"
        NetworkSystem["Network Monitoring<br/>FLEXNetworkObserver<br/>FLEXNetworkRecorder"]
        ObjectSystem["Object Exploration<br/>FLEXObjectExplorerFactory<br/>FLEXObjectExplorer"]
        GlobalsSystem["Global State Explorers<br/>FLEXGlobalsViewController<br/>FLEXFileBrowserController"]
        ViewSystem["View Hierarchy<br/>FHSViewController<br/>Inspector Components"]
    end
    
    subgraph "Runtime Foundation"
        FLEXRuntimeUtility["FLEXRuntimeUtility<br/>Safe Runtime APIs"]
        FLEXUtility["FLEXUtility<br/>Core Utilities"]
        FLEXMirror["FLEXMirror<br/>Reflection Engine"]
    end
    
    API --> FLEXManager
    FLEXManager --> FLEXWindow
    FLEXManager --> FLEXExplorerViewController
    FLEXExplorerViewController --> FLEXNavigationController
    
    FLEXExplorerViewController --> NetworkSystem
    FLEXExplorerViewController --> ObjectSystem
    FLEXExplorerViewController --> GlobalsSystem
    FLEXExplorerViewController --> ViewSystem
    
    NetworkSystem --> FLEXRuntimeUtility
    ObjectSystem --> FLEXRuntimeUtility
    GlobalsSystem --> FLEXRuntimeUtility
    ViewSystem --> FLEXRuntimeUtility
    
    NetworkSystem --> FLEXUtility
    ObjectSystem --> FLEXUtility
    GlobalsSystem --> FLEXUtility
    
    ObjectSystem --> FLEXMirror
    FLEXRuntimeUtility --> FLEXMirror
```

Sources: Architecture diagrams provided, [README.md:39-66]()

## Core Management and Coordination

The `FLEXManager` class serves as the central coordinator and primary entry point for the entire FLEX system. It manages the lifecycle of FLEX's interface and provides the public API for integration.

### FLEXManager Integration Points

```mermaid
graph LR
    subgraph "Application Integration"
        AppCode["Application Code<br/>Debug Builds"]
        GestureRecognizer["UITapGestureRecognizer<br/>handleSixFingerQuadrupleTap"]
        KeyboardShortcuts["Keyboard Shortcuts<br/>registerSimulatorShortcutWithKey"]
    end
    
    subgraph "FLEXManager APIs"
        SharedManager["FLEXManager.sharedManager"]
        ShowExplorer["showExplorer()"]
        HideExplorer["hideExplorer()"]
        RegisterShortcut["registerSimulatorShortcutWithKey:modifiers:action:description"]
    end
    
    subgraph "System Activation"
        WindowCreation["FLEXWindow Creation"]
        ToolbarDisplay["FLEX Toolbar Display"]
        FeatureActivation["Feature System Initialization"]
    end
    
    AppCode --> GestureRecognizer
    AppCode --> KeyboardShortcuts
    GestureRecognizer --> ShowExplorer
    KeyboardShortcuts --> RegisterShortcut
    
    ShowExplorer --> SharedManager
    RegisterShortcut --> SharedManager
    HideExplorer --> SharedManager
    
    SharedManager --> WindowCreation
    WindowCreation --> ToolbarDisplay
    ToolbarDisplay --> FeatureActivation
```

**Key Integration Patterns:**
- **Conditional Compilation**: FLEX integration typically wrapped in `#if DEBUG` blocks
- **Gesture Activation**: Custom gesture recognizers trigger FLEX presentation
- **Keyboard Shortcuts**: Simulator-specific shortcuts for rapid access
- **Programmatic Control**: Direct API calls for show/hide functionality

Sources: [README.md:35-67]()

## Runtime Introspection Foundation

FLEX's core functionality is built on extensive use of the Objective-C runtime. The system provides safe wrappers around dangerous runtime operations and implements sophisticated object introspection capabilities.

### Runtime Introspection Flow

```mermaid
graph TD
    subgraph "Safe Runtime Layer"
        FLEXRuntimeUtility_safe["FLEXRuntimeUtility<br/>Safe Runtime Operations"]
        FLEXMirror_reflect["FLEXMirror<br/>Reflection Engine"]
        FLEXUtility_core["FLEXUtility<br/>Core Utilities"]
    end
    
    subgraph "Object Metadata"
        FLEXProperty["FLEXProperty<br/>Property Metadata"]
        FLEXMethod["FLEXMethod<br/>Method Metadata"]
        FLEXIvar["FLEXIvar<br/>Instance Variable Metadata"]
        FLEXProtocol["FLEXProtocol<br/>Protocol Metadata"]
    end
    
    subgraph "Runtime APIs"
        ObjcRuntime["Objective-C Runtime<br/>class_*, objc_*, method_*"]
        HeapEnumeration["Heap Enumeration<br/>malloc_zone_*"]
        MethodSwizzling["Method Swizzling<br/>Network Interception"]
    end
    
    subgraph "Application Objects"
        LiveObjects["Live Application Objects"]
        ClassHierarchy["Class Hierarchy"]
        InstanceData["Instance Data"]
    end
    
    FLEXRuntimeUtility_safe --> ObjcRuntime
    FLEXMirror_reflect --> ObjcRuntime
    FLEXUtility_core --> ObjcRuntime
    
    ObjcRuntime --> FLEXProperty
    ObjcRuntime --> FLEXMethod
    ObjcRuntime --> FLEXIvar
    ObjcRuntime --> FLEXProtocol
    
    HeapEnumeration --> LiveObjects
    MethodSwizzling --> LiveObjects
    
    LiveObjects --> ClassHierarchy
    LiveObjects --> InstanceData
```

**Runtime Safety Features:**
- **Exception Handling**: Catches runtime exceptions from malformed operations
- **Pointer Validation**: Verifies object pointers before dereferencing
- **Safe Method Invocation**: Protects against dangerous method calls
- **Memory Access Validation**: Checks heap addresses before exploration

Sources: Architecture diagrams provided, [README.md:237-238]()

## Distribution and Integration

FLEX supports multiple integration methods to accommodate different development workflows and build systems:

| Integration Method | Configuration | Exclusion Strategy |
|-------------------|---------------|-------------------|
| **CocoaPods** | `pod 'FLEX', :configurations => ['Debug']` | Automatic exclusion from Release builds |
| **Carthage** | `github "flipboard/FLEX"` | Conditional framework embedding via build scripts |
| **Swift Package Manager** | `.package(url: "https://github.com/FLEXTool/FLEX.git")` | Build Settings exclusion: `FLEX*` |
| **Manual Integration** | Drag `Classes/` folder to project | Build Settings exclusion: `FLEX*` |

**Build Configuration Requirements:**
- **Minimum iOS Version**: iOS 9.0 or higher
- **Debug-Only Integration**: Must be excluded from Release/App Store builds
- **Warning Suppressions**: Requires specific compiler flags for clean builds

Sources: [README.md:135-233]()

---

# Page: Core Architecture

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

# Page: FLEXManager

# FLEXManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Network/PonyDebugger/FLEXNetworkObserver.h](Classes/Network/PonyDebugger/FLEXNetworkObserver.h)

</details>



FLEXManager is the central entry point and controller for the FLEX debugging tool. It serves as the primary API for integrating FLEX into your application and manages the lifecycle of the debugging interface.

## Purpose and Scope

FLEXManager provides a centralized way to:
- Show, hide, and toggle the FLEX explorer interface
- Present various debugging tools (object inspection, network monitoring, etc.)
- Manage the window that contains the debugging UI
- Control the lifecycle of all FLEX components

For details about the explorer interface itself, see [Explorer View Controller](#2.2).
For information about navigation and window management, see [Navigation and Window Management](#2.3).

## Architecture

### Class Relationships

The following diagram shows how FLEXManager relates to other key components in the FLEX system:

```mermaid
graph TD
    AppCode["App Code"] --> |"Uses"|FLM["FLEXManager.sharedManager"]
    
    FLM --> |"creates & owns"|Window["explorerWindow:FLEXWindow"]
    FLM --> |"creates & owns"|ExplorerVC["explorerViewController:FLEXExplorerViewController"]
    
    Window --> |"rootViewController ="|ExplorerVC
    FLM --> |"delegate ="|ExplorerVC
    Window --> |"eventDelegate ="|FLM
    
    ExplorerVC --> |"owns"|Toolbar["explorerToolbar:FLEXExplorerToolbar"]
    FLM --> |"exposes"|Toolbar
```

Sources: [Classes/Manager/FLEXManager.m:17-26](), [Classes/Manager/FLEXManager.m:49-68]()

### Method Flow

The following diagram shows how the key methods in FLEXManager interact:

```mermaid
graph TD
    SM["sharedManager"] --> |"returns singleton"|FM["FLEXManager instance"]
    
    SE["showExplorer"] --> |"calls"|EW["explorerWindow (lazy init)"]
    SE --> |"sets"|VIS["window.hidden = NO"]
    
    PT["presentTool:completion:"] --> |"calls"|SE
    PT --> |"calls"|EVCP["explorerViewController.presentTool:completion:"]
    
    HE["hideExplorer"] --> |"calls"|HID["explorerWindow.hidden = YES"]
    
    TE["toggleExplorer"] --> |"checks"|ISH["explorerWindow.isHidden"]
    ISH --> |"if YES"|SE
    ISH --> |"if NO"|HE
```

Sources: [Classes/Manager/FLEXManager.m:70-122]()

### Initialization and Lifecycle Flow

This sequence diagram shows how FLEXManager initializes components and handles the debugging lifecycle:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant FM as "FLEXManager"
    participant Window as "FLEXWindow"
    participant VC as "FLEXExplorerViewController"
    
    App->>FM: [FLEXManager sharedManager]
    FM->>FM: Initialize singleton
    
    App->>FM: showExplorer
    FM->>Window: Create if needed
    FM->>VC: Create if needed
    FM->>Window: Set rootViewController
    FM->>Window: Make visible
    
    App->>FM: presentTool:completion:
    FM->>FM: showExplorer
    FM->>VC: presentTool:completion:
    
    App->>FM: hideExplorer
    FM->>Window: Hide window
```

Sources: [Classes/Manager/FLEXManager.m:31-38](), [Classes/Manager/FLEXManager.m:70-108]()

## API Reference

### Singleton Access

FLEXManager is implemented as a singleton, accessed through the `sharedManager` class method:

```objc
FLEXManager *manager = [FLEXManager sharedManager];
```

Sources: [Classes/Manager/FLEXManager.h:15](), [Classes/Manager/FLEXManager.m:31-38]()

### Explorer Visibility Control

```objc
// Show the explorer
[FLEXManager.sharedManager showExplorer];

// Hide the explorer
[FLEXManager.sharedManager hideExplorer];

// Toggle the explorer visibility
[FLEXManager.sharedManager toggleExplorer];

// iOS 13+ multi-scene support
[FLEXManager.sharedManager showExplorerFromScene:myWindowScene];
```

Sources: [Classes/Manager/FLEXManager.h:20-44](), [Classes/Manager/FLEXManager.m:70-129]()

### Tool Presentation

```objc
// Dismiss any presented tools
[FLEXManager.sharedManager dismissAnyPresentedTools:^{
    // Completion handler
}];

// Present a custom tool
[FLEXManager.sharedManager presentTool:^UINavigationController *{
    return myNavigationController;
} completion:^{
    // Completion handler
}];

// Present an embedded tool
[FLEXManager.sharedManager presentEmbeddedTool:myViewController
                                    completion:^(UINavigationController *nav){
    // Completion handler with the navigation controller
}];

// Present the object explorer for any object
[FLEXManager.sharedManager presentObjectExplorer:myObject 
                                      completion:^(UINavigationController *nav){
    // Completion handler with the navigation controller
}];
```

Sources: [Classes/Manager/FLEXManager.h:25-40](), [Classes/Manager/FLEXManager.m:97-122]()

### Other Settings

```objc
// Set the default SQLite database password
FLEXManager.sharedManager.defaultSqliteDatabasePassword = @"mypassword";
```

Sources: [Classes/Manager/FLEXManager.h:50]()

## Implementation Details

### Lazy Initialization

FLEXManager uses lazy initialization for its key components to minimize the impact on application performance:

```objc
- (FLEXWindow *)explorerWindow {
    NSAssert(NSThread.isMainThread, @"You must use %@ from the main thread only.", NSStringFromClass([self class]));
    
    if (!_explorerWindow) {
        _explorerWindow = [[FLEXWindow alloc] initWithFrame:FLEXUtility.appKeyWindow.bounds];
        _explorerWindow.eventDelegate = self;
        _explorerWindow.rootViewController = self.explorerViewController;
    }
    
    return _explorerWindow;
}

- (FLEXExplorerViewController *)explorerViewController {
    if (!_explorerViewController) {
        _explorerViewController = [FLEXExplorerViewController new];
        _explorerViewController.delegate = self;
    }

    return _explorerViewController;
}
```

Sources: [Classes/Manager/FLEXManager.m:49-68]()

### Delegate Protocols

FLEXManager implements two key delegate protocols:

| Protocol | Purpose | Key Methods |
|----------|---------|-------------|
| `FLEXWindowEventDelegate` | Controls how touch events in the FLEXWindow are handled | `shouldHandleTouchAtPoint:`, `canBecomeKeyWindow` |
| `FLEXExplorerViewControllerDelegate` | Responds when the explorer should be closed | `explorerViewControllerDidFinish:` |

Sources: [Classes/Manager/FLEXManager.m:17](), [Classes/Manager/FLEXManager.m:140-158]()

The implementation of these delegate methods allows FLEXManager to:
1. Determine whether touches should be handled by FLEX or passed through to the application
2. Control when the window can become key
3. Close the explorer when necessary

```objc
- (BOOL)shouldHandleTouchAtPoint:(CGPoint)pointInWindow {
    // Ask the explorer view controller
    return [self.explorerViewController shouldReceiveTouchAtWindowPoint:pointInWindow];
}

- (BOOL)canBecomeKeyWindow {
    // Only when the explorer view controller wants it
    return self.explorerViewController.wantsWindowToBecomeKey;
}

- (void)explorerViewControllerDidFinish:(FLEXExplorerViewController *)explorerViewController {
    [self hideExplorer];
}
```

Sources: [Classes/Manager/FLEXManager.m:142-158]()

### iOS 13+ Multi-Scene Support

For iOS 13+, FLEXManager supports multi-scene applications with special handling:

```objc
- (void)showExplorer {
    UIWindow *flex = self.explorerWindow;
    flex.hidden = NO;
    if (@available(iOS 13.0, *)) {
        // Only look for a new scene if we don't have one
        if (!flex.windowScene) {
            flex.windowScene = FLEXUtility.appKeyWindow.windowScene;
        }
    }
}

- (void)showExplorerFromScene:(UIWindowScene *)scene {
    if (@available(iOS 13.0, *)) {
        self.explorerWindow.windowScene = scene;
    }
    self.explorerWindow.hidden = NO;
}
```

Sources: [Classes/Manager/FLEXManager.m:70-79](), [Classes/Manager/FLEXManager.m:124-129]()

## Usage Examples

### Basic Integration

```objc
// In your AppDelegate:
#ifdef DEBUG
    [[FLEXManager sharedManager] showExplorer];
#endif
```

### Keyboard Shortcut Integration

```objc
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)options {
    // Setup code...
    
    // Add a gesture to show/hide FLEX
    UITapGestureRecognizer *gesture = [[UITapGestureRecognizer alloc] 
        initWithTarget:self action:@selector(toggleFLEX)];
    gesture.numberOfTouchesRequired = 2;
    gesture.numberOfTapsRequired = 2;
    [self.window addGestureRecognizer:gesture];
    
    return YES;
}

- (void)toggleFLEX {
    [FLEXManager.sharedManager toggleExplorer];
}
```

### Direct Tool Access

```objc
// Inspect a specific object
[[FLEXManager sharedManager] presentObjectExplorer:myViewController completion:nil];

// Show the file browser directly
[[FLEXManager sharedManager] presentEmbeddedTool:[FLEXFileBrowserController new]
                                      completion:nil];
```

## Important Notes

1. FLEXManager must be used from the main thread only, as indicated by the assertion in `explorerWindow`.
2. For iOS 13+, it automatically handles multi-scene applications, but you can specify a scene if needed.
3. The explorer interface is designed to minimize impact on your application when not in use.
4. FLEXManager acts as a coordinator between your application and the FLEX debugging components.

---

# Page: Explorer View Controller

# Explorer View Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Core/Views/FLEXTableView.h](Classes/Core/Views/FLEXTableView.h)
- [Classes/ExplorerInterface/FLEXExplorerViewController.h](Classes/ExplorerInterface/FLEXExplorerViewController.h)
- [Classes/ExplorerInterface/FLEXExplorerViewController.m](Classes/ExplorerInterface/FLEXExplorerViewController.m)
- [Classes/Manager/FLEXManager.h](Classes/Manager/FLEXManager.h)
- [Classes/Manager/FLEXManager.m](Classes/Manager/FLEXManager.m)

</details>



The Explorer View Controller is the primary UI controller that manages the FLEX debugging interface. It coordinates the toolbar, handles user interactions for view selection and manipulation, and manages the presentation of various debugging tools. This controller serves as the central hub that orchestrates all user-facing FLEX functionality.

For information about the overall FLEX architecture, see [Core Architecture](#2). For details about window management and navigation, see [Navigation and Window Management](#2.3).

## Architecture Overview

The `FLEXExplorerViewController` is the main controller that manages the FLEX overlay interface. It operates in different modes to handle various debugging tasks and coordinates with multiple subsystems.

```mermaid
graph TB
    FEV["FLEXExplorerViewController<br/>Main Controller"]
    
    subgraph "Core Components"
        FET["FLEXExplorerToolbar<br/>UI Toolbar"]
        FM["FLEXManager<br/>Lifecycle Manager"]
    end
    
    subgraph "Exploration Modes"
        DEFAULT["FLEXExplorerModeDefault<br/>Idle State"]
        SELECT["FLEXExplorerModeSelect<br/>View Selection"]
        MOVE["FLEXExplorerModeMove<br/>View Positioning"]
    end
    
    subgraph "Tool Integration"
        FHV["FLEXHierarchyViewController<br/>View Hierarchy"]
        FGV["FLEXGlobalsViewController<br/>Global State"]
        FOEVC["FLEXObjectExplorerViewController<br/>Object Inspector"]
        FMITM["FLEXNetworkMITMViewController<br/>Network Monitor"]
    end
    
    subgraph "Gesture System"
        SELECT_TAP["Selection Tap Gesture"]
        MOVE_PAN["Move Pan Gesture"]
        TOOLBAR_PAN["Toolbar Drag Gesture"]
        DETAIL_TAP["Details Tap Gesture"]
    end
    
    FM --> FEV
    FEV --> FET
    FEV --> DEFAULT
    FEV --> SELECT
    FEV --> MOVE
    
    FEV --> FHV
    FEV --> FGV
    FEV --> FOEVC
    FEV --> FMITM
    
    FEV --> SELECT_TAP
    FEV --> MOVE_PAN
    FEV --> TOOLBAR_PAN
    FEV --> DETAIL_TAP
    
    SELECT_TAP --> SELECT
    MOVE_PAN --> MOVE
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:25-29](), [Classes/ExplorerInterface/FLEXExplorerViewController.h:14-21](), [Classes/Manager/FLEXManager.m:61-68]()

## Exploration Modes

The Explorer View Controller operates in three distinct modes, each providing different interaction capabilities with the target application's UI.

```mermaid
stateDiagram-v2
    [*] --> FLEXExplorerModeDefault
    
    FLEXExplorerModeDefault --> FLEXExplorerModeSelect : selectButtonTapped
    FLEXExplorerModeSelect --> FLEXExplorerModeDefault : selectButtonTapped
    FLEXExplorerModeSelect --> FLEXExplorerModeMove : moveButtonTapped
    FLEXExplorerModeMove --> FLEXExplorerModeSelect : moveButtonTapped
    FLEXExplorerModeMove --> FLEXExplorerModeDefault : closeButtonTapped
    FLEXExplorerModeSelect --> FLEXExplorerModeDefault : closeButtonTapped
    
    FLEXExplorerModeDefault : Toolbar visible
    FLEXExplorerModeDefault : No interaction overlay
    FLEXExplorerModeDefault : Touch events pass through
    
    FLEXExplorerModeSelect : View selection active
    FLEXExplorerModeSelect : Outline views visible
    FLEXExplorerModeSelect : Tap to select views
    
    FLEXExplorerModeMove : Selected view draggable
    FLEXExplorerModeMove : Outline views hidden
    FLEXExplorerModeMove : Pan gesture active
```

### Mode Transitions and Behaviors

| Mode | Purpose | User Interaction | Visual Feedback |
|------|---------|-----------------|-----------------|
| `FLEXExplorerModeDefault` | Idle state | Toolbar only | No overlays |
| `FLEXExplorerModeSelect` | View selection | Tap to select views | Colored outlines and overlay |
| `FLEXExplorerModeMove` | View manipulation | Drag to move selected view | Selected view overlay only |

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:25-29](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:286-316]()

## Toolbar Management

The Explorer View Controller manages a draggable toolbar that provides access to all FLEX debugging tools. The toolbar positioning is preserved across sessions and adapts to safe area constraints.

```mermaid
graph TB
    subgraph "Toolbar Components"
        FET["FLEXExplorerToolbar"]
        SELECT_BTN["selectItem<br/>Toggle Selection Mode"]
        HIERARCHY_BTN["hierarchyItem<br/>View Hierarchy Browser"]
        RECENT_BTN["recentItem<br/>Last Active Tab"]
        MOVE_BTN["moveItem<br/>Toggle Move Mode"]
        GLOBALS_BTN["globalsItem<br/>Global State Browser"]
        CLOSE_BTN["closeItem<br/>Hide FLEX"]
    end
    
    subgraph "Toolbar Gestures"
        DRAG_PAN["Drag Pan Gesture<br/>Toolbar Positioning"]
        HINT_TAP["Hint Tap Gesture<br/>Bounce Animation"]
        LONG_PRESS["Long Press Gestures<br/>Additional Actions"]
    end
    
    subgraph "State Management"
        POSITION["Position Persistence<br/>NSUserDefaults"]
        SAFE_AREA["Safe Area Handling<br/>iOS 11+ Support"]
        KEYBOARD["Keyboard Avoidance<br/>Auto-repositioning"]
    end
    
    FET --> SELECT_BTN
    FET --> HIERARCHY_BTN
    FET --> RECENT_BTN
    FET --> MOVE_BTN
    FET --> GLOBALS_BTN
    FET --> CLOSE_BTN
    
    FET --> DRAG_PAN
    FET --> HINT_TAP
    FET --> LONG_PRESS
    
    DRAG_PAN --> POSITION
    FET --> SAFE_AREA
    FET --> KEYBOARD
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:98-115](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:407-421](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:479-518]()

## Touch Handling and View Selection

The Explorer View Controller implements sophisticated touch handling to enable view selection and manipulation while coexisting with the target application's touch events.

### Touch Event Processing

```mermaid
flowchart TD
    TOUCH_START["Touch Event<br/>shouldReceiveTouchAtWindowPoint"]
    
    MODAL_CHECK["Has Presented<br/>Modal?"]
    MODE_CHECK["Current Mode<br/>Check"]
    TOOLBAR_CHECK["Touch on<br/>Toolbar?"]
    
    MODAL_HIT["Modal Hit Test"]
    SELECT_MODE["Select Mode<br/>Always Accept"]
    MOVE_MODE["Move Mode<br/>Always Accept"]
    TOOLBAR_HIT["Toolbar Hit<br/>Always Accept"]
    
    REJECT["Reject Touch<br/>Pass Through"]
    ACCEPT["Accept Touch<br/>Handle in FLEX"]
    
    TOUCH_START --> MODAL_CHECK
    MODAL_CHECK -->|Yes| MODAL_HIT
    MODAL_CHECK -->|No| MODE_CHECK
    
    MODE_CHECK --> SELECT_MODE
    MODE_CHECK --> MOVE_MODE
    MODE_CHECK -->|Default| TOOLBAR_CHECK
    
    TOOLBAR_CHECK -->|Yes| TOOLBAR_HIT
    TOOLBAR_CHECK -->|No| REJECT
    
    MODAL_HIT -->|Hit| ACCEPT
    MODAL_HIT -->|Miss| MODE_CHECK
    SELECT_MODE --> ACCEPT
    MOVE_MODE --> ACCEPT
    TOOLBAR_HIT --> ACCEPT
    
    REJECT --> TOUCH_START
    ACCEPT --> TOUCH_START
```

### View Selection Process

The view selection system builds a hierarchy of views at the touch point and allows users to navigate through them:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `viewsAtTapPoint` | All views at selection point | [Classes/ExplorerInterface/FLEXExplorerViewController.m:696]() |
| `outlineViewsForVisibleViews` | Visual feedback overlays | [Classes/ExplorerInterface/FLEXExplorerViewController.m:701-708]() |
| `selectedView` | Currently selected view | [Classes/ExplorerInterface/FLEXExplorerViewController.m:227-268]() |
| `selectedViewOverlay` | Selection highlight | [Classes/ExplorerInterface/FLEXExplorerViewController.m:246-263]() |

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:854-883](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:629-639](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:692-715]()

## Modal Presentation System

The Explorer View Controller provides a sophisticated system for presenting debugging tools as modal interfaces while maintaining proper window management and menu controller state.

```mermaid
graph TB
    subgraph "Presentation Methods"
        TOGGLE["toggleToolWithViewControllerProvider<br/>Toggle Tool Presentation"]
        PRESENT["presentTool<br/>Always Present Tool"]
        EMBED["presentEmbeddedTool<br/>Wrap in Navigation"]
    end
    
    subgraph "Tool Categories"
        HIERARCHY["View Hierarchy<br/>FLEXHierarchyViewController"]
        OBJECT["Object Explorer<br/>FLEXObjectExplorerViewController"]
        GLOBALS["Global State<br/>FLEXGlobalsViewController"]
        NETWORK["Network Monitor<br/>FLEXNetworkMITMViewController"]
        TABS["Tab Manager<br/>FLEXTabsViewController"]
        WINDOWS["Window Manager<br/>FLEXWindowManagerController"]
    end
    
    subgraph "State Management"
        WINDOW_KEY["Window Key Management<br/>makeKeyWindow"]
        STATUS_BAR["Status Bar Handling<br/>Window Level Adjustment"]
        MENU_BACKUP["Menu Controller Backup<br/>App Menu Items"]
        BUTTON_STATE["Button State Updates<br/>Toolbar Refresh"]
    end
    
    TOGGLE --> HIERARCHY
    PRESENT --> OBJECT
    EMBED --> GLOBALS
    
    HIERARCHY --> WINDOW_KEY
    OBJECT --> STATUS_BAR
    GLOBALS --> MENU_BACKUP
    NETWORK --> BUTTON_STATE
    
    TABS --> WINDOW_KEY
    WINDOWS --> STATUS_BAR
```

### Tool Integration Points

The Explorer View Controller integrates with various FLEX debugging tools through specific presentation patterns:

| Integration Point | Trigger | Target Controller | Navigation Wrapper |
|------------------|---------|------------------|-------------------|
| `hierarchyButtonTapped` | Toolbar button | `FLEXHierarchyViewController` | `FLEXNavigationController` |
| `globalsButtonTapped` | Toolbar button | `FLEXGlobalsViewController` | `FLEXNavigationController` |
| `handleToolbarDetailsTapGesture` | Toolbar tap | `FLEXObjectExplorerViewController` | `FLEXNavigationController` |
| `recentButtonTapped` | Toolbar button | Active tab from `FLEXTabList` | Direct presentation |

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:912-947](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:580-587](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:427-456]()

## View Observation and KVO

The Explorer View Controller maintains a sophisticated observation system to track changes in selected views and update the interface accordingly.

```mermaid
graph TB
    subgraph "Observed Views"
        SELECTED["selectedView<br/>Primary Selection"]
        TAP_POINT["viewsAtTapPoint<br/>Views at Selection Point"]
        OBSERVED_SET["observedViews<br/>NSMutableSet of tracked views"]
    end
    
    subgraph "KVO System"
        BEGIN_OBS["beginObservingView<br/>Start KVO"]
        STOP_OBS["stopObservingView<br/>Stop KVO"]
        KEY_PATHS["viewKeyPathsToTrack<br/>frame property"]
        OBSERVE_CALLBACK["observeValueForKeyPath<br/>Handle changes"]
    end
    
    subgraph "UI Updates"
        UPDATE_OVERLAY["updateOverlayAndDescriptionForObjectIfNeeded<br/>Refresh visual feedback"]
        FRAME_CALC["frameInLocalCoordinatesForView<br/>Coordinate conversion"]
        DESC_UPDATE["selectedViewDescription<br/>Toolbar text update"]
    end
    
    SELECTED --> BEGIN_OBS
    TAP_POINT --> BEGIN_OBS
    BEGIN_OBS --> OBSERVED_SET
    BEGIN_OBS --> KEY_PATHS
    
    KEY_PATHS --> OBSERVE_CALLBACK
    OBSERVE_CALLBACK --> UPDATE_OVERLAY
    UPDATE_OVERLAY --> FRAME_CALC
    UPDATE_OVERLAY --> DESC_UPDATE
    
    STOP_OBS --> OBSERVED_SET
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:321-344](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:356-380](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:346-354]()

## Rotation and Orientation Handling

The Explorer View Controller implements custom rotation handling to maintain compatibility with the target application's orientation preferences while ensuring FLEX remains functional across all orientations.

### Orientation Delegation System

The controller queries the target application's root view controller to determine supported orientations, avoiding recursive calls when FLEX inspects itself:

```mermaid
graph TB
    ROTATION_CHECK["viewControllerForRotationAndOrientation<br/>Find Target Controller"]
    
    APP_ROOT["FLEXUtility.appKeyWindow.rootViewController<br/>Target App Root"]
    
    SELECTOR_CHECK["Check for<br/>_viewControllerForSupportedInterfaceOrientations"]
    
    CLASS_CHECK["Check Class Name<br/>Avoid FLEX Recursion"]
    
    ORIENTATION_QUERY["Query supportedInterfaceOrientations<br/>From Target Controller"]
    
    FALLBACK["Fallback to<br/>Info.plist Orientations"]
    
    ROTATION_CHECK --> APP_ROOT
    APP_ROOT --> SELECTOR_CHECK
    SELECTOR_CHECK --> CLASS_CHECK
    CLASS_CHECK -->|Not FLEX| ORIENTATION_QUERY
    CLASS_CHECK -->|Is FLEX| FALLBACK
    ORIENTATION_QUERY --> FALLBACK
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:151-197](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:199-222]()

---

# Page: Navigation and Window Management

# Navigation and Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Core/Controllers/FLEXNavigationController.h](Classes/Core/Controllers/FLEXNavigationController.h)
- [Classes/Core/Controllers/FLEXNavigationController.m](Classes/Core/Controllers/FLEXNavigationController.m)
- [Classes/ExplorerInterface/FLEXWindowManagerController.m](Classes/ExplorerInterface/FLEXWindowManagerController.m)
- [Classes/ViewHierarchy/FLEXHierarchyViewController.h](Classes/ViewHierarchy/FLEXHierarchyViewController.h)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.h](Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.h)

</details>



This page explains how FLEX manages its window, navigation between tools, and multi-window interaction. FLEX's window management system enables it to integrate with host applications while maintaining its own UI hierarchy and navigation stack.

For information about the Explorer ViewController's behavior and user interactions, see [Explorer View Controller](#2.2).

## Window System Overview

FLEX presents its interface through a custom window (`FLEXWindow`) that overlays the host application, allowing it to display debugging tools without interfering with the app's normal operation.

```mermaid
flowchart TD
    subgraph "Window Management"
        FLEXManager["FLEXManager (Singleton)"]
        FLEXWindow["FLEXWindow"]
        ExplorerVC["FLEXExplorerViewController"]
        
        FLEXManager -->|"creates and owns"| FLEXWindow
        FLEXWindow -->|"rootViewController"| ExplorerVC
    end
    
    subgraph "Host Application"
        AppKeyWindow["Application Key Window"]
        AppWindows["Other App Windows"]
    end
    
    FLEXWindow -->|"overlays"| AppKeyWindow
    FLEXWindow -->|"overlays"| AppWindows
    
    User -->|"activates"| FLEXManager
```

Sources: [Classes/Manager/FLEXManager.m:49-68](), [Classes/Manager/FLEXManager.m:70-95]()

The window management lifecycle is handled primarily by the `FLEXManager` singleton, which maintains a reference to the `FLEXWindow` instance and controls when it appears or disappears.

Key window management operations:

| Operation | Method | Description |
|-----------|--------|-------------|
| Show | `showExplorer` | Makes the FLEX window visible |
| Hide | `hideExplorer` | Hides the FLEX window |
| Toggle | `toggleExplorer` | Toggles the window's visibility |
| Show in specific scene | `showExplorerFromScene:` | (iOS 13+) Shows FLEX in a specific UIWindowScene |

Sources: [Classes/Manager/FLEXManager.m:70-128]()

## Navigation Architecture

FLEX uses a combination of custom navigation controllers and modal presentations to navigate between different tools and views.

### Navigation Controller Creation and Lifecycle

```mermaid
flowchart TD
    ExplorerVC["FLEXExplorerViewController"]
    
    subgraph "Navigation Controller Creation"
        Factory["+withRootViewController:"]
        FLEXNavController["FLEXNavigationController"]
        Factory -->|"creates"| FLEXNavController
    end
    
    subgraph "Modal Presentation Flow"
        ExplorerVC -->|"presentViewController:animated:"| FLEXNavController
        FLEXNavController -->|"viewDidAppear:"| TabRegistration["Tab Registration Check"]
        TabRegistration -->|"if presented by FLEXExplorerViewController"| AddTab["FLEXTabList.sharedList addTab:"]
    end
    
    subgraph "Tab Management"
        TabList["FLEXTabList.sharedList"]
        Tab1["FLEXNavigationController instance"]
        Tab2["FLEXNavigationController instance"]
        AddTab --> TabList
        TabList -->|"manages"| Tab1
        TabList -->|"manages"| Tab2
    end
    
    subgraph "Dismissal Handling"
        DoneButton["Done Button"]
        SwipeGesture["Swipe Down Gesture"]
        DoneButton -->|"dismissAnimated"| CloseTab["FLEXTabList.sharedList closeTab:"]
        SwipeGesture -->|"system dismissal"| KeepTab["Tab remains open"]
    end
```

Sources: [Classes/Core/Controllers/FLEXNavigationController.m:31-34](), [Classes/Core/Controllers/FLEXNavigationController.m:90-102](), [Classes/Core/Controllers/FLEXNavigationController.m:116-124]()

### Modal Tool Presentation

FLEX uses modal presentations to display tools from the toolbar. The `FLEXExplorerViewController` provides methods for presenting these tools:

```swift
- (void)toggleToolWithViewControllerProvider:(UINavigationController *(^)(void))future completion:(void (^)(void))completion;
- (void)presentTool:(UINavigationController *(^)(void))future completion:(void (^)(void))completion;
```

When a tool is presented, the FLEX window becomes the key window to handle input properly:

```swift
[self.view.window makeKeyWindow];
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.h:29-38](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:912-916]()

### FLEXNavigationController Implementation

FLEX uses a custom navigation controller (`FLEXNavigationController`) that extends `UINavigationController` with debugging-specific features:

#### Core Features and Properties

| Feature | Implementation | Description |
|---------|---------------|-------------|
| Tab Integration | `waitingToAddTab` property | Manages automatic tab registration |
| Done Button Setup | `didSetupPendingDismissButtons` property | Prevents duplicate button addition |
| Sheet Presentation | iOS 15+ configuration | Configures medium/large detents |
| Gesture Recognition | Multiple gesture recognizers | Handles dismissal and toolbar visibility |

```mermaid
classDiagram
    class UINavigationController {
        +pushViewController(vc, animated)
        +popViewControllerAnimated(animated)
        +modalPresentationStyle
        +sheetPresentationController
    }
    class FLEXNavigationController {
        -BOOL waitingToAddTab
        -BOOL didSetupPendingDismissButtons
        -UISwipeGestureRecognizer navigationBarSwipeGesture
        +withRootViewController(rootVC)
        +dismissAnimated()
        -addNavigationBarItemsToViewController(navigationItem)
        -addNavigationBarSwipeGesture()
        -handleNavigationBarTap(sender)
        -handleNavigationBarSwipe(sender)
    }
    class "UINavigationController(FLEXObjectExploring)" {
        +pushExplorerForObject(object)
        +pushExplorerForObject(object, animated)
    }
    class FLEXObjectExplorerFactory {
        +explorerViewControllerForObject(object)
    }
    
    UINavigationController <|-- FLEXNavigationController
    FLEXNavigationController <.. "UINavigationController(FLEXObjectExploring)" : extends
    "UINavigationController(FLEXObjectExploring)" --> FLEXObjectExplorerFactory : uses
```

#### Sheet Presentation Configuration (iOS 15+)

The navigation controller automatically configures sheet presentation:

```objective-c
// Medium and large detents with large as default
presenter.detents = @[
    UISheetPresentationControllerDetent.mediumDetent,
    UISheetPresentationControllerDetent.largeDetent,
];
presenter.selectedDetentIdentifier = UISheetPresentationControllerDetentIdentifierLarge;
```

#### Gesture Recognition System

| Gesture | Target | Action | Purpose |
|---------|--------|--------|---------|
| Navigation Bar Tap | `handleNavigationBarTap:` | Reveals hidden toolbar | User convenience |
| Navigation Bar Swipe Down | `handleNavigationBarSwipe:` | Dismisses modal | Quick dismissal |
| Interactive Hide Pan | `_gestureRecognizedInteractiveHide:` | Shows/hides toolbar | Toolbar management |

Sources: [Classes/Core/Controllers/FLEXNavigationController.h:13-28](), [Classes/Core/Controllers/FLEXNavigationController.m:36-87](), [Classes/Core/Controllers/FLEXNavigationController.m:162-214](), [Classes/Core/Controllers/FLEXNavigationController.m:218-231]()

## Tab Management

FLEX maintains a list of open tabs through the `FLEXTabList` class. The tab system allows users to keep multiple debugging tools open simultaneously and switch between them.

### Tab Registration Flow

```mermaid
sequenceDiagram
    participant EVC as "FLEXExplorerViewController"
    participant FNC as "FLEXNavigationController"
    participant TL as "FLEXTabList.sharedList"
    
    EVC->>FNC: presentViewController:animated:
    FNC->>FNC: viewDidLoad (waitingToAddTab = YES)
    FNC->>FNC: viewDidAppear:
    FNC->>FNC: Check presentingViewController class
    alt Presented by FLEXExplorerViewController
        FNC->>TL: addTab:self
        FNC->>FNC: waitingToAddTab = NO
    else Not presented by FLEX
        Note over FNC: Skip tab registration
    end
```

### Tab Lifecycle Management

| Event | Method | Behavior | Tab State |
|-------|--------|----------|-----------|
| Navigation Controller Appears | `viewDidAppear:` | Auto-register as tab | Tab added |
| Done Button Pressed | `dismissAnimated` | Close tab and dismiss | Tab removed |
| Swipe to Dismiss | System dismissal | Dismiss but keep tab | Tab remains |
| Activity View Controller | Override dismissal | Prevent dismissal | No change |

### Implementation Details

The tab registration logic ensures proper integration:

```objective-c
- (void)viewDidAppear:(BOOL)animated {
    [super viewDidAppear:animated];
    
    if (self.waitingToAddTab) {
        // Only add new tab if we're presented properly
        if ([self.presentingViewController isKindOfClass:[FLEXExplorerViewController class]]) {
            // New navigation controllers always add themselves as new tabs,
            // tabs are closed by FLEXExplorerViewController
            [FLEXTabList.sharedList addTab:self];
            self.waitingToAddTab = NO;
        }
    }
}
```

The dismissal logic distinguishes between explicit and implicit dismissal:

```objective-c
- (void)dismissAnimated {
    // Tabs are only closed if the done button is pressed; this
    // allows you to leave a tab open by dragging down to dismiss
    if ([self.presentingViewController isKindOfClass:[FLEXExplorerViewController class]]) {
        [FLEXTabList.sharedList closeTab:self];        
    }
    
    [self.presentingViewController dismissViewControllerAnimated:YES completion:nil];
}
```

Sources: [Classes/Core/Controllers/FLEXNavigationController.m:90-102](), [Classes/Core/Controllers/FLEXNavigationController.m:116-124](), [Classes/Core/Controllers/FLEXNavigationController.m:109-114]()

## Window Manager Tool

FLEX provides a dedicated Window Manager tool (`FLEXWindowManagerController`) that allows users to inspect and manipulate all windows and scenes in the application.

### Window Manager Architecture

```mermaid
flowchart TD
    FWMC["FLEXWindowManagerController"]
    
    subgraph "Data Collection"
        AppWindows["UIApplication.sharedApplication.windows"]
        KeyWindow["UIApplication.sharedApplication.keyWindow"]
        Scenes["UIApplication.sharedApplication.connectedScenes (iOS 13+)"]
    end
    
    subgraph "Table View Sections"
        Section0["Section 0: Key Window"]
        Section1["Section 1: All Windows"]
        Section2["Section 2: Connected Scenes"]
        
        Section0 -->|"keyWindow"| KeyWindow
        Section1 -->|"windows array"| AppWindows
        Section2 -->|"connectedScenes.allObjects"| Scenes
    end
    
    subgraph "User Actions"
        WindowLevel["Adjust Window Level"]
        FLEXLevel["Adjust FLEX Window Level"]
        MakeKey["Make Key And Visible"]
        SceneChange["Set FLEX Window Scene"]
    end
    
    FWMC --> Section0
    FWMC --> Section1
    FWMC --> Section2
    
    Section0 --> WindowLevel
    Section1 --> WindowLevel
    Section1 --> FLEXLevel
    Section1 --> MakeKey
    Section2 --> SceneChange
```

### Implementation Structure

The controller organizes information into a three-section table view:

| Section | Content | Data Source |
|---------|---------|-------------|
| 0 | Key Window | `self.keyWindow` |
| 1 | All Windows | `self.windows` array |
| 2 | Connected Scenes | `self.scenes` array (iOS 13+) |

### Data Refresh Logic

```objective-c
- (void)reloadData {
    self.keyWindow = UIApplication.sharedApplication.keyWindow;
    self.windows = UIApplication.sharedApplication.windows;
    self.keyWindowSubtitle = self.windowSubtitles[[self.windows indexOfObject:self.keyWindow]];
    self.windowSubtitles = [self.windows flex_mapped:^id(UIWindow *window, NSUInteger idx) {
        return [NSString stringWithFormat:@"Level: %@ — Root: %@",
            @(window.windowLevel), window.rootViewController
        ];
    }];
    
    if (@available(iOS 13, *)) {
        self.scenes = UIApplication.sharedApplication.connectedScenes.allObjects;
        self.sceneSubtitles = [self.scenes flex_mapped:^id(UIScene *scene, NSUInteger idx) {
            return [self sceneDescription:scene];
        }];
        
        self.sections = @[@[self.keyWindow], self.windows, self.scenes];
    } else {
        self.sections = @[@[self.keyWindow], self.windows];
    }
}
```

### Window Manipulation Capabilities

The controller provides four main actions via `FLEXAlert` dialogs:

| Action | Method | Description |
|--------|--------|-------------|
| Adjust FLEX Window Level | Relative adjustment | `flex.windowLevel = window.windowLevel + offset` |
| Adjust This Window's Level | Relative adjustment | `window.windowLevel = flex.windowLevel + offset` |
| Set This Window's Level | Absolute value | `window.windowLevel = specificValue` |
| Make Key And Visible | State change | `[window makeKeyAndVisible]` |

### Scene Management (iOS 13+)

For scene-based applications, the controller supports:

- Listing all connected scenes with state information
- Setting the FLEX window's scene via `flex.windowScene = scene`
- Revert functionality to restore previous scene assignments

The scene description includes activation state, title, and window count:

```objective-c
- (NSString *)sceneDescription:(UIScene *)scene {
    NSString *state = [self stringFromSceneState:scene.activationState];
    NSString *title = scene.title.length ? scene.title : nil;
    NSString *suffix = nil;
    
    if ([scene isKindOfClass:[UIWindowScene class]]) {
        UIWindowScene *windowScene = (id)scene;
        suffix = FLEXPluralString(windowScene.windows.count, @"windows", @"window");
    }
    // Combine state, title, and suffix
}
```

Sources: [Classes/ExplorerInterface/FLEXWindowManagerController.m:47-69](), [Classes/ExplorerInterface/FLEXWindowManagerController.m:200-294](), [Classes/ExplorerInterface/FLEXWindowManagerController.m:105-139]()

## Window Safety and Touch Handling

The FLEX window needs to handle touches carefully to avoid interfering with the host application. The `FLEXExplorerViewController` implements logic to determine whether it should receive touches at a given point.

```swift
- (BOOL)shouldReceiveTouchAtWindowPoint:(CGPoint)pointInWindowCoordinates {
    // Always receive the touch if:
    // 1. We're in select or move mode
    // 2. The touch is on the toolbar
    // 3. The touch is in a presented modal
    
    // Otherwise, let the touch pass through to the app
}
```

This allows the FLEX interface to coexist with the application UI, receiving touches only when appropriate.

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:854-883]()

## iOS 13+ Window Scene Support

Beginning with iOS 13, FLEX supports UIWindowScene for multi-scene applications:

```swift
- (void)showExplorerFromScene:(UIWindowScene *)scene {
    if (@available(iOS 13.0, *)) {
        self.explorerWindow.windowScene = scene;
    }
    self.explorerWindow.hidden = NO;
}
```

The Window Manager tool allows changing which scene the FLEX window appears in, supporting debugging in multi-window/multi-scene iPad apps.

Sources: [Classes/Manager/FLEXManager.m:124-129](), [Classes/ExplorerInterface/FLEXWindowManagerController.m:218-246]()

## Safe Area and Orientation Handling

FLEX properly handles device orientation changes and respects safe areas for optimal display on all device types:

```swift
- (void)viewSafeAreaInsetsDidChange {
    if (@available(iOS 11.0, *)) {
        [super viewSafeAreaInsetsDidChange];

        CGRect safeArea = [self viewSafeArea];
        CGSize toolbarSize = [self.explorerToolbar sizeThatFits:CGSizeMake(
            CGRectGetWidth(self.view.bounds), CGRectGetHeight(safeArea)
        )];
        [self updateToolbarPositionWithUnconstrainedFrame:CGRectMake(
            CGRectGetMinX(self.explorerToolbar.frame),
            CGRectGetMinY(self.explorerToolbar.frame),
            toolbarSize.width,
            toolbarSize.height)
        ];
    }
}
```

For orientation, FLEX defers to the host application's supported orientations and rotation behavior:

```swift
- (UIInterfaceOrientationMask)supportedInterfaceOrientations {
    UIViewController *viewControllerToAsk = [self viewControllerForRotationAndOrientation];
    UIInterfaceOrientationMask supportedOrientations = FLEXUtility.infoPlistSupportedInterfaceOrientationsMask;
    
    if (viewControllerToAsk && ![NSStringFromClass([viewControllerToAsk class]) hasPrefix:@"FLEX"]) {
        supportedOrientations = [viewControllerToAsk supportedInterfaceOrientations];
    }
    
    // Default to all supported if we couldn't get a valid value
    if (supportedOrientations == 0) {
        supportedOrientations = UIInterfaceOrientationMaskAll;
    }
    
    return supportedOrientations;
}
```

Sources: [Classes/ExplorerInterface/FLEXExplorerViewController.m:149-197](), [Classes/ExplorerInterface/FLEXExplorerViewController.m:834-849]()

---

# Page: Core UI Framework

# Core UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Core/Controllers/FLEXTableViewController.h](Classes/Core/Controllers/FLEXTableViewController.h)
- [Classes/Core/Controllers/FLEXTableViewController.m](Classes/Core/Controllers/FLEXTableViewController.m)
- [Classes/ExplorerInterface/Bookmarks/FLEXBookmarksViewController.m](Classes/ExplorerInterface/Bookmarks/FLEXBookmarksViewController.m)
- [Classes/ExplorerInterface/Tabs/FLEXTabsViewController.m](Classes/ExplorerInterface/Tabs/FLEXTabsViewController.m)
- [Classes/GlobalStateExplorers/FLEXLiveObjectsController.m](Classes/GlobalStateExplorers/FLEXLiveObjectsController.m)
- [Classes/GlobalStateExplorers/RuntimeBrowser/FLEXObjcRuntimeViewController.m](Classes/GlobalStateExplorers/RuntimeBrowser/FLEXObjcRuntimeViewController.m)
- [Classes/Utility/Categories/UIBarButtonItem+FLEX.h](Classes/Utility/Categories/UIBarButtonItem+FLEX.h)
- [Classes/Utility/Categories/UIBarButtonItem+FLEX.m](Classes/Utility/Categories/UIBarButtonItem+FLEX.m)
- [Classes/ViewHierarchy/FLEXHierarchyViewController.m](Classes/ViewHierarchy/FLEXHierarchyViewController.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSViewController.m](Classes/ViewHierarchy/SnapshotExplorer/FHSViewController.m)

</details>



The Core UI Framework provides the foundational user interface components and patterns used throughout FLEX. This includes the base table view controller with integrated search functionality, standardized toolbars, navigation patterns, and common UI utilities that enable consistent behavior across all FLEX debugging screens.

For information about the overall navigation system and window management, see [Navigation and Window Management](#2.3). For details about specific explorer implementations, see [Object Exploration](#3) and [Global State Explorers](#6).

## Architecture Overview

The Core UI Framework consists of several interconnected components that work together to provide a consistent user experience:

```mermaid
graph TD
    subgraph "Base Controllers"
        TVC["FLEXTableViewController<br/>Base Table Controller"]
        TV["FLEXTableView<br/>Custom Table View"]
    end
    
    subgraph "Search System"
        SC["UISearchController<br/>Search Integration"]
        SRU["FLEXSearchResultsUpdating<br/>Protocol"]
        DEBOUNCE["Search Debouncing<br/>Performance Optimization"]
    end
    
    subgraph "Scope Management"
        CAROUSEL["FLEXScopeCarousel<br/>Horizontal Scope Selector"]
        SCOPE_BAR["UISearchBar.scopeBar<br/>Traditional Scope Bar"]
    end
    
    subgraph "Toolbar System"
        SHARE["shareToolbarItem<br/>Share Button"]
        BOOKMARKS["bookmarksToolbarItem<br/>Bookmarks Access"]
        TABS["openTabsToolbarItem<br/>Tab Management"]
        CUSTOM["Custom Toolbar Items<br/>Subclass-Specific"]
    end
    
    subgraph "UI Utilities"
        BB_EXT["UIBarButtonItem+FLEX<br/>Convenience Extensions"]
        CONSTANTS["Debounce Constants<br/>Performance Tuning"]
    end
    
    TVC --> TV
    TVC --> SC
    TVC --> SRU
    TVC --> DEBOUNCE
    TVC --> CAROUSEL
    TVC --> SCOPE_BAR
    TVC --> SHARE
    TVC --> BOOKMARKS
    TVC --> TABS
    TVC --> CUSTOM
    TVC --> BB_EXT
    
    SC --> SRU
    CAROUSEL --> SRU
    
    style TVC fill:#e1f5fe
    style SC fill:#f3e5f5
    style CAROUSEL fill:#e8f5e8
```

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.h:1-154](), [Classes/Core/Controllers/FLEXTableViewController.m:1-625]()

## FLEXTableViewController Foundation

`FLEXTableViewController` serves as the base class for most FLEX debugging screens. It extends `UITableViewController` with standardized search, toolbar, and navigation functionality:

```mermaid
graph TB
    subgraph "UIKit Foundation"
        UITVC["UITableViewController<br/>iOS Standard"]
    end
    
    subgraph "FLEX Base Controller"
        FLEXTVC["FLEXTableViewController<br/>FLEX Foundation"]
    end
    
    subgraph "FLEX Debugging Screens"
        RUNTIME["FLEXObjcRuntimeViewController<br/>Runtime Browser"]
        LIVE["FLEXLiveObjectsController<br/>Heap Objects"]
        TABS_VC["FLEXTabsViewController<br/>Tab Management"]
        BOOKMARKS_VC["FLEXBookmarksViewController<br/>Bookmarks"]
    end
    
    subgraph "Core Protocols"
        SEARCH_UPDATING["FLEXSearchResultsUpdating<br/>Search Protocol"]
        SEARCH_CONTROLLER["UISearchResultsUpdating<br/>iOS Protocol"]
        SEARCH_DELEGATE["UISearchControllerDelegate<br/>iOS Protocol"]
    end
    
    UITVC --> FLEXTVC
    FLEXTVC --> RUNTIME
    FLEXTVC --> LIVE
    FLEXTVC --> TABS_VC
    FLEXTVC --> BOOKMARKS_VC
    
    FLEXTVC --> SEARCH_UPDATING
    FLEXTVC --> SEARCH_CONTROLLER
    FLEXTVC --> SEARCH_DELEGATE
    
    style FLEXTVC fill:#e1f5fe
    style SEARCH_UPDATING fill:#f3e5f5
```

### Key Properties and Configuration

| Property | Purpose | Default Value |
|----------|---------|---------------|
| `showsSearchBar` | Enables search functionality | `NO` |
| `showSearchBarInitially` | Shows search bar on view appear | `YES` |
| `activatesSearchBarAutomatically` | Auto-activates search on appear | `NO` |
| `searchBarDebounceInterval` | Search performance tuning | `kFLEXDebounceFast` |
| `showsCarousel` | Enables scope carousel | `NO` |
| `showsShareToolbarItem` | Shows share button in toolbar | `NO` |

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.h:32-154](), [Classes/Core/Controllers/FLEXTableViewController.m:52-80]()

## Search System Architecture

The search system provides powerful filtering capabilities with performance optimizations through debouncing:

```mermaid
sequenceDiagram
    participant User
    participant SearchBar as "UISearchBar"
    participant Controller as "FLEXTableViewController"
    participant Debouncer as "NSTimer Debouncer"
    participant Delegate as "Search Delegate"
    participant UI as "Table View"
    
    User->>SearchBar: Types query
    SearchBar->>Controller: updateSearchResultsForSearchController:
    Controller->>Controller: Check debounce interval
    
    alt "Empty query or instant debounce"
        Controller->>Delegate: updateSearchResults: immediately
        Delegate->>UI: Update results
    else "Non-empty query with debounce"
        Controller->>Debouncer: Schedule timer
        Note over Debouncer: Wait for debounce interval
        Debouncer->>Delegate: updateSearchResults: (delayed)
        Delegate->>UI: Update results
    end
```

### Debounce Performance Constants

The framework provides several predefined debounce intervals optimized for different use cases:

| Constant | Value | Usage |
|----------|-------|-------|
| `kFLEXDebounceInstant` | 0.0s | No delay, immediate results |
| `kFLEXDebounceFast` | 0.05s | Smooth UI, minimal delay |
| `kFLEXDebounceForAsyncSearch` | 0.15s | Moderate delay for async operations |
| `kFLEXDebounceForExpensiveIO` | 0.5s | Heavy I/O or expensive operations |

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.m:24-27](), [Classes/Core/Controllers/FLEXTableViewController.m:564-583]()

## FLEXScopeCarousel System

`FLEXScopeCarousel` provides an alternative to `UISearchBar`'s scope bar when dealing with many scope options:

```mermaid
graph LR
    subgraph "Scope Selection Options"
        SCOPE_BAR["UISearchBar.scopeBar<br/>Max 4-5 items<br/>iOS Standard"]
        CAROUSEL["FLEXScopeCarousel<br/>Unlimited items<br/>Horizontal Scroll"]
    end
    
    subgraph "Controller Integration"
        TVC["FLEXTableViewController"]
        SELECTED_SCOPE["selectedScope Property<br/>Unified Access"]
    end
    
    subgraph "Search Integration"
        SEARCH_DELEGATE["Search Delegate<br/>updateSearchResults:"]
    end
    
    SCOPE_BAR --> SELECTED_SCOPE
    CAROUSEL --> SELECTED_SCOPE
    TVC --> SELECTED_SCOPE
    SELECTED_SCOPE --> SEARCH_DELEGATE
    
    style CAROUSEL fill:#e8f5e8
    style SELECTED_SCOPE fill:#e1f5fe
```

The carousel automatically triggers search updates when the selection changes and handles dynamic type size changes for accessibility.

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.m:121-145](), [Classes/Core/Controllers/FLEXTableViewController.m:147-165]()

## Toolbar Management System

The framework provides a standardized toolbar with consistent button placement and behavior:

```mermaid
graph TD
    subgraph "Toolbar Layout (Left to Right)"
        LEFT["leftmostToolbarItem<br/>Custom Item 3"]
        FLEX1["Flexible Space"]
        MID_LEFT["middleLeftToolbarItem<br/>Custom Item 2"] 
        FLEX2["Flexible Space"]
        MIDDLE["middleToolbarItem<br/>Custom Item 1 or Share"]
        FLEX3["Flexible Space"]
        BOOKMARKS["bookmarksToolbarItem<br/>Bookmarks Access"]
        FLEX4["Flexible Space"]
        TABS["openTabsToolbarItem<br/>Tab Switcher"]
    end
    
    subgraph "Share Button Integration"
        SHARE_OFF["showsShareToolbarItem = NO<br/>Custom items flow right"]
        SHARE_ON["showsShareToolbarItem = YES<br/>Share in middle, items pushed left"]
    end
    
    subgraph "Toolbar Actions"
        SHOW_BOOKMARKS["showBookmarks<br/>Present FLEXBookmarksViewController"]
        SHOW_TABS["showTabSwitcher<br/>Present FLEXTabsViewController"]
        SHARE_ACTION["shareButtonPressed:<br/>Subclass Override"]
    end
    
    MIDDLE --> SHARE_OFF
    MIDDLE --> SHARE_ON
    BOOKMARKS --> SHOW_BOOKMARKS
    TABS --> SHOW_TABS
    MIDDLE --> SHARE_ACTION
    
    style MIDDLE fill:#e1f5fe
    style BOOKMARKS fill:#f3e5f5
    style TABS fill:#e8f5e8
```

### Toolbar Configuration Methods

- `addToolbarItems:` - Adds up to 3 custom items in right-to-left order
- `setupToolbarItems` - Configures the complete toolbar layout
- `setShowsShareToolbarItem:` - Toggles share button and rearranges items
- `disableToolbar` - Completely disables toolbar functionality

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.m:322-401](), [Classes/Core/Controllers/FLEXTableViewController.m:521-533]()

## Navigation Integration Patterns

The framework integrates with FLEX's navigation system to provide consistent behavior:

```mermaid
graph TD
    subgraph "Presentation Context"
        EXPLORER["FLEXExplorerViewController<br/>Main Explorer"]
        NAV["FLEXNavigationController<br/>Custom Navigation"]
    end
    
    subgraph "Table View Controllers"
        TVC["FLEXTableViewController<br/>Base Controller"]
        RUNTIME["Runtime Browser"]
        LIVE["Live Objects"]
        BOOKMARKS["Bookmarks"]
        TABS["Tabs"]
    end
    
    subgraph "Tab System Integration"
        TAB_LIST["FLEXTabList<br/>Tab Management"]
        TAB_DISABLED["Tabs disabled when not<br/>presented by Explorer"]
    end
    
    EXPLORER --> NAV
    NAV --> TVC
    TVC --> RUNTIME
    TVC --> LIVE
    TVC --> BOOKMARKS
    TVC --> TABS
    
    EXPLORER --> TAB_LIST
    TAB_LIST --> TAB_DISABLED
    
    style EXPLORER fill:#e1f5fe
    style TAB_LIST fill:#f3e5f5
```

The toolbar's tab and bookmark buttons are automatically disabled when not presented within the main FLEX explorer context.

**Sources:** [Classes/Core/Controllers/FLEXTableViewController.m:345-350](), [Classes/ExplorerInterface/Tabs/FLEXTabsViewController.m:287-303]()

## UI Utility Extensions

`UIBarButtonItem+FLEX` provides convenience methods for creating common button types:

```mermaid
graph LR
    subgraph "System Items"
        FLEXIBLE["flex_flexibleSpace<br/>Flexible Space"]
        FIXED["flex_fixedSpace<br/>60pt Fixed Space"] 
        SYSTEM["flex_systemItem:target:action:<br/>System Button Items"]
    end
    
    subgraph "Custom Items"
        TITLE["flex_itemWithTitle:target:action:<br/>Text Buttons"]
        IMAGE["flex_itemWithImage:target:action:<br/>Image Buttons"]
        CUSTOM_VIEW["flex_itemWithCustomView:<br/>Custom View Wrapper"]
    end
    
    subgraph "Styled Items"
        DONE["flex_doneStyleitemWithTitle:<br/>Done Style Button"]
        DISABLED["flex_disabledSystemItem:<br/>Disabled System Item"]
        TINTED["flex_withTintColor:<br/>Color Application"]
    end
    
    subgraph "Convenience Macros"
        MACRO1["FLEXBarButtonItem(title, target, selector)<br/>Quick Text Button"]
        MACRO2["FLEXBarButtonItemSystem(item, target, selector)<br/>Quick System Button"]
    end
    
    style MACRO1 fill:#e1f5fe
    style MACRO2 fill:#e1f5fe
```

**Sources:** [Classes/Utility/Categories/UIBarButtonItem+FLEX.h:1-41](), [Classes/Utility/Categories/UIBarButtonItem+FLEX.m:1-73]()

## Integration Examples

### Runtime Browser Implementation

The `FLEXObjcRuntimeViewController` demonstrates typical usage patterns:

```mermaid
graph TD
    subgraph "FLEXObjcRuntimeViewController Setup"
        SEARCH_CONFIG["Search Configuration<br/>showsSearchBar = YES<br/>showSearchBarInitially = YES<br/>activatesSearchBarAutomatically = YES"]
        TOOLBAR_CONFIG["Toolbar Configuration<br/>addToolbarItems: @[dlopen button]"]
        SEARCH_SETUP["Search Setup<br/>FLEXKeyPathSearchController<br/>Custom placeholder text"]
    end
    
    subgraph "Base Class Integration"
        BASE["FLEXTableViewController<br/>Base functionality"]
        PROTOCOLS["Implements<br/>FLEXKeyPathSearchControllerDelegate"]
    end
    
    BASE --> SEARCH_CONFIG
    BASE --> TOOLBAR_CONFIG 
    BASE --> SEARCH_SETUP
    SEARCH_SETUP --> PROTOCOLS
    
    style SEARCH_CONFIG fill:#e1f5fe
    style TOOLBAR_CONFIG fill:#f3e5f5
```

### Live Objects Controller Implementation

The `FLEXLiveObjectsController` shows scope carousel usage:

```mermaid
graph TD
    subgraph "FLEXLiveObjectsController Setup"
        CAROUSEL_CONFIG["Scope Carousel<br/>showsCarousel = YES<br/>items: @[@'A→Z', @'Count', @'Size']"]
        SEARCH_CONFIG["Search Configuration<br/>searchBarDebounceInterval = kFLEXDebounceInstant"]
        REFRESH_CONFIG["Refresh Control<br/>UIRefreshControl integration"]
    end
    
    subgraph "Search Integration"
        UPDATE_RESULTS["updateSearchResults:<br/>Filtering and sorting logic"]
        SCOPE_HANDLING["selectedScope property<br/>Automatic scope change handling"]
    end
    
    CAROUSEL_CONFIG --> SCOPE_HANDLING
    SEARCH_CONFIG --> UPDATE_RESULTS
    SCOPE_HANDLING --> UPDATE_RESULTS
    
    style CAROUSEL_CONFIG fill:#e8f5e8
    style UPDATE_RESULTS fill:#e1f5fe
```

**Sources:** [Classes/GlobalStateExplorers/RuntimeBrowser/FLEXObjcRuntimeViewController.m:31-73](), [Classes/GlobalStateExplorers/FLEXLiveObjectsController.m:33-47](), [Classes/GlobalStateExplorers/FLEXLiveObjectsController.m:153-185]()

---

# Page: Object Exploration

# Object Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/ObjectExplorers/FLEXObjectExplorer.h](Classes/ObjectExplorers/FLEXObjectExplorer.h)
- [Classes/ObjectExplorers/FLEXObjectExplorer.m](Classes/ObjectExplorers/FLEXObjectExplorer.m)
- [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m](Classes/ObjectExplorers/FLEXObjectExplorerViewController.m)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h](Classes/ObjectExplorers/Sections/FLEXMetadataSection.h)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m](Classes/ObjectExplorers/Sections/FLEXMetadataSection.m)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m)

</details>



The Object Exploration system provides runtime introspection and manipulation capabilities for examining any object or class in an iOS application. This system allows developers to inspect properties, instance variables, methods, protocols, and class hierarchies at runtime, with support for editing values and calling methods dynamically.

For information about global state exploration (files, databases, logs), see [Global State Explorers](#6). For network request inspection, see [Network Monitoring](#4).

## System Architecture

The Object Exploration system is built around a layered architecture that separates data modeling, UI presentation, and runtime introspection:

```mermaid
graph TB
    subgraph "Factory Layer"
        OEFF["FLEXObjectExplorerFactory<br/>View Controller Factory"]
        SFF["FLEXShortcutsFactory<br/>Runtime Enhancement"]
    end
    
    subgraph "Core Data Model"
        OE["FLEXObjectExplorer<br/>Runtime Metadata Model"]
        OEVC["FLEXObjectExplorerViewController<br/>Main UI Controller"]
    end
    
    subgraph "Section Management"
        MS["FLEXMetadataSection<br/>Runtime Metadata Display"]
        SS["FLEXShortcutsSection<br/>Custom Actions"]
    end
    
    subgraph "Runtime Introspection"
        MIRROR["FLEXMirror<br/>Reflection Engine"]
        PROP["FLEXProperty<br/>Property Metadata"]
        METH["FLEXMethod<br/>Method Metadata"]
        IVAR["FLEXIvar<br/>Instance Variable Metadata"]
        PROT["FLEXProtocol<br/>Protocol Metadata"]
    end
    
    subgraph "Editing Interface"
        FEVC["FLEXFieldEditorViewController<br/>Property/Ivar Editor"]
        MCVC["FLEXMethodCallingViewController<br/>Method Invoker"]
    end
    
    OEFF --> OEVC
    SFF --> SS
    OEVC --> OE
    OEVC --> MS
    OEVC --> SS
    
    OE --> MIRROR
    MIRROR --> PROP
    MIRROR --> METH
    MIRROR --> IVAR
    MIRROR --> PROT
    
    MS --> PROP
    MS --> METH
    MS --> IVAR
    MS --> PROT
    
    MS --> FEVC
    MS --> MCVC
```

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:1-394](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:1-421](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:1-234]()

## Core Components

### FLEXObjectExplorer

The `FLEXObjectExplorer` class serves as the central data model for object exploration, providing structured access to runtime metadata:

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| `object` | Target object or class being explored | User-provided instance or class |
| `classScope` | Index into class hierarchy for scoped viewing | Class hierarchy navigation |
| `properties` | Instance properties for current scope | `FLEXMirror` reflection |
| `classMethods` | Class methods for current scope | `FLEXMirror` reflection |
| `ivars` | Instance variables for current scope | `FLEXMirror` reflection |
| `conformedProtocols` | Protocols adopted by current scope | `FLEXMirror` reflection |

The explorer maintains parallel arrays for each metadata type - one containing all metadata across the class hierarchy (`allProperties`, `allMethods`, etc.) and one containing only the metadata for the currently selected class scope.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.h:21-73](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:150-322]()

### FLEXObjectExplorerViewController

The main UI controller orchestrates the object exploration interface with the following key responsibilities:

```mermaid
graph TB
    subgraph "UI Components"
        SEARCH["Search Bar<br/>Filter metadata"]
        CAROUSEL["Scope Carousel<br/>Class hierarchy navigation"]
        TOOLBAR["Toolbar<br/>Actions and options"]
        SECTIONS["Table Sections<br/>Metadata display"]
    end
    
    subgraph "Data Management"
        EXPLORER["FLEXObjectExplorer<br/>Data model"]
        FILTER["Filter Logic<br/>Search and scope"]
        PREFS["User Preferences<br/>Display options"]
    end
    
    subgraph "User Actions"
        SHARE["Share Options<br/>Copy, bookmark"]
        MORE["More Options<br/>Display preferences"]
        SWIPE["Swipe Gestures<br/>Hierarchy navigation"]
    end
    
    SEARCH --> FILTER
    CAROUSEL --> FILTER
    FILTER --> EXPLORER
    SECTIONS --> EXPLORER
    
    TOOLBAR --> SHARE
    TOOLBAR --> MORE
    MORE --> PREFS
    PREFS --> EXPLORER
    
    SWIPE --> CAROUSEL
```

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:87-139](), [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:160-213]()

## Runtime Metadata Protocol

The object exploration system uses the `FLEXRuntimeMetadata` protocol to provide a unified interface for all types of runtime metadata:

```mermaid
graph TB
    subgraph "Metadata Protocol"
        PROTO["FLEXRuntimeMetadata<br/>Protocol"]
    end
    
    subgraph "Core Metadata Types"
        PROP["FLEXProperty<br/>Properties"]
        IVAR["FLEXIvar<br/>Instance Variables"]
        METH["FLEXMethod<br/>Methods"]
        PROT_IMPL["FLEXProtocol<br/>Protocols"]
        STATIC["FLEXStaticMetadata<br/>Static Information"]
    end
    
    subgraph "Protocol Methods"
        NAME["name<br/>Identifier"]
        DESC["description<br/>Display name"]
        PREVIEW["previewWithTarget:<br/>Value preview"]
        VIEWER["viewerWithTarget:<br/>Detail view"]
        EDITOR["editorWithTarget:<br/>Edit interface"]
        ACCESSORY["suggestedAccessoryType<br/>UI hints"]
    end
    
    PROTO --> PROP
    PROTO --> IVAR
    PROTO --> METH
    PROTO --> PROT_IMPL
    PROTO --> STATIC
    
    PROP --> NAME
    PROP --> DESC
    PROP --> PREVIEW
    PROP --> VIEWER
    PROP --> EDITOR
    PROP --> ACCESSORY
```

Each metadata type implements specific behavior for editing capabilities, value preview, and navigation options. Properties and ivars support editing when their types are compatible with the argument input system, while methods provide calling interfaces.

**Sources:** [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h:30-61](), [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m:32-635]()

## Metadata Sections

The `FLEXMetadataSection` class handles the display of runtime metadata in table view sections:

| Section Type | Content | Filter Behavior |
|--------------|---------|-----------------|
| `FLEXMetadataKindProperties` | Instance properties | Name-based filtering |
| `FLEXMetadataKindClassProperties` | Class properties | Name-based filtering |
| `FLEXMetadataKindIvars` | Instance variables | Name-based filtering |
| `FLEXMetadataKindMethods` | Instance methods | Name-based filtering |
| `FLEXMetadataKindClassMethods` | Class methods | Name-based filtering |
| `FLEXMetadataKindProtocols` | Adopted protocols | Name-based filtering |
| `FLEXMetadataKindClassHierarchy` | Superclass chain | No filtering |
| `FLEXMetadataKindOther` | Instance size, image name | No filtering |

Each section automatically updates its title to show filtered vs. total counts and provides context menus with metadata-specific actions.

**Sources:** [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h:12-37](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:118-160]()

## Configuration and Filtering

The object exploration system supports extensive configuration through user defaults:

```mermaid
graph TB
    subgraph "User Preferences"
        HIDE_IVARS["Hide Property-Backing Ivars<br/>kFLEXDefaultsHidePropertyIvarsKey"]
        HIDE_METHODS["Hide Property-Backing Methods<br/>kFLEXDefaultsHidePropertyMethodsKey"]
        HIDE_PRIVATE["Hide Private Methods<br/>kFLEXDefaultsHidePrivateMethodsKey"]
        SHOW_OVERRIDES["Show Method Overrides<br/>kFLEXDefaultsShowMethodOverridesKey"]
        HIDE_PREVIEWS["Hide Variable Previews<br/>kFLEXDefaultsHideVariablePreviewsKey"]
    end
    
    subgraph "Filter Logic"
        PROPERTY_FILTER["Property Method Filter<br/>Remove getters/setters"]
        IVAR_FILTER["Backing Ivar Filter<br/>Remove property ivars"]
        PRIVATE_FILTER["Private Method Filter<br/>Remove underscore methods"]
        OVERRIDE_FILTER["Override Filter<br/>Remove superclass duplicates"]
    end
    
    subgraph "Data Pipeline"
        RAW_DATA["Raw Metadata<br/>From FLEXMirror"]
        FILTERED_DATA["Filtered Metadata<br/>Applied preferences"]
        DISPLAY_DATA["Display Data<br/>Current scope"]
    end
    
    HIDE_IVARS --> IVAR_FILTER
    HIDE_METHODS --> PROPERTY_FILTER
    HIDE_PRIVATE --> PRIVATE_FILTER
    SHOW_OVERRIDES --> OVERRIDE_FILTER
    
    RAW_DATA --> PROPERTY_FILTER
    RAW_DATA --> IVAR_FILTER
    RAW_DATA --> PRIVATE_FILTER
    RAW_DATA --> OVERRIDE_FILTER
    
    PROPERTY_FILTER --> FILTERED_DATA
    IVAR_FILTER --> FILTERED_DATA
    PRIVATE_FILTER --> FILTERED_DATA
    OVERRIDE_FILTER --> FILTERED_DATA
    
    FILTERED_DATA --> DISPLAY_DATA
```

The filtering system applies preferences at metadata load time and maintains separate filtered arrays for each class in the hierarchy. This allows for efficient scope switching without recomputing filters.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.m:163-321](), [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:298-337]()

## Swift Integration

The object exploration system includes support for Swift objects through the optional Reflex integration:

```mermaid
graph TB
    subgraph "Mirror Selection"
        CHECK["FLEXIsSwiftObjectOrClass<br/>Swift object detection"]
        AVAILABLE["reflexAvailable<br/>Feature flag"]
        DECIDE["Mirror Selection Logic"]
    end
    
    subgraph "Mirror Implementations"
        OBJC_MIRROR["FLEXMirror<br/>Objective-C reflection"]
        SWIFT_MIRROR["FLEXSwiftMirror<br/>Swift reflection"]
    end
    
    subgraph "Unified Interface"
        PROPS["properties<br/>Property metadata"]
        METHODS["methods<br/>Method metadata"]
        IVARS["ivars<br/>Instance variables"]
    end
    
    CHECK --> DECIDE
    AVAILABLE --> DECIDE
    DECIDE --> OBJC_MIRROR
    DECIDE --> SWIFT_MIRROR
    
    OBJC_MIRROR --> PROPS
    OBJC_MIRROR --> METHODS
    OBJC_MIRROR --> IVARS
    
    SWIFT_MIRROR --> PROPS
    SWIFT_MIRROR --> METHODS
    SWIFT_MIRROR --> IVARS
```

The system automatically detects Swift objects and uses the appropriate mirror implementation when available, providing a seamless experience across both Objective-C and Swift objects.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.m:75-90](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:414-421]()

---

# Page: Object Explorer System

# Object Explorer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/ObjectExplorers/FLEXObjectExplorer.h](Classes/ObjectExplorers/FLEXObjectExplorer.h)
- [Classes/ObjectExplorers/FLEXObjectExplorer.m](Classes/ObjectExplorers/FLEXObjectExplorer.m)
- [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m](Classes/ObjectExplorers/FLEXObjectExplorerViewController.m)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h](Classes/ObjectExplorers/Sections/FLEXMetadataSection.h)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m](Classes/ObjectExplorers/Sections/FLEXMetadataSection.m)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m)

</details>



## Purpose and Scope

The Object Explorer System is FLEX's core runtime introspection feature that enables developers to inspect and manipulate any Objective-C or Swift object at runtime. This system provides a comprehensive view of an object's properties, methods, instance variables, protocols, and class hierarchy, while also allowing dynamic editing of values and method invocation.

For information about creating object explorers and managing global state entries, see [Object Explorer Factory](#3.2). For details about extensible shortcuts and custom actions, see [Shortcuts System](#3.3). For method invocation and property editing capabilities, see [Method Calling and Editing](#3.4).

## Core Architecture

The Object Explorer System follows a layered architecture with clear separation between data model, view controller, and metadata display responsibilities:

```mermaid
graph TD
    subgraph "View Layer"
        OEVC["FLEXObjectExplorerViewController<br/>Main UI Controller"]
        MS["FLEXMetadataSection<br/>Metadata Display"]
        SS["FLEXShortcutsSection<br/>Custom Actions"]
    end
    
    subgraph "Model Layer"
        OE["FLEXObjectExplorer<br/>Data Model"]
        DEFAULTS["FLEXObjectExplorerDefaults<br/>Settings State"]
    end
    
    subgraph "Runtime Layer"
        MIRROR["FLEXMirror<br/>Runtime Introspection"]
        METADATA["Runtime Metadata<br/>Properties, Methods, Ivars"]
        HELPERS["FLEXRuntime+UIKitHelpers<br/>UI Integration"]
    end
    
    OEVC --> OE
    OEVC --> MS
    OEVC --> SS
    MS --> OE
    OE --> MIRROR
    OE --> DEFAULTS
    MIRROR --> METADATA
    METADATA --> HELPERS
    HELPERS --> MS
```

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:1-393](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:1-421](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:1-234]()

## Object Explorer Model

The `FLEXObjectExplorer` class serves as the central data model for runtime introspection. It maintains metadata arrays for different types of runtime information and provides scope-based filtering through the class hierarchy:

```mermaid
graph TD
    subgraph "FLEXObjectExplorer Core"
        OE["FLEXObjectExplorer"]
        SCOPE["classScope<br/>NSInteger"]
        OBJECT["object<br/>id"]
        INSTANCE["objectIsInstance<br/>BOOL"]
    end
    
    subgraph "Metadata Arrays"
        PROPS["allProperties<br/>NSArray<NSArray<FLEXProperty*>*>"]
        CPROPS["allClassProperties<br/>NSArray<NSArray<FLEXProperty*>*>"]
        IVARS["allIvars<br/>NSArray<NSArray<FLEXIvar*>*>"]
        METHODS["allMethods<br/>NSArray<NSArray<FLEXMethod*>*>"]
        CMETHODS["allClassMethods<br/>NSArray<NSArray<FLEXMethod*>*>"]
        PROTOCOLS["allConformedProtocols<br/>NSArray<NSArray<FLEXProtocol*>*>"]
    end
    
    subgraph "Scoped Data"
        SCOPED_PROPS["properties<br/>NSArray<FLEXProperty*>"]
        SCOPED_METHODS["methods<br/>NSArray<FLEXMethod*>"]
        SCOPED_IVARS["ivars<br/>NSArray<FLEXIvar*>"]
    end
    
    OE --> SCOPE
    OE --> OBJECT
    OE --> INSTANCE
    OE --> PROPS
    OE --> CPROPS
    OE --> IVARS
    OE --> METHODS
    OE --> CMETHODS
    OE --> PROTOCOLS
    SCOPE --> SCOPED_PROPS
    SCOPE --> SCOPED_METHODS
    SCOPE --> SCOPED_IVARS
    PROPS --> SCOPED_PROPS
    METHODS --> SCOPED_METHODS
    IVARS --> SCOPED_IVARS
```

The explorer maintains both complete metadata arrays for all classes in the hierarchy and scoped arrays that reflect the currently selected class scope. The `classScope` property determines which class in the hierarchy is currently being displayed.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorer.h:21-72](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:150-322]()

## View Controller System

The `FLEXObjectExplorerViewController` orchestrates the user interface for object exploration, providing search functionality, scope selection, and metadata display:

```mermaid
graph TD
    subgraph "FLEXObjectExplorerViewController"
        INIT["Initialization<br/>+exploringObject:"]
        SECTIONS["Section Management<br/>-makeSections"]
        SEARCH["Search Integration<br/>showsSearchBar"]
        CAROUSEL["Scope Selection<br/>FLEXScopeCarousel"]
        GESTURES["Swipe Gestures<br/>Class Navigation"]
        TOOLBAR["Toolbar Actions<br/>More Button"]
    end
    
    subgraph "Section Types"
        DESC["Description Section<br/>FLEXSingleRowSection"]
        META["Metadata Sections<br/>FLEXMetadataSection"]
        CUSTOM["Custom Sections<br/>FLEXShortcutsSection"]
        REFS["Object Graph<br/>References Section"]
    end
    
    INIT --> SECTIONS
    SECTIONS --> DESC
    SECTIONS --> META
    SECTIONS --> CUSTOM
    SECTIONS --> REFS
    SEARCH --> META
    CAROUSEL --> SECTIONS
    GESTURES --> CAROUSEL
    TOOLBAR --> SECTIONS
```

The view controller creates different section types based on the object being explored and provides intuitive navigation through swipe gestures and a scope carousel.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:40-393]()

## Metadata Display System

The `FLEXMetadataSection` class handles the display of different types of runtime metadata, with each metadata type implementing the `FLEXRuntimeMetadata` protocol:

```mermaid
graph TD
    subgraph "FLEXMetadataSection"
        KIND["metadataKind<br/>FLEXMetadataKind"]
        EXPLORER["explorer<br/>FLEXObjectExplorer"]
        FILTER["Filtering<br/>setFilterText:"]
        EXCLUDE["Exclusions<br/>excludedMetadata"]
    end
    
    subgraph "Metadata Types"
        PROPS["FLEXMetadataKindProperties"]
        CPROPS["FLEXMetadataKindClassProperties"]
        IVARS["FLEXMetadataKindIvars"]
        METHODS["FLEXMetadataKindMethods"]
        CMETHODS["FLEXMetadataKindClassMethods"]
        HIER["FLEXMetadataKindClassHierarchy"]
        PROTOS["FLEXMetadataKindProtocols"]
        OTHER["FLEXMetadataKindOther"]
    end
    
    subgraph "Protocol Implementation"
        PROTOCOL["FLEXRuntimeMetadata"]
        EDITABLE["isEditable"]
        CALLABLE["isCallable"]
        VIEWER["viewerWithTarget:"]
        EDITOR["editorWithTarget:section:"]
        ACCESSORY["suggestedAccessoryTypeWithTarget:"]
    end
    
    KIND --> PROPS
    KIND --> CPROPS
    KIND --> IVARS
    KIND --> METHODS
    KIND --> CMETHODS
    KIND --> HIER
    KIND --> PROTOS
    KIND --> OTHER
    
    EXPLORER --> FILTER
    FILTER --> EXCLUDE
    
    PROPS --> PROTOCOL
    METHODS --> PROTOCOL
    IVARS --> PROTOCOL
    PROTOCOL --> EDITABLE
    PROTOCOL --> CALLABLE
    PROTOCOL --> VIEWER
    PROTOCOL --> EDITOR
    PROTOCOL --> ACCESSORY
```

Each metadata type provides specific implementations for editing capabilities, value display, and navigation actions through the `FLEXRuntimeMetadata` protocol.

Sources: [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h:12-37](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:31-233](), [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h:30-61]()

## Runtime Introspection Integration

The Object Explorer System integrates closely with FLEX's runtime utilities through the `FLEXMirror` system and UIKit helpers:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `FLEXMirror` | Runtime introspection | `reflect:`, `properties`, `methods`, `ivars` |
| `FLEXProperty` | Property metadata | `currentValueWithTarget:`, `isEditable`, `viewerWithTarget:` |
| `FLEXIvar` | Instance variable metadata | `currentValueWithTarget:`, `editorWithTarget:section:` |
| `FLEXMethod` | Method metadata | `isCallable`, `viewerWithTarget:` |
| `FLEXObjectExplorerDefaults` | Settings state | `isEditable`, `wantsDynamicPreviews` |

The system supports both Objective-C and Swift objects through the `FLEXSwiftMirror` integration when available.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorer.m:75-90](), [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m:32-635]()

## User Preferences and Filtering

The Object Explorer System provides extensive filtering and customization options controlled through user defaults:

```mermaid
graph TD
    subgraph "User Preferences"
        HIDE_IVARS["kFLEXDefaultsHidePropertyIvarsKey<br/>Hide Property-Backing Ivars"]
        HIDE_METHODS["kFLEXDefaultsHidePropertyMethodsKey<br/>Hide Property-Backing Methods"]
        HIDE_PRIVATE["kFLEXDefaultsHidePrivateMethodsKey<br/>Hide Private Methods"]
        SHOW_OVERRIDES["kFLEXDefaultsShowMethodOverridesKey<br/>Show Method Overrides"]
        HIDE_PREVIEWS["kFLEXDefaultsHideVariablePreviewsKey<br/>Hide Variable Previews"]
    end
    
    subgraph "Filtering Logic"
        RELOAD["reloadMetadata"]
        UNIQUE["metadataUniquedByName:superclass:kind:skip:"]
        FILTER_IVARS["Filter Property Ivars"]
        FILTER_METHODS["Filter Property Methods"]
        FILTER_PRIVATE["Filter Private Methods"]
    end
    
    subgraph "UI Updates"
        MORE_BUTTON["moreButtonPressed:"]
        ALERT["FLEXAlert Options"]
        TOGGLE["NSUserDefaults+FLEX toggleBoolForKey:"]
        FULL_RELOAD["fullyReloadData"]
    end
    
    HIDE_IVARS --> RELOAD
    HIDE_METHODS --> RELOAD
    HIDE_PRIVATE --> RELOAD
    SHOW_OVERRIDES --> RELOAD
    HIDE_PREVIEWS --> RELOAD
    
    RELOAD --> UNIQUE
    UNIQUE --> FILTER_IVARS
    UNIQUE --> FILTER_METHODS
    UNIQUE --> FILTER_PRIVATE
    
    MORE_BUTTON --> ALERT
    ALERT --> TOGGLE
    TOGGLE --> FULL_RELOAD
```

These preferences allow users to customize what metadata is displayed, with options to hide implementation details like property-backing ivars and methods, private methods, and variable previews.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorer.m:163-321](), [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:298-337]()

---

# Page: Object Explorer Factory

# Object Explorer Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FLEXAPNSViewController.h](Classes/GlobalStateExplorers/FLEXAPNSViewController.h)
- [Classes/GlobalStateExplorers/FLEXAPNSViewController.m](Classes/GlobalStateExplorers/FLEXAPNSViewController.m)
- [Classes/GlobalStateExplorers/FLEXAddressExplorerCoordinator.m](Classes/GlobalStateExplorers/FLEXAddressExplorerCoordinator.m)
- [Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.h](Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.h)
- [Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.m](Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.m)
- [Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.h](Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.h)
- [Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.m](Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.m)
- [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m](Classes/ObjectExplorers/FLEXObjectExplorerFactory.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXWindowShortcuts.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXWindowShortcuts.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXWindowShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXWindowShortcuts.m)

</details>



The Object Explorer Factory serves as the central factory for creating object explorer view controllers and managing specialized sections for different object types. It implements the factory pattern to instantiate appropriately configured `FLEXObjectExplorerViewController` instances based on the type of object being explored, while also serving as a provider of global state entries for common application objects.

For information about the object explorer view controllers themselves, see [Object Explorer System](#3.1). For details about the shortcuts system that the factory integrates with, see [Shortcuts System](#3.3).

## Factory Pattern Implementation

The core responsibility of `FLEXObjectExplorerFactory` is to create object explorer view controllers through its main factory method `explorerViewControllerForObject:`. This method performs intelligent type-based configuration by examining the object's class hierarchy and applying appropriate customizations.

```mermaid
flowchart TD
    A["explorerViewControllerForObject:"] --> B["Check if object is nil"]
    B -->|nil| C["Return nil"]
    B -->|valid| D["Create FLEXShortcutsSection"]
    D --> E["Look up class hierarchy for custom sections"]
    E --> F["Find registered section class"]
    F -->|found| G["Create custom section instance"]
    F -->|not found| H["Use default shortcuts only"]
    G --> I["Check if section replaces default"]
    I -->|replaces| J["Use custom section only"]
    I -->|additional| K["Use both custom and shortcuts"]
    H --> L["Create FLEXObjectExplorerViewController"]
    J --> L
    K --> L
    L --> M["Return configured explorer"]
```

The factory method follows this algorithm:
1. Validates the input object is not nil
2. Creates a default `FLEXShortcutsSection` for the object
3. Traverses the object's class hierarchy to find registered custom sections
4. Determines whether the custom section replaces or augments the default shortcuts
5. Creates and returns a configured `FLEXObjectExplorerViewController`

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:67-109]()

## Section Registration System

The factory maintains a sophisticated registration system that maps class objects to their corresponding section classes. This system uses actual class objects as keys rather than string names to properly differentiate between classes and their metaclasses.

```mermaid
graph LR
    A["classesToRegisteredSections<br/>NSMutableDictionary"] --> B["Class Object Keys"]
    A --> C["Section Class Values"]
    
    B --> D["UIView.class"]
    B --> E["NSArray.class"] 
    B --> F["object_getClass(NSObject.class)"]
    
    C --> G["FLEXViewShortcuts"]
    C --> H["FLEXCollectionContentSection"]
    C --> I["FLEXClassShortcuts"]
    
    D --> G
    E --> H
    F --> I
```

The registration system includes several key features:

**Class-Based Keys**: Uses actual class objects as dictionary keys to avoid confusion between class names and metaclass names [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:32-38]().

**Hierarchy Traversal**: When looking up sections, the factory traverses the class hierarchy using `[cls superclass]` until it finds a registered section or reaches the root [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:84-88]().

**Dynamic Registration**: Provides `registerExplorerSection:forClass:` for runtime registration of custom sections [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:111-113]().

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:27-65](), [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:84-88](), [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:111-113]()

## Global State Integration

The factory implements the `FLEXGlobalsEntry` protocol to serve as a provider of global state entries. This integration allows the factory to create explorers for common application objects accessible from the globals view controller.

```mermaid
graph TD
    A["FLEXGlobalsViewController"] --> B["FLEXObjectExplorerFactory"]
    B --> C["globalsEntryTitle:"]
    B --> D["globalsEntryViewController:"]
    B --> E["globalsEntryRowAction:"]
    
    C --> F["App Delegate<br/>Key Window<br/>Root ViewController<br/>etc."]
    D --> G["explorerViewControllerForObject:<br/>with system objects"]
    E --> H["Special handling for<br/>conditional entries"]
    
    G --> I["UIApplication.sharedApplication"]
    G --> J["NSUserDefaults.standardUserDefaults"]
    G --> K["NSBundle.mainBundle"]
    
    H --> L["Root VC validation<br/>and error handling"]
```

The global state integration provides three main capabilities:

**Entry Titles**: Maps `FLEXGlobalsRow` enum values to user-friendly titles with emoji prefixes [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:117-163]().

**View Controller Creation**: Creates explorer view controllers for system objects like `UIApplication.sharedApplication`, `NSUserDefaults.standardUserDefaults`, etc. [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:165-236]().

**Conditional Row Actions**: Provides special handling for entries that may not always be available, such as the root view controller which requires the app delegate to respond to `window` [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:238-257]().

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:115-257]()

## Class-to-Section Mappings

The factory includes comprehensive default mappings between common Foundation and UIKit classes and their corresponding specialized sections. These mappings are established during class initialization and cover the most frequently explored object types.

| Object Type | Section Class | Purpose |
|-------------|---------------|---------|
| `NSArray`, `NSSet`, `NSDictionary`, `NSOrderedSet` | `FLEXCollectionContentSection` | Collection content browsing |
| `UIView` | `FLEXViewShortcuts` | View-specific shortcuts and properties |
| `UIWindow` | `FLEXWindowShortcuts` | Window-specific functionality |
| `UIViewController` | `FLEXViewControllerShortcuts` | View controller management |
| `UIApplication` | `FLEXUIAppShortcuts` | Application-level operations |
| `UIImage` | `FLEXImageShortcuts` | Image inspection and manipulation |
| `CALayer` | `FLEXLayerShortcuts` | Layer properties and animations |
| `UIColor` | `FLEXColorPreviewSection` | Color visualization |
| `NSUserDefaults` | `FLEXDefaultsContentSection` | User defaults browsing |
| `NSBundle` | `FLEXBundleShortcuts` | Bundle inspection |
| `NSString` | `FLEXNSStringShortcuts` | String-specific operations |
| `NSData` | `FLEXNSDataShortcuts` | Data inspection and export |
| `NSBlock` | `FLEXBlockShortcuts` | Block introspection |
| `NSObject` (metaclass) | `FLEXClassShortcuts` | Class-level exploration |

The mapping system uses preprocessor macros to ensure type safety and clarity:
- `ClassKey(name)`: Creates a key from a class
- `ClassKeyByName(str)`: Creates a key from a class name string  
- `MetaclassKey(meta)`: Creates a key from a metaclass

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:39-64]()

## Architecture Integration

The Object Explorer Factory serves as a central hub connecting multiple systems within FLEX. It bridges the gap between object discovery and object exploration while providing extensibility through its registration system.

```mermaid
graph TB
    subgraph "Factory Core"
        OEF["FLEXObjectExplorerFactory"]
        REG["Section Registration<br/>classesToRegisteredSections"]
    end
    
    subgraph "Input Sources"
        GVC["FLEXGlobalsViewController"]
        APNS["FLEXAPNSViewController"]
        ADDR["FLEXAddressExplorerCoordinator"]
        CUSTOM["Custom Code"]
    end
    
    subgraph "Section Types"
        SS["FLEXShortcutsSection"]
        CCS["FLEXCollectionContentSection"]
        DCS["FLEXDefaultsContentSection"]
        CPS["FLEXColorPreviewSection"]
    end
    
    subgraph "Output"
        OEVC["FLEXObjectExplorerViewController"]
    end
    
    GVC --> OEF
    APNS --> OEF
    ADDR --> OEF
    CUSTOM --> OEF
    
    OEF --> REG
    REG --> SS
    REG --> CCS
    REG --> DCS
    REG --> CPS
    
    OEF --> OEVC
    SS --> OEVC
    CCS --> OEVC
    DCS --> OEVC
    CPS --> OEVC
```

The factory's integration points include:

**Global State Consumers**: `FLEXGlobalsViewController` uses the factory for most system object entries [Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.m:78-99]().

**Specialized Explorers**: Controllers like `FLEXAPNSViewController` use the factory to create explorers for notification objects [Classes/GlobalStateExplorers/FLEXAPNSViewController.m:295-297]().

**Address Exploration**: `FLEXAddressExplorerCoordinator` uses the factory to explore objects at specific memory addresses [Classes/GlobalStateExplorers/FLEXAddressExplorerCoordinator.m:87-88]().

**Extensibility**: The registration system allows for runtime customization and extension of the factory's capabilities.

Sources: [Classes/GlobalStateExplorers/Globals/FLEXGlobalsViewController.m:78-99](), [Classes/GlobalStateExplorers/FLEXAPNSViewController.m:295-297](), [Classes/GlobalStateExplorers/FLEXAddressExplorerCoordinator.m:87-88]()

---

# Page: Shortcuts System

# Shortcuts System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXBlockShortcuts.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXBlockShortcuts.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXBlockShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXBlockShortcuts.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXBundleShortcuts.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXBundleShortcuts.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXClassShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXClassShortcuts.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXLayerShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXLayerShortcuts.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXUIAppShortcuts.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXUIAppShortcuts.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXUIAppShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXUIAppShortcuts.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewControllerShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewControllerShortcuts.m)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.h](Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.h)
- [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.m](Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.m)
- [Classes/Utility/Categories/Private/Cocoa+FLEXShortcuts.h](Classes/Utility/Categories/Private/Cocoa+FLEXShortcuts.h)
- [Classes/Utility/Categories/Private/Cocoa+FLEXShortcuts.m](Classes/Utility/Categories/Private/Cocoa+FLEXShortcuts.m)
- [Example/FLEXample/App/CommitListViewController.m](Example/FLEXample/App/CommitListViewController.m)

</details>



## Purpose and Scope

The shortcuts system provides quick access to commonly used properties, methods, and custom actions for objects in the FLEX object explorer. It creates contextual shortcuts that appear at the top of object exploration views, giving users immediate access to the most relevant metadata and operations for each object type.

For information about the broader object exploration framework, see [Object Explorer System](#3.1). For details on method calling and property editing capabilities accessed through shortcuts, see [Method Calling and Editing](#3.4).

## System Architecture

The shortcuts system follows a factory pattern with specialized subclasses for different object types, integrated with the object explorer's section-based UI framework.

```mermaid
graph TD
    subgraph "Core Components"
        FSS["FLEXShortcutsSection"]
        FSF["FLEXShortcutsFactory"]
        FS["FLEXShortcut Protocol"]
        FAS["FLEXActionShortcut"]
    end
    
    subgraph "Specialized Shortcuts"
        FVS["FLEXViewShortcuts"]
        FVCS["FLEXViewControllerShortcuts"]
        FCS["FLEXClassShortcuts"]
        FLS["FLEXLayerShortcuts"]
        FBS["FLEXBundleShortcuts"]
        FUAS["FLEXUIAppShortcuts"]
        FBLS["FLEXBlockShortcuts"]
    end
    
    subgraph "Registration System"
        FSFD["FLEXShortcutsFactory+Defaults"]
        PROPS["Property Registration"]
        METHODS["Method Registration"]
        IVARS["Ivar Registration"]
    end
    
    subgraph "Integration"
        OE["FLEXObjectExplorer"]
        MS["FLEXMetadataSection"]
        UI["Object Explorer UI"]
    end
    
    FSF --> FSS
    FS --> FSS
    FAS --> FS
    
    FVS --> FSS
    FVCS --> FSS
    FCS --> FSS
    FLS --> FSS
    FBS --> FSS
    FUAS --> FSS
    FBLS --> FSS
    
    FSFD --> FSF
    PROPS --> FSFD
    METHODS --> FSFD
    IVARS --> FSFD
    
    FSS --> OE
    MS --> FSS
    OE --> UI
```

**Shortcuts System Architecture**

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.h](), [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.h](), [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.h]()

## Core Components

### FLEXShortcutsSection

`FLEXShortcutsSection` is the primary UI component that presents shortcuts as a table view section. It manages both static shortcuts (created with titles/subtitles) and dynamic shortcuts (created from `FLEXShortcut` objects).

Key responsibilities:
- Filtering shortcuts based on search text
- Managing subtitle caching for performance
- Configuring table view cells with appropriate accessory types
- Handling row selection and navigation

```mermaid
graph LR
    FSS["FLEXShortcutsSection"] --> ST["Static Titles/Subtitles"]
    FSS --> DS["Dynamic Shortcuts"]
    DS --> FS["FLEXShortcut Objects"]
    FS --> MD["FLEXRuntimeMetadata"]
    MD --> FP["FLEXProperty"]
    MD --> FM["FLEXMethod"] 
    MD --> FI["FLEXIvar"]
```

**FLEXShortcutsSection Data Flow**

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m:35-99]()

### FLEXShortcut Protocol

The `FLEXShortcut` protocol defines the interface for individual shortcut items:

| Method | Purpose |
|--------|---------|
| `titleWith:` | Returns the display title for the shortcut |
| `subtitleWith:` | Returns optional subtitle text |
| `viewerWith:` | Returns view controller to present when selected |
| `didSelectActionWith:` | Returns custom selection action block |
| `accessoryTypeWith:` | Determines cell accessory type |
| `customReuseIdentifierWith:` | Optional custom cell reuse identifier |

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.h:21-37]()

### FLEXShortcut Implementation

The concrete `FLEXShortcut` class provides default behavior for FLEX metadata objects (`FLEXProperty`, `FLEXMethod`, `FLEXIvar`). It automatically determines the metadata kind and delegates to the appropriate metadata object for titles, subtitles, and viewers.

```mermaid
graph TD
    FSI["FLEXShortcut +shortcutFor:"] --> CHECK{"Item Type?"}
    CHECK -->|"FLEXProperty"| PROP["Set metadataKind to Properties"]
    CHECK -->|"FLEXMethod"| METH["Set metadataKind to Methods"] 
    CHECK -->|"FLEXIvar"| IVAR["Set metadataKind to Ivars"]
    CHECK -->|"FLEXShortcut conforming"| RETURN["Return item directly"]
    
    PROP --> DELEGATE["Delegate to metadata object"]
    METH --> DELEGATE
    IVAR --> DELEGATE
```

**FLEXShortcut Creation Flow**

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.m:38-62]()

### FLEXActionShortcut

`FLEXActionShortcut` provides a convenient way to create custom shortcuts with static titles and dynamic behavior through blocks:

```objc
[FLEXActionShortcut title:@"Preview Image"
    subtitle:^NSString *(UIView *view) {
        return !CGRectIsEmpty(view.bounds) ? @"" : @"Unavailable with empty bounds";
    }
    viewer:^UIViewController *(UIView *view) {
        return [FLEXImagePreviewViewController previewForView:view];
    }
    accessoryType:^UITableViewCellAccessoryType(UIView *view) {
        return !CGRectIsEmpty(view.bounds) ? UITableViewCellAccessoryDisclosureIndicator : UITableViewCellAccessoryNone;
    }
]
```

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcut.m:164-254](), [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.m:76-86]()

## Factory Registration System

### FLEXShortcutsFactory

`FLEXShortcutsFactory` manages global registration of shortcuts for specific classes using a fluent API:

```objc
// Register properties and methods for UIView
self.append.properties(@[
    @"frame", @"bounds", @"center", @"transform",
    @"backgroundColor", @"alpha", @"superview", @"subviews"
]).methods(@[
    @"sizeToFit", @"setNeedsLayout", @"removeFromSuperview"
]).forClass(UIView.class);
```

The factory maintains separate buckets for different metadata types:

| Bucket Type | Purpose |
|-------------|---------|
| `cProperties` | Instance properties |
| `cMethods` | Instance methods |
| `cIvars` | Instance variables |
| `mProperties` | Class properties |
| `mMethods` | Class methods |

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m:266-482]()

### Registration Modes

```mermaid
graph LR
    FSF["FLEXShortcutsFactory"] --> APPEND[".append"]
    FSF --> PREPEND[".prepend"] 
    FSF --> REPLACE[".replace"]
    
    APPEND --> ITEMS["Add to end of list"]
    PREPEND --> ITEMS2["Add to beginning of list"]
    REPLACE --> ITEMS3["Replace entire list"]
    
    ITEMS --> TARGET[".forClass(Class)"]
    ITEMS2 --> TARGET
    ITEMS3 --> TARGET
```

**Factory Registration Flow**

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m:340-481]()

### Runtime Property Addition

For classes where `@property` declarations don't create actual runtime properties, the factory can add them dynamically:

```objc
// Add frame property to UIView if not present
FLEXRuntimeUtilityTryAddNonatomicProperty(2, frame, UIView_, CGRect);
```

This enables property editing through the shortcuts system for properties that would otherwise only be accessible as methods.

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.m:55-67]()

## Specialized Shortcut Classes

### Object Type Mapping

```mermaid
graph TD
    OBJ["Object Type"] --> VIEW["UIView"]
    OBJ --> VC["UIViewController"]
    OBJ --> CLS["Class"]
    OBJ --> LAYER["CALayer"]
    OBJ --> APP["UIApplication"]
    OBJ --> BUNDLE["NSBundle"]
    OBJ --> BLOCK["NSBlock"]
    
    VIEW --> FVS["FLEXViewShortcuts"]
    VC --> FVCS["FLEXViewControllerShortcuts"]
    CLS --> FCS["FLEXClassShortcuts"]
    LAYER --> FLS["FLEXLayerShortcuts"] 
    APP --> FUAS["FLEXUIAppShortcuts"]
    BUNDLE --> FBS["FLEXBundleShortcuts"]
    BLOCK --> FBLS["FLEXBlockShortcuts"]
    
    FVS --> FEATURES["Nearest View Controller<br/>Preview Image"]
    FVCS --> FEATURES2["Push View Controller"]
    FCS --> FEATURES3["Find Live Instances<br/>List Subclasses<br/>Explore Bundle"]
    FLS --> FEATURES4["Preview Image"]
    FUAS --> FEATURES5["Open URL"]
    FBS --> FEATURES6["Browse Bundle Directory"]
    FBLS --> FEATURES7["View Method Signature<br/>Block Metadata"]
```

**Specialized Shortcuts by Object Type**

### FLEXViewShortcuts

Provides view-specific actions including finding the nearest view controller and generating image previews:

- **Nearest View Controller**: Uses `viewDelegate` or `_viewControllerForAncestor` private APIs to find associated view controllers
- **Preview Image**: Creates visual snapshots of views for inspection

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewShortcuts.m:52-88]()

### FLEXClassShortcuts  

Offers class-level exploration capabilities:

- **Find Live Instances**: Scans heap for instances of the class
- **List Subclasses**: Shows all subclasses using runtime inspection
- **Explore Bundle**: Navigates to the bundle containing the class

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXClassShortcuts.m:21-59]()

### FLEXViewControllerShortcuts

Provides view controller manipulation:

- **Push View Controller**: Safely pushes view controllers, checking if they're already in use
- Validates view controller state before attempting navigation operations

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXViewControllerShortcuts.m:22-56]()

## Default Shortcuts Registration

### Automatic Registration

The `FLEXShortcutsFactory+Defaults` categories automatically register common shortcuts during `+load` methods for system classes:

| Category | Classes Covered | Key Properties/Methods |
|----------|----------------|----------------------|
| UIApplication | `UIApplication` | `delegate`, `keyWindow`, `windows` |
| Views | `UIView`, `UILabel`, `UIButton`, `UIImageView` | `frame`, `bounds`, `superview`, `subviews` |
| ViewControllers | `UIViewController`, `UIAlertController` | `view`, `title`, `navigationController` |
| Foundation | `NSString`, `NSArray`, `NSDictionary` | `length`, `count`, collection methods |

```mermaid
graph TD
    LOAD["+load Method"] --> REG["Registration Process"]
    REG --> ADD_PROPS["Add Missing Runtime Properties"]
    REG --> APPEND["Append Default Shortcuts"]
    
    ADD_PROPS --> UIVIEW["UIView.frame, .alpha, .bounds"]
    ADD_PROPS --> CONTROL["UIControl.allTargets"]
    ADD_PROPS --> MISC["Various private properties"]
    
    APPEND --> COMMON["Common properties/methods"]
    APPEND --> PLATFORM["Platform-specific shortcuts"]
    APPEND --> VERSION["iOS version-specific features"]
```

**Default Registration Process**

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.m:22-461]()

### Platform and Version Support

The registration system adapts to different iOS versions:

```objc
if (@available(iOS 13, *)) {
    self.append.properties(@[
        @"connectedScenes", @"openSessions", @"supportsMultipleScenes"
    ]).forClass(UIApplication.class);
}
```

This ensures shortcuts remain relevant across iOS versions while taking advantage of newer APIs when available.

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsFactory+Defaults.m:34-38]()

## Integration with Object Explorer

### Section Lifecycle

```mermaid
sequenceDiagram
    participant OE as "FLEXObjectExplorer"
    participant FSS as "FLEXShortcutsSection"
    participant FSF as "FLEXShortcutsFactory"
    participant UI as "Table View"
    
    OE->>FSS: forObject:additionalRows:
    FSS->>FSF: shortcutsForObjectOrClass:
    FSF->>FSF: Look up registered shortcuts
    FSF-->>FSS: Return shortcuts array
    FSS->>FSS: reloadData (generate titles/subtitles)
    FSS->>UI: Configure cells
    
    Note over UI: User interaction
    UI->>FSS: Row selection
    FSS->>FSS: didSelectRowAction: or viewControllerToPushForRow:
```

**Shortcuts Section Lifecycle**

The shortcuts section integrates seamlessly with the object explorer's section-based architecture, appearing as the first section when shortcuts are available for an object type.

Sources: [Classes/ObjectExplorers/Sections/Shortcuts/FLEXShortcutsSection.m:163-203]()

---

# Page: Method Calling and Editing

# Method Calling and Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Editing/FLEXDefaultEditorViewController.h](Classes/Editing/FLEXDefaultEditorViewController.h)
- [Classes/Editing/FLEXDefaultEditorViewController.m](Classes/Editing/FLEXDefaultEditorViewController.m)
- [Classes/Editing/FLEXFieldEditorViewController.h](Classes/Editing/FLEXFieldEditorViewController.h)
- [Classes/Editing/FLEXFieldEditorViewController.m](Classes/Editing/FLEXFieldEditorViewController.m)
- [Classes/Editing/FLEXMethodCallingViewController.m](Classes/Editing/FLEXMethodCallingViewController.m)
- [Classes/Editing/FLEXVariableEditorViewController.h](Classes/Editing/FLEXVariableEditorViewController.h)
- [Classes/Editing/FLEXVariableEditorViewController.m](Classes/Editing/FLEXVariableEditorViewController.m)

</details>



This system provides dynamic runtime editing capabilities for object properties, instance variables, and method invocation. It enables users to modify object state and call methods with custom arguments through a unified UI framework. The system builds upon the runtime introspection capabilities (see [5.1](#5.1)) and integrates with the object exploration system (see [3.1](#3.1)).

## System Architecture

The method calling and editing system is built around a hierarchy of specialized view controllers that handle different types of runtime operations:

### Editor View Controller Hierarchy

```mermaid
graph TD
    VEVC[FLEXVariableEditorViewController<br/>"Base editor controller"]
    FEVC[FLEXFieldEditorViewController<br/>"Property/Ivar editor"]
    MCVC[FLEXMethodCallingViewController<br/>"Method invoker"]
    DEVC[FLEXDefaultEditorViewController<br/>"NSUserDefaults editor"]
    
    VEVC --> FEVC
    VEVC --> MCVC
    VEVC --> DEVC
    
    subgraph "Core Components"
        FEV[FLEXFieldEditorView<br/>"Main UI container"]
        AIV[FLEXArgumentInputView<br/>"Type-specific input"]
        AIVF[FLEXArgumentInputViewFactory<br/>"Input view factory"]
    end
    
    VEVC --> FEV
    FEV --> AIV
    AIVF --> AIV
    
    subgraph "Runtime Integration"
        RU[FLEXRuntimeUtility<br/>"Method calling engine"]
        OEF[FLEXObjectExplorerFactory<br/>"Result exploration"]
    end
    
    MCVC --> RU
    FEVC --> RU
    MCVC --> OEF
    FEVC --> OEF
```

Sources: [Classes/Editing/FLEXVariableEditorViewController.h:1-56](), [Classes/Editing/FLEXFieldEditorViewController.h:1-30](), [Classes/Editing/FLEXMethodCallingViewController.m:1-111](), [Classes/Editing/FLEXDefaultEditorViewController.h:1-21]()

## Base Editor Framework

### FLEXVariableEditorViewController

The `FLEXVariableEditorViewController` serves as the abstract base class for all editing operations. It provides common functionality for target management, UI setup, and keyboard handling:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `target` | Object being edited | Target of edit operations |
| `data` | Operation context | Method, property, or key being modified |
| `commitHandler` | Change callback | Executed when edits are committed |
| `fieldEditorView` | Main UI container | Houses input views and descriptions |
| `actionButton` | Primary action | Triggers set/call operations |

The base class handles keyboard appearance notifications and scroll view management to ensure input fields remain visible during editing [Classes/Editing/FLEXVariableEditorViewController.m:57-80]().

### Field Editor View Integration

```mermaid
graph LR
    VEVC[FLEXVariableEditorViewController]
    FEV[FLEXFieldEditorView]
    ScrollView[UIScrollView]
    
    VEVC --> ScrollView
    ScrollView --> FEV
    
    subgraph "Input Components"
        AIV1[FLEXArgumentInputView]
        AIV2[FLEXArgumentInputView]
        AIVn["..."]
    end
    
    FEV --> AIV1
    FEV --> AIV2
    FEV --> AIVn
    
    subgraph "Keyboard Management"
        KBS[keyboardDidShow]
        KBH[keyboardWillHide]
        ScrollMgmt[Scroll Management]
    end
    
    VEVC --> KBS
    VEVC --> KBH
    KBS --> ScrollMgmt
    KBH --> ScrollMgmt
```

Sources: [Classes/Editing/FLEXVariableEditorViewController.m:82-113](), [Classes/Editing/FLEXVariableEditorViewController.m:57-80]()

## Property and Instance Variable Editing

### FLEXFieldEditorViewController

The `FLEXFieldEditorViewController` specializes in editing object properties and instance variables. It provides both getter and setter functionality with type-appropriate input controls:

#### Factory Methods

```mermaid
graph TD
    Factory[FLEXFieldEditorViewController<br/>Factory Methods]
    
    PropEditor["+target:property:commitHandler:<br/>Property Editor"]
    IvarEditor["+target:ivar:commitHandler:<br/>Ivar Editor"]
    
    Factory --> PropEditor
    Factory --> IvarEditor
    
    subgraph "Configuration"
        PropConfig[Property Configuration]
        IvarConfig[Ivar Configuration]
        TypeConfig[Type Encoding Setup]
        InputConfig[Input View Setup]
    end
    
    PropEditor --> PropConfig
    IvarEditor --> IvarConfig
    PropConfig --> TypeConfig
    IvarConfig --> TypeConfig
    TypeConfig --> InputConfig
```

Sources: [Classes/Editing/FLEXFieldEditorViewController.m:35-47](), [Classes/Editing/FLEXFieldEditorViewController.m:51-85]()

#### Getter and Setter Operations

The field editor provides both read and write access to object fields:

| Operation | Implementation | UI Element |
|-----------|----------------|------------|
| Get Value | `[property getValue:target]` or `[ivar getValue:target]` | Getter Button |
| Set Value | Property setter or direct ivar assignment | Action Button |
| Type Detection | Property attributes or ivar type encoding | Automatic |
| Switch Handling | Immediate setting on toggle | Special case |

The editor handles special cases like boolean switches, which trigger immediate setting without requiring the action button [Classes/Editing/FLEXFieldEditorViewController.m:77-84]().

#### Auxiliary Information Support

The system supports auxiliary metadata through the `FLEXMetadataAuxiliaryInfo` protocol, enabling features like Swift struct field name resolution:

```mermaid
graph LR
    FEVC[FLEXFieldEditorViewController]
    AuxInfo[auxiliaryInfoProvider]
    Labels[Field Labels Dictionary]
    Factory[FLEXArgumentInputViewFactory]
    
    FEVC --> AuxInfo
    AuxInfo --> Labels
    Labels --> Factory
    
    subgraph "Swift Integration"
        StructFields[Swift Struct Fields]
        FieldNames[Runtime Field Names]
    end
    
    Labels --> StructFields
    StructFields --> FieldNames
```

Sources: [Classes/Editing/FLEXFieldEditorViewController.m:129-138](), [Classes/Editing/FLEXFieldEditorViewController.m:21-24]()

## Dynamic Method Invocation

### FLEXMethodCallingViewController

The method calling system enables dynamic invocation of any Objective-C method with runtime argument input:

#### Method Signature Processing

```mermaid
graph TD
    MCVC[FLEXMethodCallingViewController]
    Method[FLEXMethod]
    Runtime[FLEXRuntimeUtility]
    
    MCVC --> Method
    Method --> Runtime
    
    subgraph "Signature Analysis"
        Components[prettyArgumentComponentsForMethod]
        TypeEnc[method_copyArgumentType]
        InputGen[argumentInputViews generation]
    end
    
    Runtime --> Components
    Method --> TypeEnc
    Components --> InputGen
    TypeEnc --> InputGen
    
    subgraph "UI Generation"
        AIVFactory[FLEXArgumentInputViewFactory]
        ArgViews[FLEXArgumentInputView array]
        FieldEditor[FLEXFieldEditorView]
    end
    
    InputGen --> AIVFactory
    AIVFactory --> ArgViews
    ArgViews --> FieldEditor
```

Sources: [Classes/Editing/FLEXMethodCallingViewController.m:53-71](), [Classes/Editing/FLEXMethodCallingViewController.m:40-51]()

#### Method Execution Flow

The method calling process involves argument collection, invocation, and result handling:

1. **Argument Collection**: Input views provide values, with `NSNull` as nil placeholder
2. **Method Invocation**: `FLEXRuntimeUtility performSelector:onObject:withArguments:error:`
3. **Result Processing**: Return values are unwrapped and explored
4. **Error Handling**: Failures display alert dialogs

```mermaid
sequenceDiagram
    participant User
    participant MCVC as "FLEXMethodCallingViewController"
    participant Runtime as "FLEXRuntimeUtility"
    participant Explorer as "FLEXObjectExplorerFactory"
    
    User->>MCVC: actionButtonPressed
    MCVC->>MCVC: Collect arguments from input views
    MCVC->>Runtime: performSelector:onObject:withArguments:error:
    Runtime-->>MCVC: Return value or error
    
    alt Success with return value
        MCVC->>Runtime: potentiallyUnwrapBoxedPointer
        MCVC->>Explorer: explorerViewControllerForObject
        MCVC->>MCVC: Push explorer controller
    else Success with void/nil
        MCVC->>MCVC: exploreObjectOrPopViewController
    else Error
        MCVC->>MCVC: Show error alert
    end
```

Sources: [Classes/Editing/FLEXMethodCallingViewController.m:73-104]()

## NSUserDefaults Integration

### FLEXDefaultEditorViewController

The defaults editor provides specialized functionality for modifying `NSUserDefaults` values:

| Feature | Implementation | Behavior |
|---------|----------------|----------|
| Value Detection | `[defaults objectForKey:key]` | Current value retrieval |
| Type Inference | `FLEXEncodeObject(currentValue)` | Dynamic type encoding |
| Set Operation | `[defaults setObject:value forKey:key]` | Value assignment |
| Remove Operation | `[defaults removeObjectForKey:key]` | Nil value handling |
| Persistence | `[defaults synchronize]` | Immediate persistence |

The editor includes validation through `canEditDefaultWithValue:` to ensure only supported types are editable [Classes/Editing/FLEXDefaultEditorViewController.m:73-78]().

## Type System Integration

### Argument Input View Factory

The editing system relies heavily on the argument input view factory (see [5.3](#5.3)) for creating appropriate input controls:

```mermaid
graph LR
    TypeEnc[Type Encoding]
    Factory[FLEXArgumentInputViewFactory]
    
    subgraph "Input View Types"
        Text[Text Input]
        Number[Number Input]
        Switch[Boolean Switch]
        Color[Color Picker]
        Font[Font Picker]
        Custom[Custom Types]
    end
    
    TypeEnc --> Factory
    Factory --> Text
    Factory --> Number
    Factory --> Switch
    Factory --> Color
    Factory --> Font
    Factory --> Custom
    
    subgraph "Validation"
        CanEdit[canEditFieldWithTypeEncoding]
        TypeCheck[Type Compatibility]
    end
    
    Factory --> CanEdit
    CanEdit --> TypeCheck
```

Sources: [Classes/Editing/FLEXFieldEditorViewController.m:71-74](), [Classes/Editing/FLEXMethodCallingViewController.m:61-62](), [Classes/Editing/FLEXDefaultEditorViewController.m:44-47]()

## Error Handling and Validation

The editing system implements comprehensive error handling across all operations:

### Runtime Safety

| Validation Type | Implementation | Purpose |
|----------------|----------------|---------|
| Method Compatibility | `method.isInstanceMethod == !object_isClass(target)` | Instance/class method validation |
| Property Readability | Getter availability check | Read operation safety |
| Property Writability | Setter availability check | Write operation safety |
| Type Compatibility | Input view factory validation | Type safety |
| Runtime Errors | Error parameter in runtime calls | Exception handling |

### User Feedback

All editing operations provide immediate feedback through:
- Error alerts for failed operations [Classes/Editing/FLEXMethodCallingViewController.m:94-96]()
- Navigation changes for successful operations
- Input view updates for current values
- Return value exploration for method calls

Sources: [Classes/Editing/FLEXMethodCallingViewController.m:28-29](), [Classes/Editing/FLEXFieldEditorViewController.m:87-113](), [Classes/Editing/FLEXDefaultEditorViewController.m:53-71]()

---

# Page: Network Monitoring

# Network Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Network/FLEXMITMDataSource.h](Classes/Network/FLEXMITMDataSource.h)
- [Classes/Network/FLEXMITMDataSource.m](Classes/Network/FLEXMITMDataSource.m)
- [Classes/Network/FLEXNetworkMITMViewController.h](Classes/Network/FLEXNetworkMITMViewController.h)
- [Classes/Network/FLEXNetworkMITMViewController.m](Classes/Network/FLEXNetworkMITMViewController.m)
- [Classes/Network/FLEXNetworkRecorder.h](Classes/Network/FLEXNetworkRecorder.h)
- [Classes/Network/FLEXNetworkRecorder.m](Classes/Network/FLEXNetworkRecorder.m)
- [Classes/Network/FLEXNetworkTransaction.h](Classes/Network/FLEXNetworkTransaction.h)
- [Classes/Network/FLEXNetworkTransaction.m](Classes/Network/FLEXNetworkTransaction.m)
- [Classes/Network/PonyDebugger/FLEXNetworkObserver.m](Classes/Network/PonyDebugger/FLEXNetworkObserver.m)

</details>



The Network Monitoring system provides comprehensive interception, recording, and visualization of network activity within iOS applications. It captures HTTP/HTTPS requests, WebSocket messages, and Firebase operations, presenting them in a debugging interface for inspection and analysis.

For information about the main UI controller that hosts the network monitoring interface, see [Explorer View Controller](#2.2). For details about the underlying runtime inspection capabilities that enable method swizzling, see [Runtime Utilities](#5.1).

## System Architecture

The Network Monitoring system operates through a layered architecture consisting of interception, data management, and presentation layers:

```mermaid
graph TB
    subgraph "Interception Layer"
        NO["`FLEXNetworkObserver`<br/>Method Swizzling"]
        HOOKS["`Runtime Hooks`<br/>NSURLSession/NSURLConnection/Firebase"]
    end
    
    subgraph "Data Management Layer"
        NR["`FLEXNetworkRecorder`<br/>Transaction Storage"]
        CACHE["`OSCache`<br/>Response Cache"]
        HTTP["`FLEXHTTPTransaction`"]
        WS["`FLEXWebsocketTransaction`"]
        FB["`FLEXFirebaseTransaction`"]
    end
    
    subgraph "Presentation Layer"
        MITM["`FLEXNetworkMITMViewController`<br/>Main Interface"]
        DS["`FLEXMITMDataSource`<br/>Data Source"]
        DETAIL["`FLEXHTTPTransactionDetailController`<br/>Transaction Details"]
    end
    
    subgraph "Configuration Layer"
        SETTINGS["`FLEXNetworkSettingsController`<br/>User Settings"]
        DEFAULTS["`NSUserDefaults+FLEX`<br/>Persistence"]
    end
    
    NO --> HOOKS
    HOOKS --> NR
    NR --> HTTP
    NR --> WS
    NR --> FB
    NR --> CACHE
    
    NR --> DS
    DS --> MITM
    MITM --> DETAIL
    
    SETTINGS --> NO
    SETTINGS --> NR
    SETTINGS --> DEFAULTS
    
    NO --> DEFAULTS
```

**Sources:** [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:18-31](), [Classes/Network/FLEXNetworkRecorder.m:31-41](), [Classes/Network/FLEXNetworkMITMViewController.m:35-46]()

## Core Components

### FLEXNetworkObserver

The `FLEXNetworkObserver` class serves as the central interception mechanism, using runtime method swizzling to hook into various networking APIs. It operates as a singleton and manages the global state of network monitoring.

```mermaid
graph LR
    subgraph "Target APIs"
        NSURL["`NSURLSession`<br/>NSURLConnection"]
        FIREBASE["`Firebase APIs`<br/>FIRDocumentReference<br/>FIRQuery"]
        WS["`WebSocket APIs`<br/>NSURLSessionWebSocketTask"]
    end
    
    subgraph "FLEXNetworkObserver"
        ENABLE["`setEnabled:`<br/>Global Toggle"]
        HOOKS["`setNetworkMonitorHooks`<br/>Swizzling Setup"]
        DELEGATE["`Delegate Method Hooks`<br/>Connection Callbacks"]
    end
    
    ENABLE --> HOOKS
    HOOKS --> NSURL
    HOOKS --> FIREBASE
    HOOKS --> WS
    NSURL --> DELEGATE
    FIREBASE --> DELEGATE
    WS --> DELEGATE
```

Key responsibilities include:
- **Global Enable/Disable**: Controls network monitoring via `setEnabled:` [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:98-112]()
- **Method Swizzling**: Injects hooks into networking delegate methods [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:468-557]()
- **Firebase Integration**: Specifically handles Firebase Firestore operations [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:410-466]()
- **Callback Delegation**: Routes intercepted data to `FLEXNetworkRecorder`

**Sources:** [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:94-140](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:402-408]()

### FLEXNetworkRecorder

The `FLEXNetworkRecorder` manages the storage and retrieval of network transactions. It maintains separate collections for different transaction types and provides a caching mechanism for response data.

```mermaid
graph TB
    subgraph "Transaction Storage"
        HTTP_ARRAY["`orderedHTTPTransactions`<br/>NSMutableArray<FLEXHTTPTransaction>"]
        WS_ARRAY["`orderedWSTransactions`<br/>NSMutableArray<FLEXWebsocketTransaction>"]
        FB_ARRAY["`orderedFirebaseTransactions`<br/>NSMutableArray<FLEXFirebaseTransaction>"]
        REQUEST_MAP["`requestIDsToTransactions`<br/>NSMutableDictionary"]
    end
    
    subgraph "Data Management"
        CACHE["`restCache`<br/>OSCache"]
        QUEUE["`queue`<br/>Serial Dispatch Queue"]
        DENYLIST["`hostDenylist`<br/>NSMutableArray"]
    end
    
    HTTP_ARRAY --> REQUEST_MAP
    WS_ARRAY --> REQUEST_MAP
    FB_ARRAY --> REQUEST_MAP
    
    REQUEST_MAP --> QUEUE
    CACHE --> QUEUE
    DENYLIST --> QUEUE
```

Key features:
- **Transaction Collections**: Separate arrays for HTTP, WebSocket, and Firebase transactions [Classes/Network/FLEXNetworkRecorder.m:34-36]()
- **Response Caching**: Configurable cache with memory pressure handling [Classes/Network/FLEXNetworkRecorder.m:47-54]()
- **Thread Safety**: All operations performed on a serial queue [Classes/Network/FLEXNetworkRecorder.m:62-63]()
- **Host Filtering**: Denylist functionality to exclude specific hosts [Classes/Network/FLEXNetworkRecorder.m:60]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:31-67](), [Classes/Network/FLEXNetworkRecorder.h:26-44]()

## Network Interception Flow

The network interception process follows a consistent pattern across different networking APIs:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Hook as "Swizzled Method"
    participant Observer as "FLEXNetworkObserver"
    participant Recorder as "FLEXNetworkRecorder"
    participant Original as "Original Method"
    
    App->>Hook: Network API Call
    Hook->>Observer: Extract Request Data
    Observer->>Recorder: Record Transaction Start
    Hook->>Original: Forward to Original Implementation
    Original-->>Hook: Network Response/Error
    Hook->>Observer: Extract Response Data
    Observer->>Recorder: Update Transaction
    Hook-->>App: Return Result
```

### HTTP Request Lifecycle

1. **Request Initiation**: When `NSURLSession` or `NSURLConnection` methods are called, swizzled implementations intercept the call [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:696-763]()

2. **Transaction Creation**: A new `FLEXHTTPTransaction` is created with a unique request ID [Classes/Network/FLEXNetworkRecorder.m:181-205]()

3. **Response Handling**: Delegate callbacks update the transaction with response data, timing information, and completion status [Classes/Network/FLEXNetworkRecorder.m:207-296]()

4. **Data Caching**: Response bodies are cached based on configurable size limits and content type filtering [Classes/Network/FLEXNetworkRecorder.m:249-260]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:179-323](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:147-172]()

### WebSocket Message Handling

WebSocket messages are captured at both send and receive points:

```mermaid
graph LR
    subgraph "WebSocket Interception"
        SEND["`sendMessage`<br/>Outgoing Hook"]
        RECEIVE["`receiveMessage`<br/>Incoming Hook"]
        COMPLETION["`sendCompletion`<br/>Result Hook"]
    end
    
    subgraph "Transaction Creation"
        OUT_TX["`FLEXWebsocketTransaction`<br/>Outgoing"]
        IN_TX["`FLEXWebsocketTransaction`<br/>Incoming"]
    end
    
    SEND --> OUT_TX
    RECEIVE --> IN_TX
    COMPLETION --> OUT_TX
```

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:325-359](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:548-556]()

## Transaction Data Models

The system uses a hierarchy of transaction classes to represent different types of network activity:

```mermaid
classDiagram
    class FLEXNetworkTransaction {
        +NSDate startTime
        +FLEXNetworkTransactionState state
        +NSError error
        +int64_t receivedDataLength
        +UIImage thumbnail
        +matchesQuery(NSString) bool
    }
    
    class FLEXURLTransaction {
        +NSURLRequest request
        +NSArray details
        +NSString copyString
    }
    
    class FLEXHTTPTransaction {
        +NSString requestID
        +NSURLResponse response
        +NSTimeInterval latency
        +NSTimeInterval duration
        +NSData cachedRequestBody
    }
    
    class FLEXWebsocketTransaction {
        +NSURLSessionWebSocketMessage message
        +FLEXWebsocketMessageDirection direction
        +int64_t dataLength
    }
    
    class FLEXFirebaseTransaction {
        +FLEXFIRRequestType requestType
        +id initiator
        +NSArray documents
        +NSString path
    }
    
    FLEXNetworkTransaction <|-- FLEXURLTransaction
    FLEXNetworkTransaction <|-- FLEXFirebaseTransaction
    FLEXURLTransaction <|-- FLEXHTTPTransaction
    FLEXURLTransaction <|-- FLEXWebsocketTransaction
```

Each transaction type provides specialized properties and display logic:

- **FLEXHTTPTransaction**: Includes timing data, response caching, and HTTP-specific details [Classes/Network/FLEXNetworkTransaction.h:82-96]()
- **FLEXWebsocketTransaction**: Tracks message direction and data length [Classes/Network/FLEXNetworkTransaction.h:99-116]()
- **FLEXFirebaseTransaction**: Handles Firebase-specific operations and document data [Classes/Network/FLEXNetworkTransaction.h:144-178]()

**Sources:** [Classes/Network/FLEXNetworkTransaction.h:26-67](), [Classes/Network/FLEXNetworkTransaction.m:14-70]()

## User Interface Components

### FLEXNetworkMITMViewController

The main interface provides a tabbed view for different transaction types with search and filtering capabilities:

```mermaid
graph TB
    subgraph "UI Components"
        SEARCH["`UISearchController`<br/>Search & Filter"]
        SCOPE["`Scope Bar`<br/>REST/WebSocket/Firebase"]
        TABLE["`UITableView`<br/>Transaction List"]
        TOOLBAR["`Toolbar`<br/>Settings & Clear"]
    end
    
    subgraph "Data Sources"
        HTTP_DS["`HTTPDataSource`<br/>FLEXMITMDataSource"]
        WS_DS["`websocketDataSource`<br/>FLEXMITMDataSource"]
        FB_DS["`firebaseDataSource`<br/>FLEXMITMDataSource"]
    end
    
    SCOPE --> HTTP_DS
    SCOPE --> WS_DS
    SCOPE --> FB_DS
    
    HTTP_DS --> TABLE
    WS_DS --> TABLE
    FB_DS --> TABLE
    
    SEARCH --> HTTP_DS
    SEARCH --> WS_DS
    SEARCH --> FB_DS
```

Key features:
- **Multi-Mode Display**: Supports REST, WebSocket, and Firebase transaction types [Classes/Network/FLEXNetworkMITMViewController.m:29-33]()
- **Real-time Updates**: Automatically refreshes as new transactions are recorded [Classes/Network/FLEXNetworkMITMViewController.m:356-426]()
- **Search and Filtering**: Full-text search across transaction data [Classes/Network/FLEXNetworkMITMViewController.m:610-620]()
- **Context Actions**: Copy URLs and host exclusion via context menus [Classes/Network/FLEXNetworkMITMViewController.m:548-590]()

**Sources:** [Classes/Network/FLEXNetworkMITMViewController.m:57-110](), [Classes/Network/FLEXNetworkMITMViewController.m:261-282]()

### FLEXMITMDataSource

The `FLEXMITMDataSource` manages data presentation for the table view, including filtering and background processing:

```mermaid
graph LR
    subgraph "Data Provider"
        PROVIDER["`dataProvider`<br/>Block returning transactions"]
    end
    
    subgraph "Data Processing"
        ALL["`allTransactions`<br/>Complete Dataset"]
        FILTERED["`filteredTransactions`<br/>Search Results"]
        BYTES["`bytesReceived`<br/>Computed Totals"]
    end
    
    subgraph "Background Processing"
        BG_QUEUE["`Background Queue`<br/>Filter Processing"]
        MAIN_QUEUE["`Main Queue`<br/>UI Updates"]
    end
    
    PROVIDER --> ALL
    ALL --> BG_QUEUE
    BG_QUEUE --> FILTERED
    FILTERED --> MAIN_QUEUE
    FILTERED --> BYTES
```

**Sources:** [Classes/Network/FLEXMITMDataSource.h:12-31](), [Classes/Network/FLEXMITMDataSource.m:36-60]()

## Configuration and Settings

Network monitoring behavior can be configured through `FLEXNetworkSettingsController` and persisted via `NSUserDefaults+FLEX` extensions:

- **Global Enable/Disable**: Toggle network monitoring on/off [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:98-116]()
- **Response Cache Limits**: Configure maximum cache size for response data [Classes/Network/FLEXNetworkRecorder.m:81-91]()
- **Host Filtering**: Exclude specific hosts from monitoring [Classes/Network/FLEXNetworkRecorder.m:158-177]()
- **Media Response Caching**: Control caching of image/video/audio responses [Classes/Network/FLEXNetworkRecorder.h:34-36]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.h:31-44](), [Classes/Network/FLEXNetworkMITMViewController.m:150-160]()

---

# Page: Network Observer and Recorder

# Network Observer and Recorder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Network/FLEXMITMDataSource.h](Classes/Network/FLEXMITMDataSource.h)
- [Classes/Network/FLEXMITMDataSource.m](Classes/Network/FLEXMITMDataSource.m)
- [Classes/Network/FLEXNetworkMITMViewController.h](Classes/Network/FLEXNetworkMITMViewController.h)
- [Classes/Network/FLEXNetworkMITMViewController.m](Classes/Network/FLEXNetworkMITMViewController.m)
- [Classes/Network/FLEXNetworkRecorder.h](Classes/Network/FLEXNetworkRecorder.h)
- [Classes/Network/FLEXNetworkRecorder.m](Classes/Network/FLEXNetworkRecorder.m)
- [Classes/Network/FLEXNetworkTransaction.h](Classes/Network/FLEXNetworkTransaction.h)
- [Classes/Network/FLEXNetworkTransaction.m](Classes/Network/FLEXNetworkTransaction.m)
- [Classes/Network/PonyDebugger/FLEXNetworkObserver.m](Classes/Network/PonyDebugger/FLEXNetworkObserver.m)

</details>



The Network Observer and Recorder system provides comprehensive network monitoring capabilities for FLEX by intercepting, recording, and displaying network requests across multiple protocols including HTTP/REST, WebSockets, and Firebase Firestore operations. This system uses runtime method swizzling to transparently capture network activity without requiring application code changes.

For information about the user interface and configuration options for network monitoring, see [Network Configuration](#4.2).

## Architecture Overview

The network monitoring system consists of three primary layers: interception, recording, and presentation. The `FLEXNetworkObserver` handles method swizzling to intercept network calls, `FLEXNetworkRecorder` manages transaction storage and caching, and the UI layer provides visualization and interaction capabilities.

### Core System Architecture

```mermaid
graph TD
    subgraph "Interception Layer"
        NO["FLEXNetworkObserver"]
        HOOKS["Method Swizzling Hooks"]
        NSURL["NSURLSession/NSURLConnection"]
        FIREBASE["Firebase Firestore"]
        WS["WebSocket Tasks"]
    end
    
    subgraph "Recording Layer" 
        NR["FLEXNetworkRecorder"]
        HTTP_TX["FLEXHTTPTransaction"]
        WS_TX["FLEXWebsocketTransaction"] 
        FIR_TX["FLEXFirebaseTransaction"]
        CACHE["OSCache (Response Storage)"]
    end
    
    subgraph "Presentation Layer"
        MITM["FLEXNetworkMITMViewController"]
        DS["FLEXMITMDataSource"]
        DETAIL["Transaction Detail Controllers"]
    end
    
    NO --> HOOKS
    HOOKS --> NSURL
    HOOKS --> FIREBASE  
    HOOKS --> WS
    
    NO --> NR
    NR --> HTTP_TX
    NR --> WS_TX
    NR --> FIR_TX
    NR --> CACHE
    
    NR --> MITM
    MITM --> DS
    MITM --> DETAIL
```

Sources: [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:94-508](), [Classes/Network/FLEXNetworkRecorder.m:42-77](), [Classes/Network/FLEXNetworkMITMViewController.m:35-47]()

## Network Interception Implementation

The `FLEXNetworkObserver` uses Objective-C runtime method swizzling to intercept network calls at multiple API levels. The interception is implemented lazily and protected by dispatch_once to ensure thread safety and prevent duplicate swizzling.

### Method Swizzling Targets

```mermaid
graph TD
    subgraph "NSURLConnection API"
        CONN_DELEGATE["NSURLConnectionDelegate Methods"]
        CONN_CANCEL["NSURLConnection -cancel"]
        CONN_ASYNC["sendAsynchronousRequest:queue:completionHandler:"]
        CONN_SYNC["sendSynchronousRequest:returningResponse:error:"]
    end
    
    subgraph "NSURLSession API"
        SESS_DELEGATE["NSURLSessionDelegate Methods"] 
        SESS_RESUME["NSURLSessionTask -resume"]
        SESS_DATA["Data Task Methods"]
        SESS_DOWNLOAD["Download Task Methods"]
    end
    
    subgraph "Firebase Firestore API"
        FIR_READ["getDocumentWithCompletion:"]
        FIR_QUERY["getDocumentsWithCompletion:"]
        FIR_WRITE["setData:merge:completion:"]
        FIR_UPDATE["updateData:completion:"]
        FIR_DELETE["deleteDocumentWithCompletion:"]
    end
    
    subgraph "WebSocket API"
        WS_SEND["sendMessage:completionHandler:"]
        WS_RECEIVE["receiveMessageWithCompletionHandler:"]
    end
    
    OBSERVER["FLEXNetworkObserver"] --> CONN_DELEGATE
    OBSERVER --> CONN_CANCEL
    OBSERVER --> CONN_ASYNC
    OBSERVER --> CONN_SYNC
    OBSERVER --> SESS_DELEGATE
    OBSERVER --> SESS_RESUME
    OBSERVER --> SESS_DATA
    OBSERVER --> SESS_DOWNLOAD
    OBSERVER --> FIR_READ
    OBSERVER --> FIR_QUERY
    OBSERVER --> FIR_WRITE
    OBSERVER --> FIR_UPDATE
    OBSERVER --> FIR_DELETE
    OBSERVER --> WS_SEND
    OBSERVER --> WS_RECEIVE
```

The observer performs runtime class enumeration to identify all classes implementing network delegate methods, then swizzles those implementations to inject monitoring code:

```mermaid
graph LR
    ENUM["objc_getClassList()"] --> METHODS["class_copyMethodList()"]
    METHODS --> MATCH["Match Target Selectors"]
    MATCH --> INJECT["injectIntoDelegateClass:"]
    INJECT --> SWIZZLE["Method Exchange"]
```

Sources: [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:468-557](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:559-580]()

## Transaction Recording Flow

The `FLEXNetworkRecorder` manages the lifecycle of network transactions from initiation to completion. Each transaction type follows a specific recording pattern with unique identifiers and state management.

### HTTP Transaction Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Observer as "FLEXNetworkObserver"
    participant Recorder as "FLEXNetworkRecorder" 
    participant Transaction as "FLEXHTTPTransaction"
    
    App->>Observer: Network request initiated
    Observer->>Recorder: recordRequestWillBeSentWithRequestID:request:redirectResponse:
    Recorder->>Transaction: Create FLEXHTTPTransaction
    Recorder->>Recorder: Store in orderedHTTPTransactions
    
    App->>Observer: Response received
    Observer->>Recorder: recordResponseReceivedWithRequestID:response:
    Recorder->>Transaction: Update response, state, latency
    
    App->>Observer: Data chunks received
    Observer->>Recorder: recordDataReceivedWithRequestID:dataLength:
    Recorder->>Transaction: Update receivedDataLength
    
    App->>Observer: Request completed/failed
    Observer->>Recorder: recordLoadingFinishedWithRequestID:responseBody: OR recordLoadingFailedWithRequestID:error:
    Recorder->>Transaction: Update state, duration, cache response
```

Sources: [Classes/Network/FLEXNetworkRecorder.m:181-323](), [Classes/Network/FLEXNetworkObserver.m:696-764]()

### Duplicate Detection and State Management

The observer implements sophisticated duplicate detection to prevent multiple recordings when delegate method implementations call superclass implementations that are also swizzled:

```mermaid
graph TD
    CALL["Delegate Method Called"] --> CHECK{"objc_getAssociatedObject(object, selector)"}
    CHECK -->|"nil"| SNIFF["Execute Sniffing Block"]
    CHECK -->|"exists"| SKIP["Skip Sniffing, Call Original"]
    SNIFF --> MARK["objc_setAssociatedObject(object, selector, @YES)"]
    MARK --> ORIG["Call Original Implementation"]
    ORIG --> UNMARK["objc_setAssociatedObject(object, selector, nil)"]
    SKIP --> ORIG
```

Sources: [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:147-172]()

## Data Storage and Caching

The recorder maintains separate collections for different transaction types and implements response body caching with configurable size limits and automatic purging under memory pressure.

### Storage Architecture

```mermaid
graph TD
    subgraph "FLEXNetworkRecorder Storage"
        HTTP_ARRAY["orderedHTTPTransactions<br/>NSMutableArray<FLEXHTTPTransaction>"]
        WS_ARRAY["orderedWSTransactions<br/>NSMutableArray<FLEXWebsocketTransaction>"]  
        FIR_ARRAY["orderedFirebaseTransactions<br/>NSMutableArray<FLEXFirebaseTransaction>"]
        ID_MAP["requestIDsToTransactions<br/>NSMutableDictionary<NSString, FLEXNetworkTransaction>"]
        CACHE["restCache<br/>OSCache"]
    end
    
    subgraph "Cache Management"
        LIMIT["totalCostLimit<br/>(25MB default)"]
        PURGE["Automatic Purge<br/>(Memory Pressure)"]
        FILTER["MIME Type Filtering<br/>(shouldCacheMediaResponses)"]
    end
    
    HTTP_ARRAY --> ID_MAP
    WS_ARRAY --> ID_MAP  
    FIR_ARRAY --> ID_MAP
    ID_MAP --> CACHE
    CACHE --> LIMIT
    CACHE --> PURGE
    CACHE --> FILTER
```

The caching system selectively stores response bodies based on content type and size constraints:

- Images, audio, and video are excluded unless `shouldCacheMediaResponses` is enabled
- Response bodies are stored with their byte length as the cache cost
- Cache automatically purges under memory pressure via `OSCache`
- Thumbnail generation occurs asynchronously for image responses

Sources: [Classes/Network/FLEXNetworkRecorder.m:31-91](), [Classes/Network/FLEXNetworkRecorder.m:237-295]()

## Firebase Firestore Integration  

The system provides comprehensive monitoring of Firebase Firestore operations through method swizzling of Firestore SDK classes. Each operation type is tracked with specific metadata and completion handling.

### Firebase Method Interception

```mermaid
graph TD
    subgraph "Firestore Read Operations"
        DOC_GET["FIRDocumentReference<br/>getDocumentWithCompletion:"]
        QUERY_GET["FIRQuery<br/>getDocumentsWithCompletion:"]
    end
    
    subgraph "Firestore Write Operations"  
        DOC_SET["FIRDocumentReference<br/>setData:merge:completion:"]
        DOC_SET_FIELDS["FIRDocumentReference<br/>setData:mergeFields:completion:"]
        DOC_UPDATE["FIRDocumentReference<br/>updateData:completion:"]
        DOC_DELETE["FIRDocumentReference<br/>deleteDocumentWithCompletion:"]
        COLL_ADD["FIRCollectionReference<br/>addDocumentWithData:completion:"]
    end
    
    subgraph "Transaction Recording"
        FIR_TX["FLEXFirebaseTransaction"]
        RECORDER["FLEXNetworkRecorder"]
    end
    
    DOC_GET --> FIR_TX
    QUERY_GET --> FIR_TX
    DOC_SET --> FIR_TX
    DOC_SET_FIELDS --> FIR_TX
    DOC_UPDATE --> FIR_TX
    DOC_DELETE --> FIR_TX
    COLL_ADD --> FIR_TX
    FIR_TX --> RECORDER
```

Each Firebase operation generates a unique transaction ID and hooks the completion handler to record results, errors, and retrieved document data.

Sources: [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:227-466](), [Classes/Network/FLEXNetworkRecorder.m:361-484]()

## WebSocket Monitoring

WebSocket message monitoring captures both outgoing and incoming messages with direction tracking, error handling, and data length calculation for different message types.

### WebSocket Transaction Flow

```mermaid
sequenceDiagram
    participant App as "WebSocket Code"
    participant Task as "NSURLSessionWebSocketTask"
    participant Observer as "FLEXNetworkObserver"
    participant Recorder as "FLEXNetworkRecorder"
    
    App->>Task: sendMessage:completionHandler:
    Task->>Observer: Swizzled sendMessage (hook)
    Observer->>Recorder: recordWebsocketMessageSend:task:
    Recorder->>Recorder: Create FLEXWebsocketTransaction (outgoing)
    
    Note over Task: Message send completion
    Task->>Observer: Completion handler called
    Observer->>Recorder: recordWebsocketMessageSendCompletion:error:
    Recorder->>Recorder: Update transaction state/error
    
    Note over App: Receiving messages
    App->>Task: receiveMessageWithCompletionHandler:
    Task->>Observer: Swizzled receive (hook)
    Observer->>Recorder: recordWebsocketMessageReceived:task:
    Recorder->>Recorder: Create FLEXWebsocketTransaction (incoming)
```

Sources: [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:548-556](), [Classes/Network/FLEXNetworkRecorder.m:325-359]()

## Presentation Layer Integration

The UI layer uses a data source abstraction to manage filtering, searching, and display of different transaction types through a unified interface.

### Data Source Architecture

```mermaid
graph TD
    subgraph "Data Source Layer"
        HTTP_DS["FLEXMITMDataSource<FLEXHTTPTransaction>"]
        WS_DS["FLEXMITMDataSource<FLEXWebsocketTransaction>"]
        FIR_DS["FLEXMITMDataSource<FLEXFirebaseTransaction>"]
    end
    
    subgraph "UI Controller"
        MITM["FLEXNetworkMITMViewController"]
        SCOPE_BAR["Search Scope Selection"]
        FILTER["Search Text Filtering"]
    end
    
    subgraph "Data Providers"
        RECORDER["FLEXNetworkRecorder"]
        HTTP_TRANS["HTTPTransactions"]
        WS_TRANS["websocketTransactions"] 
        FIR_TRANS["firebaseTransactions"]
    end
    
    RECORDER --> HTTP_TRANS
    RECORDER --> WS_TRANS
    RECORDER --> FIR_TRANS
    
    HTTP_TRANS --> HTTP_DS
    WS_TRANS --> WS_DS
    FIR_TRANS --> FIR_DS
    
    HTTP_DS --> MITM
    WS_DS --> MITM
    FIR_DS --> MITM
    
    MITM --> SCOPE_BAR
    MITM --> FILTER
```

The presentation layer dynamically shows/hides scope buttons based on API availability (Firebase, WebSockets) and maintains separate filtered datasets for each transaction type.

Sources: [Classes/Network/FLEXNetworkMITMViewController.m:65-86](), [Classes/Network/FLEXMITMDataSource.m:17-60]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Manager/FLEXManager+Networking.h](Classes/Manager/FLEXManager+Networking.h)
- [Classes/Manager/FLEXManager+Networking.m](Classes/Manager/FLEXManager+Networking.m)
- [Classes/Network/FLEXNetworkSettingsController.h](Classes/Network/FLEXNetworkSettingsController.h)
- [Classes/Network/FLEXNetworkSettingsController.m](Classes/Network/FLEXNetworkSettingsController.m)
- [Classes/Utility/Categories/NSUserDefaults+FLEX.h](Classes/Utility/Categories/NSUserDefaults+FLEX.h)
- [Classes/Utility/Categories/NSUserDefaults+FLEX.m](Classes/Utility/Categories/NSUserDefaults+FLEX.m)

</details>



This document covers the configuration system for FLEX's network monitoring capabilities, including persistent settings storage, user interface controls, and programmatic configuration APIs. The configuration system manages network observer settings, response caching options, host filtering, and custom content viewers.

For information about the core network interception and recording functionality, see [Network Observer and Recorder](#4.1).

## Configuration Storage Architecture

The network configuration system uses `NSUserDefaults` with custom extensions to persist settings across app launches. The system stores both simple boolean/numeric preferences and complex data structures like host denylists.

```mermaid
graph TB
    subgraph "Persistent Storage"
        UD["NSUserDefaults+FLEX"]
        PF["Preferences Plist Files"]
        DL["Host Denylist File"]
    end
    
    subgraph "Configuration Keys"
        NEK["kFLEXDefaultsNetworkObserverEnabledKey"]
        NMK["kFLEXDefaultsNetworkObserverLastModeKey"] 
        HDK["kFLEXDefaultsNetworkHostDenylistKey"]
        JVK["kFLEXDefaultsRegisterJSONExplorerKey"]
    end
    
    subgraph "Access Methods"
        FNEO["flex_networkObserverEnabled"]
        FLNM["flex_lastNetworkObserverMode"]
        FNHD["flex_networkHostDenylist"]
        FRJV["flex_registerDictionaryJSONViewerOnLaunch"]
    end
    
    UD --> NEK
    UD --> NMK
    UD --> HDK
    UD --> JVK
    
    NEK --> FNEO
    NMK --> FLNM
    HDK --> FNHD
    JVK --> FRJV
    
    FNHD --> DL
    FNEO --> PF
    FLNM --> PF
    FRJV --> PF
```

*Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.h:18-40](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:18-23](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:68-103]()*

## Settings UI Controller

The `FLEXNetworkSettingsController` provides a table-based interface for configuring network monitoring options. It presents toggles, sliders, and management interfaces for all configurable network features.

```mermaid
graph TD
    subgraph "FLEXNetworkSettingsController"
        FNSC["FLEXNetworkSettingsController"]
        OS["observerSwitch"]
        CMS["cacheMediaSwitch"]
        JVS["jsonViewerSwitch"]
        CLS["cacheLimitSlider"]
        HDL["hostDenylist"]
    end
    
    subgraph "UI Actions"
        NDT["networkDebuggingToggled:"]
        CMRT["cacheMediaResponsesToggled:"]
        JVST["jsonViewerSettingToggled:"]
        CLA["cacheLimitAdjusted:"]
    end
    
    subgraph "External Dependencies"
        FNO["FLEXNetworkObserver"]
        FNR["FLEXNetworkRecorder"]
        NSUD["NSUserDefaults+FLEX"]
    end
    
    FNSC --> OS
    FNSC --> CMS
    FNSC --> JVS
    FNSC --> CLS
    FNSC --> HDL
    
    OS --> NDT
    CMS --> CMRT
    JVS --> JVST
    CLS --> CLA
    
    NDT --> FNO
    CMRT --> FNR
    JVST --> NSUD
    CLA --> FNR
```

*Sources: [Classes/Network/FLEXNetworkSettingsController.m:39-73](), [Classes/Network/FLEXNetworkSettingsController.m:90-104]()*

## Programmatic Configuration API

The `FLEXManager+Networking` category provides programmatic access to network configuration options. This API allows developers to configure network monitoring settings directly in code.

| Property | Type | Description |
|----------|------|-------------|
| `networkDebuggingEnabled` | `BOOL` | Enables/disables network request interception |
| `networkResponseCacheByteLimit` | `NSUInteger` | Sets response cache size limit (default: 25MB) |
| `networkRequestHostDenylist` | `NSMutableArray<NSString *> *` | Hosts to exclude from monitoring |

```mermaid
graph LR
    subgraph "FLEXManager+Networking"
        FMGR["FLEXManager"]
        NDE["networkDebuggingEnabled"]
        NRCBL["networkResponseCacheByteLimit"]
        NRHDL["networkRequestHostDenylist"]
        SCVCT["setCustomViewerForContentType:"]
    end
    
    subgraph "Implementation Classes"
        FNO["FLEXNetworkObserver"]
        FNR["FLEXNetworkRecorder"]
        CCFV["customContentTypeViewers"]
    end
    
    FMGR --> NDE
    FMGR --> NRCBL
    FMGR --> NRHDL
    FMGR --> SCVCT
    
    NDE --> FNO
    NRCBL --> FNR
    NRHDL --> FNR
    SCVCT --> CCFV
```

*Sources: [Classes/Manager/FLEXManager+Networking.h:15-36](), [Classes/Manager/FLEXManager+Networking.m:35-67]()*

## Configuration Options

### Network Observer Control

The network observer can be enabled or disabled both through the UI and programmatically:

```objc
// Programmatic control
FLEXManager.sharedManager.networkDebuggingEnabled = YES;

// UI control via FLEXNetworkSettingsController
// Toggle managed by observerSwitch property
```

### Response Caching Configuration

Response caching behavior is configurable with size limits and media response handling:

| Setting | UI Control | Programmatic Access |
|---------|------------|-------------------|
| Cache Size Limit | `cacheLimitSlider` | `networkResponseCacheByteLimit` |
| Cache Media Responses | `cacheMediaSwitch` | `FLEXNetworkRecorder.shouldCacheMediaResponses` |

### Host Denylist Management

The host denylist allows filtering out requests from specific hosts. The denylist supports:

- Wildcard matching (google.com matches any subdomain)
- Runtime modification through the settings UI
- Persistent storage in a separate plist file
- Programmatic access through `networkRequestHostDenylist`

```mermaid
graph TD
    subgraph "Host Denylist Flow"
        HDL["hostDenylist NSMutableArray"]
        FNSC["FLEXNetworkSettingsController"]
        FNR["FLEXNetworkRecorder"]
        SYNC["synchronizeDenylist"]
    end
    
    subgraph "UI Operations"
        ADD["Add Host"]
        DEL["Delete Host"]
        RST["Reset Denylist"]
    end
    
    subgraph "Storage"
        PLIST["Host Denylist Plist"]
        NSUD["NSUserDefaults+FLEX"]
    end
    
    FNSC --> HDL
    HDL --> ADD
    HDL --> DEL
    HDL --> RST
    
    FNR --> SYNC
    SYNC --> PLIST
    NSUD --> PLIST
```

*Sources: [Classes/Network/FLEXNetworkSettingsController.m:225-251](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:76-87]()*

### JSON Content Viewer Configuration

The system can automatically register a dictionary/array viewer for JSON responses instead of the default web view:

```objc
// Configured via NSUserDefaults+FLEX
@property (nonatomic) BOOL flex_registerDictionaryJSONViewerOnLaunch;

// Automatic registration on app launch
if (NSUserDefaults.standardUserDefaults.flex_registerDictionaryJSONViewerOnLaunch) {
    [self.sharedManager setCustomViewerForContentType:@"application/json"
        viewControllerFutureBlock:^UIViewController *(NSData *data) {
            id jsonObject = [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
            if (jsonObject) {
                return [FLEXObjectExplorerFactory explorerViewControllerForObject:jsonObject];
            }
            return nil;
        }
    ];
}
```

*Sources: [Classes/Manager/FLEXManager+Networking.m:18-33](), [Classes/Network/FLEXNetworkSettingsController.m:56-60](), [Classes/Network/FLEXNetworkSettingsController.m:98-100]()*

## Integration with Network Observer

The configuration system integrates directly with the network monitoring infrastructure. Settings changes take effect immediately and persist across app launches.

```mermaid
sequenceDiagram
    participant UI as "FLEXNetworkSettingsController"
    participant Config as "NSUserDefaults+FLEX"
    participant Observer as "FLEXNetworkObserver"
    participant Recorder as "FLEXNetworkRecorder"
    
    UI->>Observer: Toggle networkDebuggingToggled:
    Observer->>Observer: Set enabled property
    
    UI->>Config: Set flex_networkObserverEnabled
    Config->>Config: Persist to NSUserDefaults
    
    UI->>Recorder: Set cacheLimitAdjusted:
    Recorder->>Recorder: Update responseCacheByteLimit
    
    UI->>Recorder: Modify hostDenylist
    Recorder->>Recorder: Call synchronizeDenylist
    Recorder->>Config: Write to plist file
```

*Sources: [Classes/Network/FLEXNetworkSettingsController.m:90-104](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:68-87]()*

---

# Page: Runtime Inspection

# Runtime Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FLEXObjectListViewController.h](Classes/GlobalStateExplorers/FLEXObjectListViewController.h)
- [Classes/GlobalStateExplorers/FLEXObjectListViewController.m](Classes/GlobalStateExplorers/FLEXObjectListViewController.m)
- [Classes/GlobalStateExplorers/FLEXObjectRef.h](Classes/GlobalStateExplorers/FLEXObjectRef.h)
- [Classes/GlobalStateExplorers/FLEXObjectRef.m](Classes/GlobalStateExplorers/FLEXObjectRef.m)
- [Classes/Headers/FLEXSwiftInternal.h](Classes/Headers/FLEXSwiftInternal.h)
- [Classes/Utility/FLEXHeapEnumerator.h](Classes/Utility/FLEXHeapEnumerator.h)
- [Classes/Utility/FLEXHeapEnumerator.m](Classes/Utility/FLEXHeapEnumerator.m)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.h](Classes/Utility/Runtime/FLEXRuntimeUtility.h)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.m](Classes/Utility/Runtime/FLEXRuntimeUtility.m)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm)

</details>



Runtime Inspection provides the foundational layer for FLEX's dynamic object introspection capabilities. This system enables safe examination of live objects, heap enumeration, method invocation, and type analysis at runtime through the Objective-C runtime APIs.

The runtime inspection system supports higher-level FLEX features including object exploration, heap analysis, and live debugging. For object exploration workflows, see [Object Exploration](#3). For heap-based object discovery interfaces, see [Heap Exploration](#5.2).

## Core Components

The runtime inspection system consists of four primary components that work together to provide safe, comprehensive object introspection:

### FLEXRuntimeUtility
The central utility class providing safe wrappers around Objective-C runtime operations. It handles method invocation, property manipulation, type encoding parsing, and object validation with comprehensive error handling.

### FLEXHeapEnumerator  
Implements low-level heap scanning to discover live objects in memory. Uses malloc introspection APIs to enumerate objects across all heap zones while maintaining thread safety through zone locking.

### FLEXObjectRef
Provides a safe reference wrapper for objects that can optionally control object lifetimes. Used throughout FLEX to maintain references to discovered objects without affecting their retain counts unless explicitly requested.

### FLEXSwiftInternal
Detects Swift objects and classes by examining their class data bits, handling both legacy and stable Swift ABI formats across different iOS versions.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.h:47-116](), [Classes/Utility/FLEXHeapEnumerator.h:30-52](), [Classes/GlobalStateExplorers/FLEXObjectRef.h:11-41](), [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h:17-17]()

## Runtime Inspection Architecture

```mermaid
graph TB
    subgraph "Core Runtime Services"
        FRU["FLEXRuntimeUtility<br/>Safe Runtime Operations"]
        FHE["FLEXHeapEnumerator<br/>Memory Scanning"]
        FSI["FLEXSwiftInternal<br/>Swift Detection"]
    end
    
    subgraph "Object Reference Management"
        FOR["FLEXObjectRef<br/>Safe Object References"]
        FHS["FLEXHeapSnapshot<br/>Heap Analysis Results"]
    end
    
    subgraph "Runtime Introspection APIs"
        OBJC["objc_copyClassList<br/>Class Enumeration"]
        MALLOC["malloc_get_all_zones<br/>Heap Access"]
        RUNTIME["class_copyMethodList<br/>Method Introspection"]
    end
    
    subgraph "Client Systems"
        OE["Object Exploration<br/>System"]
        GSE["Global State<br/>Explorers"]
        OLVC["FLEXObjectListViewController<br/>Object Lists"]
    end
    
    FRU --> OBJC
    FRU --> RUNTIME
    FHE --> MALLOC
    FHE --> OBJC
    FSI --> RUNTIME
    
    FHE --> FOR
    FHE --> FHS
    FRU --> FOR
    
    OE --> FRU
    OE --> FOR
    GSE --> FHE
    GSE --> FHS
    OLVC --> FOR
    OLVC --> FHE
```

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:19-890](), [Classes/Utility/FLEXHeapEnumerator.m:37-238](), [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm:79-92]()

## Object Validation and Safety

Runtime inspection operations require careful validation to avoid crashes when examining potentially invalid memory. The system implements multiple layers of safety checks:

```mermaid
graph LR
    subgraph "Validation Pipeline"
        PTR["Pointer Validation<br/>FLEXPointerIsValidObjcObject"]
        ISA["ISA Validation<br/>Class Pointer Check"]
        RESP["Selector Response<br/>safeObject:respondsToSelector:"]
        KIND["Type Validation<br/>safeObject:isKindOfClass:"]
    end
    
    subgraph "Safe Operations"
        INVOKE["Method Invocation<br/>performSelector:onObject:"]
        DESC["Object Description<br/>safeDescriptionForObject:"]
        ENUM["Heap Enumeration<br/>enumerateLiveObjectsUsingBlock:"]
    end
    
    PTR --> ISA
    ISA --> RESP
    RESP --> KIND
    KIND --> INVOKE
    KIND --> DESC
    PTR --> ENUM
```

The validation pipeline ensures that objects are valid before attempting introspection operations. `FLEXRuntimeUtility` provides safe alternatives to standard Objective-C methods that could crash on invalid objects.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:23-25](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:183-209](), [Classes/Utility/FLEXHeapEnumerator.m:67-118]()

## Method Invocation System

The runtime inspection system supports dynamic method invocation with comprehensive argument handling and return value processing:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Argument Marshalling | `NSInvocation` + type encoding | Convert input values to proper argument types |
| Return Value Boxing | `valueForPrimitivePointer:objCType:` | Wrap primitive return values in NSValue |
| Error Handling | `FLEXRuntimeUtilityErrorDomain` | Capture and report invocation failures |
| Toll-Free Bridging | `isTollFreeBridgedValue:forCFType:` | Handle CF/Foundation type bridging |
| Swift Compatibility | `FLEXIsSwiftObjectOrClass` | Detect and handle Swift objects |

The method invocation system handles complex scenarios including struct arguments, pointer unwrapping, and exception recovery. It supports both instance and class method calls with full type safety validation.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:316-487](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:489-524](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:848-888]()

## Heap Enumeration Process 

The heap enumeration system provides the ability to discover and analyze all live objects in the application's memory space:

```mermaid
sequenceDiagram
    participant Client
    participant FHE as "FLEXHeapEnumerator"
    participant Zones as "malloc_zones"
    participant Callback as "range_callback"
    participant Classes as "registeredClasses"
    
    Client->>FHE: enumerateLiveObjectsUsingBlock:
    FHE->>Classes: updateRegisteredClasses()
    Classes-->>FHE: CFSet of valid classes
    FHE->>Zones: malloc_get_all_zones()
    Zones-->>FHE: Array of malloc zones
    
    loop For each zone
        FHE->>Zones: zone->introspect->force_lock()
        FHE->>Zones: zone->introspect->enumerator()
        Zones->>Callback: range_callback()
        
        loop For each memory range
            Callback->>Classes: CFSetContainsValue()
            alt Valid class found
                Callback->>Client: block(object, class)
            end
        end
        
        FHE->>Zones: zone->introspect->force_unlock()
    end
```

The enumeration process locks each malloc zone to ensure thread safety, then examines memory ranges to identify valid Objective-C objects by validating their `isa` pointers against the set of registered classes.

Sources: [Classes/Utility/FLEXHeapEnumerator.m:67-118](), [Classes/Utility/FLEXHeapEnumerator.m:39-60](), [Classes/Utility/FLEXHeapEnumerator.m:120-132]()

## Type Encoding Translation

Runtime inspection requires translation between Objective-C type encodings and human-readable type names. The system provides comprehensive type translation supporting both primitive and complex types:

| Encoding Category | Examples | Translation Method |
|-------------------|----------|-------------------|
| Primitives | `i`, `f`, `d` | Direct mapping to `int`, `float`, `double` |
| Objects | `@"NSString"` | Extract class name with pointer notation |
| Structures | `{CGRect=...}` | Extract struct name, enumerate fields |
| Pointers | `^i` | Recursive translation with pointer notation |
| Qualifiers | `rn^i` | Prefix translation (`const in int *`) |

The type encoding parser handles nested structures, named fields, and complex type compositions while providing readable output for debugging interfaces.

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:699-843](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:618-669](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:75-85]()

## Integration with FLEX Systems

Runtime inspection serves as the foundation for multiple FLEX subsystems:

- **Object Exploration**: Uses `FLEXRuntimeUtility` for property/method introspection and safe method calling
- **Heap Analysis**: Leverages `FLEXHeapEnumerator` to discover object instances and analyze memory usage  
- **Live Object Browser**: Employs `FLEXObjectRef` to maintain safe references to discovered objects
- **Database Browser**: Uses heap enumeration to find database-related objects in memory
- **Network Monitor**: Applies runtime utilities for introspecting network-related objects

The runtime inspection system's safety guarantees and comprehensive error handling make it suitable for use in production environments where crashes must be avoided.

Sources: [Classes/GlobalStateExplorers/FLEXObjectListViewController.m:144-184](), [Classes/Utility/FLEXHeapEnumerator.m:134-151](), [Classes/Utility/FLEXHeapEnumerator.m:194-236]()

---

# Page: Runtime Utilities

# Runtime Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FLEXObjectListViewController.h](Classes/GlobalStateExplorers/FLEXObjectListViewController.h)
- [Classes/GlobalStateExplorers/FLEXObjectListViewController.m](Classes/GlobalStateExplorers/FLEXObjectListViewController.m)
- [Classes/GlobalStateExplorers/FLEXObjectRef.h](Classes/GlobalStateExplorers/FLEXObjectRef.h)
- [Classes/GlobalStateExplorers/FLEXObjectRef.m](Classes/GlobalStateExplorers/FLEXObjectRef.m)
- [Classes/Headers/FLEXSwiftInternal.h](Classes/Headers/FLEXSwiftInternal.h)
- [Classes/Utility/FLEXHeapEnumerator.h](Classes/Utility/FLEXHeapEnumerator.h)
- [Classes/Utility/FLEXHeapEnumerator.m](Classes/Utility/FLEXHeapEnumerator.m)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.h](Classes/Utility/Runtime/FLEXRuntimeUtility.h)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.m](Classes/Utility/Runtime/FLEXRuntimeUtility.m)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm)

</details>



This document covers the core runtime introspection and manipulation utilities that form the foundation layer of FLEX. These utilities provide safe object introspection, method calling, heap enumeration, and runtime manipulation capabilities that support all higher-level debugging features.

For information about runtime-based object exploration UI, see [Object Exploration](#3). For heap-based analysis tools, see [Heap Exploration](#5.2).

## Overview and Architecture

The Runtime Utilities system consists of four main components that work together to provide safe, comprehensive runtime introspection capabilities:

```mermaid
graph TD
    subgraph "Runtime Utilities Foundation"
        FRU["FLEXRuntimeUtility<br/>Core Runtime Operations"]
        FHE["FLEXHeapEnumerator<br/>Live Object Scanning"]
        FOR["FLEXObjectRef<br/>Safe Object References"]
        FSI["FLEXSwiftInternal<br/>Swift Runtime Detection"]
    end
    
    subgraph "Higher-Level Systems"
        OE["Object Exploration"]
        GSE["Global State Explorers"]
        NM["Network Monitoring"]
        VH["View Hierarchy"]
    end
    
    subgraph "Core Capabilities"
        SI["Safe Introspection"]
        MC["Method Calling"]
        TE["Type Encoding"]
        HE["Heap Enumeration"]
        OR["Object References"]
    end
    
    FRU --> SI
    FRU --> MC
    FRU --> TE
    FHE --> HE
    FOR --> OR
    
    SI --> OE
    SI --> GSE
    MC --> OE
    TE --> OE
    HE --> GSE
    OR --> GSE
    
    FRU --> NM
    FRU --> VH
    FHE --> VH
    
    style FRU fill:#f9f9f9
    style FHE fill:#f9f9f9
    style FOR fill:#f9f9f9
    style FSI fill:#f9f9f9
```

**Core Runtime Utilities Architecture**

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.h:1-116](), [Classes/Utility/FLEXHeapEnumerator.h:1-54](), [Classes/GlobalStateExplorers/FLEXObjectRef.h:1-41]()

## FLEXRuntimeUtility

`FLEXRuntimeUtility` serves as the primary interface for runtime introspection and manipulation operations. It provides safe wrappers around Objective-C runtime functions and handles type encoding complexities.

### Core Functionality Categories

| Category | Purpose | Key Methods |
|----------|---------|-------------|
| **Object Safety** | Validate objects before introspection | `pointerIsValidObjcObject:`, `safeObject:respondsToSelector:` |
| **Method Invocation** | Dynamically call methods with arguments | `performSelector:onObject:withArguments:error:` |
| **Type Encoding** | Parse and convert type encodings | `readableTypeForEncoding:`, `enumerateTypesInStructEncoding:` |
| **Property Management** | Add properties to classes at runtime | `tryAddPropertyWithName:attributes:toClass:` |
| **Object Description** | Generate safe object descriptions | `summaryForObject:`, `safeDebugDescriptionForObject:` |

### Method Invocation System

The method calling system provides safe dynamic invocation with comprehensive error handling:

```mermaid
graph TD
    subgraph "Method Invocation Flow"
        A["performSelector:onObject:withArguments:error:"]
        B["Validate selector response"]
        C["Create NSInvocation"]
        D["Process arguments"]
        E["Execute invocation"]
        F["Handle return value"]
        G["Error handling"]
    end
    
    subgraph "Argument Processing"
        D1["Object arguments"]
        D2["Primitive arguments<br/>(NSValue boxed)"]
        D3["Toll-free bridged types"]
        D4["Type validation"]
    end
    
    subgraph "Return Value Handling"
        F1["Object returns"]
        F2["Primitive returns<br/>(box in NSValue)"]
        F3["Struct returns"]
        F4["Unwrap boxed pointers"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> E
    E --> F
    F --> F1
    F --> F2
    F --> F3
    F --> F4
    E --> G
    B --> G
```

**Method Invocation Processing Pipeline**

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:304-487]()

### Type Encoding Translation

The system includes comprehensive type encoding translation for readable display:

```mermaid
graph LR
    subgraph "Type Encoding Pipeline"
        A["Raw Type Encoding<br/>@encode(NSString *)"]
        B["Field Name Extraction"]
        C["Qualifier Processing<br/>const, out, etc."]
        D["Core Type Translation"]
        E["Readable Output<br/>NSString *"]
    end
    
    subgraph "Supported Types"
        T1["Primitive Types<br/>int, float, BOOL"]
        T2["Cocoa Types<br/>CGRect, NSRange"]
        T3["Object Types<br/>id, Class"]
        T4["Struct Types<br/>Named & Anonymous"]
        T5["Pointer Types<br/>void *, char *"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    D --> T1
    D --> T2
    D --> T3
    D --> T4
    D --> T5
```

**Type Encoding Translation System**

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.m:699-843]()

## FLEXHeapEnumerator

`FLEXHeapEnumerator` provides low-level heap scanning capabilities to enumerate live objects and analyze memory usage patterns.

### Heap Scanning Architecture

```mermaid
graph TD
    subgraph "Heap Enumeration Process"
        A["malloc_get_all_zones"]
        B["Zone Iteration"]
        C["Zone Lock/Unlock"]
        D["Object Validation"]
        E["Class Matching"]
        F["Callback Execution"]
    end
    
    subgraph "Object Validation"
        D1["Check ISA pointer"]
        D2["Validate against<br/>registered classes"]
        D3["ARM64 ISA masking"]
        D4["Memory safety checks"]
    end
    
    subgraph "Use Cases"
        UC1["Instance Counting"]
        UC2["Reference Finding"]
        UC3["Memory Analysis"]
        UC4["Live Object Lists"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> E
    E --> F
    
    F --> UC1
    F --> UC2
    F --> UC3
    F --> UC4
```

**Heap Enumeration Architecture**

Sources: [Classes/Utility/FLEXHeapEnumerator.m:37-118]()

### Key Operations

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| **Live Object Enumeration** | Scan all live objects on heap | `enumerateLiveObjectsUsingBlock:` |
| **Instance Finding** | Find all instances of a class | `instancesOfClassWithName:retained:` |
| **Reference Tracking** | Find objects referencing a target | `objectsWithReferencesToObject:retained:` |
| **Heap Snapshots** | Capture memory usage statistics | `generateHeapSnapshot` |

## FLEXObjectRef

`FLEXObjectRef` provides safe object reference management with controlled retention and automatic summary generation.

### Reference Management

```mermaid
graph LR
    subgraph "Object Reference Types"
        A["Unretained References<br/>__unsafe_unretained"]
        B["Retained References<br/>Strong references"]
        C["Class References<br/>No retention needed"]
    end
    
    subgraph "Reference Information"
        D["Object Pointer"]
        E["Class Name"]
        F["Summary String"]
        G["Ivar Context"]
    end
    
    subgraph "Use Cases"
        H["Heap Analysis"]
        I["Object Lists"]
        J["Reference Chains"]
        K["Memory Debugging"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    
    E --> H
    F --> I
    G --> J
    D --> K
```

**Object Reference Management System**

Sources: [Classes/GlobalStateExplorers/FLEXObjectRef.m:20-117]()

### Reference Creation Patterns

The system provides multiple factory methods for different reference scenarios:

- **Unretained references**: For heap scanning where retention would affect counts
- **Retained references**: For UI display where objects need to stay alive
- **Batch operations**: Creating reference arrays for collections
- **Contextual references**: Including ivar names for debugging chains

## Swift Runtime Integration

`FLEXSwiftInternal` provides Swift runtime detection capabilities to handle Swift objects appropriately.

### Swift Detection Logic

```mermaid
graph TD
    A["FLEXIsSwiftObjectOrClass"]
    B["Extract object class"]
    C["Read class data bits"]
    D["Check Swift flags"]
    E{"iOS 12.2+ ?"}
    F["Check FAST_IS_SWIFT_STABLE"]
    G["Check FAST_IS_SWIFT_LEGACY"]
    H["Return result"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Yes| F
    E -->|No| G
    F --> H
    G --> H
```

**Swift Runtime Detection Flow**

Sources: [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm:79-92]()

## Integration with Higher-Level Systems

The Runtime Utilities serve as the foundation for multiple FLEX subsystems:

### Object Exploration Integration

- **Safe introspection**: `FLEXRuntimeUtility` validates objects before exploration
- **Method calling**: Dynamic method invocation in object explorers
- **Type display**: Readable type encodings in property/method lists

### Heap Analysis Integration

- **Live object scanning**: `FLEXHeapEnumerator` powers heap browsers
- **Reference finding**: Object reference chains in memory debuggers
- **Instance counting**: Memory usage analysis and leak detection

### Network Monitoring Integration

- **Safe object access**: Runtime utilities safely access network objects
- **Dynamic property reading**: Extract network configuration and state

## Error Handling and Safety

The runtime utilities implement comprehensive safety measures:

### Safety Mechanisms

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| **Pointer Validation** | Prevent crashes from invalid pointers | `FLEXPointerIsValidObjcObject` checks |
| **Exception Handling** | Graceful failure for unsafe operations | `@try/@catch` blocks around introspection |
| **Type Validation** | Ensure type compatibility | Encoding comparison before casts |
| **Memory Safety** | Prevent heap corruption | Proper malloc zone locking |

### Error Domain and Codes

The system defines specific error codes for different failure scenarios:

- `FLEXRuntimeUtilityErrorCodeDoesNotRecognizeSelector`: Target doesn't respond to selector
- `FLEXRuntimeUtilityErrorCodeInvocationFailed`: Exception during method invocation  
- `FLEXRuntimeUtilityErrorCodeArgumentTypeMismatch`: Type encoding conflicts

Sources: [Classes/Utility/Runtime/FLEXRuntimeUtility.h:40-45](), [Classes/Utility/Runtime/FLEXRuntimeUtility.m:327-483]()

---

# Page: Heap Exploration

# Heap Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FLEXObjectListViewController.h](Classes/GlobalStateExplorers/FLEXObjectListViewController.h)
- [Classes/GlobalStateExplorers/FLEXObjectListViewController.m](Classes/GlobalStateExplorers/FLEXObjectListViewController.m)
- [Classes/GlobalStateExplorers/FLEXObjectRef.h](Classes/GlobalStateExplorers/FLEXObjectRef.h)
- [Classes/GlobalStateExplorers/FLEXObjectRef.m](Classes/GlobalStateExplorers/FLEXObjectRef.m)
- [Classes/Headers/FLEXSwiftInternal.h](Classes/Headers/FLEXSwiftInternal.h)
- [Classes/Utility/FLEXHeapEnumerator.h](Classes/Utility/FLEXHeapEnumerator.h)
- [Classes/Utility/FLEXHeapEnumerator.m](Classes/Utility/FLEXHeapEnumerator.m)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.h](Classes/Utility/Runtime/FLEXRuntimeUtility.h)
- [Classes/Utility/Runtime/FLEXRuntimeUtility.m](Classes/Utility/Runtime/FLEXRuntimeUtility.m)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h)
- [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm](Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm)

</details>



The heap exploration system provides comprehensive memory scanning and live object enumeration capabilities for debugging and introspection. This system allows developers to scan the application's heap memory to find instances of specific classes, track object references, and analyze memory usage patterns. For general runtime utilities and object introspection, see [Runtime Utilities](#5.1).

## Core Architecture

The heap exploration system consists of several key components that work together to safely traverse and analyze heap memory:

```mermaid
graph TD
    HE["FLEXHeapEnumerator<br/>Memory Scanner"] --> |"enumerates"| ZONES["malloc_zone_t<br/>Memory Zones"]
    HE --> |"validates against"| CLASSES["registeredClasses<br/>CFMutableSetRef"]
    HE --> |"creates"| SNAPSHOT["FLEXHeapSnapshot<br/>Statistics"]
    HE --> |"finds"| INSTANCES["Object Instances"]
    
    INSTANCES --> |"wrapped in"| OBJREF["FLEXObjectRef<br/>Safe References"]
    OBJREF --> |"displayed by"| LISTVC["FLEXObjectListViewController<br/>UI Presentation"]
    
    RUNTIME["FLEXRuntimeUtility"] --> |"validates objects"| HE
    RUNTIME --> |"provides class info"| HE
    
    SWIFT["FLEXSwiftInternal"] --> |"identifies Swift objects"| HE
```

**Sources:** [Classes/Utility/FLEXHeapEnumerator.h:30-52](), [Classes/Utility/FLEXHeapEnumerator.m:37-118](), [Classes/GlobalStateExplorers/FLEXObjectRef.h:11-41](), [Classes/GlobalStateExplorers/FLEXObjectListViewController.h:11-19]()

## Memory Scanning Process

The heap enumeration process uses low-level malloc introspection APIs to safely traverse application memory:

```mermaid
graph TD
    START["malloc_get_all_zones()"] --> |"gets zones"| ZONES["Memory Zones Array"]
    ZONES --> |"for each zone"| ZONE["malloc_zone_t"]
    ZONE --> |"check"| INTROSPECT["introspection struct"]
    INTROSPECT --> |"validate"| CALLBACKS["Function Pointers"]
    CALLBACKS --> |"lock_zone()"| LOCK["Lock Zone"]
    LOCK --> |"enumerate"| ENUM["zone->introspect->enumerator"]
    ENUM --> |"range_callback"| VALIDATE["Validate Object"]
    VALIDATE --> |"check isa"| ISA["Extract Class Pointer"]
    ISA --> |"lookup in"| REGCLASSES["registeredClasses CFSet"]
    REGCLASSES --> |"if valid"| CALLBACK["Execute Block"]
    CALLBACK --> |"unlock_zone()"| UNLOCK["Unlock Zone"]
```

**Sources:** [Classes/Utility/FLEXHeapEnumerator.m:67-118](), [Classes/Utility/FLEXHeapEnumerator.m:39-60]()

## Core Classes

### FLEXHeapEnumerator

The central class providing heap scanning functionality with three main operations:

| Method | Purpose | Safety Level |
|--------|---------|--------------|
| `enumerateLiveObjectsUsingBlock:` | Low-level heap traversal | Locks heap during enumeration |
| `instancesOfClassWithName:retained:` | Find all instances of a class | Validates objects via `malloc_size` |
| `objectsWithReferencesToObject:retained:` | Find objects referencing target | Validates via `FLEXPointerIsValidObjcObject` |
| `generateHeapSnapshot` | Create memory statistics | CF primitives to avoid allocation |

**Sources:** [Classes/Utility/FLEXHeapEnumerator.h:30-52](), [Classes/Utility/FLEXHeapEnumerator.m:134-236]()

### FLEXHeapSnapshot

Immutable snapshot containing heap statistics:

```objc
@property (nonatomic, readonly) NSArray<NSString *> *classNames;
@property (nonatomic, readonly) NSDictionary<NSString *, NSNumber *> *instanceCountsForClassNames;
@property (nonatomic, readonly) NSDictionary<NSString *, NSNumber *> *instanceSizesForClassNames;
```

The snapshot generation uses `CFMutableDictionaryRef` with class pointers as keys to avoid memory allocation during enumeration, then converts to Foundation types.

**Sources:** [Classes/Utility/FLEXHeapEnumerator.h:17-28](), [Classes/Utility/FLEXHeapEnumerator.m:194-236]()

### FLEXObjectRef

Safe wrapper for heap object references with optional retention:

```mermaid
graph LR
    FACTORY["Factory Methods"] --> UNRETAINED["unretained: methods"]
    FACTORY --> RETAINED["retained: methods"]
    FACTORY --> CONDITIONAL["referencing:retained: methods"]
    
    UNRETAINED --> |"no retain"| OBJ["Target Object"]
    RETAINED --> |"_retainer = object"| OBJ
    CONDITIONAL --> |"based on flag"| OBJ
    
    OBJ --> |"generates"| REFERENCE["reference string"]
    OBJ --> |"generates"| SUMMARY["summary string"]
```

**Sources:** [Classes/GlobalStateExplorers/FLEXObjectRef.h:11-41](), [Classes/GlobalStateExplorers/FLEXObjectRef.m:20-118]()

## Object Validation Strategy

The system employs multiple validation layers to ensure memory safety:

### Class Registration
```objc
static CFMutableSetRef registeredClasses;
```

Updated on each enumeration call via `updateRegisteredClasses` using `objc_copyClassList`.

### Object Validation
- **Basic validation**: Check if `isa` pointer exists in `registeredClasses` set
- **malloc validation**: Verify `malloc_size(object) > 0` for instance lists
- **Pointer validation**: Use `FLEXPointerIsValidObjcObject` for reference finding
- **ARM64 isa handling**: Extract class from tagged pointer using `objc_debug_isa_class_mask`

**Sources:** [Classes/Utility/FLEXHeapEnumerator.m:120-132](), [Classes/Utility/FLEXHeapEnumerator.m:48-54](), [Classes/Utility/FLEXHeapEnumerator.m:143-144](), [Classes/Utility/FLEXHeapEnumerator.m:157-158]()

## Reference Discovery

The system can find objects that reference a target object by examining instance variables:

```mermaid
graph TD
    TARGET["Target Object"] --> |"scan heap for"| REFERRERS["Potential Referrers"]
    REFERRERS --> |"get class hierarchy"| CLASSES["tryClass + superclasses"]
    CLASSES --> |"copy ivars"| IVARS["class_copyIvarList()"]
    IVARS --> |"filter by"| OBJTYPE["typeEncoding.flex_typeIsObjectOrClass"]
    OBJTYPE --> |"check ivar value"| COMPARE["*fieldPointer == target"]
    COMPARE --> |"if match"| CREATE["FLEXObjectRef with ivar name"]
    CREATE --> |"add to results"| RESULTS["Reference Array"]
```

This process traverses the inheritance chain for each potential referrer object and examines all object-type instance variables.

**Sources:** [Classes/Utility/FLEXHeapEnumerator.m:153-192]()

## UI Integration

### FLEXObjectListViewController

Provides specialized views for different heap exploration scenarios:

| Factory Method | Use Case | Behavior |
|----------------|----------|----------|
| `instancesOfClassWithName:retained:` | Class instance browser | Shows explorer if single instance, list otherwise |
| `subclassesOfClassWithName:` | Class hierarchy exploration | Lists all subclasses |
| `objectsWithReferencesToObject:retained:` | Reference tracking | Groups references by type (main, AutoLayout, KVO, FLEX) |

### Reference Grouping

The reference list uses predicates to categorize findings:

```objc
typedef NS_ENUM(NSUInteger, FLEXObjectReferenceSection) {
    FLEXObjectReferenceSectionMain,      // Essential references
    FLEXObjectReferenceSectionAutoLayout, // Constraint-related
    FLEXObjectReferenceSectionKVO,       // Key-value observing
    FLEXObjectReferenceSectionFLEX,      // FLEX internal references
};
```

**Sources:** [Classes/GlobalStateExplorers/FLEXObjectListViewController.h:11-19](), [Classes/GlobalStateExplorers/FLEXObjectListViewController.m:23-30](), [Classes/GlobalStateExplorers/FLEXObjectListViewController.m:52-121]()

## Swift Object Support

The system includes Swift object detection to handle modern codebases:

```objc
BOOL FLEXIsSwiftObjectOrClass(id objOrClass);
```

This function examines the class data bits to detect Swift objects from both legacy and stable ABI versions, using `FAST_IS_SWIFT_LEGACY` and `FAST_IS_SWIFT_STABLE` flags.

**Sources:** [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.h:17](), [Classes/Utility/Runtime/Objc/FLEXSwiftInternal.mm:79-92]()

## Safety Considerations

The heap exploration system implements several safety measures:

- **Zone locking**: Prevents memory modifications during enumeration
- **Function pointer validation**: Checks if zone callbacks are readable via `FLEXPointerIsReadable`
- **Exception handling**: Try-catch blocks around potentially unsafe operations
- **Unretained scanning**: Uses `__unsafe_unretained` to avoid affecting object lifespans during enumeration
- **Malloc size verification**: Confirms objects are properly allocated before including in results

**Sources:** [Classes/Utility/FLEXHeapEnumerator.m:104-115](), [Classes/Utility/FLEXHeapEnumerator.m:98-102](), [Classes/Utility/FLEXHeapEnumerator.m:137-147]()

---

# Page: Argument Input System

# Argument Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m](Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m)
- [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m](Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m)

</details>



## Purpose and Scope

This document details the argument input system of FLEX, which provides UI components for inputting method arguments and editing values of different types. This system enables developers to:
- Input values for method arguments when calling methods at runtime
- Edit property and instance variable values through appropriate input controls
- Handle complex data types including primitives, objects, and C structures
- Automatically create appropriate input views based on type encoding

The argument input system forms the foundation for interactive runtime manipulation in FLEX, providing type-aware input controls that understand Objective-C type encodings and can handle the full range of types encountered in iOS applications.

## Architecture Overview

The argument input system is built around a hierarchy of specialized input view classes that can handle different Objective-C types. The system uses a factory pattern to create appropriate input views based on type encodings.

#### Argument Input View Hierarchy
```mermaid
classDiagram
    class FLEXArgumentInputView {
        +inputValue: id
        +title: NSString
        +typeEncoding: NSString
        +targetSize: FLEXArgumentInputViewSize
        +inputViewIsFirstResponder: BOOL
        +setInputValue(id)
        +inputValue() id
    }
    class FLEXArgumentInputTextView {
        +inputTextView: UITextView
    }
    class FLEXArgumentInputStructView {
        +argumentInputViews: NSArray
        +registerFieldNames:forTypeEncoding:
        +customFieldTitlesForTypeEncoding:
    }
    class FLEXArgumentInputNumberView {
        +keyboardType: UIKeyboardTypeNumbersAndPunctuation
    }
    class FLEXArgumentInputViewFactory {
        +argumentInputViewForTypeEncoding(char*)
        +canEditFieldWithTypeEncoding(char*)
    }
    
    FLEXArgumentInputView <|-- FLEXArgumentInputTextView
    FLEXArgumentInputView <|-- FLEXArgumentInputStructView
    FLEXArgumentInputTextView <|-- FLEXArgumentInputNumberView
    FLEXArgumentInputViewFactory --> FLEXArgumentInputView : creates
```

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:14-17](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m:12-22]()

## Input View Factory System

The argument input system uses `FLEXArgumentInputViewFactory` to create appropriate input views based on Objective-C type encodings. This factory analyzes the type encoding and returns the most suitable input view class.

#### Factory Pattern Flow
```mermaid
flowchart TD
    A["Type Encoding\n(const char *)"] --> B["FLEXArgumentInputViewFactory\nargumentInputViewForTypeEncoding:"]
    B --> C{Type Analysis}
    C -->|"Struct types\n{...}"| D["FLEXArgumentInputStructView"]
    C -->|"Numeric types\ni,f,d,etc."| E["FLEXArgumentInputNumberView"]
    C -->|"String/Object types\n@,*"| F["FLEXArgumentInputTextView"]
    C -->|"Other types"| G["FLEXArgumentInputView\n(base class)"]
    
    D --> H["Configure with\ntype-specific behavior"]
    E --> H
    F --> H
    G --> H
```

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:210-217](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m:34-60]()

## Specialized Input View Types

### Numeric Input Views

`FLEXArgumentInputNumberView` handles all numeric types including integers, floats, and `NSNumber` objects.

#### Numeric Type Support
```mermaid
flowchart LR
    A["FLEXArgumentInputNumberView"] --> B["Supported Types"]
    B --> C["Primitive Numbers\nchar, int, short, long\nfloat, double"]
    B --> D["Object Numbers\nNSNumber\nNSDecimalNumber"]
    B --> E["Unsigned Variants\nunsigned char/int/long"]
```

The numeric input view configures the keyboard type to `UIKeyboardTypeNumbersAndPunctuation` and uses `FLEXRuntimeUtility` to convert between string input and typed numeric values.

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m:14-32](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m:34-60]()

### Structure Input Views

`FLEXArgumentInputStructView` provides specialized handling for C structures, which are common in iOS frameworks (like `CGRect`, `CGPoint`, `NSRange`).

#### Structure Field Registration System
```mermaid
flowchart TD
    A["structFieldNameRegistrar\n(static dictionary)"] --> B["registerDefaultFieldNames"]
    B --> C["Default Struct Types"]
    C --> D["CGRect: origin, size"]
    C --> E["CGPoint: x, y"]
    C --> F["CGSize: width, height"]
    C --> G["NSRange: location, length"]
    C --> H["UIEdgeInsets: top, left, bottom, right"]
    
    I["Custom Registration"] --> J["registerFieldNames:forTypeEncoding:"]
    J --> A
```

The struct input view automatically creates child input views for each field of the structure, using registered field names when available or generating default names based on field index and type.

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:22-55](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:219-226]()

#### Structure Value Handling
```mermaid
sequenceDiagram
    participant Client
    participant FAISV as "FLEXArgumentInputStructView"
    participant FRU as "FLEXRuntimeUtility"
    participant ChildViews as "Child Input Views"
    
    Client->>FAISV: "setInputValue:(NSValue *)"
    FAISV->>FAISV: "malloc buffer for struct"
    FAISV->>FAISV: "extract struct data"
    FAISV->>FRU: "enumerateTypesInStructEncoding:"
    loop For each field
        FRU->>FAISV: "field info (offset, type, index)"
        FAISV->>ChildViews: "set field value"
    end
    FAISV->>FAISV: "free buffer"
    
    Note over Client,ChildViews: Getting struct value follows reverse process
```

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:97-126](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:128-161]()

## Type Support Matrix

The argument input system supports a comprehensive range of Objective-C types through different specialized input view classes:

| Type Category | Example Types | Input View Class | Special Features |
|---------------|---------------|------------------|------------------|
| Primitive Numbers | `int`, `float`, `double`, `long` | `FLEXArgumentInputNumberView` | Numbers/punctuation keyboard |
| Object Numbers | `NSNumber`, `NSDecimalNumber` | `FLEXArgumentInputNumberView` | String conversion via `stringValue` |
| C Structures | `CGRect`, `CGPoint`, `NSRange` | `FLEXArgumentInputStructView` | Field decomposition, name registration |
| Objects/Strings | `NSString`, `id`, class types | `FLEXArgumentInputTextView` | General text input |
| Unknown Types | Custom structs, unions | `FLEXArgumentInputView` | Base fallback behavior |

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputNumberView.m:37-57](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:210-217]()

## Layout and Sizing System

Input views implement a flexible layout system that adapts to different target sizes and content requirements.

#### Layout Flow for Structure Views
```mermaid
flowchart TD
    A["FLEXArgumentInputStructView\nlayoutSubviews"] --> B["Calculate vertical layout guide"]
    B --> C["For each child input view"]
    C --> D["sizeThatFits: with container bounds"]
    D --> E["Position at current runningOriginY"]
    E --> F["Add vertical padding between fields"]
    F --> G["Update runningOriginY"]
    G --> C
    
    H["sizeThatFits:"] --> I["Sum heights of all child views"]
    I --> J["Add vertical padding between fields"]
    J --> K["Return total calculated size"]
```

The layout system uses a `verticalPaddingBetweenFields` constant of 10.0 points and supports different target sizes (`FLEXArgumentInputViewSizeSmall`, etc.) for child input views.

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:177-205]()

## Value Conversion and Type Safety

The argument input system handles complex type conversions between user input and runtime values, ensuring type safety throughout the process.

#### Value Boxing and Unboxing
```mermaid
flowchart LR
    A["User Input\n(String/UI)"] --> B["Input View\nConversion"]
    B --> C["Boxed Value\n(NSValue/NSNumber)"]
    C --> D["Runtime Utility\nUnboxing"]
    D --> E["Raw Memory\n(void *)"]
    E --> F["Method/Property\nInvocation"]
    
    G["Retrieved Value\n(void *)"] --> H["Runtime Utility\nBoxing"]
    H --> I["Boxed Value\n(NSValue/NSNumber)"]
    I --> J["Input View\nDisplay"]
    J --> K["User Display\n(String/UI)"]
```

### Memory Management for Structures

Structure input views carefully manage memory allocation when handling complex C structures:

1. **Setting Values**: Allocates temporary buffer, extracts field data, copies to structure, boxes as `NSValue`
2. **Getting Values**: Unboxes `NSValue`, allocates buffer, enumerates fields, copies field data, frees buffer
3. **Field Access**: Uses `FLEXRuntimeUtility` to safely access field offsets within structure memory

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:104-123](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:134-157]()

## Usage Patterns and Integration

The argument input system integrates with other FLEX components through well-defined interfaces and protocols.

### Common Integration Points

| Integration Point | Usage | Input View Role |
|------------------|-------|-----------------|
| Method Calling | `FLEXMethodCallingViewController` | Provides argument input for method parameters |
| Property Editing | `FLEXFieldEditorViewController` | Enables editing of property values |
| Ivar Editing | `FLEXFieldEditorViewController` | Direct instance variable modification |
| Default Editing | `FLEXDefaultEditorViewController` | Editing `NSUserDefaults` values |

### Customization and Extension

The system supports customization through the struct field name registration mechanism:

```mermaid
flowchart TD
    A["Custom Struct Type"] --> B["Register Field Names\nregisterFieldNames:forTypeEncoding:"]
    B --> C["structFieldNameRegistrar\nstatic dictionary"]
    C --> D["FLEXArgumentInputStructView\ncustomFieldTitlesForTypeEncoding:"]
    D --> E["Human-readable field labels\nin UI"]
```

This allows third-party code to register meaningful field names for custom structure types, improving the user experience when editing complex data structures.

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:219-226](), [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:224-226]()

### First Responder Management

Input views support keyboard management through the `inputViewIsFirstResponder` protocol:

- Base input views check their internal text field/view responder status
- Structure input views recursively check all child input views
- This enables proper keyboard dismissal and focus management in complex UI hierarchies

Sources: [Classes/Editing/ArgumentInputViews/FLEXArgumentInputStructView.m:163-172]()

## Integration with FLEX Runtime System

The method calling and editing capabilities rely heavily on FLEX's runtime utilities for:

1. Type encoding parsing and conversion
2. Dynamic method invocation
3. Property and ivar access
4. Boxing and unboxing of primitive values

The integration is seamless, allowing users to explore, modify, and interact with nearly any object in the runtime environment.

Sources: [Classes/Editing/FLEXMethodCallingViewController.m:83-88](), [Classes/Editing/FLEXFieldEditorViewController.m:93-94]()

---

# Page: Global State Explorers

# Global State Explorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h)
- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m)
- [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m](Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m)
- [Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m](Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m)
- [Classes/Utility/Runtime/flex_fishhook.c](Classes/Utility/Runtime/flex_fishhook.c)
- [Classes/Utility/Runtime/flex_fishhook.h](Classes/Utility/Runtime/flex_fishhook.h)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m](Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSView.m)

</details>



## Purpose and Scope

Global State Explorers are specialized FLEX tools designed to examine application-wide state that exists outside the UI hierarchy. These explorers provide deep inspection capabilities for the file system, system logs, databases, and other persistent or global application state.

Unlike the general object exploration system, Global State Explorers are purpose-built for specific types of application-wide data, offering specialized interfaces and functionality tailored to each data type's unique characteristics.

## Architecture Overview

Global State Explorers consist of specialized view controllers that implement the `FLEXGlobalsEntry` protocol, allowing them to be integrated into FLEX's exploration interface while providing focused functionality for specific data types.

```mermaid
graph TD
    FLEXGlobalsViewController["FLEXGlobalsViewController"] --> FLEXFileBrowserController["FLEXFileBrowserController"]
    FLEXGlobalsViewController --> FLEXSystemLogViewController["FLEXSystemLogViewController"]
    FLEXGlobalsViewController --> FLEXDatabaseManager["FLEXDatabaseManager"]
    
    FLEXFileBrowserController --> NSFileManager["NSFileManager"]
    FLEXFileBrowserController --> FLEXFileBrowserSearchOperation["FLEXFileBrowserSearchOperation"]
    FLEXFileBrowserController --> FLEXWebViewController["FLEXWebViewController"]
    FLEXFileBrowserController --> FLEXImagePreviewViewController["FLEXImagePreviewViewController"]
    
    FLEXSystemLogViewController --> FLEXASLLogController["FLEXASLLogController"]
    FLEXSystemLogViewController --> FLEXOSLogController["FLEXOSLogController"]
    FLEXSystemLogViewController --> flex_fishhook["flex_fishhook"]
    
    FLEXDatabaseManager --> FLEXSQLiteDatabaseManager["FLEXSQLiteDatabaseManager"]
    FLEXDatabaseManager --> FLEXRealmDatabaseManager["FLEXRealmDatabaseManager"]
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h:12-17](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:22-27]()

### Core Components

Global State Explorers extend the base `FLEXTableViewController` and implement the `FLEXGlobalsEntry` protocol to integrate with FLEX's exploration interface:

```mermaid
classDiagram
    class FLEXTableViewController {
        +showsSearchBar BOOL
        +searchBarDebounceInterval NSTimeInterval
        +updateSearchResults(NSString)
        +reloadData()
    }
    
    class FLEXGlobalsEntry {
        <<protocol>>
        +globalsEntryTitle(FLEXGlobalsRow) NSString
        +globalsEntryViewController(FLEXGlobalsRow) UIViewController
    }
    
    class FLEXFileBrowserController {
        -NSString path
        -NSArray~NSString~ childPaths
        -NSArray~NSString~ searchPaths
        -NSOperationQueue operationQueue
        +initWithPath(NSString)
        +sortWithAttribute(FLEXFileBrowserSortAttribute)
    }
    
    class FLEXSystemLogViewController {
        -FLEXMutableListSection~FLEXSystemLogMessage~ logMessages
        -id~FLEXLogController~ logController
        +handleUpdateWithNewMessages(NSArray)
        +showLogSettings()
    }
    
    FLEXFileBrowserController --|> FLEXTableViewController
    FLEXSystemLogViewController --|> FLEXTableViewController
    FLEXFileBrowserController ..|> FLEXGlobalsEntry
    FLEXSystemLogViewController ..|> FLEXGlobalsEntry
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h:12-17](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:22-27](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:29-40]()

## Types of Global State Explorers

FLEX provides specialized explorers for different types of application-wide state:

### File System Explorer

The `FLEXFileBrowserController` provides comprehensive file system navigation and manipulation capabilities:

| Feature | Implementation |
|---------|----------------|
| Directory browsing | `childPaths` array with `NSFileManager` integration |
| File operations | Rename, delete, copy path, share via context menus |
| Search functionality | `FLEXFileBrowserSearchOperation` with debounced search |
| Sorting | By name, creation date, or default order |
| File preview | Integration with `FLEXWebViewController`, `FLEXImagePreviewViewController` |
| Archive support | NSKeyedUnarchiver for `.plist`, `.json`, and archived objects |

The file browser supports both bundle directory (`NSBundle.mainBundle.bundlePath`) and container directory (`NSHomeDirectory()`) exploration.

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:44-85](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:234-340]()

### System Log Explorer

The `FLEXSystemLogViewController` captures and displays system log messages with advanced filtering and configuration:

| Feature | Implementation |
|---------|----------------|
| Log capture | Dual support for ASL (`FLEXASLLogController`) and os_log (`FLEXOSLogController`) |
| System hooking | `flex_fishhook` for `os_log_shim_enabled` function replacement |
| Real-time updates | Live log streaming with automatic scroll-to-bottom |
| Search filtering | Text-based filtering with highlighting |
| Log settings | Toggle between ASL/os_log, persistent logging configuration |

The system log viewer handles iOS version differences by detecting os_log availability and falling back to ASL when necessary.

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:44-88](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:104-131](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:201-236]()

### Database Explorer

Database exploration provides specialized interfaces for SQLite and Realm databases, offering table browsing, query execution, and data inspection capabilities. This system uses a protocol-based approach with `FLEXDatabaseManager` implementations for different database types.

Sources: Referenced in architecture overview, detailed in section 6.2

## Implementation Patterns

Global State Explorers follow consistent implementation patterns that provide specialized functionality while integrating with FLEX's navigation system.

### FLEXGlobalsEntry Protocol Implementation

```mermaid
sequenceDiagram
    participant User
    participant GlobalsVC as "FLEXGlobalsViewController"
    participant FileBrowser as "FLEXFileBrowserController"
    participant SystemLog as "FLEXSystemLogViewController"
    
    User->>GlobalsVC: Select "Browse Bundle Directory"
    GlobalsVC->>FileBrowser: globalsEntryViewController(FLEXGlobalsRowBrowseBundle)
    FileBrowser->>FileBrowser: initWithPath(NSBundle.mainBundle.bundlePath)
    FileBrowser-->>GlobalsVC: Return configured controller
    GlobalsVC-->>User: Push file browser
    
    User->>GlobalsVC: Select "System Log"
    GlobalsVC->>SystemLog: globalsEntryViewController(FLEXGlobalsRowSystemLog)
    SystemLog->>SystemLog: init + configure log controller
    SystemLog-->>GlobalsVC: Return log viewer
    GlobalsVC-->>User: Push system log viewer
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:241-247]()

### Search and Filtering Architecture

Both file browser and system log implement sophisticated search capabilities:

```mermaid
graph LR
    SearchBar["UISearchController"] --> DebounceTimer["Search Debounce Timer"]
    DebounceTimer --> UpdateResults["updateSearchResults:"]
    
    subgraph "FLEXFileBrowserController"
        UpdateResults --> SearchOperation["FLEXFileBrowserSearchOperation"]
        SearchOperation --> FileResults["searchPaths + searchPathsSize"]
    end
    
    subgraph "FLEXSystemLogViewController"
        UpdateResults --> LogFilter["FLEXMutableListSection filterMatcher"]
        LogFilter --> FilteredLogs["filteredList with highlighted text"]
    end
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:92-100](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:149-167](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:152-156]()

## Advanced Features

### File Browser File Type Handling

The file browser provides intelligent handling for different file types through a sophisticated preview system:

```mermaid
flowchart TD
    FileSelection["File Selected"] --> FileExists{"File Exists?"}
    FileExists -->|No| ShowError["Show 'File Not Found' Alert"]
    FileExists -->|Yes| CheckType{"File Type?"}
    
    CheckType -->|Directory| NewFileBrowser["Create new FLEXFileBrowserController"]
    CheckType -->|Image| ImagePreview["FLEXImagePreviewViewController"]
    CheckType -->|JSON| JSONPretty["FLEXUtility.prettyJSONStringFromData"]
    CheckType -->|Archive| KeyedUnarchiver["NSKeyedUnarchiver + FLEXObjectExplorerFactory"]
    CheckType -->|Mach-O| MachOClasses["Extract classes via objc_copyClassNamesForImage"]
    CheckType -->|Web Content| WebView["FLEXWebViewController"]
    CheckType -->|Database| TableList["FLEXTableListViewController"]
    CheckType -->|Other| ShareSheet["UIDocumentInteractionController"]
    
    JSONPretty --> WebView
    KeyedUnarchiver --> ObjectExplorer["FLEXObjectExplorerViewController"]
    MachOClasses --> ObjectExplorer
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:234-340](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:266-316]()

### System Log OS Version Compatibility

The system log viewer handles iOS version differences through a sophisticated hooking mechanism:

```mermaid
graph TD
    AppLaunch["App Launch"] --> CheckSetting{"flex_disableOSLog Setting?"}
    CheckSetting -->|Enabled| HookAttempt["Attempt os_log_shim_enabled Hook"]
    CheckSetting -->|Disabled| RuntimeCheck["Runtime OS Version Check"]
    
    HookAttempt --> FishHook["flex_rebind_symbols for os_log_shim_enabled"]
    HookAttempt --> SubstrateCheck["Check for MSHookFunction in libsubstrate.dylib"]
    
    FishHook --> HookTest{"Hook Working?"}
    SubstrateCheck --> MSHook["MSHookFunction fallback"]
    MSHook --> HookTest
    
    HookTest -->|Yes| ASLController["Use FLEXASLLogController"]
    HookTest -->|No| OSLogController["Use FLEXOSLogController"]
    RuntimeCheck --> OSLogController
```

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:44-88](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:108-112](), [Classes/Utility/Runtime/flex_fishhook.c:272-290]()

## Adding Custom Global State Explorers

FLEX allows for adding custom global entries to the Global State Explorers menu. Custom entries appear in their own "Custom Additions" section at the top of the Globals menu.

To add a custom entry, a class must implement the `FLEXGlobalsEntry` protocol, which requires:

1. A title method that returns the display name for the menu item
2. Either a view controller provider method or a row action method that defines what happens when the entry is selected

The `FLEXGlobalsEntry` protocol is defined as:

```objc
@protocol FLEXGlobalsEntry <NSObject>

+ (NSString *)globalsEntryTitle:(FLEXGlobalsRow)row;

@optional
+ (nullable UIViewController *)globalsEntryViewController:(FLEXGlobalsRow)row;
+ (nullable FLEXGlobalsEntryRowAction)globalsEntryRowAction:(FLEXGlobalsRow)row;

@end
```

Sources: [Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.h:66-79]()

## Global State Explorers and Object Exploration

Global State Explorers serve as entry points to the more detailed Object Exploration system. When a global object is selected, FLEX uses the `FLEXObjectExplorerFactory` to create an appropriate explorer view controller for that object type.

The factory determines the type of the selected global object and creates a specialized view controller with custom sections and shortcuts relevant to that object type. This provides a seamless transition from exploring global state to examining the specific properties, methods, and capabilities of individual objects.

For example, selecting "User Defaults" in the Globals menu will create an explorer for the `NSUserDefaults.standardUserDefaults` object with a custom section for displaying the defaults contents.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:67-109](), [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:165-207]()

## Summary

Global State Explorers provide a structured way to access and inspect application-wide state and system objects. By organizing explorers into logical categories and providing a consistent interface for navigation, FLEX makes it easy to discover and examine global state during debugging sessions.

The system is extensible through the `FLEXGlobalsEntry` protocol, allowing developers to add custom global explorers for their application-specific needs. The integration with the Object Exploration system ensures that global objects can be inspected with the same detailed capabilities as objects found through the UI hierarchy.

---

# Page: File Browser and System Logs

# File Browser and System Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h)
- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m)
- [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m](Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m)
- [Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m](Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m)
- [Classes/Utility/Runtime/flex_fishhook.c](Classes/Utility/Runtime/flex_fishhook.c)
- [Classes/Utility/Runtime/flex_fishhook.h](Classes/Utility/Runtime/flex_fishhook.h)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m](Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSView.m)

</details>



This document covers FLEX's file system exploration and system log viewing capabilities. The file browser allows navigation through the app's bundle and container directories with support for viewing, editing, and sharing files. The system log viewer captures and displays system logs in real-time with filtering and search capabilities.

For database exploration features, see [Database Browser](#6.2). For general exploration patterns, see [Global State Explorers](#6).

## File Browser System

The file browser system provides comprehensive file system navigation and manipulation capabilities through the `FLEXFileBrowserController` class.

### Architecture Overview

The file browser follows a hierarchical navigation pattern where each directory level is represented by a separate controller instance.

```mermaid
graph TD
    FGE["FLEXGlobalsEntry Protocol"] --> FFBC["FLEXFileBrowserController"]
    FFBC --> FTVC["FLEXTableViewController"]
    FFBC --> FFSO["FLEXFileBrowserSearchOperation"]
    
    FFBC --> FWV["FLEXWebViewController"]
    FFBC --> FIPV["FLEXImagePreviewViewController"]
    FFBC --> FTLV["FLEXTableListViewController"]
    FFBC --> FOEF["FLEXObjectExplorerFactory"]
    
    FFBC --> FileOps["File Operations"]
    FileOps --> Rename["fileBrowserRename:"]
    FileOps --> Delete["fileBrowserDelete:"]
    FileOps --> Copy["fileBrowserCopyPath:"]
    FileOps --> Share["fileBrowserShare:"]
    
    FFSO --> NSOperation["NSOperation"]
    FFSO --> FFSOD["FLEXFileBrowserSearchOperationDelegate"]
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h:1-18](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:1-565]()

### File Browser Entry Points

The file browser provides two global entry points through the `FLEXGlobalsEntry` protocol:

| Entry Point | Description | Root Path |
|-------------|-------------|-----------|
| Browse Bundle Directory | Application bundle contents | `NSBundle.mainBundle.bundlePath` |
| Browse Container Directory | App's writable container | `NSHomeDirectory()` |

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145]()

### File Type Handling

The browser intelligently handles different file types by routing them to appropriate viewers:

```mermaid
graph TD
    FileSelect["File Selection"] --> TypeCheck["File Type Detection"]
    
    TypeCheck --> Directory["Directory"] --> NewFBC["New FLEXFileBrowserController"]
    TypeCheck --> Image["Image File"] --> FIPV["FLEXImagePreviewViewController"]
    TypeCheck --> JSON["JSON File"] --> PrettyJSON["Pretty JSON Format"] --> FWV["FLEXWebViewController"]
    TypeCheck --> Archive["Keyed Archive"] --> Unarchive["NSKeyedUnarchiver"] --> FOEF["FLEXObjectExplorerFactory"]
    TypeCheck --> Plist["Property List"] --> ParsePlist["NSPropertyListSerialization"] --> FOEF
    TypeCheck --> MachO["Mach-O Binary"] --> ExtractClasses["objc_copyClassNamesForImage"] --> FOEF
    TypeCheck --> WebSupported["Web-Supported"] --> FWV
    TypeCheck --> TableSupported["Table-Supported"] --> FTLV["FLEXTableListViewController"]
    TypeCheck --> Text["Text File"] --> FWV
    TypeCheck --> Unknown["Unknown Type"] --> DocumentController["UIDocumentInteractionController"]
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:234-340]()

### Search and Sorting

The file browser supports both searching and sorting operations:

- **Search**: Implemented via `FLEXFileBrowserSearchOperation` with async results
- **Sorting**: By name, creation date, or no sorting
- **Size calculation**: Recursive directory size computation in background threads

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:523-532](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:102-127]()

## System Logs System

The system log viewer captures and displays system logs with support for different logging APIs across iOS versions.

### Log Controller Architecture

The system uses different log controllers based on iOS version and configuration:

```mermaid
graph TD
    FSLV["FLEXSystemLogViewController"] --> LogControllerSelection{"Log Controller Selection"}
    
    LogControllerSelection --> OSLogAvailable{"FLEXOSLogAvailable() && !FLEXNSLogHookWorks"}
    OSLogAvailable -->|Yes| FOLC["FLEXOSLogController"]
    OSLogAvailable -->|No| FALC["FLEXASLLogController"]
    
    FOLC --> OSLogAPI["os_log API"]
    FALC --> ASLAPI["ASL API"]
    
    FSLV --> FSLC["FLEXSystemLogCell"]
    FSLV --> FMLS["FLEXMutableListSection"]
    
    FSLV --> FilterSupport["Filter & Search Support"]
    FSLV --> ToolbarActions["Toolbar Actions"]
    ToolbarActions --> ScrollToBottom["scrollToLastRow"]
    ToolbarActions --> Settings["showLogSettings"]
```

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:108-112]()

### OS Log Hooking Mechanism

The system log viewer includes a sophisticated mechanism to disable `os_log` when requested by the user:

```mermaid
graph TD
    LoadTime["+load Method"] --> CheckSettings["NSUserDefaults.flex_disableOSLog"]
    CheckSettings -->|Enabled| SetupHook["Setup os_log Hook"]
    
    SetupHook --> LoadLibrary["dlopen libsystem_trace.dylib"]
    LoadLibrary --> GetSymbol["dlsym os_log_shim_enabled"]
    GetSymbol --> FishHook["flex_rebind_symbols"]
    
    FishHook --> TestHook["Test Hook Works"]
    TestHook -->|Failed| TrySubstrate["Try Substrate Hook"]
    TrySubstrate --> MSHookFunction["MSHookFunction"]
    
    TestHook -->|Success| HookActive["FLEXNSLogHookWorks = YES"]
    MSHookFunction --> HookActive
    
    HookActive --> ReplaceFunction["my_os_log_shim_enabled returns NO"]
```

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:44-88](), [Classes/Utility/Runtime/flex_fishhook.h:1-78](), [Classes/Utility/Runtime/flex_fishhook.c:1-291]()

### Log Message Display

System logs are displayed using a custom cell format with support for filtering and highlighting:

- **Cell Type**: `FLEXSystemLogCell` with dynamic height calculation
- **Filtering**: Real-time search through log message text content
- **Auto-scroll**: Follows new messages when user is near bottom
- **Context Menu**: Copy log message text support

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:139-163](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:172-191]()

### Settings and Configuration

The system log viewer provides configuration options through an alert-based settings interface:

| Setting | Purpose | Default |
|---------|---------|---------|
| Disable os_log | Force use of ASL instead of os_log | NO |
| Persistent logging | Cache os_log messages at launch | NO |

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:201-236]()

## Integration with FLEX Globals

Both systems integrate with FLEX through the `FLEXGlobalsEntry` protocol, providing standardized entry points:

```mermaid
graph TD
    FGV["FLEXGlobalsViewController"] --> GlobalsEntries["Global Entry Points"]
    
    GlobalsEntries --> FFBC1["FLEXFileBrowserController (Bundle)"]
    GlobalsEntries --> FFBC2["FLEXFileBrowserController (Container)"]
    GlobalsEntries --> FSLV["FLEXSystemLogViewController"]
    
    FFBC1 --> BundlePath["NSBundle.mainBundle.bundlePath"]
    FFBC2 --> ContainerPath["NSHomeDirectory()"]
    FSLV --> SystemLogs["System Log Stream"]
    
    FGV --> DisplayTitles["Entry Titles"]
    DisplayTitles --> Bundle["📁 Browse Bundle Directory"]
    DisplayTitles --> Container["📁 Browse Container Directory"] 
    DisplayTitles --> Logs["⚠️ System Log"]
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:241-247]()

---

# Page: Database Browser

# Database Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXDatabaseManager.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXDatabaseManager.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDefines.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDefines.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableColumnHeader.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableColumnHeader.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableColumnHeader.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableColumnHeader.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableLeftCell.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableLeftCell.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableLeftCell.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableLeftCell.m)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.h](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.h)
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m](Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m)

</details>



The Database Browser is a core component of FLEX that allows developers to inspect, query, and modify SQLite and Realm databases within their iOS applications at runtime. It provides a table-oriented view of database contents along with tools for executing custom SQL queries and performing data manipulation operations.

## Overview

The Database Browser system enables:

1. Browsing tables within SQLite and Realm databases
2. Viewing and sorting table contents with a multi-column display
3. Executing custom SQL queries (SQLite only)
4. Modifying database contents (adding/deleting rows)
5. Inspecting data with detailed row views

For information about file browsing (including locating database files), see [File Browser](#6.1).

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m]()

## Architecture

The Database Browser follows a layered architecture with clear separation between UI components and database access logic.

```mermaid
graph TD
    A["FLEXTableListViewController"] -->|"selectionHandler calls"| B["FLEXTableContentViewController"]
    A -->|"queryAllTables()"| C["FLEXDatabaseManager"]
    A -->|"queryAllDataInTable()"| C
    A -->|"queryAllColumnsOfTable()"| C
    A -->|"queryRowIDsInTable()"| C
    
    B -->|"initializes"| D["FLEXMultiColumnTableView"]
    B -->|"calls reloadTableDataFromDB"| C
    
    C -->|"FLEXSQLiteDatabaseManager"| E["sqlite3_prepare_v2()"]
    C -->|"FLEXSQLiteDatabaseManager"| F["sqlite3_step()"]
    C -->|"FLEXRealmDatabaseManager"| G["RLMRealm.allObjects()"]
    
    E --> H["SQLite Database"]
    F --> H
    G --> I["Realm Database"]
```

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:71-82]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:343-357]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m:154-202]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m:86-100]()

### Database Manager Protocol

At the core of the Database Browser is the `FLEXDatabaseManager` protocol, which provides an abstraction layer over different database types.

```mermaid
classDiagram
    class FLEXDatabaseManager {
        <<protocol>>
        +managerForDatabase(path): instancetype
        +queryAllTables(): NSArray~NSString~
        +queryAllColumnsOfTable(tableName): NSArray~NSString~
        +queryAllDataInTable(tableName): NSArray~NSArray~
        +queryRowIDsInTable(tableName): NSArray~NSString~ [optional]
        +executeStatement(SQLStatement): FLEXSQLResult [optional]
    }
    
    class FLEXSQLiteDatabaseManager {
        -db: sqlite3*
        -path: NSString
        -lastResult: FLEXSQLResult
        +lastRowID: NSInteger
        +executeStatement(statement, arguments): FLEXSQLResult
    }
    
    class FLEXRealmDatabaseManager {
        -path: NSString
        -realm: RLMRealm
    }
    
    FLEXDatabaseManager <|.. FLEXSQLiteDatabaseManager
    FLEXDatabaseManager <|.. FLEXRealmDatabaseManager
```

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXDatabaseManager.h:18-35]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m:25-329]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m:27-102]()

## Database Support

The Database Browser provides specialized support for two database types:

1. **SQLite Databases**: Full support including custom SQL queries and data modification
2. **Realm Databases**: Read-only support for browsing tables and data

### SQLite Support

SQLite databases are supported through the `FLEXSQLiteDatabaseManager` which interacts directly with the SQLite C API. The system recognizes the following file extensions:

- `.db`
- `.sqlite`  
- `.sqlite3`

The manager supports:
- Opening and closing database connections
- Executing SQL statements with bound parameters
- Retrieving table structure and data
- Modifying data (INSERT, UPDATE, DELETE)

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m:25-329]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:174-176]()

### Realm Support

Realm database support is provided through the `FLEXRealmDatabaseManager` which uses the Realm Objective-C API. The system recognizes the `.realm` file extension.

Realm support is dynamically detected - if the Realm framework is not linked in the application, this functionality is disabled.

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m:27-102]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:179-183]()

## User Interface Components

The Database Browser UI consists of several specialized components that work together to provide a responsive, interactive interface.

### Table List View

`FLEXTableListViewController` displays all tables in a database and serves as the entry point to the Database Browser.

Features:
- Displays a searchable list of tables
- Shows table count
- Provides a "Compose Query" button for SQLite databases
- Handles selection and navigation to table contents

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:31-85]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:142-153]()

### Table Content View

`FLEXTableContentViewController` displays the contents of a selected table with a multi-column layout.

```mermaid
graph TD
    A["FLEXTableContentViewController"] -->|"initializes"| B["FLEXMultiColumnTableView"]
    A -->|"queries"| C["FLEXDatabaseManager"]
    A -->|"displays row details"| D["FLEXTableRowDataViewController"]
    
    subgraph "UI Components"
        B -->|"contains"| E["Header ScrollView"]
        B -->|"contains"| F["Content ScrollView"]
        B -->|"contains"| G["Left TableView"]
    end
    
    subgraph "Operations"
        A -->|"supports"| H["Row Deletion"]
        A -->|"supports"| I["Row Addition"]
        A -->|"supports"| J["Column Sorting"]
    end
```

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:30-358]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:74-97]()

### Multi-Column Table View

`FLEXMultiColumnTableView` is a specialized UI component that displays tabular data with synchronized horizontal and vertical scrolling. It consists of four synchronized scroll views and table views to create a spreadsheet-like interface.

#### Component Architecture

```mermaid
graph TD
    A["FLEXMultiColumnTableView"] --> B["headerScrollView"]
    A --> C["contentScrollView"] 
    A --> D["leftTableView"]
    A --> E["leftHeader"]
    
    B --> F["FLEXTableColumnHeader views"]
    C --> G["contentTableView"]
    G --> H["FLEXDBQueryRowCell"]
    D --> I["FLEXTableLeftCell"]
    
    J["scrollViewDidScroll:"] -->|"synchronizes"| B
    J -->|"synchronizes"| C
    J -->|"synchronizes"| D
    J -->|"synchronizes"| G
```

Key features:
- Fixed left column (`leftTableView`) for row indices  
- Fixed top header (`headerScrollView`) for column names with sort indicators
- Content area (`contentTableView`) in a scrollable container (`contentScrollView`)
- Synchronized scrolling via `scrollViewDidScroll:` delegate method
- Support for column sorting through header tap gestures
- Dynamic column width calculation based on content

The synchronization is handled by the `scrollViewDidScroll:` method which ensures all four scroll views move together when any one is scrolled.

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m:15-38]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m:105-146]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m:258-271]()

## User Interactions

The Database Browser provides several interactive features to examine and modify database content.

### Table Selection

From the Table List View, users can select a table to view its contents. The system retrieves the table structure and data, then presents it in the Table Content View.

Code flow:
1. User selects table from `FLEXTableListViewController`
2. Selection handler calls `queryAllDataInTable:`, `queryAllColumnsOfTable:`, and `queryRowIDsInTable:` on the database manager
3. System creates `FLEXTableContentViewController` with columns, rows, rowIDs, tableName, and database manager
4. Navigation controller pushes the new view controller

```objective-c
self.tables.selectionHandler = ^(FLEXTableListViewController *host, NSString *tableName) {
    NSArray *rows = [host.dbm queryAllDataInTable:tableName];
    NSArray *columns = [host.dbm queryAllColumnsOfTable:tableName];
    NSArray *rowIDs = [host.dbm queryRowIDsInTable:tableName];
    UIViewController *resultsScreen = [FLEXTableContentViewController
        columns:columns rows:rows rowIDs:rowIDs tableName:tableName database:host.dbm
    ];
    [host.navigationController pushViewController:resultsScreen animated:YES];
};
```

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:71-82]()

### Custom SQL Queries (SQLite Only)

For SQLite databases, users can execute custom SQL queries:

1. User taps the "Compose Query" button
2. System presents an alert with a text field for SQL input
3. System executes the query and displays results in a new Table Content View
4. If an error occurs, system shows the error message with an option to edit the query

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableListViewController.m:95-137]()

### Data Manipulation

The Table Content View provides tools for manipulating database content:

#### Row Inspection

When a row is selected, a dialog appears with options to:
- View full row details
- Copy row data
- Copy row data as CSV
- Delete the row (for SQLite databases)

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:153-198]()

#### Row Addition (SQLite Only)

Users can add new rows to tables in SQLite databases:
1. User taps the "+" button (enabled only when `canRefresh` returns YES)
2. System presents `FLEXAlert` with a text field for comma-separated values
3. System constructs an INSERT statement: `INSERT INTO [tableName] VALUES (user_input)`
4. System calls `executeStatementAndShowResult:completion:` to execute the statement
5. On success, calls `reloadTableDataFromDB` to refresh the display

The add button is configured in `setupToolbarItems` and is only enabled for tables that have both a table name and a database manager that supports the `executeStatement:` method.

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:257-276]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:298-319]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:99-101]()

#### Row Deletion (SQLite Only)

Users can delete specific rows or all rows in a table:
- Single row: Select a row and choose "Delete" from the options dialog
- All rows: Tap the trash button and confirm the deletion

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:179-194]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:278-296]()

### Data Sorting

The Multi-Column Table View supports sorting table data by any column:
1. User taps a column header (`FLEXTableColumnHeader`)
2. Tap gesture calls `contentHeaderTap:` which determines the new sort column and type
3. System sorts table data using `sortedArrayWithOptions:usingComparator:`
4. Sort comparator handles NULL values, numeric comparison, and string comparison
5. Sort type cycles: None → Ascending → Descending → Ascending...
6. Visual indicators (⬆️/⬇️) update in the header to show current sort state

The sorting algorithm prioritizes NULL values as smallest, then attempts numeric comparison if both values support it, falling back to string comparison.

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableContentViewController.m:201-235]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXMultiColumnTableView.m:193-211]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXTableColumnHeader.m:45-58]()

## Example Usage Scenarios

### Scenario 1: Inspecting a User Settings Table

1. Open FLEX explorer
2. Navigate to Global State > File Browser
3. Locate and select the application's SQLite database file
4. From the table list, select "UserSettings"
5. Examine the table structure and data
6. Tap a specific row to view detailed settings

### Scenario 2: Debugging Data Integrity

1. Open FLEX explorer
2. Navigate to the Database Browser
3. Select a database and table
4. Execute a custom SQL query to check for invalid records
5. Check specific rows for proper data relationships

## Implementation Details

### Result Handling

The `FLEXSQLResult` class encapsulates the result of SQL operations. It can represent:
- A successful query with columns and rows
- A successful statement execution with a message
- An error with an error message

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.h:13-46]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLResult.m:12-53]()

### Database Connection Management

Database connections are managed automatically:
- Connections are opened when needed and closed when the manager is deallocated
- Statements are properly finalized to prevent memory leaks
- Errors from the database engine are captured and reported

Sources:
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXSQLiteDatabaseManager.m:46-98]()
- [Classes/GlobalStateExplorers/DatabaseBrowser/FLEXRealmDatabaseManager.m:55-67]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Utility/FLEXUtility.h](Classes/Utility/FLEXUtility.h)
- [Classes/Utility/FLEXUtility.m](Classes/Utility/FLEXUtility.m)

</details>



This document covers the essential utility functions and helper classes that provide common operations used throughout the FLEX framework. These utilities handle low-level operations such as UI inspection, data formatting, network processing, and runtime manipulation that form the foundation for FLEX's debugging capabilities.

For runtime introspection and object examination utilities, see [Runtime Utilities](#5.1). For persistent configuration management, see [Configuration and Settings](#7.2).

## FLEXUtility Class Overview

The `FLEXUtility` class serves as the central collection of utility methods used across FLEX components. It provides static methods organized into several functional categories:

```mermaid
graph TB
    subgraph "FLEXUtility Categories"
        WM["Window Management<br/>appKeyWindow, activeScene"]
        VI["View Inspection<br/>descriptionForView, previewImageForView"]
        DF["Data Formatting<br/>stringForCGRect, prettyJSONStringFromData"]
        NU["Network Utilities<br/>statusCodeStringFromURLResponse"]
        RU["Runtime Utilities<br/>swizzledSelectorForSelector"]
        DU["Drawing Utilities<br/>circularImageWithColor"]
    end
    
    subgraph "FLEX Components Using Utilities"
        NM["Network Monitoring"]
        OE["Object Exploration"]  
        VH["View Hierarchy"]
        GSE["Global State Explorers"]
    end
    
    WM --> VH
    VI --> OE
    VI --> VH
    DF --> OE
    DF --> GSE
    NU --> NM
    RU --> NM
    RU --> OE
    DU --> VH
```

Sources: [Classes/Utility/FLEXUtility.h:20-63](), [Classes/Utility/FLEXUtility.m:35-533]()

## Window and UI Management Utilities

These utilities handle window hierarchy navigation and UI controller discovery, essential for FLEX's overlay interface management.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `appKeyWindow` | Gets the application's key window, excluding FLEXWindow | `UIWindow *` |
| `activeScene` | Finds the active UIWindowScene (iOS 13+) | `UIWindowScene *` |
| `allWindows` | Returns all application windows using private API | `NSArray<UIWindow *> *` |
| `topViewControllerInWindow:` | Finds the topmost view controller in a window | `UIViewController *` |

```mermaid
graph TD
    FU["FLEXUtility"]
    AKW["appKeyWindow"]
    AS["activeScene"] 
    AW["allWindows"]
    TVCW["topViewControllerInWindow:"]
    
    FU --> AKW
    FU --> AS
    FU --> AW
    FU --> TVCW
    
    AKW --> FW["FLEXWindow<br/>previousKeyWindow"]
    AS --> USS["UIApplication<br/>connectedScenes"]
    AW --> PWA["Private API<br/>allWindowsIncludingInternalWindows:onlyVisibleWindows:"]
    TVCW --> PVC["presentedViewController<br/>traversal"]
```

The `appKeyWindow` method implements special logic to handle `FLEXWindow` instances by returning their `previousKeyWindow` property, ensuring FLEX's overlay doesn't interfere with window detection.

Sources: [Classes/Utility/FLEXUtility.m:37-76](), [Classes/Utility/FLEXUtility.m:421-443]()

## View Inspection and Description Utilities

These methods provide detailed information about views and view controllers, supporting FLEX's view hierarchy exploration features.

```mermaid
graph LR
    subgraph "View Description Pipeline"
        V["UIView"] --> DFV["descriptionForView:includingFrame:"]
        DFV --> VCD["viewControllerForView:"]
        DFV --> AX["Accessibility Info"]
        DFV --> FR["Frame String"]
    end
    
    subgraph "Image Generation"
        V2["UIView/CALayer"] --> PIV["previewImageForView:"]
        V2 --> PIL["previewImageForLayer:"]
        PIV --> CTX["Graphics Context"]
        PIL --> RC["renderInContext:"]
    end
    
    subgraph "String Formatting"
        CGR["CGRect"] --> SFCR["stringForCGRect:"]
        PTR["void*"] --> PTS["pointerToString:"]
        OBJ["id"] --> AOO["addressOfObject:"]
    end
```

Key view inspection methods:

- `descriptionForView:includingFrame:` - Creates comprehensive view descriptions including class, view controller, frame, and accessibility information
- `viewControllerForView:` - Uses private `_viewDelegate` property to find associated view controller
- `viewControllerForAncestralView:` - Uses private `_viewControllerForAncestor` method for hierarchical lookup
- `previewImageForView:` / `previewImageForLayer:` - Generate preview images using graphics contexts

Sources: [Classes/Utility/FLEXUtility.m:91-163](), [Classes/Utility/FLEXUtility.h:32-43]()

## Data Formatting and Processing Utilities

These utilities handle various data formatting tasks, from basic type conversion to complex data processing.

| Category | Methods | Purpose |
|----------|---------|---------|
| **String Formatting** | `stringForCGRect:`, `pointerToString:`, `addressOfObject:` | Convert objects to string representations |
| **HTML Processing** | `stringByEscapingHTMLEntitiesInString:` | Escape HTML entities for display |
| **JSON Processing** | `prettyJSONStringFromData:`, `isValidJSONData:` | Format and validate JSON data |
| **Image Processing** | `thumbnailedImageWithMaxPixelDimension:fromImageData:` | Generate thumbnails from image data |
| **Compression** | `inflatedDataFromCompressedData:` | Decompress gzip/deflate data |

The JSON formatting implementation handles pretty-printing with forward slash unescaping:

```mermaid
graph TD
    JD["JSON Data"] --> JSS["NSJSONSerialization"]
    JSS --> JO["JSON Object"]
    JO --> VJO{"Valid JSON?"}
    VJO -->|Yes| PP["Pretty Print"]
    VJO -->|No| UTF8["UTF8 String"]
    PP --> US["Unescape Slashes"]
    US --> FS["Final String"]
    UTF8 --> FS
```

Sources: [Classes/Utility/FLEXUtility.m:214-414](), [Classes/Utility/FLEXUtility.h:42-54]()

## Network Utilities

Specialized utilities for processing network requests and responses, supporting FLEX's network monitoring features.

```mermaid
graph TB
    subgraph "Network Response Processing"
        UR["NSURLResponse"] --> SCR["statusCodeStringFromURLResponse:"]
        UR --> ESC["isErrorStatusCodeFromURLResponse:"]
        SCR --> HSR["NSHTTPURLResponse"]
        ESC --> SC["statusCode >= 400"]
    end
    
    subgraph "Request Processing"  
        REQ["NSURLRequest"] --> HCE["hasCompressedContentEncoding:"]
        REQ --> QS["Query String"]
        QS --> IFQS["itemsFromQueryString:"]
        IFQS --> QI["NSURLQueryItem[]"]
    end
    
    subgraph "Duration Formatting"
        TI["NSTimeInterval"] --> SRD["stringFromRequestDuration:"]
        SRD --> MS["< 1s: Xms"]
        SRD --> SEC1["< 10s: X.XXs"] 
        SRD --> SEC2[">= 10s: X.Xs"]
    end
```

Key network processing features:
- Duration formatting with appropriate precision based on time ranges
- Status code formatting with localized descriptions  
- Query string parsing into `NSURLQueryItem` arrays
- Compression detection for gzip/deflate content

Sources: [Classes/Utility/FLEXUtility.m:295-419](), [Classes/Utility/FLEXUtility.h:47-54]()

## Runtime and Swizzling Utilities

Advanced utilities for runtime manipulation and method swizzling, enabling FLEX's dynamic inspection capabilities.

```mermaid
graph TD
    subgraph "Method Swizzling Pipeline"
        OS["Original Selector"] --> SSS["swizzledSelectorForSelector:"]
        SSS --> RS["Random Swizzled Selector"]
        OS --> RIKS["replaceImplementationOfKnownSelector:onClass:withBlock:swizzledSelector:"]
        RIKS --> IMP["imp_implementationWithBlock"]
        IMP --> ME["method_exchangeImplementations"]
    end
    
    subgraph "Method Introspection"
        CLS["Class"] --> SEL["Selector"]
        SEL --> IRBDNIS["instanceRespondsButDoesNotImplementSelector:class:"]
        IRBDNIS --> CML["class_copyMethodList"]
        CML --> MN["method_getName"]
    end
    
    subgraph "Complex Swizzling"
        RIS["replaceImplementationOfSelector:withSelector:forClass:withMethodDescription:implementationBlock:undefinedBlock:"]
        RIS --> IB["implementationBlock"]
        RIS --> UB["undefinedBlock"]
        RIS --> OM["oldMethod exists?"]
        OM -->|Yes| EX["Exchange implementations"]
        OM -->|No| ADD["Add method"]
    end
```

The swizzling utilities provide:
- **Safe swizzling**: Check method existence before swizzling
- **Unique selector generation**: Use random numbers to avoid conflicts
- **Flexible implementation**: Support both known and unknown methods
- **Block-based implementations**: Convert blocks to method implementations

Sources: [Classes/Utility/FLEXUtility.m:453-533](), [Classes/Utility/FLEXUtility.h:56-62]()

## Constructor Control Mechanism

FLEX provides a global mechanism to control whether its constructors should run, allowing applications to disable FLEX initialization in certain environments.

```mermaid
graph TD
    FCSR["FLEXConstructorsShouldRun()"]
    FCSR --> DIS{"FLEX_DISABLE_CTORS?"}
    DIS -->|Yes| NO["return NO"]
    DIS -->|No| ENV["Check Environment"]
    
    ENV --> GETENV["getenv('FLEX_SKIP_INIT')"]
    ENV --> USD["NSUserDefaults 'FLEX_SKIP_INIT'"]
    GETENV --> SET["Set to NO"]
    USD --> SET
    SET --> CACHE["Cache Result"]
    CACHE --> RET["Return Cached Value"]
```

The constructor control mechanism:
- Checks compile-time `FLEX_DISABLE_CTORS` flag
- Examines `FLEX_SKIP_INIT` environment variable  
- Checks `FLEX_SKIP_INIT` in `NSUserDefaults`
- Caches the result using `dispatch_once` for performance

Sources: [Classes/Utility/FLEXUtility.m:17-33]()

## Drawing and Visual Utilities

Specialized utilities for creating visual elements used in FLEX's interface.

| Method | Purpose | Usage |
|--------|---------|-------|
| `consistentRandomColorForObject:` | Generate consistent colors based on object address | View hierarchy visualization |
| `circularImageWithColor:radius:` | Create circular colored images | UI indicators and badges |
| `hierarchyIndentPatternColor` | Pattern color for hierarchy indentation | View hierarchy display with dark mode support |

The hierarchy indent pattern includes sophisticated dark mode support using dynamic color providers on iOS 13+.

Sources: [Classes/Utility/FLEXUtility.m:86-204](), [Classes/Utility/FLEXUtility.h:32-41]()

---

# Page: FLEXUtility

# FLEXUtility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Utility/FLEXUtility.h](Classes/Utility/FLEXUtility.h)
- [Classes/Utility/FLEXUtility.m](Classes/Utility/FLEXUtility.m)

</details>



FLEXUtility is the core utility class that provides essential helper functions used throughout the FLEX debugging framework. It serves as the foundational layer offering utilities for UI inspection, networking, runtime manipulation, string processing, and application introspection. This class acts as a centralized collection of commonly-needed operations that support FLEX's debugging capabilities across all major feature systems.

For runtime introspection and object manipulation, see [Runtime Utilities](#5.1). For network-specific functionality beyond basic utilities, see [Network Observer and Recorder](#4.1).

## Architecture Overview

FLEXUtility sits at the foundation layer of the FLEX architecture, providing services to all major feature systems:

```mermaid
graph TB
    subgraph "Feature Systems Layer"
        NS["FLEXNetworkObserver"]
        OE["FLEXObjectExplorer"]
        GSE["Global State Explorers"]
        VH["View Hierarchy Inspector"]
    end
    
    subgraph "Foundation Layer"
        FU["FLEXUtility<br/>Core Utilities"]
        RU["FLEXRuntimeUtility<br/>Runtime Operations"]
    end
    
    subgraph "System Layer"
        UIKit["UIKit Framework"]
        Runtime["Objective-C Runtime"]
        Network["URL Loading System"]
    end
    
    NS --> FU
    OE --> FU
    GSE --> FU
    VH --> FU
    
    FU --> UIKit
    FU --> Runtime
    FU --> Network
    RU --> FU
    
    style FU fill:#e1f5fe
```

*Sources: [Classes/Utility/FLEXUtility.h:1-64](), [Classes/Utility/FLEXUtility.m:1-534]()*

## Utility Categories

FLEXUtility organizes its functionality into several distinct categories, each serving specific aspects of the debugging framework:

```mermaid
graph TD
    FU["FLEXUtility"]
    
    subgraph "Window Management"
        AKW["appKeyWindow"]
        AS["activeScene"]
        AW["allWindows"]
        TVCW["topViewControllerInWindow:"]
    end
    
    subgraph "View Inspection"
        DFV["descriptionForView:includingFrame:"]
        SFCR["stringForCGRect:"]
        VCFV["viewControllerForView:"]
        PIV["previewImageForView:"]
        PIL["previewImageForLayer:"]
    end
    
    subgraph "Network Utilities"
        SFRD["stringFromRequestDuration:"]
        SCSUR["statusCodeStringFromURLResponse:"]
        IFQS["itemsFromQueryString:"]
        PJSFD["prettyJSONStringFromData:"]
        IDCD["inflatedDataFromCompressedData:"]
    end
    
    subgraph "Runtime Swizzling"
        SSS["swizzledSelectorForSelector:"]
        IRDS["instanceRespondsButDoesNotImplementSelector:class:"]
        RIOKS["replaceImplementationOfKnownSelector:onClass:withBlock:swizzledSelector:"]
    end
    
    subgraph "String Processing"
        PTS["pointerToString:"]
        AOO["addressOfObject:"]
        SEHE["stringByEscapingHTMLEntitiesInString:"]
    end
    
    subgraph "Image Processing"
        CIWC["circularImageWithColor:radius:"]
        HIPC["hierarchyIndentPatternColor"]
        TIMP["thumbnailedImageWithMaxPixelDimension:fromImageData:"]
    end
    
    FU --> AKW
    FU --> AS
    FU --> AW
    FU --> TVCW
    FU --> DFV
    FU --> SFCR
    FU --> VCFV
    FU --> PIV
    FU --> PIL
    FU --> SFRD
    FU --> SCSUR
    FU --> IFQS
    FU --> PJSFD
    FU --> IDCD
    FU --> SSS
    FU --> IRDS
    FU --> RIOKS
    FU --> PTS
    FU --> AOO
    FU --> SEHE
    FU --> CIWC
    FU --> HIPC
    FU --> TIMP
```

*Sources: [Classes/Utility/FLEXUtility.h:20-63](), [Classes/Utility/FLEXUtility.m:35-533]()*

## Window and Scene Management

FLEXUtility provides utilities for managing application windows and scenes, particularly important for FLEX's overlay functionality:

| Method | Purpose | Key Implementation Detail |
|--------|---------|---------------------------|
| `appKeyWindow` | Returns app's key window, excluding FLEX windows | Checks if key window is FLEXWindow and returns `previousKeyWindow` if so |
| `activeScene` | Gets the first active UIWindowScene | Iterates through connected scenes looking for foreground active UIWindowScene |
| `allWindows` | Returns all windows including internal ones | Uses obfuscated selector to call private UIWindow method |
| `topViewControllerInWindow:` | Finds topmost presented view controller | Traverses `presentedViewController` chain |

The `appKeyWindow` method is particularly important as it ensures FLEX doesn't interfere with its own window management:

```mermaid
flowchart TD
    Start["appKeyWindow called"]
    GetKeyWindow["Get UIApplication.sharedApplication.keyWindow"]
    CheckFlex{"Is FLEXWindow?"}
    ReturnPrevious["Return window.previousKeyWindow"]
    ReturnCurrent["Return current window"]
    CheckWindows["Iterate through all windows"]
    FindKeyWindow{"Find isKeyWindow?"}
    CheckFlexLoop{"Is FLEXWindow?"}
    ReturnPreviousLoop["Return window.previousKeyWindow"]
    ReturnCurrentLoop["Return current window"]
    ReturnNil["Return nil"]
    
    Start --> GetKeyWindow
    GetKeyWindow --> CheckFlex
    CheckFlex -->|Yes| ReturnPrevious
    CheckFlex -->|No| ReturnCurrent
    GetKeyWindow -->|nil| CheckWindows
    CheckWindows --> FindKeyWindow
    FindKeyWindow -->|Yes| CheckFlexLoop
    CheckFlexLoop -->|Yes| ReturnPreviousLoop
    CheckFlexLoop -->|No| ReturnCurrentLoop
    FindKeyWindow -->|No| ReturnNil
```

*Sources: [Classes/Utility/FLEXUtility.m:37-76](), [Classes/Utility/FLEXUtility.m:421-443]()*

## View Inspection Utilities

These utilities support FLEX's view hierarchy exploration and debugging capabilities:

### View Description Generation

The `descriptionForView:includingFrame:` method creates comprehensive view descriptions by combining class information, view controller context, frame data, and accessibility information:

```mermaid
flowchart TD
    Start["descriptionForView:includingFrame: called"]
    GetClass["Get view class description"]
    GetVC["Get associated view controller"]
    AddVC{"View controller found?"}
    AppendVC["Append view controller class in parentheses"]
    CheckFrame{"Include frame?"}
    AppendFrame["Append frame string"]
    CheckA11y{"Has accessibility label or identifier?"}
    AppendA11y["Append accessibility info with · separator"]
    Return["Return complete description"]
    
    Start --> GetClass
    GetClass --> GetVC
    GetVC --> AddVC
    AddVC -->|Yes| AppendVC
    AddVC -->|No| CheckFrame
    AppendVC --> CheckFrame
    CheckFrame -->|Yes| AppendFrame
    CheckFrame -->|No| CheckA11y
    AppendFrame --> CheckA11y
    CheckA11y -->|Yes| AppendA11y
    CheckA11y -->|No| Return
    AppendA11y --> Return
```

### View Controller Association

FLEXUtility provides two methods for finding associated view controllers:
- `viewControllerForView:` - Uses private `_viewDelegate` property
- `viewControllerForAncestralView:` - Uses private `_viewControllerForAncestor` property

*Sources: [Classes/Utility/FLEXUtility.m:91-133](), [Classes/Utility/FLEXUtility.m:135-159]()*

## Network Utilities

FLEXUtility provides specialized utilities for network request processing and display:

| Utility Category | Methods | Purpose |
|------------------|---------|---------|
| **Duration Formatting** | `stringFromRequestDuration:` | Formats request duration with appropriate units (ms/s) |
| **Status Code Processing** | `statusCodeStringFromURLResponse:`, `isErrorStatusCodeFromURLResponse:` | Formats HTTP status codes and identifies errors |
| **Query Processing** | `itemsFromQueryString:` | Parses URL query strings into NSURLQueryItem arrays |
| **JSON Processing** | `prettyJSONStringFromData:`, `isValidJSONData:` | Pretty-prints JSON and validates JSON data |
| **Compression** | `inflatedDataFromCompressedData:`, `hasCompressedContentEncoding:` | Handles gzip/deflate decompression |

The JSON processing includes forward slash unescaping for cleaner output, and the compression utilities use zlib for gzip/deflate handling.

*Sources: [Classes/Utility/FLEXUtility.m:295-419]()*

## Runtime and Swizzling Utilities

FLEXUtility provides low-level runtime manipulation capabilities essential for FLEX's method swizzling and introspection:

### Method Swizzling Architecture

```mermaid
flowchart TD
    subgraph "Swizzling Utilities"
        SSS["swizzledSelectorForSelector:"]
        IRDS["instanceRespondsButDoesNotImplementSelector:class:"]
        RIOKS["replaceImplementationOfKnownSelector:onClass:withBlock:swizzledSelector:"]
        RIS["replaceImplementationOfSelector:withSelector:forClass:withMethodDescription:implementationBlock:undefinedBlock:"]
    end
    
    subgraph "Runtime Operations"
        GenSel["Generate unique selector name"]
        CheckImpl["Check method implementation"]
        SwizzleKnown["Swizzle known methods"]
        SwizzleAny["Swizzle any methods"]
    end
    
    SSS --> GenSel
    IRDS --> CheckImpl
    RIOKS --> SwizzleKnown
    RIS --> SwizzleAny
    
    GenSel --> CheckImpl
    CheckImpl --> SwizzleKnown
    CheckImpl --> SwizzleAny
```

### Key Swizzling Features

- **Unique Selector Generation**: `swizzledSelectorForSelector:` creates unique selector names using `arc4random()`
- **Implementation Checking**: `instanceRespondsButDoesNotImplementSelector:class:` safely checks if a class responds to but doesn't implement a selector
- **Safe Swizzling**: Both swizzling methods include safety checks to prevent crashes from missing methods

*Sources: [Classes/Utility/FLEXUtility.m:453-532]()*

## String and Data Processing

FLEXUtility includes various string manipulation and data processing utilities:

### String Utilities
- `pointerToString:` and `addressOfObject:` - Convert memory addresses to strings for debugging display
- `stringByEscapingHTMLEntitiesInString:` - Escapes HTML entities for safe display in web views
- `stringForCGRect:` - Formats CGRect structures as readable strings

### Data Processing
- Image thumbnail generation using Core Graphics ImageIO framework
- HTML entity escaping with comprehensive character mapping
- Application information extraction from bundle properties

*Sources: [Classes/Utility/FLEXUtility.m:206-293]()*

## Constructor Control

The global function `FLEXConstructorsShouldRun()` provides control over FLEX initialization:

```mermaid
flowchart TD
    Start["FLEXConstructorsShouldRun() called"]
    CheckDisable{"FLEX_DISABLE_CTORS defined?"}
    ReturnNo["Return NO"]
    CheckOnce{"First call?"}
    CheckEnv{"FLEX_SKIP_INIT environment variable set?"}
    CheckDefaults{"FLEX_SKIP_INIT user default set?"}
    SetNo["Set storage to NO"]
    ReturnStored["Return stored value"]
    
    Start --> CheckDisable
    CheckDisable -->|Yes| ReturnNo
    CheckDisable -->|No| CheckOnce
    CheckOnce -->|Yes| CheckEnv
    CheckOnce -->|No| ReturnStored
    CheckEnv -->|Yes| SetNo
    CheckEnv -->|No| CheckDefaults
    CheckDefaults -->|Yes| SetNo
    CheckDefaults -->|No| ReturnStored
    SetNo --> ReturnStored
```

This function allows developers to disable FLEX initialization through compile-time flags, environment variables, or user defaults.

*Sources: [Classes/Utility/FLEXUtility.m:17-33]()*

## Integration with FLEX Components

FLEXUtility is used extensively throughout FLEX:

- **Network Monitoring**: Uses duration formatting, status code processing, JSON utilities, and compression handling
- **Object Exploration**: Uses view description generation, preview image creation, and runtime utilities  
- **Global State Explorers**: Uses window management, string processing, and application information utilities
- **UI Framework**: Uses color generation, image processing, and hierarchy visualization utilities

The utility class serves as the foundational layer that enables higher-level FLEX features to focus on their specific functionality while relying on proven, centralized utility implementations.

*Sources: [Classes/Utility/FLEXUtility.h:1-64](), [Classes/Utility/FLEXUtility.m:1-534]()*

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Manager/FLEXManager+Networking.h](Classes/Manager/FLEXManager+Networking.h)
- [Classes/Manager/FLEXManager+Networking.m](Classes/Manager/FLEXManager+Networking.m)
- [Classes/Network/FLEXNetworkSettingsController.h](Classes/Network/FLEXNetworkSettingsController.h)
- [Classes/Network/FLEXNetworkSettingsController.m](Classes/Network/FLEXNetworkSettingsController.m)
- [Classes/Utility/Categories/NSUserDefaults+FLEX.h](Classes/Utility/Categories/NSUserDefaults+FLEX.h)
- [Classes/Utility/Categories/NSUserDefaults+FLEX.m](Classes/Utility/Categories/NSUserDefaults+FLEX.m)

</details>



This document covers FLEX's persistent configuration system, which manages user preferences and runtime settings across application sessions. The system uses `NSUserDefaults` with category extensions to provide type-safe access to configuration values and includes specialized UI controllers for managing these settings.

For information about runtime utilities and object introspection, see [Runtime Utilities](#5.1). For details about the network monitoring system that these settings configure, see [Network Observer and Recorder](#4.1).

## Architecture Overview

FLEX's configuration system is built around a centralized `NSUserDefaults` category that provides persistent storage for user preferences. The system includes specialized UI controllers for different setting categories and uses notification broadcasting to update runtime components when settings change.

```mermaid
graph TD
    subgraph "UI Layer"
        NSC[FLEXNetworkSettingsController]
        OEUI["Object Explorer UI"]
        SLUI["System Log UI"]
    end
    
    subgraph "Configuration API Layer"
        NSUDC[NSUserDefaults+FLEX]
        FMN[FLEXManager+Networking]
    end
    
    subgraph "Storage Layer"
        USD[NSUserDefaults]
        PLIST["Plist Files"]
    end
    
    subgraph "Runtime Components"
        NO[FLEXNetworkObserver]
        NR[FLEXNetworkRecorder]
        OE["Object Explorer Components"]
        SL["System Log Components"]
    end
    
    subgraph "Notification System"
        NC[NSNotificationCenter]
    end
    
    NSC --> NSUDC
    OEUI --> NSUDC
    SLUI --> NSUDC
    
    FMN --> NSUDC
    NSUDC --> USD
    NSUDC --> PLIST
    
    NSUDC --> NC
    NC --> NO
    NC --> NR
    NC --> OE
    NC --> SL
    
    FMN --> NO
    FMN --> NR
```

Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.h:1-55](), [Classes/Network/FLEXNetworkSettingsController.m:1-254](), [Classes/Manager/FLEXManager+Networking.m:1-69]()

## Configuration Categories

The FLEX configuration system organizes settings into several functional categories, each with dedicated storage keys and accessor methods.

### Network Monitoring Settings

| Setting | Key | Default | Description |
|---------|-----|---------|-------------|
| Network Observer Enabled | `kFLEXDefaultsNetworkObserverEnabledKey` | NO | Controls whether network monitoring is active |
| Network Observer Mode | `kFLEXDefaultsNetworkObserverLastModeKey` | 0 | Last selected screen in network observer UI |
| Host Denylist | `kFLEXDefaultsNetworkHostDenylistKey` | Empty | Hosts to exclude from network monitoring |
| JSON Viewer Registration | `kFLEXDefaultsRegisterJSONExplorerKey` | NO | Whether to register object explorer for JSON content |

### Object Explorer Settings

| Setting | Key | Default | Description |
|---------|-----|---------|-------------|
| Hide Property Ivars | `kFLEXDefaultsHidePropertyIvarsKey` | NO | Hide instance variables backing properties |
| Hide Property Methods | `kFLEXDefaultsHidePropertyMethodsKey` | NO | Hide getter/setter methods for properties |
| Hide Private Methods | `kFLEXDefaultsHidePrivateMethodsKey` | NO | Hide private and namespaced methods |
| Show Method Overrides | `kFLEXDefaultsShowMethodOverridesKey` | NO | Display method override indicators |
| Hide Variable Previews | `kFLEXDefaultsHideVariablePreviewsKey` | NO | Hide preview values for variables |

### System and UI Settings

| Setting | Key | Default | Description |
|---------|-----|---------|-------------|
| Toolbar Top Margin | `kFLEXDefaultsToolbarTopMarginKey` | 100.0 | Top margin for FLEX toolbar |
| Cache OS Log Messages | `kFLEXDefaultsiOSPersistentOSLogKey` | NO | Enable persistent OS log caching |
| Disable OS Log | `kFLEXDefaultsDisableOSLogForceASLKey` | NO | Force use of ASL instead of os_log |
| APNS Capture Enabled | `kFLEXDefaultsAPNSCaptureEnabledKey` | NO | Enable push notification capture |

Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.h:11-24](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:11-23]()

## Storage Implementation

### NSUserDefaults Category Extensions

The `NSUserDefaults+FLEX` category provides type-safe property accessors for all configuration values:

```mermaid
graph LR
    subgraph "Property Access Pattern"
        PROP["@property (nonatomic) BOOL flex_settingName"]
        GETTER["- (BOOL)flex_settingName"]
        SETTER["- (void)setFlex_settingName:(BOOL)value"]
        KEY["extern NSString * const kFLEXDefaultsSettingNameKey"]
    end
    
    PROP --> GETTER
    PROP --> SETTER
    GETTER --> KEY
    SETTER --> KEY
    
    subgraph "Notification Broadcasting"
        SETTER --> NC[NSNotificationCenter]
        NC --> LISTENERS["Runtime Components"]
    end
```

Each setting follows a consistent pattern with:
- Public property declaration in header
- Getter method reading from `NSUserDefaults` using predefined key
- Setter method writing to `NSUserDefaults` and optionally posting notifications
- Exported string constant for the storage key

Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.h:26-54](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:48-198]()

### Specialized Storage Mechanisms

Some settings require custom storage implementations beyond standard `NSUserDefaults`:

**Host Denylist Storage**: The network host denylist is stored as a separate plist file rather than in `NSUserDefaults` to support array persistence:

```mermaid
graph TD
    GETTER["flex_networkHostDenylist getter"] --> PATH["flex_defaultsPathForFile:"]
    PATH --> PLIST["NSArray arrayWithContentsOfFile:"]
    
    SETTER["setFlex_networkHostDenylist: setter"] --> WRITE["NSArray writeToFile:atomically:"]
    WRITE --> FILEPATH["~/Library/Preferences/com.flipboard.FLEX.network_host_denylist.plist"]
```

**Toolbar Margin Default**: The toolbar top margin uses a default value of 100.0 when no explicit value is set, implemented through conditional logic in the getter.

Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.m:37-87](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:56-66]()

## UI Integration

### Network Settings Controller

The `FLEXNetworkSettingsController` provides a table view interface for configuring network monitoring settings:

```mermaid
graph TD
    subgraph "UI Controls"
        OS[observerSwitch]
        CMS[cacheMediaSwitch] 
        JVS[jsonViewerSwitch]
        CLS[cacheLimitSlider]
    end
    
    subgraph "Target-Action Connections"
        OS --> NTO["networkDebuggingToggled:"]
        CMS --> CMT["cacheMediaResponsesToggled:"]
        JVS --> JVT["jsonViewerSettingToggled:"]
        CLS --> CLA["cacheLimitAdjusted:"]
    end
    
    subgraph "Storage Updates"
        NTO --> NO[FLEXNetworkObserver.enabled]
        CMT --> NRC[FLEXNetworkRecorder shouldCacheMediaResponses]
        JVT --> USD[NSUserDefaults flex_toggleBoolForKey:]
        CLA --> CACHE[FLEXNetworkRecorder responseCacheByteLimit]
    end
```

The controller manages two table view sections:
1. **General Settings** (5 rows): Network debugging toggle, cache settings, JSON viewer option, denylist reset, and cache limit slider
2. **Host Denylist** (dynamic): Individual denylist entries with swipe-to-delete functionality

Sources: [Classes/Network/FLEXNetworkSettingsController.m:31-104](), [Classes/Network/FLEXNetworkSettingsController.m:109-252]()

### Manager Integration

The `FLEXManager+Networking` category provides programmatic access to network configuration settings:

| Property | Backing Storage | Description |
|----------|----------------|-------------|
| `networkDebuggingEnabled` | `FLEXNetworkObserver.enabled` | Enable/disable network monitoring |
| `networkResponseCacheByteLimit` | `FLEXNetworkRecorder.responseCacheByteLimit` | Response cache size limit |
| `networkRequestHostDenylist` | `FLEXNetworkRecorder.hostDenylist` | Mutable array of denied hosts |

Sources: [Classes/Manager/FLEXManager+Networking.h:13-38](), [Classes/Manager/FLEXManager+Networking.m:35-57]()

## Notification System

### Change Broadcasting

Settings that affect runtime behavior broadcast notifications when changed to update active components:

```mermaid
graph TD
    subgraph "Settings with Notifications"
        CACHE["flex_cacheOSLogMessages"]
        HIDE_IVARS["flex_explorerHidesPropertyIvars"]
        HIDE_METHODS["flex_explorerHidesPropertyMethods"]
        HIDE_PRIVATE["flex_explorerHidesPrivateMethods"]
        SHOW_OVERRIDES["flex_explorerShowsMethodOverrides"]
        HIDE_PREVIEWS["flex_explorerHidesVariablePreviews"]
    end
    
    subgraph "Notification Keys"
        CACHE --> OSLOG_KEY["kFLEXDefaultsiOSPersistentOSLogKey"]
        HIDE_IVARS --> IVARS_KEY["kFLEXDefaultsHidePropertyIvarsKey"]
        HIDE_METHODS --> METHODS_KEY["kFLEXDefaultsHidePropertyMethodsKey"]
        HIDE_PRIVATE --> PRIVATE_KEY["kFLEXDefaultsHidePrivateMethodsKey"]
        SHOW_OVERRIDES --> OVERRIDES_KEY["kFLEXDefaultsShowMethodOverridesKey"]
        HIDE_PREVIEWS --> PREVIEWS_KEY["kFLEXDefaultsHideVariablePreviewsKey"]
    end
    
    subgraph "Notification Center"
        OSLOG_KEY --> NC[NSNotificationCenter]
        IVARS_KEY --> NC
        METHODS_KEY --> NC
        PRIVATE_KEY --> NC
        OVERRIDES_KEY --> NC
        PREVIEWS_KEY --> NC
    end
    
    NC --> LISTENERS["Runtime Components"]
```

### Utility Methods

The category includes utility methods for common configuration operations:

- `flex_toggleBoolForKey:` - Toggles a boolean setting and posts notification
- `flex_defaultsPathForFile:` - Generates file paths in the Preferences directory for custom storage

Sources: [Classes/Utility/Categories/NSUserDefaults+FLEX.m:49-52](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:115-149](), [Classes/Utility/Categories/NSUserDefaults+FLEX.m:155-197]()

## Initialization and Lifecycle

### JSON Viewer Auto-registration

The networking category includes automatic JSON viewer registration during application launch when enabled:

```mermaid
graph TD
    LOAD["+load method"] --> CHECK["Check flex_registerDictionaryJSONViewerOnLaunch"]
    CHECK -->|YES| DISPATCH["dispatch_async main queue"]
    DISPATCH --> REGISTER["setCustomViewerForContentType:"]
    REGISTER --> BLOCK["JSON deserialization block"]
    BLOCK --> EXPLORER["FLEXObjectExplorerFactory"]
```

This feature allows JSON network responses to be automatically opened in the object explorer instead of a web view when the corresponding setting is enabled.

Sources: [Classes/Manager/FLEXManager+Networking.m:18-33]()

---

# Page: Build System and Distribution

# Build System and Distribution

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



This document covers the build system configuration, project structure, and distribution mechanisms for the FLEX framework. It details the Xcode project setup, build targets, dependency management, and continuous integration configuration.

For information about integrating FLEX into your project, see [Integration Guide](#9). For details about the project's internal structure and organization, see [Project Structure](#8.1).

## Project Organization

The FLEX project is organized as an Xcode framework project with a clear separation between framework code, tests, and build configuration. The project uses a standard iOS framework structure with support for both static and dynamic linking.

```mermaid
graph TB
    subgraph "Xcode Project Structure"
        PROJ["FLEX.xcodeproj"]
        WORKSPACE["FLEX.xcworkspace"]
        SCHEMES["Build Schemes"]
    end
    
    subgraph "Build Targets"
        FRAMEWORK["FLEX.framework<br/>Main Framework Target"]
        TESTS["FLEXTests.xctest<br/>Test Bundle Target"]
    end
    
    subgraph "Build Configuration"
        PBXPROJ["project.pbxproj<br/>Build Settings & File References"]
        INFOPLIST["Classes/Info.plist<br/>Framework Metadata"]
        TRAVIS[".travis.yml<br/>CI Configuration"]
    end
    
    subgraph "Build Schemes"
        FLEXSCHEME["FLEX.xcscheme<br/>Framework Build Scheme"]
        TESTSCHEME["FLEXTests.xcscheme<br/>Test Execution Scheme"]
    end
    
    PROJ --> FRAMEWORK
    PROJ --> TESTS
    PROJ --> PBXPROJ
    PROJ --> INFOPLIST
    
    SCHEMES --> FLEXSCHEME
    SCHEMES --> TESTSCHEME
    
    FRAMEWORK --> PBXPROJ
    TESTS --> PBXPROJ
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:1-244](), [FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8](), [Classes/Info.plist:1-27]()

## Build Targets and Configuration

The FLEX framework consists of two primary build targets with distinct purposes and configurations.

### Framework Target (FLEX.framework)

The main framework target compiles all FLEX source code into a distributable framework. The target includes comprehensive header visibility management and dependency linking.

| Configuration | Value |
|---------------|--------|
| Product Name | FLEX.framework |
| Bundle Identifier | `$(PRODUCT_BUNDLE_IDENTIFIER)` |
| Framework Type | Dynamic Framework |
| Deployment Target | iOS |
| Header Visibility | Public, Private, Project |

The framework target includes system library dependencies:
- `libz.dylib` for compression functionality
- `libsqlite3.dylib` for database operations

```mermaid
graph LR
    subgraph "Framework Target Build Process"
        SOURCES["Source Files<br/>Objective-C/C++"]
        HEADERS["Header Files<br/>Public/Private"]
        RESOURCES["Resources<br/>LICENSE, etc."]
        DEPENDENCIES["System Libraries<br/>libz.dylib, libsqlite3.dylib"]
    end
    
    subgraph "Build Phases"
        COMPILE["Compile Sources<br/>~200+ .m/.mm files"]
        COPYHEADERS["Copy Headers<br/>Public/Private separation"]
        COPYRESOURCES["Copy Bundle Resources<br/>LICENSE file"]
        LINKLIBS["Link Binary With Libraries<br/>System frameworks"]
    end
    
    SOURCES --> COMPILE
    HEADERS --> COPYHEADERS
    RESOURCES --> COPYRESOURCES
    DEPENDENCIES --> LINKLIBS
    
    COMPILE --> FRAMEWORK["FLEX.framework"]
    COPYHEADERS --> FRAMEWORK
    COPYRESOURCES --> FRAMEWORK
    LINKLIBS --> FRAMEWORK
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:104-105](), [FLEX.xcodeproj/project.pbxproj:128-129](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:15-22]()

### Test Target (FLEXTests.xctest)

The test target provides unit testing capabilities with specialized configuration for testing FLEX functionality without automatic initialization.

| Configuration | Value |
|---------------|--------|
| Product Name | FLEXTests.xctest |
| Bundle Type | Test Bundle |
| Host Application | None (Unit Tests) |
| Environment Variable | `FLEX_SKIP_INIT` |

The test scheme includes a critical environment variable `FLEX_SKIP_INIT` that prevents automatic FLEX initialization during testing, allowing controlled testing scenarios.

**Sources:** [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme:24-28](), [FLEX.xcodeproj/project.pbxproj:13-14]()

## Header Visibility and API Management

FLEX implements a three-tier header visibility system to control API exposure and maintain clean public interfaces.

### Public Headers

Public headers define the external API available to framework consumers. These headers are copied to the framework bundle and accessible via `#import <FLEX/HeaderName.h>`.

```mermaid
graph TD
    subgraph "Public API Headers"
        FLEX_H["FLEX.h<br/>Main Framework Header"]
        MANAGER["FLEXManager.h<br/>Central Coordinator"]
        EXPLORER["FLEXObjectExplorer.h<br/>Object Introspection"]
        FACTORY["FLEXObjectExplorerFactory.h<br/>Explorer Creation"]
    end
    
    subgraph "Public Utility Headers"
        RUNTIME["FLEXRuntime+UIKitHelpers.h<br/>Runtime Utilities"]
        MIRROR["FLEXMirror.h<br/>Reflection Engine"]
        PROPERTY["FLEXProperty.h<br/>Property Metadata"]
        METHOD["FLEXMethod.h<br/>Method Metadata"]
    end
    
    subgraph "Public UI Headers"
        TOOLBAR["FLEXExplorerToolbar.h<br/>Toolbar Interface"]
        NAVIGATION["FLEXNavigationController.h<br/>Custom Navigation"]
        EXTENSIONS["CALayer+FLEX.h<br/>Category Extensions"]
    end
    
    FLEX_H --> MANAGER
    FLEX_H --> EXPLORER
    FLEX_H --> FACTORY
```

**Sources:** [FLEX.xcodeproj/project.pbxproj:22-23](), [FLEX.xcodeproj/project.pbxproj:130-131](), [FLEX.xcodeproj/project.pbxproj:25-26]()

### Private Headers

Private headers expose internal APIs used within the framework but not intended for external consumption. These headers are included in the framework bundle but marked as private.

Key private headers include:
- `FLEXArgumentInputView.h` - Argument input system
- `FLEXNetworkObserver.h` - Network monitoring internals
- `FLEXSystemLogViewController.h` - System log display
- `FLEXFileBrowserController.h` - File browser implementation

**Sources:** [FLEX.xcodeproj/project.pbxproj:65-66](), [FLEX.xcodeproj/project.pbxproj:102-103](), [FLEX.xcodeproj/project.pbxproj:91-92]()

### Project Headers

Project headers are internal implementation details not exposed in the framework bundle. These headers contain implementation-specific classes and utilities.

## Continuous Integration

The project uses Travis CI for automated building and testing across multiple schemes and configurations.

### Travis CI Configuration

The Travis CI setup validates both the main framework and example application builds to ensure distribution quality.

```yaml
language: objective-c
xcode_workspace: FLEX.xcworkspace
xcode_sdk: iphonesimulator
matrix:
  include:
    - xcode_scheme: UICatalog
    - xcode_scheme: FLEX
```

The CI configuration includes:
- Multi-scheme building (FLEX framework and UICatalog example)
- iOS Simulator SDK targeting
- Formatted output via `xcpretty`
- Parallel build matrix execution

**Sources:** [.travis.yml:1-12]()

## Framework Metadata and Versioning

The framework metadata is defined in the standard iOS framework `Info.plist` configuration file.

### Bundle Configuration

| Key | Value | Purpose |
|-----|-------|---------|
| `CFBundleExecutable` | `$(EXECUTABLE_NAME)` | Framework executable name |
| `CFBundleIdentifier` | `$(PRODUCT_BUNDLE_IDENTIFIER)` | Bundle identifier |
| `CFBundlePackageType` | `FMWK` | Framework package type |
| `CFBundleShortVersionString` | `1.0` | Marketing version |
| `CFBundleVersion` | `$(CURRENT_PROJECT_VERSION)` | Build version |

The framework uses build system variables for dynamic configuration, allowing version and identifier management through Xcode build settings rather than hardcoded values.

**Sources:** [Classes/Info.plist:1-27]()

## Build System Dependencies

FLEX requires specific system libraries and frameworks to provide its full functionality.

### System Library Dependencies

The framework links against essential system libraries:

```mermaid
graph LR
    subgraph "FLEX Framework Dependencies"
        FLEX["FLEX.framework"]
        LIBZ["libz.dylib<br/>Compression Support"]
        SQLITE["libsqlite3.dylib<br/>Database Operations"]
        FOUNDATION["Foundation.framework<br/>Base System APIs"]
        UIKIT["UIKit.framework<br/>User Interface"]
    end
    
    FLEX --> LIBZ
    FLEX --> SQLITE
    FLEX --> FOUNDATION
    FLEX --> UIKIT
```

- **libz.dylib**: Provides compression functionality for network request/response handling
- **libsqlite3.dylib**: Enables SQLite database inspection capabilities
- **Foundation.framework**: Core system APIs and data structures
- **UIKit.framework**: User interface components and view hierarchy access

**Sources:** [FLEX.xcodeproj/project.pbxproj:104-105](), [FLEX.xcodeproj/project.pbxproj:128-129]()

## Build Phases and Compilation

The framework build process consists of multiple coordinated phases that compile source code, process headers, and package resources.

### Source Compilation

FLEX compiles approximately 200+ source files across different languages:
- Objective-C implementation files (`.m`)
- Objective-C++ implementation files (`.mm`)
- C implementation files (`.c`)

Special compilation flags are applied to specific files:
- `FLEXNewRootClass.m` is compiled with `-fno-objc-arc` to disable ARC for specific memory management requirements

### Header Processing

The build system processes headers into three categories:
1. **Public Headers**: Copied to framework bundle's `Headers` directory
2. **Private Headers**: Copied to framework bundle's `PrivateHeaders` directory  
3. **Project Headers**: Remain internal to build process

### Resource Bundling

The framework includes essential resources:
- `LICENSE` file for legal compliance
- Framework metadata via `Info.plist`

**Sources:** [FLEX.xcodeproj/project.pbxproj:220-221](), [FLEX.xcodeproj/project.pbxproj:12-13]()

---

# Page: Project Structure

# Project Structure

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



This document covers the Xcode project configuration, build schemes, and framework organization for the FLEX debugging toolkit. It describes how the project is structured at the build system level, including targets, schemes, dependencies, and distribution configuration.

For information about package management and distribution methods, see [Package Management](#8.2). For details about the core architecture and runtime components, see [Core Architecture](#2).

## Xcode Project Configuration

FLEX is organized as a single Xcode project (`FLEX.xcodeproj`) that builds a dynamic framework. The project uses a traditional iOS framework structure with clearly defined public and private APIs.

### Project Structure Overview

```mermaid
graph TB
    subgraph "FLEX.xcodeproj"
        PROJ["project.pbxproj<br/>Main project configuration"]
        WS["project.xcworkspace<br/>Workspace settings"]
        
        subgraph "Shared Schemes"
            FLEX_SCHEME["FLEX.xcscheme<br/>Framework build scheme"]
            TEST_SCHEME["FLEXTests.xcscheme<br/>Test execution scheme"]
        end
    end
    
    subgraph "Build Products"
        FRAMEWORK["FLEX.framework<br/>Dynamic framework"]
        TESTS["FLEXTests.xctest<br/>Test bundle"]
    end
    
    subgraph "Source Organization"
        CLASSES["Classes/<br/>Source files"]
        INFOPLIST["Info.plist<br/>Framework metadata"]
    end
    
    PROJ --> FRAMEWORK
    PROJ --> TESTS
    FLEX_SCHEME --> FRAMEWORK
    TEST_SCHEME --> TESTS
    CLASSES --> FRAMEWORK
    INFOPLIST --> FRAMEWORK
```

Sources: [FLEX.xcodeproj/project.pbxproj:1-10](), [FLEX.xcodeproj/project.xcworkspace/contents.xcworkspacedata:1-8]()

### Build Targets

The project defines two primary build targets:

| Target | Type | Purpose | Product |
|--------|------|---------|---------|
| `FLEX` | Framework | Main debugging framework | `FLEX.framework` |
| `FLEXTests` | Unit Test Bundle | Test suite execution | `FLEXTests.xctest` |

The main `FLEX` target is configured with identifier `3A4C941E1B5B20570088C3F2` and builds for all standard configurations (Debug, Release, Testing, Profiling, Archiving).

Sources: [FLEX.xcodeproj/project.pbxproj:18-21](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:15-22]()

## Build Schemes Configuration

### FLEX Framework Scheme

```mermaid
graph LR
    subgraph "FLEX.xcscheme"
        BUILD["BuildAction<br/>Parallelized builds enabled"]
        TEST["TestAction<br/>LLDB debugger"]
        LAUNCH["LaunchAction<br/>Debug configuration"]
        PROFILE["ProfileAction<br/>Release configuration"]
        ARCHIVE["ArchiveAction<br/>Release + archive reveal"]
    end
    
    BUILD --> FRAMEWORK_TARGET["FLEX Framework Target<br/>3A4C941E1B5B20570088C3F2"]
    TEST --> FRAMEWORK_TARGET
    LAUNCH --> FRAMEWORK_TARGET
    PROFILE --> FRAMEWORK_TARGET
    ARCHIVE --> FRAMEWORK_TARGET
```

The main scheme supports all build actions with parallelized builds enabled and uses LLDB as the default debugger across all configurations.

Sources: [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:5-24](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:42-84]()

### Test Scheme Configuration

The `FLEXTests` scheme includes a special environment variable configuration:

```mermaid
graph TD
    subgraph "FLEXTests.xcscheme"
        TEST_ACTION["TestAction<br/>shouldUseLaunchSchemeArgsEnv = NO"]
        ENV_VARS["EnvironmentVariables"]
        TESTABLE["TestableReference<br/>FLEXTests.xctest"]
    end
    
    TEST_ACTION --> ENV_VARS
    ENV_VARS --> FLEX_SKIP_INIT["FLEX_SKIP_INIT = ''<br/>Disables automatic initialization"]
    TEST_ACTION --> TESTABLE
```

This configuration prevents FLEX from automatically initializing during test execution, allowing for controlled testing scenarios.

Sources: [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme:13-29](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEXTests.xcscheme:30-41]()

## Framework Organization

### Public API Surface

The framework exposes a carefully curated public API through header visibility settings in the build configuration:

```mermaid
graph TB
    subgraph "Public Headers"
        FLEX_H["FLEX.h<br/>Main umbrella header"]
        MANAGER_H["FLEXManager.h<br/>Central coordinator"]
        EXPLORER_FACTORY_H["FLEXObjectExplorerFactory.h<br/>Object exploration entry point"]
        TOOLBAR_H["FLEXExplorerToolbar.h<br/>UI toolbar component"]
        RESOURCES_H["FLEXResources.h<br/>Resource management"]
    end
    
    subgraph "Advanced Public APIs"
        RUNTIME_H["FLEXMirror.h<br/>Runtime introspection"]
        PROPERTY_H["FLEXProperty.h<br/>Property metadata"]
        METHOD_H["FLEXMethod.h<br/>Method metadata"]
        IVAR_H["FLEXIvar.h<br/>Instance variable metadata"]
    end
    
    subgraph "Extension Points"
        GLOBALS_ENTRY_H["FLEXGlobalsEntry.h<br/>Global state extension protocol"]
        NETWORKING_H["FLEXManager+Networking.h<br/>Network monitoring extensions"]
        EXTENSIBILITY_H["FLEXManager+Extensibility.h<br/>Plugin system"]
    end
    
    FLEX_H --> MANAGER_H
    FLEX_H --> EXPLORER_FACTORY_H
    MANAGER_H --> NETWORKING_H
    MANAGER_H --> EXTENSIBILITY_H
```

Public headers are marked with `ATTRIBUTES = (Public, )` in the build configuration, making them available to integrating applications.

Sources: [FLEX.xcodeproj/project.pbxproj:22-23](), [FLEX.xcodeproj/project.pbxproj:130-131](), [FLEX.xcodeproj/project.pbxproj:25-26]()

### Private Implementation Headers

Private headers are marked with `ATTRIBUTES = (Private, )` and include internal implementation details:

| Category | Headers | Purpose |
|----------|---------|---------|
| UI Components | `FLEXHierarchyTableViewCell.h`, `FLEXArgumentInputView.h` | Internal UI implementation |
| Network Internals | `FLEXNetworkObserver.h`, `FLEXNetworkTransaction.h` | Network monitoring internals |
| System Integration | `FLEXSystemLogMessage.h`, `FLEXKeyboardShortcutManager.h` | System-level integration |

Sources: [FLEX.xcodeproj/project.pbxproj:37-38](), [FLEX.xcodeproj/project.pbxproj:102-103](), [FLEX.xcodeproj/project.pbxproj:143-144]()

## Build Dependencies and Linking

### System Framework Dependencies

FLEX links against several system libraries and frameworks:

```mermaid
graph TB
    subgraph "FLEX.framework"
        FLEX_CORE["FLEX Core"]
    end
    
    subgraph "System Dependencies"
        LIBZ["libz.dylib<br/>Compression support"]
        SQLITE["libsqlite3.dylib<br/>Database operations"]
        UIKIT["UIKit.framework<br/>UI components"]
        FOUNDATION["Foundation.framework<br/>Core utilities"]
    end
    
    FLEX_CORE --> LIBZ
    FLEX_CORE --> SQLITE
    FLEX_CORE --> UIKIT
    FLEX_CORE --> FOUNDATION
```

The compression library (`libz.dylib`) is used for network request/response data handling, while SQLite support enables database exploration features.

Sources: [FLEX.xcodeproj/project.pbxproj:104-105](), [FLEX.xcodeproj/project.pbxproj:128-129]()

### Framework Metadata

The framework is configured with standard iOS framework metadata:

```xml
CFBundlePackageType: FMWK
CFBundleShortVersionString: 1.0
CFBundleExecutable: $(EXECUTABLE_NAME)
CFBundleIdentifier: $(PRODUCT_BUNDLE_IDENTIFIER)
```

Sources: [Classes/Info.plist:15-22]()

## Continuous Integration Configuration

### Travis CI Setup

The project includes Travis CI configuration for automated testing:

```mermaid
graph LR
    subgraph "Travis CI Pipeline"
        TRIGGER["Push/PR Trigger"]
        MATRIX["Build Matrix"]
        BUILD_FLEX["Build FLEX Scheme"]
        BUILD_UICATALOG["Build UICatalog Scheme"]
        XCPRETTY["xcpretty Output"]
    end
    
    TRIGGER --> MATRIX
    MATRIX --> BUILD_FLEX
    MATRIX --> BUILD_UICATALOG
    BUILD_FLEX --> XCPRETTY
    BUILD_UICATALOG --> XCPRETTY
```

The CI configuration tests both the FLEX framework itself and the UICatalog example application, ensuring compatibility across different integration scenarios.

**Key CI Settings:**
- Language: `objective-c`
- Workspace: `FLEX.xcworkspace`
- SDK: `iphonesimulator`
- Output formatting: `xcpretty`

Sources: [.travis.yml:1-12]()

## Build Configuration Summary

The FLEX project structure follows iOS framework best practices with:

- **Clear API boundaries** through public/private header organization
- **Comprehensive testing** with dedicated test schemes and CI integration
- **Minimal external dependencies** relying primarily on system frameworks
- **Flexible integration** supporting both workspace and standalone project inclusion
- **Developer-friendly tooling** with shared schemes and consistent build settings

This structure enables FLEX to be easily integrated into existing iOS projects while maintaining a clean separation between public API and internal implementation details.

Sources: [FLEX.xcodeproj/project.pbxproj:1-50](), [FLEX.xcodeproj/xcshareddata/xcschemes/FLEX.xcscheme:1-86]()

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Headers/FLEXFileBrowserController.h](Classes/Headers/FLEXFileBrowserController.h)
- [FLEX.podspec](FLEX.podspec)
- [Package.swift](Package.swift)
- [generate-spm-headers.sh](generate-spm-headers.sh)

</details>



This document covers FLEX's package management and distribution system, including CocoaPods and Swift Package Manager configurations, header management, and build dependencies. For information about the overall project structure and build schemes, see [Project Structure](#8.1). For integration instructions, see [Integration Guide](#9).

## Distribution Methods

FLEX supports multiple distribution methods to accommodate different iOS development workflows. The framework is distributed as a dynamic library through CocoaPods and Swift Package Manager, with careful management of public APIs and header exposure.

### Package Manager Support Matrix

| Package Manager | Minimum iOS Version | Configuration File | Header Management |
|----------------|-------------------|-------------------|-------------------|
| CocoaPods | iOS 9.0+ | `FLEX.podspec` | Explicit public_header_files |
| Swift Package Manager | iOS 10.0+ - 12.0+ | `Package.swift` | Symbolic links in Headers/ |
| Manual Integration | iOS 9.0+ | Xcode project | Direct framework embedding |

### Distribution Architecture

```mermaid
graph TB
    subgraph "Source Repository"
        SRC["Classes/ Source Code"]
        POD["FLEX.podspec"]
        SPM["Package.swift"]
        SCRIPT["generate-spm-headers.sh"]
    end
    
    subgraph "CocoaPods Distribution"
        PODSPEC["FLEX.podspec Specification"]
        PODREG["CocoaPods Registry"]
        PODINT["Pod Integration"]
    end
    
    subgraph "Swift Package Manager"
        SPMSPEC["Package.swift Specification"]
        HEADERS["Classes/Headers/ Symlinked Headers"]
        SPMINT["SPM Integration"]
    end
    
    subgraph "Build Outputs"
        FRAMEWORK["FLEX.framework"]
        STATICLIB["libFLEX.a"]
    end
    
    POD --> PODSPEC
    SPM --> SPMSPEC
    SCRIPT --> HEADERS
    SPMSPEC --> HEADERS
    
    PODSPEC --> PODREG
    PODREG --> PODINT
    SPMSPEC --> SPMINT
    
    PODINT --> FRAMEWORK
    SPMINT --> STATICLIB
    
    SRC --> POD
    SRC --> SPM
```

Sources: [FLEX.podspec:1-59](), [Package.swift:1-108](), [generate-spm-headers.sh:1-71]()

## CocoaPods Configuration

The CocoaPods specification in `FLEX.podspec` defines the primary distribution method for FLEX, supporting iOS 9.0 and later with comprehensive framework dependencies and build configurations.

### Core Specification Properties

```mermaid
graph LR
    subgraph "FLEX.podspec Configuration"
        META["Metadata"]
        PLATFORM["Platform Requirements"]
        FILES["Source File Patterns"]
        HEADERS["Public Header Files"]
        DEPS["Dependencies & Frameworks"]
        BUILD["Build Settings"]
    end
    
    META --> NAME["spec.name = 'FLEX'"]
    META --> VERSION["spec.version = '5.22.10'"]
    META --> DESC["spec.description"]
    
    PLATFORM --> IOS["spec.platform = :ios, '9.0'"]
    
    FILES --> SOURCE["spec.source_files"]
    FILES --> EXCLUDE["spec.exclude_files"]
    
    HEADERS --> PUBLIC["spec.public_header_files"]
    
    DEPS --> FRAMEWORKS["spec.frameworks"]
    DEPS --> LIBRARIES["spec.libraries"]
    
    BUILD --> CFLAGS["spec.compiler_flags"]
    BUILD --> XCCONFIG["spec.pod_target_xcconfig"]
```

The podspec includes source files using the pattern `Classes/**/*.{h,c,m,mm}` while excluding `Classes/Headers/*.{h,c,m,mm}` to prevent duplicate header inclusion. Public headers are explicitly listed in `spec.public_header_files` [FLEX.podspec:43-58]().

### Framework Dependencies

FLEX requires several iOS frameworks and system libraries:

| Type | Dependencies |
|------|-------------|
| Frameworks | Foundation, UIKit, CoreGraphics, ImageIO, QuartzCore, WebKit, Security, SceneKit |
| Libraries | libz, libsqlite3, libstdc++ |
| Language Standard | C++11 (gnu++11) |

Sources: [FLEX.podspec:35-42]()

## Swift Package Manager Configuration

The Swift Package Manager configuration provides a more modern distribution method with dynamic platform support based on Swift compiler version and sophisticated header management.

### Platform Version Strategy

```mermaid
graph TD
    subgraph "Swift Version Detection"
        SWIFT59["Swift >= 5.9"]
        SWIFT57["Swift >= 5.7"]
        SWIFTOLD["Swift < 5.7"]
    end
    
    subgraph "iOS Platform Requirements"
        IOS12["iOS 12.0+"]
        IOS11["iOS 11.0+"]
        IOS10["iOS 10.0+"]
    end
    
    SWIFT59 --> IOS12
    SWIFT57 --> IOS11
    SWIFTOLD --> IOS10
    
    subgraph "Package Definition"
        PLATFORMS["platforms: platforms"]
        TARGET["Target Configuration"]
        CSETTINGS["cSettings Configuration"]
    end
    
    IOS12 --> PLATFORMS
    IOS11 --> PLATFORMS
    IOS10 --> PLATFORMS
```

The platform selection logic uses conditional compilation directives [Package.swift:10-16]() to provide appropriate iOS version requirements based on the Swift compiler version being used.

### Target Configuration

The SPM target configuration specifies the build requirements:

- **Target Name**: `FLEX`
- **Path**: `Classes`
- **Public Headers Path**: `Headers`
- **C++ Language Standard**: `.gnucxx11`
- **Excluded Files**: License files and Info.plist [Package.swift:28-36]()

Sources: [Package.swift:24-43]()

## Header Management System

FLEX uses different header management strategies for CocoaPods and Swift Package Manager, requiring coordination between the two systems to maintain API consistency.

### Header Linking Architecture

```mermaid
graph TB
    subgraph "Source Headers"
        CLASSESH["Classes/*.h"]
        MANAGERH["Classes/Manager/*.h"]
        TOOLBARH["Classes/Toolbar/*.h"]
        COREH["Classes/Core/**/*.h"]
        UTILITYH["Classes/Utility/**/*.h"]
        EXPLH["Classes/ObjectExplorers/**/*.h"]
    end
    
    subgraph "Header Generation Script"
        SCRIPT["generate-spm-headers.sh"]
        MAKEHEADER["makeheader() function"]
        GENHEADERS["generate_headers() function"]
        GENRECURSIVE["generate_headers_recursive() function"]
    end
    
    subgraph "SPM Headers Directory"
        SYMLINKS["Classes/Headers/ Symbolic Links"]
        BASENAME["Basename-only filenames"]
    end
    
    subgraph "CocoaPods Headers"
        PODHEADERS["public_header_files specification"]
        PATTERNS["File pattern matching"]
    end
    
    CLASSESH --> SCRIPT
    MANAGERH --> SCRIPT
    TOOLBARH --> SCRIPT
    COREH --> SCRIPT
    UTILITYH --> SCRIPT
    EXPLH --> SCRIPT
    
    SCRIPT --> MAKEHEADER
    SCRIPT --> GENHEADERS
    SCRIPT --> GENRECURSIVE
    
    MAKEHEADER --> SYMLINKS
    GENHEADERS --> SYMLINKS
    GENRECURSIVE --> SYMLINKS
    
    SYMLINKS --> BASENAME
    PODHEADERS --> PATTERNS
```

The `generate-spm-headers.sh` script creates symbolic links in `Classes/Headers/` that point to the actual header files throughout the source tree. This allows SPM to use a single `publicHeadersPath` while maintaining the original file organization [generate-spm-headers.sh:3-25]().

### Header Search Path Generation

The script also generates header search paths for Swift Package Manager by scanning the `Classes` directory structure [generate-spm-headers.sh:67-70](). These paths are manually maintained in `Package.swift` as the `headerSearchPaths` array [Package.swift:64-107]().

### Public API Consistency

Both package managers must expose the same public headers. The script includes a comment referencing the podspec's `public_header_files` to ensure synchronization [generate-spm-headers.sh:27-39]().

Sources: [generate-spm-headers.sh:1-71](), [Package.swift:64-107](), [FLEX.podspec:43-58]()

## Build Configuration and Dependencies

FLEX requires specific compiler settings and warning suppressions to handle its extensive use of runtime introspection and private API access.

### Compiler Flags and Warning Suppression

Both package managers configure similar compiler warning suppressions:

| Warning Flag | Purpose |
|-------------|---------|
| `-Wno-deprecated-declarations` | Suppress deprecated API warnings |
| `-Wno-unsupported-availability-guard` | Handle availability checks |
| `-Wno-strict-prototypes` | SPM only - C function prototypes |

CocoaPods uses `spec.compiler_flags` [FLEX.podspec:42]() while SPM provides an optional `FLEXBuildOptions.silenceWarnings` flag [Package.swift:5-8]() that can be enabled by consumers who want to suppress warnings.

### C++ Language Standard

Both package managers specify C++11 (gnu++11) as the language standard requirement:
- CocoaPods: `pod_target_xcconfig` with `CLANG_CXX_LANGUAGE_STANDARD` [FLEX.podspec:39-41]()
- SPM: `cxxLanguageStandard: .gnucxx11` [Package.swift:42]()

This is required to compile files like `FLEXSwiftInternal.mm` which contain mixed Objective-C++ code.

Sources: [FLEX.podspec:39-42](), [Package.swift:41-56]()

## Distribution Workflow

The complete distribution workflow involves coordinating between multiple configuration files and ensuring header consistency across package managers.

### Release Process Dependencies

```mermaid
graph TD
    subgraph "Version Update"
        PODVER["Update FLEX.podspec version"]
        TAG["Create Git tag"]
    end
    
    subgraph "Header Consistency"
        CHECKHEADERS["Verify header consistency"]
        RUNSCRIPT["Run generate-spm-headers.sh"]
        UPDATESPM["Update Package.swift paths if needed"]
    end
    
    subgraph "Validation"
        PODLINT["pod lib lint"]
        SPMBUILD["swift build validation"]
        TESTINT["Test integrations"]
    end
    
    subgraph "Publication"
        PODPUSH["pod trunk push"]
        GITTAG["Git tag push"]
        SPMREG["Automatic SPM registry"]
    end
    
    PODVER --> TAG
    TAG --> CHECKHEADERS
    CHECKHEADERS --> RUNSCRIPT
    RUNSCRIPT --> UPDATESPM
    
    UPDATESPM --> PODLINT
    UPDATESPM --> SPMBUILD
    PODLINT --> TESTINT
    SPMBUILD --> TESTINT
    
    TESTINT --> PODPUSH
    TESTINT --> GITTAG
    GITTAG --> SPMREG
```

The distribution process requires maintaining synchronization between the podspec's `public_header_files` specification and the Swift Package Manager's symbolic link structure created by the header generation script.

Sources: [FLEX.podspec:1-59](), [Package.swift:1-108](), [generate-spm-headers.sh:1-71]()

---

# Page: Integration Guide

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Classes/Headers/FLEXFileBrowserController.h](Classes/Headers/FLEXFileBrowserController.h)
- [FLEX.podspec](FLEX.podspec)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [generate-spm-headers.sh](generate-spm-headers.sh)

</details>



This document covers how to integrate FLEX into your iOS project and configure it for development use. It includes installation methods, basic setup, configuration options, and strategies for excluding FLEX from release builds.

For information about customizing FLEX's behavior and extending its functionality, see [Configuration and Settings](#7.2). For details about the core architecture and public APIs, see [FLEXManager](#2.1).

## Integration Methods Overview

FLEX supports multiple integration approaches to accommodate different project setups and dependency management preferences. The choice depends on your existing toolchain and project requirements.

### Integration Decision Flow

```mermaid
flowchart TD
    Start["Need to integrate FLEX"] --> HasPM{"Using package manager?"}
    
    HasPM -->|Yes| PMType{"Which package manager?"}
    HasPM -->|No| Manual["Manual Integration"]
    
    PMType --> CocoaPods["CocoaPods Integration"]
    PMType --> SPM["Swift Package Manager"]
    PMType --> Carthage["Carthage Integration"]
    PMType --> Buck["Buck Integration"]
    
    CocoaPods --> ConfigPods["Configure Podfile"]
    SPM --> ConfigSPM["Configure Package.swift"]
    Carthage --> ConfigCart["Configure Cartfile"]
    Buck --> ConfigBuck["Configure BUCK files"]
    Manual --> ConfigManual["Add source files"]
    
    ConfigPods --> DebugOnly{"Debug builds only?"}
    ConfigSPM --> DebugOnly
    ConfigCart --> DebugOnly
    ConfigBuck --> DebugOnly
    ConfigManual --> DebugOnly
    
    DebugOnly -->|Yes| ExcludeRelease["Configure Release Exclusion"]
    DebugOnly -->|No| BasicUsage["Add Usage Code"]
    ExcludeRelease --> BasicUsage
    
    BasicUsage --> TestIntegration["Test Integration"]
```

Sources: [README.md:135-234](), [FLEX.podspec:1-59](), [Package.swift:1-108]()

## Package Manager Integration

### CocoaPods Integration

CocoaPods provides the most straightforward integration with automatic debug-only configuration:

```ruby
# Podfile
pod 'FLEX', :configurations => ['Debug']
```

**Key Benefits:**
- Automatic exclusion from release builds
- No additional build configuration required
- Standard dependency management

**Configuration Details:**
- Minimum iOS version: 9.0
- Current version: 5.22.10
- Supports all standard CocoaPods features

### Swift Package Manager Integration

Add FLEX as a dependency in your `Package.swift`:

```swift
dependencies: [
    .package(url: "https://github.com/FLEXTool/FLEX.git", .upToNextMajor(from: "4.3.0"))
]
```

**Platform Requirements:**
- iOS 12+ (Swift 5.9+)
- iOS 11+ (Swift 5.7+)  
- iOS 10+ (older Swift versions)

**Release Exclusion:** Configure `Excluded Source File Names` in Build Settings to `FLEX*` for Release configuration.

### Carthage Integration

Add to your `Cartfile`:

```
github "flipboard/FLEX"
```

**Release Exclusion Strategy:**
1. Do not embed `FLEX.framework` in all builds
2. Add conditional build script phase:

```shell
if [ "$CONFIGURATION" == "Debug" ]; then
  /usr/local/bin/carthage copy-frameworks
fi
```

Sources: [README.md:139-233](), [FLEX.podspec:31-42](), [Package.swift:10-16]()

## Manual Integration

### Source File Integration

For projects that don't use package managers:

1. Add all files in `Classes/` directory to your Xcode project
2. Ensure files are added to Debug target only
3. Configure warning flags in Build Settings

**Required Warning Flags:**
- `-Wno-deprecated-declarations`
- `-Wno-strict-prototypes` 
- `-Wno-unsupported-availability-guard`

**Framework Dependencies:**
- Foundation, UIKit, CoreGraphics
- ImageIO, QuartzCore, WebKit
- Security, SceneKit
- Libraries: libz, libsqlite3, libstdc++

Sources: [README.md:159-170](), [FLEX.podspec:35-42]()

## Basic Setup and Usage

### FLEX Architecture Integration

```mermaid
graph TB
    subgraph "Host Application"
        AppDelegate["App Delegate"]
        ViewController["View Controllers"]
        DebugGesture["Debug Gesture/Shortcut"]
    end
    
    subgraph "FLEX Integration Layer"
        FLEXManager["FLEXManager.sharedManager"]
        ShowExplorer["showExplorer()"]
        HideExplorer["hideExplorer()"]
    end
    
    subgraph "FLEX Core System"
        FLEXWindow["FLEXWindow"]
        ExplorerVC["FLEXExplorerViewController"]
        Toolbar["FLEX Toolbar"]
    end
    
    subgraph "Debug Features"
        NetworkMonitor["Network Monitoring"]
        ObjectExplorer["Object Exploration"]
        ViewHierarchy["View Hierarchy"]
        FileSystem["File Browser"]
    end
    
    AppDelegate --> FLEXManager
    ViewController --> FLEXManager
    DebugGesture --> ShowExplorer
    
    FLEXManager --> ShowExplorer
    FLEXManager --> HideExplorer
    
    ShowExplorer --> FLEXWindow
    FLEXWindow --> ExplorerVC
    ExplorerVC --> Toolbar
    
    ExplorerVC --> NetworkMonitor
    ExplorerVC --> ObjectExplorer
    ExplorerVC --> ViewHierarchy
    ExplorerVC --> FileSystem
```

Sources: [README.md:33-67]()

### Basic Usage Patterns

**Objective-C Integration:**
```objc
#if DEBUG
#import "FLEXManager.h"
#endif

- (void)handleDebugGesture:(UITapGestureRecognizer *)tapRecognizer {
#if DEBUG
    if (tapRecognizer.state == UIGestureRecognizerStateRecognized) {
        [[FLEXManager sharedManager] showExplorer];
    }
#endif
}
```

**Swift Integration:**
```swift
#if DEBUG
import FLEX
#endif

func handleDebugGesture() {
    #if DEBUG
    FLEXManager.shared.showExplorer()
    #endif
}
```

**Simulator Keyboard Shortcuts:**
- Press `f` to toggle FLEX toolbar
- Press `?` for full shortcut list
- Custom shortcuts via `registerSimulatorShortcutWithKey:modifiers:action:description:`

Sources: [README.md:39-67](), [README.md:96-99]()

## Release Build Exclusion Strategies

### Platform-Specific Exclusion Methods

```mermaid
graph TD
    IntegrationMethod{"Integration Method"} --> CocoaPods["CocoaPods"]
    IntegrationMethod --> SPM["Swift Package Manager"]
    IntegrationMethod --> Carthage["Carthage"]
    IntegrationMethod --> Manual["Manual/Buck"]
    
    CocoaPods --> PodsConfig["Podfile Configuration"]
    PodsConfig --> PodsDebugOnly[":configurations => ['Debug']"]
    
    SPM --> SPMConfig["Build Settings"]
    SPMConfig --> SPMExclude["Excluded Source File Names: FLEX*"]
    
    Carthage --> CartConfig["Build Scripts"]
    CartConfig --> CartConditional["Conditional copy-frameworks script"]
    
    Manual --> ManualConfig["Build Settings"]
    ManualConfig --> ManualExclude["Excluded Source File Names: FLEX*"]
    
    PodsDebugOnly --> AutoExclusion["Automatic Release Exclusion"]
    SPMExclude --> ManualExclusion["Manual Build Configuration"]
    CartConditional --> ManualExclusion
    ManualExclude --> ManualExclusion
```

### CocoaPods Exclusion

Most straightforward approach - automatic exclusion:

```ruby
pod 'FLEX', :configurations => ['Debug']
```

No additional configuration required.

### Swift Package Manager Exclusion

Configure in Xcode Build Settings:
1. Navigate to `Build Settings > Build Options > Excluded Source File Names`
2. Set Release configuration value to `FLEX*`

### Carthage Exclusion

Multi-step process:
1. Add framework path to Framework Search Paths: `$(PROJECT_DIR)/Carthage/Build/iOS`
2. Create conditional Run Script Phase:
```shell
if [ "$CONFIGURATION" == "Debug" ]; then
  /usr/local/bin/carthage copy-frameworks
fi
```
3. Add `$(SRCROOT)/Carthage/Build/iOS/FLEX.framework` as script input file

### Manual Integration Exclusion

Same as SPM - use `Excluded Source File Names` build setting with `FLEX*` pattern for Release builds.

Sources: [README.md:192-233]()

## Advanced Configuration

### Compiler and Build Settings

FLEX requires specific compiler configurations for optimal operation:

**C++ Language Standard:** `gnu++11` (required for `FLEXSwiftInternal.mm`)

**Warning Suppression Flags:**
- `-Wno-unsupported-availability-guard`
- `-Wno-deprecated-declarations`
- `-Wno-strict-prototypes`

**Header Search Paths:** Automatically configured by package managers, but manual integration requires proper path setup.

### Public API Headers

Key public headers for integration:

| Header Category | Files |
|----------------|-------|
| Core Management | `FLEXManager.h` |
| UI Controllers | `FLEXTableViewController.h`, `FLEXExplorerViewController.h` |
| Utilities | `FLEXMacros.h`, `FLEXAlert.h`, `FLEXResources.h` |
| Extensions | `FLEXGlobalsEntry.h`, `FLEXShortcut.h` |
| File Browser | `FLEXFileBrowserController.h` |

Sources: [FLEX.podspec:43-58](), [Package.swift:37-43](), [generate-spm-headers.sh:27-65]()

## Troubleshooting Integration Issues

### Common Integration Problems

| Issue | Symptom | Solution |
|-------|---------|----------|
| Build Errors | Undefined symbols | Check framework dependencies |
| Warning Flood | Excessive compiler warnings | Add warning suppression flags |
| Release Crash | App crashes in release | Verify FLEX exclusion configuration |
| Missing Headers | Import errors | Check public header configuration |

### Debug Integration Verification

Verify successful integration:

1. **Build Success:** Project builds without errors in Debug configuration
2. **Runtime Availability:** `FLEXManager.sharedManager` accessible in debug code
3. **UI Appearance:** FLEX toolbar appears when `showExplorer` is called
4. **Release Exclusion:** Release builds succeed without FLEX references

### Framework Dependencies

FLEX requires these system frameworks:
- **Core:** Foundation, UIKit, CoreGraphics
- **Media:** ImageIO, QuartzCore, WebKit  
- **System:** Security, SceneKit
- **Libraries:** libz, libsqlite3, libstdc++

Missing dependencies will cause linker errors during build.

Sources: [FLEX.podspec:35-42](), [Package.swift:46-53](), [README.md:235-239]()