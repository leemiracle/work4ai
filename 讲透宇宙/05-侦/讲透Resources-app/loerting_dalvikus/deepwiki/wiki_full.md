# Page: Overview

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

# Page: What is Dalvikus

# What is Dalvikus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.MD](README.MD)
- [docs/screenshots/dark_theme.png](docs/screenshots/dark_theme.png)
- [docs/screenshots/decompiler.png](docs/screenshots/decompiler.png)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to Dalvikus, covering its core capabilities, technology stack, and use cases for Android application analysis and modification. For information about the overall system architecture, see [Architecture Overview](#1.2). For details about the user interface components, see [User Interface](#2).

## Overview

**Dalvikus** is a modern Android reverse engineering and modification toolkit built with [Compose Multiplatform](https://www.jetbrains.com/lp/compose-multiplatform/). It serves as a comprehensive platform for developers and researchers who need to inspect, edit, and rebuild Android applications for ethical purposes such as security research, malware analysis, and application debugging.

The name "Dalvikus" is derived from the Dalvik virtual machine that was historically used by Android to execute application bytecode, reflecting the tool's focus on Android application analysis and manipulation.

**Sources:** [README.MD:7-8](), [README.MD:10-11]()

## Core Capabilities

Dalvikus provides a complete toolkit for Android reverse engineering through several key capabilities:

### APK Processing and Analysis
- **Direct APK Manipulation**: Open and edit APK and DEX files without manual extraction, maintaining the original file structure
- **Multi-format Support**: Handle various Android application formats including APK packages, standalone DEX files, and ZIP archives
- **Resource Analysis**: Browse and inspect application resources including XML layouts, images, and string constants using integrated apktool

### Code Analysis and Editing
- **Smali Assembly Support**: Rich editor for Smali assembly language with comprehensive syntax highlighting and intelligent code completion
- **Multi-decompiler Integration**: Support for multiple Java decompilers (JADX, CFR, Vineflower) to analyze Dalvik bytecode from different perspectives  
- **Search and Navigation**: Powerful search capabilities across method references, field references, string constants, and class hierarchies

### Application Deployment
- **Integrated Signing**: Built-in APK signing using `apksig` library with `zipalign` optimization for production-ready applications
- **ADB Integration**: Direct deployment and execution on connected Android devices through Android Debug Bridge
- **Development Workflow**: Seamless edit-test-deploy cycle for rapid application modification and testing

**Sources:** [README.MD:34-42]()

## Technology Stack and Architecture

Dalvikus is built using modern cross-platform technologies to ensure consistent performance across operating systems:

```mermaid
graph TB
    subgraph "Platform Layer"
        JVM["JDK 17+ Runtime"]
        COMPOSE["Compose Multiplatform UI"]
        KOTLIN["Kotlin Multiplatform"]
    end
    
    subgraph "Android Toolchain"
        SDK["Android SDK"]
        ADB["ADB (Android Debug Bridge)"]
        APKSIG["apksig Signing Library"]
        ZIPALIGN["zipalign Tool"]
    end
    
    subgraph "Analysis Tools"
        JADX["JADX Decompiler"]
        CFR["CFR Decompiler"] 
        VINEFLOWER["Vineflower Decompiler"]
        APKTOOL["apktool Resource Parser"]
        ANTLR["ANTLR Parser Generator"]
    end
    
    subgraph "Core Components"
        MAIN["Main Application"]
        EDITOR["Code Editor System"]
        PROCESSOR["APK Processing Engine"]
        DEPLOYER["Deployment System"]
    end
    
    JVM --> MAIN
    COMPOSE --> MAIN
    KOTLIN --> MAIN
    
    MAIN --> EDITOR
    MAIN --> PROCESSOR
    MAIN --> DEPLOYER
    
    PROCESSOR --> JADX
    PROCESSOR --> CFR
    PROCESSOR --> VINEFLOWER
    PROCESSOR --> APKTOOL
    PROCESSOR --> ANTLR
    
    DEPLOYER --> ADB
    DEPLOYER --> APKSIG
    DEPLOYER --> ZIPALIGN
    
    EDITOR --> SDK
```

**Platform Requirements:**
- **Runtime**: JDK 11 or higher for cross-platform compatibility
- **Operating Systems**: Windows, Linux, and macOS support through Compose Multiplatform
- **Android SDK**: Required for ADB functionality and APK signing operations

**Sources:** [README.MD:46-50]()

## Target Users and Use Cases

### Primary User Groups

**Security Researchers**: Analyze malware samples, investigate security vulnerabilities, and understand application behavior through comprehensive reverse engineering capabilities.

**Android Developers**: Debug applications, analyze third-party libraries, understand implementation patterns, and optimize application performance.

**Academic Researchers**: Study Android application architecture, conduct research on mobile security, and teach reverse engineering concepts.

### Common Use Cases

```mermaid
graph LR
    subgraph "Analysis Workflows"
        MALWARE["Malware Analysis"]
        DEBUG["Application Debugging"]
        RESEARCH["Security Research"]
        EDUCATION["Educational Analysis"]
    end
    
    subgraph "Modification Workflows"
        PATCH["Security Patching"]
        LOCALIZATION["App Localization"]
        CUSTOMIZATION["Feature Modification"]
        TESTING["Penetration Testing"]
    end
    
    subgraph "Core Dalvikus Features"
        DECOMPILE["Multi-Decompiler Support"]
        EDIT["Smali Editor"]
        SIGN["APK Signing"]
        DEPLOY["ADB Deployment"]
    end
    
    MALWARE --> DECOMPILE
    DEBUG --> EDIT
    RESEARCH --> DECOMPILE
    EDUCATION --> EDIT
    
    PATCH --> EDIT
    LOCALIZATION --> EDIT
    CUSTOMIZATION --> EDIT
    TESTING --> DEPLOY
    
    DECOMPILE --> SIGN
    EDIT --> SIGN
    SIGN --> DEPLOY
```

**Sources:** [README.MD:7-8](), [README.MD:10-11]()

## System Components and Code Architecture

The following diagram shows the primary code entities and their relationships within the Dalvikus application:

```mermaid
graph TB
    subgraph "UI Layer (composeApp)"
        MAIN_UI["MainApplicationWindow"]
        NAV_RAIL["NavigationRail"]
        TAB_VIEW["TabView"] 
        EDITOR_VIEW["EditorView"]
        TREE_VIEW["FileTreeView"]
    end
    
    subgraph "Processing Engine"
        APK_NODE["ApkNode"]
        ZIP_NODE["ZipNode"] 
        DEX_NODE["DexFileNode"]
        CLASS_NODE["DexEntryClassNode"]
        SMALI_PARSER["SmaliParser (ANTLR)"]
    end
    
    subgraph "Editor System"
        SMALI_TAB["SmaliTab"]
        CODE_TAB["CodeTab"]
        SYNTAX_HIGHLIGHTER["SyntaxHighlighter"]
        CODE_ASSIST["CodeAssist"]
    end
    
    subgraph "External Integration"
        DECOMPILER_SUITE["DecompilerSuite"]
        APK_SIGNER["ApkSigner"]
        ADB_RUNNER["AdbRunner"]
        SETTINGS_MANAGER["DalvikusSettings"]
    end
    
    MAIN_UI --> NAV_RAIL
    MAIN_UI --> TAB_VIEW
    TAB_VIEW --> EDITOR_VIEW
    NAV_RAIL --> TREE_VIEW
    
    TREE_VIEW --> ZIP_NODE
    ZIP_NODE --> APK_NODE
    APK_NODE --> DEX_NODE
    DEX_NODE --> CLASS_NODE
    
    EDITOR_VIEW --> SMALI_TAB
    EDITOR_VIEW --> CODE_TAB
    SMALI_TAB --> SYNTAX_HIGHLIGHTER
    SMALI_TAB --> CODE_ASSIST
    
    CLASS_NODE --> SMALI_PARSER
    CLASS_NODE --> DECOMPILER_SUITE
    APK_NODE --> APK_SIGNER
    APK_SIGNER --> ADB_RUNNER
    
    MAIN_UI --> SETTINGS_MANAGER
```

### Key Code Entities

**File Processing Hierarchy:**
- `ZipNode`: Base handler for ZIP/JAR archive manipulation
- `ApkNode`: Specialized APK file processing with Android-specific logic  
- `DexFileNode`: DEX bytecode container and analysis
- `DexEntryClassNode`: Individual class-level operations within DEX files

**Editor Components:**
- `SmaliTab`: Dual-view editor supporting both Smali assembly and decompiled Java
- `CodeTab`: General-purpose code editor for various file types
- `SyntaxHighlighter`: Multi-language syntax highlighting engine
- `CodeAssist`: Intelligent code completion for Smali assembly

**Integration Services:**
- `DecompilerSuite`: Manages multiple decompiler implementations (JADX, CFR, Vineflower)
- `ApkSigner`: Handles cryptographic signing using apksig library
- `AdbRunner`: Manages Android Debug Bridge communication for device deployment

**Sources:** Architecture diagrams provided in context, inferred from system overview

## Ethical Use and Legal Considerations

Dalvikus is designed exclusively for legitimate security research, educational purposes, and authorized application analysis. The tool includes prominent warnings about responsible use and is intended to support the security community in improving Android application security through ethical reverse engineering practices.

**Sources:** [README.MD:10-11]()

---

This comprehensive toolkit represents a modern approach to Android reverse engineering, combining powerful analysis capabilities with an intuitive user interface to support the growing needs of security researchers and developers working with Android applications.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/composeResources/values/strings.xml](composeApp/src/commonMain/composeResources/values/strings.xml)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt)
- [composeApp/src/jvmMain/kotlin/main.kt](composeApp/src/jvmMain/kotlin/main.kt)

</details>



## Purpose and Scope

This document provides a high-level overview of the Dalvikus system architecture, focusing on how the major components interact and the overall data flow through the application. Dalvikus is a Compose Multiplatform Android reverse engineering toolkit that processes APK files, provides code editing capabilities, and integrates with Android development tools.

For detailed information about specific UI components, see [User Interface](#2). For code editing functionality, see [Code Editor System](#3). For APK processing details, see [APK Processing Engine](#4).

## Overall System Architecture

Dalvikus follows a layered architecture with clear separation between the user interface, core processing logic, and external tool integration. The system is built using Compose Multiplatform and follows reactive patterns throughout.

```mermaid
graph TB
    subgraph "Application Layer"
        MAIN["main()"]
        APP["App"]
        BOOTSTRAP["handleUncaughtExceptions()"]
    end
    
    subgraph "UI Management Layer"
        NAVIGATION["selectedNavItem"]
        TABMGR["TabManager"]
        SETTINGS_UI["DalvikusSettings"]
        SNACKBAR["SnackbarManager"]
    end
    
    subgraph "Content Processing Layer"
        TREE_ROOT["uiTreeRoot"]
        FILE_NODES["File Node System"]
        EDITOR_CORE["Editor System"]
    end
    
    subgraph "External Integration Layer"
        APK_SIGNER["ApkSigner"]
        ADB_DEPLOYER["AdbDeployer"]
        ERROR_DIALOG["ErrorReportDialog"]
    end
    
    MAIN --> APP
    MAIN --> BOOTSTRAP
    APP --> NAVIGATION
    APP --> TABMGR
    APP --> SETTINGS_UI
    APP --> SNACKBAR
    
    NAVIGATION --> TREE_ROOT
    TABMGR --> EDITOR_CORE
    TREE_ROOT --> FILE_NODES
    
    APP --> APK_SIGNER
    APP --> ADB_DEPLOYER
    BOOTSTRAP --> ERROR_DIALOG
    SNACKBAR --> ERROR_DIALOG
```

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:14-38](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:151-158]()

## Application Entry Point and Bootstrap

The application follows a standard Compose Multiplatform pattern with platform-specific entry points and shared UI code. The bootstrap process handles system configuration, exception handling, and window setup.

```mermaid
graph LR
    MAIN_FUNC["main()"] --> SYSTEM_CONFIG["System Configuration"]
    SYSTEM_CONFIG --> EXCEPTION_HANDLER["handleUncaughtExceptions()"]
    EXCEPTION_HANDLER --> WINDOW_CREATE["Window Creation"]
    WINDOW_CREATE --> APP_COMPOSE["App Composable"]
    
    SYSTEM_CONFIG --> PROPS["System Properties"]
    SYSTEM_CONFIG --> LOOK_FEEL["UIManager.setSystemLookAndFeel()"]
    
    EXCEPTION_HANDLER --> THREAD_HANDLER["Thread.setDefaultUncaughtExceptionHandler()"]
    EXCEPTION_HANDLER --> CRT_HANDLER["CoroutineExceptionHandler"]
    
    WINDOW_CREATE --> WINDOW_STATE["rememberWindowState()"]
    WINDOW_CREATE --> KEY_EVENTS["ctrlShortcuts(keyActionMap)"]
    WINDOW_CREATE --> CLOSE_HANDLER["showExitDialog"]
```

The application initializes several global singletons that are used throughout the system:

| Component | Type | Purpose |
|-----------|------|---------|
| `dalvikusSettings` | `DalvikusSettings` | Global configuration management |
| `tabManager` | `TabManager` | Open file tab state |
| `selectedNavItem` | `MutableState<String>` | Current navigation selection |

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:14-38](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:151-161](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:54-64]()

## User Interface Architecture

The main UI is structured as a scaffold with navigation rail, split-pane content area, and top bar. The interface uses Compose's reactive state management and follows Material 3 design patterns.

```mermaid
graph TB
    subgraph "Main UI Structure"
        SCAFFOLD["Scaffold"]
        TOP_BAR["TopBar()"]
        CONTENT["Content()"]
        SNACKBAR_HOST["SnackbarHost"]
    end
    
    subgraph "Content Layout"
        NAV_RAIL["NavigationRail"]
        SPLIT_PANE["HorizontalSplitPane"]
        LEFT_PANEL["LeftPanelContent()"]
        RIGHT_PANEL["RightPanelContent()"]
    end
    
    subgraph "Navigation Items"
        EDITOR_NAV["Editor"]
        DECOMPILER_NAV["Decompiler"] 
        RESOURCES_NAV["Resources"]
        PACKAGING_NAV["Packaging"]
        SETTINGS_NAV["Settings"]
        FILES_NAV["Files"]
        SEARCH_NAV["Search"]
    end
    
    SCAFFOLD --> TOP_BAR
    SCAFFOLD --> CONTENT
    SCAFFOLD --> SNACKBAR_HOST
    
    CONTENT --> NAV_RAIL
    CONTENT --> SPLIT_PANE
    SPLIT_PANE --> LEFT_PANEL
    SPLIT_PANE --> RIGHT_PANEL
    
    NAV_RAIL --> EDITOR_NAV
    NAV_RAIL --> DECOMPILER_NAV
    NAV_RAIL --> RESOURCES_NAV
    NAV_RAIL --> PACKAGING_NAV
    NAV_RAIL --> SETTINGS_NAV
    NAV_RAIL --> FILES_NAV
    NAV_RAIL --> SEARCH_NAV
```

The navigation system uses string-based keys to switch between different views, with the current selection stored in `selectedNavItem`. Each navigation item corresponds to different content being displayed in the right panel.

**Navigation Items:**
- `"Editor"` - Code editing interface
- `"Decompiler"` - Decompiled code viewing
- `"Resources"` - APK resource browser
- `"Packaging"` - APK signing and deployment
- `"Settings"` - Configuration interface

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:162-282](), [composeApp/src/commonMain/composeResources/values/strings.xml:34-40]()

## Core Processing Systems

The application manages different types of content through specialized processing systems. These systems handle file loading, parsing, editing, and rebuilding of APK components.

```mermaid
graph LR
    subgraph "File System"
        TREE_ROOT["uiTreeRoot"]
        APK_NODE["ApkNode"]
        DEX_NODE["DexFileNode"] 
        ZIP_NODE["ZipNode"]
    end
    
    subgraph "Processing Engines"
        SMALI_PROC["Smali Processing"]
        RES_PROC["Resource Processing"]
        EDITOR_PROC["Editor Processing"]
    end
    
    subgraph "External Tools"
        JADX["JADX Decompiler"]
        CFR["CFR Decompiler"]
        VINEFLOWER["Vineflower Decompiler"]
        ADB["Android Debug Bridge"]
        ZIPALIGN["zipalign"]
    end
    
    TREE_ROOT --> APK_NODE
    APK_NODE --> DEX_NODE
    APK_NODE --> ZIP_NODE
    
    DEX_NODE --> SMALI_PROC
    ZIP_NODE --> RES_PROC
    TREE_ROOT --> EDITOR_PROC
    
    SMALI_PROC --> JADX
    SMALI_PROC --> CFR
    SMALI_PROC --> VINEFLOWER
    
    APK_NODE --> ADB
    APK_NODE --> ZIPALIGN
```

**Sources:** [composeApp/src/commonMain/composeResources/values/strings.xml:52-59](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:401-432]()

## Error Handling and Reporting Architecture  

The application implements comprehensive error handling through multiple layers, from UI feedback to detailed error reporting capabilities.

```mermaid
graph TB
    subgraph "Exception Sources"
        UI_ERRORS["UI Exceptions"]
        COROUTINE_ERRORS["Coroutine Exceptions"] 
        THREAD_ERRORS["Thread Exceptions"]
        IO_ERRORS["I/O Exceptions"]
    end
    
    subgraph "Error Handling Layer"
        CRT_HANDLER["crtExHandler"]
        THREAD_HANDLER["Thread.setDefaultUncaughtExceptionHandler()"]
        SNACKBAR_MGR["SnackbarManager"]
    end
    
    subgraph "User Feedback"
        SNACKBAR["Snackbar Display"]
        ERROR_DIALOG["ErrorReportDialog"]
        GITHUB_INTEGRATION["GitHub Issue Creation"]
    end
    
    COROUTINE_ERRORS --> CRT_HANDLER
    THREAD_ERRORS --> THREAD_HANDLER
    UI_ERRORS --> SNACKBAR_MGR
    IO_ERRORS --> SNACKBAR_MGR
    
    CRT_HANDLER --> ERROR_DIALOG
    THREAD_HANDLER --> ERROR_DIALOG
    SNACKBAR_MGR --> SNACKBAR
    
    ERROR_DIALOG --> GITHUB_INTEGRATION
    SNACKBAR --> CLIPBOARD["Copy to Clipboard"]
```

The error handling system provides multiple feedback mechanisms:

| Component | Purpose | User Action |
|-----------|---------|-------------|
| `SnackbarManager.showError()` | Temporary error notifications | Copy stack trace |
| `SnackbarManager.showSuccess()` | Operation success feedback | Dismiss |
| `ErrorReportDialog` | Detailed error reporting | Report to GitHub |
| `crtExHandler` | Coroutine exception handling | Automatic |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:16-60](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:45-64](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:124-186]()

## State Management and Configuration

The application uses a combination of Compose state management and persistent configuration through the settings system.

```mermaid
graph TB
    subgraph "Global State"
        DALVIKUS_SETTINGS["dalvikusSettings: DalvikusSettings"]
        TAB_MANAGER["tabManager: TabManager"] 
        SELECTED_NAV["selectedNavItem: MutableState"]
        UI_TREE_ROOT["uiTreeRoot"]
    end
    
    subgraph "Persistent Settings Categories"
        GENERAL_SET["General Settings"]
        SMALI_SET["Smali Settings"]  
        DECOMPILER_SET["Decompiler Settings"]
        EDITOR_SET["Editor Settings"]
        SIGNING_SET["Signing Settings"]
    end
    
    subgraph "Runtime State"
        SHOW_TREE["showTree: MutableState"]
        SEARCH_STATE["SearchBarState"]
        SNACKBAR_STATE["SnackbarHostState"]
    end
    
    DALVIKUS_SETTINGS --> GENERAL_SET
    DALVIKUS_SETTINGS --> SMALI_SET
    DALVIKUS_SETTINGS --> DECOMPILER_SET
    DALVIKUS_SETTINGS --> EDITOR_SET
    DALVIKUS_SETTINGS --> SIGNING_SET
    
    SELECTED_NAV --> UI_TREE_ROOT
    TAB_MANAGER --> UI_TREE_ROOT
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:151-161](), [composeApp/src/commonMain/composeResources/values/strings.xml:44-61]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/composeResources/values/strings.xml](composeApp/src/commonMain/composeResources/values/strings.xml)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt)

</details>



This document covers the Dalvikus user interface architecture, including the main application window layout, navigation system, panel structure, and content rendering. It focuses on the Compose Multiplatform implementation that provides the primary user interaction layer for Android reverse engineering operations.

For information about specific editor functionality and text editing features, see [Code Editor System](#3). For details about APK file browsing and tree navigation, see [File Tree and Navigation](#2.2).

## Application Window Architecture

The Dalvikus UI is built around a scaffold-based layout with a top application bar, navigation rail, and split-pane content area. The main application structure centers on the `App` composable function which orchestrates all UI components.

### Main Application Structure

```mermaid
graph TB
    App["App()"] --> Scaffold["Scaffold"]
    Scaffold --> TopBar["TopBar()"]
    Scaffold --> Content["Content()"] 
    Scaffold --> SnackbarHost["SnackbarHost"]
    
    Content --> Row["Row Layout"]
    Row --> NavColumn["Navigation Column"]
    Row --> SplitPane["HorizontalSplitPane"]
    
    NavColumn --> NavigationRail["NavigationRail"]
    NavigationRail --> NavItems["Navigation Items"]
    NavigationRail --> SearchButton["Search Button"]
    NavigationRail --> TreeButton["Tree Toggle Button"]
    
    SplitPane --> LeftPanel["Left Panel (Tree)"]
    SplitPane --> RightPanel["Right Panel (Content)"]
    
    LeftPanel --> LeftPanelContent["LeftPanelContent()"]
    RightPanel --> RightPanelContent["RightPanelContent()"]
```

The application uses a `Scaffold` with `HazeState` for visual effects and integrates a snackbar system for user feedback. The layout employs a split-pane design with animated transitions.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:64-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:162-282]()

### Navigation System

The navigation is implemented through a `NavigationRail` with predefined navigation items stored in a list structure:

| Navigation Item | Icon | String Resource | Purpose |
|----------------|------|----------------|---------|
| `Editor` | `Icons.Default.Edit` | `nav_editor` | Code editing interface |
| `Decompiler` | `Icons.Default.Coffee` | `nav_decompiler` | Decompiled code view |
| `Resources` | `Icons.Default.ThreadUnread` | `nav_resources` | APK resource browser |
| `Packaging` | `Icons.Default.Key` | `nav_signing` | APK signing and deployment |
| `Settings` | `Icons.Default.Settings` | `nav_settings` | Application configuration |

```mermaid
graph LR
    selectedNavItem["selectedNavItem (global state)"] --> RightPanelContent["RightPanelContent()"]
    
    NavItems["navItems list"] --> NavigationRail["NavigationRail"]
    NavigationRail --> NavRailItem1["Editor"]
    NavigationRail --> NavRailItem2["Decompiler"] 
    NavigationRail --> NavRailItem3["Resources"]
    NavigationRail --> NavRailItem4["Packaging"]
    NavigationRail --> NavRailItem5["Settings"]
    
    NavRailItem1 --> UpdateState["onClick: selectedNavItem = item.key"]
    NavRailItem2 --> UpdateState
    NavRailItem3 --> UpdateState
    NavRailItem4 --> UpdateState
    NavRailItem5 --> UpdateState
    
    UpdateState --> RightPanelContent
```

The navigation state is managed through a global `selectedNavItem` variable that controls which content view is displayed in the right panel.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:167-173](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:194-204](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:160]()

## Panel Layout System

### Split Pane Implementation

The main content area uses `HorizontalSplitPane` with animated positioning to show/hide the left panel containing the file tree:

```mermaid
graph TB
    HorizontalSplitPane["HorizontalSplitPane"] --> FirstPane["first(minSize: 200.dp or 0.dp)"]
    HorizontalSplitPane --> SecondPane["second(minSize: 400.dp)"]
    
    FirstPane --> AnimatedVisibility["AnimatedVisibility(visible: showTree)"]
    AnimatedVisibility --> Card["Card(surfaceContainerLow)"]
    Card --> LeftPanelContent["LeftPanelContent()"]
    
    SecondPane --> RightPanelContent["RightPanelContent()"]
    
    showTree["showTree state"] --> AnimatedVisibility
    showTree --> animatedSplit["animatedSplit (0f or 0.25f)"]
    animatedSplit --> splitPaneState["splitPaneState.positionPercentage"]
```

The split pane position animates between 0% (hidden) and 25% (visible) based on the `showTree` state, with smooth transitions using `animateFloatAsState`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:250-278](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:174-175]()

### Right Panel Content Routing

The right panel uses `AnimatedContent` to switch between different views based on the selected navigation item:

```mermaid
graph LR
    RightPanelContent["RightPanelContent()"] --> AnimatedContent["AnimatedContent(targetState: selectedNavItem)"]
    
    AnimatedContent --> EditorDecompiler["Editor/Decompiler → DefaultCard { TabView() }"]
    AnimatedContent --> ResourcesRoute["Resources → ResourcesView()"]
    AnimatedContent --> PackagingRoute["Packaging → PackagingView()"]
    AnimatedContent --> SettingsRoute["Settings → SettingsView()"]
    
    EditorDecompiler --> TabView["TabView"]
    ResourcesRoute --> ResourcesView["ResourcesView"]
    PackagingRoute --> PackagingView["PackagingView"]
    SettingsRoute --> SettingsView["SettingsView"]
```

Both "Editor" and "Decompiler" navigation items route to the same `TabView` component, which handles displaying different types of file content through tabs.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt:17-33]()

## Tab Content System

### Tab Type Rendering

The tab system supports multiple content types through the `TabContentRenderer` function:

```mermaid
graph TD
    TabContentRenderer["TabContentRenderer(tab: TabElement)"] --> WelcomeTabRoute["WelcomeTab → WelcomeView()"]
    TabContentRenderer --> CodeTabRoute["CodeTab → EditorView(tab)"]
    TabContentRenderer --> SmaliTabRoute["SmaliTab → EditorView(tab)"]
    TabContentRenderer --> ImageTabRoute["ImageTab → ImageView(tab)"]
    
    WelcomeTabRoute --> WelcomeView["WelcomeView"]
    CodeTabRoute --> EditorView1["EditorView"]
    SmaliTabRoute --> EditorView2["EditorView"]
    ImageTabRoute --> ImageView["ImageView"]
```

The renderer pattern allows different tab types to be handled by appropriate view components, with both `CodeTab` and `SmaliTab` using the same `EditorView` component.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt:18-28]()

### Tab Element Types

| Tab Type | Purpose | Renderer Component |
|----------|---------|-------------------|
| `WelcomeTab` | Application introduction | `WelcomeView()` |
| `CodeTab` | Generic code editing | `EditorView(tab)` |
| `SmaliTab` | Smali assembly editing | `EditorView(tab)` |
| `ImageTab` | Image resource viewing | `ImageView(tab)` |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt:20-27]()

## Top Application Bar

The top bar provides application branding, theme toggle, update notifications, and deployment actions:

```mermaid
graph LR
    TopBar["TopBar()"] --> CenterAlignedTopAppBar["CenterAlignedTopAppBar"]
    
    CenterAlignedTopAppBar --> NavigationIcon["Theme Toggle Button"]
    CenterAlignedTopAppBar --> Title["App Title & Description"]
    CenterAlignedTopAppBar --> Actions["Actions Section"]
    
    Title --> AppName["dalvikus"]
    Title --> AppDesc["Bewitch your apps."]
    
    Actions --> UpdateButton["Update Button (conditional)"]
    Actions --> DeployButton["DeployButton()"]
    
    DeployButton --> DropdownMenu["APK Selection Dropdown"]
    DropdownMenu --> ApkItems["sign_deploy_app items"]
```

The deployment functionality integrates with APK signing and ADB deployment through the top bar actions.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:284-397](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:399-432]()

## Global UI Systems

### Drag and Drop Integration

The file tree navigation rail item implements drag and drop functionality for loading APK files:

```mermaid
graph TB
    TreeButton["Files Navigation Item"] --> DragAndDropTarget["dragAndDropTarget modifier"]
    DragAndDropTarget --> TreeDragAndDropTarget["TreeDragAndDropTarget"]
    TreeDragAndDropTarget --> SnackbarManager["SnackbarManager feedback"]
    TreeDragAndDropTarget --> FileValidation["File type validation"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:242-246](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:181-182]()

### Keyboard Shortcuts

Global keyboard shortcuts are mapped through the `keyActionMap`:

| Shortcut | Action | Implementation |
|----------|--------|---------------|
| `shortcutToggleEditorDecompiler` | Toggle between Editor/Decompiler views | Updates `selectedNavItem` |
| `shortcutTreeAdd` | Show file add dialog | Sets `showTreeAddFileDialog = true` |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:434-443]()

### Snackbar System

User feedback is managed through a centralized `SnackbarManager` with localized resources:

```mermaid
graph LR
    SnackbarResources["SnackbarResources"] --> SnackbarManager["SnackbarManager"]
    SnackbarManager --> SnackbarHostState["SnackbarHostState"]
    SnackbarHostState --> SnackbarHost["SnackbarHost in Scaffold"]
    
    LocalSnackbarManager["LocalSnackbarManager"] --> ComponentAccess["Component access via LocalSnackbarManager.current"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:125-149](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:130-139]()

---

# Page: Main Application Window

# Main Application Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/composeResources/values/strings.xml](composeApp/src/commonMain/composeResources/values/strings.xml)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt)

</details>



This page documents the main application window structure, layout components, and global UI systems that form the foundation of the Dalvikus user interface. It covers the overall window architecture, navigation patterns, and core UI components that coordinate the application's various functional areas.

For detailed information about specific content areas, see [File Tree and Navigation](#2.2), [Tab Management System](#2.3), and [Resource Browser](#2.4).

## Main Window Architecture

The main application window follows a structured layout built with Compose Multiplatform, using a combination of scaffold, split panes, and navigation components to create a professional reverse engineering interface.

### Application Window Layout

```mermaid
graph TB
    subgraph MainWindow ["App() - Main Window"]
        subgraph ScaffoldContainer ["Scaffold Container"]
            TopBar["TopBar()" ]
            MainContent["Content() - Main Layout"]
            SnackbarHost["SnackbarHost"]
        end
        
        subgraph ContentLayout ["HorizontalSplitPane Layout"]
            NavRail["NavigationRail"]
            LeftPanel["LeftPanelContent()"]
            RightPanel["RightPanelContent()"]
        end
        
        subgraph GlobalSystems ["Global UI Systems"]
            SearchOverlay["SearchView(searchBarState)"]
            DragDropTarget["TreeDragAndDropTarget"]
            ExitDialog["AlertDialog - Exit Confirmation"]
        end
    end
    
    TopBar --> MainContent
    MainContent --> NavRail
    MainContent --> LeftPanel
    MainContent --> RightPanel
    MainContent --> SearchOverlay
    NavRail -.-> LeftPanel
    NavRail -.-> RightPanel
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:64-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:162-282]()

### UI Component Hierarchy

```mermaid
graph LR
    subgraph CoreComponents ["Core UI Components"]
        App["App()"]
        Content["Content()"]
        TopBar["TopBar()"]
        ProvideSnackbar["ProvideSnackbar()"]
    end
    
    subgraph NavigationComponents ["Navigation Components"]
        NavigationRail["NavigationRail"]
        NavItem1["Editor NavItem"]
        NavItem2["Decompiler NavItem"] 
        NavItem3["Resources NavItem"]
        NavItem4["Packaging NavItem"]
        NavItem5["Settings NavItem"]
        SearchNav["Search NavItem"]
        FilesNav["Files NavItem"]
    end
    
    subgraph PanelComponents ["Panel Components"]
        LeftPanelContent["LeftPanelContent()"]
        RightPanelContent["RightPanelContent()"]
        SplitPaneState["rememberSplitPaneState(0.25f)"]
    end
    
    App --> Content
    App --> TopBar
    App --> ProvideSnackbar
    Content --> NavigationRail
    NavigationRail --> NavItem1
    NavigationRail --> NavItem2
    NavigationRail --> NavItem3
    NavigationRail --> NavItem4
    NavigationRail --> NavItem5
    NavigationRail --> SearchNav
    NavigationRail --> FilesNav
    Content --> SplitPaneState
    SplitPaneState --> LeftPanelContent
    SplitPaneState --> RightPanelContent
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:167-173](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:194-247]()

## Top Application Bar

The `TopBar()` component provides global application controls and status information at the top of the window.

### Top Bar Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Theme Toggle | Switch between light/dark themes | `IconButton` with `LocalThemeIsDark.current` |
| App Title & Description | Branding with animated icon | `CenterAlignedTopAppBar` with `infiniteRepeatable` animation |
| Update Notification | Shows available version updates | `LinkButton` with GitHub release checking |
| Deploy Button | Quick APK signing and deployment | `DeployButton()` with APK selection dropdown |

The top bar uses `CenterAlignedTopAppBar` with custom colors from `MaterialTheme.colorScheme.surfaceVariant` and includes a floating animation effect on the app icon using `rememberInfiniteTransition()`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:286-397](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:399-432]()

## Navigation Rail System

The navigation rail serves as the primary navigation mechanism, allowing users to switch between different functional areas of the application.

### Navigation Items Configuration

```mermaid
graph TB
    subgraph NavItems ["Navigation Items"]
        Editor["Editor - Icons.Default.Edit"]
        Decompiler["Decompiler - Icons.Default.Coffee"] 
        Resources["Resources - Icons.Default.ThreadUnread"]
        Packaging["Packaging - Icons.Default.Key"]
        Settings["Settings - Icons.Default.Settings"]
    end
    
    subgraph UtilityItems ["Utility Navigation"]
        Search["Search - Icons.Default.Search"]
        FileTree["File Tree - Icons.Default.FamilyHistory"]
    end
    
    subgraph StateManagement ["Navigation State"]
        selectedNavItem["selectedNavItem: String"]
        showTree["showTree: Boolean"]
        searchBarState["searchBarState"]
    end
    
    Editor -.-> selectedNavItem
    Decompiler -.-> selectedNavItem
    Resources -.-> selectedNavItem
    Packaging -.-> selectedNavItem
    Settings -.-> selectedNavItem
    Search -.-> searchBarState
    FileTree -.-> showTree
