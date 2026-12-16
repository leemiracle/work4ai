<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 1 Overview · fetched 2026-11-16 -->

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

