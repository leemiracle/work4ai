# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This document provides a high-level introduction to APK Studio, explaining its purpose as an Android reverse-engineering IDE, core capabilities, and system architecture. For detailed information about specific subsystems, see [Architecture & Design](#2), [User Interface Components](#3), and [Core Features](#4).

## What is APK Studio

APK Studio is an open-source, cross-platform integrated development environment (IDE) built using the Qt framework for reverse-engineering Android application packages (APK files). It provides a comprehensive toolset that allows security researchers, developers, and analysts to decompile, analyze, modify, recompile, sign, and install Android applications.

The application serves as a unified interface that orchestrates multiple external Android development tools while providing an intuitive IDE-like experience with syntax highlighting, file management, and project organization capabilities.

**Sources:** [README.md:9-9](), [docs/index.html:34-34]()

## Core Capabilities

APK Studio provides the following key functionality for Android reverse engineering:

| Capability | Description | External Tools Used |
|------------|-------------|-------------------|
| **APK Decompilation** | Extract and decompile APK files into readable source code and resources | `apktool`, `jadx` |
| **Code Editing** | Built-in editors with syntax highlighting for Java, Smali, XML, and YAML files | Native Qt editors |
| **Binary Analysis** | Hex editor for analyzing binary files and resources | `QHexView` component |
| **Image Viewing** | Built-in viewer for common image formats (GIF, JPG, PNG) | Native Qt image handling |
| **APK Recompilation** | Rebuild modified projects back into APK files | `apktool` |
| **Digital Signing** | Sign APK files with custom or debug certificates | `uber-apk-signer` |
| **Device Installation** | Install APK files directly to connected Android devices | Android Debug Bridge (`adb`) |

**Sources:** [README.md:36-39]()

## System Architecture Overview

The following diagram illustrates the main architectural components of APK Studio and how they interact:

```mermaid
graph TB
    subgraph "APK Studio Application"
        MW["MainWindow<br/>(Central UI Controller)"]
        
        subgraph "UI Layer"
            PD["ProjectDock<br/>(File Tree Navigation)"]
            FD["FilesDock<br/>(Open Files Panel)"]
            CD["ConsoleDock<br/>(Command Output)"]
            TE["QTabWidget<br/>(Editor Tabs Container)"]
        end
        
        subgraph "Editor Components"
            SCE["SourceCodeEdit<br/>(Code Editor)"]
            HE["HexEdit<br/>(Binary Editor)"]  
            IV["ImageViewerWidget<br/>(Image Display)"]
        end
        
        subgraph "Worker Threads"
            DW["ApkDecompileWorker"]
            RW["ApkRecompileWorker"]
            SW["ApkSignWorker"]
            IW["AdbInstallWorker"]
        end
        
        subgraph "System Integration"
            PU["ProcessUtils<br/>(External Tool Executor)"]
            CFG["QSettings<br/>(Configuration Management)"]
        end
    end
    
    subgraph "External Dependencies"
        AT["apktool<br/>(APK Processing)"]
        JX["jadx<br/>(Java Decompiler)"]
        UAS["uber-apk-signer<br/>(APK Signing)"]
        ADB["adb<br/>(Device Communication)"]
        JAVA["Java Runtime Environment"]
    end
    
    MW --> PD
    MW --> FD  
    MW --> CD
    MW --> TE
    
    TE --> SCE
    TE --> HE
    TE --> IV
    
    MW --> DW
    MW --> RW
    MW --> SW
    MW --> IW
    
    DW --> PU
    RW --> PU
    SW --> PU
    IW --> PU
    
    PU --> AT
    PU --> JX
    PU --> UAS
    PU --> ADB
    PU --> JAVA
```

**Sources:** Based on system architecture analysis from provided diagrams

## Technology Stack

APK Studio is built using the following core technologies:

### Primary Framework
- **Qt Framework (5.12+)**: Cross-platform application framework providing UI components, threading, and system integration
- **C++**: Primary programming language for application logic
- **Qt Designer**: Used for UI layout design

### Key Qt Components Used
- `QMainWindow`: Application main window container
- `QDockWidget`: Dockable panels for project navigation and console output  
- `QTabWidget`: Tabbed editor interface
- `QStackedWidget`: Central content area management
- `QSettings`: Configuration persistence
- `QThread`: Background worker thread management

### Third-Party Qt Components
- **QHexView**: Hex editor widget for binary file analysis
- **Qt-Frameless-Window-DarkStyle**: Dark theme implementation

**Sources:** [README.md:52-53]()

## External Tool Dependencies

APK Studio functions as an orchestrator for several specialized Android development tools:

```mermaid
graph LR
    subgraph "APK Studio Core"
        PU["ProcessUtils<br/>(Command Executor)"]
    end
    
    subgraph "Android Tools"
        AT["apktool<br/>(APK Decompile/Recompile)"]
        JX["jadx<br/>(Java Source Generation)"]
        UAS["uber-apk-signer<br/>(APK Signing)"]
        ADB["adb<br/>(Device Communication)"]
    end
    
    subgraph "Runtime Requirements"
        JAVA["Java Runtime Environment<br/>(Required for jadx)"]
        ANDROID_SDK["Android SDK<br/>(Provides adb)"]
    end
    
    PU --> AT
    PU --> JX
    PU --> UAS
    PU --> ADB
    
    JX --> JAVA
    ADB --> ANDROID_SDK
```

### Tool Descriptions

| Tool | Purpose | Version Resolution |
|------|---------|------------------|
| **apktool** | Primary APK decompilation and recompilation engine | Detected via `VersionResolveWorker` |
| **jadx** | Converts Android bytecode to Java source code | Requires `JAVA_HOME` environment variable |
| **uber-apk-signer** | Signs APK files with certificates for installation | Standalone Java application |
| **adb** | Android Debug Bridge for device communication | Part of Android SDK |

**Sources:** [README.md:42-42](), [README.md:48-50]()

## Cross-Platform Support

APK Studio supports the following platforms with automated build and deployment:

| Platform | Build System | Package Format | CI/CD Platform |
|----------|--------------|----------------|----------------|
| **Linux** | qmake + linuxdeployqt | AppImage (.AppImage) | Travis CI |
| **macOS** | qmake + macdeployqt | Disk Image (.dmg) | Travis CI |  
| **Windows** | qmake + windeployqt | ZIP Archive (.zip) | AppVeyor |

**Sources:** [README.md:35-35]()

## Project Status

⚠️ **Important Note**: APK Studio is currently marked as unmaintained by its original developers. The project remains available for use and community contributions, but active development has been suspended.

**Sources:** [README.md:30-32]()

---

# Page: Architecture & Design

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

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/processutils.cpp](sources/processutils.cpp)
- [sources/processutils.h](sources/processutils.h)

</details>



## Purpose and Scope

This document explains how APK Studio integrates with external Android development tools to perform core operations like APK decompilation, recompilation, signing, and device installation. The integration is primarily handled through the `ProcessUtils` class, which provides a unified interface for executing external commands and managing tool configurations.