```

The navigation system uses a `selectedNavItem` string variable to track the current view and automatically saves settings when switching between views via `dalvikusSettings.saveAll()`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:160](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:167-173](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:194-247]()

## Content Panel System

The main content area uses a `HorizontalSplitPane` to create resizable panels for the file tree and main content display.

### Split Pane Configuration

```mermaid
graph LR
    subgraph SplitPaneSystem ["HorizontalSplitPane System"]
        SplitPaneState["rememberSplitPaneState(0.25f)"]
        AnimatedSplit["animateFloatAsState"]
        
        subgraph FirstPane ["first(minSize: 200.dp)"]
            AnimatedVisibility["AnimatedVisibility"]
            Card["Card with surfaceContainerLow"]
            LeftPanelContent["LeftPanelContent()"]
        end
        
        subgraph SecondPane ["second(minSize: 400.dp)"]
            RightPanelContent["RightPanelContent()"]
        end
    end
    
    showTree["showTree: Boolean"] -.-> AnimatedSplit
    AnimatedSplit -.-> SplitPaneState
    SplitPaneState --> FirstPane
    SplitPaneState --> SecondPane
    AnimatedVisibility --> Card
    Card --> LeftPanelContent
```

The split pane automatically animates between showing/hiding the left panel based on the `showTree` state, with smooth transitions using `fadeIn()`, `expandHorizontally()`, `fadeOut()`, and `shrinkHorizontally()` animations.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:165](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:250-278]()

## Global UI Systems

### Snackbar Management System

The application implements a comprehensive snackbar system for user feedback and error reporting.

```mermaid
graph TB
    subgraph SnackbarSystem ["Snackbar Management"]
        ProvideSnackbar["ProvideSnackbar()"]
        SnackbarManager["SnackbarManager"]
        SnackbarHostState["SnackbarHostState"]
        SnackbarResources["SnackbarResources"]
        LocalSnackbarManager["LocalSnackbarManager"]
    end
    
    subgraph Resources ["Snackbar Resources"]
        Copy["copy: Res.string.copy"]
        SnackFailed["snackFailed: Res.string.snack_failed"]
        SnackSuccess["snackSuccess: Res.string.snack_success"]
        AssembleError["snackAssembleError: Res.string.snack_assemble_error"]
    end
    
    ProvideSnackbar --> SnackbarManager
    SnackbarManager --> SnackbarHostState
    SnackbarManager --> SnackbarResources
    SnackbarResources --> Copy
    SnackbarResources --> SnackFailed
    SnackbarResources --> SnackSuccess
    SnackbarResources --> AssembleError
```

The snackbar system integrates with clipboard functionality and coroutine scope management for asynchronous operations.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:124-149](), [composeApp/src/commonMain/composeResources/values/strings.xml:83-85]()

### Drag and Drop Integration

The application supports drag-and-drop file operations through the `TreeDragAndDropTarget` system, primarily integrated with the file tree navigation rail item.

The drag-and-drop target is configured with `dragAndDropTarget(shouldStartDragAndDrop = { true }, target = dragAndDropTarget)` and provides user feedback for unsupported file types.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:180-182](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:242-246]()

## Keyboard Shortcuts and Global Actions

The main window implements a global keyboard shortcut system for common operations.

### Keyboard Action Mapping

| Shortcut | Action | Implementation |
|----------|--------|----------------|
| `shortcutToggleEditorDecompiler` | Switch between Editor and Decompiler views | Updates `selectedNavItem` variable |
| `shortcutTreeAdd` | Open file selection dialog | Sets `showTreeAddFileDialog = true` |

The keyboard shortcuts are defined in `keyActionMap` and integrated into the global key handling system.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:434-443]()

### Exit Dialog System

The application implements a confirmation dialog for exit operations to prevent accidental data loss.

```mermaid
graph TB
    subgraph ExitDialog ["Exit Confirmation Dialog"]
        showExitDialog["showExitDialog: MutableState<Boolean>"]
        AlertDialog["AlertDialog"]
        ConfirmButton["Confirm - ExitToApp Icon"]
        DismissButton["Dismiss - Cancel Icon"]
        SaveSettings["dalvikusSettings.saveAll()"]
        ExitCallback["onExitConfirmed()"]
    end
    
    showExitDialog --> AlertDialog
    AlertDialog --> ConfirmButton
    AlertDialog --> DismissButton
    ConfirmButton --> SaveSettings
    SaveSettings --> ExitCallback
```

The exit dialog ensures that settings are saved before application termination and provides clear user feedback with appropriate icons and localized strings.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:90-121](), [composeApp/src/commonMain/composeResources/values/strings.xml:19-20]()

---

# Page: File Tree and Navigation

# File Tree and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingViewModel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingViewModel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt)

</details>



This document covers the file tree system used to browse and navigate APK contents in Dalvikus. The file tree provides a hierarchical view of loaded APK/DEX/ZIP files and enables file selection for editing. For information about the tab management system that handles opened files, see [Tab Management System](#2.3). For details about the resource browser interface, see [Resource Browser](#2.4).

## Tree Node Architecture

The file tree is built on a hierarchical node system where each file or directory is represented by a `Node` implementation. The tree supports various archive types and maintains a consistent API for navigation.

```mermaid
graph TD
    HiddenRoot["HiddenRoot<br/>(uiTreeRoot)"] --> ApkNode["ApkNode<br/>(.apk files)"]
    HiddenRoot --> ZipNode["ZipNode<br/>(.zip/.jar files)"]
    HiddenRoot --> DexFileNode["DexFileNode<br/>(.dex files)"]
    
    ApkNode --> DexFileNode2["DexFileNode<br/>(classes.dex)"]
    ApkNode --> ZipEntryNode["ZipEntryNode<br/>(manifest, resources)"]
    
    ZipNode --> ZipEntryNode2["ZipEntryNode<br/>(archive contents)"]
    
    DexFileNode --> DexEntryClassNode["DexEntryClassNode<br/>(individual classes)"]
    DexFileNode2 --> DexEntryClassNode2["DexEntryClassNode<br/>(individual classes)"]
    
    ZipEntryNode --> FileNode["FileNode<br/>(editable files)"]
    ZipEntryNode2 --> FileNode2["FileNode<br/>(editable files)"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:15-19](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:45-50]()

## Left Panel UI Structure

The file tree is displayed in the left panel of the main application window through a series of composable components.

```mermaid
graph TD
    LeftPanelContent["LeftPanelContent<br/>Main container"] --> Scaffold["Scaffold<br/>Layout wrapper"]
    
    Scaffold --> FloatingActionButton["ExtendedFloatingActionButton<br/>Add files (+)"]
    Scaffold --> TreeView["TreeView<br/>Tree renderer"]
    Scaffold --> DragDropTarget["TreeDragAndDropTarget<br/>File drop handling"]
    
    TreeView --> LazyColumn["LazyColumn<br/>Scrollable list"]
    LazyColumn --> TreeRow["TreeRow<br/>Individual items"]
    
    TreeRow --> ListItem["ListItem<br/>Material3 component"]
    ListItem --> ExpandIcon["Expand/Collapse Icon"]
    ListItem --> FileIcon["File Type Icon"] 
    ListItem --> FileName["File Name Text"]
    ListItem --> Metadata["File Metadata"]
    
    LeftPanelContent --> FileSelectorDialog["FileSelectorDialog<br/>File picker"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:54-135](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt:39-134]()

## File Loading and Management

Files can be added to the tree through multiple methods: drag and drop, file dialog selection, and programmatic addition.

```mermaid
flowchart LR
    UserAction["User Action"] --> DragDrop["Drag & Drop<br/>TreeDragAndDropTarget"]
    UserAction --> FloatingButton["FAB Click<br/>showTreeAddFileDialog"]
    UserAction --> Programmatic["Programmatic<br/>addFileToTree()"]
    
    DragDrop --> ValidateFile["File Validation<br/>editableFiles list"]
    FloatingButton --> FileSelectorDialog["FileSelectorDialog<br/>file picker"]
    FileSelectorDialog --> ValidateFile
    
    ValidateFile --> NodeFactory["NodeFactory.createNode()<br/>Create appropriate node"]
    Programmatic --> NodeFactory
    
    NodeFactory --> ApkNodeCreate["ApkNode creation<br/>(.apk files)"]
    NodeFactory --> ZipNodeCreate["ZipNode creation<br/>(.zip/.jar files)"] 
    NodeFactory --> DexNodeCreate["DexFileNode creation<br/>(.dex files)"]
    
    ApkNodeCreate --> AddToTree["uiTreeRoot.addChild()"]
    ZipNodeCreate --> AddToTree
    DexNodeCreate --> AddToTree
    
    AddToTree --> UIUpdate["UI State Update<br/>childrenFlow emission"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:137-144](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:41](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:59-71]()

## Tree Navigation and Selection

The tree supports expanding/collapsing container nodes and maintains selection state for integration with the tab system.

```mermaid
sequenceDiagram
    participant User
    participant TreeRow
    participant ExpandState as "expandedState<br/>Map<Node, Boolean>"
    participant ContainerNode
    participant ChildrenFlow as "childrenFlow<br/>StateFlow"
    participant Selection as "currentSelection<br/>var"

    User->>TreeRow: Click container node
    TreeRow->>ExpandState: Toggle expansion state
    TreeRow->>ContainerNode: loadChildren()
    ContainerNode->>ChildrenFlow: Emit updated children
    ChildrenFlow->>TreeRow: Recompose with children
    
    User->>TreeRow: Click file node
    TreeRow->>Selection: Update currentSelection
    Selection->>TreeView: Trigger recomposition
    TreeView->>TreeRow: Highlight selected item
```

The tree also supports programmatic selection and automatic expansion to show selected items:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `selectFileTreeNode()` | Programmatically select and scroll to node | [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:146-149]() |
| `scrollAndExpandSelection` | Trigger expansion of parent nodes | [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:52]() |
| `onFileSelected` | Handle file selection for tab creation | [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:114-128]() |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt:50](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt:74-92](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/TreeView.kt:107-120]()

## File Type Support and Filtering

The tree handles multiple archive formats with specific validation rules:

| File Extension | Node Type | Purpose |
|---------------|-----------|---------|
| `.apk` | `ApkNode` | Android application packages |
| `.dex`, `.odex` | `DexFileNode` | Dalvik executable files |
| `.jar`, `.zip` | `ZipNode` | Generic archives |
| `.apks` | `ApkNode` | APK splits |
| `.aab` | `ApkNode` | Android App Bundle |
| `.xapk` | `ApkNode` | Extended APK format |

The supported file types are defined in the `editableFiles` list and used for validation in drag-and-drop operations and file dialogs.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:41](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:63]()

## Integration with Editor System

When files are selected in the tree, they integrate with the tab management system to create appropriate editor tabs:

```mermaid
graph LR
    TreeSelection["File Selection<br/>TreeView.onFileSelected"] --> SpecialCase{"Special Cases"}
    SpecialCase -->|"resources.arsc"| ResourcesView["selectedNavItem = 'Resources'"]
    SpecialCase -->|"Regular FileNode"| CreateTab["node.createTab()"]
    
    CreateTab --> TabManager["tabManager.addOrSelectTab()"]
    TabManager --> EditorTab["Open in editor"]
    
    ResourcesView --> ResourcesBrowser["Show in Resources view"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:114-128]()

## Tree State Management

The tree maintains several pieces of global state for coordination with other UI components:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `uiTreeRoot` | `HiddenRoot` | Root container for all loaded files |
| `currentSelection` | `Node?` | Currently selected tree item |
| `scrollAndExpandSelection` | `MutableState<Boolean>` | Trigger for programmatic selection |
| `showTreeAddFileDialog` | `Boolean` | File selector dialog visibility |

The tree uses reactive state management with `StateFlow` for children collections and `mutableStateOf` for UI state, enabling automatic recomposition when the tree structure changes.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:45](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:51-52](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:43]()

---

# Page: Tab Management System

# Tab Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/CodeTab.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/CodeTab.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/ImageTab.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/ImageTab.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/SmaliTab.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/SmaliTab.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/TabElement.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/TabElement.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/WelcomeTab.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/WelcomeTab.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabManager.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabManager.kt)

</details>



## Purpose and Scope

The Tab Management System provides a multi-file editing interface for Dalvikus, allowing users to open and work with multiple files simultaneously. This system manages tab creation, selection, closing, and content rendering for different file types including Smali bytecode, general code files, and images.

For information about the code editor functionality within tabs, see [Code Editor System](#3). For the main application window layout, see [Main Application Window](#2.1).

## Tab Element Architecture

All tabs in the system implement the `TabElement` interface, which defines the core contract for tab behavior and properties.

```mermaid
graph TD
    subgraph "Tab Interface"
        TabElement["TabElement<br/>Interface"]
    end
    
    subgraph "Tab Implementations"
        WelcomeTab["WelcomeTab<br/>Default startup tab"]
        CodeTab["CodeTab<br/>General file editing"]
        SmaliTab["SmaliTab<br/>Dual-view Smali/Java"]
        ImageTab["ImageTab<br/>Image display"]
    end
    
    subgraph "Core Properties"
        TabId["tabId: String<br/>Unique identifier"]
        TabName["tabName(): String<br/>Display name"]
        TabIcon["tabIcon: ImageVector<br/>Tab icon"]
        HasChanges["hasUnsavedChanges<br/>Modification state"]
        ContentProvider["contentProvider<br/>Data source"]
        EditorViewModel["editorViewModel<br/>Editor state"]
    end
    
    TabElement --> WelcomeTab
    TabElement --> CodeTab
    TabElement --> SmaliTab
    TabElement --> ImageTab
    
    TabElement --> TabId
    TabElement --> TabName
    TabElement --> TabIcon
    TabElement --> HasChanges
    TabElement --> ContentProvider
    TabElement --> EditorViewModel
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/TabElement.kt:11-24]()

### Tab Properties

| Property | Type | Description |
|----------|------|-------------|
| `tabId` | `String` | Unique identifier for the tab |
| `tabName()` | `@Composable String` | Display name shown in tab header |
| `tabIcon` | `ImageVector` | Icon displayed in tab header |
| `hasUnsavedChanges` | `MutableState<Boolean>` | Tracks modification state |
| `contentProvider` | `ContentProvider` | Provides file content and operations |
| `editorViewModel` | `EditorViewModel?` | Editor state (null for non-editable tabs) |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/TabElement.kt:11-24]()

## Tab Type Implementations

### WelcomeTab

The default tab shown when no files are open. It does not support editing and serves as a landing page.

- **ID**: `"welcome"`
- **Icon**: `Icons.Default.EmojiPeople`
- **Editor Support**: None (throws exception if editor assigned)
- **Content Provider**: `NopContentProvider`

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/WelcomeTab.kt:16-28]()

### CodeTab

General-purpose tab for text-based files including XML, JSON, and other code files.

- **Properties**: Configurable name, icon, and content provider
- **Editor Support**: Full editor functionality via `EditorViewModel`
- **Content Provider**: `FileNode` implementation

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/CodeTab.kt:10-22]()

### SmaliTab

Specialized tab for Smali bytecode files with dual-view capabilities (Smali assembly and decompiled Java).

```mermaid
graph LR
    subgraph "SmaliTab Dual Content"
        SmaliView["Smali Assembly<br/>Original bytecode"]
        JavaView["Decompiled Java<br/>Via JADX/CFR/Vineflower"]
    end
    
    subgraph "Editor ViewModels"
        SmaliEditor["smaliEditorViewModel<br/>Assembly editor"]
        JavaEditor["decompiledEditorViewModel<br/>Decompiled view"]
    end
    
    subgraph "Content Providers"
        DualProvider["DualContentProvider<br/>Switches based on nav"]
        DecompilerProvider["DecompilerContentProvider<br/>Handles decompilation"]
    end
    
    SmaliView --> SmaliEditor
    JavaView --> JavaEditor
    
    SmaliEditor --> DualProvider
    JavaEditor --> DualProvider
    DualProvider --> DecompilerProvider
```

- **Dual ViewModels**: Separate `EditorViewModel` instances for Smali and decompiled views
- **Navigation Switching**: Content switches based on `selectedNavItem` ("Editor" vs "Decompiler")
- **Decompiler Integration**: Supports JADX, CFR, and Vineflower decompilers

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/SmaliTab.kt:20-58]()

### ImageTab

Tab for displaying image resources from APK files.

- **Content**: Image display only, no editing
- **Icon**: `Icons.Filled.Image`
- **Editor Support**: None (throws exception if editor assigned)
- **Content Provider**: `ZipEntryImageNode`

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/ImageTab.kt:12-27]()

## TabManager Operations

The `TabManager` class handles all tab lifecycle operations and maintains the current selection state.

### Core Operations

```mermaid
graph TD
    subgraph "Tab Collection Management"
        AddTab["addTab(tab)<br/>Add new tab and select"]
        AddOrSelectTab["addOrSelectTab(tab)<br/>Select existing or add new"]
        CloseTab["closeTab(tab)<br/>Remove tab and update selection"]
        SelectTab["selectTab(index)<br/>Change active tab"]
    end
    
    subgraph "State Management"
        TabsList["_tabs: MutableStateList<br/>Observable tab collection"]
        SelectedIndex["selectedTabIndex: Int<br/>Currently active tab"]
        CurrentTab["currentTab: TabElement<br/>Active tab or WelcomeTab"]
    end
    
    AddTab --> TabsList
    AddOrSelectTab --> TabsList
    CloseTab --> TabsList
    SelectTab --> SelectedIndex
    
    TabsList --> CurrentTab
    SelectedIndex --> CurrentTab
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabManager.kt:13-50]()

### Tab Selection Logic

| Operation | Behavior |
|-----------|----------|
| `addTab(tab)` | Adds tab to end and selects it |
| `addOrSelectTab(tab)` | Selects existing tab by `tabId` or adds new one |
| `closeTab(tab)` | Removes tab and adjusts selection to last valid index |
| `selectTab(index)` | Changes active tab if index is valid |

The `currentTab` property returns the selected tab or defaults to `WelcomeTab()` if no tabs exist.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabManager.kt:21-49]()

## Content Rendering System

The `TabContentRenderer` function routes tab content to appropriate UI components based on tab type.

```mermaid
graph LR
    subgraph "Content Rendering Flow"
        TabContentRenderer["TabContentRenderer<br/>(tab: TabElement)"]
        WelcomeView["WelcomeView()<br/>Landing page"]
        EditorView["EditorView(tab)<br/>Code editing interface"]
        ImageView["ImageView(tab)<br/>Image display"]
    end
    
    subgraph "Tab Type Routing"
        WelcomeTabType["WelcomeTab"]
        CodeTabType["CodeTab"]
        SmaliTabType["SmaliTab"]
        ImageTabType["ImageTab"]
    end
    
    WelcomeTabType --> TabContentRenderer
    CodeTabType --> TabContentRenderer
    SmaliTabType --> TabContentRenderer
    ImageTabType --> TabContentRenderer
    
    TabContentRenderer --> WelcomeView
    TabContentRenderer --> EditorView
    TabContentRenderer --> ImageView
```

### Rendering Logic

```kotlin
when (tab) {
    is WelcomeTab -> WelcomeView()
    is CodeTab -> EditorView(tab)
    is SmaliTab -> EditorView(tab)
    is ImageTab -> ImageView(tab)
    else -> throw IllegalArgumentException("Unsupported tab type")
}
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt:20-28]()

## Integration with Main UI

The tab system integrates with the main application through the right panel navigation system.

```mermaid
graph TD
    subgraph "Navigation Integration"
        SelectedNavItem["selectedNavItem<br/>Global navigation state"]
        RightPanelContent["RightPanelContent()"]
        TabView["TabView()<br/>Tab interface container"]
    end
    
    subgraph "Navigation States"
        EditorNav["Editor<br/>Show tab system"]
        DecompilerNav["Decompiler<br/>Show tab system"]
        ResourcesNav["Resources<br/>Resource browser"]
        PackagingNav["Packaging<br/>APK operations"]
        SettingsNav["Settings<br/>Configuration"]
    end
    
    EditorNav --> SelectedNavItem
    DecompilerNav --> SelectedNavItem
    ResourcesNav --> SelectedNavItem
    PackagingNav --> SelectedNavItem
    SettingsNav --> SelectedNavItem
    
    SelectedNavItem --> RightPanelContent
    RightPanelContent --> TabView
```

When `selectedNavItem` is "Editor" or "Decompiler", the `TabView` component is displayed, which contains the tab management interface and renders the current tab's content.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt:21-31]()

The tab system also influences SmaliTab behavior, where the dual content provider switches between Smali assembly and decompiled Java views based on whether the user has selected "Editor" or "Decompiler" navigation.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/SmaliTab.kt:28-30](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tabs/SmaliTab.kt:49-57]()

---

# Page: Resource Browser

# Resource Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt)

</details>



The Resource Browser provides a specialized interface for inspecting and browsing Android application resources within APK files. It displays resource entries like strings, layouts, drawables, and other assets in a searchable, filterable view that shows resource IDs, names, and types. This system is distinct from the general file tree navigation covered in [File Tree and Navigation](#2.2) and focuses specifically on parsed APK resource data rather than raw file contents.

For APK processing and resource extraction mechanisms, see [Resource Management](#4.3). For general file browsing capabilities, see [File Tree and Navigation](#2.2).

## System Architecture

The Resource Browser operates as a specialized view layer that interfaces with the APK processing engine to present parsed resource data in a user-friendly format.

**Resource Browser System Architecture**
```mermaid
graph TB
    subgraph "UI Layer"
        RV["ResourcesView"] 
        SB["SearchBar"]
        FC["FilterChips"]
        ARC["ApkResourceCards"]
    end
    
    subgraph "Navigation Integration"
        LP["LeftPanel"]
        NR["selectedNavItem"]
    end
    
    subgraph "Data Processing"
        AN["ApkNode"]
        RT["ResTable"]
        RS["ResResSpec"]
    end
    
    subgraph "Tree System"
        UTR["uiTreeRoot"]
        TF["childrenFlow"]
    end
    
    RV --> SB
    RV --> FC
    RV --> ARC
    ARC --> UTR
    UTR --> TF
    TF --> AN
    AN --> RT
    RT --> RS
    LP --> NR
    LP -.->|"resources.arsc selected"| NR
    
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:48-116](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:119-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:15-53]()

## User Interface Components

The Resource Browser interface consists of several key components that work together to provide resource browsing capabilities.

**ResourcesView Component Hierarchy**
```mermaid
graph TB
    subgraph "ResourcesView Scaffold"
        TB["TopSearchBar"]
        SBI["SearchBarDefaults.InputField"]
        IC["Icons and Controls"]
    end
    
    subgraph "Search Controls"
        REG["RegularExpression Toggle"]
        CASE["MatchCase Toggle"] 
        CLR["Clear Button"]
    end
    
    subgraph "Filter System"
        FR["FlowRow Filter Container"]
        ALL["'all' FilterChip"]
        TYPE["Type-specific FilterChips"]
    end
    
    subgraph "Content Display"
        LVG["LazyVerticalGrid"]
        CC["CollapseCard per APK"]
        LC["LazyColumn for resources"]
        LI["ListItem per resource"]
    end
    
    TB --> SBI
    SBI --> IC
    IC --> REG
    IC --> CASE
    IC --> CLR
    
    FR --> ALL
    FR --> TYPE
    
    LVG --> CC
    CC --> LC
    LC --> LI
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:55-115](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:157-197]()

### Search and Filter Interface

The `ResourcesView` composable implements a comprehensive search and filtering system:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `SearchBarDefaults.InputField` | Text input with search options | Lines 57-93 in ResourcesView.kt |
| `RegularExpression` toggle | Enable regex pattern matching | Lines 75-78 |
| `MatchCase` toggle | Case-sensitive search | Lines 79-83 |
| `FilterChip` array | Resource type filtering | Lines 165-186 |

The search functionality supports both plain text and regex patterns, with case sensitivity options. The `createSearchMatcher` function processes search terms and options to create a matching predicate.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:48-93](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:153-155]()

### Resource Type Filtering

The system provides predefined filters for common Android resource types:

```kotlin
val resourceTypesIcons = mapOf(
    "string" to Icons.Outlined.TextFields,
    "plurals" to Icons.Outlined.FormatListNumbered,
    "layout" to Icons.Outlined.ViewAgenda,
    "id" to Icons.Outlined.Badge,
    "raw" to Icons.AutoMirrored.Outlined.InsertDriveFile,
    // ... additional types
)
```

Each resource type has an associated Material icon for visual identification. The filtering system allows users to view all resources or filter by specific types like strings, layouts, or drawables.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:118-141]()

## Resource Data Model

The Resource Browser accesses APK resource data through the `ApkNode` class, which wraps Android resource processing functionality.

**ApkNode Resource Processing Flow**
```mermaid
graph LR
    subgraph "ApkNode"
        AF["zipFile: File"]
        RT["resTable: ResTable"]
        LP["loadMainPackage()"]
    end
    
    subgraph "Resource Access Methods"
        GRS["getResourceSpecs()"]
        GRB["getResourceById()"]
        GPN["getAndroidPackageName()"]
    end
    
    subgraph "Resource Data"
        RRS["ResResSpec[]"]
        RID["ResID"]
        PKG["Package Name"]
    end
    
    AF --> RT
    RT --> LP
    LP --> GRS
    LP --> GRB  
    LP --> GPN
    GRS --> RRS
    GRB --> RID
    GPN --> PKG
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:21-52]()

### Resource Specification Structure

Each resource entry is represented by a `ResResSpec` object that contains:

- **Resource ID**: Composed of package ID, type ID, and entry number
- **Resource Name**: The string identifier used in code
- **Resource Type**: Category like "string", "layout", "drawable"

The resource ID is displayed in hexadecimal format as `"${resIdPkg} ${resIdTypeId} ${resIdEntryNumber}"`, providing the full 32-bit resource identifier used by the Android runtime.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:234-257]()

## Integration with Navigation System

The Resource Browser integrates with the main application navigation through a special case in the file tree selection logic.

When a user selects the `resources.arsc` file in the file tree, the system automatically switches to the Resources view instead of opening the file in an editor tab:

```kotlin
if(node.name.equals("resources.arsc", true)) {
    selectedNavItem = "Resources"
    return@TreeView
}
```

This provides a seamless transition from file browsing to resource browsing when users interact with APK resource files.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:119-122]()

## Resource Display and Interaction

The Resource Browser presents resources in a hierarchical layout where each APK file appears as a collapsible card containing its resource entries.

### Resource List Display

Each resource entry is displayed as a `ListItem` with:

- **Leading Icon**: Type-specific Material icon
- **Headline**: Resource name (selectable text)
- **Overline**: Hexadecimal resource ID breakdown
- **Trailing**: Resource type name

The display supports text selection for easy copying of resource names and IDs, which is essential for reverse engineering workflows.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:239-271]()

### Performance Optimizations

The interface uses `LazyColumn` and `LazyVerticalGrid` for efficient rendering of large resource lists, with scrollbars for navigation. The grid layout adapts to screen size using `GridCells.Adaptive` with a minimum card width defined by `CollapseCardMaxWidth`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:197-287]()

---

# Page: Code Editor System

# Code Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt)

</details>



The Code Editor System is the core editing interface of Dalvikus, providing comprehensive text editing capabilities optimized for Android reverse engineering workflows. This system handles multi-format code editing with specialized support for Smali assembly, Java decompilation, XML resources, and other file types commonly found in APK analysis.

For information about syntax highlighting implementation details, see [Syntax Highlighting](#3.2). For code assistance features, see [Code Assistance and Suggestions](#3.3). For integration with file loading and tab management, see [Tab Management System](#2.3).

## Architecture Overview

The Code Editor System follows a Model-View-ViewModel pattern with two primary components: `EditorView` for UI rendering and `EditorViewModel` for business logic and state management.

```mermaid
graph TB
    subgraph "Editor UI Layer"
        EditorView["EditorView"]
        EditorSearchOverlay["EditorSearchOverlay"]  
        LineNumberColumn["LineNumberColumn"]
        BasicTextField["BasicTextField"]
        FloatingActionButton["FloatingActionButton"]
    end
    
    subgraph "Editor Business Logic"
        EditorViewModel["EditorViewModel"]
        LayoutSnapshot["LayoutSnapshot"]
        SearchOptions["SearchOptions"]
    end
    
    subgraph "Content Processing"
        ContentProvider["TabElement.contentProvider"]
        HighlightCode["highlightCode()"]
        AssistPopupState["AssistPopupState"]
    end
    
    subgraph "Context Popups"
        AssistPopup["AssistPopup"]
        ErrorPopup["ErrorPopup"] 
        LookupPopup["LookupPopup"]
        HexPopup["HexPopup"]
    end
    
    subgraph "External Integration"
        TabElement["TabElement"]
        SnackbarManager["SnackbarManager"]
        ScrollState["ScrollState"]
    end
    
    EditorView --> EditorViewModel
    EditorView --> EditorSearchOverlay
    EditorView --> LineNumberColumn
    EditorView --> BasicTextField
    EditorView --> FloatingActionButton
    
    EditorViewModel --> ContentProvider
    EditorViewModel --> HighlightCode
    EditorViewModel --> AssistPopupState
    EditorViewModel --> LayoutSnapshot
    EditorViewModel --> SearchOptions
    
    EditorView --> AssistPopup
    EditorView --> ErrorPopup
    EditorView --> LookupPopup  
    EditorView --> HexPopup
    
    EditorViewModel --> TabElement
    EditorView --> SnackbarManager
    EditorView --> ScrollState
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:1-377](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:1-395]()

## Core Components

### EditorView Component

The `EditorView` is the main UI composable that renders the code editor interface. It coordinates multiple sub-components to create a fully-featured editing experience.

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `BasicTextField` | Core text input | Transparent text rendering, keyboard handling, focus management |
| `LineNumberColumn` | Line numbering | Synchronized scrolling, line count display |
| Scrollbars | Navigation | Vertical and horizontal scrolling with visual indicators |
| `FloatingActionButton` | Save action | Conditional display based on unsaved changes |
| Context Popups | Information display | Error messages, class lookups, hex conversion |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:64-345]()

### EditorViewModel State Management

The `EditorViewModel` manages all editor state and business logic, including content loading, modification tracking, and user interactions.

```mermaid
graph LR
    subgraph "Content State"
        isLoaded["isLoaded: Boolean"]
        internalContent["internalContent: TextFieldValue"]
        highlightedText["highlightedText: AnnotatedString"]
        openable["openable: Boolean"]
    end
    
    subgraph "Editing State" 
        editable["editable: Boolean"]
        isSaving["isSaving: Boolean"]
        hasUnsavedChanges["hasUnsavedChanges()"]
    end
    
    subgraph "UI State"
        assistPopupState["assistPopupState: AssistPopupState"]
        isSearchActive["isSearchActive: Boolean"]
        searchOptions["searchOptions: SearchOptions"]
    end
    
    subgraph "Configuration"
        fontSize["fontSize: TextUnit"]
        highlightColors["highlightColors: CodeHighlightColors"]
    end
    
    isLoaded --> internalContent
    internalContent --> highlightedText
    editable --> hasUnsavedChanges
    hasUnsavedChanges --> isSaving
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:35-65]()

## Content Processing Pipeline

The editor processes file content through a multi-stage pipeline that handles loading, highlighting, and modification tracking.

### Loading and Initialization

The content loading process ensures files are appropriately sized and formatted for editing:

```mermaid
flowchart TD
    TabElement["TabElement"] --> ContentProvider["contentProvider"]
    ContentProvider --> SizeCheck{"Size < maxFileBytes?"}
    SizeCheck -->|No| NotOpenable["openable = false"]
    SizeCheck -->|Yes| LoadContent["loadContent()"]
    LoadContent --> DecodeContent["decodeToString()"]
    DecodeContent --> InitializeTextField["internalContent = TextFieldValue()"]
    InitializeTextField --> TriggerHighlight["refreshHighlight()"]
    TriggerHighlight --> SetLoaded["isLoaded = true"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:108-127]()

### Content Change Handling

The editor implements sophisticated change tracking with automatic formatting assistance:

| Feature | Implementation | Trigger |
|---------|---------------|---------|
| Auto-indentation | Preserves leading whitespace on newlines | `\n` insertion |
| Bracket matching | Auto-closes brackets and quotes | `{`, `(`, `"` insertion |
| Smali completion | Adds semicolon after class references | `L` insertion |
| Highlight update | Mimics old highlighting temporarily | Any text change |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:135-220]()

## User Interaction Features

### Search and Navigation

The editor provides comprehensive search functionality with configurable options:

```mermaid
graph TB
    SearchTrigger["Ctrl+F / Cmd+F"] --> ActivateSearch["isSearchActive = true"]
    ActivateSearch --> EditorSearchOverlay["EditorSearchOverlay"]
    EditorSearchOverlay --> SearchOptions["SearchOptions"]
    SearchOptions --> CreateMatcher["createSearchMatcher()"]
    CreateMatcher --> FindMatches["Find all matches"]
    FindMatches --> SelectMatch["Select match"]
    SelectMatch --> ScrollToMatch["Animate scroll to match"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:327-341](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:347-394]()

### Keyboard Shortcuts and Input Handling

The editor handles various keyboard shortcuts and input events:

| Shortcut | Action | Context |
|----------|--------|---------|
| `Ctrl/Cmd + S` | Save file | When editable |
| `Ctrl/Cmd + F` | Activate search | Always |
| `Ctrl/Cmd + Space` | Show assist popup | When editable |
| `Arrow Keys` | Navigate assist suggestions | When popup active |
| `Enter` | Accept suggestion | When popup active |
| `Escape` | Dismiss popup | When popup active |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:66-106](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:243-255]()

### Context-Sensitive Popups

The editor displays contextual information based on cursor position and text annotations:

```mermaid
graph TD
    CursorPosition["Cursor Position"] --> CheckAnnotations["Check text annotations"]
    CheckAnnotations --> ErrorAnnotation{"Error annotation?"}
    CheckAnnotations --> ClassAnnotation{"Class annotation?"}  
    CheckAnnotations --> HexAnnotation{"Hex annotation?"}
    
    ErrorAnnotation -->|Yes| ErrorPopup["ErrorPopup"]
    ClassAnnotation -->|Yes| LookupPopup["LookupPopup"] 
    HexAnnotation -->|Yes| HexPopup["HexPopup"]
    
    SmaliTab["SmaliTab context"] --> AssistPopup["AssistPopup"]
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:271-306]()

## Performance Optimizations

### Viewport-Based Rendering

The editor implements viewport clipping to handle large files efficiently:

