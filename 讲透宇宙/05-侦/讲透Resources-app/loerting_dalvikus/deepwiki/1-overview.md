<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.MD](README.MD)
- [composeApp/src/commonMain/composeResources/values/strings.xml](composeApp/src/commonMain/composeResources/values/strings.xml)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt)
- [docs/screenshots/dark_theme.png](docs/screenshots/dark_theme.png)
- [docs/screenshots/decompiler.png](docs/screenshots/decompiler.png)

</details>



This document provides a high-level introduction to Dalvikus, covering its purpose, architecture, and core components. Dalvikus is a sophisticated Android reverse engineering toolkit that enables developers and researchers to inspect, modify, and rebuild Android application packages (APKs).

For detailed information about specific subsystems, see: [User Interface](#2) for UI components and navigation, [Code Editor System](#3) for editing capabilities, [APK Processing Engine](#4) for file handling, [Packaging and Deployment](#5) for APK signing and deployment, and [Configuration and Settings](#6) for application settings.

## What is Dalvikus

Dalvikus is a cross-platform desktop application built with Compose Multiplatform that provides comprehensive tools for Android application analysis and modification. The application supports:

- **APK and DEX file processing**: Direct editing of Dalvik bytecode without manual unpacking
- **Multi-language code editing**: Smali assembly language editor with syntax highlighting and code completion
- **Decompilation support**: Integration with multiple Java decompilers (JADX, CFR, Vineflower)
- **Resource browsing**: Inspection of Android resources including XML files, images, and string constants
- **APK signing and deployment**: Built-in signing using `apksig` and deployment via ADB
- **Advanced search capabilities**: Tree-based search, string constant lookup, and method/field reference tracking

The application targets developers, security researchers, and anyone needing to analyze or modify Android applications for legitimate purposes.

Sources: [README.MD:7-42](), [composeApp/src/commonMain/composeResources/values/strings.xml:1-136]()

## System Architecture Overview

The following diagram illustrates the high-level architecture of Dalvikus, showing how the major subsystems interact:

**Dalvikus High-Level Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["App.kt<br/>Main Application"]
        NAV["selectedNavItem<br/>Navigation State"]
        CONTENT["Content()<br/>Main UI Layout"]
    end
    
    subgraph "UI Management"
        TABS["TabManager<br/>Open File Management"]
        SETTINGS["DalvikusSettings<br/>Configuration System"]
        SNACKBAR["SnackbarManager<br/>User Notifications"]
    end
    
    subgraph "Core Views"
        EDITOR["Editor View<br/>Code Editing"]
        DECOMPILER["Decompiler View<br/>Java Output"]
        RESOURCES["Resources View<br/>APK Resource Browser"]
        PACKAGING["Packaging View<br/>Sign & Deploy"]
        SETTINGSUI["Settings View<br/>Configuration UI"]
    end
    
    subgraph "File Processing"
        TREE["File Tree System<br/>APK Structure"]
        APK["APK Processing<br/>Archive Handling"]
        DEX["DEX Processing<br/>Bytecode Analysis"]
    end
    
    subgraph "External Tools"
        SIGN["ApkSigner<br/>Cryptographic Signing"]
        ADB["AdbDeployer<br/>Device Communication"]
        DECOMP["Decompilers<br/>JADX, CFR, Vineflower"]
    end
    
    APP --> NAV
    NAV --> CONTENT
    CONTENT --> EDITOR
    CONTENT --> DECOMPILER
    CONTENT --> RESOURCES
    CONTENT --> PACKAGING
    CONTENT --> SETTINGSUI
    
    APP --> TABS
    APP --> SETTINGS
    APP --> SNACKBAR
    
    EDITOR --> TREE
    RESOURCES --> APK
    TREE --> DEX
    
    PACKAGING --> SIGN
    PACKAGING --> ADB
    DECOMPILER --> DECOMP
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:65-443]()

## Application Entry Point and Navigation

This diagram shows the concrete code entities that implement the main application structure:

**Core Application Components**