For information about how these tools are used in the complete APK processing workflow, see [APK Processing Pipeline](#4.1). For details about the threaded execution of these tools, see [Worker Threading Model](#2.2). For user configuration of tool paths, see [Settings & Configuration](#3.2).

## External Tools Overview

APK Studio relies on several external tools from the Android ecosystem:

| Tool | Purpose | File Type | Configuration Method |
|------|---------|-----------|---------------------|
| **apktool** | APK decompilation and recompilation | JAR file | Path stored in settings |
| **jadx** | Java source code decompilation | Executable | Path stored in settings |
| **adb** | Android Debug Bridge for device communication | Executable | Auto-discovery or manual path |
| **uber-apk-signer** | APK signing and verification | JAR file | Path stored in settings |
| **java** | Java Runtime Environment | Executable | Auto-discovery or manual path |

Sources: [sources/processutils.cpp:34-134](), [sources/processutils.h:29-40]()

## ProcessUtils Architecture

The external tool integration is centralized through the `ProcessUtils` class and `ProcessOutput` singleton, providing a clean abstraction layer between APK Studio's UI and the underlying command-line tools.

### Core Integration Components

```mermaid
graph TB
    subgraph "APK Studio Core"
        Workers["Worker Classes<br/>(ApkDecompileWorker, etc.)"]
        UI["UI Components<br/>(MainWindow, Dialogs)"]
    end
    
    subgraph "Integration Layer"
        ProcessUtils["ProcessUtils<br/>Static Tool Interface"]
        ProcessOutput["ProcessOutput<br/>Singleton Event Handler"]
        ProcessResult["ProcessResult<br/>Command Result Structure"]
    end
    
    subgraph "System Layer"
        QProcess["QProcess<br/>Qt Process Execution"]
        QSettings["QSettings<br/>Tool Path Storage"]
        FileSystem["File System<br/>Tool Discovery"]
    end
    
    subgraph "External Tools"
        apktool["apktool.jar"]
        jadx["jadx executable"]
        adb["adb executable"]
        uas["uber-apk-signer.jar"]
        java["java executable"]
    end
    
    Workers --> ProcessUtils
    UI --> ProcessUtils
    
    ProcessUtils --> ProcessOutput
    ProcessUtils --> ProcessResult
    ProcessUtils --> QProcess
    ProcessUtils --> QSettings
    ProcessUtils --> FileSystem
    
    QProcess --> apktool
    QProcess --> jadx
    QProcess --> adb
    QProcess --> uas
    QProcess --> java
```

Sources: [sources/processutils.h:9-27](), [sources/processutils.cpp:13-32]()

## Tool Discovery and Configuration

The `ProcessUtils` class implements a two-tier discovery system for external tools:

1. **Settings-based paths**: User-configured absolute paths stored in `QSettings`
2. **PATH environment search**: Automatic discovery using system PATH

### Tool Path Resolution Methods

```mermaid
flowchart TD
    Start["Tool Request<br/>(e.g., adbExe())"] --> CheckSettings["Check QSettings<br/>for configured path"]
    
    CheckSettings --> SettingsExists{"Settings path<br/>exists?"}
    SettingsExists -->|Yes| ValidateFile["QFile::exists()<br/>validation"]
    ValidateFile --> FileValid{"File valid?"}
    FileValid -->|Yes| ReturnSettings["Return configured path"]
    
    SettingsExists -->|No| SearchPath["findInPath()<br/>system search"]
    FileValid -->|No| SearchPath
    
    SearchPath --> RunWhich["Execute 'which'/'where'<br/>command"]
    RunWhich --> ParseResult["Parse command output"]
    ParseResult --> FoundInPath{"Tool found<br/>in PATH?"}
    
    FoundInPath -->|Yes| ReturnPath["Return discovered path"]
    FoundInPath -->|No| ReturnEmpty["Return empty QString"]
    
    ReturnSettings --> End["Tool path available"]
    ReturnPath --> End
    ReturnEmpty --> End
```

Sources: [sources/processutils.cpp:34-94](), [sources/processutils.cpp:55-72]()

## Command Execution System

The central `runCommand()` method provides standardized execution of external tools with consistent error handling and output processing.

### ProcessResult Structure

The `ProcessResult` struct captures comprehensive command execution information:

```cpp
struct ProcessResult {
    int code;           // Exit code (0 = success, -1 = failed to start)
    QStringList error;  // Standard error lines
    QStringList output; // Standard output lines
};
```

### Command Execution Flow

```mermaid
sequenceDiagram
    participant Caller as "Worker/UI Component"
    participant ProcessUtils as "ProcessUtils::runCommand()"
    participant ProcessOutput as "ProcessOutput singleton"
    participant QProcess as "QProcess"
    participant Tool as "External Tool"
    
    Caller->>ProcessUtils: runCommand(exe, args, timeout)
    ProcessUtils->>ProcessOutput: emitCommandStarting(exe, args)
    ProcessOutput->>Caller: commandStarting signal
    
    ProcessUtils->>QProcess: start(exe, args)
    QProcess->>Tool: execute command
    
    alt Process starts successfully
        ProcessUtils->>QProcess: waitForStarted(timeout)
        ProcessUtils->>QProcess: waitForFinished(timeout)
        QProcess->>ProcessUtils: exit code + output
    else Process fails to start or times out
        ProcessUtils->>QProcess: kill()
        ProcessUtils->>ProcessUtils: set code = -1
    end
    
    ProcessUtils->>ProcessOutput: emitCommandFinished(result)
    ProcessOutput->>Caller: commandFinished signal
    ProcessUtils->>Caller: return ProcessResult
```

Sources: [sources/processutils.cpp:102-127](), [sources/processutils.h:9-13]()

## Individual Tool Integration

### Java Runtime Environment

Java is essential for executing JAR-based tools like `apktool` and `uber-apk-signer`.

**Key Methods:**
- `javaExe()`: Locates Java executable with fallback to PATH discovery
- `javaHeapSize()`: Returns configured heap size (default 256MB)

**Configuration:** [sources/processutils.cpp:81-100]()

### Android Debug Bridge (adb)

Handles device communication for APK installation and device management.

**Method:** `adbExe()` - Platform-aware executable discovery (`adb.exe` on Windows)

**Configuration:** [sources/processutils.cpp:34-46]()

### APK Tool (apktool)

Java-based tool for APK decompilation and recompilation operations.

**Method:** `apktoolJar()` - Returns configured JAR file path

**Usage Pattern:** Executed via Java runtime with heap size configuration

**Configuration:** [sources/processutils.cpp:48-53]()

### Java Decompiler (jadx)

Converts DEX bytecode to readable Java source code.

**Method:** `jadxExe()` - Returns configured executable path

**Configuration:** [sources/processutils.cpp:74-79]()

### Uber APK Signer

Handles APK signing with various keystore formats and signature schemes.

**Method:** `uberApkSignerJar()` - Returns configured JAR file path

**Usage Pattern:** Executed via Java runtime for signing operations

**Configuration:** [sources/processutils.cpp:129-134]()

## Process Event System

The `ProcessOutput` singleton provides application-wide visibility into external tool execution through Qt's signals and slots mechanism.

### Event Notifications

- `commandStarting(exe, args)`: Emitted when a command begins execution
- `commandFinished(ProcessResult)`: Emitted when a command completes

This allows UI components like the console dock to display real-time command execution status and output.

**Implementation:** [sources/processutils.cpp:15-32](), [sources/processutils.h:15-27]()

Sources: [sources/processutils.cpp:1-135](), [sources/processutils.h:1-44]()

---

# Page: Worker Threading Model

# Worker Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/fugue/edit-signiture.png](resources/fugue/edit-signiture.png)
- [sources/adbinstallworker.cpp](sources/adbinstallworker.cpp)
- [sources/adbinstallworker.h](sources/adbinstallworker.h)
- [sources/apkdecompiledialog.cpp](sources/apkdecompiledialog.cpp)
- [sources/apkdecompiledialog.h](sources/apkdecompiledialog.h)
- [sources/apkdecompileworker.cpp](sources/apkdecompileworker.cpp)
- [sources/apkdecompileworker.h](sources/apkdecompileworker.h)
- [sources/apkrecompileworker.cpp](sources/apkrecompileworker.cpp)
- [sources/apkrecompileworker.h](sources/apkrecompileworker.h)
- [sources/apksignworker.cpp](sources/apksignworker.cpp)
- [sources/apksignworker.h](sources/apksignworker.h)
- [sources/versionresolveworker.h](sources/versionresolveworker.h)

</details>



## Purpose and Scope

This document explains APK Studio's asynchronous worker threading system that keeps the user interface responsive during long-running APK processing operations. The worker model enables background execution of external Android development tools while providing progress feedback and error handling through Qt's signal-slot mechanism.

For details about the external tools themselves, see [External Tool Integration](#2.1). For the complete APK processing workflow, see [APK Processing Pipeline](#4.1).

## Threading Architecture Overview

APK Studio implements a worker-based threading model where each major operation runs in a separate thread to prevent UI blocking. The system uses Qt's `QObject`-based threading with signal-slot communication for thread-safe interaction between background workers and the main UI thread.

### Worker Thread Architecture

```mermaid
graph TB
    subgraph "Main UI Thread"
        MW["MainWindow"]
        DD["ApkDecompileDialog"]
        CD["Console Dock"]
    end
    
    subgraph "Worker Thread Pool"
        DW["ApkDecompileWorker"]
        RW["ApkRecompileWorker"] 
        SW["ApkSignWorker"]
        IW["AdbInstallWorker"]
        VW["VersionResolveWorker"]
    end
    
    subgraph "Process Execution Layer"
        PU["ProcessUtils"]
        EXT["External Tools<br/>(apktool, jadx, adb, etc)"]
    end
    
    MW --> DD
    DD --> DW
    MW --> RW
    MW --> SW
    MW --> IW
    MW --> VW
    
    DW --> PU
    RW --> PU
    SW --> PU
    IW --> PU
    VW --> PU
    
    PU --> EXT
    
    DW -.->|"signals"| MW
    RW -.->|"signals"| MW
    SW -.->|"signals"| MW
    IW -.->|"signals"| MW
    VW -.->|"signals"| MW
    
    DW -.->|"progress"| CD
    RW -.->|"progress"| CD
    SW -.->|"progress"| CD
    IW -.->|"progress"| CD
```

Sources: [sources/apkdecompileworker.h:1-26](), [sources/apkrecompileworker.h:1-22](), [sources/apksignworker.h:1-26](), [sources/adbinstallworker.h:1-21](), [sources/versionresolveworker.h:1-18]()

## Worker Class Patterns

All worker classes follow a consistent pattern inheriting from `QObject` and implementing a standardized interface for background operations.

### Common Worker Interface

| Worker Class | Primary Method | Purpose |
|--------------|----------------|---------|
| `ApkDecompileWorker` | `decompile()` | Decompile APK using apktool and jadx |
| `ApkRecompileWorker` | `recompile()` | Rebuild APK from decompiled source |
| `ApkSignWorker` | `sign()` | Sign APK with keystore credentials |
| `AdbInstallWorker` | `install()` | Install APK to connected device |
| `VersionResolveWorker` | `resolve()` | Detect external tool versions |

### Worker Lifecycle and Signal Flow

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant Worker as "Worker Thread"
    participant PU as "ProcessUtils"
    participant Tool as "External Tool"
    
    UI->>Worker: "moveToThread()"
    UI->>Worker: "start operation"
    Worker->>UI: "started()"
    
    Worker->>PU: "runCommand()"
    PU->>Tool: "execute process"
    Tool-->>PU: "process output"
    PU-->>Worker: "ProcessResult"
    
    alt "Success"
        Worker->>UI: "operationFinished(result)"
    else "Failure"  
        Worker->>UI: "operationFailed(error)"
    end
    
    Worker->>UI: "finished()"
    UI->>Worker: "deleteLater()"
```

Sources: [sources/apkdecompileworker.cpp:10-59](), [sources/apkrecompileworker.cpp:10-40](), [sources/apksignworker.cpp:10-46](), [sources/adbinstallworker.cpp:10-33]()

## Signal-Based Communication

Workers communicate with the UI thread exclusively through Qt signals to ensure thread safety. Each worker emits a standard set of lifecycle signals plus operation-specific signals.

### Standard Lifecycle Signals

All workers emit these common signals:

- `started()` - Emitted when operation begins
- `finished()` - Emitted when operation completes (success or failure)

### Operation-Specific Signals

Each worker type emits specialized signals for its operation:

#### ApkDecompileWorker Signals
```cpp
void decompileFailed(const QString &apk);
void decompileFinished(const QString &apk, const QString &folder);
void decompileProgress(const int percent, const QString &message);
```

#### ApkRecompileWorker Signals  
```cpp
void recompileFailed(const QString &folder);
void recompileFinished(const QString &folder);
```

#### ApkSignWorker Signals
```cpp
void signFailed(const QString &apk);
void signFinished(const QString &apk);
```

#### AdbInstallWorker Signals
```cpp
void installFailed(const QString &apk);
void installFinished(const QString &apk);
```

Sources: [sources/apkdecompileworker.h:18-24](), [sources/apkrecompileworker.h:15-20](), [sources/apksignworker.h:19-24](), [sources/adbinstallworker.h:14-19]()

## External Process Execution

All workers delegate actual external tool execution to the `ProcessUtils` class, which provides a unified interface for running command-line tools with proper error handling and output capture.

### Process Execution Flow

```mermaid
graph TB
    subgraph "Worker Implementation"
        W1["ApkDecompileWorker::decompile()"]
        W2["ApkRecompileWorker::recompile()"]
        W3["ApkSignWorker::sign()"]
        W4["AdbInstallWorker::install()"]
    end
    
    subgraph "ProcessUtils Layer"
        JE["javaExe()"]
        AE["adbExe()"]
        AT["apktoolJar()"]
        JX["jadxExe()"]
        UAS["uberApkSignerJar()"]
        RC["runCommand()"]
    end
    
    subgraph "External Commands"
        JAVA["java -jar apktool.jar"]
        JADX["jadx -r -d"]
        ADB["adb install"]
        UAS_CMD["java -jar uber-apk-signer.jar"]
    end
    
    W1 --> JE
    W1 --> AT
    W1 --> JX
    W2 --> JE
    W2 --> AT
    W3 --> JE
    W3 --> UAS
    W4 --> AE
    
    JE --> RC
    AE --> RC
    AT --> RC
    JX --> RC
    UAS --> RC
    
    RC --> JAVA
    RC --> JADX
    RC --> ADB
    RC --> UAS_CMD
```

Sources: [sources/apkdecompileworker.cpp:16-52](), [sources/apkrecompileworker.cpp:16-30](), [sources/apksignworker.cpp:16-36](), [sources/adbinstallworker.cpp:16-23]()

## Error Handling and Progress Reporting

The worker system implements comprehensive error handling and progress reporting for long-running operations.

### Error Handling Pattern

Workers validate external tool availability before execution and emit failure signals when tools are missing or processes fail:

```cpp
// Example from ApkDecompileWorker
const QString java = ProcessUtils::javaExe();
const QString apktool = ProcessUtils::apktoolJar();
if (java.isEmpty() || apktool.isEmpty()) {
    emit decompileFailed(m_Apk);
    return;
}
```

### Progress Reporting

`ApkDecompileWorker` provides detailed progress updates during multi-step operations:

- 25% - "Running apktool..."
- 75% - "Running jadx..." (if Java decompilation enabled)

Progress updates are emitted via `decompileProgress(int percent, QString message)` signal for UI display.

Sources: [sources/apkdecompileworker.cpp:16-21](), [sources/apkdecompileworker.cpp:22-24](), [sources/apkdecompileworker.cpp:44-45]()

## Worker Configuration and Parameters

Workers are configured through constructor parameters that specify operation details and user preferences.

### Configuration Examples

| Worker | Key Configuration Parameters |
|--------|------------------------------|
| `ApkDecompileWorker` | `apk`, `folder`, `smali`, `resources`, `java` flags |
| `ApkRecompileWorker` | `folder`, `aapt2` flag |
| `ApkSignWorker` | `apk`, `keystore`, `keystorePassword`, `alias`, `aliasPassword`, `zipalign` |
| `AdbInstallWorker` | `apk` file path |

Configuration parameters are stored as private member variables and used during operation execution to customize external tool arguments.

Sources: [sources/apkdecompileworker.cpp:5-8](), [sources/apkrecompileworker.cpp:5-8](), [sources/apksignworker.cpp:5-8](), [sources/adbinstallworker.cpp:5-8]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/mainwindow.cpp](sources/mainwindow.cpp)
- [sources/mainwindow.h](sources/mainwindow.h)

</details>



This document covers the main user interface components that comprise the APK Studio IDE. It focuses on the Qt-based GUI architecture centered around the `MainWindow` class and its constituent widgets including dock panels, editors, menus, and status indicators.

For information about specific file editor implementations, see [File Editors](#3.1). For configuration dialogs and settings management, see [Settings & Configuration](#3.2). For application initialization and startup UI, see [Application Startup](#3.3).

## Main Window Architecture

The `MainWindow` class serves as the central orchestrator for all UI components in APK Studio. It inherits from `QMainWindow` and coordinates between dock widgets, central content area, menu systems, and status displays.

```mermaid
graph TB
    MainWindow["MainWindow<br/>QMainWindow"]
    
    subgraph "Dock Widgets"
        ProjectDock["m_DockProject<br/>QDockWidget"]
        FilesDock["m_DockFiles<br/>QDockWidget"]  
        ConsoleDock["m_DockConsole<br/>QDockWidget"]
    end
    
    subgraph "Central Area"
        CentralStack["m_CentralStack<br/>QStackedWidget"]
        EmptyLabel["Empty Label<br/>No files open"]
        TabEditors["m_TabEditors<br/>QTabWidget"]
    end
    
    subgraph "Menu System"
        MenuBar["QMenuBar"]
        MainToolBar["QToolBar"]
    end
    
    subgraph "Status Display"
        StatusBar["QStatusBar"]
        StatusCursor["m_StatusCursor<br/>Line:Column"]
        StatusMessage["m_StatusMessage<br/>Status Text"]
    end
    
    MainWindow --> ProjectDock
    MainWindow --> FilesDock
    MainWindow --> ConsoleDock
    MainWindow --> CentralStack
    MainWindow --> MenuBar
    MainWindow --> MainToolBar
    MainWindow --> StatusBar
    
    CentralStack --> EmptyLabel
    CentralStack --> TabEditors
    
    StatusBar --> StatusCursor
    StatusBar --> StatusMessage
```

Sources: [sources/mainwindow.h:18-130](), [sources/mainwindow.cpp:52-114]()

The main window construction follows a systematic approach where each major UI area is built through dedicated methods:

| Component | Build Method | Purpose |
|-----------|--------------|---------|
| Central Widget | `buildCentralWidget()` | Stacked widget with empty state and tabbed editors |
| Project Dock | `buildProjectsDock()` | File tree navigation for decompiled projects |
| Files Dock | `buildFilesDock()` | List of currently open files |
| Console Dock | `buildConsoleDock()` | Command output and process logging |
| Main Toolbar | `buildMainToolBar()` | Primary action buttons |
| Menu Bar | `buildMenuBar()` | Complete menu system |
| Status Bar | `buildStatusBar()` | Tool versions and cursor position |

Sources: [sources/mainwindow.cpp:116-323]()

## Dock Widget System

APK Studio uses three primary dock widgets positioned around the main content area to provide auxiliary functionality.

### Project Dock

The Project Dock contains a `QTreeWidget` (`m_ProjectsTree`) that displays the hierarchical structure of decompiled APK projects. It supports three item types defined in the `TreeItemType` enum:

```mermaid
graph TB
    ProjectDock["m_DockProject<br/>\"Projects\""]
    ProjectsTree["m_ProjectsTree<br/>QTreeWidget"]
    
    subgraph "Tree Item Types"
        Project["Project<br/>Root folder"]
        Folder["Folder<br/>Directory node"] 
        File["File<br/>Leaf node"]
    end
    
    ProjectDock --> ProjectsTree
    ProjectsTree --> Project
    ProjectsTree --> Folder
    ProjectsTree --> File
```

Sources: [sources/mainwindow.h:22-26](), [sources/mainwindow.cpp:279-296]()

The tree widget is configured with custom context menus [sources/mainwindow.cpp:932-1005]() and supports double-click file opening [sources/mainwindow.cpp:1007-1022](). Item data is stored using `Qt::UserRole + 1` for type and `Qt::UserRole + 2` for file paths.

### Files Dock

The Files Dock provides a list view (`m_ListOpenFiles`) of currently open files backed by a `QStandardItemModel` (`m_ModelOpenFiles`). This allows users to quickly switch between open editors without using tabs.

Sources: [sources/mainwindow.cpp:169-183]()

### Console Dock

The Console Dock displays command output from external tools through a read-only `QTextEdit` (`m_EditConsole`). It uses color-coded output with monospace fonts and connects to the `ProcessOutput` singleton for real-time command feedback.

The console uses predefined color constants for different output types:
- `COLOR_CODE`: Process exit codes
- `COLOR_COMMAND`: Command lines being executed  
- `COLOR_OUTPUT`: Standard output
- `COLOR_ERROR`: Error messages

Sources: [sources/mainwindow.cpp:36-39](), [sources/mainwindow.cpp:136-167](), [sources/mainwindow.cpp:666-698]()

## Central Content Area

The central area uses a `QStackedWidget` (`m_CentralStack`) to switch between an empty state and the main editor interface.

```mermaid
graph TB
    CentralStack["m_CentralStack<br/>QStackedWidget"]
    
    subgraph "Stack Index 0"
        EmptyLabel["Empty Label<br/>\"No files open\"<br/>QLabel"]
    end
    
    subgraph "Stack Index 1"
        TabEditors["m_TabEditors<br/>QTabWidget"]
        
        subgraph "Editor Widgets"
            SourceCodeEdit["SourceCodeEdit<br/>Text Editor"]
            HexEdit["HexEdit<br/>Binary Editor"]
            ImageViewer["ImageViewerWidget<br/>Image Display"]
        end
    end
    
    CentralStack --> EmptyLabel
    CentralStack --> TabEditors
    
    TabEditors --> SourceCodeEdit
    TabEditors --> HexEdit
    TabEditors --> ImageViewer
```

Sources: [sources/mainwindow.cpp:116-134]()

File type detection determines which editor to use based on file extensions:
- `IMAGE_EXTENSIONS`: "gif|jpeg|jpg|png" → `ImageViewerWidget`
- `TEXT_EXTENSIONS`: "java|html|properties|smali|txt|xml|yaml|yml" → `SourceCodeEdit` 
- All other files → `HexEdit`

Sources: [sources/mainwindow.cpp:41-42](), [sources/mainwindow.cpp:1054-1068]()

## Menu and Toolbar System

APK Studio provides both a comprehensive menu bar and a streamlined toolbar for common operations.

### Menu Structure

The menu bar is organized into six main menus:

| Menu | Key Actions | Purpose |
|------|-------------|---------|
| File | New, Open, Save, Close | File operations |
| Edit | Undo, Redo, Copy, Paste, Find | Text editing |
| View | Project, Files, Console | UI panel visibility |
| Project | Build, Sign, Install | APK processing |
| Help | About, Documentation, Feedback | User assistance |

Sources: [sources/mainwindow.cpp:205-277]()

### Action Management

The main window maintains numerous `QAction` pointers for enabling/disabling functionality based on context. Key action states are updated in response to:
- Tab changes [sources/mainwindow.cpp:836-894]()
- Tree selection changes [sources/mainwindow.cpp:1024-1037]()
- Editor cursor position changes [sources/mainwindow.cpp:700-710]()

### Main Toolbar

The toolbar provides quick access to primary operations with large 48x48 pixel icons:

```mermaid
graph LR
    Toolbar["Main Toolbar<br/>Qt::LeftToolBarArea"]
    
    OpenAPK["Open APK<br/>icons8-android-os-48.png"]
    OpenFolder["Open Folder<br/>icons8-folder-48.png"]
    Separator1["---"]
    Settings["Settings<br/>icons8-gear-48.png"]
    Spacer["Expanding Spacer"]
    Build["Project Build<br/>icons8-hammer-48.png"]
    Install["Project Install<br/>icons8-software-installer-48.png"]
    
    Toolbar --> OpenAPK
    Toolbar --> OpenFolder
    Toolbar --> Separator1
    Toolbar --> Settings
    Toolbar --> Spacer
    Toolbar --> Build
    Toolbar --> Install
```

Sources: [sources/mainwindow.cpp:185-203]()

## Status Bar Components

The status bar displays tool version information and editor state using a custom layout with visual separators.

### Tool Version Display

The left side shows versions of external dependencies passed during initialization:
- Java runtime version
- Apktool version  
- Jadx decompiler version
- ADB (Android Debug Bridge) version
- Uber APK Signer version

### Editor State Display

The right side shows:
- `m_StatusCursor`: Current cursor position as "line:column"
- `m_StatusMessage`: General status messages like "Ready!" or operation results

Sources: [sources/mainwindow.cpp:298-323](), [sources/mainwindow.cpp:700-710]()

## UI State Management

The main window handles application state persistence through `QSettings`:

- Window geometry and maximized state [sources/mainwindow.cpp:325-342]()
- Dock widget visibility and layout [sources/mainwindow.cpp:77-83]()
- Open file restoration on startup [sources/mainwindow.cpp:84-92]()
- Theme application (dark/light) [sources/mainwindow.cpp:65-71]()

The UI automatically adapts to missing external tools by showing a requirements dialog on startup when dependencies are not found [sources/mainwindow.cpp:92-113]().

---

# Page: File Editors

# File Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/about.html](resources/about.html)
- [resources/checkerboard.png](resources/checkerboard.png)
- [resources/html.def](resources/html.def)
- [resources/properties.def](resources/properties.def)
- [resources/yaml.def](resources/yaml.def)
- [sources/appearancesettingswidget.h](sources/appearancesettingswidget.h)
- [sources/flickcharm.cpp](sources/flickcharm.cpp)
- [sources/flickcharm.h](sources/flickcharm.h)
- [sources/hexedit.cpp](sources/hexedit.cpp)
- [sources/hexedit.h](sources/hexedit.h)
- [sources/imageviewerwidget.cpp](sources/imageviewerwidget.cpp)
- [sources/imageviewerwidget.h](sources/imageviewerwidget.h)
- [sources/sourcecodeedit.cpp](sources/sourcecodeedit.cpp)
- [sources/sourcecodeedit.h](sources/sourcecodeedit.h)

</details>



This document covers the specialized file editor components that provide the core editing experience in APK Studio. These editors handle different file types encountered during Android application reverse engineering, including source code, binary files, and images.

For information about the overall UI architecture and how editors integrate with the main interface, see [User Interface Components](#3). For details about syntax highlighting and theming applied to these editors, see [Syntax Highlighting & Theming](#4.2).

## Editor Architecture Overview

APK Studio implements three specialized editor types, each optimized for different file formats commonly found in Android applications:

```mermaid
graph TB
    subgraph "File Editor System"
        MW["MainWindow<br/>Central Coordinator"]
        TE["QTabWidget<br/>Editor Tabs"]
        
        subgraph "Editor Types"
            SCE["SourceCodeEdit<br/>+ SourceCodeSidebarWidget"]
            HE["HexEdit<br/>+ QHexView"]
            IV["ImageViewerWidget<br/>+ FlickCharm"]
        end
        
        subgraph "Support Components"
            TSH["ThemedSyntaxHighlighter<br/>Syntax Coloring"]
            FC["FlickCharm<br/>Smooth Scrolling"]
            QHV["QHexView<br/>Binary Display"]
        end
        
        subgraph "File Operations"
            FO["File Open/Save<br/>Common Interface"]
        end
    end
    
    MW --> TE
    TE --> SCE
    TE --> HE  
    TE --> IV
    
    SCE --> TSH
    IV --> FC
    HE --> QHV
    
    SCE --> FO
    HE --> FO
    IV --> FO
```

**Sources:** [sources/sourcecodeedit.h:8-40](), [sources/hexedit.h:7-18](), [sources/imageviewerwidget.h:10-30]()

## Source Code Editor

The `SourceCodeEdit` class provides a feature-rich code editing experience for text-based files like Java source, Smali bytecode, XML manifests, and configuration files.

### Core Features

| Feature | Implementation | Keyboard Shortcut |
|---------|---------------|-------------------|
| Syntax Highlighting | `ThemedSyntaxHighlighter` integration | - |
| Line Numbers | `SourceCodeSidebarWidget` sidebar | - |
| Smart Indentation | Custom tab handling with configurable spaces | `Tab`/`Shift+Tab` |
| Text Case Transform | Upper/lowercase conversion | `Ctrl+U`/`Ctrl+Shift+U` |
| Line Movement | Move selected lines up/down | `Ctrl+Shift+Up/Down` |
| Zoom Control | Font size adjustment | `Ctrl+Scroll` |
| Smart Home/End | Context-aware cursor positioning | `Home`/`End` |

### Editor Configuration

The source code editor adapts to platform conventions and user preferences:

```mermaid
graph LR
    subgraph "Platform Fonts"
        WIN["Windows<br/>Courier New"]
        MAC["macOS<br/>Monaco"]  
        LIN["Linux<br/>Ubuntu Mono"]
    end
    
    subgraph "QSettings Configuration"
        EF["editor_font<br/>Font Family"]
        EFS["editor_font_size<br/>Font Size (default: 10)"]
        EW["editor_whitespaces<br/>Show Whitespace"]
        DT["dark_theme<br/>Theme Selection"]
    end
    
    subgraph "Editor Appearance"
        FF["Fixed-pitch Font<br/>Monospace Hint"]
        WS["Whitespace Visualization<br/>ShowTabsAndSpaces"]
        CL["Current Line Highlight<br/>Alpha Blend"]
        GL["80-Column Guide<br/>Dotted Line"]
    end
    
    WIN --> EF
    MAC --> EF
    LIN --> EF
    
    EF --> FF
    EFS --> FF
    EW --> WS
    DT --> CL
    
    FF --> GL
    WS --> GL
    CL --> GL
```

**Sources:** [sources/sourcecodeedit.cpp:19-40](), [sources/sourcecodeedit.cpp:378-384]()

### Line Number Sidebar

The `SourceCodeSidebarWidget` provides an interactive line number display:

```mermaid
graph TB
    subgraph "SourceCodeSidebarWidget"
        LN["Line Numbers<br/>Right-aligned Display"]
        HL["Current Line Highlight<br/>Bold + Background"]
        MS["Mouse Selection<br/>Click to Select Line"]
        SP["Size Calculation<br/>Dynamic Width"]
    end
    
    subgraph "Integration Points"
        SCE["SourceCodeEdit<br/>Parent Editor"]
        UP["Update Events<br/>Scroll Synchronization"]
        GEO["Geometry Management<br/>Viewport Margins"]
    end
    
    SCE --> LN
    SCE --> UP
    UP --> HL
    UP --> GEO
    MS --> SCE
    SP --> GEO
```

**Sources:** [sources/sourcecodeedit.cpp:457-544](), [sources/sourcecodeedit.h:42-58]()

### Text Manipulation Features

Advanced editing operations implemented in `SourceCodeEdit`:

- **Smart Indentation**: Handles both tabs and spaces with configurable tab width
- **Block Operations**: Multi-line indent/outdent for selected text blocks  
- **Line Movement**: Move entire lines or selections up/down while preserving indentation
- **Text Transformation**: Convert selected text or word under cursor to upper/lowercase

**Sources:** [sources/sourcecodeedit.cpp:158-200](), [sources/sourcecodeedit.cpp:325-368](), [sources/sourcecodeedit.cpp:426-441]()

## Hex Editor

The `HexEdit` class provides binary file editing capabilities using the `QHexView` component for examining and modifying compiled resources, bytecode, and other binary assets.

### Architecture

```mermaid
graph TB
    subgraph "HexEdit Wrapper"
        HE["HexEdit<br/>QWidget Container"]
        VL["QVBoxLayout<br/>Zero Margins"]
    end
    
    subgraph "QHexView Integration"
        QHV["QHexView<br/>Hex Display Widget"]
        DOC["QHexDocument<br/>Binary Data Model"]
        BUF["QMemoryBuffer<br/>File Backend"]
    end
    
    subgraph "File Operations"
        OPEN["open(path)<br/>Load from File"]
        SAVE["save()<br/>Write to File"]
    end
    
    HE --> VL
    VL --> QHV
    QHV --> DOC
    DOC --> BUF
    
    OPEN --> BUF
    SAVE --> DOC
```

**Sources:** [sources/hexedit.cpp:6-36](), [sources/hexedit.h:7-18]()

### Implementation Details

The hex editor serves as a lightweight wrapper around the `QHexView` component:

- **Document Model**: Uses `QHexDocument::fromFile<QMemoryBuffer>()` to load binary files
- **Layout**: Simple `QVBoxLayout` with zero margins for seamless integration
- **File Operations**: Direct file I/O through `QHexDocument::saveTo()`

**Sources:** [sources/hexedit.cpp:20-36]()

## Image Viewer

The `ImageViewerWidget` displays image resources with zoom and pan capabilities, essential for examining application icons, graphics, and UI assets.

### Feature Set

```mermaid
graph TB
    subgraph "ImageViewerWidget Core"
        IV["ImageViewerWidget<br/>QScrollArea"]
        IL["QLabel<br/>Image Display"]
        FC["FlickCharm<br/>Touch Scrolling"]
    end
    
    subgraph "Zoom Operations"
        ZI["zoomIn()<br/>Scale × 1.25"]
        ZO["zoomOut()<br/>Scale × 0.75"]
        ZR["zoomReset()<br/>Original Size"]
        ZC["Zoom Controls<br/>Ctrl+Plus/Minus"]
    end
    
    subgraph "Visual Features"
        CB["Checkerboard Background<br/>Transparency Support"]
        CC["Center Alignment<br/>Auto-positioning"]
        OHC["Open Hand Cursor<br/>Pan Indication"]
    end
    
    IV --> IL
    IV --> FC
    IV --> ZI
    IV --> ZO  
    IV --> ZR
    
    ZI --> ZC
    ZO --> ZC
    ZR --> ZC
    
    IL --> CB
    IL --> CC
    IV --> OHC
```

**Sources:** [sources/imageviewerwidget.cpp:4-22](), [sources/imageviewerwidget.cpp:47-77]()

### Zoom Implementation

The zoom system maintains aspect ratio and provides smooth scaling:

- **Proportional Scaling**: Zoom factors of 1.25× (in) and 0.75× (out)
- **Scroll Position Adjustment**: Maintains relative viewport position during zoom
- **Keyboard Shortcuts**: `Ctrl+Plus`, `Ctrl+Minus`, `Ctrl+Equal` for zoom operations

**Sources:** [sources/imageviewerwidget.cpp:47-77](), [sources/imageviewerwidget.cpp:35-45]()

### FlickCharm Integration

The `FlickCharm` component provides smooth, physics-based scrolling behavior:

```mermaid
stateDiagram-v2
    [*] --> Steady
    Steady --> Pressed : Mouse Press
    Pressed --> Steady : Mouse Release (no drag)
    Pressed --> ManualScroll : Mouse Move
    ManualScroll --> AutoScroll : Mouse Release
    AutoScroll --> Steady : Deceleration Complete
    AutoScroll --> Stop : Mouse Press
    Stop --> Steady : Mouse Release
    Stop --> ManualScroll : Mouse Move
```

**Sources:** [sources/flickcharm.cpp:97-167](), [sources/flickcharm.h:11-28]()

## Common Editor Interface

All editor types implement a consistent interface for integration with the main application:

### File Operations Interface

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `filePath()` | Get current file path | `QString` |
| `open(const QString &path)` | Load file content | `void` |
| `save()` | Save current content | `bool` |

### Editor-Specific Extensions

- **SourceCodeEdit**: Additional methods like `gotoLine(int)` for navigation
- **ImageViewerWidget**: Zoom control methods (`zoomIn()`, `zoomOut()`, `zoomReset()`)
- **HexEdit**: Minimal interface, relies on `QHexView` for most functionality

**Sources:** [sources/sourcecodeedit.h:16-21](), [sources/hexedit.h:15-17](), [sources/imageviewerwidget.h:20-24]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/appearancesettingswidget.cpp](sources/appearancesettingswidget.cpp)
- [sources/binarysettingswidget.cpp](sources/binarysettingswidget.cpp)
- [sources/binarysettingswidget.h](sources/binarysettingswidget.h)
- [sources/main.cpp](sources/main.cpp)
- [sources/settingsdialog.cpp](sources/settingsdialog.cpp)
- [sources/settingsdialog.h](sources/settingsdialog.h)
- [sources/signingconfigdialog.cpp](sources/signingconfigdialog.cpp)
- [sources/signingconfigdialog.h](sources/signingconfigdialog.h)
- [sources/signingconfigwidget.cpp](sources/signingconfigwidget.cpp)
- [sources/signingconfigwidget.h](sources/signingconfigwidget.h)

</details>



This document covers APK Studio's settings and configuration system, which manages user preferences for appearance, external tool paths, and APK signing configurations. The system provides a unified interface for configuring the IDE's behavior and integrations with external Android development tools.

For information about the external tools themselves and how they're integrated into APK processing workflows, see [External Tool Integration](#2.1).

## System Overview

APK Studio's configuration system is built around Qt's `QSettings` framework and consists of three main configuration categories, each with its own specialized widget:

```mermaid
graph TB
    subgraph "Configuration System"
        SD["SettingsDialog"]
        
        subgraph "Settings Categories"
            ASW["AppearanceSettingsWidget<br/>Theme & Editor Preferences"]
            BSW["BinarySettingsWidget<br/>External Tool Paths"]
            SCW["SigningConfigWidget<br/>APK Signing Configuration"]
        end
        
        subgraph "Persistence Layer"
            QS["QSettings<br/>Cross-platform Settings Storage"]
        end
        
        subgraph "Specialized Dialogs"
            SCD["SigningConfigDialog<br/>Standalone Signing Setup"]
        end
    end
    
    SD --> ASW
    SD --> BSW
    SD --> SCW
    SD --> SCD
    
    ASW --> QS
    BSW --> QS
    SCW --> QS
    SCD --> SCW
```

The settings system allows users to configure:
- **Appearance**: UI theme, editor fonts, and display options
- **External Tools**: Paths to required Android development binaries
- **Signing**: APK signing credentials and options

Sources: [sources/settingsdialog.h:1-29](), [sources/settingsdialog.cpp:1-49]()

## Settings Dialog Architecture

The main `SettingsDialog` class orchestrates the configuration interface using a master-detail pattern with a list widget for categories and a stacked widget for content:

```mermaid
graph TB
    subgraph "SettingsDialog Structure"
        List["QListWidget<br/>m_OptionsList<br/>Category Selection"]
        Stack["QStackedWidget<br/>m_WidgetStack<br/>Content Display"]
        Buttons["QDialogButtonBox<br/>m_ButtonBox<br/>Save/Cancel Actions"]
        
        subgraph "Category Items"
            Cat1["Appearance<br/>color.png icon"]
            Cat2["Binaries<br/>application-terminal.png icon"]
            Cat3["Signing<br/>edit-signiture.png icon"]
        end
        
        subgraph "Content Widgets"
            Widget1["AppearanceSettingsWidget"]
            Widget2["BinarySettingsWidget"]
            Widget3["SigningConfigWidget"]
        end
    end
    
    List --> Cat1
    List --> Cat2  
    List --> Cat3
    
    Stack --> Widget1
    Stack --> Widget2
    Stack --> Widget3
    
    Cat1 -.-> Widget1
    Cat2 -.-> Widget2
    Cat3 -.-> Widget3
```

The dialog construction follows this pattern in [sources/settingsdialog.cpp:34-48]():
- Creates a horizontal layout with the category list on the left (weight 1)
- Places the content stack on the right (weight 3)
- Connects list selection changes to stack widget switching
- Wires all save actions to the dialog's accept button

Sources: [sources/settingsdialog.cpp:34-48](), [sources/settingsdialog.cpp:23-32]()

## Appearance Settings

The `AppearanceSettingsWidget` manages visual preferences and editor configuration:

| Setting | Type | Default | Platform-Specific |
|---------|------|---------|-------------------|
| Theme | Light/Dark Radio Buttons | Light | - |
| Editor Font | `QFontComboBox` | Platform-dependent | Yes |
| Font Size | `QSpinBox` (10+ px) | 10 | - |
| Show Whitespaces | `QCheckBox` | False | - |

### Platform-Specific Font Defaults

The system sets appropriate default fonts per platform in [sources/appearancesettingswidget.cpp:37-43]():

```mermaid
graph LR
    subgraph "Font Selection Logic"
        Windows["Q_OS_WIN<br/>Courier New"]
        macOS["Q_OS_MACOS<br/>Monaco"] 
        Linux["Other<br/>Ubuntu Mono"]
    end
    
    Settings["QSettings<br/>editor_font key"] --> Windows
    Settings --> macOS
    Settings --> Linux
```

### Theme Change Behavior

Theme changes require application restart due to Qt style system limitations. The implementation in [sources/appearancesettingswidget.cpp:59-68]() detects theme changes and offers immediate restart:

- Compares current `dark_theme` setting with new selection
- Shows restart dialog if theme changed
- Uses exit code `60600` to trigger restart loop in `main.cpp`

The restart mechanism in [sources/main.cpp:14-25]() uses a do-while loop that continues until the exit code is not `CODE_RESTART`.

Sources: [sources/appearancesettingswidget.cpp:1-70](), [sources/main.cpp:14-27]()

## Binary Settings

The `BinarySettingsWidget` configures paths to external Android development tools required for APK processing:

```mermaid
graph TB
    subgraph "External Tool Configuration"
        BSW["BinarySettingsWidget"]
        
        subgraph "Java Configuration"
            JavaExe["m_EditJavaExe<br/>Java executable path"]
            JavaHeap["m_SpinJavaHeap<br/>Heap size (10-65535 MB)"]
        end
        
        subgraph "APK Tools"
            ApktoolJar["m_EditApktoolJar<br/>apktool.jar path"]
            UseAapt2["m_CheckAapt2<br/>AAPT2 usage flag"]
            JadxExe["m_EditJadxExe<br/>jadx executable path"]
        end
        
        subgraph "Android Tools"
            AdbExe["m_EditAdbExe<br/>adb executable path"]
            UasJar["m_EditUberApkSignerJar<br/>uber-apk-signer.jar path"]
        end
    end
    
    BSW --> JavaExe
    BSW --> JavaHeap
    BSW --> ApktoolJar
    BSW --> UseAapt2
    BSW --> JadxExe
    BSW --> AdbExe
    BSW --> UasJar
```

### Tool Path Resolution

Each tool configuration includes:
- **Text field** for manual path entry
- **Browse button** with platform-specific file dialogs
- **Download link** to official tool releases

The widget implements auto-detection for Java and ADB in [sources/binarysettingswidget.cpp:72-89]():
- Falls back to `ProcessUtils::adbExe()` and `ProcessUtils::javaExe()` if no custom path set
- Loads saved paths from `QSettings` with appropriate keys

### Settings Persistence

Binary settings are stored using these `QSettings` keys:

| Setting | QSettings Key | File Filter |
|---------|---------------|-------------|
| Java Executable | `java_exe` | Platform-specific `.exe` |
| Java Heap Size | `java_heap` | N/A |
| Apktool JAR | `apktool_jar` | `*.jar` |
| Use AAPT2 | `use_aapt2` | N/A |
| Jadx Executable | `jadx_exe` | Platform-specific `.bat/.exe` |
| ADB Executable | `adb_exe` | Platform-specific `.exe` |
| UAS JAR | `uas_jar` | `*.jar` |

Sources: [sources/binarysettingswidget.cpp:1-180](), [sources/binarysettingswidget.h:1-34]()

## Signing Configuration

The signing system provides APK signing configuration through two interfaces:

```mermaid
graph TB
    subgraph "Signing Configuration System"
        SCW["SigningConfigWidget<br/>Core Configuration Widget"]
        
        subgraph "Usage Contexts"
            SD["SettingsDialog<br/>General Settings Context"]
            SCD["SigningConfigDialog<br/>Standalone Signing Context"]
        end
        
        subgraph "Configuration Fields"
            Keystore["m_EditKeystore<br/>Keystore file path"]
            KsPass["m_EditKeystorePassword<br/>Keystore password (hidden)"]
            Alias["m_EditAlias<br/>Key alias name"]
            AliasPass["m_EditAliasPassword<br/>Alias password (hidden)"]
            Zipalign["m_CheckZipalign<br/>Enable zipalign optimization"]
        end
    end
    
    SD --> SCW
    SCD --> SCW
    
    SCW --> Keystore
    SCW --> KsPass
    SCW --> Alias
    SCW --> AliasPass
    SCW --> Zipalign
```

### Keystore Configuration

The signing widget manages Java keystore credentials with these features:
- **File browser** for keystore selection
- **Password fields** with `QLineEdit::Password` echo mode
- **Auto-focus** on keystore field for immediate input
- **Zipalign option** (enabled by default)

### Dual Usage Pattern

The `SigningConfigWidget` is designed for reuse in two contexts:

1. **Settings Dialog Integration**: Part of the main settings categories
2. **Standalone Dialog**: `SigningConfigDialog` for immediate signing operations

The standalone dialog in [sources/signingconfigdialog.cpp:1-30]() provides a focused interface with a "Sign" button instead of generic "Save".

### Settings Storage

Signing settings use these `QSettings` keys:

| Field | QSettings Key | Default |
|-------|---------------|---------|
| Keystore Path | `signing_keystore` | Empty |
| Keystore Password | `signing_keystore_password` | Empty |  
| Key Alias | `signing_alias` | Empty |
| Alias Password | `signing_alias_password` | Empty |
| Zipalign | `signing_zipalign` | `true` |

Sources: [sources/signingconfigwidget.cpp:1-86](), [sources/signingconfigwidget.h:1-32](), [sources/signingconfigdialog.cpp:1-30]()

## Settings Persistence and Synchronization

All settings widgets follow a consistent pattern for data persistence:

```mermaid
graph LR
    subgraph "Settings Lifecycle"
        Load["Widget Construction<br/>Load from QSettings"]
        Edit["User Interaction<br/>Modify UI Controls"]
        Save["save() Method<br/>Write to QSettings"]
        Sync["settings.sync()<br/>Flush to Storage"]
    end
    
    Load --> Edit
    Edit --> Save
    Save --> Sync
```

The save pattern is implemented consistently across all settings widgets:
1. Create `QSettings` instance
2. Use `setValue()` for each configuration option
3. Call `sync()` to ensure immediate persistence

The settings dialog coordinates saving by connecting all widget `save()` slots to the accept button in [sources/settingsdialog.cpp:26-29]().

Sources: [sources/binarysettingswidget.cpp:169-179](), [sources/appearancesettingswidget.cpp:50-69](), [sources/signingconfigwidget.cpp:61-70]()

---

# Page: Application Startup

# Application Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/appearancesettingswidget.cpp](sources/appearancesettingswidget.cpp)
- [sources/main.cpp](sources/main.cpp)
- [sources/splashwindow.cpp](sources/splashwindow.cpp)
- [sources/splashwindow.h](sources/splashwindow.h)
- [sources/versionresolveworker.cpp](sources/versionresolveworker.cpp)

</details>



This document covers APK Studio's application initialization process, including the entry point, splash screen display, external tool version detection, and theme system initialization. The startup sequence ensures that all external dependencies are verified and the application is properly configured before presenting the main user interface.

For information about the main application interface after startup, see [User Interface Components](#3). For details about external tool integration, see [External Tool Integration](#2.1).

## Startup Sequence Overview

APK Studio's startup process follows a multi-stage initialization pattern designed to provide user feedback during potentially time-consuming operations like external tool detection.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant app as "QApplication"
    participant splash as "SplashWindow"
    participant thread as "QThread"
    participant worker as "VersionResolveWorker"
    participant mainwin as "MainWindow"
    
    main->>app: "Create QApplication"
    main->>app: "Set organization metadata"
    main->>app: "Load theme settings"
    main->>app: "Apply DarkStyle if enabled"
    main->>splash: "new SplashWindow()"
    splash->>thread: "new QThread()"
    splash->>worker: "new VersionResolveWorker()"
    splash->>worker: "moveToThread(thread)"
    splash->>splash: "Connect signals"
    splash->>thread: "start()"
    thread->>worker: "resolve()"
    main->>splash: "show()"
    main->>app: "exec()"
    
    loop "For each external tool"
        worker->>worker: "Detect tool version"
        worker->>splash: "versionResolved(tool, version)"
    end
    
    worker->>splash: "finished()"
    splash->>mainwin: "new MainWindow(versions)"
    splash->>mainwin: "show()"
    splash->>splash: "close()"
```

Sources: [sources/main.cpp:8-27](), [sources/splashwindow.cpp:15-31](), [sources/versionresolveworker.cpp:15-142]()

## Application Entry Point

The `main()` function in `main.cpp` serves as the application entry point and implements a restart mechanism for theme changes.

### Core Initialization

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `QApplication` | Qt application instance | Application name, organization metadata |
| Theme System | Dark/Light theme support | Loaded from `QSettings`, applies `DarkStyle` |
| Window Icon | Application icon | Loaded from `":/images/icon.png"` |
| Restart Loop | Theme change restart support | Exits with `CODE_RESTART` (60600) code |

The restart mechanism allows the application to restart when theme changes are applied, as Qt theming requires a complete application restart to take effect.

```mermaid
flowchart TD
    entry["main() entry"] --> setup["QApplication setup"]
    setup --> metadata["Set organization metadata"]
    metadata --> theme_check["Load theme settings"]
    theme_check --> dark_theme{"Dark theme enabled?"}
    dark_theme -->|Yes| apply_dark["Apply DarkStyle"]
    dark_theme -->|No| create_splash["Create SplashWindow"]
    apply_dark --> create_splash
    create_splash --> show_splash["Show splash screen"]
    show_splash --> exec_loop["app.exec()"]
    exec_loop --> check_restart{"Exit code == CODE_RESTART?"}
    check_restart -->|Yes| setup
    check_restart -->|No| exit["Application exit"]
```

Sources: [sources/main.cpp:8-27]()

## Splash Screen System

The `SplashWindow` class provides visual feedback during application startup and manages the transition to the main application window.

### Splash Screen Components

| Component | Purpose | Properties |
|-----------|---------|------------|
| Banner Image | Visual branding | `":/images/splash.png"` at 512x320 pixels |
| Loading Text | User feedback | "Loading..." with custom font |
| Version Info | Build information | Git commit hash and build number |
| Version Tag | Release version | Displayed if available |

### Threading Architecture

The splash screen implements a worker thread pattern to prevent UI blocking during external tool detection:

```mermaid
graph TB
    main_thread["Main Thread"] --> splash_ui["SplashWindow UI"]
    main_thread --> worker_thread["Worker Thread"]
    worker_thread --> version_worker["VersionResolveWorker"]
    
    version_worker --> java_detect["Java Detection"]
    version_worker --> apktool_detect["Apktool Detection"]
    version_worker --> jadx_detect["Jadx Detection"]
    version_worker --> adb_detect["ADB Detection"]
    version_worker --> uas_detect["UAS Detection"]
    
    java_detect --> version_signal["versionResolved signal"]
    apktool_detect --> version_signal
    jadx_detect --> version_signal
    adb_detect --> version_signal
    uas_detect --> version_signal
    
    version_signal --> splash_ui
    version_worker --> finished_signal["finished signal"]
    finished_signal --> main_window["MainWindow creation"]
```

Sources: [sources/splashwindow.cpp:15-31](), [sources/splashwindow.h:8-22]()

## Version Resolution System

The `VersionResolveWorker` class detects and validates external tool versions required for APK processing operations.

### External Tool Detection

The worker sequentially detects the following tools:

| Tool | Detection Method | Version Parsing |
|------|------------------|-----------------|
| Java | `java -version` | Regex: `version "([\\d._]+)"` |
| Apktool | `java -jar apktool.jar --version` | Direct output parsing |
| Jadx | `jadx --version` | Direct output parsing |
| ADB | `adb --version` | Regex: `version (\\d+\\.\\d+\\.\\d+)$` |
| UAS | `java -jar uber-apk-signer.jar --version` | Regex: `Version: (\\d+\\.\\d+\\.\\d+)$` |

### Version Detection Flow

```mermaid
flowchart TD
    start["VersionResolveWorker::resolve()"] --> emit_started["emit started()"]
    emit_started --> java_check["Check Java executable"]
    java_check --> java_exists{"Java found?"}
    java_exists -->|Yes| java_version["Run java -version"]
    java_exists -->|No| java_empty["emit versionResolved('java', '')"]
    java_version --> java_parse["Parse version with regex"]
    java_parse --> java_emit["emit versionResolved('java', version)"]
    java_emit --> apktool_check["Check Apktool JAR"]
    java_empty --> apktool_check
    
    apktool_check --> apktool_exists{"Apktool found?"}
    apktool_exists -->|Yes| apktool_version["Run apktool --version"]
    apktool_exists -->|No| apktool_empty["emit versionResolved('apktool', '')"]
    apktool_version --> apktool_emit["emit versionResolved('apktool', version)"]
    apktool_emit --> jadx_check["Check Jadx executable"]
    apktool_empty --> jadx_check
    
    jadx_check --> jadx_exists{"Jadx found?"}
    jadx_exists -->|Yes| jadx_version["Run jadx --version"]
    jadx_exists -->|No| jadx_empty["emit versionResolved('jadx', '')"]
    jadx_version --> jadx_emit["emit versionResolved('jadx', version)"]
    jadx_emit --> adb_check["Check ADB executable"]
    jadx_empty --> adb_check
    
    adb_check --> adb_exists{"ADB found?"}
    adb_exists -->|Yes| adb_version["Run adb --version"]
    adb_exists -->|No| adb_empty["emit versionResolved('adb', '')"]
    adb_version --> adb_parse["Parse version with regex"]
    adb_parse --> adb_emit["emit versionResolved('adb', version)"]
    adb_emit --> uas_check["Check UAS JAR"]
    adb_empty --> uas_check
    
    uas_check --> uas_exists{"UAS found?"}
    uas_exists -->|Yes| uas_version["Run uas --version"]
    uas_exists -->|No| uas_empty["emit versionResolved('uas', '')"]
    uas_version --> uas_parse["Parse version with regex"]
    uas_parse --> uas_emit["emit versionResolved('uas', version)"]
    uas_emit --> finished["emit finished()"]
    uas_empty --> finished
```

Sources: [sources/versionresolveworker.cpp:15-142]()

## Theme System Integration

The startup process includes theme system initialization that determines the application's visual appearance.

### Theme Loading Process

| Setting | Default Value | Platform-Specific Defaults |
|---------|---------------|---------------------------|
| `dark_theme` | `false` | Applied via `DarkStyle` class |
| `editor_font` | Platform-dependent | Windows: "Courier New", macOS: "Monaco", Linux: "Ubuntu Mono" |
| `editor_font_size` | `10` | Consistent across platforms |
| `editor_whitespaces` | `false` | Show whitespace characters |

### Restart Mechanism

Theme changes trigger an application restart using exit code `CODE_RESTART` (60600). This mechanism is implemented in both the main application loop and the appearance settings widget.

```mermaid
stateDiagram-v2
    [*] --> ApplicationStart
    ApplicationStart --> LoadSettings
    LoadSettings --> CheckTheme
    CheckTheme --> ApplyLightTheme: dark_theme = false
    CheckTheme --> ApplyDarkTheme: dark_theme = true
    ApplyLightTheme --> ShowSplash
    ApplyDarkTheme --> ShowSplash
    ShowSplash --> MainApplication
    MainApplication --> ThemeChanged: User changes theme
    ThemeChanged --> RestartPrompt
    RestartPrompt --> RestartApp: User confirms
    RestartPrompt --> MainApplication: User cancels
    RestartApp --> ApplicationStart: Exit code 60600
    MainApplication --> [*]: Normal exit
```

Sources: [sources/main.cpp:14-26](), [sources/appearancesettingswidget.cpp:59-68]()

## Startup Error Handling

The version resolution system includes comprehensive error handling for missing or non-functional external tools.

### Error Detection Patterns

| Error Condition | Detection Method | Response |
|-----------------|------------------|----------|
| Missing executable | Empty path from `ProcessUtils` | Emit empty version string |
| Command execution failure | Non-zero exit code | Emit empty version string |
| Version parsing failure | Regex match failure | Emit empty version string |
| Tool dependency failure | Java not found for JAR tools | Skip dependent tool detection |

Debug logging is enabled in debug builds to track tool detection progress and failures.

Sources: [sources/versionresolveworker.cpp:18-142]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/fugue/edit-signiture.png](resources/fugue/edit-signiture.png)
- [sources/adbinstallworker.cpp](sources/adbinstallworker.cpp)
- [sources/adbinstallworker.h](sources/adbinstallworker.h)
- [sources/apkdecompiledialog.cpp](sources/apkdecompiledialog.cpp)
- [sources/apkdecompiledialog.h](sources/apkdecompiledialog.h)
- [sources/apkdecompileworker.cpp](sources/apkdecompileworker.cpp)
- [sources/apkdecompileworker.h](sources/apkdecompileworker.h)
- [sources/apkrecompileworker.cpp](sources/apkrecompileworker.cpp)
- [sources/apkrecompileworker.h](sources/apkrecompileworker.h)
- [sources/apksignworker.cpp](sources/apksignworker.cpp)
- [sources/apksignworker.h](sources/apksignworker.h)
- [sources/versionresolveworker.h](sources/versionresolveworker.h)

</details>



This document covers the primary functionality that APK Studio provides for Android reverse engineering and APK manipulation. APK Studio's core features center around a complete APK processing pipeline that enables users to decompile, modify, recompile, sign, and install Android applications.

For information about the user interface components that expose these features, see [User Interface Components](#3). For details about how external tools are integrated to provide this functionality, see [External Tool Integration](#2.1).

## APK Processing Pipeline

APK Studio provides a complete workflow for Android reverse engineering through a series of coordinated operations. The pipeline consists of four main stages: decompilation, editing, recompilation, and deployment.

### APK Processing Workflow

```mermaid
flowchart TD
    A[User_Opens_APK] --> B[ApkDecompileDialog]
    B --> C{Configure_Options}
    C --> D[ApkDecompileWorker]
    
    D --> E[ProcessUtils_apktool]
    E --> F[ProcessUtils_jadx]
    F --> G[Decompiled_Project]
    
    G --> H[MainWindow_Project_Open]
    H --> I[File_Editing_Session]
    
    I --> J[User_Triggers_Build]
    J --> K[ApkRecompileWorker]
    K --> L[ProcessUtils_apktool_build]
    L --> M[Unsigned_APK]
    
    M --> N[User_Triggers_Sign]
    N --> O[ApkSignWorker]
    O --> P[ProcessUtils_uber_apk_signer]
    P --> Q[Signed_APK]
    
    Q --> R[User_Triggers_Install]
    R --> S[AdbInstallWorker]
    S --> T[ProcessUtils_adb_install]
    T --> U[APK_Installed_Device]
```

Sources: [sources/apkdecompiledialog.cpp:9-22](), [sources/apkdecompileworker.cpp:10-59](), [sources/apkrecompileworker.cpp:10-40](), [sources/apksignworker.cpp:10-46](), [sources/adbinstallworker.cpp:10-33]()

### Decompilation Process

The decompilation process begins when a user selects an APK file and configures decompilation options through the `ApkDecompileDialog`. This dialog provides several configuration options:

| Option | Purpose | Default |
|--------|---------|---------|
| Decompile Smali | Extract Dalvik bytecode as smali files | Enabled |
| Decompile Resources | Extract and decode application resources | Enabled |
| Decompile Java | Generate Java source code from bytecode | Disabled |

The `ApkDecompileWorker` coordinates the decompilation process by executing external tools in sequence:

1. **Apktool Execution**: Extracts and decodes the APK structure, resources, and optionally smali code
2. **Jadx Execution**: Optionally generates Java source code from the APK bytecode

```mermaid
graph TB
    A[ApkDecompileDialog] --> B[User_Configuration]
    B --> C[ApkDecompileWorker]
    
    C --> D[apktool_execution]
    C --> E[jadx_execution]
    
    D --> F[smali_files]
    D --> G[resource_files]
    D --> H[manifest_xml]
    
    E --> I[java_source_files]
    
    F --> J[Project_Structure]
    G --> J
    H --> J
    I --> J
```

Sources: [sources/apkdecompiledialog.cpp:39-61](), [sources/apkdecompileworker.cpp:22-58]()

### Recompilation Process

The `ApkRecompileWorker` handles rebuilding modified APK projects back into installable APK files. The recompilation process supports AAPT2 for modern Android applications:

- Uses apktool's build command to reassemble the APK structure
- Supports optional AAPT2 resource compilation for better compatibility
- Generates an unsigned APK file ready for signing

Sources: [sources/apkrecompileworker.cpp:10-40]()

### Signing and Installation

APK Studio provides integrated signing and installation capabilities:

**APK Signing (`ApkSignWorker`)**:
- Uses uber-apk-signer for APK signing operations
- Supports custom keystore and certificate configurations
- Includes optional zipalign optimization
- Allows both debug and release signing workflows

**ADB Installation (`AdbInstallWorker`)**:
- Directly installs signed APK files to connected Android devices
- Uses Android Debug Bridge (ADB) for device communication
- Provides installation status feedback

Sources: [sources/apksignworker.cpp:10-46](), [sources/adbinstallworker.cpp:10-33]()

## Worker Threading Architecture

APK Studio uses a worker-based threading model to keep the user interface responsive during long-running operations. Each major operation is handled by a dedicated worker class:

```mermaid
graph TB
    A[MainWindow_UI_Thread] --> B[ApkDecompileWorker]
    A --> C[ApkRecompileWorker]
    A --> D[ApkSignWorker]
    A --> E[AdbInstallWorker]
    A --> F[VersionResolveWorker]
    
    B --> G[ProcessUtils]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H[External_Tools]
    
    B --> I[Progress_Signals]
    C --> I
    D --> I
    E --> I
    F --> I
    
    I --> A
```

### Worker Signal Interface

All worker classes implement a consistent signal-based interface for communication with the main UI thread:

| Signal Type | Purpose | Implemented By |
|-------------|---------|----------------|
| `started()` | Operation initiation | All workers |
| `finished()` | Operation completion | All workers |
| `*Failed()` | Error handling | All workers |
| `*Finished()` | Success with results | All workers |
| `*Progress()` | Progress updates | `ApkDecompileWorker` |

Sources: [sources/apkdecompileworker.h:18-24](), [sources/apkrecompileworker.h:15-20](), [sources/apksignworker.h:19-24](), [sources/adbinstallworker.h:14-19]()

## Tool Version Resolution

The `VersionResolveWorker` provides tool detection and version verification during application startup. This worker:

- Detects installed versions of required external tools
- Validates tool compatibility with APK Studio
- Provides version information to the user interface
- Ensures tools are properly configured before operations begin

Sources: [sources/versionresolveworker.h:6-16]()

## File Format Support

APK Studio supports editing multiple file formats commonly found in Android applications:

| File Type | Editor | Purpose |
|-----------|--------|---------|
| `.java` | SourceCodeEdit | Java source code editing |
| `.smali` | SourceCodeEdit | Dalvik bytecode editing |
| `.xml` | SourceCodeEdit | Android resource and manifest editing |
| Binary files | HexEdit | Binary file inspection and modification |
| Images | ImageViewer | APK resource image viewing |

The editing capabilities are integrated into the main APK processing workflow, allowing users to modify decompiled files before recompilation. For detailed information about the editor implementations, see [File Editors](#3.1).

## Configuration Management

APK Studio provides persistent configuration storage for user preferences and tool settings. The decompilation dialog demonstrates the configuration approach:

- User preferences are maintained across sessions
- Tool-specific options are exposed through dedicated interfaces
- Configuration validation ensures compatibility with external tools

The `ApkDecompileDialog` class exemplifies this pattern by providing checkboxes for decompilation options and persistent folder selection for output directories.

Sources: [sources/apkdecompiledialog.cpp:54-58](), [sources/apkdecompiledialog.cpp:68-78]()

---

# Page: APK Processing Pipeline

# APK Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/fugue/edit-signiture.png](resources/fugue/edit-signiture.png)
- [sources/adbinstallworker.cpp](sources/adbinstallworker.cpp)
- [sources/adbinstallworker.h](sources/adbinstallworker.h)
- [sources/apkdecompiledialog.cpp](sources/apkdecompiledialog.cpp)
- [sources/apkdecompiledialog.h](sources/apkdecompiledialog.h)
- [sources/apkdecompileworker.cpp](sources/apkdecompileworker.cpp)
- [sources/apkdecompileworker.h](sources/apkdecompileworker.h)
- [sources/apkrecompileworker.cpp](sources/apkrecompileworker.cpp)
- [sources/apkrecompileworker.h](sources/apkrecompileworker.h)
- [sources/apksignworker.cpp](sources/apksignworker.cpp)
- [sources/apksignworker.h](sources/apksignworker.h)
- [sources/versionresolveworker.h](sources/versionresolveworker.h)

</details>



This document describes the complete APK processing pipeline in APK Studio, covering the workflow from initial APK decompilation through editing, recompilation, signing, and device installation. The pipeline is implemented using a worker-based threading model to keep the UI responsive during potentially long-running operations.

For information about the UI components that interact with this pipeline, see [User Interface Components](#3). For details about the worker threading model architecture, see [Worker Threading Model](#2.2).

## Pipeline Overview

The APK processing pipeline consists of four main stages, each implemented as a separate worker class that runs in its own thread:

```mermaid
flowchart TD
    A["User Selects APK"] --> B["ApkDecompileDialog"]
    B --> C["ApkDecompileWorker"]
    C --> D["Project Files Available"]
    D --> E["User Edits Files"]
    E --> F["ApkRecompileWorker"]
    F --> G["ApkSignWorker"]
    G --> H["AdbInstallWorker"]
    H --> I["APK Installed on Device"]
    
    C --> J["apktool decompile"]
    C --> K["jadx decompile"]
    F --> L["apktool build"]
    G --> M["uber-apk-signer"]
    H --> N["adb install"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#9f9,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [sources/apkdecompileworker.cpp:1-60](), [sources/apkrecompileworker.cpp:1-41](), [sources/apksignworker.cpp:1-47](), [sources/adbinstallworker.cpp:1-34]()

## Worker Class Architecture

The pipeline uses four specialized worker classes that inherit from `QObject` and implement the worker threading pattern:

| Worker Class | Purpose | External Tools | Input Parameters |
|--------------|---------|----------------|------------------|
| `ApkDecompileWorker` | Decompile APK to project files | apktool, jadx | APK path, output folder, decompile options |
| `ApkRecompileWorker` | Rebuild project to APK | apktool | Project folder, AAPT2 flag |
| `ApkSignWorker` | Sign APK with keystore | uber-apk-signer | APK path, keystore details |
| `AdbInstallWorker` | Install APK to device | adb | APK path |

```mermaid
classDiagram
    class ApkDecompileWorker {
        +QString m_Apk
        +QString m_Folder
        +bool m_Java
        +bool m_Resources
        +bool m_Smali
        +decompile()
        +decompileFailed(QString)
        +decompileFinished(QString, QString)
        +decompileProgress(int, QString)
    }
    
    class ApkRecompileWorker {
        +QString m_Folder
        +bool m_Aapt2
        +recompile()
        +recompileFailed(QString)
        +recompileFinished(QString)
    }
    
    class ApkSignWorker {
        +QString m_Apk
        +QString m_Keystore
        +QString m_KeystorePassword
        +QString m_Alias
        +QString m_AliasPassword
        +bool m_Zipalign
        +sign()
        +signFailed(QString)
        +signFinished(QString)
    }
    
    class AdbInstallWorker {
        +QString m_Apk
        +install()
        +installFailed(QString)
        +installFinished(QString)
    }
    
    QObject <|-- ApkDecompileWorker
    QObject <|-- ApkRecompileWorker
    QObject <|-- ApkSignWorker
    QObject <|-- AdbInstallWorker
```

**Sources:** [sources/apkdecompileworker.h:1-27](), [sources/apkrecompileworker.h:1-23](), [sources/apksignworker.h:1-27](), [sources/adbinstallworker.h:1-22]()

## Decompilation Stage

The decompilation stage is initiated through the `ApkDecompileDialog` which presents configuration options to the user:

### ApkDecompileDialog Configuration

The dialog provides the following configuration options:

- **APK Path**: Path to the source APK file (read-only)
- **Output Folder**: Target directory for decompiled files (editable)
- **Decompile smali**: Whether to decompile Dalvik bytecode to smali format
- **Decompile resources**: Whether to decompile Android resources
- **Decompile java**: Whether to decompile to Java source code using jadx

```mermaid
graph LR
    A["ApkDecompileDialog"] --> B["m_EditApk"]
    A --> C["m_EditFolder"] 
    A --> D["m_CheckSmali"]
    A --> E["m_CheckResources"]
    A --> F["m_CheckJava"]
    
    B --> G["APK path (disabled)"]
    C --> H["Output folder path"]
    D --> I["Smali decompilation flag"]
    E --> J["Resources decompilation flag"]
    F --> K["Java decompilation flag"]
```

**Sources:** [sources/apkdecompiledialog.cpp:39-61](), [sources/apkdecompiledialog.h:9-31]()

### ApkDecompileWorker Process

The `ApkDecompileWorker` executes the decompilation in two phases:

1. **Apktool Phase**: Always executed to extract resources and optionally smali code
2. **Jadx Phase**: Conditionally executed if Java decompilation is requested

```mermaid
sequenceDiagram
    participant UI as "MainWindow"
    participant DW as "ApkDecompileWorker"
    participant PU as "ProcessUtils"
    participant AT as "apktool"
    participant JX as "jadx"
    
    UI->>DW: decompile()
    DW->>UI: started()
    DW->>UI: decompileProgress(25, "Running apktool...")
    DW->>PU: runCommand(java, apktool_args)
    PU->>AT: Execute apktool decompile
    AT-->>PU: Exit code
    PU-->>DW: ProcessResult
    
    alt Java decompilation enabled
        DW->>UI: decompileProgress(75, "Running jadx...")
        DW->>PU: runCommand(jadx, jadx_args)
        PU->>JX: Execute jadx decompile
        JX-->>PU: Exit code
        PU-->>DW: ProcessResult
    end
    
    DW->>UI: decompileFinished(apk, folder)
    DW->>UI: finished()
```

**Sources:** [sources/apkdecompileworker.cpp:10-59]()

### Apktool Command Construction

The `ApkDecompileWorker` constructs apktool commands based on user preferences:

```
java -Xmx{heapsize}m -jar {apktool.jar} d [-s] [-r] -o {output_folder} {apk_file}
```

Where:
- `-s`: Skip smali decompilation (if `m_Smali` is false)
- `-r`: Skip resource decompilation (if `m_Resources` is false)

**Sources:** [sources/apkdecompileworker.cpp:22-35]()

## Recompilation Stage

The `ApkRecompileWorker` rebuilds the modified project files back into an APK:

### ApkRecompileWorker Process

The recompilation process uses apktool to build the project directory:

```mermaid
graph TD
    A["ApkRecompileWorker.recompile()"] --> B["Get java executable"]
    B --> C["Get apktool.jar path"]
    C --> D["Build command arguments"]
    D --> E["Execute: java -Xmx{heap}m -jar apktool.jar b {folder}"]
    E --> F{"Exit code == 0?"}
    F -->|Yes| G["emit recompileFinished()"]
    F -->|No| H["emit recompileFailed()"]
    
    D --> I["Add --use-aapt2 if m_Aapt2 == true"]
    I --> E
```

**Sources:** [sources/apkrecompileworker.cpp:10-40]()

### AAPT2 Support

The worker supports both AAPT and AAPT2 build tools through the `m_Aapt2` flag:

```
java -Xmx{heapsize}m -jar {apktool.jar} b {project_folder} [--use-aapt2]
```

**Sources:** [sources/apkrecompileworker.cpp:27-29]()

## Signing Stage

The `ApkSignWorker` signs the recompiled APK using the uber-apk-signer tool:

### Signing Configuration

The signing process supports both default and custom keystore configurations:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `m_Apk` | QString | Path to APK file to sign |
| `m_Keystore` | QString | Path to keystore file (optional) |
| `m_KeystorePassword` | QString | Keystore password |
| `m_Alias` | QString | Key alias name |
| `m_AliasPassword` | QString | Key alias password |
| `m_Zipalign` | bool | Whether to perform zipalign optimization |

```mermaid
graph LR
    A["ApkSignWorker"] --> B{"Custom keystore?"}
    B -->|Yes| C["Add --ks, --ksPass, --ksAlias, --ksKeyPass"]
    B -->|No| D["Use default debug keystore"]
    C --> E{"Zipalign enabled?"}
    D --> E
    E -->|Yes| F["Default zipalign"]
    E -->|No| G["Add --skipZipAlign"]
    F --> H["Execute uber-apk-signer"]
    G --> H
```

**Sources:** [sources/apksignworker.cpp:26-35]()

### Uber-APK-Signer Command

The signing command always includes these base parameters:
- `-a {apk_path}`: APK file to sign
- `--allowResign`: Allow re-signing already signed APKs
- `--overwrite`: Overwrite existing signed APK

**Sources:** [sources/apksignworker.cpp:25-26]()

## Installation Stage

The `AdbInstallWorker` installs the signed APK to a connected Android device:

### ADB Installation Process

```mermaid
sequenceDiagram
    participant UI as "MainWindow"
    participant IW as "AdbInstallWorker"
    participant PU as "ProcessUtils"
    participant ADB as "adb"
    
    UI->>IW: install()
    IW->>UI: started()
    IW->>PU: adbExe()
    PU-->>IW: adb executable path
    IW->>PU: runCommand(adb, ["install", apk_path])
    PU->>ADB: Execute adb install
    ADB-->>PU: Exit code
    PU-->>IW: ProcessResult
    
    alt Exit code == 0
        IW->>UI: installFinished(apk)
    else Exit code != 0
        IW->>UI: installFailed(apk)
    end
    
    IW->>UI: finished()
```

**Sources:** [sources/adbinstallworker.cpp:10-33]()

The installation command is straightforward:
```
adb install {apk_path}
```

## Error Handling and Progress Reporting

All worker classes implement consistent error handling and progress reporting patterns:

### Signal Patterns

Each worker emits standardized signals:

| Signal Type | Purpose | Parameters |
|-------------|---------|------------|
| `started()` | Worker thread began execution | None |
| `finished()` | Worker thread completed (success or failure) | None |
| `{operation}Finished()` | Operation completed successfully | Relevant file paths |
| `{operation}Failed()` | Operation failed | Relevant file paths |
| `{operation}Progress()` | Progress update (decompile only) | Percentage, message |

**Sources:** [sources/apkdecompileworker.h:18-24](), [sources/apkrecompileworker.h:15-20](), [sources/apksignworker.h:19-24](), [sources/adbinstallworker.h:14-19]()

### ProcessUtils Integration

All workers use `ProcessUtils` for external tool execution, providing consistent:
- Tool path resolution
- Command execution
- Exit code handling
- Java heap size management

**Sources:** [sources/apkdecompileworker.cpp:16-17](), [sources/apkrecompileworker.cpp:16-17](), [sources/apksignworker.cpp:16-17](), [sources/adbinstallworker.cpp:16]()

---

# Page: Syntax Highlighting & Theming

# Syntax Highlighting & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/dark.qss](resources/dark.qss)
- [resources/dark.theme](resources/dark.theme)
- [resources/fugue/color.png](resources/fugue/color.png)
- [resources/java.def](resources/java.def)
- [resources/light.qss](resources/light.qss)
- [resources/light.theme](resources/light.theme)
- [resources/numbers.def](resources/numbers.def)
- [resources/smali.def](resources/smali.def)
- [resources/strings.def](resources/strings.def)
- [resources/xml.def](resources/xml.def)
- [resources/yml.def](resources/yml.def)

</details>



This document explains APK Studio's syntax highlighting system for code editors and the theming infrastructure that provides both syntax coloring and UI styling. The system supports multiple programming languages commonly found in Android applications and offers both light and dark visual themes.

For information about the file editors that utilize these features, see [File Editors](#3.1). For overall UI component architecture, see [User Interface Components](#3).

## Purpose and Scope

APK Studio's syntax highlighting and theming system provides:

- **Syntax highlighting** for Java, Smali, XML, and YAML files using rule-based pattern matching
- **Theme support** with light and dark color schemes for both syntax highlighting and UI elements
- **Extensible architecture** using definition files (`.def`) and theme files (`.theme`, `.qss`)
- **Integration** with the `SourceCodeEdit` component for real-time syntax coloring

## Syntax Highlighting Architecture

The syntax highlighting system uses a modular approach with definition files that specify language patterns and theme files that define color schemes.

### Syntax Highlighting System Overview

```mermaid
graph TB
    subgraph "Language Definition Files"
        JavaDef["java.def<br/>Java Language Rules"]
        SmaliDef["smali.def<br/>Smali Assembly Rules"]
        XmlDef["xml.def<br/>XML Markup Rules"]
        YmlDef["yml.def<br/>YAML Rules"]
        NumbersDef["numbers.def<br/>Shared Number Patterns"]
        StringsDef["strings.def<br/>Shared String Patterns"]
    end
    
    subgraph "Theme Definition Files"
        DarkTheme["dark.theme<br/>Dark Color Scheme"]
        LightTheme["light.theme<br/>Light Color Scheme"]
    end
    
    subgraph "Editor Integration"
        SourceEdit["SourceCodeEdit<br/>Qt Text Editor"]
        Highlighter["Syntax Highlighter<br/>Pattern Processor"]
    end
    
    subgraph "Pattern Categories"
        Keywords["keywords"]
        Comments["comments"]
        Strings["strings"]
        Numbers["numbers"]
        Variables["variables"]
        Namespace["namespace"]
        Annotations["annotations"]
        Constants["constants"]
        Attributes["attributes"]
        Resources["resources"]
    end
    
    JavaDef --> NumbersDef
    JavaDef --> StringsDef
    SmaliDef --> NumbersDef
    SmaliDef --> StringsDef
    YmlDef --> NumbersDef
    YmlDef --> StringsDef
    
    JavaDef --> Highlighter
    SmaliDef --> Highlighter
    XmlDef --> Highlighter
    YmlDef --> Highlighter
    
    DarkTheme --> Highlighter
    LightTheme --> Highlighter
    
    Highlighter --> SourceEdit
    
    Highlighter --> Keywords
    Highlighter --> Comments
    Highlighter --> Strings
    Highlighter --> Numbers
    Highlighter --> Variables
    Highlighter --> Namespace
    Highlighter --> Annotations
    Highlighter --> Constants
    Highlighter --> Attributes
    Highlighter --> Resources
```

Sources: [resources/java.def:1-9](), [resources/smali.def:1-7](), [resources/xml.def:1-14](), [resources/yml.def:1-8](), [resources/numbers.def:1-3](), [resources/strings.def:1-3]()

### Language Definition File Format

Definition files use a simple rule-based syntax to specify highlighting patterns for different token types.

| Pattern Type | Syntax | Purpose |
|--------------|--------|---------|
| `keywords` | `keywords <regex>` | Identifies language keywords and operators |
| `comments` | `comments <regex>` | Matches single-line comments |
| `comments?` | `comments? <regex>` | Matches multi-line comment delimiters |
| `strings` | `strings <regex>` | Identifies string literals |
| `numbers` | `numbers <regex>` | Matches numeric constants |
| `variables` | `variables <regex>` | Identifies variable names |
| `namespace` | `namespace <regex>` | Matches package/namespace declarations |
| `annotations` | `annotations <regex>` | Identifies annotation syntax |
| `constants` | `constants <regex>` | Matches constant identifiers |
| `attributes` | `attributes <regex>` | XML/HTML attribute names |
| `resources` | `resources <regex>` | Android resource references |
| `@include` | `@include <filename>` | Includes shared pattern definitions |

### Language-Specific Patterns

#### Java Language Support

```mermaid
graph LR
    subgraph "Java Syntax Categories"
        JavaNS["namespace<br/>package/import statements"]
        JavaKW["keywords<br/>Java reserved words"]
        JavaConst["constants<br/>ALL_CAPS identifiers"]
        JavaAnnot["annotations<br/>@Override, @Deprecated"]
        JavaComm["comments<br/>// and /* */ style"]
    end
    
    subgraph "Shared Patterns"
        SharedNum["numbers<br/>from numbers.def"]
        SharedStr["strings<br/>from strings.def"]
    end
    
    JavaNS --> SharedNum
    JavaKW --> SharedStr
    JavaConst --> SharedNum
    JavaAnnot --> SharedStr
    JavaComm --> SharedNum
```

The Java definition file provides comprehensive highlighting for Java source code:

- **Keywords**: All Java reserved words including `class`, `public`, `private`, `static`, `final`, etc.
- **Namespace patterns**: Package and import declarations using `^(import|package)\s[a-zA-Z0-9\.]+\b`
- **Constants**: All-caps identifiers following Java naming conventions
- **Annotations**: Java annotation syntax starting with `@`

Sources: [resources/java.def:1-9]()

#### Smali Assembly Support

Smali is the assembly language for Android's Dalvik Virtual Machine. The definition provides:

- **Variables**: Dalvik register references like `v0`, `p1` using pattern `\b[pv][0-9]+\b`
- **Namespace**: Class references in Dalvik format `L<classname>;`
- **Keywords**: Smali directives starting with dot notation like `.method`, `.field`
- **Comments**: Hash-style comments `#[^\n]*`

Sources: [resources/smali.def:1-7]()

#### XML Markup Support

XML highlighting covers Android layouts, manifests, and other XML files:

- **Keywords**: XML tags with various formats including namespaced tags
- **Attributes**: XML attribute names, including namespaced attributes
- **Resources**: Android resource references like `@string/app_name`
- **Comments**: XML comment blocks `<!-- ... -->`

Sources: [resources/xml.def:1-14]()

## Theme System Architecture

APK Studio supports both syntax highlighting themes and UI themes through separate but coordinated systems.

### Theme Application Flow

```mermaid
graph TB
    subgraph "Theme Configuration"
        UserPref["User Preference<br/>Light/Dark Selection"]
        AppSettings["Application Settings<br/>Theme Persistence"]
    end
    
    subgraph "Syntax Theme Files"
        LightSyn["light.theme<br/>Light Syntax Colors"]
        DarkSyn["dark.theme<br/>Light Syntax Colors"]
    end
    
    subgraph "UI Theme Files"
        LightQSS["light.qss<br/>Light UI Stylesheet"]
        DarkQSS["dark.qss<br/>Dark UI Stylesheet"]
    end
    
    subgraph "Application Components"
        SrcEdit["SourceCodeEdit<br/>Code Editor Widget"]
        Sidebar["SourceCodeSidebarWidget<br/>Line Numbers"]
        MainUI["MainWindow<br/>Primary Interface"]
    end
    
    UserPref --> AppSettings
    AppSettings --> LightSyn
    AppSettings --> DarkSyn
    AppSettings --> LightQSS
    AppSettings --> DarkQSS
    
    LightSyn --> SrcEdit
    DarkSyn --> SrcEdit
    LightQSS --> SrcEdit
    LightQSS --> Sidebar
    DarkQSS --> SrcEdit
    DarkQSS --> Sidebar
    
    LightQSS --> MainUI
    DarkQSS --> MainUI
```

Sources: [resources/light.theme:1-12](), [resources/dark.theme:1-12](), [resources/light.qss:1-17](), [resources/dark.qss:1-14]()

### Syntax Theme Color Schemes

Both light and dark themes define colors for all syntax highlighting categories:

| Category | Light Theme | Dark Theme | Usage |
|----------|-------------|------------|--------|
| `keywords` | `#000066` (bold) | `#4298b5` (bold) | Language keywords |
| `comments` | `#999999` | `#8ec06c` | Code comments |
| `strings` | `#007524` | `#ecb731` | String literals |
| `numbers` | `#552200` | `#2dde98` | Numeric values |
| `variables` | `#0000ff` | `#0dd3ff` | Variable names |
| `namespace` | `#000066` | `#74d2e7` | Package/namespace |
| `annotations` | `#666666` (bold, underline) | `#efefef` (bold, underline) | Java annotations |
| `constants` | `#00aa34` (bold) | `#00aa34` (bold) | Constant values |
| `attributes` | `#000066` | `#74d2e7` | XML attributes |
| `resources` | `#007524` (bold) | `#ecb731` (bold) | Android resources |

Sources: [resources/light.theme:1-12](), [resources/dark.theme:1-12]()

### UI Stylesheet Integration

Qt StyleSheets (QSS) provide UI component theming beyond syntax highlighting:

#### SourceCodeEdit Styling

The main code editor component receives theme-specific styling:

**Light Theme**:
- Background: `#fff` (white)
- Text: `#222` (dark gray)
- Selection background: `#c4dff6` (light blue)
- Font: `Courier 10pt`

**Dark Theme**:
- Background: `#222` (dark gray)
- Text: `#ccc` (light gray)
- Selection background: `#000` (black)

Sources: [resources/light.qss:1-9](), [resources/dark.qss:1-6]()

#### Sidebar Component Styling

The `SourceCodeSidebarWidget` for line numbers gets coordinated styling:

**Light Theme**:
- Background: `#eff3f6` (very light gray)
- Text: `#59626a` (medium gray)

**Dark Theme**:
- Background: `#000` (black)
- Text: `#aaa` (light gray)

Sources: [resources/light.qss:11-16](), [resources/dark.qss:8-13]()

## Implementation Integration

### Editor Component Integration

The syntax highlighting and theming system integrates with APK Studio's text editing components through the Qt framework's syntax highlighting infrastructure. The `SourceCodeEdit` widget applies both QSS styling and syntax highlighting rules simultaneously.

### Resource Management

Theme and definition files are embedded as Qt resources, making them available at runtime without external file dependencies. The resource system ensures consistent theming across all supported platforms.

### Pattern Matching Engine

The syntax highlighting engine processes definition files to create regex-based pattern matchers that operate in real-time as users type. The modular `@include` system allows for shared pattern definitions across multiple language types.

Sources: [resources/numbers.def:1-3](), [resources/strings.def:1-3]()

---

# Page: Development & Build System

# Development & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [apkstudio.pro](apkstudio.pro)
- [build/linux.sh](build/linux.sh)
- [build/osx.sh](build/osx.sh)
- [resources/all.qrc](resources/all.qrc)

</details>



This document covers APK Studio's development environment setup, build configuration, and cross-platform distribution system. It details the Qt-based build system, dependency management through Git submodules, CI/CD pipeline configuration, and packaging for different operating systems.

For information about the automated CI/CD deployment process, see [CI/CD Pipeline](#5.1). For development environment configuration files, see [Project Configuration](#5.2).

## Build System Overview

APK Studio uses Qt's qmake build system with a cross-platform configuration that supports Linux, macOS, and Windows. The build process integrates Git version information and manages platform-specific packaging requirements.

```mermaid
graph TB
    subgraph "Source Management"
        SRC["apkstudio.pro<br/>Main Project File"]
        SUB[".gitmodules<br/>Dependency Submodules"]
        RES["resources/all.qrc<br/>Embedded Resources"]
    end
    
    subgraph "Build Scripts"  
        LIN["build/linux.sh<br/>Linux AppImage Build"]
        MAC["build/osx.sh<br/>macOS DMG Build"]
        WIN["build/windows.bat<br/>Windows ZIP Build"]
    end
    
    subgraph "Qt Build System"
        QMAKE["qmake<br/>Project Generation"]
        MAKE["make<br/>Compilation"]
        DEPLOY["Platform Deploy Tools"]
    end
    
    subgraph "Dependencies"
        QHEX["QHexView<br/>Hex Editor Component"]
        DARK["Qt-Frameless-Window-DarkStyle<br/>Dark Theme Support"]
        QT["Qt 5.12+ Framework"]
    end
    
    subgraph "Output Artifacts"
        AI["ApkStudio-x86_64.AppImage<br/>Linux Distribution"]
        DMG["ApkStudio-x86_64.dmg<br/>macOS Distribution"] 
        ZIP["ApkStudio-x86.zip<br/>Windows Distribution"]
    end
    
    SRC --> QMAKE
    SUB --> QHEX
    SUB --> DARK
    RES --> QMAKE
    
    QMAKE --> MAKE
    MAKE --> DEPLOY
    
    LIN --> AI
    MAC --> DMG
    WIN --> ZIP
    
    QHEX --> QMAKE
    DARK --> QMAKE
    QT --> QMAKE
```

Sources: [apkstudio.pro:1-127](), [build/linux.sh:1-22](), [build/osx.sh:1-26](), [.gitmodules:1-7]()

## Project Configuration

The main project configuration is defined in `apkstudio.pro`, which specifies compilation settings, source files, dependencies, and platform-specific configurations.

### Core Build Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `TARGET` | ApkStudio | Executable name |
| `TEMPLATE` | app | Application project type |
| `CONFIG` | c++11 | C++11 standard requirement |
| `QT` | core gui widgets | Required Qt modules |

The project includes two Git submodules as dependencies:
- `QHexView` - Hex editor widget component
- `Qt-Frameless-Window-DarkStyle` - Dark theme styling support

Sources: [apkstudio.pro:3-8](), [apkstudio.pro:1](), [.gitmodules:1-7]()

### Source File Organization

```mermaid
graph TB
    subgraph "Project Structure"
        PRO["apkstudio.pro<br/>Project Definition"]
        
        subgraph "Source Categories"
            HDR["HEADERS<br/>C++ Header Files"]
            SRC["SOURCES<br/>C++ Implementation Files"]
            RES["RESOURCES<br/>Qt Resource Collections"]
            OTHER["OTHER_FILES<br/>Build Scripts & Documentation"]
        end
        
        subgraph "Key Components"
            MAIN["sources/main.cpp<br/>Application Entry Point"]
            MW["sources/mainwindow.h/cpp<br/>Main UI Controller"]
            WORKERS["Worker Classes<br/>Threaded Operations"]
            DIALOGS["Dialog Classes<br/>UI Configuration"]
            EDITORS["Editor Classes<br/>File Content Viewers"]
        end
    end
    
    PRO --> HDR
    PRO --> SRC  
    PRO --> RES
    PRO --> OTHER
    
    SRC --> MAIN
    SRC --> MW
    SRC --> WORKERS
    SRC --> DIALOGS
    SRC --> EDITORS
```

The source files are organized into logical categories with worker classes for background operations, dialog classes for user configuration, and specialized editor classes for different file types.

Sources: [apkstudio.pro:10-55](), [apkstudio.pro:57-69]()

## Cross-Platform Build Scripts

Each platform has a dedicated build script that handles platform-specific compilation and packaging requirements.

### Linux Build Process

The Linux build script creates an AppImage package using `linuxdeployqt`:

```mermaid
flowchart TD
    START["build/linux.sh Execution"] --> MKDIR["Create Build Directory"]
    MKDIR --> QMAKE["qmake CONFIG+=release PREFIX=/usr"]
    QMAKE --> MAKE["make compilation"]
    MAKE --> INSTALL["make install INSTALL_ROOT=AppDir"]
    INSTALL --> LDQT["Download linuxdeployqt"]
    LDQT --> DEPS["Copy NSS Dependencies"]
    DEPS --> APPIMG["Generate AppImage"]
    APPIMG --> TAG{"TRAVIS_TAG exists?"}
    TAG -->|Yes| RENAME["Rename with version tag"]
    TAG -->|No| DEPLOY["Move to deploy directory"]
    RENAME --> DEPLOY
```

Key operations:
- Uses `qmake` with release configuration and `/usr` prefix
- Installs to `AppDir` for AppImage packaging
- Downloads `linuxdeployqt` for dependency bundling
- Includes NSS libraries for SSL support
- Generates final AppImage with Qt plugins

Sources: [build/linux.sh:1-22]()

### macOS Build Process  

The macOS build creates a DMG disk image using `macdeployqt`:

```mermaid
flowchart TD
    START["build/osx.sh Execution"] --> MKDIR["Create Build Directory"]
    MKDIR --> QMAKE["qmake CONFIG+=release"]
    QMAKE --> MAKE["make compilation"]
    MAKE --> MACDEPLOY["macdeployqt ApkStudio.app"]
    MACDEPLOY --> DMGDIR["Create DMG Directory Structure"]
    DMGDIR --> APPLINK["Create Applications Symlink"]
    APPLINK --> HDIUTIL["hdiutil create DMG"]
    HDIUTIL --> TAG{"TRAVIS_TAG exists?"}
    TAG -->|Yes| RENAME["Rename with version tag"]
    TAG -->|No| DEPLOY["Move to deploy directory"]
    RENAME --> DEPLOY
```

The macOS build process creates a standard DMG package with an Applications folder shortcut for easy installation.

Sources: [build/osx.sh:1-26]()

## Version Management and Git Integration

The build system automatically extracts Git information and embeds it as compile-time definitions:

| Git Information | Variable | Usage |
|----------------|----------|-------|
| Current branch | `GIT_BRANCH` | Development tracking |
| Full commit hash | `GIT_COMMIT_FULL` | Exact version identification |
| Commit count | `GIT_COMMIT_NUMBER` | Build numbering |
| Short commit hash | `GIT_COMMIT_SHORT` | Compact version display |
| Current tag | `GIT_TAG` | Release versioning |

```mermaid
graph TB
    subgraph "Git Repository State"
        BRANCH["git rev-parse --abbrev-ref HEAD"]
        FULL["git rev-parse HEAD"] 
        COUNT["git rev-list HEAD --count"]
        SHORT["git rev-parse --short HEAD"]
        TAG["git tag -l --points-at HEAD"]
    end
    
    subgraph "Build Definitions"
        DEF_BRANCH["GIT_BRANCH"]
        DEF_FULL["GIT_COMMIT_FULL"]
        DEF_COUNT["GIT_COMMIT_NUMBER"] 
        DEF_SHORT["GIT_COMMIT_SHORT"]
        DEF_TAG["GIT_TAG"]
    end
    
    subgraph "Version Logic"
        TAGCHECK{"GIT_TAG empty?"}
        WINVER["Windows: TAG.COUNT"]
        UNIXVER["Unix: TAG only"]
        MACPLIST["macOS: Update Info.plist"]
    end
    
    BRANCH --> DEF_BRANCH
    FULL --> DEF_FULL
    COUNT --> DEF_COUNT
    SHORT --> DEF_SHORT
    TAG --> DEF_TAG
    
    DEF_TAG --> TAGCHECK
    TAGCHECK -->|No| WINVER
    TAGCHECK -->|No| UNIXVER
    TAGCHECK -->|No| MACPLIST
```

The versioning system uses Git tags for release versions, with platform-specific version formatting. Windows includes the commit count in the version number, while Unix systems use only the tag.

Sources: [apkstudio.pro:103-126]()

## Resource Management

APK Studio embeds resources using Qt's resource system defined in `resources/all.qrc`:

| Resource Category | Prefix | Content |
|------------------|--------|---------|
| Syntax Highlighting | `/highlights` | Language definition files (`.def`) |
| Icons | `/icons` | UI icons and application icon |
| Images | `/images` | Splash screen and branding |
| Styles | `/styles` | Dark and light theme stylesheets |
| Themes | `/themes` | Theme configuration files |
| Documentation | `/` | About page HTML |

```mermaid
graph TB
    subgraph "Qt Resource System"
        QRC["resources/all.qrc<br/>Resource Collection"]
        
        subgraph "Syntax Highlighting"
            JAVA["java.def"]
            SMALI["smali.def"] 
            XML["xml.def"]
            HTML["html.def"]
            YAML["yaml.def"]
            PROPS["properties.def"]
            NUMS["numbers.def"]
            STRS["strings.def"]
        end
        
        subgraph "UI Assets"
            ICONS["Application Icons"]
            FUGUE["Fugue Icon Set"]
            ICONS8["Icons8 Collection"]
            SPLASH["Splash Screen"]
            CHECKER["Checkerboard Pattern"]
        end
        
        subgraph "Theming"
            DARKQSS["dark.qss"]
            LIGHTQSS["light.qss"]
            DARKTHEME["dark.theme"]
            LIGHTTHEME["light.theme"]
        end
    end
    
    QRC --> JAVA
    QRC --> SMALI
    QRC --> XML
    QRC --> HTML
    QRC --> YAML
    QRC --> PROPS
    QRC --> NUMS
    QRC --> STRS
    
    QRC --> ICONS
    QRC --> FUGUE
    QRC --> ICONS8
    QRC --> SPLASH
    QRC --> CHECKER
    
    QRC --> DARKQSS
    QRC --> LIGHTQSS
    QRC --> DARKTHEME
    QRC --> LIGHTTHEME
```

The resource system supports syntax highlighting for multiple programming languages commonly found in Android applications, comprehensive theming support, and a complete icon set for the user interface.

Sources: [resources/all.qrc:1-44](), [apkstudio.pro:57-59]()

## Platform-Specific Configuration

The build system includes platform-specific settings for proper integration with each operating system:

### Unix/Linux Configuration
- Installation prefix: `/usr/local` (configurable)
- Desktop integration: `apkstudio.desktop` file
- Icon installation: System pixmaps directory
- Executable name: lowercase `apkstudio`

### macOS Configuration  
- Application icon: `resources/icon.icns`
- Bundle info: Automatic `Info.plist` updates
- Version handling: `CFBundleShortVersionString` updates

### Windows Configuration
- Application icon: `resources/icon.ico` 
- Company metadata: "Vaibhav Pandey -aka- VPZ"
- Product description: Embedded in executable
- Version format: Includes commit count

Sources: [apkstudio.pro:71-126]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.travis.yml](.travis.yml)
- [build/windows.bat](build/windows.bat)

</details>



## Purpose and Scope

This document describes APK Studio's automated continuous integration and continuous deployment (CI/CD) pipeline that builds and distributes cross-platform releases. The pipeline handles compilation, packaging, and deployment across Linux, macOS, and Windows platforms using Travis CI and AppVeyor services.

For information about the Qt project configuration and build dependencies, see [Project Configuration](#5.2). For details about the overall development infrastructure, see [Development & Build System](#5).

## CI/CD Platform Overview

The CI/CD system uses two different platforms to provide comprehensive cross-platform build coverage:

```mermaid
graph TB
    subgraph "Source Control"
        GH["GitHub Repository<br/>vaibhavpandeyvpz/apkstudio"]
        TAG["Git Tags<br/>Release Triggers"]
    end
    
    subgraph "CI Platforms"
        TC["Travis CI<br/>.travis.yml"]
        AC["AppVeyor<br/>.appveyor.yml"]
    end
    
    subgraph "Build Environments"
        TL["Ubuntu Xenial<br/>Qt 5.12.3"]
        TM["macOS Xcode 9.3<br/>Qt via Homebrew"]
        AW32["Windows VS2015<br/>Qt 5.10.1 x86"]
        AW64["Windows VS2015<br/>Qt 5.10.1 x64"]
    end
    
    subgraph "Build Scripts"
        LS["build/linux.sh"]
        OS["build/osx.sh"] 
        WB["build/windows.bat"]
    end
    
    subgraph "Deployment Targets"
        GHR["GitHub Releases<br/>Automated Upload"]
    end
    
    GH --> TC
    GH --> AC
    TAG --> TC
    TAG --> AC
    
    TC --> TL
    TC --> TM
    AC --> AW32
    AC --> AW64
    
    TL --> LS
    TM --> OS
    AW32 --> WB
    AW64 --> WB
    
    TC --> GHR
    AC --> GHR
```

Sources: [.travis.yml:1-47](), [.appveyor.yml:1-36]()

## Travis CI Configuration

Travis CI handles Linux and macOS builds through a matrix configuration that defines two distinct build environments.

### Build Matrix

| Platform | OS Distribution | Qt Version | Additional Packages |
|----------|----------------|------------|-------------------|
| Linux | Ubuntu Xenial | 5.12.3 | libgl1-mesa-dev |
| macOS | Xcode 9.3 | Latest via Homebrew | None |

The matrix is defined in [.travis.yml:3-13]() and uses conditional logic to install platform-specific dependencies:

### Linux Build Environment

The Linux build environment setup includes:
- Ubuntu Xenial distribution with sudo privileges
- Qt 5.12.3 installation from Beineri PPA repository
- Mesa OpenGL development libraries for graphics support

The installation process is handled in [.travis.yml:15-32]():
```
before_install: |
  if [[ $TRAVIS_OS_NAME == "linux" ]]; then
    sudo add-apt-repository ppa:beineri/opt-qt-5.12.3-xenial -y
    sudo apt-get update -q
  fi
```

### macOS Build Environment

The macOS build uses:
- Xcode 9.3 image for consistent toolchain
- Qt installation via Homebrew package manager
- Force linking of Qt to ensure proper detection

### Build Execution

Both platforms execute their respective build scripts through conditional statements in [.travis.yml:34-36]():
- Linux: `build/linux.sh`
- macOS: `build/osx.sh`

### Deployment Configuration

Travis CI deploys successful builds to GitHub Releases when triggered by Git tags. The deployment configuration in [.travis.yml:38-46]() includes:
- Encrypted API key for GitHub authentication
- Glob pattern matching for deployment artifacts in `deploy/*`
- Tag-based deployment trigger

Sources: [.travis.yml:1-47]()

## AppVeyor Configuration

AppVeyor provides Windows build capabilities through Visual Studio 2015 with support for both x86 and x64 architectures.

### Windows Build Matrix

The Windows build matrix creates two parallel build jobs:

| Architecture | Qt Path | Visual Studio Config |
|--------------|---------|-------------------|
| x86 | `C:\Qt\5.10.1\msvc2015` | x86 |
| x64 | `C:\Qt\5.10.1\msvc2015_64` | x64 |

### Build Environment Setup

The build environment initialization includes:
- Git submodule initialization: `git submodule update --init --recursive` [.appveyor.yml:11]()
- Visual Studio 2015 toolchain activation: `vcvarsall.bat %VCARCH%` [.appveyor.yml:14]()
- Qt binary path configuration: `set PATH="%QTDIR%\bin";%PATH%` [.appveyor.yml:17]()

### Build Process

The build process executes the Windows-specific build script:
```
build_script:
  - call "%APPVEYOR_BUILD_FOLDER%\build\windows.bat"
```

### Artifact Collection

AppVeyor collects build artifacts automatically:
- Path pattern: `deploy\*.zip` [.appveyor.yml:23]()
- Artifact name: `archives` [.appveyor.yml:24]()

### Deployment Strategy

Windows builds deploy to GitHub Releases with the following conditions:
- Target branch: `master` [.appveyor.yml:33]()
- Trigger: Repository tags (`appveyor_repo_tag: true`) [.appveyor.yml:34]()
- Provider: GitHub with encrypted authentication token [.appveyor.yml:28-29]()

Sources: [.appveyor.yml:1-36]()

## Build Process Flow

The build process follows a standardized pattern across all platforms with platform-specific variations for packaging and deployment:

```mermaid
flowchart TD
    START["Build Triggered<br/>Git Tag Push"]
    
    subgraph "Travis CI Flow"
        TI["Travis Init<br/>Matrix Selection"]
        TL["Linux Setup<br/>Qt 5.12.3 + Mesa"]
        TM["macOS Setup<br/>Qt via Homebrew"]
        TLS["Execute build/linux.sh<br/>qmake + linuxdeployqt"]
        TMS["Execute build/osx.sh<br/>qmake + macdeployqt"]
        TLD["Linux Deploy<br/>AppImage to deploy/"]
        TMD["macOS Deploy<br/>DMG to deploy/"]
    end
    
    subgraph "AppVeyor Flow"  
        AI["AppVeyor Init<br/>VS2015 + Qt 5.10.1"]
        ASM["Git Submodule Init<br/>--init --recursive"]
        AVC["vcvarsall.bat Setup<br/>x86/x64 Toolchain"]
        AWB["Execute build/windows.bat<br/>qmake + nmake + windeployqt"]
        AZ["7zip Packaging<br/>ApkStudio-ARCH.zip"]
        AD["Windows Deploy<br/>ZIP to deploy/"]
    end
    
    subgraph "GitHub Release"
        GHR["GitHub Releases<br/>Automated Upload"]
        ASSETS["Release Assets<br/>AppImage, DMG, ZIP files"]
    end
    
    START --> TI
    START --> AI
    
    TI --> TL
    TI --> TM
    TL --> TLS
    TM --> TMS
    TLS --> TLD
    TMS --> TMD
    
    AI --> ASM
    ASM --> AVC  
    AVC --> AWB
    AWB --> AZ
    AZ --> AD
    
    TLD --> GHR
    TMD --> GHR
    AD --> GHR
    GHR --> ASSETS
```

Sources: [.travis.yml:34-46](), [.appveyor.yml:19-35](), [build/windows.bat:1-19]()

## Windows Build Script Analysis

The Windows build script `build/windows.bat` demonstrates the complete Windows build and packaging process:

### Build Directory Setup
```batch
mkdir "%APPVEYOR_BUILD_FOLDER%-build"
```
Creates a separate build directory to maintain clean source separation [build/windows.bat:4]().

### Qt Build Process
The script uses Qt's build system:
- `qmake CONFIG+=release` generates optimized release makefiles [build/windows.bat:6]()
- `nmake` compiles the application using Visual Studio toolchain [build/windows.bat:8]()

### Deployment Packaging
The deployment process involves:
1. **Temporary Directory Creation**: `set "DEPLOYMENT_DIR=%TEMP%\ApkStudio-%RANDOM%.tmp"` [build/windows.bat:10]()
2. **Executable Copy**: `xcopy` moves the built executable to deployment directory [build/windows.bat:12]()
3. **Dependency Resolution**: `windeployqt` automatically packages Qt dependencies [build/windows.bat:13]()
4. **Archive Creation**: 7-Zip packages everything into a distributable ZIP file [build/windows.bat:18]()

### Dynamic Naming Convention
The build script implements dynamic naming based on Git tags:
```batch
set SETUP_FILE_PREFIX=ApkStudio
if not "%APPVEYOR_REPO_TAG_NAME%"=="" set SETUP_FILE_PREFIX=%SETUP_FILE_PREFIX%-%APPVEYOR_REPO_TAG_NAME%
```
This creates versioned release files when building from tagged commits [build/windows.bat:16-17]().

Sources: [build/windows.bat:1-19]()

## Deployment Strategy

### Release Trigger Mechanism

Both CI platforms use Git tags as deployment triggers:
- **Travis CI**: `on: tags: true` [.travis.yml:45-46]()
- **AppVeyor**: `appveyor_repo_tag: true` [.appveyor.yml:34]()

### Artifact Distribution

| Platform | Artifact Type | File Pattern | Deployment Location |
|----------|---------------|--------------|-------------------|
| Linux | AppImage | `apkstudio-x86_64.AppImage` | `deploy/*` |
| macOS | Disk Image | `apkstudio-x86_64.dmg` | `deploy/*` |
| Windows x86 | ZIP Archive | `ApkStudio-x86.zip` | `deploy\*.zip` |
| Windows x64 | ZIP Archive | `ApkStudio-x64.zip` | `deploy\*.zip` |

### Authentication and Security

Both platforms use encrypted authentication tokens:
- **Travis CI**: Encrypted GitHub API key stored in [.travis.yml:40-41]()
- **AppVeyor**: Encrypted GitHub auth token stored in [.appveyor.yml:28-29]()

### Deployment Conditions

The deployment system ensures releases are only created from:
- Tagged commits (version releases)
- Successful builds across all platform matrix combinations
- Master branch commits (AppVeyor only)

Sources: [.travis.yml:38-46](), [.appveyor.yml:26-35]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [resources/apkstudio.desktop](resources/apkstudio.desktop)

</details>



This document covers the development environment configuration for APK Studio, including version control ignore patterns and desktop integration setup. This configuration ensures a clean development workflow and proper system integration across different platforms.

For information about the automated build and deployment infrastructure, see [CI/CD Pipeline](#5.1). For details about the core application architecture, see [Architecture & Design](#2).

## Development Environment Setup

APK Studio uses standard Qt/C++ development practices with specific configuration files to manage the development environment and ensure consistent builds across different platforms and IDEs.

### Version Control Configuration

The project uses Git for version control with a comprehensive `.gitignore` file that excludes build artifacts, IDE-specific files, and Qt-generated files from version control.

#### Build Artifacts and Object Files

The ignore configuration excludes all C++ compilation artifacts:

| File Type | Patterns | Purpose |
|-----------|----------|---------|
| Object Files | `*.slo`, `*.lo`, `*.o` | Compiled object files |
| Libraries | `*.a`, `*.la`, `*.lai` | Static libraries |
| Shared Libraries | `*.so`, `*.dll`, `*.dylib` | Dynamic libraries |

#### Qt Framework Files

Qt-specific generated files are excluded from version control:

| Category | Patterns | Description |
|----------|----------|-------------|
| Meta-Object Files | `*.moc`, `moc_*.cpp`, `moc_*.h` | Qt meta-object system files |
| Resource Files | `qrc_*.cpp` | Compiled Qt resource files |
| UI Files | `ui_*.h` | Generated UI header files |
| Build Scripts | `object_script.*.Release`, `object_script.*.Debug` | Platform-specific build scripts |
| Cache Files | `.qmake.cache`, `.qmake.stash` | qmake cache and configuration |

#### IDE Configuration Files

The configuration excludes IDE-specific files that vary between developers:

- Qt Creator files: `*.pro.user*`, `*.autosave`, `*creator.user*`
- Qt Quick files: `*.qmlproject.user*`
- CMake files: `CMakeLists.txt.user*`, `compile_commands.json`
- Build directories: `Makefile*`, `*build-*`

**Git Ignore Configuration:**
```mermaid
graph TB
    subgraph "Version Control Exclusions"
        GI[".gitignore"]
        
        subgraph "C++ Build Artifacts"
            OBJ["Object Files<br/>*.o, *.slo, *.lo"]
            LIB["Libraries<br/>*.a, *.so, *.dll"]
        end
        
        subgraph "Qt Generated Files"
            MOC["Meta-Object Files<br/>*.moc, moc_*.cpp"]
            QRC["Resource Files<br/>qrc_*.cpp"]
            UI["UI Headers<br/>ui_*.h"]
            CACHE["Cache Files<br/>.qmake.cache"]
        end
        
        subgraph "IDE Specific Files"
            QTCREATOR["Qt Creator<br/>*.pro.user, *.autosave"]
            CMAKE["CMake Files<br/>CMakeLists.txt.user"]
            BUILD["Build Directories<br/>*build-*, Makefile*"]
        end
    end
    
    GI --> OBJ
    GI --> LIB
    GI --> MOC
    GI --> QRC
    GI --> UI
    GI --> CACHE
    GI --> QTCREATOR
    GI --> CMAKE
    GI --> BUILD
```

Sources: [.gitignore:1-50]()

### Desktop Integration

APK Studio provides desktop integration for Linux systems through a standard `.desktop` file that defines how the application appears in desktop environments and application menus.

#### Desktop Entry Configuration

The desktop integration is configured through a freedesktop.org-compliant desktop entry file:

| Property | Value | Purpose |
|----------|-------|---------|
| `Name` | `ApkStudio` | Application display name |
| `Comment` | Descriptive text about reverse-engineering capabilities | Tooltip/description |
| `Exec` | `apkstudio` | Executable command |
| `Icon` | `icon` | Application icon identifier |
| `Categories` | `Development` | Menu category placement |
| `Type` | `Application` | Entry type designation |
| `Terminal` | `false` | GUI application flag |

The desktop entry categorizes APK Studio as a development tool and provides the necessary metadata for proper system integration.

**Desktop Integration Architecture:**
```mermaid
graph TB
    subgraph "Desktop Environment Integration"
        DE["Desktop Environment<br/>(GNOME, KDE, XFCE)"]
        
        subgraph "Application Registration"
            DESKTOP["apkstudio.desktop"]
            PROPS["Desktop Entry Properties"]
        end
        
        subgraph "System Integration Points"
            MENU["Application Menu<br/>Development Category"]
            ICON["Icon Display<br/>icon identifier"]
            EXEC["Command Execution<br/>apkstudio binary"]
        end
        
        subgraph "User Experience"
            LAUNCH["Application Launch"]
            TOOLTIP["Application Description"]
        end
    end
    
    DE --> DESKTOP
    DESKTOP --> PROPS
    
    PROPS --> MENU
    PROPS --> ICON
    PROPS --> EXEC
    
    MENU --> LAUNCH
    ICON --> TOOLTIP
    EXEC --> LAUNCH
```

Sources: [resources/apkstudio.desktop:1-9]()

## Development Workflow Configuration

The project configuration files work together to provide a clean development environment that supports multiple platforms and development workflows.

### Configuration File Relationships

The development configuration creates a structured environment where version control, build processes, and system integration are properly managed:

**Development Configuration Overview:**
```mermaid
graph TB
    subgraph "Development Environment"
        DEV["Developer Workspace"]
        
        subgraph "Version Control"
            GIT["Git Repository"]
            GITIGNORE[".gitignore<br/>Exclusion Rules"]
        end
        
        subgraph "Build System"
            QMAKE["qmake Build System"]
            QTCREATOR["Qt Creator IDE"]
            MAKEFILE["Generated Makefiles"]
        end
        
        subgraph "System Integration"
            DESKTOP["apkstudio.desktop<br/>Linux Integration"]
            APPIMAGE["AppImage Packaging"]
        end
        
        subgraph "Excluded Files"
            BUILDART["Build Artifacts<br/>*.o, *.so, *.dll"]
            QTGEN["Qt Generated<br/>moc_*, ui_*, qrc_*"]
            IDECONF["IDE Config<br/>*.pro.user, *.autosave"]
        end
    end
    
    DEV --> GIT
    DEV --> QMAKE
    DEV --> QTCREATOR
    
    GIT --> GITIGNORE
    GITIGNORE -.-> BUILDART
    GITIGNORE -.-> QTGEN
    GITIGNORE -.-> IDECONF
    
    QMAKE --> MAKEFILE
    MAKEFILE -.-> BUILDART
    
    DESKTOP --> APPIMAGE
    
    style BUILDART fill:#ffe0e0
    style QTGEN fill:#ffe0e0
    style IDECONF fill:#ffe0e0
```

Sources: [.gitignore:1-50](), [resources/apkstudio.desktop:1-9]()

### Platform-Specific Considerations

The configuration accounts for cross-platform development requirements:

- **Linux**: Desktop integration through `.desktop` file, AppImage packaging support
- **Windows**: DLL exclusion patterns, Visual Studio compatibility
- **macOS**: Dynamic library patterns, framework integration

The `gitignore` patterns specifically handle platform-specific build artifacts like `.dll` files for Windows, `.so` files for Linux, and `.dylib` files for macOS, ensuring that platform-specific builds don't interfere with version control.

Sources: [.gitignore:8-10](), [resources/apkstudio.desktop:2]()