The `drawBehind` modifier calculates visible lines based on scroll position and only renders text within the viewport plus a small buffer. This prevents performance degradation with large files.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:197-226]()

### Incremental Highlighting

The highlighting system uses incremental updates to maintain responsiveness:

The `mimicOldHighlight` function preserves existing highlighting spans and only updates the changed portions, providing immediate visual feedback while full highlighting occurs in the background.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:222-253]()

## Integration Points

### Tab System Integration

The editor integrates tightly with the tab management system through `TabElement`:

| Integration Point | Purpose |
|------------------|---------|
| `contentProvider` | File content access and modification |
| `hasUnsavedChanges` | Change tracking for UI indicators |
| `editorViewModel` | Persistent editor state across tab switches |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:67-71](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:35]()

### Settings Integration

The editor respects user configuration through `dalvikusSettings`:

- `font_size`: Controls editor text size
- `max_file_size`: Limits openable file size in KB

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:44-61]()

---

# Page: Editor Core

# Editor Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt)

</details>



The Editor Core system provides the fundamental text editing capabilities within Dalvikus, managing file content loading, text manipulation, save operations, and integration with syntax highlighting and code assistance features. This system serves as the foundation for all code editing functionality in the application.

For syntax highlighting implementation details, see [Syntax Highlighting](#3.2). For code assistance and suggestion features, see [Code Assistance and Suggestions](#3.3). For context popup functionality, see [Context Popups and Navigation](#3.4).

## Architecture Overview

The Editor Core follows an MVVM (Model-View-ViewModel) pattern with the `EditorView` composable serving as the view layer and `EditorViewModel` managing all editor state and business logic.

```mermaid
graph TB
    subgraph "View Layer"
        EditorView["EditorView()"]
        EditorCannotOpen["EditorCannotOpen()"]
        BasicTextField["BasicTextField"]
        FloatingActionButton["Save FAB"]
    end
    
    subgraph "ViewModel Layer"
        EditorViewModel["EditorViewModel"]
        InternalContent["internalContent: TextFieldValue"]
        HighlightedText["highlightedText: AnnotatedString"]
        LoadingState["isLoaded: Boolean"]
        SavingState["isSaving: Boolean"]
    end
    
    subgraph "Data Layer"
        TabElement["TabElement"]
        ContentProvider["contentProvider"]
        ContentFlow["contentFlow: ByteArray"]
    end
    
    subgraph "External Systems"
        HighlightSystem["Syntax Highlighting"]
        AssistSystem["Code Assistance"]
        SearchSystem["Search Overlay"]
    end
    
    %% View connections
    EditorView --> EditorViewModel
    EditorView --> BasicTextField
    EditorView --> FloatingActionButton
    EditorViewModel --> TabElement
    
    %% ViewModel state
    EditorViewModel --> InternalContent
    EditorViewModel --> HighlightedText
    EditorViewModel --> LoadingState
    EditorViewModel --> SavingState
    
    %% Data layer
    TabElement --> ContentProvider
    ContentProvider --> ContentFlow
    
    %% External integrations
    EditorViewModel --> HighlightSystem
    EditorView --> AssistSystem
    EditorView --> SearchSystem
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:64-77](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:35-62]()

## Content Loading and Management

The editor loads content asynchronously through the `TabElement`'s `contentProvider`, which abstracts file access and determines editability based on file type and size constraints.

### Loading Process

The content loading process follows this sequence:

```mermaid
sequenceDiagram
    participant EV as "EditorView"
    participant VM as "EditorViewModel"
    participant TP as "TabElement"
    participant CP as "ContentProvider"
    
    EV->>VM: LaunchedEffect(tabElement)
    VM->>VM: Check isLoaded
    alt not loaded
        VM->>VM: loadCode()
        VM->>TP: contentProvider.loadContent()
        TP->>CP: loadContent()
        CP-->>TP: contentFlow updated
        VM->>VM: internalContent.copy(text)
        VM->>VM: isLoaded = true
        VM->>VM: refreshHighlight()
    end
```

The `loadCode()` method handles content initialization and size validation:

| Property | Purpose | Source |
|----------|---------|--------|
| `openable` | Determines if file can be edited based on size and type | [EditorViewModel.kt:57-59]() |
| `isLoaded` | Tracks whether content has been successfully loaded | [EditorViewModel.kt:36-37]() |
| `internalContent` | Holds the current text state including selection | [EditorViewModel.kt:47-48]() |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:108-127](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:85-89]()

## Text Editing Features

The editor provides sophisticated text editing capabilities with real-time highlighting and auto-completion features.

### Content Change Handling

Text changes are processed through the `changeContent()` method which implements several editor enhancements:

```mermaid
graph LR
    subgraph "Text Change Processing"
        UserInput["User Input"]
        ChangeContent["changeContent()"]
        EditorAdditions["Editor Additions"]
        HighlightMimic["mimicOldHighlight()"]
        StateUpdate["Update internalContent"]
    end
    
    subgraph "Editor Enhancements"
        AutoIndent["Auto Indentation"]
        BracketMatch["Bracket Matching"]
        QuoteMatch["Quote Matching"]
        SmaliSemicolon["Smali L; Completion"]
    end
    
    UserInput --> ChangeContent
    ChangeContent --> EditorAdditions
    EditorAdditions --> AutoIndent
    EditorAdditions --> BracketMatch
    EditorAdditions --> QuoteMatch
    EditorAdditions --> SmaliSemicolon
    ChangeContent --> HighlightMimic
    ChangeContent --> StateUpdate
```

The editor automatically handles several common editing patterns:

| Input | Behavior | Implementation |
|-------|----------|----------------|
| `\n` | Auto-indent based on previous line | [EditorViewModel.kt:173-181]() |
| `{` | Insert matching `}` | [EditorViewModel.kt:183-186]() |
| `(` | Insert matching `)` | [EditorViewModel.kt:188-191]() |
| `L` | Insert Smali class terminator `;` | [EditorViewModel.kt:193-196]() |
| `"` | Insert matching quote | [EditorViewModel.kt:198-201]() |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:135-220]()

### Highlight Management

The editor maintains synchronized highlighting through a dual-text approach where the visible text displays syntax highlighting while the input field remains transparent:

```mermaid
graph TB
    subgraph "Highlighting Architecture"
        BasicTextField["BasicTextField\n(transparent text)"]
        DrawBehind["drawBehind modifier"]
        HighlightedText["highlightedText\n(AnnotatedString)"]
        MimicHighlight["mimicOldHighlight()"]
    end
    
    subgraph "Update Triggers"
        ContentChange["Content Change"]
        ThemeChange["Theme Change"]
        DelayedRefresh["200ms Delay"]
    end
    
    BasicTextField --> DrawBehind
    DrawBehind --> HighlightedText
    ContentChange --> MimicHighlight
    MimicHighlight --> HighlightedText
    DelayedRefresh --> HighlightedText
    ThemeChange --> HighlightedText
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:196-227](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:225-253]()

## Save System

The save system provides asynchronous file persistence with error handling and user feedback through visual indicators and snackbar notifications.

### Save Operation Flow

```mermaid
stateDiagram-v2
    [*] --> UnsavedChanges
    UnsavedChanges --> SavingInProgress : saveCode()
    SavingInProgress --> SaveSuccess : updateContent() success
    SavingInProgress --> SaveError : AssemblyException
    SavingInProgress --> SaveError : Generic Exception
    SaveSuccess --> NoChanges
    SaveError --> UnsavedChanges
    NoChanges --> UnsavedChanges : content modified
    
    state SavingInProgress {
        [*] --> ShowSpinner
        ShowSpinner --> DisableFAB
    }
```

The save system integrates with the UI through multiple mechanisms:

| Component | Behavior | Implementation |
|-----------|----------|----------------|
| Floating Action Button | Shows when `hasUnsavedChanges()` returns true | [EditorView.kt:145-152]() |
| Circular Progress Indicator | Displays during `isSaving` state | [EditorView.kt:138-143]() |
| Keyboard Shortcut | Ctrl+S triggers save operation | [EditorView.kt:246-251]() |
| Snackbar Notifications | Shows assembly errors or generic exceptions | [EditorViewModel.kt:262-267]() |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:255-272](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:133-154]()

## Integration Points

The Editor Core integrates with several other subsystems to provide a complete editing experience.

### External System Dependencies

```mermaid
graph LR
    subgraph "Editor Core"
        EditorViewModel["EditorViewModel"]
        EditorView["EditorView"]
    end
    
    subgraph "Assistance Systems"
        AssistPopup["AssistPopup"]
        ErrorPopup["ErrorPopup"] 
        LookupPopup["LookupPopup"]
        HexPopup["HexPopup"]
    end
    
    subgraph "UI Systems"
        SearchOverlay["EditorSearchOverlay"]
        TabManagement["Tab Management"]
        SnackbarManager["SnackbarManager"]
    end
    
    subgraph "Settings Systems"
        DalvikusSettings["dalvikusSettings"]
        ThemeSystem["Theme System"]
        KeyboardShortcuts["Keyboard Shortcuts"]
    end
    
    EditorView --> AssistPopup
    EditorView --> ErrorPopup
    EditorView --> LookupPopup
    EditorView --> HexPopup
    EditorView --> SearchOverlay
    EditorViewModel --> TabManagement
    EditorViewModel --> SnackbarManager
    EditorViewModel --> DalvikusSettings
    EditorView --> ThemeSystem
    EditorView --> KeyboardShortcuts
```

### Configuration Integration

The editor respects user preferences through the settings system:

| Setting | Usage | Access Pattern |
|---------|-------|----------------|
| `font_size` | Text rendering size | [EditorViewModel.kt:44-45]() |
| `max_file_size` | File size limit in KB | [EditorViewModel.kt:61]() |
| Highlight colors | Syntax highlighting theme | [EditorView.kt:72]() |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorView.kt:271-306](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorViewModel.kt:20]()

---

# Page: Syntax Highlighting

# Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/JSONLexerHighlight.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/JSONLexerHighlight.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/XmlLexerHighlight.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/XmlLexerHighlight.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/highlight/Highlight.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/highlight/Highlight.kt)
- [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JSONLexerHighlight.jvm.kt](composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JSONLexerHighlight.jvm.kt)
- [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaHighlightParserVisitor.kt](composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaHighlightParserVisitor.kt)
- [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt](composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt)
- [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/XmlLexerHighlight.jvm.kt](composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/XmlLexerHighlight.jvm.kt)

</details>



## Purpose and Scope

The Syntax Highlighting system provides multi-language code colorization and semantic analysis for the Dalvikus code editor. This system transforms raw text into visually structured, color-coded representations that enhance code readability and understanding across different programming languages and data formats.

The syntax highlighting integrates with the broader Code Editor System (see [3.1](#3.1)) and applies visual styling through the Theme System (see [6.2](#6.2)). For code assistance features like autocomplete and suggestions, see [3.3](#3.3).

## Architecture Overview

The syntax highlighting system follows a modular architecture where language-specific highlighters implement parsing and styling logic independently, unified through a common interface.

```mermaid
graph TB
    subgraph "Entry Point"
        highlightCode["highlightCode()"]
    end
    
    subgraph "Language Dispatching"
        codeType["codeType parameter"]
        languageRouter["Language Router Logic"]
    end
    
    subgraph "Language Highlighters"
        smaliHighlighter["highlightSmaliCode()"]
        javaHighlighter["highlightJavaCode()"]
        xmlHighlighter["highlightXmlCode()"]
        jsonHighlighter["highlightJsonCode()"]
    end
    
    subgraph "Parser Infrastructure"
        smaliFlexLexer["smaliFlexLexer"]
        JavaLexer["JavaLexer"]
        XMLLexer["XMLLexer"] 
        JSONLexer["JSONLexer"]
    end
    
    subgraph "Semantic Analysis"
        JavaHighlightParserVisitor["JavaHighlightParserVisitor"]
        ErrorHandlingSmaliParser["ErrorHandlingSmaliParser"]
    end
    
    subgraph "Output Generation"
        AnnotatedString["AnnotatedString with SpanStyle"]
        CodeHighlightColors["CodeHighlightColors theme"]
    end
    
    highlightCode --> languageRouter
    codeType --> languageRouter
    languageRouter --> smaliHighlighter
    languageRouter --> javaHighlighter
    languageRouter --> xmlHighlighter
    languageRouter --> jsonHighlighter
    
    smaliHighlighter --> smaliFlexLexer
    javaHighlighter --> JavaLexer
    xmlHighlighter --> XMLLexer
    jsonHighlighter --> JSONLexer
    
    javaHighlighter --> JavaHighlightParserVisitor
    smaliHighlighter --> ErrorHandlingSmaliParser
    
    smaliHighlighter --> AnnotatedString
    javaHighlighter --> AnnotatedString
    xmlHighlighter --> AnnotatedString
    jsonHighlighter --> AnnotatedString
    
    CodeHighlightColors --> AnnotatedString
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/highlight/Highlight.kt:10-18]()

## Language Support Matrix

The system provides comprehensive support for multiple programming languages and data formats commonly encountered in Android reverse engineering:

| Language | Lexer Type | Semantic Analysis | Special Features |
|----------|------------|------------------|------------------|
| Smali | `smaliFlexLexer` | Error detection via `ErrorHandlingSmaliParser` | Class descriptor annotation, hex literal detection |
| Java | `JavaLexer` (ANTLR4) | Full semantic analysis via `JavaHighlightParserVisitor` | Method/class/field classification |
| XML | `XMLLexer` (ANTLR4) | Token-based | CDATA, DTD, entity reference support |
| JSON | `JSONLexer` (ANTLR4) | Token-based | Standard JSON syntax support |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/highlight/Highlight.kt:12-17](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:17-68]()

## Smali Language Highlighting

The Smali highlighter provides the most sophisticated highlighting implementation, tailored specifically for Android bytecode analysis:

```mermaid
graph LR
    subgraph "Smali Processing Pipeline"
        smaliCode["Smali Source Code"]
        smaliFlexLexer["smaliFlexLexer"]
        CommonTokenStream["CommonTokenStream"]
        ErrorHandlingSmaliParser["ErrorHandlingSmaliParser"]
    end
    
    subgraph "Token Classification"
        instructionTokens["INSTRUCTION_* tokens"]
        directiveTokens["*_DIRECTIVE tokens"]
        literalTokens["*_LITERAL tokens"]
        classDescriptor["CLASS_DESCRIPTOR tokens"]
        registerTokens["REGISTER tokens"]
        accessSpec["ACCESS_SPEC tokens"]
    end
    
    subgraph "Special Annotations"
        classAnnotations["Class descriptor annotations"]
        hexAnnotations["Hex literal annotations"]
        errorAnnotations["Error annotations"]
    end
    
    subgraph "Style Application"
        getSmaliTokenStyle["getSmaliTokenStyle()"]
        SpanStyle["SpanStyle with colors"]
        AnnotatedString["Final AnnotatedString"]
    end
    
    smaliCode --> smaliFlexLexer
    smaliFlexLexer --> CommonTokenStream
    CommonTokenStream --> ErrorHandlingSmaliParser
    
    CommonTokenStream --> instructionTokens
    CommonTokenStream --> directiveTokens
    CommonTokenStream --> literalTokens
    CommonTokenStream --> classDescriptor
    CommonTokenStream --> registerTokens
    CommonTokenStream --> accessSpec
    
    classDescriptor --> classAnnotations
    literalTokens --> hexAnnotations
    ErrorHandlingSmaliParser --> errorAnnotations
    
    instructionTokens --> getSmaliTokenStyle
    directiveTokens --> getSmaliTokenStyle
    literalTokens --> getSmaliTokenStyle
    getSmaliTokenStyle --> SpanStyle
    SpanStyle --> AnnotatedString
```

The Smali highlighter applies different visual treatments based on token types:

- **Instructions** (`INSTRUCTION_*`): Medium weight, senary color for bytecode instructions
- **Directives** (`*_DIRECTIVE`): Semi-bold weight, primary color for assembly directives  
- **Literals** (`*_LITERAL`): Tertiary color for numeric and string literals
- **Registers** (`REGISTER`): Secondary color for Dalvik VM registers
- **Access Specifiers** (`ACCESS_SPEC`): Semi-bold weight, septenary color

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:76-109](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:17-68]()

## Java Semantic Highlighting

The Java highlighter implements advanced semantic analysis that goes beyond simple token-based coloring to provide context-aware highlighting:

```mermaid
graph TB
    subgraph "Java Analysis Pipeline"
        javaCode["Java Source Code"] 
        JavaLexer["JavaLexer"]
        JavaParser["JavaParser"]
        compilationUnit["compilationUnit() parse tree"]
    end
    
    subgraph "Semantic Visitor"
        JavaHighlightParserVisitor["JavaHighlightParserVisitor"]
        methodNames["methodNames: Set<Pair<Int,Int>>"]
        classNames["classNames: Set<Pair<Int,Int>>"] 
        fieldNames["fieldNames: Set<Pair<Int,Int>>"]
    end
    
    subgraph "Visitor Methods"
        visitMethodDeclaration["visitMethodDeclaration()"]
        visitClassDeclaration["visitClassDeclaration()"]
        visitFieldDeclaration["visitFieldDeclaration()"]
        visitMethodCall["visitMethodCall()"]
        visitCreator["visitCreator()"]
    end
    
    subgraph "Token Processing"
        tokenStream["Token Stream"]
        getSemanticStyle["getSemanticStyle()"]
        getJavaTokenStyle["getJavaTokenStyle()"]
        finalAnnotatedString["AnnotatedString result"]
    end
    
    javaCode --> JavaLexer
    JavaLexer --> JavaParser
    JavaParser --> compilationUnit
    compilationUnit --> JavaHighlightParserVisitor
    
    JavaHighlightParserVisitor --> visitMethodDeclaration
    JavaHighlightParserVisitor --> visitClassDeclaration  
    JavaHighlightParserVisitor --> visitFieldDeclaration
    JavaHighlightParserVisitor --> visitMethodCall
    JavaHighlightParserVisitor --> visitCreator
    
    visitMethodDeclaration --> methodNames
    visitClassDeclaration --> classNames
    visitFieldDeclaration --> fieldNames
    visitMethodCall --> methodNames
    visitCreator --> classNames
    
    JavaLexer --> tokenStream
    tokenStream --> getSemanticStyle
    methodNames --> getSemanticStyle
    classNames --> getSemanticStyle
    fieldNames --> getSemanticStyle
    
    getSemanticStyle --> finalAnnotatedString
    getJavaTokenStyle --> finalAnnotatedString
```

The semantic analysis identifies and categorizes different code elements:

- **Method Names**: Colored with senary theme color, includes declarations and invocations
- **Class Names**: Colored with septenary theme color, includes type references and instantiations  
- **Field Names**: Colored with tertiary theme color, includes field accesses and declarations

**Sources:** [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaHighlightParserVisitor.kt:8-144](), [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt:69-82]()

## Color Scheme Integration

The syntax highlighting system integrates with the application's theme system through the `CodeHighlightColors` interface, which provides a standardized color palette:

| Color Name | Usage | Examples |
|------------|--------|-----------|
| `primary` | Keywords, XML strings | Java keywords, XML attribute values |
| `secondary` | Literals, JSON booleans | Numbers, boolean literals, registers |
| `tertiary` | String literals, field names | Java strings, JSON numbers |
| `quaternary` | Type names, XML tag names | Class descriptors, XML elements |
| `quinary` | Variable names, XML declarations | Java identifiers, XML declarations |  
| `senary` | Instructions, method names | Smali instructions, Java methods |
| `septenary` | Access modifiers, class names | Visibility specifiers, type references |
| `onSurface` | Default text, operators | Punctuation, comments (alpha-modified) |

The system applies additional styling through `FontWeight` and `FontStyle` properties to create visual hierarchy and improve code readability.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:79-108](), [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt:84-179]()

## Special Annotation Features

The highlighting system provides interactive annotations for enhanced code understanding:

### Class Descriptor Annotations
Smali class descriptors (e.g., `Lcom/example/MyClass;`) receive special `class` annotations that strip the `L` prefix and `;` suffix, making them clickable for navigation purposes.

### Hex Conversion Annotations  
Decimal literals in Java code automatically receive `hex` annotations showing their hexadecimal representation, useful for Android development where hex values are common.

### Error Annotations
The Smali parser tracks syntax errors and applies error styling with underline decoration and error color from the theme.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:39-50](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/SmaliLexerHighlight.kt:52-61](), [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt:44-53]()

## Implementation Architecture

The syntax highlighting system uses a multi-platform architecture with common interfaces and platform-specific implementations:

```mermaid
graph LR
    subgraph "Common Main"
        highlightCode["highlightCode() dispatcher"]
        highlightJavaCode_expect["expect highlightJavaCode()"]
        highlightXmlCode_expect["expect highlightXmlCode()"]  
        highlightJsonCode_expect["expect highlightJsonCode()"]
        SmaliLexerHighlight["SmaliLexerHighlight.kt"]
    end
    
    subgraph "JVM Main"
        JavaLexerHighlight_jvm["JavaLexerHighlight.jvm.kt"]
        XmlLexerHighlight_jvm["XmlLexerHighlight.jvm.kt"]
        JSONLexerHighlight_jvm["JSONLexerHighlight.jvm.kt"]
        JavaHighlightParserVisitor["JavaHighlightParserVisitor.kt"]
    end
    
    subgraph "ANTLR Generated"
        JavaLexer_antlr["JavaLexer (ANTLR4)"]
        JavaParser_antlr["JavaParser (ANTLR4)"]  
        XMLLexer_antlr["XMLLexer (ANTLR4)"]
        JSONLexer_antlr["JSONLexer (ANTLR4)"]
    end
    
    subgraph "Smali Tools"
        smaliFlexLexer["smaliFlexLexer"]
        smaliParser["smaliParser"] 
        ErrorHandlingSmaliParser["ErrorHandlingSmaliParser"]
    end
    
    highlightCode --> highlightJavaCode_expect
    highlightCode --> highlightXmlCode_expect
    highlightCode --> highlightJsonCode_expect
    highlightCode --> SmaliLexerHighlight
    
    highlightJavaCode_expect --> JavaLexerHighlight_jvm
    highlightXmlCode_expect --> XmlLexerHighlight_jvm
    highlightJsonCode_expect --> JSONLexerHighlight_jvm
    
    JavaLexerHighlight_jvm --> JavaLexer_antlr
    JavaLexerHighlight_jvm --> JavaParser_antlr
    JavaLexerHighlight_jvm --> JavaHighlightParserVisitor
    XmlLexerHighlight_jvm --> XMLLexer_antlr
    JSONLexerHighlight_jvm --> JSONLexer_antlr
    
    SmaliLexerHighlight --> smaliFlexLexer
    SmaliLexerHighlight --> smaliParser
    SmaliLexerHighlight --> ErrorHandlingSmaliParser
```

This architecture allows the system to leverage different parsing technologies optimally for each language while maintaining a consistent interface for the editor system.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/highlight/Highlight.kt:1-19](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.kt:1-6](), [composeApp/src/jvmMain/kotlin/me/lkl/dalvikus/lexer/JavaLexerHighlight.jvm.kt:1-179]()

---

# Page: Code Assistance and Suggestions

# Code Assistance and Suggestions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorSearchOverlay.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/EditorSearchOverlay.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/HazeDefaults.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/HazeDefaults.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/SearchOptions.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/SearchOptions.kt)

</details>



This document covers Dalvikus's intelligent code assistance and autocomplete system, which provides context-aware suggestions specifically designed for Smali assembly language editing. The system analyzes the current editing context to offer relevant directives, opcodes, access modifiers, and register names to assist developers working with Android bytecode.

For information about the core editor functionality and text editing features, see [Editor Core](#3.1). For details about syntax highlighting that works alongside these suggestions, see [Syntax Highlighting](#3.2).

## Architecture Overview

The code assistance system consists of two main components: the suggestion generation engine and the popup user interface that displays suggestions to users.

**Core Suggestion System Architecture**

```mermaid
graph TD
    subgraph "User Input Layer"
        Cursor["Cursor Position"]
        TextContent["Editor Text Content"] 
        UserInput["Keyboard Input"]
    end
    
    subgraph "Analysis Engine"
        CodeSuggester["CodeSuggester"]
        SmaliLexer["smaliFlexLexer"]
        TokenStream["CommonTokenStream"]
        ContextAnalyzer["Context Analysis"]
    end
    
    subgraph "Suggestion Categories"
        Directives["Directive Suggestions<br/>outsideMethodDirectives<br/>insideMethodDirectives"]
        Opcodes["Opcode Suggestions<br/>dalvikOpcodes"]
        AccessMods["Access Modifiers<br/>accessList"]
        Registers["Register Suggestions<br/>v0-vN, p0-pN"]
        Reuse["Token Reuse<br/>SIMPLE_NAME, CLASS_DESCRIPTOR"]
    end
    
    subgraph "UI Presentation"
        AssistPopup["AssistPopup"]
        AssistPopupState["AssistPopupState"]
        SuggestionList["LazyColumn Suggestion List"]
    end
    
    Cursor --> CodeSuggester
    TextContent --> SmaliLexer
    SmaliLexer --> TokenStream
    TokenStream --> CodeSuggester
    CodeSuggester --> ContextAnalyzer
    
    ContextAnalyzer --> Directives
    ContextAnalyzer --> Opcodes
    ContextAnalyzer --> AccessMods
    ContextAnalyzer --> Registers
    ContextAnalyzer --> Reuse
    
    Directives --> AssistPopup
    Opcodes --> AssistPopup
    AccessMods --> AssistPopup
    Registers --> AssistPopup
    Reuse --> AssistPopup
    
    AssistPopup --> AssistPopupState
    AssistPopup --> SuggestionList
    UserInput --> AssistPopupState
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:335-544](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:51-202]()

## Suggestion Generation System

The `CodeSuggester` class serves as the core suggestion engine, analyzing the current cursor position and surrounding code context to generate appropriate suggestions.

**Token Analysis and Context Detection**

```mermaid
graph TD
    subgraph "Input Processing"
        CursorPos["cursorIndex"]
        FullText["currentText + '\\n'"]
        ApiLevel["dalvikusSettings['api_level']"]
    end
    
    subgraph "Lexical Analysis"
        FlexLexer["smaliFlexLexer"]
        TokenList["tokenList: List<Token>"]
        CurrentToken["currentToken: CommonToken"]
    end
    
    subgraph "Context Detection"
        TokenIndex["currentTokenIndex"]
        MethodRange["estimatedMethodRange"]
        CleanedText["cleanedText"]
        RegisterCount["getRegisterCount()"]
    end
    
    subgraph "Suggestion Logic"
        DirectiveCheck[".startsWith('.')"]
        RegisterCheck["startsWith('v') || startsWith('p')"]
        AccessCheck["getSurroundingToken()"]
        ReuseCheck["findAllTokensOfType()"]
    end
    
    CursorPos --> FlexLexer
    FullText --> FlexLexer
    ApiLevel --> FlexLexer
    
    FlexLexer --> TokenList
    TokenList --> CurrentToken
    TokenList --> TokenIndex
    TokenIndex --> MethodRange
    CurrentToken --> CleanedText
    
    CleanedText --> DirectiveCheck
    CleanedText --> RegisterCheck
    TokenIndex --> AccessCheck
    TokenList --> ReuseCheck
    
    MethodRange --> RegisterCount
```

The system performs several levels of analysis:

1. **Lexical Tokenization**: Uses `smaliFlexLexer` to parse the entire text into tokens with proper Smali grammar recognition
2. **Cursor Context**: Identifies the current token being edited by finding the last non-whitespace token before the cursor
3. **Method Scope Detection**: Determines if the cursor is inside a method block using `getEstimatedMethodRange()`
4. **Text Cleaning**: Removes surrounding punctuation from the current token to get the core typing context

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:347-374](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:512-543]()

## User Interface Components

The `AssistPopup` component provides the visual interface for displaying and interacting with code suggestions.

### Popup State Management

The system uses `AssistPopupState` to track the current suggestion selection and user interactions:

| Property | Type | Purpose |
|----------|------|---------|
| `selectedIndex` | `Int` | Currently highlighted suggestion index |
| `popupDismissed` | `Boolean` | Controls popup visibility |
| `currentSuggestions` | `List<AssistSuggestion>` | Active suggestion list |
| `enterRequest` | `Boolean` | Triggers suggestion insertion |

### Visual Presentation

The popup displays up to `MaximumAssistSuggestions` (5) items in a `LazyColumn` with the following features:

- **Icon Indicators**: Each suggestion type has a distinct icon via `getSuggestionTypeIcon()`
- **Syntax Highlighting**: Suggestions maintain their syntax coloring using `SpanStyle`
- **Descriptions**: Contextual help text explains each suggestion's purpose
- **Selection Highlighting**: The active suggestion is highlighted with primary color overlay

### Interaction Handling

The popup supports multiple interaction methods:

- **Keyboard Navigation**: Arrow keys move selection up/down
- **Mouse Selection**: Click to select, double-click to insert
- **Enter Key**: Inserts the currently selected suggestion
- **Auto-positioning**: Popup positions itself near the cursor with offset calculation

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:42-47](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:76-91](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:139-198]()

## Context Analysis

The suggestion system performs sophisticated context analysis to provide relevant suggestions based on the current editing location.

### Method Scope Detection

The `getEstimatedMethodRange()` function determines if the cursor is within a method block:

1. **Backward Scan**: Searches backwards from cursor for `.method` directive
2. **Forward Scan**: Searches forwards for `.end method` or next `.method` directive  
3. **Range Calculation**: Returns `IntRange` of token indices within method scope

This enables different suggestion sets for class-level vs method-level contexts.

### Register Analysis

When inside a method, the system analyzes register usage:

- **Register Count Detection**: Parses `.registers` directive to determine available registers
- **Register Type Matching**: Suggests `v0-vN` for local registers, `p0-pN` for parameters
- **Context-Aware Filtering**: Only suggests registers that match the current typing pattern

### Access Modifier Context

The system detects when access modifiers are appropriate by examining surrounding tokens:

- **Directive Context**: Checks for preceding `.class`, `.field`, or `.method` directives
- **Chain Context**: Allows multiple access modifiers in sequence
- **Contextual Suggestions**: Only shows relevant access modifiers for the current declaration type

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:475-489](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:491-507]()

## Suggestion Categories

The system provides five distinct categories of suggestions, each with comprehensive coverage of Smali assembly language constructs.

### Directive Suggestions

Two separate directive lists provide context-appropriate suggestions:

**Outside Method Context** (`outsideMethodDirectives`):
- Class definition directives: `.class`, `.super`, `.implements`
- Field declarations: `.field`, `.end field`  
- Method boundaries: `.method`, `.end method`
- Annotation blocks: `.annotation`, `.end annotation`

**Inside Method Context** (`insideMethodDirectives`):
- Register declarations: `.registers`, `.locals`
- Debug information: `.param`, `.local`, `.line`
- Control flow: `.prologue`, `.epilogue`
- Exception handling: `.catch`, `.catchall`
- Data structures: `.array-data`, `.packed-switch`, `.sparse-switch`

### Access Modifier Suggestions

The `accessList` provides comprehensive access modifier coverage with descriptions:

| Modifier | Description |
|----------|-------------|
| `public` | Accessible from anywhere |
| `private` | Accessible only within defining class |
| `protected` | Accessible within package or subclasses |
| `static` | Belongs to class, not instance |
| `final` | Cannot be overridden or changed |
| `synchronized` | Method is synchronized for thread safety |
| `native` | Implemented in native code (JNI) |
| `abstract` | Method or class has no implementation |

### Dalvik Opcode Suggestions

The `dalvikOpcodes` map contains over 200 opcodes with detailed descriptions covering:

- **Control Flow**: `goto`, `if-eq`, `if-nez`, `return-void`
- **Data Movement**: `move`, `move-wide`, `move-object`, `const`
- **Arithmetic Operations**: `add-int`, `sub-float`, `mul-double`
- **Field Access**: `iget`, `iput`, `sget`, `sput`
- **Method Invocation**: `invoke-virtual`, `invoke-static`, `invoke-interface`
- **Array Operations**: `aget`, `aput`, `new-array`, `array-length`
- **Type Conversions**: `int-to-float`, `double-to-long`

### Token Reuse Suggestions

The system analyzes existing tokens in the file to suggest reusable identifiers:

- **Simple Names**: Variable names, method names from `SIMPLE_NAME` tokens
- **Class Descriptors**: Class references from `CLASS_DESCRIPTOR` tokens
- **Type References**: Array and primitive types from `ARRAY_TYPE_PREFIX` and `PRIMITIVE_TYPE` tokens

This enables intelligent completion of previously used identifiers within the same file.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:12-26](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:28-51](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:53-73](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/CodeSuggester.kt:75-333]()

## Integration with Editor System

The code assistance system integrates seamlessly with the main editor through the `EditorViewModel` and cursor tracking system.

### Activation and Triggering

The assistance popup activates automatically when:

1. **File Type Check**: Only activates for `.smali` files via `viewModel.getFileType() != "smali"`
2. **Text Content Check**: Requires non-empty text and valid cursor position
3. **Suggestion Availability**: Only shows when `CodeSuggester.suggestNext()` returns results
4. **Layout Validation**: Requires valid `LayoutSnapshot` with cursor rectangle information

### Text Replacement

When a suggestion is accepted, the system performs precise text replacement:

- **Token Boundary Detection**: Uses `currentToken.startIndex` and `currentToken.stopIndex` for accurate replacement
- **Cursor Positioning**: Automatically positions cursor after inserted text
- **Coroutine Integration**: Uses `coroutineScope` for smooth UI updates via `viewModel.replaceTextAndMoveCaret()`

### Visual Integration

The popup integrates with the editor's visual styling:

- **Position Calculation**: Uses `getCursorRect()` to position popup near cursor
- **Syntax Highlighting**: Maintains consistent syntax coloring with main editor
- **Theme Integration**: Applies current theme colors and haze effects
- **Responsive Layout**: Adjusts size based on suggestion content with `heightIn` and `widthIn` constraints

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:60-62](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:80-86](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/AssistPopup.kt:107-114]()

---

# Page: Context Popups and Navigation

# Context Popups and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/WelcomeView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/WelcomeView.kt)

</details>



This system provides contextual information display and code navigation features within the Dalvikus editor. The context popup system presents relevant information about code elements when users interact with annotated text, while navigation features enable seamless movement between related code entities. For general editor functionality, see [Editor Core](#3.1). For code completion and suggestions, see [Code Assistance and Suggestions](#3.3).

## System Architecture

The context popup system is built around annotated text ranges within the editor that trigger informational overlays when activated. The system supports three primary popup types: error display, class/method lookup, and hexadecimal value conversion.

```mermaid
graph TB
    subgraph "Editor Text Processing"
        EditorViewModel["EditorViewModel"]
        AnnotatedString["AnnotatedString.Range&lt;String&gt;"]
        LayoutSnapshot["LayoutSnapshot"]
    end
    
    subgraph "Popup System Core"
        EditorAnnotationPopup["EditorAnnotationPopup"]
        ModernPopupContainer["ModernPopupContainer"]
        PopupPositioning["Popup Positioning Logic"]
    end
    
    subgraph "Popup Implementations"
        ErrorPopup["ErrorPopup"]
        LookupPopup["LookupPopup"] 
        HexPopup["HexPopup"]
    end
    
    subgraph "Navigation Integration"
        SmaliTab["SmaliTab"]
        selectFileTreeNode["selectFileTreeNode"]
        DexEntryClassNode["DexEntryClassNode"]
    end
    
    subgraph "External Actions"
        Clipboard["System Clipboard"]
        WebBrowser["Desktop.browse()"]
        ResourceResolver["Resource ID Resolution"]
    end
    
    EditorViewModel --> AnnotatedString
    AnnotatedString --> EditorAnnotationPopup
    LayoutSnapshot --> PopupPositioning
    EditorAnnotationPopup --> ModernPopupContainer
    
    ModernPopupContainer --> ErrorPopup
    ModernPopupContainer --> LookupPopup
    ModernPopupContainer --> HexPopup
    
    LookupPopup --> SmaliTab
    LookupPopup --> selectFileTreeNode
    SmaliTab --> DexEntryClassNode
    
    ErrorPopup --> Clipboard
    HexPopup --> Clipboard
    LookupPopup --> WebBrowser
    HexPopup --> ResourceResolver
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:1-177](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt:1-130]()