```mermaid
graph TB
    subgraph "Main Application (App.kt)"
        APP_FN["App()<br/>@Composable Function"]
        CONTENT_FN["Content()<br/>UI Layout Function"]
        TOPBAR_FN["TopBar()<br/>Header Component"]
    end
    
    subgraph "Global State Management"
        SETTINGS_VAL["dalvikusSettings<br/>DalvikusSettings Instance"]
        TABMGR_VAL["tabManager<br/>TabManager Instance"]
        NAVITEM_VAR["selectedNavItem<br/>String State Variable"]
    end
    
    subgraph "Navigation Items (navItems List)"
        NAV_EDITOR["Editor<br/>Icons.Default.Edit"]
        NAV_DECOMPILER["Decompiler<br/>Icons.Default.Coffee"]
        NAV_RESOURCES["Resources<br/>Icons.Default.ThreadUnread"]
        NAV_PACKAGING["Packaging<br/>Icons.Default.Key"]
        NAV_SETTINGS["Settings<br/>Icons.Default.Settings"]
    end
    
    subgraph "UI Layout Components"
        NAV_RAIL["NavigationRail<br/>Side Navigation"]
        SPLIT_PANE["HorizontalSplitPane<br/>Resizable Layout"]
        LEFT_PANEL["LeftPanelContent()<br/>File Tree Area"]
        RIGHT_PANEL["RightPanelContent()<br/>Main Content Area"]
    end
    
    subgraph "Composition Providers"
        HAZE_PROVIDER["LocalHazeState<br/>Visual Effects"]
        SNACK_PROVIDER["LocalSnackbarManager<br/>Notifications"]
    end
    
    APP_FN --> CONTENT_FN
    APP_FN --> TOPBAR_FN
    APP_FN --> HAZE_PROVIDER
    APP_FN --> SNACK_PROVIDER
    
    CONTENT_FN --> SETTINGS_VAL
    CONTENT_FN --> TABMGR_VAL
    CONTENT_FN --> NAVITEM_VAR
    
    CONTENT_FN --> NAV_RAIL
    CONTENT_FN --> SPLIT_PANE
    
    NAV_RAIL --> NAV_EDITOR
    NAV_RAIL --> NAV_DECOMPILER
    NAV_RAIL --> NAV_RESOURCES
    NAV_RAIL --> NAV_PACKAGING
    NAV_RAIL --> NAV_SETTINGS
    
    SPLIT_PANE --> LEFT_PANEL
    SPLIT_PANE --> RIGHT_PANEL
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:64-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:151-158](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:160-282]()

## Core Component Interactions

The application operates through a centralized navigation system where the `selectedNavItem` state determines which view is displayed in the right panel. Key interactions include:

| Component | Responsibility | Key Code Entity |
|-----------|---------------|-----------------|
| **Navigation Management** | Route between main views | `selectedNavItem` variable at [App.kt:160]() |
| **Tab Management** | Track open files and editors | `TabManager` class instance at [App.kt:154-157]() |
| **Settings Persistence** | Store user preferences | `DalvikusSettings` class instance at [App.kt:151-153]() |
| **User Feedback** | Display notifications and errors | `SnackbarManager` composition local at [App.kt:147-149]() |
| **Layout Management** | Handle resizable panels | `HorizontalSplitPane` in `Content()` function |

## Data Flow Architecture

The following diagram illustrates how data flows through the application when a user performs common operations:

**Application Data Flow**

```mermaid
graph LR
    subgraph "User Actions"
        CLICK_NAV["Click Navigation Item"]
        OPEN_FILE["Open APK/DEX File"]
        EDIT_CODE["Edit Smali Code"]
        SIGN_DEPLOY["Sign & Deploy APK"]
    end
    
    subgraph "State Management"
        NAV_STATE["selectedNavItem<br/>String State"]
        TAB_STATE["tabManager.tabs<br/>List<Tab>"]
        SETTINGS_STATE["dalvikusSettings<br/>Persistent Config"]
    end
    
    subgraph "UI Updates"
        RIGHT_PANEL["RightPanelContent<br/>View Switching"]
        TREE_PANEL["LeftPanelContent<br/>File Browser"]
        EDITOR_VIEW["Editor Interface"]
        SNACKBAR_UI["Snackbar Notifications"]
    end
    
    subgraph "External Operations"
        FILE_SYSTEM["File I/O Operations"]
        APK_TOOLS["ApkSigner + AdbDeployer"]
        DECOMPILE_TOOLS["External Decompilers"]
    end
    
    CLICK_NAV --> NAV_STATE
    OPEN_FILE --> TAB_STATE
    EDIT_CODE --> TAB_STATE
    SIGN_DEPLOY --> APK_TOOLS
    
    NAV_STATE --> RIGHT_PANEL
    TAB_STATE --> EDITOR_VIEW
    SETTINGS_STATE --> RIGHT_PANEL
    
    TAB_STATE --> FILE_SYSTEM
    APK_TOOLS --> SNACKBAR_UI
    DECOMPILE_TOOLS --> EDITOR_VIEW
    
    RIGHT_PANEL --> TREE_PANEL
```

The application follows a unidirectional data flow pattern where user actions update centralized state, which then triggers UI recomposition. File operations and external tool integrations operate asynchronously and report results through the snackbar system.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:186-247](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:125-144]()

## Technology Stack

Dalvikus is built using modern cross-platform technologies:

- **UI Framework**: Compose Multiplatform for native desktop applications
- **Language**: Kotlin with coroutines for asynchronous operations  
- **Architecture**: Reactive UI with centralized state management
- **External Dependencies**: Android SDK tools (`adb`, `zipalign`), multiple Java decompilers
- **Licensing**: GNU General Public License v3.0

The application supports Windows, Linux, and macOS platforms through Compose Multiplatform's native compilation capabilities.

Sources: [README.MD:46-63](), [LICENSE:1-10]()

---

