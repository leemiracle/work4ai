<!-- source: DeepWiki mcp.deepwiki.com · repo vaibhavpandeyvpz/apkstudio · page 2 Architecture & Design · fetched 2026-11-16 -->

# Architecture & Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [apkstudio.pro](apkstudio.pro)
- [resources/all.qrc](resources/all.qrc)
- [sources/mainwindow.cpp](sources/mainwindow.cpp)
- [sources/mainwindow.h](sources/mainwindow.h)

</details>



This document explains the overall system architecture and design patterns used throughout APK Studio. It covers the core structural components, design patterns, and how different subsystems interact to provide the integrated development environment for Android reverse engineering.

For details about specific external tool integrations, see [External Tool Integration](#2.1). For information about the worker threading implementation, see [Worker Threading Model](#2.2).

## System Overview

APK Studio follows a traditional desktop IDE architecture built on the Qt framework. The application uses a main window pattern with dockable panels, a central tabbed editor area, and background worker threads for long-running operations. The architecture separates UI concerns from business logic and integrates with external Android development tools through a unified process execution system.

```mermaid
graph TB
    subgraph "Application Layer"
        main["main.cpp<br/>Application Entry Point"]
        splash["SplashWindow<br/>Startup & Tool Detection"]
        mainwin["MainWindow<br/>Central UI Orchestrator"]
    end
    
    subgraph "UI Component Layer"
        dock1["Project Dock<br/>QTreeWidget"]
        dock2["Files Dock<br/>QListView"]  
        dock3["Console Dock<br/>QTextEdit"]
        central["QStackedWidget<br/>Central Area"]
        tabs["QTabWidget<br/>Editor Tabs"]
    end
    
    subgraph "Editor Subsystem"
        source["SourceCodeEdit<br/>Code Editor"]
        hex["HexEdit<br/>Binary Editor"]
        image["ImageViewerWidget<br/>Image Viewer"]
    end
    
    subgraph "Business Logic Layer"
        workers["Worker Classes<br/>Background Operations"]
        settings["Settings System<br/>QSettings Persistence"]
        process["ProcessUtils<br/>External Tool Executor"]
    end
    
    subgraph "Resource Layer"
        themes["Theme System<br/>QSS Stylesheets"]
        syntax["Syntax Highlighting<br/>Definition Files"]
        icons["Icon Resources<br/>Embedded Assets"]
    end
    
    main --> splash
    splash --> mainwin
    mainwin --> dock1
    mainwin --> dock2
    mainwin --> dock3
    mainwin --> central
    central --> tabs
    tabs --> source
    tabs --> hex
    tabs --> image
    mainwin --> workers
    mainwin --> settings
    workers --> process
    mainwin --> themes
    source --> syntax
    mainwin --> icons
```

Sources: [sources/main.cpp](), [sources/mainwindow.cpp:52-114](), [sources/splashwindow.h](), [apkstudio.pro:1-31]()

## Core UI Architecture

The user interface follows Qt's dock widget architecture with `MainWindow` serving as the central coordinator. The main window constructs and manages three primary dock widgets and a central editing area organized as a stacked widget.

```mermaid
graph TB
    subgraph "MainWindow Component Hierarchy"
        MW["MainWindow<br/>QMainWindow"]
        
        MW --> TB["buildMainToolBar()<br/>QToolBar"]
        MW --> MB["buildMenuBar()<br/>QMenuBar"]
        MW --> SB["buildStatusBar()<br/>QStatusBar"]
        MW --> CW["buildCentralWidget()<br/>QStackedWidget"]
        MW --> PD["buildProjectsDock()<br/>QDockWidget"]
        MW --> FD["buildFilesDock()<br/>QDockWidget"]
        MW --> CD["buildConsoleDock()<br/>QDockWidget"]
        
        CW --> EL["Empty Label<br/>No Content State"]
        CW --> TE["QTabWidget<br/>m_TabEditors"]
        
        PD --> PT["QTreeWidget<br/>m_ProjectsTree"]
        FD --> FL["QListView<br/>m_ListOpenFiles"]
        CD --> CE["QTextEdit<br/>m_EditConsole"]
        
        TE --> SCE["SourceCodeEdit<br/>Text Editor"]
        TE --> HE["HexEdit<br/>Binary Editor"]
        TE --> IV["ImageViewerWidget<br/>Image Viewer"]
    end
```

The central widget uses a `QStackedWidget` that switches between an empty state (index 0) and the tabbed editor area (index 1). This pattern allows the application to show helpful instructions when no files are open while providing a rich editing experience when files are loaded.

Sources: [sources/mainwindow.cpp:116-134](), [sources/mainwindow.cpp:279-296](), [sources/mainwindow.h:52-66]()

## Editor Plugin Architecture

APK Studio implements a plugin-like architecture for different file editors. The `MainWindow` class dynamically determines the appropriate editor type based on file extensions and manages editor lifecycle through polymorphic handling.

```mermaid
graph LR
    subgraph "Editor Selection Logic"
        OF["openFile(QString path)<br/>File Type Detection"]
        OF --> IT{"isTextFile()<br/>Extension Check"}
        OF --> II{"isImageFile()<br/>Extension Check"}
        
        IT --> SCE["SourceCodeEdit<br/>Java, XML, Smali, etc."]
        II --> IVW["ImageViewerWidget<br/>PNG, JPEG, GIF"]
        IT --> HEW["HexEdit<br/>Binary Files"]
        II --> HEW
    end
    
    subgraph "Tab Management"
        SCE --> TAB["QTabWidget::addTab()"]
        IVW --> TAB
        HEW --> TAB
        TAB --> FTI["findTabIndex()<br/>Duplicate Check"]
        TAB --> MOF["m_ModelOpenFiles<br/>File List Update"]
    end
```

The system defines file type constants for routing decisions:
- `TEXT_EXTENSIONS`: "java|html|properties|smali|txt|xml|yaml|yml"  
- `IMAGE_EXTENSIONS`: "gif|jpeg|jpg|png"

All other files default to the hex editor for binary viewing and editing capabilities.

Sources: [sources/mainwindow.cpp:41-42](), [sources/mainwindow.cpp:344-365](), [sources/mainwindow.h:120]()

## Configuration and Settings Architecture

APK Studio uses Qt's `QSettings` system for persistent configuration with a hierarchical settings dialog architecture. Settings are organized into functional widgets that handle specific configuration domains.

```mermaid
graph TB
    subgraph "Settings Architecture"
        SD["SettingsDialog<br/>QDialog Container"]
        SD --> TW["QTabWidget<br/>Settings Categories"]
        
        TW --> ASW["AppearanceSettingsWidget<br/>Theme Configuration"]
        TW --> BSW["BinarySettingsWidget<br/>Tool Paths"]
        TW --> SCW["SigningConfigWidget<br/>Keystore Settings"]
        
        ASW --> QS1["QSettings<br/>dark_theme, fonts"]
        BSW --> QS2["QSettings<br/>java_path, apktool_path"]
        SCW --> QS3["QSettings<br/>signing_keystore, alias"]
    end
    
    subgraph "Settings Persistence"
        QS1 --> REG["Registry/Config Files<br/>Per Platform"]
        QS2 --> REG
        QS3 --> REG
        REG --> APP["Application Startup<br/>Setting Restoration"]
    end
```

The settings system integrates with the theming architecture, loading CSS stylesheets based on the `dark_theme` preference and applying them application-wide during startup.

Sources: [sources/settingsdialog.h](), [sources/appearancesettingswidget.h](), [sources/binarysettingswidget.h](), [sources/mainwindow.cpp:65-71]()

## Threading and Worker Architecture

APK Studio implements a consistent worker thread pattern for all long-running operations to maintain UI responsiveness. Each operation type has a dedicated worker class that runs in a separate thread with progress reporting capabilities.

```mermaid
graph LR
    subgraph "Worker Thread Pattern"
        UI["UI Thread<br/>MainWindow Actions"]
        UI --> TH["QThread::create()"]
        UI --> WK["Worker::create()"]
        
        TH --> ST["thread->start()"]
        WK --> MT["worker->moveToThread()"]
        
        ST --> WR["Worker::run()"]
        WR --> PU["ProcessUtils<br/>External Tool Execution"]
        WR --> SIG["Progress Signals"]
        
        SIG --> PD["QProgressDialog<br/>User Feedback"]
        SIG --> MW["MainWindow Slots<br/>Result Handling"]
    end
    
    subgraph "Worker Classes"
        ADW["ApkDecompileWorker<br/>Decompilation"]
        ARW["ApkRecompileWorker<br/>Recompilation"] 
        ASW["ApkSignWorker<br/>APK Signing"]
        AIW["AdbInstallWorker<br/>Device Installation"]
        VRW["VersionResolveWorker<br/>Tool Detection"]
    end
```

Each worker follows the same lifecycle pattern:
1. Create `QThread` and worker instance
2. Move worker to thread with `moveToThread()`
3. Connect worker signals to UI slots
4. Connect thread `started` signal to worker method
5. Connect worker `finished` to thread `quit` and object cleanup
6. Start thread and show progress dialog

Sources: [sources/mainwindow.cpp:393-403](), [sources/apkdecompileworker.h](), [sources/apkrecompileworker.h](), [sources/apksignworker.h](), [sources/adbinstallworker.h]()

## Resource and Theming System

The application embeds all UI resources using Qt's resource system, enabling self-contained deployment. Resources are organized by function with a centralized theming system that supports light and dark modes.

```mermaid
graph TB
    subgraph "Resource Organization"
        QRC["all.qrc<br/>Resource Definition"]
        QRC --> HL["/highlights<br/>Syntax Definitions"]
        QRC --> IC["/icons<br/>UI Icons"]
        QRC --> IM["/images<br/>Application Images"]
        QRC --> ST["/styles<br/>QSS Stylesheets"]
        QRC --> TH["/themes<br/>Theme Definitions"]
        
        HL --> JAVA["java.def"]
        HL --> XML["xml.def"]  
        HL --> SMALI["smali.def"]
        
        ST --> DARK["dark.qss"]
        ST --> LIGHT["light.qss"]
        
        TH --> DARKTH["dark.theme"]
        TH --> LIGHTTH["light.theme"]
    end
    
    subgraph "Theme Application"
        SETTINGS["QSettings<br/>dark_theme preference"]
        SETTINGS --> LOAD["QFile::open()<br/>Load QSS"]
        LOAD --> APPLY["setStyleSheet()<br/>Application-wide"]
    end
```

The theming system loads stylesheets at startup based on user preference, with syntax highlighting definitions loaded on-demand for specific file types in the source code editor.

Sources: [resources/all.qrc:1-44](), [sources/mainwindow.cpp:65-71](), [sources/themedsyntaxhighlighter.h]()

## Build System Architecture

APK Studio uses Qt's qmake build system with platform-specific deployment scripts. The build configuration includes Git-based versioning and cross-platform resource embedding.

```mermaid
graph TB
    subgraph "Build Configuration"
        PRO["apkstudio.pro<br/>qmake Project File"]
        PRO --> QT["Qt Modules<br/>core gui widgets"]
        PRO --> SRC["Source Files<br/>*.cpp *.h"]
        PRO --> RES["Resource Files<br/>*.qrc"]
        PRO --> SUB["Git Submodules<br/>QHexView, DarkStyle"]
        
        PRO --> GIT["Git Integration<br/>Version Extraction"]
        GIT --> DEF["DEFINES<br/>GIT_TAG, GIT_COMMIT"]
    end
    
    subgraph "Platform Deployment"
        LIN["build/linux.sh<br/>linuxdeployqt"]
        MAC["build/osx.sh<br/>macdeployqt"]
        WIN["build/windows.bat<br/>windeployqt"]
        
        LIN --> APP["AppImage Package"]
        MAC --> DMG["DMG Package"]
        WIN --> ZIP["ZIP Package"]
    end
```

The build system extracts Git metadata at compile time to embed version information directly into the application binary, enabling runtime version reporting without external dependencies.

Sources: [apkstudio.pro:103-126](), [build/linux.sh](), [build/osx.sh](), [build/windows.bat]()

---