## Popup Types and Functionality

### Error Popups

The `ErrorPopup` component displays error messages with copy-to-clipboard functionality. Error annotations are created during code parsing and validation processes.

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Error Display | `MaterialTheme.colorScheme.error` styling | Visual error indication |
| Copy Action | `Icons.Default.ContentCopy` button | Error message copying |
| Clipboard Integration | `LocalClipboard.setClipEntry()` | System clipboard access |

```mermaid
graph LR
    subgraph "Error Popup Flow"
        ErrorAnnotation["Error Annotation"]
        ErrorPopup["ErrorPopup"]
        ClipboardCopy["Clipboard Copy Action"]
    end
    
    subgraph "UI Components"
        ErrorIcon["Icons.Default.ErrorOutline"]
        CopyIcon["Icons.Default.ContentCopy"] 
        ErrorColor["MaterialTheme.colorScheme.error"]
    end
    
    ErrorAnnotation --> ErrorPopup
    ErrorPopup --> ErrorIcon
    ErrorPopup --> CopyIcon
    ErrorPopup --> ErrorColor
    ErrorPopup --> ClipboardCopy
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:31-56]()

### Class and Method Lookup Popups

The `LookupPopup` provides intelligent class and method resolution with navigation capabilities. It analyzes fully qualified class names and determines appropriate actions based on availability.

| Lookup State | Display Text Resource | Action Available |
|--------------|----------------------|------------------|
| Current Class | `lookup_popup_current_class` | None |
| Runtime Class | `lookup_popup_runtime` | Web browse (Android docs) |
| Not Found | `lookup_popup_not_found` | None |
| Available Class | `lookup_popup_open_definition` | Navigate to definition |

```mermaid
graph TB
    subgraph "Lookup Resolution Process"
        FullPath["annotation.item (Full Class Path)"]
        HasEntryCheck["smaliTab.dexEntryClassNode.root.hasClass()"]
        RuntimeCheck["Path starts with java/android/dalvik"]
        CurrentClassCheck["Path equals current class"]
    end
    
    subgraph "Action Determination"
        OpenAction["Icons.Outlined.ArrowCircleRight + selectFileTreeNode()"]
        BrowseAction["Icons.Outlined.Search + Desktop.browse()"]  
        NoAction["No Action Available"]
    end
    
    subgraph "Navigation Targets"
        FileTreeNode["File Tree Node Selection"]
        AndroidDocs["developer.android.com/reference"]
    end
    
    FullPath --> HasEntryCheck
    FullPath --> RuntimeCheck  
    FullPath --> CurrentClassCheck
    
    HasEntryCheck -->|true| OpenAction
    RuntimeCheck -->|android path without .| BrowseAction
    HasEntryCheck -->|false| NoAction
    
    OpenAction --> FileTreeNode
    BrowseAction --> AndroidDocs
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:59-120]()

### Hexadecimal Value Conversion

The `HexPopup` provides intelligent conversion of hexadecimal values to their decimal, floating-point, and resource ID representations.

| Hex Length | Conversion Logic | Output Format |
|------------|------------------|---------------|
| 8 characters | 32-bit int/float + resource ID check | `decimal (dec) / float (float)` or `resourceName (resource)` |
| 16 characters | 64-bit long/double | `decimal (dec) / double (double)` |
| Other lengths | Basic decimal conversion | `decimal (dec)` |

```mermaid
graph TB
    subgraph "Hex Processing Pipeline"
        RawHex["annotation.item.trim().lowercase()"]
        NegativeCheck["Check for - prefix"]
        CleanHex["Remove -/0x/l prefixes/suffixes"]
        ParseBigInt["toBigInteger(16)"]
    end
    
    subgraph "Conversion Logic"
        Length8["cleanedHex.length == 8"]
        Length16["cleanedHex.length == 16"] 
        LengthOther["Other lengths"]
    end
    
    subgraph "8-bit Conversions"
        ResourceCheck["startsWith(7e) || startsWith(7f)"]
        ResourceLookup["viewModel.tryResolveResIdText()"]
        FloatConversion["Float.fromBits()"]
    end
    
    subgraph "16-bit Conversions"
        DoubleConversion["Double.fromBits()"]
    end
    
    RawHex --> NegativeCheck
    NegativeCheck --> CleanHex
    CleanHex --> ParseBigInt
    ParseBigInt --> Length8
    ParseBigInt --> Length16
    ParseBigInt --> LengthOther
    
    Length8 --> ResourceCheck
    ResourceCheck -->|true| ResourceLookup
    ResourceCheck -->|false| FloatConversion
    Length16 --> DoubleConversion
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:124-175]()

## Popup Infrastructure and Positioning

### EditorAnnotationPopup Component

The `EditorAnnotationPopup` handles popup positioning relative to annotated text ranges using layout information from the editor.

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `LayoutSnapshot` | Text layout measurements | Line heights, character positions |
| `AnnotatedString.Range` | Text span boundaries | Start/end positions in text |
| `PopupProperties` | Popup behavior configuration | Clipping, focus handling |

```mermaid
graph LR
    subgraph "Positioning Calculation"
        LayoutResult["layoutResult.layoutInput.text"]
        SafeBounds["annotation.start/end coerceIn bounds"]
        BoundingBox["layoutResult.getBoundingBox()"]
        PopupOffset["IntOffset calculation"]
    end
    
    subgraph "Popup Display"
        ComposePopup["Compose Popup"]
        PopupProperties["PopupProperties(clippingEnabled, focusable)"]
        ContentRenderer["content() composable"]
    end
    
    LayoutResult --> SafeBounds
    SafeBounds --> BoundingBox
    BoundingBox --> PopupOffset
    PopupOffset --> ComposePopup
    PopupProperties --> ComposePopup
    ComposePopup --> ContentRenderer
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt:28-58]()

### ModernPopupContainer Styling

The `ModernPopupContainer` provides consistent visual styling across all popup types with theme integration and haze effects.

| Style Element | Implementation | Purpose |
|---------------|----------------|---------|
| Background | `HazeState` with `defaultHazeStyle()` | Blurred background effect |
| Border | `color.copy(alpha = 0.8f)` | Visual separation |
| Color Theme | Popup-specific `MaterialTheme` colors | Type identification |
| Content Layout | `Row` with `Alignment.CenterVertically` | Horizontal component alignment |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt:61-129]()

## Navigation Integration

### File Tree Navigation

The popup system integrates with the file tree through the `selectFileTreeNode` function, enabling seamless navigation from popup actions to file locations.

```mermaid
graph TB
    subgraph "Navigation Flow"
        LookupAction["LookupPopup Action Click"]
        PathResolution["smaliTab.dexEntryClassNode.root.resolveChildrenPath()"]
        NodeSelection["selectFileTreeNode(resolved)"]
        FileTreeUpdate["File Tree UI Update"]
    end
    
    subgraph "SmaliTab Integration"
        SmaliTabInstance["SmaliTab instance"]
        DexEntryClassNode["dexEntryClassNode"]
        RootNode["root node hierarchy"]
    end
    
    subgraph "Error Handling"
        CoroutineScope["rememberCoroutineScope()"]
        ExceptionHandler["crtExHandler"]
    end
    
    LookupAction --> PathResolution
    SmaliTabInstance --> DexEntryClassNode
    DexEntryClassNode --> RootNode
    RootNode --> PathResolution
    PathResolution --> NodeSelection
    NodeSelection --> FileTreeUpdate
    
    CoroutineScope --> LookupAction
    ExceptionHandler --> LookupAction
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:105-114]()

### External Navigation

For Android framework classes, the system opens external documentation in the user's default web browser.

| URL Pattern | Target Documentation |
|-------------|---------------------|
| `https://developer.android.com/reference/{fullPath}` | Android API reference |

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:116]()

## Integration Points

The context popup system integrates with several other Dalvikus subsystems:

- **Editor System**: Receives annotated text ranges and layout snapshots
- **Tab Management**: Accesses current `SmaliTab` for class resolution  
- **File Tree**: Triggers node selection for navigation
- **Settings System**: Uses theme configuration for visual styling
- **Resource System**: Resolves resource IDs in hex conversion
- **Error Handling**: Uses global exception handler for async operations

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/Popups.kt:19-28](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/editor/suggestions/EditorAnnotationPopup.kt:22-25]()

---

# Page: APK Processing Engine

# APK Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/Node.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/Node.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipEntryFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipEntryFileNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/filesystem/FileSystemFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/filesystem/FileSystemFileNode.kt)

</details>



The APK Processing Engine is the core system responsible for loading, parsing, modifying, and rebuilding Android application packages (APKs). This system provides the fundamental infrastructure for reverse engineering operations including DEX file processing, resource management, and APK reconstruction.

This document covers the overall architecture and processing pipeline. For detailed information about specific subsystems, see [File Structure Handling](#4.1), [DEX and Smali Processing](#4.2), and [Resource Management](#4.3). For APK signing and deployment operations, see [Packaging and Deployment](#5).

## System Overview

The APK Processing Engine operates as a hierarchical file system abstraction that can parse and manipulate various Android package formats. The system is built around a tree-based node architecture where each file or directory within an APK is represented as a specialized node type.

### APK Processing Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        APK_FILE[APK_FILE:"APK File Input"]
        DEX_FILE[DEX_FILE:"Direct DEX Input"] 
        ZIP_FILE[ZIP_FILE:"ZIP/JAR Archive"]
    end
    
    subgraph "Node Creation Layer"
        ZIP_NODE[ZipNode:"Base Archive Handler"]
        APK_NODE[ApkNode:"APK-specific Processing"]
        DEX_NODE[DexFileNode:"DEX Container"]
        CLASS_NODE[DexEntryClassNode:"Individual Classes"]
    end
    
    subgraph "Content Processing"
        SMALI_PARSER[smaliFlexLexer:"Smali Parsing"]
        DEX_BUILDER[DexBuilder:"Bytecode Assembly"] 
        BAKSMALI[BaksmaliWriter:"Disassembly"]
        TREE_WALKER[smaliTreeWalker:"AST Processing"]
    end
    
    subgraph "Output Generation"
        REBUILD_DEX[rebuildDex:"DEX Reconstruction"]
        REBUILD_ZIP[rebuild:"Archive Reconstruction"]
        SIGN_APK[ApkSigner:"Cryptographic Signing"]
    end
    
    APK_FILE --> ZIP_NODE
    ZIP_FILE --> ZIP_NODE
    ZIP_NODE --> APK_NODE
    APK_NODE --> DEX_NODE
    DEX_FILE --> DEX_NODE
    DEX_NODE --> CLASS_NODE
    
    CLASS_NODE --> BAKSMALI
    CLASS_NODE --> SMALI_PARSER
    SMALI_PARSER --> TREE_WALKER
    TREE_WALKER --> DEX_BUILDER
    
    DEX_BUILDER --> REBUILD_DEX
    REBUILD_DEX --> REBUILD_ZIP
    REBUILD_ZIP --> SIGN_APK
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:16-96](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:16-85](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:27-129](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:17-138]()

## Core Processing Components

The engine consists of several key component categories that work together to process APK files:

| Component Category | Primary Classes | Responsibility |
|-------------------|----------------|----------------|
| Archive Handling | `ZipNode`, `ApkNode` | ZIP/APK file structure management |
| DEX Processing | `DexFileNode`, `DexEntryClassNode` | Dalvik bytecode handling |
| Content Providers | `ZipEntryFileNode`, `FileSystemFileNode` | File content access |
| Build Tools | `ApkSigner`, `AdbDeployer`, `Keytool` | APK signing and deployment |

### Node Type Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Types"
        NODE[Node:"Base Node Interface"]
        CONTAINER[ContainerNode:"Container Base"]
        FILE[FileNode:"File Base + ContentProvider"]
    end
    
    subgraph "Archive Nodes"
        ZIP_NODE[ZipNode:"ZIP Archive Handler"]
        APK_NODE[ApkNode:"extends ZipNode"]
        ZIP_ENTRY[ZipEntryFileNode:"Archive File Entry"]
        ZIP_FOLDER[ZipEntryFolderNode:"Archive Directory"]
        ZIP_IMAGE[ZipEntryImageNode:"Image Resource"]
        APK_XML[ApkEntryXmlNode:"Android XML Resource"]
    end
    
    subgraph "DEX Processing Nodes"
        DEX_FILE[DexFileNode:"DEX Container"]
        DEX_CLASS[DexEntryClassNode:"Smali Class"]
        DEX_PACKAGE[DexEntryPackageNode:"Package Container"]
    end
    
    subgraph "File System Nodes"
        FS_FILE[FileSystemFileNode:"Direct File Access"]
        FS_DIR[FileSystemDirectoryNode:"Directory Container"]
    end
    
    NODE --> CONTAINER
    NODE --> FILE
    CONTAINER --> ZIP_NODE
    CONTAINER --> DEX_FILE
    CONTAINER --> DEX_PACKAGE
    CONTAINER --> ZIP_FOLDER
    CONTAINER --> FS_DIR
    FILE --> ZIP_ENTRY
    FILE --> ZIP_IMAGE
    FILE --> APK_XML
    FILE --> DEX_CLASS
    FILE --> FS_FILE
    ZIP_NODE --> APK_NODE
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/Node.kt:20-176](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:16-96](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:16-85](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/filesystem/FileSystemFileNode.kt:13-51]()

## APK Modification Workflow

The system supports bidirectional operations - both reading APK contents and writing modifications back to recreate valid APK files.

### Content Modification Flow

```mermaid
graph LR
    subgraph "Editor Layer"
        SMALI_TAB[SmaliTab:"Editor Interface"]
        CODE_TAB[CodeTab:"Generic Editor"]
    end
    
    subgraph "Node Processing"
        DEX_CLASS[DexEntryClassNode:"writeContent()"]
        ZIP_ENTRY[ZipEntryFileNode:"writeContent()"]
    end
    
    subgraph "Assembly Pipeline"
        LEXER[smaliFlexLexer:"Tokenization"]
        PARSER[ErrorHandlingSmaliParser:"Syntax Analysis"]
        AST[CommonTree:"Abstract Syntax Tree"]
        WALKER[smaliTreeWalker:"Code Generation"]
        CLASS_DEF[ClassDef:"Bytecode Definition"]
    end
    
    subgraph "Rebuild Pipeline"  
        UPDATE_ENTRY[updateEntry:"Update Entry"]
        DEX_REBUILD[rebuildDex:"DexPool Assembly"]
        ZIP_REBUILD[rebuild:"Archive Recreation"]
    end
    
    SMALI_TAB --> DEX_CLASS
    CODE_TAB --> ZIP_ENTRY
    DEX_CLASS --> LEXER
    LEXER --> PARSER
    PARSER --> AST
    AST --> WALKER
    WALKER --> CLASS_DEF
    CLASS_DEF --> UPDATE_ENTRY
    UPDATE_ENTRY --> DEX_REBUILD
    DEX_REBUILD --> ZIP_REBUILD
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:54-90](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:53-80](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:66-95]()

## Smali Processing Pipeline

The engine includes sophisticated Smali assembly and disassembly capabilities for modifying Android bytecode:

### Assembly Process

The `DexEntryClassNode.writeContent()` method handles the complete assembly pipeline:

1. **Lexical Analysis**: `smaliFlexLexer` tokenizes Smali source code at [DexEntryClassNode.kt:56]()
2. **Parsing**: `ErrorHandlingSmaliParser` builds syntax tree at [DexEntryClassNode.kt:59-64]()
3. **Error Handling**: Comprehensive error reporting with line numbers at [DexEntryClassNode.kt:66-72]()
4. **Code Generation**: `smaliTreeWalker` generates `ClassDef` objects at [DexEntryClassNode.kt:79-86]()
5. **Integration**: Updates parent DEX file and triggers rebuild at [DexEntryClassNode.kt:88-89]()

### Disassembly Process

The `getContent()` method performs Smali disassembly:

1. **Class Retrieval**: Obtains `ClassDef` from parent DEX file at [DexEntryClassNode.kt:36]()
2. **Disassembly**: Uses `ClassDefinition` and `BaksmaliWriter` at [DexEntryClassNode.kt:39-46]()
3. **Output**: Returns UTF-8 encoded Smali source at [DexEntryClassNode.kt:49-51]()

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:38-102]()

## DEX File Reconstruction

The `DexFileNode` manages DEX file lifecycle and reconstruction:

### DEX Rebuilding Process

```mermaid
graph TB
    subgraph "Input Processing"
        CLASS_DEFS[entries:"Map<String, ClassDef>"]
        API_LEVEL[dalvikusSettings:"API Level Config"]
    end
    
    subgraph "Assembly Components"
        DEX_POOL[DexPool:"Class Internalization"]
        OPCODES[Opcodes:"Instruction Set"]
        DATA_STORE[MemoryDataStore:"Output Buffer"]
    end
    
    subgraph "Output Generation"
        DEX_BYTES[ByteArray:"Reconstructed DEX"]
        BACKING_WRITE[backing.write:"Persist Changes"]
    end
    
    CLASS_DEFS --> DEX_POOL
    API_LEVEL --> OPCODES
    OPCODES --> DEX_POOL
    DEX_POOL --> DATA_STORE
    DATA_STORE --> DEX_BYTES
    DEX_BYTES --> BACKING_WRITE
```

The `rebuildDex()` method at [DexFileNode.kt:58-69]() coordinates this process:
- Creates `DexPool` with appropriate API level opcodes
- Interns all modified `ClassDef` objects
- Writes to `MemoryDataStore` for byte array output

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:53-80]()

## Integration Points

The APK Processing Engine integrates with several other Dalvikus systems:

### Editor Integration
- `SmaliTab` and `CodeTab` provide editing interfaces for processed content
- Content changes flow through `writeContent()` methods to trigger rebuilds
- Error reporting integrates with editor popups and diagnostics

### Signing and Deployment
- `ApkSigner` handles cryptographic signing of rebuilt APKs at [ApkSigner.kt:31-95]()
- `AdbDeployer` manages deployment to connected devices at [AdbDeployer.kt:21-57]()
- Integration with Android SDK tools for `zipalign` at [ApkSigner.kt:98-137]()

### Settings Integration
- API level configuration from `dalvikusSettings` influences DEX processing
- Tool paths for external utilities configured through settings system
- Keystore configuration for APK signing operations

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:17-138](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:19-120](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:55](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:30]()

---

# Page: File Structure Handling

# File Structure Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt)

</details>



This document covers Dalvikus's ZIP and APK archive management system, which provides the foundational capability to load, parse, modify, and rebuild Android application packages and other archive formats. The system handles file extraction, in-memory modification, and rebuilding while preserving proper archive structure and compression settings.

For APK signing and cryptographic operations, see [APK Signing System](#5.1). For DEX file processing within archives, see [DEX and Smali Processing](#4.2). For resource-specific handling, see [Resource Management](#4.3).

## Core Architecture

The file structure handling system is built around a hierarchical node architecture where archives are represented as container nodes that manage their internal file structure.

### Node Hierarchy

```mermaid
graph TD
    ContainerNode["ContainerNode<br/>(Abstract)"]
    ZipNode["ZipNode<br/>ZIP Archive Handler"]
    ApkNode["ApkNode<br/>APK-Specific Logic"]
    
    ZipEntryFolderNode["ZipEntryFolderNode<br/>Directory Representation"]
    ZipEntryFileNode["ZipEntryFileNode<br/>Generic File Entry"]
    ZipEntryImageNode["ZipEntryImageNode<br/>Image File Entry"]
    ApkEntryXmlNode["ApkEntryXmlNode<br/>APK XML File Entry"]
    DexFileNode["DexFileNode<br/>DEX Container"]
    
    ContainerNode --> ZipNode
    ZipNode --> ApkNode
    
    ZipNode --> ZipEntryFolderNode
    ZipNode --> ZipEntryFileNode
    ZipNode --> ZipEntryImageNode
    ZipNode --> ApkEntryXmlNode
    ZipNode --> DexFileNode
    
    ZipNode -.->|"entries: Map<String, ByteArray>"| MemoryStorage["In-Memory File Storage"]
    ZipNode -.->|"zipFile: File"| DiskStorage["Disk-Based Archive"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:16-20](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:41-55]()

### File Processing Pipeline

```mermaid
graph LR
    ZipFile["ZipFile<br/>Archive on Disk"]
    LoadChildren["loadChildrenInternal()<br/>Extract & Parse"]
    EntriesMap["entries: Map<String, ByteArray><br/>In-Memory Storage"]
    
    ReadEntry["readEntry(path)<br/>File Access"]
    UpdateEntry["updateEntry(path, content)<br/>File Modification"]
    Rebuild["rebuild()<br/>Archive Recreation"]
    
    TempFile["Temporary ZIP File"]
    ZipOutputStream["ZipOutputStream<br/>Archive Writer"]
    
    ZipFile --> LoadChildren
    LoadChildren --> EntriesMap
    
    EntriesMap --> ReadEntry
    EntriesMap --> UpdateEntry
    UpdateEntry --> Rebuild
    
    Rebuild --> TempFile
    TempFile --> ZipOutputStream
    ZipOutputStream --> ZipFile
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:28-57](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:66-95]()

## ZIP Archive Processing

The `ZipNode` class provides the core functionality for handling ZIP-based archives, including APK files, JAR files, and standard ZIP archives.

### Archive Loading and Parsing

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `loadChildrenInternal()` | Extracts all entries from ZIP file into memory | Populates `entries` map |
| `buildChildNodes()` | Creates appropriate node types for each entry | Delegates to specialized nodes |
| `ZipFile` | Java standard library ZIP reader | Entry enumeration and content reading |

The loading process involves several steps:

1. **Entry Extraction**: All non-directory entries are read into the `entries` map
2. **Node Type Detection**: Files are classified based on extension and parent type
3. **Child Node Creation**: Specialized nodes are created for different file types

```mermaid
graph TB
    subgraph "File Type Classification"
        DexCheck[".dex extension?"]
        XmlCheck[".xml extension + ApkNode parent?"]
        ImageCheck["Image format extension?"]
        DefaultFile["ZipEntryFileNode"]
    end
    
    FileEntry["File Entry"]
    
    DexFileNode["DexFileNode"]
    ApkEntryXmlNode["ApkEntryXmlNode"]
    ZipEntryImageNode["ZipEntryImageNode"]
    
    FileEntry --> DexCheck
    DexCheck -->|Yes| DexFileNode
    DexCheck -->|No| XmlCheck
    XmlCheck -->|Yes| ApkEntryXmlNode
    XmlCheck -->|No| ImageCheck
    ImageCheck -->|Yes| ZipEntryImageNode
    ImageCheck -->|No| DefaultFile
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:47-54]()

### File Access and Modification

The system provides methods for accessing and modifying files within archives:

| Method | Purpose | Behavior |
|--------|---------|----------|
| `readEntry(path)` | Read file content by path | Returns `ByteArray` from `entries` map |
| `updateEntry(path, content)` | Modify file content | Updates `entries` map and triggers rebuild |
| `rebuild()` | Recreate archive with changes | Writes new ZIP file with modified contents |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:59-69](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:71-95]()

## APK-Specific Archive Handling

APK files require special compression settings for certain file types to ensure proper Android compatibility.

### Compression Strategy

```mermaid
graph TD
    RebuildCall["rebuild() called"]
    CreateTemp["Create temporary ZIP file"]
    
    IterateEntries["Iterate entries map"]
    CheckApkType["Is ApkNode?"]
    CheckSpecialFiles["resources.arsc or<br/>lib/*.so file?"]
    
    StoredMethod["ZipEntry.STORED<br/>(No Compression)"]
    DefaultMethod["Default Compression"]
    
    SetCrc["Calculate CRC32<br/>Set size fields"]
    WriteEntry["Write entry to ZIP"]
    
    CopyToOriginal["Copy temp file to original"]
    
    RebuildCall --> CreateTemp
    CreateTemp --> IterateEntries
    IterateEntries --> CheckApkType
    CheckApkType -->|Yes| CheckSpecialFiles
    CheckApkType -->|No| DefaultMethod
    CheckSpecialFiles -->|Yes| StoredMethod
    CheckSpecialFiles -->|No| DefaultMethod
    
    StoredMethod --> SetCrc
    SetCrc --> WriteEntry
    DefaultMethod --> WriteEntry
    WriteEntry --> CopyToOriginal
```

Special handling for APK files includes:
- **Uncompressed Storage**: `resources.arsc` and native libraries (`lib/*.so`) use `ZipEntry.STORED`
- **CRC Calculation**: Manual CRC32 computation for stored entries
- **Size Fields**: Explicit setting of compressed and uncompressed sizes

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:77-86]()

## Integration with Build Tools

The file structure handling system integrates with external Android build tools for proper APK processing.

### ZIP Alignment Integration

```mermaid
graph LR
    ApkFile["APK File"]
    ZipAlign["zipalign Tool<br/>4-byte Alignment"]
    AlignedApk["Aligned APK"]
    
    SettingsPath["dalvikusSettings<br/>['zipalign_path']"]
    ProcessBuilder["ProcessBuilder<br/>External Process"]
    
    ApkFile --> ZipAlign
    SettingsPath --> ZipAlign
    ZipAlign --> ProcessBuilder
    ProcessBuilder --> AlignedApk
    
    ZipAlign -.->|"Command"| CommandArgs["['-v', '-f', '4',<br/>input.apk, output.apk]"]
```

The `zipAlignIfNeeded()` function in the signing system ensures proper APK alignment:
- Uses external `zipalign` tool from Android SDK
- 4-byte alignment for optimal memory mapping
- Temporary file handling with automatic cleanup

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:98-137]()

### APK Signing Integration

| Component | Role | Integration Point |
|-----------|------|-------------------|
| `ApkSigner` class | Cryptographic signing | Processes rebuilt APK files |
| `ApkVerifier` | Signature verification | Validates signed APKs |
| `KeyStore` management | Certificate handling | Uses JKS keystores |

The signing process operates on the output of the file structure handling system, taking rebuilt APK files and applying cryptographic signatures.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:31-95]()

## Deployment and Distribution

### ADB Integration

The file structure handling system outputs APK files that can be deployed to Android devices:

```mermaid
graph TB
    RebuiltApk["Rebuilt APK File"]
    AdbDeployer["AdbDeployer"]
    AndroidDebugBridge["AndroidDebugBridge<br/>DDMLIB Integration"]
    
    DeviceDetection["Device Detection"]
    ApkInstallation["APK Installation"]
    AppLaunch["App Launch"]
    
    SettingsAdb["dalvikusSettings<br/>['adb_path']"]
    
    RebuiltApk --> AdbDeployer
    SettingsAdb --> AdbDeployer
    AdbDeployer --> AndroidDebugBridge
    
    AndroidDebugBridge --> DeviceDetection
    DeviceDetection --> ApkInstallation
    ApkInstallation --> AppLaunch
```

The deployment system takes APK files produced by the file structure handling system and installs them on connected Android devices using the Android Debug Bridge.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:21-57]()

## Error Handling and Recovery

The system includes robust error handling for common archive processing scenarios:

| Error Type | Handling Strategy | Recovery Method |
|------------|-------------------|------------------|
| Missing entries | Exception with descriptive message | Reload archive |
| Corrupted ZIP | Exception propagation | User notification |
| Write failures | Temporary file cleanup | Rollback to previous state |
| Tool unavailability | Settings validation | User configuration prompt |

The `SnackbarManager` integration provides user-friendly error reporting throughout the file processing pipeline.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:60-64](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:90-94](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:46-56]()

---

# Page: DEX and Smali Processing

# DEX and Smali Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/Node.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/Node.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipEntryFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipEntryFileNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/filesystem/FileSystemFileNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/filesystem/FileSystemFileNode.kt)

</details>



This document covers Dalvikus's core capabilities for handling Dalvik Executable (DEX) files and Smali assembly language. This includes parsing DEX bytecode into editable Smali assembly, reassembling modified Smali back into bytecode, and managing the bidirectional conversion between binary and textual representations of Android application code.

For information about the broader APK processing pipeline, see [File Structure Handling](#4.1). For details about the code editing interface for Smali files, see [Code Editor System](#3).

## DEX File Processing Architecture

The DEX processing system is built around a hierarchical node structure that mirrors the package and class organization within DEX files. The `DexFileNode` serves as the root container for an entire DEX file, while `DexEntryClassNode` instances represent individual classes that can be edited as Smali assembly.

```mermaid
graph TB
    subgraph "DEX Processing Pipeline"
        DEX_FILE["DEX File (Binary)"]
        DEX_NODE["DexFileNode"]
        CLASS_MAP["entries: Map<String, ClassDef>"]
        PACKAGE_NODE["DexEntryPackageNode"]
        CLASS_NODE["DexEntryClassNode"]
    end
    
    subgraph "Smali Processing"
        CLASS_DEF["ClassDef Object"]
        SMALI_TEXT["Smali Assembly Text"]
        BAKSMALI["BaksmaliOptions + ClassDefinition"]
        ASSEMBLY["smaliFlexLexer + smaliTreeWalker"]
    end
    
    subgraph "Rebuilding"
        DEX_POOL["DexPool"]
        MEMORY_STORE["MemoryDataStore"]
        NEW_DEX["Rebuilt DEX (Binary)"]
    end
    
    DEX_FILE --> DEX_NODE
    DEX_NODE --> CLASS_MAP
    CLASS_MAP --> PACKAGE_NODE
    CLASS_MAP --> CLASS_NODE
    
    CLASS_NODE --> CLASS_DEF
    CLASS_DEF --> BAKSMALI
    BAKSMALI --> SMALI_TEXT
    
    SMALI_TEXT --> ASSEMBLY
    ASSEMBLY --> CLASS_DEF
    
    CLASS_DEF --> DEX_POOL
    DEX_POOL --> MEMORY_STORE
    MEMORY_STORE --> NEW_DEX
    NEW_DEX --> DEX_FILE
```

**DEX File Loading and Parsing**

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:27-51]()

## Smali Assembly and Disassembly

The bidirectional conversion between DEX bytecode and Smali assembly text is handled through the Android smali/baksmali toolchain integration. The `DexEntryClassNode` orchestrates this conversion process for individual classes.

**Disassembly (ClassDef → Smali Text)**

The disassembly process converts binary ClassDef objects into human-readable Smali assembly:

```mermaid
graph LR
    subgraph "Disassembly Process"
        CLASS_DEF["ClassDef"]
        BAKSMALI_OPTIONS["BaksmaliOptions"]
        CLASS_DEFINITION["ClassDefinition"]
        BAKSMALI_WRITER["BaksmaliWriter"]
        SMALI_OUTPUT["Smali Text Output"]
    end
    
    CLASS_DEF --> CLASS_DEFINITION
    BAKSMALI_OPTIONS --> CLASS_DEFINITION
    CLASS_DEFINITION --> BAKSMALI_WRITER
    BAKSMALI_WRITER --> SMALI_OUTPUT
```

**Assembly (Smali Text → ClassDef)**

The assembly process parses modified Smali text back into ClassDef objects:

```mermaid
graph LR
    subgraph "Assembly Process"
        SMALI_INPUT["Modified Smali Text"]
        FLEX_LEXER["smaliFlexLexer"]
        TOKEN_STREAM["CommonTokenStream"]
        SMALI_PARSER["ErrorHandlingSmaliParser"]
        PARSE_TREE["CommonTree AST"]
        TREE_WALKER["smaliTreeWalker"]
        DEX_BUILDER["DexBuilder"]
        CLASS_DEF_OUTPUT["ClassDef Output"]
    end
    
    SMALI_INPUT --> FLEX_LEXER
    FLEX_LEXER --> TOKEN_STREAM
    TOKEN_STREAM --> SMALI_PARSER
    SMALI_PARSER --> PARSE_TREE
    PARSE_TREE --> TREE_WALKER
    TREE_WALKER --> DEX_BUILDER
    DEX_BUILDER --> CLASS_DEF_OUTPUT
```

**Error Handling During Assembly**

The assembly process includes comprehensive error detection and reporting through the `ErrorHandlingSmaliParser` and `AssemblyException`:

| Error Type | Source | Details |
|------------|--------|---------|
| Lexer Errors | `smaliFlexLexer` | Invalid tokens or syntax |
| Parser Errors | `ErrorHandlingSmaliParser` | Grammar violations |
| Line-specific Errors | `errorLines` collection | Specific line numbers with issues |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:38-52](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:54-90](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:131-136]()

## Class Definition Management

The `DexFileNode` maintains a centralized registry of all classes within a DEX file and coordinates updates when individual classes are modified.

**Class Registry Structure**

```mermaid
graph TB
    subgraph "DexFileNode Class Management"
        ENTRIES_MAP["entries: Map<String, ClassDef>"]
        PATH_KEY["Key: 'com/example/MyClass'"]
        CLASS_DEF_VALUE["Value: ClassDef instance"]
        
        READ_ENTRY["readEntry(path: String)"]
        UPDATE_ENTRY["updateEntry(path, newClassDef)"]
        HAS_CLASS["hasClass(item: String)"]
    end
    
    ENTRIES_MAP --> PATH_KEY
    ENTRIES_MAP --> CLASS_DEF_VALUE
    ENTRIES_MAP --> READ_ENTRY
    ENTRIES_MAP --> UPDATE_ENTRY
    ENTRIES_MAP --> HAS_CLASS
```

**DEX Rebuilding Process**

When classes are modified, the entire DEX file must be rebuilt to maintain consistency:

```mermaid
graph LR
    subgraph "DEX Rebuild Pipeline"
        MODIFIED_CLASS["Modified ClassDef"]
        ENTRIES_MAP["entries Map Update"]
        DEX_POOL_CREATION["DexPool Creation"]
        CLASS_INTERNING["Intern All Classes"]
        MEMORY_STORE["MemoryDataStore"]
        BINARY_OUTPUT["New DEX Binary"]
    end
    
    MODIFIED_CLASS --> ENTRIES_MAP
    ENTRIES_MAP --> DEX_POOL_CREATION
    DEX_POOL_CREATION --> CLASS_INTERNING
    CLASS_INTERNING --> MEMORY_STORE
    MEMORY_STORE --> BINARY_OUTPUT
```

**Class Name Change Handling**

The system can detect and handle class name changes during editing:

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:53-85](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:92-102]()

## Integration with Editor System

DEX classes integrate seamlessly with Dalvikus's tabbed editor interface through the `SmaliTab` system.

**Tab Creation and Content Management**

```mermaid
graph TB
    subgraph "Editor Integration"
        DEX_CLASS_NODE["DexEntryClassNode"]
        CREATE_TAB["createTab()"]
        SMALI_TAB["SmaliTab"]
        CONTENT_PROVIDER["ContentProvider Interface"]
        
        GET_CONTENT["getContent() → Smali Text"]
        UPDATE_CONTENT["updateContent() → Parse & Update"]
        FILE_TYPE["getFileType() → 'smali'"]
    end
    
    DEX_CLASS_NODE --> CREATE_TAB
    CREATE_TAB --> SMALI_TAB
    DEX_CLASS_NODE --> CONTENT_PROVIDER
    CONTENT_PROVIDER --> GET_CONTENT
    CONTENT_PROVIDER --> UPDATE_CONTENT
    CONTENT_PROVIDER --> FILE_TYPE
```

**Metadata and Properties**

The DEX class nodes provide rich metadata for display in the UI:

| Property | Source | Purpose |
|----------|--------|---------|
| `METHOD_COUNT` | `getClassDef().methods.count()` | Display method statistics |
| `FIELD_COUNT` | `getClassDef().fields.count()` | Display field statistics |
| File Type | `"smali"` | Syntax highlighting and editor mode |
| Icon | `Icons.Filled.DeployedCode` | Visual representation |

**API Level Configuration**

The processing pipeline respects the configured Android API level from application settings:

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:112-128](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexEntryClassNode.kt:55-63](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/dex/DexFileNode.kt:30-31]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt)

</details>



This document covers Dalvikus's resource management system, which handles the extraction, parsing, and presentation of Android APK resources including strings, layouts, drawables, and other resource types. The system provides both programmatic access to resource metadata and a user interface for browsing and searching resources.

For information about APK file structure handling, see [File Structure Handling](#4.1). For details about the resource browsing user interface, see [Resource Browser](#2.4).

## Resource Processing Architecture

The resource management system is built around a three-layer architecture that processes APK resources from raw archive files to searchable, browsable content in the user interface.

```mermaid
graph TB
    subgraph "APK Processing Layer"
        APK["APK File Input"]
        APKTOOL["ApkTool Integration<br/>brut.androlib"]
        RESTABLE["ResTable<br/>Resource Table Manager"]
        APKINFO["ApkInfo<br/>APK Metadata"]
    end
    
    subgraph "Data Processing Layer"
        RESSPEC["ResResSpec<br/>Resource Specifications"]
        RESID["ResID<br/>Resource Identifier"]
        PKGNAME["Package Name<br/>Android Package Info"]
        RESLIST["Resource List<br/>Filtered Collections"]
    end
    
    subgraph "UI Presentation Layer"
        RESVIEW["ResourcesView<br/>Main Resource Browser"]
        LEFTPANEL["LeftPanel<br/>File Tree Integration"]
        SEARCH["Search System<br/>Resource Filtering"]
        CARDS["Resource Cards<br/>Grouped Display"]
    end
    
    %% Processing flow
    APK --> APKTOOL
    APKTOOL --> APKINFO
    APKTOOL --> RESTABLE
    RESTABLE --> RESSPEC
    RESTABLE --> RESID
    RESTABLE --> PKGNAME
    
    %% Data transformation
    RESSPEC --> RESLIST
    RESID --> RESLIST
    
    %% UI integration
    RESLIST --> RESVIEW
    RESLIST --> SEARCH
    RESVIEW --> CARDS
    LEFTPANEL --> RESVIEW
    
    %% Special handling
    LEFTPANEL -.->|"resources.arsc detection"| RESVIEW
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:1-54](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:1-299](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:119-122]()

## APK Resource Table Processing

The core resource processing is handled by the `ApkNode` class, which integrates with ApkTool's resource management system to extract and parse APK resource tables.

```mermaid
graph LR
    subgraph "ApkNode Resource Processing"
        ZIPFILE["zipFile: File<br/>APK Archive"]
        EXTFILE["ExtFile<br/>ApkTool File Wrapper"]
        APKINFO["ApkInfo<br/>APK Metadata Container"]
        RESTABLE["resTable: ResTable<br/>Resource Table Manager"]
        MAINPKG["mainPackage<br/>Primary Resource Package"]
    end
    
    subgraph "Resource Access Methods"
        GETSPECS["getResourceSpecs()<br/>List All Resources"]
        GETBYID["getResourceById(int)<br/>Lookup by ID"]
        GETPKGNAME["getAndroidPackageName()<br/>Package Name"]
    end
    
    subgraph "Resource Data Structures"
        RESRESSPEC["ResResSpec<br/>Resource Specification"]
        RESID["ResID<br/>Resource Identifier"]
        RESTYPE["ResType<br/>Resource Type Info"]
    end
    
    %% Initialization flow
    ZIPFILE --> EXTFILE
    EXTFILE --> APKINFO
    APKINFO --> RESTABLE
    RESTABLE --> MAINPKG
    
    %% Access methods
    RESTABLE --> GETSPECS
    RESTABLE --> GETBYID
    RESTABLE --> GETPKGNAME
    
    %% Data structures
    GETSPECS --> RESRESSPEC
    GETBYID --> RESRESSPEC
    RESRESSPEC --> RESID
    RESRESSPEC --> RESTYPE
```

The `ApkNode` initializes its resource table lazily during the `loadChildrenInternal()` method, loading the main package only when resources are actually accessed. Resource loading is protected with exception handling to gracefully handle corrupted or incomplete resource tables.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:21-36](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:43-52]()

## Resource Type Organization

The resource management system categorizes APK resources into predefined types with associated icons and display priorities for the user interface.

| Resource Type | Icon | Priority | Description |
|---------------|------|----------|-------------|
| `string` | TextFields | 1 | String resources and translations |
| `plurals` | FormatListNumbered | 2 | Plural string resources |
| `layout` | ViewAgenda | 3 | XML layout definitions |
| `id` | Badge | 4 | Resource identifier references |
| `raw` | InsertDriveFile | 5 | Raw asset files |
| `drawable` | Image | 6 | Drawable graphics resources |
| `color` | Palette | 7 | Color value definitions |
| `bool` | CheckBox | 8 | Boolean value resources |
| `integer` | Dialpad | 9 | Integer value resources |
| `array` | ViewList | 10 | Array type resources |

The system supports additional resource types but prioritizes the most commonly used types in the UI. Resource types are mapped to Material Design icons for consistent visual presentation.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:118-141]()

## Resource Search and Filtering System

The resource browser provides comprehensive search and filtering capabilities for exploring large resource collections.

```mermaid
graph TB
    subgraph "Search Interface"
        SEARCHBAR["SearchBar<br/>User Input"]
        SEARCHFIELD["TextFieldState<br/>Search Text"]
        SEARCHOPTIONS["SearchOptions<br/>Regex & Case Settings"]
    end
    
    subgraph "Filter Controls"
        TYPEFILTERS["FilterChip Collection<br/>Resource Type Selection"]
        ALLFILTER["'all' Filter<br/>Show All Types"]
        TYPEICONS["resourceTypesIcons<br/>Type-specific Icons"]
    end
    
    subgraph "Search Processing"
        SEARCHMATCHER["createSearchMatcher()<br/>Pattern Matching"]
        NAMEFILTER["Name Matching<br/>Resource Name Search"]
        IDFILTER["ID Matching<br/>Numeric ID Search"]
        HEXFILTER["Hex ID Matching<br/>0x Format Search"]
    end
    
    subgraph "Result Display"
        RESOURCESPECS["Filtered ResourceSpecs<br/>Matching Resources"]
        LAZYCOLUMN["LazyColumn<br/>Scrollable Results"]
        LISTITEM["ListItem<br/>Individual Resource"]
    end
    
    %% Search flow
    SEARCHBAR --> SEARCHFIELD
    SEARCHFIELD --> SEARCHOPTIONS
    SEARCHOPTIONS --> SEARCHMATCHER
    
    %% Filter flow
    TYPEFILTERS --> ALLFILTER
    TYPEFILTERS --> TYPEICONS
    
    %% Processing flow
    SEARCHMATCHER --> NAMEFILTER
    SEARCHMATCHER --> IDFILTER
    SEARCHMATCHER --> HEXFILTER
    
    %% Result flow
    NAMEFILTER --> RESOURCESPECS
    IDFILTER --> RESOURCESPECS
    HEXFILTER --> RESOURCESPECS
    RESOURCESPECS --> LAZYCOLUMN
    LAZYCOLUMN --> LISTITEM
```

The search system supports multiple matching strategies:
- **Name matching**: Searches resource names with optional regex and case sensitivity
- **ID matching**: Searches numeric resource IDs in decimal format
- **Hex matching**: Searches resource IDs in hexadecimal format using `to0xHex()` conversion

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:53-93](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:153-219]()

## Resource ID Resolution and Display

Resource identifiers are processed and displayed in a structured format that reveals the internal organization of Android resource IDs.

```mermaid
graph LR
    subgraph "Resource ID Structure"
        RESID["ResID<br/>32-bit Resource Identifier"]
        PKGID["packageId: byte<br/>Package Identifier"]
        TYPEID["type: byte<br/>Type Identifier"]  
        ENTRY["entry: short<br/>Entry Number"]
    end
    
    subgraph "Display Formatting"
        PKGHEX["Package ID<br/>%02x format"]
        TYPEHEX["Type ID<br/>%02x format"]
        ENTRYHEX["Entry Number<br/>%04x format"]
        COMBINED["Combined Display<br/>'XX YY ZZZZ'"]
    end
    
    subgraph "Additional Formats"
        DECIMAL["Decimal ID<br/>toLong().toString()"]
        HEXFULL["Full Hex<br/>to0xHex()"]
    end
    
    %% ID structure breakdown
    RESID --> PKGID
    RESID --> TYPEID
    RESID --> ENTRY
    
    %% Formatting
    PKGID --> PKGHEX
    TYPEID --> TYPEHEX
    ENTRY --> ENTRYHEX
    PKGHEX --> COMBINED
    TYPEHEX --> COMBINED
    ENTRYHEX --> COMBINED
    
    %% Alternative formats
    RESID --> DECIMAL
    RESID --> HEXFULL
```

The resource ID display format breaks down the 32-bit resource identifier into its component parts:
- **Package ID** (8 bits): Identifies the APK package containing the resource
- **Type ID** (8 bits): Identifies the resource type within the package  
- **Entry Number** (16 bits): Identifies the specific resource within the type

This structured display helps developers understand Android's internal resource identification scheme and debug resource-related issues.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:234-257](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ApkNode.kt:47-52]()

## File Tree Integration

The resource management system integrates with Dalvikus's file tree system to provide seamless navigation between file-based and resource-based views of APK contents.

```mermaid
graph TB
    subgraph "File Selection Logic"
        FILESELECTOR["TreeView onFileSelected<br/>File Node Selection"]
        NAMECHECK["name.equals('resources.arsc')<br/>Special File Detection"]
        NAVSWITCH["selectedNavItem = 'Resources'<br/>Navigation Switch"]
    end
    
    subgraph "Tree Root Management"
        UITREEROOT["uiTreeRoot: HiddenRoot<br/>Tree Root Container"]
        CHILDRENFLOW["childrenFlow<br/>Observable Children"]
        APKNODES["filterIsInstance<ApkNode><br/>APK File Nodes"]
    end
    
    subgraph "Resource Card Display"
        APKRESOURCECARDS["ApkResourceCards<br/>Resource Collection Display"]
        COLLAPSECARD["CollapseCard<br/>Per-APK Resource Groups"]
        RESOURCEGRID["LazyVerticalGrid<br/>Resource Grid Layout"]
    end
    
    %% File selection flow
    FILESELECTOR --> NAMECHECK
    NAMECHECK -->|"true"| NAVSWITCH
    
    %% Tree integration
    UITREEROOT --> CHILDRENFLOW
    CHILDRENFLOW --> APKNODES
    APKNODES --> APKRESOURCECARDS
    
    %% Display flow
    APKRESOURCECARDS --> COLLAPSECARD
    COLLAPSECARD --> RESOURCEGRID
```

When users select the `resources.arsc` file in the file tree, the system automatically switches to the Resources navigation tab rather than opening it as a regular file. This provides a more intuitive workflow for resource exploration.

The system supports multiple APK files simultaneously, displaying resources from each APK in separate collapsible cards within the resource browser interface.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/LeftPanel.kt:119-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:147-149](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/resources/ResourcesView.kt:207-216]()

---

# Page: Packaging and Deployment

# Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt)

</details>



The Packaging and Deployment system handles the final stages of APK modification and distribution, providing cryptographic signing capabilities and device deployment functionality. This system enables users to sign modified APKs with custom keystores and deploy them directly to connected Android devices through ADB integration.

For information about APK parsing and modification, see [APK Processing Engine](#4). For configuration of signing and deployment tools, see [Configuration and Settings](#6).

## System Overview

The packaging and deployment system consists of three main components: the APK signing subsystem that handles cryptographic operations, the ADB deployment subsystem that manages device communication, and the packaging UI that provides user interaction interfaces.

### Packaging System Architecture

```mermaid
graph TB
    subgraph "Packaging UI Layer"
        PackagingView["PackagingView<br/>Main Interface"]
        SignatureStatus["SignatureStatus<br/>Certificate Display"]
        SignatureSchemeSection["SignatureSchemeSection<br/>Cert Details"]
        PasswordField["PasswordField<br/>Keystore Password"]
    end
    
    subgraph "Business Logic Layer"
        PackagingViewModel["PackagingViewModel<br/>Operations Controller"]
        ApkSigner["ApkSigner<br/>Signing Operations"]
        AdbDeployer["AdbDeployer<br/>Device Deployment"]
        Keytool["Keytool<br/>Keystore Management"]
    end
    
    subgraph "External Tools Integration"
        ApkVerifier["ApkVerifier<br/>Signature Validation"]
        AndroidSDK["Android SDK<br/>zipalign + tools"]
        ADB["ADB<br/>Device Bridge"]
        Keystore["Keystore Files<br/>.jks/.p12"]
    end
    
    subgraph "Data Sources"
        ApkNode["ApkNode<br/>Target APK Files"]
        DalvikusSettings["DalvikusSettings<br/>Tool Configuration"]
        ZipFile["ZipFile<br/>APK Archive"]
    end
    
    %% UI to Business Logic
    PackagingView --> PackagingViewModel
    SignatureStatus --> ApkSigner
    PasswordField --> Keytool
    
    %% Business Logic Internal
    PackagingViewModel --> ApkSigner
    PackagingViewModel --> AdbDeployer
    PackagingViewModel --> Keytool
    
    %% External Tool Integration
    ApkSigner --> ApkVerifier
    ApkSigner --> AndroidSDK
    ApkSigner --> Keystore
    AdbDeployer --> ADB
    Keytool --> Keystore
    
    %% Data Flow
    ApkNode --> PackagingView
    DalvikusSettings --> PackagingViewModel
    ZipFile --> ApkSigner
    ZipFile --> AdbDeployer
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:1-325]()

## APK Signing System

The APK signing system provides cryptographic signing capabilities using Android's APK signature schemes. The system supports multiple signature versions (V1 through V4) and handles keystore management through the `ApkSigner` and `Keytool` classes.

### Signature Verification Pipeline

```mermaid
flowchart LR
    subgraph "Signature Verification Flow"
        ZipFile["ZipFile<br/>APK Input"]
        ApkVerifier["ApkVerifier.Result<br/>Signature Analysis"]
        SignatureSchemes["Signature Schemes<br/>V1/V2/V3/V3.1/V4/SourceStamp"]
        CertificateInfo["X509Certificate<br/>Signer Details"]
    end
    
    subgraph "UI Display Components"
        SignatureStatus["SignatureStatus<br/>Verification UI"]
        FilterChip["FilterChip<br/>Scheme Status"]
        SignatureSchemeSection["SignatureSchemeSection<br/>Certificate Details"]
    end
    
    ZipFile --> ApkVerifier
    ApkVerifier --> SignatureSchemes
    SignatureSchemes --> CertificateInfo
    
    ApkVerifier --> SignatureStatus
    SignatureSchemes --> FilterChip
    CertificateInfo --> SignatureSchemeSection
```

The signature verification process is implemented in the `SignatureStatus` composable, which uses `ApkVerifier.Result` to analyze APK signatures. The system displays verification status for each signature scheme through `FilterChip` components and presents detailed certificate information via `SignatureSchemeSection`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:201-286](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:288-325]()

### Keystore Management

| Component | Function | Implementation |
|-----------|----------|----------------|
| `keystorePasswordField` | Secure password input | CharArray-based storage for security |
| `getKeystoreInfo()` | Keystore validation | Checks file path and alias configuration |
| `Keytool.createKeystore()` | New keystore creation | Generates signing certificates |
| `PasswordField` | UI password component | Toggleable visibility with validation |

The keystore system manages signing credentials through settings integration. Users configure keystore files and aliases through the settings system, while passwords are handled through secure `CharArray` storage to prevent memory exposure.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:72-112](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:94-132]()

## ADB Deployment

The ADB deployment system enables direct installation of signed APKs to connected Android devices. The `AdbDeployer` class handles device communication and package management operations.

### Deployment Process

```mermaid
sequenceDiagram
    participant UI as "PackagingView"
    participant VM as "PackagingViewModel"
    participant ADB as "AdbDeployer"
    participant Device as "Android Device"
    
    UI->>VM: Deploy Button Click
    UI->>UI: Set loadingApk state
    VM->>ADB: deployApk(apk, packageName)
    ADB->>Device: ADB install command
    Device-->>ADB: Installation result
    ADB-->>VM: Success/failure callback
    VM-->>UI: Update loading state
    VM-->>UI: Show success snackbar
```

The deployment process begins when users click the deploy button in the `PackagingView`. The system extracts the package name from the `ApkNode` through `getAndroidPackageName()` and passes both the APK file and package identifier to the `AdbDeployer`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:161-179]()

## Packaging User Interface

The packaging UI is organized around collapsible cards that group related functionality. The main interface displays signature settings and individual APK management sections.

### UI Component Structure

```mermaid
graph TB
    subgraph "Main Layout - PackagingView"
        LazyVerticalGrid["LazyVerticalGrid<br/>Adaptive Grid Layout"]
        SignatureCard["CollapseCard<br/>Signature Settings"]
        ApkCards["CollapseCard[]<br/>Per-APK Management"]
    end
    
    subgraph "Signature Settings Card"
        KeystoreFile["SettingRow<br/>keystore_file"]
        KeyAlias["SettingRow<br/>key_alias"]
        PasswordInput["PasswordField<br/>keystorePasswordField"]
        CreateButton["TextButton<br/>Create Keystore"]
    end
    
    subgraph "APK Management Cards"
        SignatureStatusComp["SignatureStatus<br/>Verification Display"]
        SignButton["TextButton<br/>Sign APK"]
        DeployButton["TextButton<br/>Deploy APK"]
        LoadingIndicator["CircularProgressIndicator<br/>Operation Status"]
    end
    
    LazyVerticalGrid --> SignatureCard
    LazyVerticalGrid --> ApkCards
    
    SignatureCard --> KeystoreFile
    SignatureCard --> KeyAlias
    SignatureCard --> PasswordInput
    SignatureCard --> CreateButton
    
    ApkCards --> SignatureStatusComp
    ApkCards --> SignButton
    ApkCards --> DeployButton
    ApkCards --> LoadingIndicator
```

The interface uses `CollapseCard` components to organize functionality into expandable sections. Each APK loaded in the application gets its own management card with signing and deployment controls.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:36-198](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:32-79]()

### Certificate Information Display

The certificate display system presents detailed cryptographic information about APK signers. The `SignatureSchemeSection` component renders certificate subjects, issuers, and SHA-256 fingerprints in selectable text containers.

| Display Element | Data Source | Format |
|----------------|-------------|---------|
| Signer Index | Certificate array position | "Signer #N" |
| Subject DN | `X509Certificate.subjectX500Principal` | Distinguished Name string |
| Issuer DN | `X509Certificate.issuerX500Principal` | Distinguished Name string |
| SHA-256 Fingerprint | `cert.encoded.sha256Fingerprint()` | Hexadecimal hash |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:288-325]()

## Integration with External Tools

The packaging system integrates with several external Android development tools through wrapper classes and configuration settings.

### Tool Dependencies

```mermaid
graph LR
    subgraph "Dalvikus Components"
        ApkSigner["ApkSigner<br/>Signing Wrapper"]
        AdbDeployer["AdbDeployer<br/>Deployment Wrapper"]
        AndroidSDKIntegration["Tool Locator<br/>Path Resolution"]
    end
    
    subgraph "Android SDK Tools"
        zipalign["zipalign<br/>Archive Alignment"]
        adb["adb<br/>Device Bridge"]
        apksigner["apksigner<br/>Official Signer"]
    end
    
    subgraph "Java Cryptography"
        ApkVerifierLib["apksig Library<br/>Google's APK Verifier"]
        KeystoreAPI["Java Keystore API<br/>Certificate Management"]
    end
    
    ApkSigner --> zipalign
    ApkSigner --> apksigner
    ApkSigner --> ApkVerifierLib
    
    AdbDeployer --> adb
    
    AndroidSDKIntegration --> zipalign
    AndroidSDKIntegration --> adb
    AndroidSDKIntegration --> apksigner
    
    ApkSigner --> KeystoreAPI
```

The system locates Android SDK tools through the settings system and provides fallback mechanisms for tool discovery. Configuration paths are managed through `DalvikusSettings` with automatic tool location capabilities.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:18-35]()

---

# Page: APK Signing System

# APK Signing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt)

</details>



This document covers the cryptographic signing system for Android APK files within Dalvikus. The signing system ensures APK integrity and authenticity through digital signatures, handles keystore management, and integrates zipalign optimization. For information about APK deployment to devices, see [ADB Deployment](#5.2). For the user interface components related to signing operations, see [Packaging User Interface](#5.3).

## System Architecture

The APK signing system consists of three primary components that work together to provide complete signing functionality, from keystore creation through final APK verification.

### Core Signing Architecture

```mermaid
graph TB
    subgraph "Signing Pipeline"
        INPUT["APK Input File"]
        ZIPALIGN["ZipAlign Process"]
        SIGNING["ApkSigner.signApk()"]
        VERIFY["ApkSigner.checkSignature()"]
        OUTPUT["Signed APK Output"]
    end
    
    subgraph "Keystore Management"
        KEYTOOL["Keytool.createKeystore()"]
        KEYSTORE_FILE["Keystore File (.jks)"]
        KEYSTORE_INFO["KeystoreInfo"]
    end
    
    subgraph "External Tools Integration"
        ZIPALIGN_TOOL["zipalign executable"]
        ADB_TOOL["adb executable"]
        ANDROID_SDK["Android SDK Tools"]
    end
    
    subgraph "Settings Integration"
        DALVIKUS_SETTINGS["dalvikusSettings"]
        ZIPALIGN_PATH["zipalign_path"]
        ADB_PATH["adb_path"]
        KEYSTORE_CONFIG["keystore_file, key_alias"]
    end
    
    INPUT --> ZIPALIGN
    ZIPALIGN --> SIGNING
    SIGNING --> VERIFY
    VERIFY --> OUTPUT
    
    KEYTOOL --> KEYSTORE_FILE
    KEYSTORE_FILE --> KEYSTORE_INFO
    KEYSTORE_INFO --> SIGNING
    
    ZIPALIGN_TOOL --> ZIPALIGN
    DALVIKUS_SETTINGS --> ZIPALIGN_PATH
    DALVIKUS_SETTINGS --> KEYSTORE_CONFIG
    ZIPALIGN_PATH --> ZIPALIGN_TOOL
    KEYSTORE_CONFIG --> KEYSTORE_INFO
```

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:1-143, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt:1-84*

### Class Relationships and Data Flow

```mermaid
graph LR
    subgraph "Core Classes"
        APKSIGNER["ApkSigner"]
        KEYTOOL["Keytool"]
        ADBDEPLOYER["AdbDeployer"]
    end
    
    subgraph "Data Structures"
        KEYSTOREINFO["KeystoreInfo"]
        APKVERIFIERRESULT["ApkVerifier.Result"]
    end
    
    subgraph "External Libraries"
        APKSIG_LIB["com.android.apksig.ApkSigner"]
        APKVERIFIER_LIB["com.android.apksig.ApkVerifier"]
        KEYCONFIG["com.android.apksig.KeyConfig"]
    end
    
    subgraph "System Integration"
        SNACKBARMANAGER["SnackbarManager"]
        DALVIKUS_SETTINGS["dalvikusSettings"]
        ZIPNODE["ZipNode"]
    end
    
    APKSIGNER --> APKSIG_LIB
    APKSIGNER --> APKVERIFIER_LIB
    APKSIGNER --> KEYCONFIG
    APKSIGNER --> SNACKBARMANAGER
    
    KEYTOOL --> SNACKBARMANAGER
    KEYTOOL --> DALVIKUS_SETTINGS
    
    KEYSTOREINFO --> APKSIGNER
    APKVERIFIER_LIB --> APKVERIFIERRESULT
    
    APKSIGNER --> DALVIKUS_SETTINGS
    ADBDEPLOYER --> DALVIKUS_SETTINGS
    
    ZIPNODE --> APKSIGNER
```

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:17-17, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt:8-8, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:19-19*

## ApkSigner Class

The `ApkSigner` class serves as the primary interface for APK signing operations, providing both signing and verification capabilities through the Android `apksig` library.

### Constructor and Dependencies

The `ApkSigner` class requires a `SnackbarManager` for user feedback during signing operations:

| Component | Type | Purpose |
|-----------|------|---------|
| `snackbarManager` | `SnackbarManager` | User notification system for errors and status messages |

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:17-17*

### Signature Verification

The `checkSignature` method verifies existing APK signatures using `ApkVerifier`:

```mermaid
graph TB
    subgraph "Signature Verification Flow"
        APK_FILE["APK File Input"]
        VERIFIER_BUILDER["ApkVerifier.Builder(apk)"]
        VERIFIER["verifier.verify()"]
        RESULT["ApkVerifier.Result"]
        SUCCESS_CHECK["result.isVerified"]
        ERROR_LOG["Logger.e() + snackbarManager.showError()"]
    end
    
    APK_FILE --> VERIFIER_BUILDER
    VERIFIER_BUILDER --> VERIFIER
    VERIFIER --> RESULT
    RESULT --> SUCCESS_CHECK
    VERIFIER --> ERROR_LOG
```

The method returns an `ApkVerifier.Result` object containing verification status and any errors encountered.

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:18-29*

### APK Signing Process

The `signApk` method implements the complete signing workflow:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `keystoreInfo` | `KeystoreInfo` | Contains keystore file, alias, and password |
| `outputApk` | `File` | Final signed APK destination |
| `apk` | `File` | Input APK to be signed |
| `onFinish` | `(Boolean) -> Unit` | Callback indicating success/failure |

#### Signing Workflow Steps

1. **Keystore Loading**: Loads JKS keystore using `KeyStore.getInstance("JKS")`
2. **Key Extraction**: Retrieves private key and certificate chain
3. **ZipAlign**: Calls `zipAlignIfNeeded()` for optimization
4. **Signing Configuration**: Creates `ApkSigner.Builder` with V1, V2, and V3 signing enabled
5. **Signing Execution**: Performs actual signing operation
6. **Verification**: Validates the signed APK
7. **Output**: Copies signed APK to final destination

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:31-95*

### ZipAlign Integration

The `zipAlignIfNeeded` method optimizes APK files before signing:

```mermaid
graph TB
    subgraph "ZipAlign Process"
        APK_INPUT["Input APK"]
        SETTINGS_CHECK["dalvikusSettings['zipalign_path']"]
        EXECUTABLE_CHECK["zipAlignPath.exists() && canExecute()"]
        TEMP_FILE["File.createTempFile('aligned', '.apk')"]
        COMMAND["ProcessBuilder zipalign command"]
        COPY_BACK["alignedApk.copyTo(apk)"]
        CLEANUP["alignedApk.delete()"]
        ERROR_HANDLER["Logger.e() + snackbarManager.showError()"]
    end
    
    APK_INPUT --> SETTINGS_CHECK
    SETTINGS_CHECK --> EXECUTABLE_CHECK
    EXECUTABLE_CHECK --> TEMP_FILE
    TEMP_FILE --> COMMAND
    COMMAND --> COPY_BACK
    COPY_BACK --> CLEANUP
    COMMAND --> ERROR_HANDLER
```

The zipalign command uses parameters: `-v -f 4 <input_apk> <output_apk>`

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:98-137*

## Keystore Management

The `Keytool` class handles keystore creation through the Java `keytool` command-line utility.

### Keystore Creation Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-keyalg` | `RSA` | Key algorithm |
| `-keysize` | `2048` | Key size in bits |
| `-validity` | `10000` | Validity period in days |
| `-storetype` | `PKCS12` | Keystore format |
| `-dname` | `CN=dalvikus` (default) | Distinguished name |

### Keytool Availability Check

The `isKeytoolAvailable` method verifies that the `keytool` command is accessible in the system PATH by executing `keytool --help` and checking for exit code 0.

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt:9-83*

## ZipNode Integration

The `ZipNode` class provides the foundation for APK file manipulation that precedes signing operations:

### APK-Specific Entry Handling

Special handling for APK entries during rebuild operations:

| Entry Type | Method | Purpose |
|------------|--------|---------|
| `resources.arsc` | `STORED` | Uncompressed storage |
| `lib/*.so` | `STORED` | Native libraries uncompressed |
| Other files | `DEFLATED` (default) | Standard compression |

The `rebuild` method in `ZipNode` ensures proper entry storage methods and CRC32 calculation for STORED entries, which is essential for APK integrity before signing.

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt:71-95*

## Settings Integration

The signing system integrates with Dalvikus settings for tool configuration:

### Required Settings Keys

| Setting Key | Type | Purpose |
|-------------|------|---------|
| `zipalign_path` | `File` | Path to zipalign executable |
| `adb_path` | `File` | Path to ADB executable (for deployment) |
| `keystore_file` | `File` | Keystore file location |
| `key_alias` | `String` | Key alias within keystore |

Settings are accessed through the global `dalvikusSettings` object using bracket notation.

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:99-99, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt:18-28*

## Error Handling and Feedback

### Exception Types and Handling

| Exception Type | Context | Handling |
|----------------|---------|----------|
| `IllegalStateException` | Missing tool paths, unexecutable files | User notification via snackbar |
| `IllegalArgumentException` | Invalid keystore data, missing certificates | Error logging and user feedback |
| `TimeoutCancellationException` | ZipAlign timeout (10s limit) | Graceful timeout handling |
| `RuntimeException` | ZipAlign process failures | Error propagation with output |

### User Feedback System

All signing operations provide user feedback through the `SnackbarManager`:
- Success messages for completed operations
- Error details for failed operations  
- Progress indicators for long-running tasks
- Validation messages for configuration issues

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:25-27, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:90-94, composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt:63-66*

## Utility Functions

### SHA-256 Fingerprint Calculation

The `sha256Fingerprint` extension function provides certificate fingerprint calculation:

```kotlin
fun ByteArray.sha256Fingerprint(): String
```

Returns a colon-separated hexadecimal representation of the SHA-256 hash, commonly used for certificate verification and debugging.

*Sources: composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt:140-143*

---

# Page: ADB Deployment

# ADB Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/ApkSigner.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/Keytool.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tree/archive/ZipNode.kt)

</details>



This document covers the Android Debug Bridge (ADB) integration system that enables deployment and testing of modified APK files on connected Android devices. The ADB deployment functionality provides automated installation, device detection, and application launching capabilities.

For APK signing operations that typically precede deployment, see [APK Signing System](#5.1). For the user interface components that control deployment operations, see [Packaging User Interface](#5.3).

## Core Architecture

The ADB deployment system is implemented through the `AdbDeployer` class, which provides a high-level interface for device communication and APK installation operations. The system integrates with Android's ddmlib library to communicate with connected devices through the ADB protocol.

```mermaid
graph TB
    subgraph "ADB Deployment System"
        AdbDeployer["AdbDeployer<br/>Main deployment controller"]
        AndroidDebugBridge["AndroidDebugBridge<br/>ddmlib ADB interface"]
        IDevice["IDevice[]<br/>Connected device instances"]
    end
    
    subgraph "External Dependencies"
        ADB_EXECUTABLE["adb executable<br/>Android SDK tool"]
        CONNECTED_DEVICES["Connected Devices<br/>Physical/Emulator devices"]
        APK_FILE["APK File<br/>Application package"]
    end
    
    subgraph "Configuration System"
        SETTINGS["dalvikusSettings<br/>Configuration store"]
        ADB_PATH["adb_path setting<br/>Executable location"]
    end
    
    subgraph "User Feedback"
        SNACKBAR["SnackbarManager<br/>User notifications"]
    end
    
    AdbDeployer --> AndroidDebugBridge
    AndroidDebugBridge --> IDevice
    AndroidDebugBridge --> ADB_EXECUTABLE
    IDevice --> CONNECTED_DEVICES
    AdbDeployer --> APK_FILE
    AdbDeployer --> SETTINGS
    SETTINGS --> ADB_PATH
    AdbDeployer --> SNACKBAR
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:1-121]()

## Deployment Workflow

The deployment process follows a structured pipeline that handles device detection, connection establishment, APK installation, and optional application launching. The entire workflow is implemented as a suspending function with proper error handling and timeout management.

### Deployment Process Flow

```mermaid
flowchart TD
    START["deployApk() called"]
    INIT["initializeAdbBridge()<br/>Create ADB connection"]
    WAIT["waitForConnection()<br/>Poll for device list"]
    CHECK_DEVICES["Check connected devices"]
    NOTIFY["notifyDevicesFound()<br/>Show device list to user"]
    INSTALL["installApkOnDevices()<br/>Install on all devices"]
    LAUNCH["launchAppOnDevices()<br/>Start application"]
    SUCCESS["onFinish(true)"]
    ERROR["onFinish(false)"]
    CLEANUP["cleanupAdbBridge()"]
    
    START --> INIT
    INIT --> WAIT
    WAIT --> CHECK_DEVICES
    CHECK_DEVICES -->|"devices.isEmpty()"| ERROR
    CHECK_DEVICES -->|"devices found"| NOTIFY
    NOTIFY --> INSTALL
    INSTALL --> LAUNCH
    LAUNCH --> SUCCESS
    INSTALL -->|"InstallException"| ERROR
    SUCCESS --> CLEANUP
    ERROR --> CLEANUP
    
    INIT -->|"ADB path not found"| ERROR
    WAIT -->|"Timeout after 10s"| ERROR
    INSTALL -->|"Timeout after 15s"| ERROR
    LAUNCH -->|"Timeout after 5s"| SUCCESS
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:21-57]()

### Device Detection and Connection

The system implements a polling mechanism to detect connected Android devices with configurable timeouts and retry logic.

| Operation | Timeout | Retry Logic | Error Handling |
|-----------|---------|-------------|----------------|
| ADB Bridge Creation | 10 seconds | Single attempt | Throws `IllegalStateException` |
| Device Connection Wait | 10 seconds | 20 attempts (500ms intervals) | Returns boolean status |
| APK Installation | 15 seconds per device | Single attempt per device | `InstallException` handling |
| App Launch | 5 seconds per device | Single attempt per device | Non-fatal errors logged |

The connection detection logic is implemented in `waitForConnection()` which polls the bridge status:

```mermaid
graph LR
    subgraph "Connection Detection Loop"
        POLL["Poll bridge status<br/>20 iterations max"]
        CHECK["Check conditions:<br/>bridge.isConnected &&<br/>bridge.hasInitialDeviceList() &&<br/>bridge.devices.isNotEmpty()"]
        DELAY["delay(500ms)"]
        SUCCESS["Return true"]
        TIMEOUT["Return false"]
    end
    
    POLL --> CHECK
    CHECK -->|"All conditions met"| SUCCESS
    CHECK -->|"Conditions not met"| DELAY
    DELAY --> POLL
    POLL -->|"20 iterations exceeded"| TIMEOUT
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:73-79]()

## Installation and Launch Operations

The deployment system supports installation on multiple devices simultaneously and provides optional application launching functionality.

### APK Installation Process

The `installApkOnDevices()` function handles APK installation across all connected devices with specific error handling for common ADB scenarios:

- **Standard Installation**: Uses `IDevice.installPackage()` with forced reinstall enabled
- **User Confirmation Handling**: Detects when device requires user approval and provides appropriate feedback
- **Device Offline Detection**: Distinguishes between offline devices and other ADB command failures

### Application Launching

Post-installation app launching is implemented through the Android monkey tool, which simulates user interaction to start applications:

```mermaid
sequenceDiagram
    participant AD as AdbDeployer
    participant ID as IDevice
    participant DEVICE as Android Device
    participant MONKEY as Monkey Tool
    
    AD->>ID: executeShellCommand()
    Note over AD,ID: "monkey -p $packageName -c android.intent.category.LAUNCHER 1"
    ID->>DEVICE: Send shell command
    DEVICE->>MONKEY: Execute monkey tool
    MONKEY->>DEVICE: Launch app with LAUNCHER intent
    DEVICE->>ID: Command result
    ID->>AD: Execution complete
    
    Note over AD: Non-fatal errors logged<br/>but don't fail deployment
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:103-114]()

## Error Handling and Timeouts

The ADB deployment system implements comprehensive error handling with specific timeout values and user feedback mechanisms.

### Timeout Configuration

| Operation | Timeout Duration | Behavior on Timeout |
|-----------|------------------|-------------------|
| ADB Bridge Initialization | 10,000ms | Hard failure with cleanup |
| Device Connection Polling | 10,000ms total | Graceful fallback to error state |
| APK Installation | 15,000ms per device | Per-device error logging |
| Application Launch | 5,000ms per device | Non-fatal, continues deployment |

### Exception Handling Strategy

The system uses a hierarchical approach to exception handling:

1. **Critical Failures**: ADB path missing, bridge creation failure
2. **Recoverable Errors**: Device offline, user confirmation required
3. **Non-Fatal Errors**: App launch failures, individual device communication issues

```mermaid
graph TB
    subgraph "Exception Handling Hierarchy"
        CRITICAL["Critical Failures<br/>IllegalStateException<br/>• ADB path not set<br/>• ADB not executable<br/>• Bridge creation failed"]
        RECOVERABLE["Recoverable Errors<br/>InstallException<br/>• Device requires confirmation<br/>• Permission denied"]
        NONFATAL["Non-Fatal Errors<br/>Launch failures<br/>• App not found<br/>• Launch timeout"]
    end
    
    subgraph "Response Actions"
        STOP["Stop deployment<br/>onFinish(false)"]
        CONTINUE["Continue with warning<br/>Show user message"]
        LOG["Log and proceed<br/>Non-blocking error"]
    end
    
    CRITICAL --> STOP
    RECOVERABLE --> CONTINUE
    NONFATAL --> LOG
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:46-56](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:92-99]()

## Settings Integration

The ADB deployment system integrates with Dalvikus's configuration system through the `dalvikusSettings` store to locate the ADB executable.

### Required Configuration

The deployment system requires the following setting to be configured:

| Setting Key | Type | Purpose | Validation |
|------------|------|---------|------------|
| `adb_path` | `File` | Path to ADB executable | Must exist and be executable |

### Configuration Validation

The system performs runtime validation of the ADB executable configuration:

```kotlin
val adbExecutable = dalvikusSettings["adb_path"] as? File
    ?: throw IllegalStateException("ADB path is not set in settings.")

if (!adbExecutable.exists() || !adbExecutable.canExecute()) {
    throw IllegalStateException("ADB executable not found or not executable: ${adbExecutable.absolutePath}.")
}
```

This validation ensures that deployment operations fail fast with clear error messages when configuration is missing or invalid, rather than failing during device communication attempts.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/AdbDeployer.kt:62-67]()

---

# Page: Packaging User Interface

# Packaging User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/settings/SettingsView.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt)

</details>



The Packaging User Interface provides the graphical interface for APK signing, signature verification, keystore management, and deployment operations within Dalvikus. This interface allows users to configure signing credentials, verify existing APK signatures, sign modified APKs, and deploy them to connected Android devices.

For the underlying APK signing cryptographic operations, see [APK Signing System](#5.1). For ADB deployment functionality, see [ADB Deployment](#5.2). For persistent keystore configuration storage, see [Settings Management](#6.1).

## UI Component Architecture

The packaging interface is built using Compose Multiplatform with a card-based layout that organizes different packaging operations into collapsible sections.

```mermaid
graph TB
    subgraph "PackagingView Component"
        MAIN["PackagingView()"]
        GRID["LazyVerticalGrid"]
        SCROLL["VerticalScrollbar"]
    end
    
    subgraph "Card Components"
        KEYSTORE_CARD["Signature Settings Card"]
        APK_CARDS["APK Cards (Dynamic)"]
    end
    
    subgraph "Keystore Configuration"
        KEYSTORE_FILE["Keystore File Setting"]
        KEY_ALIAS["Key Alias Setting"] 
        PASSWORD_FIELD["PasswordField"]
        CREATE_BTN["Create Keystore Button"]
    end
    
    subgraph "APK Operations"
        SIG_STATUS["SignatureStatus Component"]
        SIGN_BTN["Sign Button"]
        DEPLOY_BTN["Deploy Button"]
        PROGRESS["CircularProgressIndicator"]
    end
    
    subgraph "Signature Verification UI"
        SCHEME_CHIPS["FilterChip (V1-V4, SourceStamp)"]
        ERROR_DISPLAY["Error Messages"]
        CERT_DETAILS["SignatureSchemeSection"]
    end
    
    MAIN --> GRID
    MAIN --> SCROLL
    GRID --> KEYSTORE_CARD
    GRID --> APK_CARDS
    
    KEYSTORE_CARD --> KEYSTORE_FILE
    KEYSTORE_CARD --> KEY_ALIAS
    KEYSTORE_CARD --> PASSWORD_FIELD
    KEYSTORE_CARD --> CREATE_BTN
    
    APK_CARDS --> SIG_STATUS
    APK_CARDS --> SIGN_BTN
    APK_CARDS --> DEPLOY_BTN
    APK_CARDS --> PROGRESS
    
    SIG_STATUS --> SCHEME_CHIPS
    SIG_STATUS --> ERROR_DISPLAY
    SIG_STATUS --> CERT_DETAILS
```

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:36-198]()

## Main Layout Structure

The `PackagingView` uses a responsive grid layout that adapts to different screen sizes. The interface displays keystore configuration settings and dynamically generates cards for each loaded APK file.

| Component | Purpose | Layout Properties |
|-----------|---------|------------------|
| `LazyVerticalGrid` | Main container | Adaptive columns, 600dp max width |
| `CollapseCard` | Expandable sections | Collapsible with icons and titles |
| `VerticalScrollbar` | Navigation | Right-aligned scrolling |

The grid uses `GridCells.Adaptive(minSize = CollapseCardMaxWidth)` where `CollapseCardMaxWidth` is defined as 600dp, ensuring optimal readability across different screen sizes.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:54-65](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:30]()

## Keystore Configuration Interface

The signature settings card provides configuration for keystore credentials used in APK signing operations.

```mermaid
graph LR
    subgraph "Signature Settings Card"
        KEYSTORE_SETTING["keystore_file Setting"]
        ALIAS_SETTING["key_alias Setting"]
        PASSWORD_INPUT["PasswordField Component"]
        CREATE_ACTION["Create Keystore Button"]
    end
    
    subgraph "Backend Integration"
        SETTINGS["dalvikusSettings"]
        KEYTOOL["packagingViewModel.keytool"]
        KEYSTORE_INFO["getKeystoreInfo()"]
    end
    
    KEYSTORE_SETTING --> SETTINGS
    ALIAS_SETTING --> SETTINGS
    PASSWORD_INPUT --> KEYSTORE_INFO
    CREATE_ACTION --> KEYTOOL
    KEYSTORE_INFO --> CREATE_ACTION
```

The password field includes validation requiring a minimum of 6 characters and uses a secure `PasswordField` component with visibility toggle functionality. The create keystore button is only enabled when password requirements are met and becomes visible when no valid keystore is detected.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:66-112](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/UICommons.kt:94-132]()

## APK Signature Verification Display

Each APK gets its own card showing comprehensive signature verification status through the `SignatureStatus` component.

```mermaid
graph TB
    subgraph "SignatureStatus Component"
        VERIFY_CALL["packagingViewModel.apkSigner.checkSignature()"]
        RESULT_STATE["ApkVerifier.Result State"]
    end
    
    subgraph "Verification Results UI"
        SCHEME_CHIPS["FilterChip Array"]
        ERROR_SECTION["Error Messages"]
        CERT_SECTIONS["Certificate Details"]
    end
    
    subgraph "Signature Schemes"
        V1["V1 Scheme"]
        V2["V2 Scheme"] 
        V3["V3 Scheme"]
        V31["V3.1 Scheme"]
        V4["V4 Scheme"]
        SOURCE_STAMP["SourceStamp"]
    end
    
    VERIFY_CALL --> RESULT_STATE
    RESULT_STATE --> SCHEME_CHIPS
    RESULT_STATE --> ERROR_SECTION
    RESULT_STATE --> CERT_SECTIONS
    
    SCHEME_CHIPS --> V1
    SCHEME_CHIPS --> V2
    SCHEME_CHIPS --> V3
    SCHEME_CHIPS --> V31
    SCHEME_CHIPS --> V4
    SCHEME_CHIPS --> SOURCE_STAMP
```

The verification display shows:
- **Scheme Validity**: FilterChips indicating which Android signature schemes (V1-V4, SourceStamp) are verified
- **Error Display**: Any signature verification errors with selectable text
- **Certificate Details**: Subject, issuer, and SHA256 fingerprint for each signing certificate

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:201-286](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:288-325]()

## Action Buttons and Operations

Each APK card provides action buttons for signing and deployment operations with loading state management.

```mermaid
graph LR
    subgraph "APK Actions"
        SIGN_BTN["Sign Button"]
        DEPLOY_BTN["Deploy Button"]
        LOADING["CircularProgressIndicator"]
    end
    
    subgraph "Backend Operations"
        APK_SIGNER["packagingViewModel.apkSigner.signApk()"]
        ADB_DEPLOYER["packagingViewModel.adbDeployer.deployApk()"]
    end
    
    subgraph "State Management"
        LOADING_STATE["loadingApk MutableState"]
        SNACKBAR["LocalSnackbarManager"]
        COROUTINE["Coroutine Scope"]
    end
    
    SIGN_BTN --> APK_SIGNER
    DEPLOY_BTN --> ADB_DEPLOYER
    LOADING_STATE --> LOADING
    APK_SIGNER --> SNACKBAR
    ADB_DEPLOYER --> SNACKBAR
    COROUTINE --> APK_SIGNER
    COROUTINE --> ADB_DEPLOYER
```

The action system includes:
- **Loading States**: `CircularProgressIndicator` replaces buttons during operations
- **Error Handling**: Operations use `crtExHandler` for exception management  
- **Success Feedback**: `snackbarManager.showSuccess()` provides user confirmation
- **APK Package Resolution**: Deployment extracts package name via `apk.getAndroidPackageName()`

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:133-181]()

## Integration with Core Systems

The packaging UI integrates with several backend systems through the `PackagingViewModel`:

| System Integration | Interface | Purpose |
|-------------------|-----------|---------|
| Settings System | `dalvikusSettings` | Keystore file and alias configuration |
| File Tree | `uiTreeRoot.childrenFlow` | APK file discovery and filtering |
| APK Signing | `packagingViewModel.apkSigner` | Signature verification and signing |
| ADB Deployment | `packagingViewModel.adbDeployer` | Device deployment operations |
| Keystore Management | `packagingViewModel.keytool` | Keystore creation and validation |

The UI maintains reactive state through Compose state management, automatically updating signature status when APK files are modified and providing real-time feedback during long-running operations.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:40-51](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/packaging/PackagingView.kt:209-213]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt)

</details>



The Configuration and Settings system manages persistent application preferences, user customization options, and tool configurations in Dalvikus. This system provides type-safe settings management with categorized organization and a Compose-based user interface for configuration modification.

For information about visual theming and styling configuration, see [Themes and Visual Styling](#6.2). For build-time configuration and dependency management, see [Build Configuration](#7.1).

## Settings Management Architecture

The settings system is built around a centralized configuration manager that coordinates persistent storage, type validation, and UI integration across the application.

### Core Settings Architecture

```mermaid
graph TB
    subgraph "Settings Management Core"
        DS["DalvikusSettings"]
        PS["PreferencesSettings"]
        PREFS["Java Preferences"]
    end
    
    subgraph "Setting Types"
        IS["IntSetting"]
        BS["BooleanSetting"]
        SS["StringSetting"]
        SOS["StringOptionSetting"] 
        FS["FileSetting"]
    end
    
    subgraph "Categories"
        GENERAL["SettingsCategory.GENERAL"]
        EDITOR["SettingsCategory.EDITOR"]
        SMALI["SettingsCategory.SMALI"]
        DECOMPILER["SettingsCategory.DECOMPILER"]
        SIGNING["SettingsCategory.SIGNING"]
    end
    
    subgraph "External Integration"
        ATL["AndroidToolsLocator"]
        OPCODES["Smali Opcodes"]
        JADX["JADX Library"]
        CFR["CFR Library"]
    end
    
    DS --> PS
    PS --> PREFS
    DS --> IS
    DS --> BS
    DS --> SS
    DS --> SOS
    DS --> FS
    
    IS --> GENERAL
    IS --> EDITOR
    IS --> SMALI
    BS --> GENERAL
    BS --> DECOMPILER
    SOS --> GENERAL
    SOS --> DECOMPILER
    FS --> SIGNING
    SS --> SIGNING
    
    DS --> ATL
    DS --> OPCODES
    DS --> JADX
    DS --> CFR
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:15-167](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:39-45]()

The `DalvikusSettings` class serves as the central configuration manager, implementing a settings list pattern where each setting is represented by a strongly-typed `Setting<T>` instance. The system uses the multiplatform-settings library via `PreferencesSettings` to provide cross-platform persistence backed by Java Preferences.

## Setting Types and Categories

Dalvikus implements five distinct setting types, each providing specialized validation and UI components for different data types.

### Setting Type Implementation

| Setting Type | Purpose | Validation | UI Component |
|-------------|---------|------------|--------------|
| `IntSetting` | Numeric values with bounds | Min/max constraints with step increments | Number field with +/- buttons |
| `BooleanSetting` | Binary configuration flags | None required | Switch toggle |
| `StringSetting` | Text input with pattern validation | Regex pattern matching | Text field with error display |
| `StringOptionSetting` | Selection from predefined options | Option key validation | Dropdown menu |
| `FileSetting` | File path configuration | File existence and extension checks | Path field with file picker |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:64-344]()

### Settings Categories and Configuration Options

```mermaid
graph LR
    subgraph "GENERAL Category"
        GPS["theme_palette_style<br/>PaletteStyle selection"]
        CFU["check_for_updates<br/>boolean flag"]
    end
    
    subgraph "EDITOR Category" 
        FS["font_size<br/>8-30sp range"]
        MFS["max_file_size<br/>0-1024kB limit"]
    end
    
    subgraph "SMALI Category"
        API["api_level<br/>1-34 range<br/>Opcodes.getDefault()"]
    end
    
    subgraph "DECOMPILER Category"
        DI["decompiler_implementation<br/>jadx/cfr/vineflower"]
        DV["decompiler_verbose<br/>boolean flag"]
    end
    
    subgraph "SIGNING Category"
        AP["adb_path<br/>Android ADB executable"]
        ZP["zipalign_path<br/>zipalign executable"]
        KF["keystore_file<br/>keystore/p12/pfx files"]
        KA["key_alias<br/>alphanumeric string"]
    end
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:21-113]()

The system organizes settings into five logical categories, each represented by `SettingsCategory` enum values with associated icons and localized names. The SIGNING category demonstrates integration with external Android development tools through automatic tool discovery via `AndroidToolsLocator`.

## Configuration Storage and Access

The settings system provides type-safe access patterns and automatic persistence management through a centralized API.

### Settings Access and Persistence

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant DS as "DalvikusSettings"
    participant SETTING as "Setting<T>"
    participant PS as "PreferencesSettings"
    participant PREFS as "Java Preferences"
    
    APP->>DS: get<T>(key)
    DS->>SETTING: find setting by key
    SETTING-->>DS: return typed value
    DS-->>APP: return T value
    
    Note over APP,PREFS: Save Operation
    APP->>DS: saveAll()
    DS->>SETTING: save(settings)
    SETTING->>PS: putT(key, value)
    PS->>PREFS: store preference
    
    Note over APP,PREFS: Load Operation  
    APP->>DS: loadAll()
    DS->>SETTING: load(settings)
    SETTING->>PS: getT(key, default)
    PS->>PREFS: retrieve preference
    PREFS-->>PS: stored value
    PS-->>SETTING: typed value
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:120-147]()

The `DalvikusSettings` class provides a generic `get<T>(key)` operator that performs runtime type checking and returns strongly-typed values. Settings persistence occurs through the `saveAll()` and `loadAll()` methods, which delegate to individual setting instances for type-specific serialization.

## User Interface Integration

The settings system includes comprehensive UI components built with Compose, providing immediate feedback and validation for configuration changes.

### Settings UI Architecture

```mermaid
graph TB
    subgraph "Settings View Components"
        SV["Settings View"]
        SC["Settings Category Tabs"]
        SE["Setting Editors"]
    end
    
    subgraph "Editor Components"
        ITE["IntSetting.Editor()"]
        BTE["BooleanSetting.Editor()"] 
        STE["StringSetting.Editor()"]
        SOTE["StringOptionSetting.Editor()"]
        FTE["FileSetting.Editor()"]
    end
    
    subgraph "Specialized UI"
        FSD["FileSelectorDialog"]
        EDM["ExposedDropdownMenuBox"]
        TF["OutlinedTextField"]
        SW["Switch"]
    end
    
    SV --> SC
    SC --> SE
    SE --> ITE
    SE --> BTE
    SE --> STE
    SE --> SOTE
    SE --> FTE
    
    FTE --> FSD
    SOTE --> EDM
    ITE --> TF
    STE --> TF
    BTE --> SW
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:83-343](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt:28-92]()

Each setting type implements its own `Editor()` composable function, providing specialized UI components with real-time validation feedback. The `FileSetting` type integrates with `FileSelectorDialog` for file system navigation, while `StringOptionSetting` uses Material 3's `ExposedDropdownMenuBox` for option selection.

## Android Tools Integration

The settings system automatically discovers and configures Android SDK tools required for APK processing and deployment operations.

### Tool Discovery and Configuration

```mermaid
graph LR
    subgraph "AndroidToolsLocator Integration"
        ATL["AndroidToolsLocator"]
        ADB_FIND["findAdb()"]
        ZIP_FIND["findZipalign()"]
    end
    
    subgraph "Default Path Resolution"
        ADB_DEFAULT["adb_path default<br/>AndroidToolsLocator result"]
        ZIP_DEFAULT["zipalign_path default<br/>AndroidToolsLocator result"]
        KEY_DEFAULT["keystore_file default<br/>~/.dalvikus.keystore"]
    end
    
    subgraph "File Validation"
        EXISTS["File.exists()"]
        EXTENSION["extension validation"]
        EXECUTABLE["executable checks"]
    end
    
    ATL --> ADB_FIND
    ATL --> ZIP_FIND
    ADB_FIND --> ADB_DEFAULT
    ZIP_FIND --> ZIP_DEFAULT
    
    ADB_DEFAULT --> EXISTS
    ZIP_DEFAULT --> EXISTS
    KEY_DEFAULT --> EXISTS
    
    EXISTS --> EXTENSION
    EXTENSION --> EXECUTABLE
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:19](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:82-112](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:244-248]()

The system uses `AndroidToolsLocator` to automatically discover ADB and zipalign executables during initialization, providing sensible defaults for users with standard Android SDK installations. `FileSetting` instances perform runtime validation through the `isValid()` method, checking file existence and extension constraints to ensure tool availability.

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt)

</details>



The Settings Management system provides persistent, type-safe configuration storage for Dalvikus application preferences. It manages user customizations across categories including general application behavior, editor preferences, Smali processing options, decompiler configuration, and APK signing parameters.

For theme-specific visual settings like color schemes and icons, see [Themes and Visual Styling](#6.2). For Android SDK tool integration details, see [Android SDK Integration](#7.3).

## Architecture Overview

The settings system is built around a centralized configuration manager that coordinates type-safe setting definitions, persistent storage, and UI editing components. All settings are strongly typed and organized into logical categories with built-in validation.

### Settings System Architecture

```mermaid
graph TB
    subgraph "Core Settings Management"
        DalvikusSettings["DalvikusSettings<br/>Central Configuration Manager"]
        SettingsList["settingsList: List&lt;Setting&lt;*&gt;&gt;<br/>All Setting Definitions"]
        PreferencesSettings["PreferencesSettings<br/>Persistent Storage"]
    end
    
    subgraph "Setting Type Hierarchy" 
        Setting["Setting&lt;T&gt;<br/>Base Sealed Class"]
        IntSetting["IntSetting<br/>Numeric Values"]
        BooleanSetting["BooleanSetting<br/>Toggle Options"]
        StringOptionSetting["StringOptionSetting<br/>Dropdown Choices"]
        FileSetting["FileSetting<br/>File Paths"]
        StringSetting["StringSetting<br/>Text with Validation"]
    end
    
    subgraph "Category Organization"
        SettingsCategory["SettingsCategory<br/>GENERAL, EDITOR, SMALI, DECOMPILER, SIGNING"]
        CategoryIcons["Category Icons<br/>Icons.Default.Settings, Edit, Android, etc."]
    end
    
    subgraph "External Integration"
        AndroidToolsLocator["AndroidToolsLocator<br/>Find SDK Tools"]
        Preferences["Preferences<br/>Java Platform Storage"]
    end
    
    %% Main relationships
    DalvikusSettings --> SettingsList
    DalvikusSettings --> PreferencesSettings
    DalvikusSettings --> AndroidToolsLocator
    PreferencesSettings --> Preferences
    
    %% Setting hierarchy
    Setting --> IntSetting
    Setting --> BooleanSetting
    Setting --> StringOptionSetting
    Setting --> FileSetting
    Setting --> StringSetting
    
    %% Category relationships
    Setting --> SettingsCategory
    SettingsCategory --> CategoryIcons
    
    %% Tool integration
    AndroidToolsLocator -.-> FileSetting
```

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:15-167](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:39-45](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:47-62]()*

## Setting Types and Categories

The system supports five distinct setting types, each with specialized validation and UI components. Settings are organized into functional categories for easier navigation and management.

### Setting Type Implementation

```mermaid
graph LR
    subgraph "Setting Types with UI"
        IntSetting["IntSetting<br/>min/max/step validation<br/>TextField + Increment/Decrement"]
        BooleanSetting["BooleanSetting<br/>true/false values<br/>Switch component"]
        StringOptionSetting["StringOptionSetting<br/>predefined choices<br/>ExposedDropdownMenu"]
        FileSetting["FileSetting<br/>file path validation<br/>TextField + FileSelectorDialog"]
        StringSetting["StringSetting<br/>regex validation<br/>TextField with error display"]
    end
    
    subgraph "Common Base Properties"
        BaseProps["key: String<br/>category: SettingsCategory<br/>nameRes: StringResource<br/>defaultValue: T"]
        MutableState["value: T by mutableStateOf<br/>Reactive State Management"]
        Persistence["save(settings: Settings)<br/>load(settings: Settings)"]
        UI["Editor() Composable<br/>Type-specific UI"]
    end
    
    %% All setting types inherit base properties
    IntSetting --> BaseProps
    BooleanSetting --> BaseProps
    StringOptionSetting --> BaseProps
    FileSetting --> BaseProps
    StringSetting --> BaseProps
    
    %% All implement common functionality
    BaseProps --> MutableState
    BaseProps --> Persistence
    BaseProps --> UI
```

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:47-62](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:64-344]()*

### Settings Categories

| Category | Purpose | Settings Included |
|----------|---------|-------------------|
| `GENERAL` | Application-wide preferences | Theme palette style, update checking |
| `EDITOR` | Code editing configuration | Font size, max file size limits |
| `SMALI` | Smali processing options | API level for bytecode operations |
| `DECOMPILER` | Decompiler selection and behavior | Implementation choice (JADX/CFR/Vineflower), verbose output |
| `SIGNING` | APK signing and deployment | Tool paths (ADB, zipalign), keystore configuration |

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:39-45](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:21-113]()*

## Predefined Settings Configuration

The `DalvikusSettings` class defines all application settings as a static list with type-safe defaults and validation rules.

### Key Setting Examples

| Setting Key | Type | Default Value | Validation |
|-------------|------|---------------|------------|
| `font_size` | IntSetting | 16 sp | Range: 8-30, step: 1 |
| `max_file_size` | IntSetting | 64 kB | Range: 0-1024, step: 1024 |
| `theme_palette_style` | StringOptionSetting | TonalSpot | PaletteStyle enum options |
| `api_level` | IntSetting | `Opcodes.getDefault().api` | Range: 1-34 |
| `decompiler_implementation` | StringOptionSetting | "jadx" | JADX, CFR, Vineflower |
| `adb_path` | FileSetting | Auto-detected or "adb" | Executable file validation |
| `keystore_file` | FileSetting | `~/.dalvikus.keystore` | Extensions: keystore, p12, pfx |
| `key_alias` | StringSetting | "dalvikus" | Regex: `^[a-zA-Z0-9_\-]+$` |

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:22-112]()*

## Persistence and Storage

Settings persistence uses the `multiplatform-settings` library with platform-specific storage backends. The system automatically loads settings on initialization and provides explicit save/load operations.

### Storage Implementation

```mermaid
graph TB
    subgraph "Persistence Layer"
        JavaPreferences["java.util.prefs.Preferences<br/>userRoot().node('me.lkl.dalvikus.settings')"]
        PreferencesSettings["PreferencesSettings<br/>Multiplatform Storage Adapter"]
        Settings["Settings Interface<br/>putInt, getString, getBoolean, etc."]
    end
    
    subgraph "DalvikusSettings Operations"
        LoadAll["loadAll()<br/>settingsList.forEach { it.load(settings) }"]
        SaveAll["saveAll()<br/>settingsList.forEach { it.save(settings) }"]
        GetOperator["get&lt;T&gt;(key)<br/>Type-safe Setting Retrieval"]
        GroupByCategory["groupedByCategory()<br/>Map&lt;SettingsCategory, List&lt;Setting&lt;*&gt;&gt;&gt;"]
    end
    
    subgraph "Setting Type Storage"
        IntStorage["IntSetting.save/load<br/>settings.putInt/getInt"]
        BooleanStorage["BooleanSetting.save/load<br/>settings.putBoolean/getBoolean"]
        StringStorage["StringSetting.save/load<br/>settings.putString/getString"]
    end
    
    %% Storage hierarchy
    JavaPreferences --> PreferencesSettings
    PreferencesSettings --> Settings
    
    %% Operations use settings
    Settings --> LoadAll
    Settings --> SaveAll
    Settings --> GetOperator
    
    %% Type-specific storage
    Settings --> IntStorage
    Settings --> BooleanStorage
    Settings --> StringStorage
```

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:17-18](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:116-127](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:57-58]()*

## UI Integration and File Selection

Each setting type provides a Composable `Editor()` function for rendering appropriate UI controls. File settings integrate with a dedicated file selector dialog for path selection.

### File Setting UI Integration

```mermaid
graph TB
    subgraph "FileSetting UI Components"
        FileSettingEditor["FileSetting.Editor()<br/>OutlinedTextField + IconButton"]
        FileValidation["isValid()<br/>File existence + extension check"]
        FileSelectorTrigger["IconButton<br/>Icons.Outlined.FileOpen"]
    end
    
    subgraph "FileSelectorDialog System"
        FileSelectorDialog["FileSelectorDialog<br/>File selection popup"]
        TreeViewIntegration["TreeView<br/>File system navigation"]
        FileSystemNodes["FileSystemFileNode, FileSystemFolderNode<br/>File system representation"]
        FilePredicate["filePredicate: (Node) → Boolean<br/>File type filtering"]
    end
    
    subgraph "Validation Indicators"
        ValidIcon["Icons.Default.Check<br/>Valid file path"]
        ErrorIcon["Icons.Default.Error<br/>Invalid/missing file"]
        ErrorColor["MaterialTheme.colorScheme.error<br/>Error state styling"]
    end
    
    %% UI flow
    FileSettingEditor --> FileValidation
    FileSettingEditor --> FileSelectorTrigger
    FileSelectorTrigger --> FileSelectorDialog
    
    %% Dialog components
    FileSelectorDialog --> TreeViewIntegration
    TreeViewIntegration --> FileSystemNodes
    FileSelectorDialog --> FilePredicate
    
    %% Validation feedback
    FileValidation --> ValidIcon
    FileValidation --> ErrorIcon
    FileValidation --> ErrorColor
```

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:227-297](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tree/FileSelector.kt:28-92](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/Setting.kt:244-248]()*

## Android Tools Integration

The settings system integrates with `AndroidToolsLocator` to automatically detect Android SDK tools and provide sensible defaults for tool paths.

### Tool Path Configuration

The following file settings use automatic tool detection:

- **ADB Path**: `AndroidToolsLocator.findAdb()` provides default, supports multiple executable extensions
- **Zipalign Path**: `AndroidToolsLocator.findZipalign()` locates build tools, validates executable format  
- **Keystore File**: Defaults to `~/.dalvikus.keystore`, validates keystore file formats (keystore, p12, pfx)

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:19](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:82-97](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:98-105]()*

## Version and Repository Information

The settings system provides application versioning and repository information through utility methods:

- **`getVersion()`**: Returns `app.version` system property or package implementation version, falls back to "(dev)"
- **`getRepoURI()`**: Provides static repository URI "https://github.com/loerting/dalvikus"

*Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/settings/DalvikusSettings.kt:153-166]()*

---

# Page: Themes and Visual Styling

# Themes and Visual Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/CodeHighlightColors.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/CodeHighlightColors.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/Theme.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/Theme.kt)

</details>



This document covers Dalvikus' theming and visual styling system, including Material Design 3 integration, file type visualization, and syntax highlighting colors. The theme system provides a consistent, harmonized color scheme across the application while maintaining readability and accessibility.

For configuration management of theme settings, see [Settings Management](#6.1). For editor-specific styling features, see [Code Editor System](#3).

## Theme Architecture

Dalvikus implements a comprehensive theming system built on Material Design 3 with dynamic color generation and harmonization. The theme system supports both light and dark modes with configurable palette styles.

### Theme System Architecture

```mermaid
graph TB
    subgraph "Theme Configuration"
        SETTINGS["DalvikusSettings['theme_palette_style']"]
        SYSTEM["isSystemInDarkTheme()"]
        SEED["SeedColor(0xFF924A92)"]
    end
    
    subgraph "Theme Engine"
        APP_THEME["AppTheme@Composable"]
        THEME_STATE["LocalThemeIsDark"]
        DYNAMIC_THEME["DynamicMaterialExpressiveTheme"]
        PALETTE["PaletteStyle.entries"]
    end
    
    subgraph "Visual Components"
        MATERIAL_SCHEME["MaterialTheme.colorScheme"]
        TYPOGRAPHY["Typography().withFontFamily(Monaspace())"]
        MOTION["MotionScheme.expressive()"]
        SURFACE["Surface"]
    end
    
    subgraph "Harmonization System"
        FILE_COLORS["FileTypeMeta colors"]
        CODE_COLORS["CodeHighlightColors"]
        HARMONIZE["Color.harmonize()"]
    end
    
    SETTINGS --> APP_THEME
    SYSTEM --> THEME_STATE
    SEED --> DYNAMIC_THEME
    APP_THEME --> DYNAMIC_THEME
    THEME_STATE --> DYNAMIC_THEME
    PALETTE --> DYNAMIC_THEME
    
    DYNAMIC_THEME --> MATERIAL_SCHEME
    DYNAMIC_THEME --> TYPOGRAPHY
    DYNAMIC_THEME --> MOTION
    DYNAMIC_THEME --> SURFACE
    
    MATERIAL_SCHEME --> HARMONIZE
    HARMONIZE --> FILE_COLORS
    HARMONIZE --> CODE_COLORS
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/Theme.kt:1-45]()

## Material Design 3 Integration

The theme system leverages Material Design 3's dynamic color capabilities with custom modifications for reverse engineering workflows.

### Core Theme Implementation

The `AppTheme` composable serves as the root theme provider, integrating system preferences with user configuration:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `DynamicMaterialExpressiveTheme` | Material 3 theme engine | Seed color, palette style, dark mode |
| `LocalThemeIsDark` | Theme state management | System preference + user override |
| `PaletteStyle` | Color palette generation | User-configurable from settings |
| `Monaspace()` | Typography system | Code-focused font family |
| `MotionScheme.expressive()` | Animation system | Material 3 motion design |

The seed color `Color(0xFF924A92)` provides a distinctive purple base that generates the entire color palette through Material Design 3's algorithm.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/Theme.kt:11-41]()

## File Type Visualization

Dalvikus provides extensive file type visualization through icons and colors, optimized for Android reverse engineering workflows.

### File Type Metadata System

```mermaid
graph LR
    subgraph "Input Processing"
        FILENAME["fileName: String"]
        EXTENSION["getExtension()"]
        SPECIAL_FILES["Special file names"]
    end
    
    subgraph "Metadata Generation"
        GET_META["getFileExtensionMeta()"]
        FILE_TYPE_META["FileTypeMeta(icon, color)"]
    end
    
    subgraph "Icon Categories"
        ANDROID_ICONS["Android: APK, DEX, Manifest"]
        CODE_ICONS["Code: XML, JSON, HTML"]
        MEDIA_ICONS["Media: Images, Audio, Video"]
        OFFICE_ICONS["Office: PDF, DOC, XLS, PPT"]
        ARCHIVE_ICONS["Archives: ZIP, JAR, RAR"]
        CERT_ICONS["Certificates: RSA, SF"]
    end
    
    subgraph "Color Harmonization"
        BASE_COLORS["Predefined base colors"]
        HARMONIZE_FUNC["color.harmonize(SeedColor)"]
        THEME_COLORS["Theme-consistent colors"]
    end
    
    FILENAME --> GET_META
    EXTENSION --> GET_META
    SPECIAL_FILES --> GET_META
    GET_META --> FILE_TYPE_META
    
    FILE_TYPE_META --> ANDROID_ICONS
    FILE_TYPE_META --> CODE_ICONS
    FILE_TYPE_META --> MEDIA_ICONS
    FILE_TYPE_META --> OFFICE_ICONS
    FILE_TYPE_META --> ARCHIVE_ICONS
    FILE_TYPE_META --> CERT_ICONS
    
    BASE_COLORS --> HARMONIZE_FUNC
    HARMONIZE_FUNC --> THEME_COLORS
    THEME_COLORS --> FILE_TYPE_META
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt:45-90]()

### Android-Specific File Handling

Special handling for Android development files ensures clear visual distinction:

| File Type | Icon | Color | Purpose |
|-----------|------|-------|---------|
| `AndroidManifest.xml` | `Icons.Filled.Book` | `CodeBlue` | App configuration |
| `resources.arsc` | `Icons.Filled.Android` | `AndroidGreen` | Compiled resources |
| `MANIFEST.MF` | `Icons.Filled.Api` | `PackageOrange` | JAR manifest |
| Certificate files | `Icons.Filled.Approval` | `PackageOrange` | APK signing |
| DEX files | `Icons.Filled.Android` | `AndroidGreen` | Dalvik bytecode |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt:46-58](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt:83-84]()

### Color Harmonization

The system harmonizes predefined colors with the theme's seed color to maintain visual consistency:

```
AndroidGreen = Color(0xFF97AA4E).harmonize(SeedColor)
CodeBlue = Color(0xFF5C87B8).harmonize(SeedColor)  
ImagePurple = Color(0xFF7A5A99).harmonize(SeedColor)
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt:93-104]()

## Syntax Highlighting Colors

Code editors use a sophisticated color scheme that adapts to the current theme while maintaining code readability.

### Color Hierarchy System

```mermaid
graph TB
    subgraph "Color Sources"
        MATERIAL_COLORS["MaterialTheme.colorScheme"]
        CUSTOM_COLORS["Custom harmonized colors"]
    end
    
    subgraph "CodeHighlightColors Structure"
        ON_SURFACE["onSurface: Default text"]
        PRIMARY["primary: Keywords"]
        SECONDARY["secondary: Types"]  
        TERTIARY["tertiary: Strings"]
        QUATERNARY["quaternary: Comments"]
        QUINARY["quinary: Numbers"]
        SENARY["senary: Operators"]
        SEPTENARY["septenary: Special"]
        ERROR["error: Syntax errors"]
    end
    
    subgraph "Theme Integration"
        DEFAULT_FUNC["defaultCodeHighlightColors()"]
        HARMONIZE_COLORS["Color.harmonize(primary)"]
        DARK_THEME["darkTheme: Boolean"]
    end
    
    MATERIAL_COLORS --> ON_SURFACE
    MATERIAL_COLORS --> PRIMARY
    MATERIAL_COLORS --> SECONDARY
    MATERIAL_COLORS --> TERTIARY
    MATERIAL_COLORS --> ERROR
    
    CUSTOM_COLORS --> QUATERNARY
    CUSTOM_COLORS --> QUINARY
    CUSTOM_COLORS --> SENARY
    CUSTOM_COLORS --> SEPTENARY
    
    DEFAULT_FUNC --> HARMONIZE_COLORS
    DARK_THEME --> DEFAULT_FUNC
    HARMONIZE_COLORS --> QUATERNARY
    HARMONIZE_COLORS --> QUINARY
    HARMONIZE_COLORS --> SENARY
    HARMONIZE_COLORS --> SEPTENARY
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/CodeHighlightColors.kt:8-33]()

### Color Definitions

The `CodeHighlightColors` data class provides eight distinct color levels plus error highlighting:

| Color Level | Purpose | Source |
|-------------|---------|---------|
| `onSurface` | Default text | Material theme |
| `primary` | Keywords, directives | Material theme |  
| `secondary` | Types, classes | Material theme |
| `tertiary` | String literals | Material theme |
| `quaternary` | Comments | `Color(0xFF7B6FB2).harmonize()` |
| `quinary` | Numbers, literals | `Color(0xFF9EAD6F).harmonize()` |
| `senary` | Operators | `Color(0xFFBD875B).harmonize()` |
| `septenary` | Special syntax | `Color(0xFF5BAEA0).harmonize()` |
| `error` | Syntax errors | Material theme |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/CodeHighlightColors.kt:21-32]()

## Code Assistant Icons

The theme system also provides icons for code assistance features, maintaining visual consistency across suggestion types:

### Suggestion Type Icons

```mermaid
graph LR
    subgraph "SuggestionType Enum"
        INSTRUCTION["Instruction"]
        DIRECTIVE["Directive"] 
        REGISTER["Register"]
        ACCESS["Access"]
        LABEL_TYPE["LabelOrType"]
    end
    
    subgraph "Material Icons"
        CODE_ICON["Icons.Default.Code"]
        DIRECTIONS_ICON["Icons.Default.Directions"]
        MEMORY_ICON["Icons.Default.Memory"]
        API_ICON["Icons.Default.Api"]
        CLASS_ICON["Icons.Default.Class"]
    end
    
    INSTRUCTION --> CODE_ICON
    DIRECTIVE --> DIRECTIONS_ICON
    REGISTER --> MEMORY_ICON
    ACCESS --> API_ICON
    LABEL_TYPE --> CLASS_ICON
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/FileTypeMeta.kt:33-41]()

## Platform Integration

The theme system includes platform-specific appearance management through the `SystemAppearance` expect function, allowing native system integration for theme switching on each supported platform.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/theme/Theme.kt:44]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/build.gradle.kts](composeApp/build.gradle.kts)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



This document covers the build system, development environment setup, and release management for Dalvikus. It describes the Gradle-based build configuration, dependency management for Android reverse engineering tools, cross-platform compilation targets, and the development workflow.

For information about application configuration and settings management, see [Configuration and Settings](#6). For details about external tool integration during runtime, see [Android SDK Integration](#7.3).

## Build Configuration

Dalvikus uses a Gradle-based build system with Kotlin Multiplatform and Compose Multiplatform to create a cross-platform desktop application. The build is configured to target the JVM platform and produce native distributions for multiple operating systems.

### Core Build Structure

```mermaid
graph TD
    subgraph "Build Configuration"
        buildGradle["build.gradle.kts<br/>Main Build Script"]
        libsVersions["libs.versions.toml<br/>Version Catalog"]
        proguardRules["proguard-rules.pro<br/>Code Shrinking Rules"]
    end
    
    subgraph "Gradle Plugins"
        multiplatform["kotlin.multiplatform<br/>Cross-platform Support"]
        composeCompiler["kotlin.plugin.compose<br/>Compose Compiler"]
        compose["jetbrains.compose<br/>Compose Multiplatform"]
        hotReload["compose.hot-reload<br/>Development Hot Reload"]
    end
    
    subgraph "Build Targets"
        jvmTarget["JVM Target<br/>Desktop Application"]
        commonMain["commonMain<br/>Shared Source Set"]
        commonTest["commonTest<br/>Shared Test Code"]
        jvmMain["jvmMain<br/>JVM-specific Code"]
    end
    
    buildGradle --> multiplatform
    buildGradle --> composeCompiler
    buildGradle --> compose
    buildGradle --> hotReload
    libsVersions --> buildGradle
    
    multiplatform --> jvmTarget
    jvmTarget --> commonMain
    jvmTarget --> commonTest
    jvmTarget --> jvmMain
    
    proguardRules -.->|"Optional"| buildGradle
```

The build system is configured with a main class of `MainKt` and application version `1.0.9`. ProGuard optimization is available but currently disabled in the release build type.

Sources: [composeApp/build.gradle.kts:6-11](), [composeApp/build.gradle.kts:68-80]()

### Dependency Management

Dalvikus integrates numerous external libraries for Android reverse engineering functionality. Dependencies are organized by category and managed through a centralized version catalog.

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **UI Framework** | `compose.runtime`, `compose.foundation`, `compose.material3` | Compose Multiplatform UI |
| **Android Tools** | `smali`, `smaliDexlib2`, `smaliBaksmali`, `apksig`, `ddmlib` | Core Android reverse engineering |
| **Decompilers** | `jadx`, `cfr`, `vineflower`, `dex2jarNicoMexis` | Java decompilation from bytecode |
| **Language Processing** | `antlr4` | Parser generation for syntax highlighting |
| **Utilities** | `kermit`, `multiplatformSettings`, `kotlinxCoroutinesSwing` | Logging, settings, async operations |

```mermaid
graph LR
    subgraph "Version Catalog"
        versionsToml["libs.versions.toml"]
    end
    
    subgraph "Android Reverse Engineering"
        smali["smali: 3.0.9<br/>Dalvik Assembly"]
        jadx["jadx: 1.5.2<br/>DEX to Java"]
        apksig["apksig: 8.13.0-alpha04<br/>APK Signing"]
        ddmlib["ddmlib: 31.13.0-alpha04<br/>ADB Communication"]
        apktool["apktoolLib: 2.12.0<br/>APK Resource Processing"]
    end
    
    subgraph "Additional Decompilers"
        cfr["cfr: 0.152<br/>Java Decompiler"]
        vineflower["vineflower: 1.11.1<br/>Java Decompiler"]
        dex2jar["dex2jarNicoMexis: 2.4.32<br/>DEX to JAR"]
    end
    
    subgraph "Language Processing"
        antlr["antlr4: 4.13.2<br/>Parser Generator"]
    end
    
    versionsToml --> smali
    versionsToml --> jadx
    versionsToml --> apksig
    versionsToml --> ddmlib
    versionsToml --> apktool
    versionsToml --> cfr
    versionsToml --> vineflower
    versionsToml --> dex2jar
    versionsToml --> antlr
```

Sources: [gradle/libs.versions.toml:11-19](), [gradle/libs.versions.toml:29-42](), [composeApp/build.gradle.kts:35-52]()

## Cross-Platform Distribution

The build system generates native distributions for multiple operating systems using Compose Multiplatform's packaging capabilities. Each platform has specific configuration for icons, package formats, and metadata.

### Platform Targets

```mermaid
graph TD
    subgraph "Native Distribution Config"
        nativeDistributions["nativeDistributions<br/>Common Settings"]
        packageMetadata["Package Metadata<br/>Name, Version, Vendor"]
        jvmModules["JVM Modules<br/>jdk.zipfs for DEX2JAR"]
    end
    
    subgraph "Linux Distribution"
        linuxDeb["TargetFormat.Deb<br/>Ubuntu/Debian Package"]
        linuxIcon["logo.png<br/>Linux Icon"]
        debMaintainer["debMaintainer<br/>Package Maintainer"]
    end
    
    subgraph "Windows Distribution" 
        windowsMsi["TargetFormat.Msi<br/>Windows Installer"]
        windowsExe["TargetFormat.Exe<br/>Windows Executable"]
        windowsIcon["logo.ico<br/>Windows Icon"]
        windowsShortcuts["Desktop & Menu Shortcuts"]
    end
    
    subgraph "macOS Distribution"
        macosDmg["TargetFormat.Dmg<br/>macOS Disk Image"]
        macosIcon["logo.icns<br/>macOS Icon"]
        bundleId["Bundle ID<br/>me.lkl.dalvikus.desktopApp"]
    end
    
    nativeDistributions --> packageMetadata
    nativeDistributions --> jvmModules
    nativeDistributions --> linuxDeb
    nativeDistributions --> windowsMsi
    nativeDistributions --> windowsExe  
    nativeDistributions --> macosDmg
    
    linuxDeb --> linuxIcon
    linuxDeb --> debMaintainer
    windowsMsi --> windowsIcon
    windowsExe --> windowsIcon
    windowsMsi --> windowsShortcuts
    windowsExe --> windowsShortcuts
    macosDmg --> macosIcon
    macosDmg --> bundleId
```

The build includes the `jdk.zipfs` module specifically to support DEX2JAR functionality, demonstrating integration with Android reverse engineering tools at the JVM module level.

Sources: [composeApp/build.gradle.kts:84-117]()

## Development Environment

### Hot Reload and Development Features

The development environment includes Compose Hot Reload for rapid iteration during UI development. The hot reload system is configured to use the same main class as the production build.

```mermaid
graph LR
    subgraph "Development Tools"
        hotReloadPlugin["compose.hot-reload<br/>Plugin"]
        composeHotRun["ComposeHotRun<br/>Gradle Task"]
        mainClass["MainKt<br/>Application Entry Point"]
    end
    
    subgraph "Compiler Features"
        composeCompiler["Compose Compiler"]
        optimizeNonSkipping["OptimizeNonSkippingGroups<br/>Performance Feature"]
    end
    
    hotReloadPlugin --> composeHotRun
    composeHotRun --> mainClass
    composeCompiler --> optimizeNonSkipping
```

Sources: [composeApp/build.gradle.kts:121-127]()

### Version Management

Application versioning is centralized and used across build configuration, JVM arguments, and package metadata. The current version is defined as a build variable and propagated to the runtime environment.

| Configuration | Usage |
|---------------|-------|
| `appVersion` | Build script variable set to "1.0.9" |
| `packageVersion` | Native distribution package version |
| `app.version` | JVM system property for runtime access |

Sources: [composeApp/build.gradle.kts:68](), [composeApp/build.gradle.kts:82](), [composeApp/build.gradle.kts:91]()

## Release Management

### GitHub Integration

The application includes functionality for checking the latest release from GitHub, enabling update notifications and version comparison.

```mermaid
graph LR
    subgraph "GitHub API Integration"
        getLatestReleaseTag["getLatestReleaseTag()<br/>API Client Function"]
        githubApi["GitHub REST API<br/>/repos/owner/repo/releases/latest"]
        tagRegex["Tag Extraction<br/>Regex Pattern Matching"]
    end
    
    subgraph "Release Information"
        tagName["tag_name<br/>Release Version"]
        responseJson["JSON Response<br/>Release Metadata"]
    end
    
    getLatestReleaseTag --> githubApi
    githubApi --> responseJson
    responseJson --> tagRegex
    tagRegex --> tagName
```

The `getLatestReleaseTag` function in the GitHub utility handles API communication with proper error handling and manual JSON parsing for extracting release tag information.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt:9-37]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/build.gradle.kts](composeApp/build.gradle.kts)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



This document covers the Gradle-based build system configuration for Dalvikus, including dependencies management, cross-platform compilation setup, and application packaging. The build system uses Kotlin Multiplatform with Compose Multiplatform to target desktop platforms.

For information about automated build and release processes, see [CI/CD Pipeline](#7.2). For details about Android SDK tool integration at runtime, see [Android SDK Integration](#7.3).

## Build System Overview

Dalvikus uses a Gradle-based build system with Kotlin Multiplatform and Compose Multiplatform plugins to create a cross-platform desktop application. The build configuration supports compilation to multiple target platforms while managing complex dependencies for Android reverse engineering tools.

### Build Configuration Structure

```mermaid
graph TB
    subgraph "Build Configuration Files"
        BUILD_GRADLE["build.gradle.kts<br/>Main Build Script"]
        VERSIONS_TOML["gradle/libs.versions.toml<br/>Version Catalog"]
        PROGUARD_RULES["proguard-rules.pro<br/>Code Optimization"]
    end
    
    subgraph "Gradle Plugins"
        MULTIPLATFORM["kotlin.multiplatform<br/>Cross-platform Support"]
        COMPOSE_COMPILER["kotlin.plugin.compose<br/>Compose Compiler"]
        COMPOSE_PLUGIN["org.jetbrains.compose<br/>Compose Multiplatform"]
        HOT_RELOAD["compose.hot-reload<br/>Development Support"]
    end
    
    subgraph "Target Platforms"
        JVM_TARGET["jvm()<br/>Desktop JVM Target"]
        LINUX_DEB["TargetFormat.Deb<br/>Ubuntu Package"]
        WINDOWS_MSI["TargetFormat.Msi<br/>Windows Installer"]
        WINDOWS_EXE["TargetFormat.Exe<br/>Windows Executable"]
        MACOS_DMG["TargetFormat.Dmg<br/>macOS Disk Image"]
    end
    
    BUILD_GRADLE --> MULTIPLATFORM
    BUILD_GRADLE --> COMPOSE_COMPILER
    BUILD_GRADLE --> COMPOSE_PLUGIN
    BUILD_GRADLE --> HOT_RELOAD
    VERSIONS_TOML --> BUILD_GRADLE
    PROGUARD_RULES --> BUILD_GRADLE
    
    MULTIPLATFORM --> JVM_TARGET
    JVM_TARGET --> LINUX_DEB
    JVM_TARGET --> WINDOWS_MSI
    JVM_TARGET --> WINDOWS_EXE
    JVM_TARGET --> MACOS_DMG
```

Sources: [composeApp/build.gradle.kts:6-11](), [composeApp/build.gradle.kts:84-116]()

## Plugin Configuration

The build system leverages several Gradle plugins configured through the version catalog system:

| Plugin | Purpose | Version Reference |
|--------|---------|-------------------|
| `org.jetbrains.kotlin.multiplatform` | Cross-platform Kotlin compilation | `kotlin = "2.2.0"` |
| `org.jetbrains.kotlin.plugin.compose` | Compose compiler support | `kotlin = "2.2.0"` |
| `org.jetbrains.compose` | Compose Multiplatform framework | `compose = "1.9.0-alpha03"` |
| `org.jetbrains.compose.hot-reload` | Development hot reload | `hotReload = "1.0.0-alpha09"` |

The plugins are configured using the version catalog aliases defined in [gradle/libs.versions.toml:46-51]().

Sources: [composeApp/build.gradle.kts:6-11](), [gradle/libs.versions.toml:1-4](), [gradle/libs.versions.toml:46-51]()

## Dependencies Management

### Dependency Categories

The build configuration organizes dependencies into logical categories based on their functionality:

```mermaid
graph TB
    subgraph "commonMain Dependencies"
        UI_DEPS["UI Framework<br/>compose.runtime<br/>compose.material3<br/>materialIconsExtended"]
        UTIL_DEPS["Utilities<br/>kermit (logging)<br/>multiplatformSettings<br/>kotlinxCoroutinesSwing"]
        RE_TOOLS["Reverse Engineering<br/>smali, jadx, cfr<br/>vineflower, dex2jar"]
        ANDROID_TOOLS["Android Tools<br/>apksig, ddmlib<br/>apktoolLib"]
        PARSING["Parsing<br/>antlr4"]
    end
    
    subgraph "jvmMain Dependencies"
        DESKTOP_COMPOSE["compose.desktop.currentOs<br/>Desktop Platform Support"]
    end
    
    subgraph "commonTest Dependencies"
        TEST_DEPS["kotlin(test)<br/>compose.uiTest"]
    end
    
    UI_DEPS --> commonMain
    UTIL_DEPS --> commonMain
    RE_TOOLS --> commonMain
    ANDROID_TOOLS --> commonMain
    PARSING --> commonMain
    
    DESKTOP_COMPOSE --> jvmMain
    TEST_DEPS --> commonTest
```

Sources: [composeApp/build.gradle.kts:16-65]()

### Reverse Engineering Dependencies

The build includes comprehensive reverse engineering tool dependencies:

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **Smali Tools** | `smali`, `smali-dexlib2`, `smali-baksmali`, `smali-util` | DEX bytecode processing |
| **Decompilers** | `jadx-core`, `jadx-smali-input`, `cfr`, `vineflower` | Java decompilation |
| **APK Processing** | `apktool-lib`, `dex2jar` | APK manipulation |
| **Android SDK** | `apksig`, `ddmlib` | Signing and device communication |

Sources: [composeApp/build.gradle.kts:35-52](), [gradle/libs.versions.toml:22-44]()

## Platform Configuration

### Cross-Platform Compilation

The build system targets the JVM platform with desktop-specific configurations:

```mermaid
graph LR
    subgraph "Kotlin Multiplatform Setup"
        KMP_CONFIG["kotlin { jvm() }"]
        SOURCE_SETS["sourceSets Configuration"]
    end
    
    subgraph "Source Set Structure"
        COMMON_MAIN["commonMain<br/>Shared Code"]
        COMMON_TEST["commonTest<br/>Shared Tests"]
        JVM_MAIN["jvmMain<br/>JVM-specific Code"]
    end
    
    subgraph "Compose Desktop Config"
        DESKTOP_APP["compose.desktop.application"]
        MAIN_CLASS["mainClass = MainKt"]
        JVM_ARGS["jvmArgs(-Dapp.version)"]
    end
    
    KMP_CONFIG --> SOURCE_SETS
    SOURCE_SETS --> COMMON_MAIN
    SOURCE_SETS --> COMMON_TEST
    SOURCE_SETS --> JVM_MAIN
    
    DESKTOP_APP --> MAIN_CLASS
    DESKTOP_APP --> JVM_ARGS
```

Sources: [composeApp/build.gradle.kts:13-15](), [composeApp/build.gradle.kts:70-73](), [composeApp/build.gradle.kts:82]()

### Native Distribution Configuration

The application is configured to build native distributions for multiple platforms:

```mermaid
graph TB
    subgraph "nativeDistributions Configuration"
        BASE_CONFIG["Package Metadata<br/>packageName = dalvikus<br/>packageVersion = appVersion<br/>vendor = Leonhard Kohl-Loerting"]
        MODULES["JDK Modules<br/>jdk.zipfs"]
    end
    
    subgraph "Platform-Specific Configuration"
        LINUX_CONFIG["linux {<br/>iconFile = logo.png<br/>debMaintainer<br/>}"]
        WINDOWS_CONFIG["windows {<br/>iconFile = logo.ico<br/>menu = true<br/>shortcut = true<br/>}"]
        MACOS_CONFIG["macOS {<br/>iconFile = logo.icns<br/>bundleID<br/>}"]
    end
    
    subgraph "Target Formats"
        FORMATS["TargetFormat.Dmg<br/>TargetFormat.Msi<br/>TargetFormat.Exe<br/>TargetFormat.Deb"]
    end
    
    BASE_CONFIG --> LINUX_CONFIG
    BASE_CONFIG --> WINDOWS_CONFIG
    BASE_CONFIG --> MACOS_CONFIG
    BASE_CONFIG --> FORMATS
    MODULES --> FORMATS
```

Sources: [composeApp/build.gradle.kts:84-118]()

## Application Configuration

### Version Management

Application versioning is managed through a centralized variable:

```kotlin
val appVersion = "1.0.9"
```

This version is used for:
- Package versioning across all platforms
- JVM runtime arguments (`-Dapp.version=$appVersion`)
- Platform-specific version fields (`debPackageVersion`, `exePackageVersion`, etc.)

Sources: [composeApp/build.gradle.kts:68](), [composeApp/build.gradle.kts:82](), [composeApp/build.gradle.kts:91]()

### Build Optimization

The build includes ProGuard configuration for code optimization, though currently disabled:

```kotlin
buildTypes.release.proguard {
    configurationFiles.from(project.file("proguard-rules.pro"))
    isEnabled.set(false)  // TODO enable when ready
}
```

Sources: [composeApp/build.gradle.kts:74-80]()

## Development Tools Configuration

### Hot Reload Setup

Development productivity is enhanced through Compose Hot Reload configuration:

```kotlin
composeCompiler {
    featureFlags.add(ComposeFeatureFlag.OptimizeNonSkippingGroups)
}

tasks.withType<ComposeHotRun>().configureEach {
    mainClass.set("MainKt")
}
```

Sources: [composeApp/build.gradle.kts:121-127]()

### Special Runtime Requirements

The build configuration includes specific JDK modules required for reverse engineering functionality:

```kotlin
modules(
    "jdk.zipfs",  // Required for dex2jar ZIP filesystem support
)
```

This module is essential for the dex2jar tool integration used in DEX processing.

Sources: [composeApp/build.gradle.kts:85-88]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [composeApp/desktopAppIcons/logo.icns](composeApp/desktopAppIcons/logo.icns)
- [composeApp/desktopAppIcons/logo.ico](composeApp/desktopAppIcons/logo.ico)
- [composeApp/desktopAppIcons/logo.png](composeApp/desktopAppIcons/logo.png)
- [composeApp/proguard-rules.pro](composeApp/proguard-rules.pro)

</details>



## Purpose and Scope

This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) system for Dalvikus, which handles cross-platform builds and releases. The pipeline automates the compilation, packaging, and distribution of the application for Linux, Windows, and macOS platforms using GitHub Actions.

For information about the underlying build system configuration, see [Build Configuration](#7.1). For details about platform-specific tool integration, see [Android SDK Integration](#7.3).

## Pipeline Architecture Overview

The CI/CD pipeline is implemented as a GitHub Actions workflow that provides automated builds triggered by version tags. The system follows a matrix build strategy to support multiple target platforms simultaneously.

```mermaid
graph TD
    subgraph "Trigger Events"
        TAG["Tag Push (v*)"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["ubuntu-latest"]
        WINDOWS["windows-latest"] 
        MACOS["macos-latest"]
    end
    
    subgraph "Build Process"
        CHECKOUT["actions/checkout@v4"]
        JDK["actions/setup-java@v4<br/>JDK 17 Temurin"]
        GRADLE["Gradle Wrapper"]
        BUILD["Platform Build Tasks"]
    end
    
    subgraph "Package Outputs"
        DEB[".deb Package<br/>packageReleaseDeb"]
        MSI[".msi Installer<br/>packageReleaseMsi"]
        EXE[".exe Executable<br/>packageReleaseExe"] 
        DMG[".dmg Image<br/>packageReleaseDmg"]
    end
    
    subgraph "Release Management"
        ARTIFACTS["actions/upload-artifact@v4"]
        DOWNLOAD["actions/download-artifact@v4"]
        RELEASE["softprops/action-gh-release@v2"]
    end
    
    TAG --> UBUNTU
    TAG --> WINDOWS
    TAG --> MACOS
    
    UBUNTU --> CHECKOUT
    WINDOWS --> CHECKOUT
    MACOS --> CHECKOUT
    
    CHECKOUT --> JDK
    JDK --> GRADLE
    GRADLE --> BUILD
    
    BUILD --> DEB
    BUILD --> MSI
    BUILD --> EXE
    BUILD --> DMG
    
    DEB --> ARTIFACTS
    MSI --> ARTIFACTS
    EXE --> ARTIFACTS
    DMG --> ARTIFACTS
    
    ARTIFACTS --> DOWNLOAD
    DOWNLOAD --> RELEASE
```

Sources: [.github/workflows/release.yml:1-75]()

## Build Workflow Configuration

The primary workflow is defined in the `release.yml` file and consists of two main jobs: `build` and `release`. The workflow is configured with specific permissions and timeout constraints.

### Workflow Triggers and Permissions

The pipeline activates on Git tag pushes matching the pattern `v*`, enabling semantic versioning for releases:

```yaml
on:
  push:
    tags:
      - 'v*'       # Trigger on tag push like v1.0.0

permissions:
  contents: write
```

The workflow requires `contents: write` permissions to create GitHub releases and upload artifacts.

### Build Job Configuration

The build job utilizes a matrix strategy to execute parallel builds across three operating systems:

| Platform | Runner | Build Tasks |
|----------|--------|-------------|
| Ubuntu | `ubuntu-latest` | `packageReleaseDeb` |
| Windows | `windows-latest` | `packageReleaseMsi`, `packageReleaseExe` |
| macOS | `macos-latest` | `packageReleaseDmg` |

The job includes a 30-minute timeout to prevent runaway builds and uses standardized steps across all platforms.

Sources: [.github/workflows/release.yml:3-18](), [.github/workflows/release.yml:11-18]()

## Platform-Specific Build Implementation

### Environment Setup

Each build runner follows the same environment preparation sequence:

```mermaid
graph LR
    subgraph "Setup Sequence"
        A["Repository Checkout<br/>actions/checkout@v4"] 
        B["JDK Installation<br/>actions/setup-java@v4<br/>Temurin 17"]
        C["Gradle Permissions<br/>chmod +x ./gradlew"]
        D["Platform Build<br/>Conditional Tasks"]
    end
    
    A --> B --> C --> D
```

The JDK setup specifically uses the Temurin distribution of OpenJDK 17, ensuring consistent Java runtime across all build environments.

### Conditional Build Execution

Platform-specific build tasks are executed using shell conditionals that map to Compose Multiplatform packaging tasks:

```bash
if [[ "${{ matrix.os }}" == "ubuntu-latest" ]]; then
  ./gradlew composeApp:packageReleaseDeb --info --stacktrace
elif [[ "${{ matrix.os }}" == "windows-latest" ]]; then
  ./gradlew composeApp:packageReleaseMsi composeApp:packageReleaseExe --info --stacktrace
elif [[ "${{ matrix.os }}" == "macos-latest" ]]; then
  ./gradlew composeApp:packageReleaseDmg --info --stacktrace
fi
```

The build commands include `--info --stacktrace` flags for enhanced debugging output during the build process.

Sources: [.github/workflows/release.yml:22-42](), [.github/workflows/release.yml:34-42]()

## Artifact Management and Release Process

### Artifact Collection

Build outputs are collected using the `actions/upload-artifact@v4` action with platform-specific naming:

```mermaid
graph TD
    subgraph "Artifact Paths"
        UBUNTU_OUT["composeApp/build/compose/binaries/**/*.deb"]
        WINDOWS_OUT_MSI["composeApp/build/compose/binaries/**/*.msi"]
        WINDOWS_OUT_EXE["composeApp/build/compose/binaries/**/*.exe"]
        MACOS_OUT["composeApp/build/compose/binaries/**/*.dmg"]
    end
    
    subgraph "Artifact Names"
        UBUNTU_NAME["dalvikus-ubuntu-latest"]
        WINDOWS_NAME["dalvikus-windows-latest"]
        MACOS_NAME["dalvikus-macos-latest"]
    end
    
    UBUNTU_OUT --> UBUNTU_NAME
    WINDOWS_OUT_MSI --> WINDOWS_NAME
    WINDOWS_OUT_EXE --> WINDOWS_NAME  
    MACOS_OUT --> MACOS_NAME
```

### Release Creation Process

The release job executes after successful completion of all build jobs and follows a sequential process:

1. **Artifact Aggregation**: Downloads all platform artifacts to a consolidated `artifacts/` directory
2. **Release Creation**: Uses `softprops/action-gh-release@v2` to create a GitHub release
3. **Asset Attachment**: Attaches all collected installers and packages to the release

The release process maps artifacts to their final distribution paths:

| Source Pattern | Target Release Asset |
|----------------|---------------------|
| `artifacts/dalvikus-ubuntu-latest/**/*.deb` | Linux Debian Package |
| `artifacts/dalvikus-windows-latest/**/*.msi` | Windows Installer |
| `artifacts/dalvikus-windows-latest/**/*.exe` | Windows Executable |
| `artifacts/dalvikus-macos-latest/**/*.dmg` | macOS Disk Image |

Sources: [.github/workflows/release.yml:44-53](), [.github/workflows/release.yml:54-75]()

## Build Optimization and Code Protection

### ProGuard Integration

The build process incorporates ProGuard for code optimization and protection. The configuration is defined in `composeApp/proguard-rules.pro` with specific rules for the Android reverse engineering context:

```mermaid
graph LR
    subgraph "ProGuard Rules"
        WARNINGS["Ignore Warnings<br/>-ignorewarnings"]
        EXCLUDE["Exclude Packages<br/>kotlinx.coroutines.*<br/>kotlin.*<br/>java.awt.*"]
        PRESERVE["Preserve Classes<br/>com.android.tools.smali.*<br/>jadx.*"]
        DEBUG["Debug Info<br/>-keepattributes SourceFile,LineNumberTable"]
    end
    
    subgraph "Protection Strategy"
        OBFUSCATE["Code Obfuscation"]
        SHRINK["Code Shrinking"] 
        OPTIMIZE["Code Optimization"]
    end
    
    WARNINGS --> OBFUSCATE
    EXCLUDE --> SHRINK
    PRESERVE --> OPTIMIZE
    DEBUG --> OPTIMIZE
```

### Critical Component Preservation

The ProGuard configuration specifically preserves components essential for Dalvikus functionality:

- **SMALI Tools**: `com.android.tools.smali.**` classes are kept intact due to reflection usage in syntax highlighting
- **JADX Decompiler**: `jadx.**` classes are preserved to prevent runtime crashes
- **ICU Components**: `com.ibm.icu.**` classes are maintained for internationalization support

This preservation strategy ensures that runtime reflection and dynamic loading continue to function correctly in the optimized builds.

Sources: [composeApp/proguard-rules.pro:1-17](), [composeApp/proguard-rules.pro:13-16]()

## Application Assets and Branding

The CI/CD pipeline incorporates application branding assets during the packaging phase. Platform-specific icons are included in the final distributions:

- **macOS**: `composeApp/desktopAppIcons/logo.icns` for native macOS integration
- **Windows**: `composeApp/desktopAppIcons/logo.ico` for Windows Explorer and taskbar display

These assets are automatically embedded by the Compose Multiplatform packaging tasks during the respective platform builds, ensuring consistent branding across all target platforms.

Sources: [composeApp/desktopAppIcons/logo.icns:1](), [composeApp/desktopAppIcons/logo.ico:1]()

---

# Page: Android SDK Integration

# Android SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt)

</details>



## Purpose and Scope

This document covers Dalvikus's Android SDK integration system, which automatically locates the Android SDK installation and associated development tools on the host system. The system provides platform-agnostic discovery of essential Android development tools including `adb`, `zipalign`, and the SDK directory structure required for APK packaging and deployment operations.

For APK signing and deployment workflows that utilize these discovered tools, see [APK Signing System](#5.1) and [ADB Deployment](#5.2).

## SDK Discovery Architecture

The Android SDK integration is built around two primary locator classes that handle automatic discovery of the SDK and its tools across different operating systems.

```mermaid
graph TB
    subgraph "SDK Discovery System"
        AndroidSdkLocator["AndroidSdkLocator"]
        AndroidToolsLocator["AndroidToolsLocator"]
    end
    
    subgraph "Discovery Methods"
        findSdkPath["findSdkPath()"]
        isValidSdk["isValidSdk()"]
        isSdkInstalled["isSdkInstalled()"]
        getCommonSdkPaths["getCommonSdkPaths()"]
    end
    
    subgraph "Tool Discovery"
        findAdb["findAdb()"]
        findZipalign["findZipalign()"]
        findTool["findTool()"]
        findInPath["findInPath()"]
        getCommonToolPaths["getCommonToolPaths()"]
    end
    
    subgraph "Search Strategy"
        ENV_VARS["Environment Variables<br/>ANDROID_HOME<br/>ANDROID_SDK_ROOT"]
        COMMON_PATHS["Common Install Paths<br/>OS-specific locations"]
        PATH_SEARCH["System PATH Search"]
        VALIDATION["Directory Validation<br/>platform-tools<br/>build-tools"]
    end
    
    AndroidSdkLocator --> findSdkPath
    AndroidSdkLocator --> isValidSdk
    AndroidSdkLocator --> isSdkInstalled
    AndroidSdkLocator --> getCommonSdkPaths
    
    AndroidToolsLocator --> findAdb
    AndroidToolsLocator --> findZipalign
    AndroidToolsLocator --> findTool
    AndroidToolsLocator --> findInPath
    AndroidToolsLocator --> getCommonToolPaths
    
    findSdkPath --> ENV_VARS
    findSdkPath --> COMMON_PATHS
    findSdkPath --> VALIDATION
    
    findTool --> PATH_SEARCH
    findTool --> AndroidSdkLocator
```

**SDK Discovery Architecture**

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:1-152]()

## Tool Location Strategy

The system employs a hierarchical search strategy to locate Android development tools, prioritizing SDK-based locations over system-wide installations.

```mermaid
flowchart TD
    START["Tool Search Request<br/>adb or zipalign"]
    
    subgraph "Primary Search"
        SDK_CHECK["Check Android SDK"]
        SDK_FOUND{"SDK Found?"}
        PLATFORM_TOOLS["Search platform-tools/<br/>for adb"]
        BUILD_TOOLS["Search build-tools/<br/>latest version<br/>for zipalign"]
        TOOL_FOUND{"Tool Found?"}
    end
    
    subgraph "Fallback Search"
        PATH_SEARCH["Search System PATH"]
        PATH_FOUND{"In PATH?"}
        COMMON_SEARCH["Search Common Locations"]
        COMMON_FOUND{"Found?"}
    end
    
    subgraph "Platform Handling"
        OS_CHECK["Detect Operating System"]
        EXEC_NAME["Determine Executable Name<br/>.exe suffix on Windows"]
        PERMISSION_CHECK["Check Execute Permission"]
    end
    
    SUCCESS["Return Tool File"]
    FAILURE["Return null<br/>Log Warning"]
    
    START --> SDK_CHECK
    SDK_CHECK --> SDK_FOUND
    SDK_FOUND -->|Yes| PLATFORM_TOOLS
    SDK_FOUND -->|Yes| BUILD_TOOLS
    PLATFORM_TOOLS --> TOOL_FOUND
    BUILD_TOOLS --> TOOL_FOUND
    
    TOOL_FOUND -->|Yes| OS_CHECK
    TOOL_FOUND -->|No| PATH_SEARCH
    SDK_FOUND -->|No| PATH_SEARCH
    
    PATH_SEARCH --> PATH_FOUND
    PATH_FOUND -->|Yes| OS_CHECK
    PATH_FOUND -->|No| COMMON_SEARCH
    
    COMMON_SEARCH --> COMMON_FOUND
    COMMON_FOUND -->|Yes| OS_CHECK
    COMMON_FOUND -->|No| FAILURE
    
    OS_CHECK --> EXEC_NAME
    EXEC_NAME --> PERMISSION_CHECK
    PERMISSION_CHECK --> SUCCESS
```

**Tool Location Strategy Flow**

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:70-152]()

## Platform-Specific Implementation

The locator system handles platform differences through OS-specific path resolution and executable naming conventions.

### Operating System Detection

The system uses `System.getProperty("os.name").lowercase()` to detect the operating system and adapt search paths accordingly. The `AndroidSdkLocator.getCommonSdkPaths()` method [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:41-62]() returns different path sets based on the detected platform:

| Platform | SDK Search Locations |
|----------|---------------------|
| Windows | `%LOCALAPPDATA%\Android\Sdk`, `%USERPROFILE%\AppData\Local\Android\Sdk`, `C:\Android\Sdk` |
| macOS | `~/Library/Android/sdk`, `~/Android/Sdk`, `/usr/local/android-sdk` |
| Linux | `~/Android/Sdk`, `~/android-sdk`, `/usr/local/android-sdk` |

### Executable Name Resolution

The `AndroidToolsLocator.findTool()` method [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:76-123]() handles platform-specific executable naming:

- Windows: Appends `.exe` suffix to tool names
- Unix-like systems: Uses tool name as-is

### Build Tools Version Selection

For tools located in `build-tools`, the system automatically selects the latest available version using `maxByOrNull { it.name }` [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:86-95](), ensuring compatibility with the most recent Android build system features.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:41-62](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:76-95](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:134-151]()

## SDK Validation and Verification

The system validates discovered SDK installations to ensure they contain the required Android development tools.

```mermaid
graph LR
    subgraph "Validation Process"
        DIR_CHECK["Directory Exists<br/>dir.exists()"]
        IS_DIR["Is Directory<br/>dir.isDirectory"]
        PLATFORM_TOOLS["Has platform-tools/<br/>File(dir, 'platform-tools')"]
        BUILD_TOOLS["Has build-tools/<br/>File(dir, 'build-tools')"]
        VALID["Valid SDK"]
    end
    
    subgraph "Tool Validation"
        TOOL_EXISTS["Tool File Exists<br/>tool.exists()"]
        EXECUTABLE["Can Execute<br/>tool.canExecute()"]
        TOOL_VALID["Valid Tool"]
    end
    
    DIR_CHECK --> IS_DIR
    IS_DIR --> PLATFORM_TOOLS
    IS_DIR --> BUILD_TOOLS
    PLATFORM_TOOLS --> VALID
    BUILD_TOOLS --> VALID
    
    TOOL_EXISTS --> EXECUTABLE
    EXECUTABLE --> TOOL_VALID
```

**SDK and Tool Validation Logic**

The `AndroidSdkLocator.isValidSdk()` method [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:36-39]() performs minimal validation by checking for the presence of either `platform-tools` or `build-tools` directories, which are essential components of any functional Android SDK installation.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:36-39](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:91-94](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:99-102]()

## Integration Points

The Android SDK integration system serves as a foundational component for several Dalvikus subsystems that require Android development tools.

### Dependencies and Usage

The `AndroidToolsLocator` class accepts an `AndroidSdkLocator` instance as a constructor parameter [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:70](), establishing a clear dependency relationship where tool discovery builds upon SDK discovery.

### Logging Integration

The system integrates with Kermit logging framework [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:3]() to provide detailed discovery information:

- Info level: Successful tool/SDK discovery with paths
- Warning level: Tool/SDK not found notifications

### Error Handling Strategy

The locator classes use nullable return types (`File?`) to indicate discovery failure, allowing calling code to implement appropriate fallback strategies or user notifications. The `AndroidSdkLocator.isSdkInstalled()` method [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:64]() provides a convenient boolean check for SDK availability.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:3](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:64](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/tools/SdkLocator.kt:70]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java)
- [composeApp/src/jvmMain/kotlin/main.kt](composeApp/src/jvmMain/kotlin/main.kt)

</details>



This document covers the lower-level implementation details of Dalvikus, focusing on the application bootstrap process, error handling infrastructure, and language parsing systems. These foundational components enable the higher-level features documented elsewhere.

For information about user interface components, see [User Interface](#2). For details about the code editor system, see [Code Editor System](#3). For build and deployment configuration, see [Build System and Development](#7).

## Application Bootstrap and Initialization

The Dalvikus application follows a structured bootstrap process that initializes the runtime environment, configures system properties, and establishes the main application window.

### Main Application Entry Point

The application entry point is implemented in [composeApp/src/jvmMain/kotlin/main.kt:14-38](). The `main()` function orchestrates the startup sequence:

```mermaid
flowchart TD
    A["main()"] --> B["System Property Configuration"]
    B --> C["Look and Feel Setup"]
    C --> D["Exception Handler Registration"]
    D --> E["Window State Creation"]
    E --> F["Main Window Launch"]
    F --> G["App Component Initialization"]
    
    B --> B1["compose.interop.blending=true"]
    C --> C1["UIManager.setSystemLookAndFeel()"]
    D --> D1["handleUncaughtExceptions()"]
    E --> E1["rememberWindowState(1200dp, 800dp)"]
    F --> F1["Window with onCloseRequest handler"]
    G --> G1["App(showExitDialog, onExitConfirmed)"]
```

The bootstrap process configures essential system properties and establishes the Compose Multiplatform window with proper dimensions and event handling.

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:14-38]()

### Window Configuration and Event Handling

The main application window is configured with specific behavioral characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| Initial Size | 1200dp × 800dp | Optimal default layout |
| Minimum Size | 350px × 600px | Prevent unusable layouts |
| Close Behavior | Custom dialog | Prevent accidental exits |
| Key Events | `ctrlShortcuts(keyActionMap)` | Global keyboard shortcuts |

The window setup includes integrated keyboard shortcut handling and a confirmation dialog for application exit, implemented through the `showExitDialog` state management pattern.

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:25-38]()

## Error Handling and Reporting Infrastructure

Dalvikus implements a comprehensive error handling system that captures exceptions across different execution contexts and provides user-friendly reporting mechanisms.

### Global Exception Handling Architecture

```mermaid
flowchart LR
    subgraph "Exception Sources"
        A["Thread Exceptions"]
        B["Coroutine Exceptions"]
        C["UI Exceptions"]
    end
    
    subgraph "Handler Registration"
        D["handleUncaughtExceptions()"]
        E["crtExHandler"]
        F["Thread.setDefaultUncaughtExceptionHandler"]
    end
    
    subgraph "Error Processing"
        G["showErrorDialog()"]
        H["ErrorReportDialog"]
        I["AtomicReference<ErrorReportDialog>"]
    end
    
    subgraph "User Actions"
        J["Report Issue"]
        K["GitHub Issue Creation"]
        L["Close Dialog"]
    end
    
    A --> F
    B --> E
    C --> G
    F --> G
    E --> G
    G --> H
    H --> I
    H --> J
    H --> L
    J --> K
```

The system uses two primary exception handling mechanisms: a `CoroutineExceptionHandler` for coroutine contexts and a global `UncaughtExceptionHandler` for thread-based exceptions.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:45-64]()

### Error Dialog Management

The `ErrorReportDialog` class implements thread-safe singleton behavior using `AtomicReference<ErrorReportDialog>` to prevent multiple error dialogs from appearing simultaneously. The dialog provides:

- Stack trace display with monospaced formatting
- GitHub issue creation with pre-filled template
- Environment information collection
- Thread-safe dialog lifecycle management

The error reporting template includes system information such as app version, OS details, and Java runtime version, automatically extracted from system properties.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:66-187]()

### User Feedback System

The `SnackbarManager` provides non-blocking user feedback through Material Design snackbars:

```mermaid
classDiagram
    class SnackbarManager {
        +SnackbarHostState snackbarHostState
        +Clipboard clipboardManager
        +CoroutineScope coroutineScope
        +SnackbarResources snackbarResources
        +showError(throwable)
        +showMessage(message)
        +showSuccess()
        +showAssembleError(errorLines)
    }
    
    class SnackbarResources {
        +String copy
        +String snackFailed
        +String snackSuccess
        +String snackAssembleError
    }
    
    SnackbarManager --> SnackbarResources
```

Error snackbars include a "Copy" action that places the full stack trace on the system clipboard, enabling users to share detailed error information for debugging purposes.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:16-67]()

## Language Parser Infrastructure

Dalvikus integrates ANTLR-generated parsers for multiple programming languages, with comprehensive Java language support as a primary component of the decompilation pipeline.

### ANTLR Parser Architecture

The language parsing system is built on ANTLR 4.13.2 and provides structured parsing capabilities for Java source code analysis:

```mermaid
flowchart TD
    subgraph "Parser Generation"
        A["Java20Lexer.g4"]
        B["Java20Parser.g4"]
        C["ANTLR Generator"]
    end
    
    subgraph "Generated Components"
        D["Java20Lexer"]
        E["JavaParser"]
        F["JavaParserBase"]
    end
    
    subgraph "Runtime Components"
        G["CharStream"]
        H["TokenStream"]
        I["ParseTree"]
    end
    
    subgraph "Language Features"
        J["Java 20 Syntax"]
        K["Record Components"]
        L["Modern Java Constructs"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> H
    H --> E
    E --> I
    F --> E
    J --> K
    K --> L
    G --> D
```

The `JavaParserBase` class provides custom parsing logic, including specialized handling for Java record components through the `DoLastRecordComponent()` method.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:7-31]()

### Java Language Token System

The Java lexer defines an extensive token vocabulary covering Java 20 language features:

| Token Category | Count | Examples |
|----------------|-------|----------|
| Keywords | 67 | `abstract`, `class`, `record`, `sealed` |
| Literals | 7 | `IntegerLiteral`, `StringLiteral`, `BooleanLiteral` |
| Operators | 45 | `ASSIGN`, `EQUAL`, `INSTANCEOF` |
| Delimiters | 15 | `LPAREN`, `RBRACE`, `SEMICOLON` |

The lexer supports modern Java constructs including sealed classes, records, pattern matching, and text blocks, ensuring comprehensive coverage of contemporary Java syntax.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:18-126]()

### Parser Integration Patterns

The language parser infrastructure integrates with the broader Dalvikus architecture through well-defined interfaces:

```mermaid
classDiagram
    class Lexer {
        <<ANTLR Generated>>
        +CharStream input
        +TokenStream getTokenStream()
        +ATN getATN()
    }
    
    class Parser {
        <<ANTLR Generated>>
        +TokenStream input
        +ParserRuleContext getContext()
        +ParseTree parse()
    }
    
    class JavaParserBase {
        +DoLastRecordComponent() boolean
        +getContext() ParserRuleContext
    }
    
    class Java20Lexer {
        +VOCABULARY Vocabulary
        +_ATN ATN
        +tokenNames String[]
    }
    
    Lexer <|-- Java20Lexer
    Parser <|-- JavaParserBase
    Java20Lexer --> Parser : "provides tokens"
```

The parser base classes provide extension points for custom parsing logic while maintaining compatibility with ANTLR's generated code patterns.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:7-31](), [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:161-183]()

---

# Page: Language Parsers and Lexers

# Language Parsers and Lexers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java)

</details>



This document covers the ANTLR-based parsing infrastructure that provides lexical analysis and parsing support for multiple programming languages in Dalvikus. The parsers generate Abstract Syntax Trees (ASTs) that enable syntax highlighting, code assistance, and language-aware editing features for Java, Smali, XML, and other supported file formats.

For information about how these parsers integrate with the editor's syntax highlighting system, see [Syntax Highlighting](#3.2). For details on code assistance features that leverage the parsed ASTs, see [Code Assistance and Suggestions](#3.3).

## ANTLR Parser Infrastructure

Dalvikus uses ANTLR 4.13.2 as the foundation for its language parsing infrastructure. ANTLR generates both lexers for tokenization and parsers for building Abstract Syntax Trees from the token streams.

```mermaid
graph TB
    subgraph "Parser Generation"
        GRAMMAR["Grammar Files<br/>(.g4 files)"] 
        ANTLR["ANTLR 4.13.2<br/>Code Generator"]
        LEXER["Generated Lexers<br/>(Java classes)"]
        PARSER["Generated Parsers<br/>(Java classes)"]
    end
    
    subgraph "Runtime Processing"
        INPUT["Source Code<br/>(Java/Smali/XML)"]
        TOKENS["Token Stream"]
        AST["Abstract Syntax Tree"]
        HIGHLIGHT["Syntax Highlighting"]
        ASSIST["Code Assistance"]
    end
    
    GRAMMAR --> ANTLR
    ANTLR --> LEXER
    ANTLR --> PARSER
    
    INPUT --> LEXER
    LEXER --> TOKENS
    TOKENS --> PARSER
    PARSER --> AST
    AST --> HIGHLIGHT
    AST --> ASSIST
```

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:13]()

## Java Language Support

The Java language support is built around a comprehensive Java 20 lexer and parser implementation that handles the complete Java language specification including modern language features.

### Java Lexer Implementation

The `Java20Lexer` class provides tokenization for all Java language constructs:

| Token Category | Examples | Token Count |
|----------------|----------|-------------|
| Keywords | `class`, `interface`, `record`, `sealed` | 68 tokens |
| Literals | `IntegerLiteral`, `StringLiteral`, `TextBlock` | 7 token types |
| Operators | `ASSIGN`, `EQUAL`, `ARROW`, `COLONCOLON` | 47 operators |
| Punctuation | `LPAREN`, `RBRACE`, `SEMI`, `COMMA` | 12 symbols |
| Identifiers | `Identifier`, Unicode support | 1 flexible type |

The lexer supports modern Java features including:
- Text blocks (Java 13+)
- Records (Java 14+) 
- Sealed classes (Java 15+)
- Pattern matching constructs
- Unicode escape sequences

### Java Parser Base Class

The `JavaParserBase` abstract class extends ANTLR's `Parser` and provides specialized validation logic:

```mermaid
graph LR
    subgraph "JavaParserBase Structure"
        BASE["JavaParserBase<br/>(Abstract)"]
        METHOD["DoLastRecordComponent()<br/>Validation Logic"]
        CONTEXT["ParserRuleContext<br/>AST Navigation"]
    end
    
    subgraph "ANTLR Integration"
        PARSER["org.antlr.v4.runtime.Parser<br/>(Base Class)"]
        TOKEN_STREAM["TokenStream<br/>(Input)"]
    end
    
    PARSER --> BASE
    TOKEN_STREAM --> BASE
    BASE --> METHOD
    METHOD --> CONTEXT
```

The `DoLastRecordComponent()` method implements Java-specific validation for record component syntax, ensuring that ellipsis parameters only appear as the final component in record declarations.

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:13-30]()

## Token Classification System

The Java lexer organizes tokens into distinct categories for processing by downstream systems:

### Keyword Tokens
Modern Java keywords are fully supported, including recent additions:
- Module system: `module`, `exports`, `requires`, `opens`
- Pattern matching: `sealed`, `permits`, `non-sealed`
- Local variable inference: `var`
- Expression statements: `yield`

### Literal Token Processing
The lexer handles complex literal formats with proper validation:

```mermaid
graph TD
    subgraph "Literal Token Processing"
        INT_LIT["IntegerLiteral"]
        DECIMAL["DecimalIntegerLiteral"]
        HEX["HexIntegerLiteral"] 
        OCTAL["OctalIntegerLiteral"]
        BINARY["BinaryIntegerLiteral"]
        
        FLOAT_LIT["FloatingPointLiteral"]
        DECIMAL_FLOAT["DecimalFloatingPointLiteral"]
        HEX_FLOAT["HexadecimalFloatingPointLiteral"]
        
        CHAR_LIT["CharacterLiteral"]
        STR_LIT["StringLiteral"]
        TEXT_BLOCK["TextBlock"]
    end
    
    INT_LIT --> DECIMAL
    INT_LIT --> HEX
    INT_LIT --> OCTAL 
    INT_LIT --> BINARY
    
    FLOAT_LIT --> DECIMAL_FLOAT
    FLOAT_LIT --> HEX_FLOAT
```

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:18-38](), [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:69-70]()

## Parser Integration Architecture

The parsers integrate with Dalvikus's broader architecture to provide language-aware features:

```mermaid
graph TB
    subgraph "File Processing Layer"
        DEX_NODE["DexEntryClassNode<br/>(Smali Files)"]
        CODE_TAB["CodeTab<br/>(General Files)"]
        ZIP_NODE["ZipNode<br/>(Archive Contents)"]
    end
    
    subgraph "Parser Layer"
        JAVA_LEXER["Java20Lexer<br/>(Tokenization)"]
        JAVA_PARSER["JavaParser<br/>(AST Generation)"]
        SMALI_PARSER["SmaliParser<br/>(Bytecode Analysis)"]
        XML_PARSER["XMLParser<br/>(Resource Files)"]
    end
    
    subgraph "Feature Layer"
        HIGHLIGHTER["SyntaxHighlighter<br/>(Color Coding)"]
        CODE_ASSIST["CodeAssistant<br/>(Completions)"]
        ERROR_DETECT["ErrorDetector<br/>(Validation)"]
    end
    
    DEX_NODE --> SMALI_PARSER
    CODE_TAB --> JAVA_LEXER
    CODE_TAB --> XML_PARSER
    ZIP_NODE --> JAVA_LEXER
    
    JAVA_LEXER --> JAVA_PARSER
    JAVA_PARSER --> HIGHLIGHTER
    JAVA_PARSER --> CODE_ASSIST
    SMALI_PARSER --> HIGHLIGHTER
    XML_PARSER --> HIGHLIGHTER
    
    JAVA_PARSER --> ERROR_DETECT
    SMALI_PARSER --> ERROR_DETECT
```

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:1-11]()

## Character Set and Unicode Support

The lexer provides comprehensive Unicode support for international development:

### Identifier Recognition
The lexer recognizes identifiers using Unicode categories, supporting international character sets beyond ASCII:
- Unicode letter categories (Lu, Ll, Lt, Lm, Lo, Nl)
- Unicode digit categories (Nd)
- Currency symbols and connector punctuation
- Full Unicode normalization support

### Escape Sequence Processing
String and character literals support multiple escape sequence formats:
- Standard escapes: `\n`, `\r`, `\t`, `\b`, `\f`
- Octal escapes: `\0` through `\377`  
- Unicode escapes: `\uXXXX` format
- Text block processing with proper indentation handling

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:439-449](), [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:980-996]()

## Error Handling and Recovery

The parser infrastructure implements robust error handling for malformed source code:

### Token Recovery Mechanisms
- Invalid character sequences are gracefully handled
- Comment parsing supports both line and block comments
- Whitespace normalization across different platforms
- Graceful degradation for incomplete constructs

### Validation Integration
The `JavaParserBase.DoLastRecordComponent()` method demonstrates the validation pattern used throughout the parser infrastructure, performing semantic checks during AST construction rather than requiring separate validation passes.

Sources: [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:13-30](), [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:1065-1078]()

---

# Page: Application Bootstrap and Error Handling

# Application Bootstrap and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt)
- [composeApp/src/jvmMain/kotlin/main.kt](composeApp/src/jvmMain/kotlin/main.kt)

</details>



This document covers the application startup sequence, global exception handling mechanisms, and error reporting systems in Dalvikus. It focuses on the main entry point, uncaught exception handling, error dialogs, and user notification systems.

For information about settings initialization and configuration loading during startup, see [Configuration and Settings](#6). For details about the main application UI components that are initialized after bootstrap, see [Main Application Window](#2.1).

## Application Startup Sequence

The Dalvikus application bootstrap process begins with the `main()` function in the JVM-specific entry point, which configures the system environment and initializes the Compose Multiplatform application window.

### Bootstrap Flow Diagram

```mermaid
graph TD
    MAIN["main()"]
    SYSCONFIG["System Configuration"]
    EXCEPTION_SETUP["Exception Handler Setup"]
    WINDOW_STATE["Window State Setup"]
    APP_LAUNCH["App Launch"]
    
    MAIN --> SYSCONFIG
    SYSCONFIG --> EXCEPTION_SETUP
    EXCEPTION_SETUP --> WINDOW_STATE
    WINDOW_STATE --> APP_LAUNCH
    
    SYSCONFIG --> COMPOSE_BLEND["Set compose.interop.blending"]
    SYSCONFIG --> LOOKANDFEEL["UIManager.setSystemLookAndFeel()"]
    
    EXCEPTION_SETUP --> UNCAUGHT_HANDLER["handleUncaughtExceptions()"]
    
    WINDOW_STATE --> EXIT_DIALOG["showExitDialog mutableStateOf"]
    WINDOW_STATE --> WINDOW_PROPS["Window dimensions & shortcuts"]
    
    APP_LAUNCH --> COMPOSE_APP["App() composable"]
    
    WINDOW_PROPS --> MIN_SIZE["Set minimum window size"]
    COMPOSE_APP --> EXIT_CONFIRM["Exit confirmation handling"]
```

Sources: [composeApp/src/jvmMain/kotlin/main.kt:14-38]()

### System Configuration

The startup process configures several system-level properties:

| Property | Purpose | Implementation |
|----------|---------|----------------|
| `compose.interop.blending` | Enables Compose-Swing interoperability | Set to `"true"` |
| Look and Feel | Uses system native UI appearance | `UIManager.setSystemLookAndFeel()` |
| Window Properties | Initial size and minimum dimensions | 1200x800dp initial, 350x600px minimum |

The system configuration is wrapped in exception handling to ensure the application starts even if these optimizations fail.

Sources: [composeApp/src/jvmMain/kotlin/main.kt:15-20](), [composeApp/src/jvmMain/kotlin/main.kt:33]()

## Exception Handling Architecture

Dalvikus implements a comprehensive exception handling system that captures errors at multiple levels and provides user-friendly error reporting.

### Exception Handling Flow

```mermaid
graph TD
    THREAD_EX["Thread Exception"]
    COROUTINE_EX["Coroutine Exception"]
    UI_EX["UI Exception"]
    
    THREAD_EX --> UNCAUGHT_HANDLER["Thread.defaultUncaughtExceptionHandler"]
    COROUTINE_EX --> CRT_EX_HANDLER["crtExHandler CoroutineExceptionHandler"]
    UI_EX --> SNACKBAR_MGR["SnackbarManager.showError()"]
    
    UNCAUGHT_HANDLER --> LOG_ERROR["Logger.e()"]
    CRT_EX_HANDLER --> LOG_ERROR
    
    LOG_ERROR --> ERROR_DIALOG["showErrorDialog()"]
    SNACKBAR_MGR --> SNACK_DISPLAY["Snackbar with copy action"]
    
    ERROR_DIALOG --> ACTIVE_DIALOG_REF["AtomicReference<ErrorReportDialog>"]
    ACTIVE_DIALOG_REF --> SWING_DIALOG["ErrorReportDialog JDialog"]
    
    SWING_DIALOG --> REPORT_GITHUB["Report to GitHub"]
    SWING_DIALOG --> CLOSE_DIALOG["Close Dialog"]
    
    SNACK_DISPLAY --> COPY_STACKTRACE["Copy full stacktrace to clipboard"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:45-63](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:23-37]()

### Exception Handler Components

The system provides three main exception handling mechanisms:

**Global Uncaught Exception Handler**
- Set up via `handleUncaughtExceptions()` 
- Catches exceptions in any thread that don't have specific handlers
- Implemented using `Thread.setDefaultUncaughtExceptionHandler()`

**Coroutine Exception Handler** 
- `crtExHandler` provides structured exception handling for coroutines
- Used throughout the UI layer to prevent crashes
- Logs exceptions and shows error dialogs

**UI-Level Error Management**
- `SnackbarManager` handles user-facing error notifications
- Provides copy-to-clipboard functionality for stack traces
- Shows different message types (error, success, assemble errors)

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:54-63](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:45-51]()

## Error Reporting System

The error reporting system provides users with detailed exception information and facilitates bug reporting through GitHub integration.

### Error Dialog Architecture

```mermaid
graph TD
    SHOW_ERROR_DIALOG["showErrorDialog(exception)"]
    ATOMIC_CHECK["activeErrorDialogRef.compareAndSet()"]
    CREATE_DIALOG["new ErrorReportDialog(exception)"]
    
    SHOW_ERROR_DIALOG --> SWING_INVOCATION["SwingUtilities.invokeLater"]
    SWING_INVOCATION --> ATOMIC_CHECK
    ATOMIC_CHECK --> CREATE_DIALOG
    CREATE_DIALOG --> DIALOG_INIT["Dialog initialization"]
    
    DIALOG_INIT --> TITLE_PANEL["Icon + 'An unexpected error occurred'"]
    DIALOG_INIT --> STACKTRACE_AREA["JTextArea with full stacktrace"]
    DIALOG_INIT --> BUTTON_PANEL["Report Issue / Close buttons"]
    
    BUTTON_PANEL --> REPORT_BUTTON["Report Issue"]
    BUTTON_PANEL --> CLOSE_BUTTON["Close"]
    
    REPORT_BUTTON --> GITHUB_ISSUE["openGithubIssue()"]
    GITHUB_ISSUE --> ENCODE_PARAMS["URLEncoder.encode()"]
    ENCODE_PARAMS --> DESKTOP_BROWSE["Desktop.getDesktop().browse()"]
    
    CLOSE_BUTTON --> DISPOSE["dispose()"]
    DISPOSE --> CLEAR_REF["Clear activeErrorDialogRef"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:26-43](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:66-122]()

### GitHub Issue Integration

The error reporting system automatically generates GitHub issues with structured information:

| Field | Content | Source |
|-------|---------|--------|
| Title | Exception message | `exception.message` |
| Bug Description | Template with reproduction steps | Hardcoded template |
| Exception Details | Truncated stacktrace (2000 chars) | `exception.printStackTrace()` |
| Environment Info | App version, OS, Java version | System properties + `dalvikusSettings.getVersion()` |

The issue URL is constructed using URL encoding and opened via `Desktop.getDesktop().browse()`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:124-186]()

## User Notification System

The `SnackbarManager` provides a unified system for displaying user notifications and error messages within the application UI.

### Snackbar Components

```mermaid
graph TD
    SNACKBAR_MGR["SnackbarManager"]
    SNACKBAR_HOST["SnackbarHostState"]
    CLIPBOARD_MGR["Clipboard"]
    COROUTINE_SCOPE["CoroutineScope"]
    RESOURCES["SnackbarResources"]
    
    SNACKBAR_MGR --> SNACKBAR_HOST
    SNACKBAR_MGR --> CLIPBOARD_MGR
    SNACKBAR_MGR --> COROUTINE_SCOPE
    SNACKBAR_MGR --> RESOURCES
    
    SNACKBAR_MGR --> SHOW_ERROR["showError(throwable)"]
    SNACKBAR_MGR --> SHOW_MESSAGE["showMessage(string)"]
    SNACKBAR_MGR --> SHOW_SUCCESS["showSuccess()"]
    SNACKBAR_MGR --> SHOW_ASSEMBLE_ERROR["showAssembleError(errorLines)"]
    
    SHOW_ERROR --> ERROR_SNACK["Snackbar with Copy action"]
    ERROR_SNACK --> COPY_STACKTRACE["Copy full stacktrace"]
    
    SHOW_MESSAGE --> INFO_SNACK["Short duration snackbar"]
    SHOW_SUCCESS --> SUCCESS_SNACK["Success message snackbar"]
    SHOW_ASSEMBLE_ERROR --> ASSEMBLE_SNACK["Line numbers error display"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:16-60]()

### Message Types and Duration

The notification system supports different message categories with appropriate durations and actions:

- **Error Messages**: Long duration, includes copy action for full stacktrace
- **Success Messages**: Short duration, simple dismissal
- **Info Messages**: Short duration, user-provided content
- **Assemble Errors**: Short duration, displays problematic line numbers

All snackbar operations are executed within coroutines using the `crtExHandler` to prevent cascading errors.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:23-59](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:62-67]()