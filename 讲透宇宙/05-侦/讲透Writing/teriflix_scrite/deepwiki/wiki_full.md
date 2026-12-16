# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/openssl/README
- 3rdparty/openssl/license.txt
- 3rdparty/openssl/openssl-1.1.1w-src.zip
- Info.plist
- LICENSE.txt
- main.cpp
- main.qml
- packaging/linux/Scrite.desktop
- packaging/linux/package.sh
- packaging/mac/package.sh
- packaging/windows/installer-x64.nsi.in
- packaging/windows/installer-x86.nsi.in
- packaging/windows/package-x64.bat
- packaging/windows/package-x86.bat
- qml/NotebookView.qml
- qml/ScreenplayEditor.qml
- qml/StructureView.qml
- scrite.pro
- scrite_ui.qrc
- src/core/application.cpp
- src/document/scene.cpp
- src/document/scene.h
- src/document/screenplay.cpp
- src/document/screenplay.h
- src/document/scritedocument.cpp
- src/document/scritedocument.h
- src/document/structure.cpp
- src/document/structure.h

</details>



## Purpose and Scope

Scrite is a multilingual screenplay writing application designed for professional screenwriters. This document provides a technical overview of the Scrite codebase architecture, covering its core systems, data models, and architectural patterns. The system is built using Qt/C++ for the backend and QML for the user interface, supporting cross-platform deployment on Windows, macOS, and Linux.

For specific information about individual subsystems, see [Application Architecture](#2) for core application services, [Document System](#4) for data models, [User Interface](#3) for QML components, and [Import/Export System](#6) for format handling.

## System Architecture Overview

Scrite follows a layered architecture with clear separation between the presentation layer (QML), business logic (C++), and data persistence. The application is structured around a central document model that supports dual representation of screenplay content: linear screenplay format and visual structure canvas.

```mermaid
graph TB
    subgraph "Presentation Layer"
        MAIN["main.qml<br/>Application Root"]
        SE["ScreenplayEditor.qml<br/>Linear Script View"]
        SV["StructureView.qml<br/>Visual Canvas"]
        NV["NotebookView.qml<br/>Notes Management"]
    end
    
    subgraph "Application Layer"
        APP["Application<br/>Core Services"]
        RUNTIME["Runtime<br/>Global State"]
        SCRITE["Scrite<br/>Singleton Access"]
    end
    
    subgraph "Document Model"
        DOC["ScriteDocument<br/>Document Manager"]
        STRUCT["Structure<br/>Visual Elements"]
        SCRIPT["Screenplay<br/>Linear Elements"]
        SCENES["Scene<br/>Content Units"]
    end
    
    subgraph "Core Services"
        FMT["ScreenplayFormat<br/>Text Formatting"]
        DFS["DocumentFileSystem<br/>File Storage"]
        USER["User<br/>Authentication"]
        TRANS["TransliterationEngine<br/>Multi-language"]
    end
    
    MAIN --> SE
    MAIN --> SV  
    MAIN --> NV
    SE --> DOC
    SV --> DOC
    NV --> DOC
    APP --> DOC
    RUNTIME --> DOC
    DOC --> STRUCT
    DOC --> SCRIPT
    STRUCT --> SCENES
    SCRIPT --> SCENES
    DOC --> FMT
    DOC --> DFS
    APP --> USER
    FMT --> TRANS
```

Sources: [main.cpp:27-65](), [main.qml:1-119](), [src/core/application.cpp:117-256](), [src/document/scritedocument.cpp:1-50]()

## Core Application Bootstrap

The application initialization follows a specific sequence managed by the `Application` class and coordinated through the main QML file. The bootstrap process establishes core services, initializes singletons, and sets up the user interface.

```mermaid
graph LR
    START["main()"] --> PREP["Application::prepare()"]
    PREP --> INIT["Application constructor"]
    INIT --> SINGLETONS["Initialize Singletons"]
    SINGLETONS --> QML_ROOT["Load main.qml"]
    QML_ROOT --> RUNTIME_INIT["Runtime.init()"]
    RUNTIME_INIT --> UI_READY["UI Ready"]
    
    subgraph "Singletons"
        USER_INST["User::instance()"]
        TRANS_INST["TransliterationEngine::instance()"]
        DOC_INST["ScriteDocument::instance()"]
        SHORTCUTS["ShortcutsModel::instance()"]
    end
    
    SINGLETONS --> USER_INST
    SINGLETONS --> TRANS_INST
    SINGLETONS --> DOC_INST
    SINGLETONS --> SHORTCUTS
```

The `Application` class extends Qt's application framework to provide cross-platform services including font management, system integration, and platform-specific adaptations.

Sources: [main.cpp:44-65](), [main.qml:48-116](), [src/core/application.cpp:277-376]()

## Document Model Architecture

The document system implements a dual-representation model where screenplay content exists both as a linear sequence (`Screenplay`) and as a visual structure (`Structure`). Both representations share the same underlying `Scene` objects, ensuring data consistency.

```mermaid
graph TB
    subgraph "ScriteDocument"
        DOC_CORE["ScriteDocument<br/>Central Manager"]
        DFS["DocumentFileSystem<br/>Zip-based Storage"]
        FORMATS["ScreenplayFormat<br/>Display & Print"]
    end
    
    subgraph "Dual Representation"
        STRUCTURE["Structure<br/>Visual Canvas Model"]
        SCREENPLAY["Screenplay<br/>Linear Script Model"]
    end
    
    subgraph "Shared Content"
        SCENE["Scene<br/>Dialogue & Action"]
        HEADING["SceneHeading<br/>Location & Time"]
        ELEMENTS["SceneElement<br/>Formatted Text"]
        NOTES["Notes<br/>Annotations"]
    end
    
    subgraph "Structure Specific"
        STRUCT_ELEM["StructureElement<br/>Canvas Positioning"]
        STACKS["StructureElementStack<br/>Layered Elements"]
        ANNOTATIONS["Annotation<br/>Visual Notes"]
    end
    
    subgraph "Screenplay Specific"
        SCREEN_ELEM["ScreenplayElement<br/>Sequential Order"]
        BREAKS["Break Elements<br/>Acts & Episodes"]
    end
    
    DOC_CORE --> STRUCTURE
    DOC_CORE --> SCREENPLAY
    DOC_CORE --> DFS
    DOC_CORE --> FORMATS
    
    STRUCTURE --> STRUCT_ELEM
    STRUCTURE --> STACKS
    STRUCTURE --> ANNOTATIONS
    SCREENPLAY --> SCREEN_ELEM
    SCREENPLAY --> BREAKS
    
    STRUCT_ELEM --> SCENE
    SCREEN_ELEM --> SCENE
    SCENE --> HEADING
    SCENE --> ELEMENTS
    SCENE --> NOTES
```

The `Scene` class serves as the atomic unit of content, containing formatted text elements that represent dialogue, action, and other screenplay components. Each scene can be referenced by both structure and screenplay elements simultaneously.

Sources: [src/document/scritedocument.cpp:1-100](), [src/document/structure.cpp:48-99](), [src/document/screenplay.cpp:29-65](), [src/document/scene.cpp:196-233]()

## User Interface Component Hierarchy

The QML-based user interface is organized around three primary views that provide different perspectives on the same document data. The `ScriteMainWindow` coordinates between these views and manages global UI state through the `Runtime` singleton.

```mermaid
graph TB
    subgraph "Main Application"
        ROOT["main.qml<br/>Application Root"]
        MAIN_WIN["ScriteMainWindow<br/>Primary Window"]
        RUNTIME["Runtime<br/>Global State Manager"]
    end
    
    subgraph "Primary Views"
        SE["ScreenplayEditor<br/>Linear Script Editing"]
        SV["StructureView<br/>Visual Canvas"]
        NV["NotebookView<br/>Notes & Research"]
    end
    
    subgraph "Data Adapters"
        SA["ScreenplayAdapter<br/>UI Data Binding"]
        STD["ScreenplayTextDocument<br/>Formatted Display"]
        NM["NotebookModel<br/>Hierarchical Tree"]
    end
    
    subgraph "Specialized Components"
        TOOLBAR["Toolbar Components"]
        DIALOGS["Dialog System"]
        FLOATING["FloatingDockPanels"]
    end
    
    ROOT --> MAIN_WIN
    MAIN_WIN --> RUNTIME
    MAIN_WIN --> SE
    MAIN_WIN --> SV
    MAIN_WIN --> NV
    
    SE --> SA
    SE --> STD
    NV --> NM
    
    MAIN_WIN --> TOOLBAR
    MAIN_WIN --> DIALOGS
    MAIN_WIN --> FLOATING
    
    SA --> DOC_DATA["Document Data"]
    STD --> DOC_DATA
    NM --> DOC_DATA
```

Each primary view operates independently but shares data through the central document model. The `Runtime` singleton provides coordinated state management and inter-view communication.

Sources: [main.qml:42-45](), [qml/ScreenplayEditor.qml:34-84](), [qml/StructureView.qml:30-35](), [qml/NotebookView.qml:34-44]()

## Core Data Flow and State Management

State management in Scrite follows a centralized pattern where the `ScriteDocument` serves as the single source of truth, with various adapter classes providing view-specific interfaces to the data.

```mermaid
graph LR
    subgraph "User Actions"
        EDIT["Text Editing"]
        CANVAS["Canvas Manipulation"] 
        NOTES["Note Taking"]
    end
    
    subgraph "View Adapters"
        SA["ScreenplayAdapter"]
        CANVAS_MODEL["Structure Model"]
        NOTEBOOK_MODEL["NotebookModel"]
    end
    
    subgraph "Document Core"
        SCRITE_DOC["ScriteDocument"]
        UNDO_STACK["UndoStack"]
    end
    
    subgraph "Persistence"
        FILE_SYSTEM["DocumentFileSystem"]
        AUTO_SAVE["Auto-save Timer"]
    end
    
    EDIT --> SA
    CANVAS --> CANVAS_MODEL
    NOTES --> NOTEBOOK_MODEL
    
    SA --> SCRITE_DOC
    CANVAS_MODEL --> SCRITE_DOC
    NOTEBOOK_MODEL --> SCRITE_DOC
    
    SCRITE_DOC --> UNDO_STACK
    SCRITE_DOC --> FILE_SYSTEM
    SCRITE_DOC --> AUTO_SAVE
    
    FILE_SYSTEM --> DISK["Scrite Files"]
    AUTO_SAVE --> BACKUP["Backup Files"]
```

The system implements comprehensive undo/redo functionality through Qt's undo framework, with specialized undo commands for different types of operations. All modifications flow through the central document, ensuring consistency across views.

Sources: [src/document/scritedocument.cpp:500-600](), [src/document/undoredo.cpp](), [qml/ScreenplayEditor.qml:79-98]()

## Key Subsystems Integration

Scrite integrates several specialized subsystems that provide essential functionality for screenplay writing, including formatting, multilingual support, import/export capabilities, and user management.

```mermaid
graph TB
    subgraph "Text Processing"
        FMT["ScreenplayFormat<br/>Display Formatting"]
        PRINT_FMT["ScreenplayFormat<br/>Print Formatting"]
        STD["ScreenplayTextDocument<br/>Paginated Rendering"]
        TRANS["TransliterationEngine<br/>Language Support"]
    end
    
    subgraph "Import/Export"
        ABS_IMP["AbstractImporter"]
        ABS_EXP["AbstractExporter"] 
        FOUNTAIN["FountainImporter/<br/>FountainExporter"]
        FDX["FinalDraftImporter/<br/>FinalDraftExporter"]
        REPORTS["Report Generators"]
    end
    
    subgraph "Network Services"
        USER["User<br/>Authentication"]
        REST_API["RestApi<br/>HTTP Client"]
        FEATURES["AppFeature<br/>Subscription Control"]
    end
    
    subgraph "Core Document"
        DOC["ScriteDocument"]
    end
    
    DOC --> FMT
    DOC --> PRINT_FMT
    DOC --> STD
    FMT --> TRANS
    
    DOC --> ABS_IMP
    DOC --> ABS_EXP
    ABS_IMP --> FOUNTAIN
    ABS_IMP --> FDX
    ABS_EXP --> FOUNTAIN
    ABS_EXP --> FDX
    ABS_EXP --> REPORTS
    
    DOC --> USER
    USER --> REST_API
    USER --> FEATURES
```

These subsystems operate as services that can be accessed by UI components and other parts of the application. The formatting system handles multilingual text rendering, while the import/export system provides compatibility with industry-standard screenplay formats.

Sources: [src/document/formatting.h](), [src/document/transliteration.h](), [src/interfaces/abstractimporter.h](), [src/interfaces/abstractexporter.h](), [src/network/user.cpp:1-50]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Info.plist
- main.cpp
- packaging/linux/Scrite.desktop
- packaging/linux/package.sh
- packaging/mac/package.sh
- packaging/windows/installer-x64.nsi.in
- packaging/windows/installer-x86.nsi.in
- packaging/windows/package-x64.bat
- packaging/windows/package-x86.bat
- qml/dialogs/AboutDialog.qml
- qml/dialogs/qmldir
- scrite.pro
- src/core/application.cpp
- src/core/application.h

</details>



## Purpose and Scope

This document covers the core application framework, lifecycle management, and cross-platform support infrastructure of Scrite. It focuses on the `Application` class and the fundamental services that support the entire application ecosystem.

For information about UI components and QML architecture, see [User Interface](#3). For details about specific application services like settings and file operations, see [Core Application Services](#2.1) and [Runtime System](#2.2).

## Core Application Framework

The Scrite application is built on Qt's `QApplication` framework with a custom `Application` class that serves as the central coordinator for all application-level services and cross-platform functionality.

### Application Class Architecture

```mermaid
graph TB
    QApp["QApplication<br/>(Qt Framework)"] --> App["Application<br/>(Core Framework)"]
    
    App --> Settings["QSettings<br/>(Configuration Storage)"]
    App --> UndoGroup["QUndoGroup<br/>(Command Pattern)"]
    App --> Network["QNetworkConfigurationManager<br/>(Connectivity)"]
    App --> ErrorReport["ErrorReport<br/>(Error Handling)"]
    App --> AutoUpdate["AutoUpdate<br/>(Version Management)"]
    
    App --> Platform["Platform Services"]
    Platform --> Windows["Windows Desktop<br/>(Win32 APIs)"]
    Platform --> MacOS["macOS<br/>(Cocoa Integration)"]
    Platform --> Linux["Linux Desktop<br/>(X11/Wayland)"]
    
    App --> Services["Application Services"]
    Services --> Fonts["Font Management"]
    Services --> Colors["Color System"]
    Services --> Files["File Operations"]
    Services --> Utils["Utility Functions"]
```

The `Application` class extends Qt's `QApplication` with Scrite-specific functionality including platform detection, settings management, and global services coordination.

**Sources:** [src/core/application.h:44-411](), [src/core/application.cpp:117-256]()

### Application Lifecycle

```mermaid
sequenceDiagram
    participant Main as "main.cpp"
    participant Prep as "Application::prepare()"
    participant App as "Application()"
    participant Singletons as "Core Singletons"
    participant Window as "AppWindow"
    participant QML as "main.qml"
    
    Main->>Prep: Static initialization
    Prep->>Prep: Set application metadata
    Prep->>Prep: Configure platform settings
    Prep-->>Main: Return version number
    
    Main->>App: Create instance
    App->>App: Initialize fonts, settings
    App->>App: Configure OpenGL/rendering
    App->>App: Setup network monitoring
    
    Main->>Singletons: Initialize core services
    Singletons->>Singletons: User, TransliterationEngine, etc.
    
    Main->>Window: Create AppWindow
    Main->>QML: Load main.qml
    QML->>App: Application services available
```

**Sources:** [main.cpp:27-65](), [src/core/application.cpp:277-376](), [src/core/application.cpp:117-256]()

## Cross-Platform Support

Scrite provides comprehensive cross-platform support across Windows, macOS, and Linux through platform-specific implementations and build configurations.

### Platform Detection and Services

```mermaid
graph LR
    App["Application"] --> PlatformEnum["Platform Enumeration"]
    
    PlatformEnum --> Win["WindowsDesktop"]
    PlatformEnum --> Mac["MacOS"] 
    PlatformEnum --> Lin["LinuxDesktop"]
    
    Win --> WinServices["Windows Services"]
    WinServices --> WinDPI["DPI Scaling"]
    WinServices --> WinOpenGL["Desktop OpenGL"]
    WinServices --> WinExplorer["File Explorer Integration"]
    
    Mac --> MacServices["macOS Services"]
    MacServices --> MacCocoa["Cocoa Integration"]
    MacServices --> MacFinder["Finder Integration"]
    MacServices --> MacVersion["Version Detection"]
    
    Lin --> LinServices["Linux Services"]
    LinServices --> LinGold["Gold Linker"]
    LinServices --> LinAppImage["AppImage Packaging"]
```

The application detects the runtime platform and configures platform-specific behaviors including file associations, native dialogs, and system integration features.

**Sources:** [src/core/application.h:98-136](), [src/core/application.cpp:464-531](), [scrite.pro:342-370]()

### Build Configuration Matrix

| Platform | Architecture | Qt Configuration | Packaging |
|----------|-------------|------------------|-----------|
| Windows | x86/x64 | Desktop OpenGL, High DPI | NSIS Installer |
| macOS | x64/ARM64 | Metal/OpenGL, Retina | DMG Bundle |
| Linux | x64 | OpenGL, Gold Linker | AppImage |

**Sources:** [packaging/windows/installer-x64.nsi.in:1-147](), [packaging/mac/package.sh:1-39](), [packaging/linux/package.sh:1-20]()

## Application Services Integration

### Core Services Architecture

```mermaid
graph TB
    App["Application Singleton"] --> FontSys["Font System"]
    App --> ColorSys["Color System"]
    App --> SettingsSys["Settings System"]
    App --> ErrorSys["Error Reporting"]
    App --> UpdateSys["Auto Update"]
    
    FontSys --> FontDB["QFontDatabase"]
    FontSys --> FontMetrics["Font Metrics"]
    FontSys --> Transliteration["TransliterationEngine"]
    
    ColorSys --> StandardColors["Standard Color Palette"]
    ColorSys --> ColorPicker["System Color Dialog"]
    ColorSys --> ColorUtils["Color Utilities"]
    
    SettingsSys --> QSettings["QSettings<br/>(INI Format)"]
    SettingsSys --> LocalStorage["LocalStorage<br/>(Encrypted)"]
    SettingsSys --> WindowGeometry["Window State"]
    
    ErrorSys --> ErrorReport["ErrorReport Object"]
    ErrorSys --> Notifications["Notification System"]
    
    UpdateSys --> AutoUpdate["AutoUpdate Service"]
    UpdateSys --> VersionCheck["Version Validation"]
```

The `Application` class coordinates multiple service subsystems that provide functionality throughout the application. Each service maintains its own lifecycle while being accessible through the global application instance.

**Sources:** [src/core/application.h:188-411](), [src/core/application.cpp:660-998]()

### Global Access Pattern

```mermaid
graph LR
    QML["QML Components"] --> AppInstance["Application::instance()"]
    CPP["C++ Classes"] --> AppInstance
    
    AppInstance --> Services["Application Services"]
    Services --> FontDB["fontDatabase()"]
    Services --> Settings["settings()"]
    Services --> UndoGroup["undoGroup()"]
    Services --> Platform["platform()"]
    Services --> Utils["Utility Methods"]
    
    AppInstance --> Singletons["Related Singletons"]
    Singletons --> TransEngine["transliterationEngine()"]
    Singletons --> TextInput["textInputManager()"]
    Singletons --> AutoUpd["autoUpdate()"]
```

The application follows a singleton pattern with the `Application::instance()` method providing global access to application services. This enables both QML and C++ components to access platform services, settings, and utilities consistently.

**Sources:** [src/core/application.h:112-115](), [src/core/application.cpp:112-115](), [src/core/application.h:231-238]()

## Initialization and Bootstrap Process

### Startup Sequence

The application initialization follows a carefully orchestrated sequence to ensure proper dependency resolution and service availability:

1. **Static Preparation** - `Application::prepare()` configures Qt application metadata and platform-specific attributes
2. **Application Construction** - Font loading, settings initialization, and graphics configuration  
3. **Service Initialization** - Core singletons like `User`, `TransliterationEngine`, and document systems
4. **UI Bootstrap** - `AppWindow` creation and QML engine startup

```mermaid
graph TD
    Start([Application Start]) --> CrashPad["Crashpad Initialization"]
    CrashPad --> Prepare["Application::prepare()"]
    Prepare --> MetaData["Set App Metadata"]
    Prepare --> PlatformAttr["Configure Platform Attributes"]
    
    PlatformAttr --> AppConstruct["Application Constructor"]
    AppConstruct --> LoadFonts["Load Embedded Fonts"]
    AppConstruct --> InitSettings["Initialize QSettings"]
    AppConstruct --> ConfigGraphics["Configure OpenGL/Rendering"]
    
    ConfigGraphics --> CoreServices["Initialize Core Services"]
    CoreServices --> UserSvc["User::instance()"]
    CoreServices --> TransEngine["TransliterationEngine::instance()"]
    CoreServices --> NotifMgr["NotificationManager::instance()"]
    CoreServices --> DocSys["ScriteDocument::instance()"]
    
    DocSys --> UIInit["UI Initialization"]
    UIInit --> AppWindow["Create AppWindow"]
    UIInit --> LoadQML["Load main.qml"]
    LoadQML --> AppReady([Application Ready])
```

**Sources:** [main.cpp:27-65](), [src/core/application.cpp:277-376](), [src/core/application.cpp:117-256]()

---

# Page: Core Application Services

# Core Application Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Info.plist
- main.cpp
- packaging/linux/Scrite.desktop
- packaging/linux/package.sh
- packaging/mac/package.sh
- packaging/windows/installer-x64.nsi.in
- packaging/windows/installer-x86.nsi.in
- packaging/windows/package-x64.bat
- packaging/windows/package-x86.bat
- qml/dialogs/AboutDialog.qml
- qml/dialogs/qmldir
- scrite.pro
- src/core/application.cpp
- src/core/application.h

</details>



The Core Application Services layer provides the foundational infrastructure for the Scrite application, including platform abstraction, resource management, and cross-cutting concerns that support all other application components. This layer is primarily implemented through the `Application` class and related service singletons.

For information about the global state management and settings persistence, see [Runtime System](#2.2). For details about the document system integration, see [Document System](#4).

## Application Class Architecture

The `Application` class serves as the central application service coordinator, inheriting from `QApplication` and providing platform-specific services, resource management, and utility functions to the entire application.

```mermaid
graph TB
    subgraph "Application Class Services"
        APP["Application"] --> PLATFORM["Platform Services"]
        APP --> FONT["Font Management"]
        APP --> SETTINGS["Settings Management"]
        APP --> UNDO["Undo/Redo System"]
        APP --> UTILS["Utility Functions"]
        APP --> NET["Network Monitoring"]
        APP --> COLORS["Color Services"]
    end
    
    subgraph "Platform Services"
        PLATFORM --> DETECT["Platform Detection"]
        PLATFORM --> FILE["File Operations"]
        PLATFORM --> CURSOR["Cursor Management"]
        PLATFORM --> WINDOW["Window Management"]
    end
    
    subgraph "Font Management"
        FONT --> FONTDB["QFontDatabase"]
        FONT --> SYSFONTS["System Font Info"]
        FONT --> LANG["Language-Specific Fonts"]
        FONT --> CUSTOM["Custom Font Loading"]
    end
    
    subgraph "Settings Management"
        SETTINGS --> QSETTINGS["QSettings"]
        SETTINGS --> INSTALL["Installation Tracking"]
        SETTINGS --> CONFIG["Configuration Persistence"]
    end
```

**Sources:** [src/core/application.h:44-411](), [src/core/application.cpp:117-256]()

## Platform Abstraction Layer

The Application class provides comprehensive platform detection and platform-specific service implementations across Windows, macOS, and Linux environments.

```mermaid
graph LR
    subgraph "Platform Detection"
        APP["Application"] --> DETECT{{"Platform Detection"}}
        DETECT --> WIN["WindowsDesktop"]
        DETECT --> MAC["MacOS"] 
        DETECT --> LINUX["LinuxDesktop"]
    end
    
    subgraph "Platform-Specific Services"
        WIN --> WINFILE["Windows File Reveal"]
        WIN --> WINREG["Registry Operations"]
        WIN --> WINDPI["DPI Configuration"]
        
        MAC --> MACFILE["Finder Integration"]
        MAC --> MACSCRIPT["AppleScript Execution"]
        MAC --> MACGFX["Metal Graphics"]
        
        LINUX --> LINUXFILE["File Manager Launch"]
        LINUX --> LINUXGL["OpenGL Configuration"]
    end
    
    subgraph "Implementation Methods"
        DETECT --> PLATFORM_IMPL["platform()"]
        DETECT --> VERSION_IMPL["platformVersion()"]
        DETECT --> TYPE_IMPL["platformType()"]
        DETECT --> STRING_IMPL["platformAsString()"]
    end
```

**Sources:** [src/core/application.h:98-143](), [src/core/application.cpp:464-531]()

## Font Management System

The Application class manages system fonts, custom font loading, and provides language-specific font discovery services essential for Scrite's multilingual capabilities.

| Service | Method | Description |
|---------|--------|-------------|
| Font Database | `fontDatabase()` | Global QFontDatabase instance |
| System Font Info | `systemFontInfo()` | JSON object with all system fonts |
| Language Fonts | `fontFamiliesFor(int language)` | Fonts supporting specific writing systems |
| Custom Fonts | Constructor font loading | Rubik font family registration |
| Font Sizing | `idealFontPointSize` / `customFontPointSize` | Adaptive font sizing |

The font system initializes during application startup by loading the Rubik font family from embedded resources and computing ideal font sizes based on system DPI.

```mermaid
graph TD
    subgraph "Font Initialization"
        INIT["Application Constructor"] --> RUBIK["Load Rubik Font Family"]
        RUBIK --> REGULAR["Rubik-Regular.ttf"]
        RUBIK --> BOLD["Rubik-Bold.ttf"] 
        RUBIK --> ITALIC["Rubik-Italic.ttf"]
        RUBIK --> BOLDITALIC["Rubik-BoldItalic.ttf"]
    end
    
    subgraph "Font Services"
        FONTDB["QFontDatabase"] --> SYSINFO["systemFontInfo()"]
        FONTDB --> LANGFONTS["fontFamiliesFor()"]
        SYSINFO --> FAMILIES["Font Families List"]
        SYSINFO --> SIZES["Standard Sizes Array"]
        LANGFONTS --> WRITING["Writing System Filter"]
        WRITING --> FILTERED["Filtered Font List"]
    end
    
    subgraph "Font Sizing"
        COMPUTE["computeIdealFontPointSize()"] --> IDEAL["m_idealFontPointSize"]
        CUSTOM["customFontPointSize"] --> OVERRIDE["Font Size Override"]
        IDEAL --> FINAL["Final Font Size"]
        OVERRIDE --> FINAL
    end
```

**Sources:** [src/core/application.cpp:120-124](), [src/core/application.cpp:660-713](), [src/core/application.h:209-217]()

## Settings and Configuration Management

The Application class manages persistent application settings through Qt's QSettings framework, with automatic installation tracking and version-based configuration migration.

```mermaid
graph TB
    subgraph "Settings Architecture"
        APP["Application"] --> SETTINGS["QSettings m_settings"]
        SETTINGS --> INIFILE["settings.ini"]
        INIFILE --> APPDATA["AppDataLocation"]
    end
    
    subgraph "Configuration Areas"
        SETTINGS --> INSTALL["Installation Tracking"]
        SETTINGS --> VERSION["Version Management"]
        SETTINGS --> FEATURES["Feature Settings"]
        SETTINGS --> UI["UI Preferences"]
    end
    
    subgraph "Installation Tracking"
        INSTALL --> CLIENTID["installationId()"]
        INSTALL --> TIMESTAMP["installationTimestamp()"]
        INSTALL --> COUNTER["launchCounter()"]
        INSTALL --> FILETYPE["File Type Registration"]
    end
    
    subgraph "Version Migration"
        VERSION --> DETECT["Version Detection"]
        DETECT --> MIGRATE["Configuration Migration"]
        MIGRATE --> UPDATE["Setting Updates"]
    end
```

The settings system automatically handles:
- Unique installation ID generation using `QUuid::createUuid()`
- Launch counter incrementing for usage analytics
- Version-based setting migration for compatibility
- File type registration status tracking

**Sources:** [src/core/application.cpp:136-190](), [src/core/application.h:55-64](), [src/core/application.cpp:406-429]()

## Utility Functions and Services

The Application class provides extensive utility functions spanning color management, geometry calculations, file operations, and system integration.

### Color Management Services

| Function | Purpose | Usage |
|----------|---------|-------|
| `pickColor()` | Native color picker dialog | User interface color selection |
| `tintedColor()` | Color tinting with factor | UI theme color variations |
| `tintColors()` | Blend two colors | Color composition effects |
| `translucent()` | Apply alpha transparency | Semi-transparent UI elements |
| `standardColors()` | Application color palette | Consistent color scheme |

### File and System Operations

The Application class integrates deeply with the operating system for file management and system services:

```mermaid
graph LR
    subgraph "File Operations"
        APP["Application"] --> REVEAL["revealFileOnDesktop()"]
        APP --> INFO["fileInfo()"]
        APP --> COPY["copyFile()"]
        APP --> READ["fileContents()"]
    end
    
    subgraph "System Integration"
        APP --> CLIP["copyToClipboard()"]
        APP --> CURSOR["Cursor Management"]
        APP --> MOUSE["Mouse Position"]
        APP --> SCREEN["Screen Information"]
    end
    
    subgraph "Platform-Specific File Reveal"
        REVEAL --> WINEXPLORER["Windows Explorer"]
        REVEAL --> MACFINDER["macOS Finder"]
        REVEAL --> LINUXFM["Linux File Manager"]
    end
```

**Sources:** [src/core/application.cpp:765-847](), [src/core/application.h:213-230](), [src/core/application.h:283-312]()

## Network and System Monitoring

The Application class monitors system state including network connectivity and provides hooks for application lifecycle management.

```mermaid
graph TD
    subgraph "Network Monitoring"
        NET["QNetworkConfigurationManager"] --> CONFIG["Network Configuration"]
        CONFIG --> STATUS["Online Status"]
        STATUS --> SIGNAL["internetAvailableChanged()"]
    end
    
    subgraph "Application State"
        APPSTATE["Application State"] --> ACTIVE["Active"]
        APPSTATE --> INACTIVE["Inactive"] 
        APPSTATE --> SUSPENDED["Suspended"]
        APPSTATE --> HIDDEN["Hidden"]
    end
    
    subgraph "System Services"
        SYS["System Services"] --> HOSTNAME["hostName()"]
        SYS --> DEVICEID["deviceId()"]
        SYS --> PLATFORM["Platform Detection"]
        SYS --> VERSION["Platform Version"]
    end
```

The network monitoring enables the application to respond to connectivity changes and adjust behavior for online/offline scenarios, particularly important for cloud-based features and user authentication.

**Sources:** [src/core/application.cpp:192-195](), [src/core/application.h:154-156](), [src/core/application.cpp:566-569]()

## Integration with Core Services

The Application class serves as the foundation for other core services and manages their lifecycle through singleton access patterns.

```mermaid
graph TD
    subgraph "Service Integration"
        APP["Application"] --> UNDO["QUndoGroup"]
        APP --> TRANS["TransliterationEngine"]
        APP --> TEXT["SystemTextInputManager"] 
        APP --> AUTO["AutoUpdate"]
        APP --> FORMS["Forms"]
    end
    
    subgraph "Lifecycle Management"
        MAIN["main()"] --> PREPARE["Application::prepare()"]
        PREPARE --> CONSTRUCT["Application Constructor"]
        CONSTRUCT --> SERVICES["Initialize Services"]
        SERVICES --> WINDOW["AppWindow Creation"]
    end
    
    subgraph "Error Reporting"
        APP --> ERROR["ErrorReport m_errorReport"]
        ERROR --> LOGGING["Application Logging"]
        ERROR --> NOTIFICATIONS["User Notifications"]
    end
```

The Application class coordinates with the main application initialization sequence, where `Application::prepare()` handles early setup before the QApplication constructor, and the constructor initializes all core services.

**Sources:** [src/core/application.cpp:277-375](), [main.cpp:44-56](), [src/core/application.h:401-410]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/ScriteMainWindow.qml
- qml/controls/VclDialog.qml
- qml/dialogs/homescreen/EditRecentFilesDialog.qml
- qml/dialogs/homescreen/HomeScreenImpl.qml
- qml/dialogs/homescreen/qmldir
- qml/dialogs/settingsdialog/ApplicationOptionsPage.qml
- qml/globals/Runtime.qml
- qml/tasks/SaveFileTask.qml
- src/core/appwindow.cpp
- src/document/scritefilelistmodel.cpp
- src/document/scritefilelistmodel.h

</details>



## Purpose and Scope

The Runtime System provides centralized global state management, settings persistence, and cross-component communication for the Scrite application. It serves as a singleton that coordinates application-wide configurations, manages recent file operations, and maintains shared UI state across all components.

For information about the core application lifecycle and services, see [Core Application Services](#2.1). For details about the document model that Runtime manages, see [Document Model](#4.1).

## Architecture Overview

The Runtime system is implemented as a QML singleton that acts as the central hub for global application state. It coordinates between persistent settings storage, UI components, and the document system.

```mermaid
graph TB
    Runtime["Runtime.qml<br/>Singleton"] --> Settings["Qt Settings<br/>Categories"]
    Runtime --> GlobalObjects["Global Objects<br/>(UndoStack, ScreenplayAdapter)"]
    Runtime --> RecentFiles["ScriteFileListModel<br/>Recent Files"]
    Runtime --> Announcements["Announcement System<br/>Cross-component Communication"]
    
    Settings --> UserSettings["User Preferences<br/>(UI, Workspace)"]
    Settings --> FileSettings["File Operations<br/>(Save, Export)"]
    Settings --> EditorSettings["Editor Configuration<br/>(Screenplay, Structure)"]
    
    GlobalObjects --> Document["ScriteDocument<br/>Interface"]
    RecentFiles --> FileSystem["File System<br/>Monitoring"]
    
    UIComponents["UI Components"] --> Runtime
    Tasks["Task System"] --> Runtime
    Dialogs["Dialog System"] --> Runtime
```

**Sources:** [qml/globals/Runtime.qml:1-686](), [qml/ScriteMainWindow.qml:46-53]()

## Settings Management

The Runtime system organizes persistent settings into logical categories using Qt's `Settings` component. Each category maintains its own configuration namespace and automatically persists changes to disk.

### Settings Architecture

```mermaid
graph LR
    SettingsFile["Application Settings File<br/>QSettings"] --> Categories["Settings Categories"]
    
    Categories --> AppSettings["applicationSettings<br/>Graphics, Theme, Animations"]
    Categories --> WorkspaceSettings["workspaceSettings<br/>Layout, Window State"]  
    Categories --> EditorSettings["screenplayEditorSettings<br/>Editor Behavior, Display"]
    Categories --> CanvasSettings["structureCanvasSettings<br/>Grid, Colors, Preview"]
    Categories --> NotebookSettings["notebookSettings<br/>Tabs, Graph Layout"]
    Categories --> TitleSettings["titlePageSettings<br/>Author, Contact Info"]
    Categories --> ExportSettings["pdfExportSettings<br/>Export Configuration"]
    Categories --> DialogSettings["Dialog-specific Settings<br/>User Preferences"]
```

**Sources:** [qml/globals/Runtime.qml:48-286]()

### Key Settings Categories

| Category | Purpose | Key Properties |
|----------|---------|----------------|
| `applicationSettings` | Core app behavior | `enableAnimations`, `useSoftwareRenderer`, `theme` |
| `workspaceSettings` | Window and layout | `workspaceHeight`, `showNotebookInStructure`, `lastOpenFolderUrl` |
| `screenplayEditorSettings` | Editor configuration | `displayRuler`, `enableSpellCheck`, `autoAdjustEditorWidth` |
| `structureCanvasSettings` | Visual canvas | `showGrid`, `gridColor`, `canvasColor`, `showPreview` |
| `notebookSettings` | Notes system | `activeTab`, `graphLayoutMaxTime`, `richTextNotesEnabled` |

**Sources:** [qml/globals/Runtime.qml:288-310](), [qml/globals/Runtime.qml:89-141](), [qml/globals/Runtime.qml:61-80]()

## Global State Objects

Runtime maintains several global objects that provide shared functionality across the application:

```mermaid
graph TB
    Runtime["Runtime Singleton"] --> UndoStack["undoStack<br/>UndoStack"]
    Runtime --> ScreenplayAdapter["screenplayAdapter<br/>ScreenplayAdapter"] 
    Runtime --> TextDocument["screenplayTextDocument<br/>ScreenplayTextDocument"]
    Runtime --> RecentFiles["recentFiles<br/>ScriteFileListModel"]
    Runtime --> FileManager["fileNamager<br/>FileManager"]
    
    UndoStack --> EditorStates["Editor Active States<br/>(screenplay, structure, notebook)"]
    ScreenplayAdapter --> DocumentSource["Document Screenplay<br/>Source Binding"]
    TextDocument --> PaginatedView["Paginated Text<br/>Rendering"]
    RecentFiles --> FileTracking["File System<br/>Monitoring"]
```

**Sources:** [qml/globals/Runtime.qml:314-326](), [qml/globals/Runtime.qml:564-588](), [qml/globals/Runtime.qml:598-619](), [qml/globals/Runtime.qml:515-562]()

### UndoStack Management

The global `UndoStack` tracks active states across different editors and coordinates undo/redo operations:

```mermaid
stateDiagram-v2
    [*] --> Inactive: active = false
    Inactive --> Active: Editor becomes active
    Active --> Inactive: All editors inactive
    
    state Active {
        [*] --> ScreenplayActive
        [*] --> StructureActive  
        [*] --> NotebookActive
        [*] --> SceneActive
        
        ScreenplayActive --> StructureActive: Tab switch
        StructureActive --> NotebookActive: Tab switch
        NotebookActive --> SceneActive: Edit mode
    }
```

**Sources:** [qml/globals/Runtime.qml:315-326]()

## File Operations and Recent Files

The Runtime system manages file operations through the `ScriteFileListModel`, which provides recent file tracking with automatic persistence and file system monitoring.

### Recent Files Management

```mermaid
graph TB
    RecentFiles["ScriteFileListModel"] --> FileWatcher["QFileSystemWatcher<br/>File Monitoring"]
    RecentFiles --> SettingsPersistence["Settings Persistence<br/>RecentFiles/files"]
    RecentFiles --> FileInfoCache["ScriteFileInfo Cache<br/>Metadata Loading"]
    
    FileWatcher --> FileChanges["File Change Detection"]
    FileChanges --> ModelUpdates["Model Updates<br/>(add/remove/update)"]
    
    FileInfoCache --> AsyncLoading["Async File Info<br/>QtConcurrent::run"]
    AsyncLoading --> UIUpdates["UI Model Updates"]
    
    DocumentEvents["Document Load/Save"] --> RecentFiles
    
    UIComponents["Home Screen<br/>File Dialogs"] --> RecentFiles
```

**Sources:** [qml/globals/Runtime.qml:515-562](), [src/document/scritefilelistmodel.cpp:29-38](), [src/document/scritefilelistmodel.cpp:150-158]()

### File System Integration

The recent files system integrates with the application's file operations:

| Operation | Trigger | Result |
|-----------|---------|--------|
| Document Load | `Scrite.document.justLoaded` | File added to recent list |
| Document Save | `Scrite.document.justSaved` | File moved to top of list |
| File Change | `QFileSystemWatcher.fileChanged` | File info refreshed |
| File Missing | File system check | Missing file notification |

**Sources:** [qml/globals/Runtime.qml:523-546](), [src/document/scritefilelistmodel.cpp:160-203]()

## Announcement System

Runtime implements a centralized announcement system for cross-component communication using unique string identifiers:

```mermaid
graph LR
    Components["UI Components"] --> Announcements["Announcement System"]
    Announcements --> AnnouncementIDs["announcementIds<br/>String Constants"]
    Announcements --> AnnouncementData["announcementData<br/>Payload Objects"]
    
    AnnouncementIDs --> LoginRequest["loginRequest"]
    AnnouncementIDs --> FocusRequest["focusRequest"] 
    AnnouncementIDs --> ShowHelp["showHelpTip"]
    AnnouncementIDs --> CloseDialog["closeDialogBoxRequest"]
    
    Listeners["Component Listeners"] --> Announcements
    Senders["Event Senders"] --> Announcements
```

**Sources:** [qml/globals/Runtime.qml:626-651]()

### Announcement Categories

The system defines specific announcement types for different communication patterns:

```mermaid
graph TB
    Announcements["Runtime Announcements"] --> UIEvents["UI Events"]
    Announcements --> DocumentEvents["Document Events"]
    Announcements --> HelpEvents["Help Events"]
    
    UIEvents --> focusRequest["focusRequest<br/>Focus Management"]
    UIEvents --> closeDialogBoxRequest["closeDialogBoxRequest<br/>Dialog Dismissal"]
    UIEvents --> reloadMainUiRequest["reloadMainUiRequest<br/>UI Refresh"]
    
    DocumentEvents --> characterNotesRequest["characterNotesRequest<br/>Notes Navigation"]
    DocumentEvents --> sceneNotesRequest["sceneNotesRequest<br/>Scene Navigation"]
    
    HelpEvents --> showHelpTip["showHelpTip<br/>Contextual Help"]
```

**Sources:** [qml/globals/Runtime.qml:627-641]()

## Color and Theme Management

Runtime provides a comprehensive color palette system that supports dynamic theming:

```mermaid
graph TB
    Colors["Runtime.colors"] --> Primary["primary<br/>Material.Grey"]
    Colors --> Accent["accent<br/>User Configurable"]
    Colors --> Document["forDocument<br/>Fixed Palette"]
    Colors --> Scene["forScene<br/>Standard Colors"]
    
    Primary --> Shades["Material Shades<br/>(c50, c100...c900)"]
    Accent --> UserColors["User Setting<br/>applicationSettings.accentColor"]
    
    Shades --> Background["background<br/>Color Values"]
    Shades --> Text["text<br/>Computed Contrast"]
    
    Components["UI Components"] --> Colors
    Theming["Material Theme"] --> Colors
```

**Sources:** [qml/globals/Runtime.qml:437-453]()

## Integration Points

The Runtime system integrates with multiple application subsystems:

### Main Window Integration

```mermaid
sequenceDiagram
    participant MW as ScriteMainWindow
    participant RT as Runtime
    participant Settings as Settings
    participant UI as UI Components
    
    MW->>RT: Initialize global state
    RT->>Settings: Load persistent settings
    Settings-->>RT: Configuration data
    RT->>UI: Provide global properties
    UI->>RT: Update settings
    RT->>Settings: Persist changes
```

**Sources:** [qml/ScriteMainWindow.qml:46-53](), [qml/globals/Runtime.qml:29-36]()

### Task System Integration

The Runtime system coordinates with the task system for file operations:

| Task Type | Runtime Role | Implementation |
|-----------|--------------|----------------|
| Save Operations | Provide settings and callbacks | [qml/tasks/SaveFileTask.qml:187-188]() |
| File Opening | Manage recent files list | [qml/globals/Runtime.qml:536-540]() |
| Settings Persistence | Automatic background saving | [qml/globals/Runtime.qml:548-550]() |

**Sources:** [qml/tasks/SaveFileTask.qml:187-188](), [qml/globals/Runtime.qml:522-546]()

## Initialization and Lifecycle

The Runtime singleton follows a specific initialization pattern:

```mermaid
graph TB
    AppStart["Application Start"] --> RuntimeInit["Runtime.qml Loading"]
    RuntimeInit --> SettingsLoad["Settings Categories<br/>Initialization"]
    SettingsLoad --> GlobalObjects["Global Objects<br/>Creation"]
    GlobalObjects --> ComponentBinding["Component Property<br/>Binding"]
    ComponentBinding --> EventConnect["Event Connection<br/>Setup"]
    EventConnect --> Ready["Runtime Ready"]
    
    Ready --> UserActions["User Actions"]
    UserActions --> SettingsUpdate["Settings Updates"]
    SettingsUpdate --> AutoPersist["Automatic<br/>Persistence"]
```

**Sources:** [qml/globals/Runtime.qml:29-36](), [qml/globals/Runtime.qml:303-308](), [qml/globals/Runtime.qml:669-685]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.qml
- qml/NotebookView.qml
- qml/ScreenplayEditor.qml
- qml/ScriteMainWindow.qml
- qml/StructureView.qml
- qml/controls/VclDialog.qml
- qml/dialogs/homescreen/EditRecentFilesDialog.qml
- qml/dialogs/homescreen/HomeScreenImpl.qml
- qml/dialogs/homescreen/qmldir
- qml/dialogs/settingsdialog/ApplicationOptionsPage.qml
- qml/globals/Runtime.qml
- qml/tasks/SaveFileTask.qml
- scrite_ui.qrc
- src/core/appwindow.cpp
- src/document/scritefilelistmodel.cpp
- src/document/scritefilelistmodel.h

</details>



This document covers Scrite's QML-based user interface architecture, including the main UI components, dialog system, state management, and file operations. The UI layer serves as the presentation tier that users interact with directly, built entirely in QML with Qt Quick Controls.

For information about the underlying document model that the UI manipulates, see [Document System](#4). For details about text processing and formatting that powers the UI display, see [Text Processing & Formatting](#5).

## UI Architecture Overview

Scrite's user interface follows a component-based QML architecture with a central main window containing tabbed views for different aspects of screenplay writing. The UI is bootstrapped through `main.qml` and managed by `ScriteMainWindow`, with global state handled by the `Runtime` singleton.

### Main UI Component Hierarchy

```mermaid
graph TD
    main["main.qml<br/>Application Bootstrap"]
    smw["ScriteMainWindow<br/>Main Window Container"]
    runtime["Runtime<br/>Global State Singleton"]
    
    subgraph "Primary Views"
        se["ScreenplayEditor<br/>Script Editing Interface"]
        sv["StructureView<br/>Visual Canvas"]
        nv["NotebookView<br/>Notes Management"]
        scrited["ScritedView<br/>Video Synchronization"]
    end
    
    subgraph "Dialog System"
        hs["HomeScreen<br/>File Operations"]
        settings["SettingsDialog<br/>Application Configuration"]
        export["ExportConfigurationDialog<br/>Export Setup"]
        userAccount["UserAccountDialog<br/>User Management"]
    end
    
    subgraph "UI Infrastructure"
        vcldialog["VclDialog<br/>Base Dialog Component"]
        tasks["SaveFileTask<br/>File Operation Tasks"]
        filemodel["ScriteFileListModel<br/>Recent Files Management"]
    end
    
    main --> smw
    main --> runtime
    smw --> se
    smw --> sv
    smw --> nv
    smw --> scrited
    runtime --> se
    runtime --> sv
    runtime --> nv
    vcldialog --> hs
    vcldialog --> settings
    vcldialog --> export
    vcldialog --> userAccount
    tasks --> filemodel
```

**Sources:** [main.qml:1-119](), [qml/ScriteMainWindow.qml:1-890](), [qml/globals/Runtime.qml:1-600]()

### UI Component Data Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        mainqml["main.qml"]
        scritemainwindow["ScriteMainWindow"]
        runtime["Runtime"]
        
        subgraph "View Components"
            screenplayeditor["ScreenplayEditor"]
            structureview["StructureView"]
            notebookview["NotebookView"]
        end
        
        subgraph "Dialog Components"
            homescreen["HomeScreen"]
            settingsdialog["SettingsDialog"] 
            vcldialog["VclDialog"]
        end
        
        subgraph "Data Adapters"
            screenplayadapter["ScreenplayAdapter"]
            notebookmodel["NotebookModel"]
            scritefilelistmodel["ScriteFileListModel"]
        end
    end
    
    subgraph "Application Core"
        scritedocument["ScriteDocument"]
        undostack["UndoStack"]
        settings["QSettings"]
    end
    
    mainqml --> scritemainwindow
    scritemainwindow --> runtime
    runtime --> screenplayeditor
    runtime --> structureview
    runtime --> notebookview
    
    screenplayeditor --> screenplayadapter
    notebookview --> notebookmodel
    homescreen --> scritefilelistmodel
    
    screenplayadapter --> scritedocument
    notebookmodel --> scritedocument
    runtime --> undostack
    runtime --> settings
    
    vcldialog --> homescreen
    vcldialog --> settingsdialog
```

**Sources:** [qml/ScreenplayEditor.qml:79-84](), [qml/NotebookView.qml:98-124](), [qml/globals/Runtime.qml:314-326]()

## Main UI Components

### ScreenplayEditor

The `ScreenplayEditor` is the primary interface for writing and editing screenplay content. It provides a paginated view of the screenplay with formatting, search capabilities, and scene management.

Key features:
- **Source Management**: Binds to `Runtime.screenplayAdapter.source` for flexible content display [qml/ScreenplayEditor.qml:79-83]()
- **Search Integration**: Built-in `SearchBar` with screenplay-specific search agents [qml/ScreenplayEditor.qml:220-298]()
- **Zoom Control**: Configurable zoom levels with `ZoomSlider` integration [qml/ScreenplayEditor.qml:54-59]()
- **Content View**: `ListView` delegate system for rendering screenplay elements [qml/ScreenplayEditor.qml:617-621]()

```mermaid
graph LR
    subgraph "ScreenplayEditor Components"
        se["ScreenplayEditor"]
        searchbar["SearchBar"]
        contentview["ListView<br/>contentView"]
        zoomslider["ZoomSlider"]
        sidepanels["SidePanel<br/>Scene List"]
    end
    
    subgraph "Data Sources"
        adapter["Runtime.screenplayAdapter"]
        screenplay["Screenplay"]
        currentindex["currentIndex"]
    end
    
    se --> searchbar
    se --> contentview
    se --> zoomslider
    se --> sidepanels
    
    adapter --> se
    screenplay --> adapter
    currentindex --> adapter
```

**Sources:** [qml/ScreenplayEditor.qml:40-83](), [qml/ScreenplayEditor.qml:617-680]()

### StructureView

The `StructureView` provides a visual canvas for organizing scenes and story structure, supporting drag-and-drop operations and layout management.

Key components:
- **Toolbar**: Vertical toolbar with scene creation, annotation, and layout tools [qml/StructureView.qml:38-486]()
- **Canvas**: Scrollable `GridBackground` with interactive scene elements [qml/StructureView.qml:704-726]()
- **Selection System**: Multi-item selection and batch operations [qml/StructureView.qml:159-175]()
- **Beat Board Layout**: Specialized layout mode for story beats [qml/StructureView.qml:218-262]()

### NotebookView

The `NotebookView` manages notes, characters, and related metadata through a tree-based interface with rich text editing capabilities.

Key features:
- **Tree Navigation**: `TreeView` with hierarchical content organization [qml/NotebookView.qml:353-599]()
- **Dynamic Content**: Loader-based content switching for notes, forms, and character data [qml/NotebookView.qml:650-900]()
- **Bookmark System**: Integrated bookmarking for quick access [qml/NotebookView.qml:300-324]()

**Sources:** [qml/StructureView.qml:30-890](), [qml/NotebookView.qml:34-900]()

## State Management and Runtime System

### Runtime Singleton

The `Runtime` singleton serves as the central state management system, providing global access to settings, UI state, and application services.

```mermaid
graph TD
    subgraph "Runtime Singleton"
        runtime["Runtime"]
        
        subgraph "Settings Categories"
            appsettings["applicationSettings"]
            screenplaysettings["screenplayEditorSettings"] 
            structuresettings["structureCanvasSettings"]
            workspacesettings["workspaceSettings"]
            notebooksettings["notebookSettings"]
        end
        
        subgraph "Global State"
            maintab["mainWindowTab"]
            undostack["undoStack"]
            dialogs["dialogs ObjectListModel"]
            colors["colors Palette"]
        end
        
        subgraph "App Features"
            appfeatures["appFeatures"]
            featurescreenplay["screenplay AppFeature"]
            featurestructure["structure AppFeature"]
        end
    end
    
    runtime --> appsettings
    runtime --> screenplaysettings
    runtime --> structuresettings
    runtime --> workspacesettings
    runtime --> notebooksettings
    
    runtime --> maintab
    runtime --> undostack
    runtime --> dialogs
    runtime --> colors
    
    runtime --> appfeatures
    appfeatures --> featurescreenplay
    appfeatures --> featurestructure
```

**Sources:** [qml/globals/Runtime.qml:47-286](), [qml/globals/Runtime.qml:455-496]()

### Settings Persistence

Settings are persisted using Qt's `Settings` component with categorized storage:

| Setting Category | Purpose | Key Properties |
|-----------------|---------|----------------|
| `applicationSettings` | UI themes, animations, rendering | `enableAnimations`, `theme`, `primaryColor` |
| `screenplayEditorSettings` | Editor behavior and display | `displayRuler`, `enableSpellCheck`, `zoomLevelModifiers` |
| `structureCanvasSettings` | Canvas appearance and layout | `showGrid`, `gridColor`, `canvasColor` |
| `workspaceSettings` | Window layout and workspace | `showNotebookInStructure`, `screenplayEditorWidth` |

**Sources:** [qml/globals/Runtime.qml:288-286]()

## Dialog System

### VclDialog Base Component

The `VclDialog` component provides a standardized dialog interface with consistent styling and behavior patterns.

Key features:
- **Lazy Loading**: Content components instantiated only when dialog is visible [qml/controls/VclDialog.qml:132-153]()
- **Modal Behavior**: Centered in overlay with customizable close policies [qml/controls/VclDialog.qml:97-102]()
- **Backdrop Support**: Optional backdrop components for visual effects [qml/controls/VclDialog.qml:205-218]()
- **Title Bar Customization**: Configurable title bar buttons and styling [qml/controls/VclDialog.qml:74-88]()

```mermaid
graph TB
    subgraph "Dialog Architecture"
        vcldialog["VclDialog<br/>Base Dialog"]
        
        subgraph "Dialog Implementations"
            homescreen["HomeScreen"]
            settings["SettingsDialog"]
            exportconfig["ExportConfigurationDialog"]
            useraccount["UserAccountDialog"]
        end
        
        subgraph "Dialog Components"
            content["content Component"]
            backdrop["backdrop Component"]
            titlebar["titleBarButtons Component"]
            bottombar["bottomBar Component"]
        end
        
        subgraph "Infrastructure"
            overlay["Overlay.overlay"]
            loader["Loader Components"]
        end
    end
    
    vcldialog --> homescreen
    vcldialog --> settings
    vcldialog --> exportconfig
    vcldialog --> useraccount
    
    vcldialog --> content
    vcldialog --> backdrop
    vcldialog --> titlebar
    vcldialog --> bottombar
    
    vcldialog --> overlay
    loader --> content
    loader --> backdrop
```

**Sources:** [qml/controls/VclDialog.qml:42-250]()

### HomeScreen Implementation

The `HomeScreen` serves as the primary file management interface, implemented through `HomeScreenImpl` with support for multiple layout modes.

Key components:
- **Layout Adaptation**: Responsive layout switching based on window size [qml/dialogs/homescreen/HomeScreenImpl.qml:46-53]()
- **File Operations**: Integration with `ScriteFileListModel` for recent files [qml/dialogs/homescreen/HomeScreenImpl.qml:563-750]()
- **Template Support**: Dynamic template loading via `LibraryService` [qml/dialogs/homescreen/HomeScreenImpl.qml:39-41]()

**Sources:** [qml/dialogs/homescreen/HomeScreenImpl.qml:28-450]()

## File Operations and Tasks

### Task-Based File Operations

File operations are implemented using a task-based pattern with the `SaveFileTask` singleton providing coordinated save workflows.

```mermaid
graph TD
    subgraph "File Operation Tasks"
        savefiletask["SaveFileTask<br/>Singleton"]
        
        subgraph "Task Components"
            abstracttask["AbstractSaveFileTask"]
            emptyordoc["documentIsEmptyOrHasNoChanges"]
            notsaved["documentNotEvenSavedOnce"]
            saveas["documentSaveAs"]
            autosave["autoSaveIsEnabled"]
            haschanges["documentSavedButHasChanges"]
        end
        
        subgraph "UI Components"
            filedialog["saveFileDialog<br/>VclFileDialog"]
            messagebox["MessageBox"]
        end
    end
    
    savefiletask --> abstracttask
    abstracttask --> emptyordoc
    abstracttask --> notsaved
    abstracttask --> saveas
    abstracttask --> autosave
    abstracttask --> haschanges
    
    notsaved --> filedialog
    saveas --> filedialog
    haschanges --> messagebox
```

**Sources:** [qml/tasks/SaveFileTask.qml:30-240]()

### Recent Files Management

The `ScriteFileListModel` manages recent file access with automatic file system monitoring and metadata extraction.

Key features:
- **File System Monitoring**: `QFileSystemWatcher` integration for live updates [src/document/scritefilelistmodel.cpp:31-32]()
- **Asynchronous Loading**: `QtConcurrent` for non-blocking file info loading [src/document/scritefilelistmodel.cpp:150-158]()
- **Missing File Handling**: Automatic detection and notification of missing files [src/document/scritefilelistmodel.cpp:254-264]()

**Sources:** [src/document/scritefilelistmodel.h:28-112](), [src/document/scritefilelistmodel.cpp:29-338]()

## Window Management

### Application Window

The `AppWindow` class manages the main application window with platform-specific configurations and event handling.

Key responsibilities:
- **Window Initialization**: Platform-specific setup and minimum size configuration [src/core/appwindow.cpp:70-82]()
- **File Name Handling**: Command-line argument processing for file opening [src/core/appwindow.cpp:145-200]()
- **Close Button Control**: Dynamic close button visibility management [src/core/appwindow.cpp:122-135]()

### Main Window Layout

The `ScriteMainWindow` orchestrates the main UI layout with tab management and keyboard shortcuts.

Tab structure:
- **Tab 0**: Screenplay Editor (`Runtime.e_ScreenplayTab`)
- **Tab 1**: Structure View (`Runtime.e_StructureTab`)  
- **Tab 2**: Notebook View (`Runtime.e_NotebookTab`)
- **Tab 3**: Scrited View (`Runtime.e_ScritedTab`) - optional

**Sources:** [src/core/appwindow.cpp:38-201](), [qml/ScriteMainWindow.qml:500-505]()

---

# Page: Main UI Components

# Main UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.qml
- qml/NotebookView.qml
- qml/ScreenplayEditor.qml
- qml/StructureView.qml
- scrite_ui.qrc

</details>



This document covers the three primary user interface components in Scrite: the ScreenplayEditor, StructureView, and NotebookView. These components provide the main editing interfaces for screenplay content, visual scene organization, and notes management respectively. For information about the overall application architecture and initialization, see [Application Architecture](#2). For details about specialized views like video synchronization, see [Specialized Views](#3.2).

## Overview

Scrite's user interface is built around three main editing components that provide different perspectives on the same underlying document model. Each component specializes in a particular aspect of screenplay development while maintaining synchronized access to the shared document state.

```mermaid
graph TD
    subgraph "Main UI Components"
        SE["ScreenplayEditor<br/>Linear Script Editing"]
        SV["StructureView<br/>Visual Scene Canvas"]
        NV["NotebookView<br/>Notes & Character Management"]
    end
    
    subgraph "Data Layer"
        DOC["ScriteDocument<br/>Central Document Model"]
        SA["ScreenplayAdapter<br/>UI Data Binding"]
        NM["NotebookModel<br/>Hierarchical Notes"]
        STRUCT["Structure<br/>Visual Layout"]
    end
    
    subgraph "Runtime System"
        RT["Runtime Singleton<br/>Global State Management"]
        SETTINGS["Settings Persistence"]
    end
    
    SE --> SA
    SE --> RT
    SV --> STRUCT
    SV --> RT
    NV --> NM
    NV --> RT
    
    SA --> DOC
    NM --> DOC
    STRUCT --> DOC
    RT --> SETTINGS
    
    style SE fill:#e1f5fe
    style SV fill:#e8f5e8
    style NV fill:#fff3e0
```

**Sources:** [qml/ScreenplayEditor.qml:1-100](), [qml/StructureView.qml:1-50](), [qml/NotebookView.qml:1-50](), [main.qml:42-45]()

## ScreenplayEditor Component

The `ScreenplayEditor` is the primary text-based editing interface for screenplay content. It provides a paginated view of the screenplay with formatting, search capabilities, and collaborative features.

### Core Architecture

The ScreenplayEditor follows a model-view pattern where the UI binds to a `ScreenplayAdapter` that provides formatted access to the underlying document data.

```mermaid
graph TD
    subgraph "ScreenplayEditor Structure"
        SE["ScreenplayEditor<br/>Main Container"]
        SB["SearchBar<br/>Find/Replace"]
        CV["contentView<br/>ListView of Scenes"]
        ZS["zoomSlider<br/>Zoom Controls"]
        SP["sceneListSidePanel<br/>Scene Navigation"]
    end
    
    subgraph "Data Binding"
        SA["ScreenplayAdapter<br/>source property"]
        SF["ScreenplayFormat<br/>displayFormat"]
        STD["ScreenplayTextDocument<br/>Paginated Rendering"]
    end
    
    subgraph "Content Delegates"
        HEADER["contentViewHeaderComponent<br/>Title Page Area"]
        FOOTER["contentViewFooterComponent<br/>Add Scene Buttons"]
        SCENE["Scene Delegates<br/>Individual Scene Items"]
    end
    
    SE --> SB
    SE --> CV
    SE --> ZS
    SE --> SP
    SE --> SA
    SE --> SF
    
    CV --> HEADER
    CV --> FOOTER
    CV --> SCENE
    
    SA --> STD
    SF --> STD
    
    style CV fill:#e1f5fe
    style SA fill:#f3e5f5
```

**Sources:** [qml/ScreenplayEditor.qml:34-84](), [qml/ScreenplayEditor.qml:617-680]()

### Key Features

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Text Editing** | `contentView` ListView with scene delegates | Paginated screenplay editing with proper formatting |
| **Search & Replace** | `SearchBar` component with `SearchAgent` | Full-text search across screenplay content |
| **Zoom Control** | `zoomSlider` with scale binding | Zoom levels from 25% to 300% |
| **Comments Panel** | Expandable side panel | Collaborative commenting on scenes |
| **Scene Navigation** | `sceneListSidePanel` | Quick navigation between scenes |

### Data Flow

The ScreenplayEditor receives its content through the `Runtime.screenplayAdapter`, which can display either a single scene or the entire screenplay:

```mermaid
graph LR
    subgraph "Content Sources"
        FULL["Full Screenplay<br/>Runtime.screenplayAdapter.isSourceScreenplay = true"]
        SINGLE["Single Scene<br/>Runtime.screenplayAdapter.isSourceScreenplay = false"]
    end
    
    subgraph "Adapter Layer"
        SA["ScreenplayAdapter<br/>currentIndex property"]
        MODEL["contentViewModel<br/>ResetOnChange wrapper"]
    end
    
    subgraph "UI Rendering"
        CV["contentView ListView<br/>model binding"]
        DEL["Scene Delegates<br/>Individual scene items"]
    end
    
    FULL --> SA
    SINGLE --> SA
    SA --> MODEL
    MODEL --> CV
    CV --> DEL
    
    style SA fill:#f3e5f5
```

**Sources:** [qml/ScreenplayEditor.qml:79-84](), [qml/ScreenplayEditor.qml:360-371](), [qml/ScreenplayEditor.qml:99-152]()

## StructureView Component

The `StructureView` provides a visual canvas interface for organizing scenes spatially and managing story structure. It uses a zoomable, pannable canvas with drag-and-drop capabilities.

### Canvas Architecture

```mermaid
graph TD
    subgraph "StructureView Layout"
        TOOLBAR["toolbar<br/>Tool Palette"]
        SCROLL["canvasScroll<br/>ScrollArea Container"]
    end
    
    subgraph "Canvas Content"
        CANVAS["canvas<br/>GridBackground"]
        ELEMENTS["elementItems<br/>Scene Rectangles"]
        ANNOTATIONS["annotationItems<br/>Visual Annotations"]
    end
    
    subgraph "Interaction Systems"
        SELECTION["selection<br/>Multi-select System"]
        RUBBER["rubberBand<br/>Selection Rectangle"]
        MOUSE["createItemMouseHandler<br/>Creation Mode"]
    end
    
    subgraph "Data Models"
        STRUCT["Scrite.document.structure<br/>Structure Model"]
        FILTER["StructureCanvasViewportFilterModel<br/>Performance Optimization"]
    end
    
    TOOLBAR --> SCROLL
    SCROLL --> CANVAS
    CANVAS --> ELEMENTS
    CANVAS --> ANNOTATIONS
    
    SCROLL --> SELECTION
    SCROLL --> RUBBER
    CANVAS --> MOUSE
    
    ELEMENTS --> STRUCT
    ANNOTATIONS --> STRUCT
    FILTER --> STRUCT
    
    style CANVAS fill:#e8f5e8
    style STRUCT fill:#f3e5f5
```

**Sources:** [qml/StructureView.qml:38-493](), [qml/StructureView.qml:500-620](), [qml/StructureView.qml:704-825]()

### Toolbar Tools

The StructureView toolbar provides comprehensive tools for scene and structure management:

| Tool Category | Components | Functionality |
|---------------|------------|---------------|
| **Scene Creation** | `newSceneButton`, `newAnnotationButton` | Add new scenes and annotations |
| **Layout Tools** | `selectionModeButton`, layout options menu | Organize scenes in various patterns |
| **Visual Tools** | `changeColorOption`, `changeSceneTypeOption` | Modify scene appearance and properties |
| **Beat Board** | `beatBoardLayoutToolButton` | Automatic story beat layout |
| **Export** | `pdfExportButton` | Export structure to PDF |

### Performance Optimization

For structures with many elements, the StructureView uses viewport-based filtering:

```mermaid
graph TD
    subgraph "Performance System"
        VIEWPORT["canvasScroll.viewportRect<br/>Visible Area Calculation"]
        FILTER["StructureCanvasViewportFilterModel<br/>enabled when >100 items"]
        ASYNC["Asynchronous Loading<br/>delegate.asynchronous = true"]
    end
    
    subgraph "Loading Strategy"
        ITEMS["annotationItems Repeater<br/>model: annotationsFilterModel"]
        ACTIVE["active: !enabled || !canvasIsChanging<br/>Conditional Loading"]
        DELEGATE["Annotation Delegates<br/>Component-based rendering"]
    end
    
    VIEWPORT --> FILTER
    FILTER --> ITEMS
    ITEMS --> ACTIVE
    ACTIVE --> DELEGATE
    
    style FILTER fill:#e8f5e8
```

**Sources:** [qml/StructureView.qml:897-920](), [qml/StructureView.qml:907-932]()

## NotebookView Component

The `NotebookView` provides a hierarchical interface for managing notes, character information, and story documentation. It uses a tree-based navigation system with contextual content display.

### Component Structure

```mermaid
graph TD
    subgraph "NotebookView Layout"
        TOOLBAR["toolbar<br/>Tool Column"]
        SPLIT["SplitView<br/>Horizontal Split"]
    end
    
    subgraph "Navigation Panel"
        TREE["notebookTree<br/>TreeView Navigation"]
        MODEL["notebookModel<br/>NotebookModel"]
    end
    
    subgraph "Content Panel"
        LOADER["notebookContentLoader<br/>Dynamic Content"]
        COMPONENTS["Various Components<br/>textNoteComponent, formNoteComponent, etc."]
    end
    
    subgraph "Data Sources"
        DOC["Scrite.document<br/>Document Reference"]
        BOOKMARKS["bookmarkedNotes<br/>Bookmark System"]
    end
    
    TOOLBAR --> SPLIT
    SPLIT --> TREE
    SPLIT --> LOADER
    
    TREE --> MODEL
    LOADER --> COMPONENTS
    
    MODEL --> DOC
    MODEL --> BOOKMARKS
    
    style TREE fill:#fff3e0
    style MODEL fill:#f3e5f5
```

**Sources:** [qml/NotebookView.qml:98-124](), [qml/NotebookView.qml:345-600](), [qml/NotebookView.qml:650-725]()

### Content Types

The NotebookView supports multiple content types through dynamic component loading:

| Content Type | Component | Description |
|--------------|-----------|-------------|
| **Story Notes** | `screenplayComponent` | Main story documentation |
| **Scene Notes** | `sceneNotesComponent` | Per-scene notes with tabs |
| **Character Notes** | `characterNotesComponent` | Character development |
| **Text Notes** | `textNoteComponent` | Simple text notes |
| **Form Notes** | `formNoteComponent` | Structured forms |
| **Bookmarks** | `bookmarksComponent` | Bookmarked items grid |

### Synchronization System

The NotebookView can synchronize with the screenplay editor to automatically show notes for the current scene:

```mermaid
graph LR
    subgraph "Synchronization Flow"
        SCREENPLAY["Screenplay.currentElementIndex<br/>Current Scene/Break"]
        SYNC["syncCurrentSceneOnNotebook<br/>Setting"]
        ACTIVATE["activateFromCurrentScreenplayElement()<br/>Navigation Function"]
    end
    
    subgraph "Target Selection"
        SCENE["Scene Notes<br/>element.scene.notes"]
        BREAK["Break Element<br/>element (for acts/episodes)"]
        TREE["notebookTree.setCurrentIndex<br/>Tree Navigation"]
    end
    
    SCREENPLAY --> SYNC
    SYNC --> ACTIVATE
    ACTIVATE --> SCENE
    ACTIVATE --> BREAK
    SCENE --> TREE
    BREAK --> TREE
    
    style SYNC fill:#fff3e0
```

**Sources:** [qml/NotebookView.qml:126-138](), [qml/NotebookView.qml:524-534](), [qml/NotebookView.qml:566-578]()

## Integration Architecture

All three main UI components integrate through the shared document model and runtime system, allowing seamless switching between different editing perspectives:

```mermaid
graph TD
    subgraph "UI Components Layer"
        SE["ScreenplayEditor<br/>Linear editing"]
        SV["StructureView<br/>Visual canvas"]
        NV["NotebookView<br/>Notes management"]
    end
    
    subgraph "Data Adapter Layer"
        SA["ScreenplayAdapter<br/>Text formatting"]
        STRUCT["Structure Model<br/>Spatial layout"]
        NM["NotebookModel<br/>Hierarchical notes"]
    end
    
    subgraph "Document Core"
        DOC["ScriteDocument<br/>Central document"]
        SCREENPLAY["Screenplay<br/>Linear content"]
        STRUCTURE["Structure<br/>Visual layout"]
        SCENES["Scene Objects<br/>Content units"]
    end
    
    subgraph "Runtime Services"
        RT["Runtime Singleton<br/>Global state"]
        SETTINGS["Settings<br/>User preferences"]
        UNDO["UndoStack<br/>Command history"]
    end
    
    SE --> SA
    SV --> STRUCT
    NV --> NM
    
    SA --> SCREENPLAY
    STRUCT --> STRUCTURE
    NM --> DOC
    
    SCREENPLAY --> SCENES
    STRUCTURE --> SCENES
    
    SE --> RT
    SV --> RT
    NV --> RT
    RT --> SETTINGS
    RT --> UNDO
    
    SCENES --> DOC
    
    style DOC fill:#f3e5f5
    style RT fill:#fff3e0
```

**Sources:** [qml/ScreenplayEditor.qml:79-84](), [qml/StructureView.qml:826-828](), [qml/NotebookView.qml:98-101](), [qml/globals/Runtime.qml]()

---

# Page: Specialized Views

# Specialized Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/ScritedView.qml
- src/document/screenplaytextdocumentoffsets.cpp
- src/document/screenplaytextdocumentoffsets.h
- src/utils/genericarraymodel.cpp
- src/utils/genericarraymodel.h

</details>



This document covers specialized UI components in Scrite that provide unique functionality beyond the standard editing interfaces. The primary focus is on `ScritedView`, which enables synchronized video playback with screenplay text, and its supporting infrastructure.

For information about the main editing interfaces like ScreenplayEditor and StructureView, see [Main UI Components](#3.1). For text input enhancements, see [Text Input Components](#3.3).

## ScritedView Architecture

`ScritedView` is Scrite's most sophisticated specialized view, designed for studying screenplays alongside their corresponding video content. It provides bidirectional synchronization between video playback and screenplay text positioning.

### Component Overview

```mermaid
graph TB
    subgraph "ScritedView.qml"
        SV["ScritedView"] --> PA["playerArea"]
        SV --> TDA["textDocumentArea"]
        
        PA --> MP["MediaPlayer"]
        PA --> VO["VideoOutput"]
        PA --> MPC["mediaPlayerControls"]
        
        TDA --> TDF["textDocumentFlick"]
        TDA --> TDV["TextDocumentItem"]
        TDA --> TDSB["textDocumentScrollBar"]
        
        TDF --> TDV
    end
    
    subgraph "Data Models"
        STDO["ScreenplayTextDocumentOffsets"]
        SOV["screenplayOffsetsView"]
        SOM["screenplayOffsetsModel"]
    end
    
    subgraph "Core Document"
        SCRIPT["Screenplay"]
        FMT["ScreenplayFormat"]
        DOC["QTextDocument"]
    end
    
    SV --> SOV
    SOV --> SOM
    SOM --> STDO
    STDO --> SCRIPT
    STDO --> FMT
    STDO --> DOC
    TDV --> DOC
```

**Sources:** [qml/ScritedView.qml:32-785]()

### Video-Screenplay Synchronization

The core synchronization mechanism relies on `ScreenplayTextDocumentOffsets`, which maintains a mapping between screenplay elements and their corresponding time offsets.

```mermaid
graph LR
    subgraph "Time Domain"
        VT["Video Time (ms)"]
        ST["Screenplay Time (ms)"]
    end
    
    subgraph "Spatial Domain"
        VP["Video Position"]
        SP["Screenplay Pixel Offset"]
    end
    
    subgraph "ScreenplayTextDocumentOffsets"
        OI["OffsetItem[]"]
        EVAL_T["evaluateTimeAtPoint()"]
        EVAL_P["evaluatePointAtTime()"]
        OIA_T["offsetInfoAtTime()"]
        OIA_P["offsetInfoAtPoint()"]
    end
    
    VT --> EVAL_P
    EVAL_P --> SP
    SP --> EVAL_T
    EVAL_T --> ST
    
    VP --> SP
    
    OI --> EVAL_T
    OI --> EVAL_P
    OI --> OIA_T
    OI --> OIA_P
```

**Sources:** [src/document/screenplaytextdocumentoffsets.h:25-104](), [src/document/screenplaytextdocumentoffsets.cpp:302-379]()

## ScreenplayTextDocumentOffsets Model

The `ScreenplayTextDocumentOffsets` class extends `GenericArrayModel` to provide time-based indexing of screenplay content.

### Data Structure

Each screenplay element is represented by an `OffsetItem` containing:

| Property | Type | Description |
|----------|------|-------------|
| `row` | `int` | Index in the offsets array |
| `type` | `SceneElement::Type` | Element type (Heading, Character, Action, etc.) |
| `id` | `QString` | Scene identifier |
| `pixelOffset` | `qreal` | Vertical position in rendered document |
| `timestamp` | `int` | Time offset in milliseconds |
| `defaultTimestamp` | `int` | Calculated default time |
| `locked` | `bool` | Whether time can be automatically adjusted |
| `pageNumber` | `int` | Page number in formatted screenplay |

**Sources:** [src/document/screenplaytextdocumentoffsets.cpp:27-122]()

### Key Operations

```mermaid
graph TD
    subgraph "ScreenplayTextDocumentOffsets Methods"
        SET_TIME["setTime(row, timeInMs, adjustFollowing)"]
        EVAL_TIME["evaluateTimeAtPoint(pos, rowHint)"]
        EVAL_POINT["evaluatePointAtTime(timeInMs, rowHint)"]
        OFFSET_AT_TIME["offsetInfoAtTime(timeInMs, rowHint)"]
        OFFSET_AT_POINT["offsetInfoAtPoint(pos)"]
        TOGGLE_LOCK["toggleSceneTimeLock(row)"]
        RESET_TIMES["resetAllTimes()"]
    end
    
    subgraph "Data Persistence"
        LOAD["loadOffsets()"]
        SAVE["saveOffsets()"]
        FILE["JSON File Storage"]
    end
    
    SET_TIME --> SAVE
    TOGGLE_LOCK --> SAVE
    RESET_TIMES --> SAVE
    LOAD --> FILE
    SAVE --> FILE
```

**Sources:** [src/document/screenplaytextdocumentoffsets.cpp:381-426](), [src/document/screenplaytextdocumentoffsets.cpp:788-914]()

## Synchronization Modes

`ScritedView` supports two primary synchronization modes controlled by the `keepScreenplayInSyncWithPosition` property.

### Manual Mode (Default)

In manual mode, users control both video playback and screenplay scrolling independently. Visual indicators show the current video position relative to the screenplay text.

**Key Features:**
- Independent video and text controls
- Visual time cursor (`textDocumentTimeCursor`) shows current video position
- Scene boundary markers for start/end positions
- Manual time offset adjustment capabilities

**Sources:** [qml/ScritedView.qml:715-742](), [qml/ScritedView.qml:697-713]()

### Automatic Sync Mode

When `keepScreenplayInSyncWithPosition` is enabled, the screenplay text automatically scrolls to match video playback position.

```mermaid
graph LR
    subgraph "Automatic Sync Flow"
        MP_POS["MediaPlayer.position"] --> OFFSET_INFO["offsetInfoAtTime()"]
        OFFSET_INFO --> UPDATE_INDEX["Update currentIndex"]
        UPDATE_INDEX --> CALC_Y["Calculate scroll position"]
        CALC_Y --> SCROLL["Update contentY"]
    end
    
    subgraph "Boundary Detection"
        SCENE_START["sceneStartPosition"]
        SCENE_END["sceneEndPosition"]
        END_ANIM["closingFrameAnimation"]
    end
    
    MP_POS --> SCENE_START
    MP_POS --> SCENE_END
    SCENE_END --> END_ANIM
```

**Sources:** [qml/ScritedView.qml:244-260](), [qml/ScritedView.qml:230-242]()

## UI Control Integration

### Media Player Controls

The `mediaPlayerControls` component provides standard video playback functionality with custom styling for the Scrited interface.

**Control Functions:**
- `loadMedia()` - Opens file dialog for video selection
- `togglePlayback()` - Play/pause toggle
- `rewind()` / `forward()` - Skip by configurable duration
- `miniRewind()` / `miniForward()` - Single-second navigation

**Sources:** [qml/ScritedView.qml:61-83](), [qml/ScritedView.qml:357-497]()

### Screenplay Navigation

Specialized navigation functions work with scene boundaries and screenplay structure:

```mermaid
graph TB
    subgraph "Navigation Methods"
        SCROLL_PREV_SCENE["scrollPreviousScene()"]
        SCROLL_NEXT_SCENE["scrollNextScene()"]
        SCROLL_PREV_PAGE["scrollPreviousPage()"]
        SCROLL_NEXT_PAGE["scrollNextPage()"]
    end
    
    subgraph "Helper Methods"
        PREV_HEAD_IDX["previousSceneHeadingIndex()"]
        NEXT_HEAD_IDX["nextSceneHeadingIndex()"]
        CURR_HEAD_IDX["currentSceneHeadingIndex()"]
    end
    
    SCROLL_PREV_SCENE --> PREV_HEAD_IDX
    SCROLL_NEXT_SCENE --> NEXT_HEAD_IDX
    PREV_HEAD_IDX --> CURR_HEAD_IDX
    NEXT_HEAD_IDX --> CURR_HEAD_IDX
```

**Sources:** [qml/ScritedView.qml:98-129](), [src/document/screenplaytextdocumentoffsets.cpp:569-618]()

## Data Model Infrastructure

### GenericArrayModel Foundation

`ScreenplayTextDocumentOffsets` extends `GenericArrayModel`, which provides the base functionality for managing JSON-based data arrays with Qt's model-view architecture.

**Key Features:**
- JSON array storage with QML property binding
- Automatic role generation from object members
- Change tracking via `ModelDataChangedTracker`
- Thread-safe file persistence

**Sources:** [src/utils/genericarraymodel.h:25-92](), [src/utils/genericarraymodel.cpp:32-42]()

### Time Offset Persistence

Time offset data is automatically saved to JSON files alongside the video files, allowing users to maintain their synchronization work across sessions.

**File Naming Convention:**
```
[VideoFileName] Scrited View Offsets.json
```

**Sources:** [src/document/screenplaytextdocumentoffsets.cpp:230-241](), [src/document/screenplaytextdocumentoffsets.cpp:893-914]()

## Integration with Document System

`ScritedView` integrates with Scrite's core document system through several key connections:

```mermaid
graph TB
    subgraph "ScritedView Integration"
        SV["ScritedView"]
        STDO["ScreenplayTextDocumentOffsets"]
    end
    
    subgraph "Document Core"
        SD["ScriteDocument"]
        SCRIPT["Screenplay"]
        FMT["ScreenplayFormat (Print)"]
        SCENE["Scene[]"]
    end
    
    subgraph "Runtime Integration"
        RT["Runtime.scritedSettings"]
        SETTINGS["Persistent Settings"]
    end
    
    SV --> STDO
    STDO --> SCRIPT
    STDO --> FMT
    SCRIPT --> SD
    FMT --> SD
    SCRIPT --> SCENE
    
    SV --> RT
    RT --> SETTINGS
```

**Key Integration Points:**
- Uses `Scrite.document.screenplay` for content source
- Uses `Scrite.document.printFormat` for layout calculations
- Persists UI state through `Runtime.scritedSettings`
- Integrates with scene-based document structure

**Sources:** [qml/ScritedView.qml:574-578](), [qml/ScritedView.qml:174-178](), [src/document/screenplaytextdocumentoffsets.cpp:165-214]()

---

# Page: Text Input Components

# Text Input Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/quick/objects/completionmodel.cpp
- src/quick/objects/completionmodel.h

</details>



## Purpose and Scope

This document covers the text input enhancement components in Scrite's user interface system, specifically focusing on the autocompletion functionality provided by the `CompletionModel` class. These components enhance the standard QML text input fields with intelligent text completion capabilities for screenplay writing.

For information about the main UI components that use these text input enhancements, see [Main UI Components](#3.1). For details about the text processing and formatting systems, see [Text Processing & Formatting](#5).

## Overview

Scrite's text input components extend basic QML text fields with sophisticated autocompletion functionality. The core component is the `CompletionModel` class, which provides filtered string suggestions based on user input, with support for priority ordering, keyboard navigation, and multi-language filtering.

## CompletionModel Architecture

The `CompletionModel` class serves as the foundation for text input enhancements, implementing a QAbstractListModel that manages suggestion lists and user interactions.

### Core Component Structure

```mermaid
graph TB
    subgraph "CompletionModel System"
        CM["CompletionModel<br/>QAbstractListModel"]
        
        subgraph "Data Properties"
            STRINGS["strings<br/>QStringList"]
            PRIORITY["priorityStrings<br/>QStringList"]
            PREFIX["completionPrefix<br/>QString"]
            FILTERED["filteredStrings<br/>QStringList"]
        end
        
        subgraph "Configuration"
            ENABLED["enabled<br/>bool"]
            MAXVIS["maxVisibleItems<br/>int"]
            MINLEN["minimumCompletionPrefixLength<br/>int"]
            SORT["sortStrings<br/>bool"]
            ENGLISH["acceptEnglishStringsOnly<br/>bool"]
        end
        
        subgraph "Navigation State"
            CURRENTROW["currentRow<br/>int"]
            CURRENTCOMP["currentCompletion<br/>QString"]
            KEYFILTER["filterKeyStrokes<br/>bool"]
        end
    end
    
    CM --> STRINGS
    CM --> PRIORITY
    CM --> PREFIX
    CM --> FILTERED
    CM --> ENABLED
    CM --> MAXVIS
    CM --> MINLEN
    CM --> SORT
    CM --> ENGLISH
    CM --> CURRENTROW
    CM --> CURRENTCOMP
    CM --> KEYFILTER
```

**Sources:** [src/quick/objects/completionmodel.h:20-126]()

### String Processing Pipeline

The completion system processes strings through a multi-stage pipeline that filters, sorts, and prioritizes suggestions based on user input.

```mermaid
graph LR
    subgraph "Input Stage"
        RAWSTR["Raw strings<br/>QStringList"]
        PRISTR["Priority strings<br/>QStringList"]
    end
    
    subgraph "Processing Stage"
        LANGFILT["Language Filter<br/>isEnglishString()"]
        DEDUP["Remove Duplicates<br/>removeDuplicates()"]
        SORT["Sort Strings<br/>std::sort()"]
        PRIPRIO["Priority Reordering<br/>prepend()"]
    end
    
    subgraph "Filtering Stage"
        PREFIXFILT["Prefix Filter<br/>startsWith()"]
        EXACTMATCH["Exact Match Check<br/>contains()"]
        MAXLIMIT["Max Items<br/>mid(0, maxVisibleItems)"]
    end
    
    subgraph "Output Stage"
        FILTERED["Filtered Strings<br/>m_filteredStrings"]
        DISPLAY["Display Model<br/>QAbstractListModel"]
    end
    
    RAWSTR --> LANGFILT
    PRISTR --> LANGFILT
    LANGFILT --> DEDUP
    DEDUP --> SORT
    SORT --> PRIPRIO
    PRIPRIO --> PREFIXFILT
    PREFIXFILT --> EXACTMATCH
    EXACTMATCH --> MAXLIMIT
    MAXLIMIT --> FILTERED
    FILTERED --> DISPLAY
```

**Sources:** [src/quick/objects/completionmodel.cpp:282-310](), [src/quick/objects/completionmodel.cpp:241-280]()

## Key Features and Configuration

### String Management

The `CompletionModel` manages two primary string collections:

| Property | Type | Purpose |
|----------|------|---------|
| `strings` | `QStringList` | Base collection of completion suggestions |
| `priorityStrings` | `QStringList` | High-priority suggestions shown first |

The system processes these collections through the `prepareStrings()` method, which:
- Filters strings based on language requirements
- Removes duplicates
- Applies sorting if enabled
- Reorders to place priority strings first

**Sources:** [src/quick/objects/completionmodel.cpp:282-310]()

### Filtering Configuration

The completion system provides extensive filtering options:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enabled` | `bool` | `true` | Master enable/disable switch |
| `minimumCompletionPrefixLength` | `int` | `0` | Minimum characters before showing suggestions |
| `maxVisibleItems` | `int` | `7` | Maximum suggestions to display |
| `acceptEnglishStringsOnly` | `bool` | `true` | Filter non-Latin script strings |
| `sortStrings` | `bool` | `true` | Enable alphabetical sorting |

**Sources:** [src/quick/objects/completionmodel.h:85-125]()

### Language Processing

The system includes language-aware filtering through the `isEnglishString()` function, which checks character scripts to determine if strings contain only Latin characters:

```cpp
static bool isEnglishString(const QString &item)
{
    for (const QChar &ch : item) {
        if (ch.isLetter() && ch.script() != QChar::Script_Latin)
            return false;
    }
    return true;
}
```

**Sources:** [src/quick/objects/completionmodel.cpp:22-30]()

## Keyboard Navigation and Events

### Event Handling System

The `CompletionModel` implements sophisticated keyboard navigation through Qt's event filtering system:

```mermaid
graph TB
    subgraph "Event Filter System"
        APP["QGuiApplication<br/>Event Source"]
        FILTER["eventFilter()<br/>CompletionModel"]
        
        subgraph "Key Handlers"
            UP["Qt::Key_Up<br/>Previous Item"]
            DOWN["Qt::Key_Down<br/>Next Item"]
            ESC["Qt::Key_Escape<br/>Clear Suggestions"]
            ENTER["Qt::Key_Enter/Return<br/>Accept Completion"]
        end
        
        subgraph "Actions"
            SETROW["setCurrentRow()"]
            CLEAR["clearFilterStrings()"]
            REQUEST["requestCompletion()"]
        end
    end
    
    APP --> FILTER
    FILTER --> UP
    FILTER --> DOWN
    FILTER --> ESC
    FILTER --> ENTER
    
    UP --> SETROW
    DOWN --> SETROW
    ESC --> CLEAR
    ENTER --> REQUEST
```

**Sources:** [src/quick/objects/completionmodel.cpp:191-230]()

### Navigation Logic

The keyboard navigation implements bounded selection within the filtered results:

- **Up Arrow**: Moves to previous item, bounded at index 0
- **Down Arrow**: Moves to next item, bounded at last item
- **Escape**: Clears all suggestions and resets selection
- **Enter/Return**: Emits `requestCompletion` signal with current selection

**Sources:** [src/quick/objects/completionmodel.cpp:200-226]()

## Integration with QML Interface

### Model-View Integration

The `CompletionModel` extends `QAbstractListModel` and exposes a `QML_ELEMENT` interface for seamless QML integration:

```mermaid
graph LR
    subgraph "QML Layer"
        TEXTFIELD["Text Input Field"]
        LISTVIEW["Completion ListView"]
        POPUP["Suggestion Popup"]
    end
    
    subgraph "C++ Layer"
        MODEL["CompletionModel<br/>QAbstractListModel"]
        ROLES["roleNames()<br/>Qt::DisplayRole -> 'string'"]
        SIGNALS["Signals<br/>requestCompletion<br/>currentCompletionChanged"]
    end
    
    TEXTFIELD --> MODEL
    MODEL --> LISTVIEW
    LISTVIEW --> POPUP
    MODEL --> ROLES
    MODEL --> SIGNALS
    SIGNALS --> TEXTFIELD
```

**Sources:** [src/quick/objects/completionmodel.h:23](), [src/quick/objects/completionmodel.cpp:184-189]()

### Property Bindings

The model provides reactive properties that automatically trigger UI updates:

- `count`: Number of filtered suggestions
- `currentCompletion`: Currently selected suggestion string
- `completionPrefix`: Current input text being matched

**Sources:** [src/quick/objects/completionmodel.h:77-83]()

## Signal-Based Communication

The completion system uses Qt's signal-slot mechanism for loose coupling between components:

| Signal | Purpose |
|--------|---------|
| `requestCompletion(QString)` | User accepted a completion suggestion |
| `currentCompletionChanged()` | Selected suggestion changed |
| `countChanged()` | Number of visible suggestions changed |

These signals enable the UI layer to respond to completion events without tight coupling to the model implementation.

**Sources:** [src/quick/objects/completionmodel.h:95](), [src/quick/objects/completionmodel.cpp:34-45]()

---

# Page: Document System

# Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- misc/annotations_metadata.json
- src/document/documentfilesystem.cpp
- src/document/documentfilesystem.h
- src/document/scene.cpp
- src/document/scene.h
- src/document/screenplay.cpp
- src/document/screenplay.h
- src/document/scritedocument.cpp
- src/document/scritedocument.h
- src/document/structure.cpp
- src/document/structure.h
- src/quick/items/boundingboxevaluator.cpp
- src/quick/items/boundingboxevaluator.h

</details>



The Document System serves as the core data model and content management layer for Scrite screenplay documents. It provides a unified framework for managing screenplay content through dual representation models (visual structure and linear screenplay), scene-based content organization, and integrated file system management.

For information about text formatting and rendering, see [Text Processing & Formatting](#5). For import/export functionality, see [Import/Export System](#6).

## Core Architecture

The Document System is built around `ScriteDocument` as the central orchestrator, managing all aspects of a screenplay document's lifecycle, content, and persistence.

### Central Document Hub

```mermaid
graph TB
    subgraph "Central Hub"
        SD["ScriteDocument<br/>Central Document Manager"]
        DFS["DocumentFileSystem<br/>Internal File Storage"]
        PS["PageSetup<br/>Print Configuration"]
        FMT["ScreenplayFormat<br/>Display Formatting"]
        PFT["ScreenplayFormat<br/>Print Formatting"]
    end
    
    subgraph "Content Models"
        STRUCT["Structure<br/>Visual Canvas Model"]
        SCRIPT["Screenplay<br/>Linear Script Model"] 
        FORMS["Forms<br/>Metadata Forms"]
    end
    
    subgraph "Support Systems"
        BACKUPS["ScriteDocumentBackups<br/>Backup Management"]
        COLLABS["ScriteDocumentCollaborators<br/>User Management"]
        CONNECTORS["StructureElementConnectors<br/>Relationship Mapping"]
    end
    
    SD --> DFS
    SD --> PS
    SD --> FMT
    SD --> PFT
    SD --> STRUCT
    SD --> SCRIPT
    SD --> FORMS
    SD --> BACKUPS
    SD --> COLLABS
    SD --> CONNECTORS
```

The `ScriteDocument` class implements a singleton pattern and serves as the primary interface for document operations including loading, saving, collaboration management, and auto-save functionality.

**Sources:** [src/document/scritedocument.h:714-790](), [src/document/scritedocument.cpp:711-788]()

## Dual Representation Model

Scrite employs a unique dual representation approach where the same content can be viewed and manipulated through two complementary models:

### Structure vs Screenplay Architecture

```mermaid
graph TB
    subgraph "Shared Content Layer"
        SCENE["Scene<br/>Content Container"]
        SH["SceneHeading<br/>Location & Time Info"]
        SE["SceneElement<br/>Action/Dialogue/etc"]
        NOTES["Notes<br/>Scene Annotations"]
        ATTACH["Attachments<br/>Media Files"]
    end
    
    subgraph "Visual Representation"
        STRUCT["Structure<br/>Canvas Layout Manager"]
        STEL["StructureElement<br/>Visual Scene Wrapper"]
        CHAR["Character<br/>Character Database"]
        REL["Relationship<br/>Character Relations"]
        STACKS["StructureElementStacks<br/>Grouping System"]
    end
    
    subgraph "Linear Representation"
        SCREENPLAY["Screenplay<br/>Sequential Script Manager"]
        SPEL["ScreenplayElement<br/>Linear Scene Wrapper"]
        BREAKS["Break Elements<br/>Acts/Episodes"]
    end
    
    STEL --> SCENE
    SPEL --> SCENE
    SCENE --> SH
    SCENE --> SE
    SCENE --> NOTES
    SCENE --> ATTACH
    STRUCT --> STEL
    STRUCT --> CHAR
    STRUCT --> REL
    STRUCT --> STACKS
    SCREENPLAY --> SPEL
    SCREENPLAY --> BREAKS
```

**Sources:** [src/document/structure.h:46-188](), [src/document/screenplay.h:32-258]()

### Content Synchronization

Both representations share the same underlying `Scene` objects, ensuring automatic synchronization between visual and linear views. Changes made in either representation immediately reflect in the other.

| Component | Structure Role | Screenplay Role |
|-----------|---------------|----------------|
| `Scene` | Visual canvas element content | Sequential script content |
| `StructureElement` | Canvas positioning wrapper | N/A |
| `ScreenplayElement` | N/A | Sequential ordering wrapper |
| `Character` | Visual relationship mapping | Script character tracking |

**Sources:** [src/document/scene.h:308-320](), [src/document/screenplay.cpp:285-307]()

## Content Hierarchy

### Scene-Based Organization

```mermaid
graph TD
    subgraph "Scene Container"
        SCENE["Scene<br/>id, synopsis, color"]
        HEADING["SceneHeading<br/>locationType, location, moment"]
        ELEMENTS["SceneElement List<br/>Action, Character, Dialogue, etc"]
        SCENE_NOTES["Notes<br/>Scene-level notes"]
        SCENE_ATTACH["Attachments<br/>Scene-level files"]
    end
    
    subgraph "Element Types"
        ACTION["Action<br/>Narrative description"]
        CHARACTER["Character<br/>Speaker identification"]
        DIALOGUE["Dialogue<br/>Spoken content"]
        PARENT["Parenthetical<br/>Acting direction"]
        SHOT["Shot<br/>Camera instruction"]
        TRANS["Transition<br/>Scene transition"]
    end
    
    SCENE --> HEADING
    SCENE --> ELEMENTS
    SCENE --> SCENE_NOTES
    SCENE --> SCENE_ATTACH
    ELEMENTS --> ACTION
    ELEMENTS --> CHARACTER
    ELEMENTS --> DIALOGUE
    ELEMENTS --> PARENT
    ELEMENTS --> SHOT
    ELEMENTS --> TRANS
```

Each `Scene` serves as a self-contained unit with its own heading, content elements, notes, and attachments. The scene heading follows standard screenplay formatting (`INT./EXT. LOCATION - TIME`).

**Sources:** [src/document/scene.h:308-380](), [src/document/scene.cpp:195-213]()

### Character Management System

```mermaid
graph LR
    subgraph "Character Database"
        CHAR["Character<br/>name, type, designation"]
        CHAR_NOTES["Notes<br/>Character description"]
        CHAR_ATTACH["Attachments<br/>Character assets"]
        PHOTOS["Photos List<br/>Character images"]
        RELATIONS["Relationships<br/>Character connections"]
    end
    
    subgraph "Character Relationships"
        REL["Relationship<br/>name, direction"]
        REL_NOTES["Notes<br/>Relationship details"]
        WITH_CHAR["Target Character<br/>Relationship target"]
    end
    
    CHAR --> CHAR_NOTES
    CHAR --> CHAR_ATTACH
    CHAR --> PHOTOS
    CHAR --> RELATIONS
    RELATIONS --> REL
    REL --> REL_NOTES
    REL --> WITH_CHAR
```

The character system maintains a centralized database of all characters with rich metadata, relationships, and visual assets.

**Sources:** [src/document/structure.h:367-550](), [src/document/structure.cpp:1334-1500]()

## File System Management

### DocumentFileSystem Architecture

```mermaid
graph TB
    subgraph "DocumentFileSystem"
        DFS["DocumentFileSystem<br/>ZIP-based Storage"]
        HEADER["Header JSON<br/>Document metadata"]
        FILES["Internal Files<br/>Embedded assets"]
        TEMP["QTemporaryDir<br/>Working directory"]
    end
    
    subgraph "File Operations"
        LOAD["load()<br/>Extract from ZIP/Binary"]
        SAVE["save()<br/>Package to ZIP"]
        ADD["add()/addImage()<br/>Embed external files"]
        CLEANUP["cleanup()<br/>Remove unreferenced files"]
    end
    
    subgraph "Storage Formats"
        ZIP["ZIP Format<br/>Standard archive"]
        BINARY["Binary Format<br/>Custom packed format"]
        ENCRYPTED["Encrypted Header<br/>Protected metadata"]
    end
    
    DFS --> HEADER
    DFS --> FILES
    DFS --> TEMP
    DFS --> LOAD
    DFS --> SAVE
    DFS --> ADD
    DFS --> CLEANUP
    SAVE --> ZIP
    SAVE --> BINARY
    HEADER --> ENCRYPTED
```

The `DocumentFileSystem` provides an embedded file system within Scrite documents, supporting both legacy binary format and modern ZIP-based storage with optional encryption.

**Sources:** [src/document/documentfilesystem.h:26-88](), [src/document/documentfilesystem.cpp:120-290]()

### Asset Management

The system automatically manages embedded assets through reference counting and cleanup mechanisms:

```mermaid
graph LR
    ASSETS["External Assets<br/>Images, PDFs, etc"]
    DFS_ADD["addFile()/addImage()<br/>Embed with unique paths"]
    INTERNAL["Internal References<br/>Relative paths"]
    AUCTION["auction() Signal<br/>Reference counting"]
    CLEANUP["cleanup()<br/>Remove unreferenced"]
    
    ASSETS --> DFS_ADD
    DFS_ADD --> INTERNAL
    INTERNAL --> AUCTION
    AUCTION --> CLEANUP
```

**Sources:** [src/document/documentfilesystem.cpp:441-500](), [src/document/scritedocument.cpp:157-189]()

## Document Lifecycle Management

### Auto-Save and Backup System

The document system provides comprehensive data protection through auto-save and backup mechanisms:

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| Auto-Save | `m_autoSaveTimer` with configurable intervals | 30-3600 seconds |
| Backup Creation | Timestamped copies in `[Document] Backups/` folder | User-configurable count |
| Crash Recovery | Automatic backup restoration on startup | Transparent to user |
| Collaboration | Multi-user document sharing with conflict resolution | Email-based permissions |

**Sources:** [src/document/scritedocument.cpp:758-786](), [src/document/scritedocument.h:80-140]()

### Modification Tracking

```mermaid
graph TD
    MOD_TRIGGER["Content Modification"]
    MARK_MODIFIED["markAsModified()"]
    AUTO_SAVE_CHECK["Auto-save Enabled?"]
    SCHEDULE_SAVE["Schedule Auto-save"]
    BACKUP_CHECK["Backup Needed?"]
    CREATE_BACKUP["Create Timestamped Backup"]
    UPDATE_UI["Update Window Title"]
    
    MOD_TRIGGER --> MARK_MODIFIED
    MARK_MODIFIED --> AUTO_SAVE_CHECK
    AUTO_SAVE_CHECK -->|Yes| SCHEDULE_SAVE
    MARK_MODIFIED --> BACKUP_CHECK
    BACKUP_CHECK -->|Yes| CREATE_BACKUP
    MARK_MODIFIED --> UPDATE_UI
```

**Sources:** [src/document/scritedocument.cpp:1450-1500](), [src/document/modifiable.h:25-45]()

## Integration Points

The Document System serves as the foundation for other major systems in Scrite:

- **UI Layer**: Provides data models for QML views through `QAbstractListModel` implementations
- **Import/Export**: Exposes document content through standardized interfaces
- **Text Processing**: Supplies content to formatting and rendering engines
- **Search**: Enables full-text search across all document content
- **Collaboration**: Manages multi-user access and synchronization

**Sources:** [src/document/scritedocument.h:298-350](), [src/document/screenplay.cpp:283-450]()

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document/scene.cpp
- src/document/scene.h
- src/document/screenplay.cpp
- src/document/screenplay.h
- src/document/scritedocument.cpp
- src/document/scritedocument.h
- src/document/structure.cpp
- src/document/structure.h

</details>



This document explains the core document architecture of Scrite, including the central `ScriteDocument` class and its dual representation system that manages both visual structure and linear screenplay content. The document model serves as the foundation for all screenplay content management, persistence, and manipulation within the application.

For information about text formatting and rendering, see [Text Processing & Formatting](#5). For details about file storage and management, see [File System](#4.2).

## Overview

The Scrite document model is built around a dual representation system where screenplay content exists simultaneously in two forms: a visual **Structure** for spatial layout and creative organization, and a linear **Screenplay** for traditional script reading and editing. Both representations share the same underlying **Scene** objects, ensuring data consistency while enabling different creative workflows.

## Core Architecture

The document model is centralized through the `ScriteDocument` singleton, which manages all document state, persistence, and coordination between subsystems.

### Document Architecture Diagram

```mermaid
graph TB
    subgraph "ScriteDocument"
        SD[ScriteDocument<br/>Singleton Instance]
        DFS[DocumentFileSystem<br/>Internal Storage]
        PS[PageSetup<br/>Print Configuration]
        CF[ScreenplayFormat<br/>Display Format]
        PF[ScreenplayFormat<br/>Print Format]
    end
    
    subgraph "Dual Representation"
        STRUCT[Structure<br/>Visual Layout]
        SCRIPT[Screenplay<br/>Linear Flow]
    end
    
    subgraph "Content Layer"
        SCENE[Scene<br/>Content Units]
        SE[SceneElement<br/>Paragraphs]
        SH[SceneHeading<br/>Location/Time]
        NOTES[Notes<br/>Annotations]
        ATT[Attachments<br/>Media Files]
    end
    
    subgraph "Visual Elements"
        STEL[StructureElement<br/>Canvas Position]
        CHAR[Character<br/>Character Data]
        STACKS[StructureElementStacks<br/>Grouping System]
    end
    
    subgraph "Linear Elements"
        SPE[ScreenplayElement<br/>Sequential Order]
        BREAKS[Break Elements<br/>Acts/Episodes]
    end
    
    SD --> STRUCT
    SD --> SCRIPT
    SD --> DFS
    SD --> PS
    SD --> CF
    SD --> PF
    
    STRUCT --> STEL
    STRUCT --> CHAR
    STRUCT --> STACKS
    
    SCRIPT --> SPE
    SCRIPT --> BREAKS
    
    STEL --> SCENE
    SPE --> SCENE
    
    SCENE --> SE
    SCENE --> SH
    SCENE --> NOTES
    SCENE --> ATT
```

Sources: [src/document/scritedocument.h:320-653](), [src/document/structure.h:1-1000](), [src/document/screenplay.h:1-700]()

## ScriteDocument: Central Hub

The `ScriteDocument` class serves as the singleton instance that manages the entire document lifecycle. It coordinates between all subsystems and maintains document state.

### Key Responsibilities

| Component | Purpose | Key Properties |
|-----------|---------|----------------|
| Document State | Manages loading, saving, modification tracking | `fileName`, `modified`, `loading` |
| Dual Representations | Coordinates Structure and Screenplay | `structure`, `screenplay` |
| Formatting | Manages display and print formatting | `formatting`, `printFormat` |
| File System | Handles internal file storage | `fileSystem()` |
| Collaboration | Manages multi-user access | `collaborators`, `sessionId` |
| Settings | Document-level configuration | `pageSetup`, `spellCheckIgnoreList` |

### Document Lifecycle Methods

```mermaid
graph LR
    CREATE[createNewScene] --> LOAD[open/load]
    LOAD --> MODIFY[markAsModified]
    MODIFY --> SAVE[save/saveAs]
    SAVE --> EXPORT[exportFile]
    
    RESET[reset] --> LOAD
    IMPORT[importFile] --> LOAD
```

Sources: [src/document/scritedocument.cpp:711-789](), [src/document/scritedocument.h:497-517]()

## Dual Representation System

The most distinctive aspect of Scrite's document model is the dual representation where each scene exists simultaneously in both visual and linear contexts.

### Structure vs Screenplay Relationship

```mermaid
graph TB
    subgraph "Structure (Visual)"
        SE1[StructureElement<br/>x: 100, y: 200]
        SE2[StructureElement<br/>x: 300, y: 150]  
        SE3[StructureElement<br/>x: 500, y: 250]
    end
    
    subgraph "Screenplay (Linear)"
        SPE1[ScreenplayElement<br/>index: 0]
        SPE2[ScreenplayElement<br/>index: 1]
        SPE3[ScreenplayElement<br/>index: 2]
    end
    
    subgraph "Shared Scenes"
        S1[Scene A<br/>Kitchen Scene]
        S2[Scene B<br/>Bedroom Scene]
        S3[Scene C<br/>Garden Scene]
    end
    
    SE1 --> S1
    SE2 --> S2
    SE3 --> S3
    
    SPE1 --> S1
    SPE2 --> S2  
    SPE3 --> S3
```

Sources: [src/document/structure.cpp:48-425](), [src/document/screenplay.cpp:29-444]()

### Structure Class Features

The `Structure` class manages the visual representation with these capabilities:

- **Canvas Layout**: Infinite 2D canvas with `canvasWidth`/`canvasHeight`
- **Element Positioning**: Each `StructureElement` has `x`, `y`, `width`, `height` properties
- **Stacking System**: `StructureElementStacks` for grouping related elements
- **Character Management**: Centralized character database with relationships
- **Visual Annotations**: Notes and annotations tied to canvas positions

### Screenplay Class Features  

The `Screenplay` class provides traditional linear script management:

- **Sequential Elements**: Ordered list of `ScreenplayElement` objects
- **Break Elements**: Act, episode, and interval markers
- **Scene Numbering**: Automatic and manual scene numbering systems
- **Title Page**: Complete title page metadata (author, contact, etc.)
- **Selection System**: Multi-element selection for batch operations

Sources: [src/document/structure.h:34-1000](), [src/document/screenplay.h:283-700]()

## Content Hierarchy

The content hierarchy flows from documents down to individual text paragraphs, with each level adding specific functionality.

### Scene Content Structure

```mermaid
graph TD
    SCENE[Scene<br/>Content Container] --> SH[SceneHeading<br/>Location & Time]
    SCENE --> ELEMENTS[SceneElement List<br/>Paragraph Content]
    SCENE --> META[Scene Metadata]
    
    SH --> LOC_TYPE[locationType<br/>EXT/INT]
    SH --> LOCATION[location<br/>Place Name]  
    SH --> MOMENT[moment<br/>DAY/NIGHT]
    
    ELEMENTS --> ACTION[Action Elements]
    ELEMENTS --> CHAR[Character Elements]
    ELEMENTS --> DIALOGUE[Dialogue Elements]
    ELEMENTS --> PARENT[Parenthetical Elements]
    ELEMENTS --> SHOT[Shot Elements]
    ELEMENTS --> TRANS[Transition Elements]
    
    META --> SYNOPSIS[synopsis]
    META --> COLOR[color]
    META --> GROUPS[groups]
    META --> NOTES[Notes]
    META --> ATT[Attachments]
```

Sources: [src/document/scene.h:308-621](), [src/document/scene.cpp:382-1000]()

### Scene Element Types

Each `SceneElement` represents a paragraph with a specific dramatic function:

| Type | Purpose | Formatting |
|------|---------|------------|
| `Action` | Stage directions, descriptions | Left-aligned, mixed case |
| `Character` | Character names | Centered, uppercase |
| `Dialogue` | Character speech | Left-aligned, mixed case |
| `Parenthetical` | Acting directions | Indented, parentheses |
| `Shot` | Camera directions | Left-aligned, uppercase with colon |
| `Transition` | Scene transitions | Right-aligned, uppercase with colon |
| `Heading` | Scene headings | Left-aligned, uppercase |

Sources: [src/document/scene.h:151-162](), [src/document/scene.cpp:428-470]()

## Character Management

Characters are managed centrally in the `Structure` class, with relationships and metadata tracked across the entire document.

### Character System Architecture

```mermaid
graph TB
    STRUCT[Structure] --> CHAR_LIST[Character List]
    CHAR_LIST --> CHAR[Character]
    
    CHAR --> BASIC[Basic Info<br/>name, type, designation]
    CHAR --> VISUAL[Visual Info<br/>photos, color, description]
    CHAR --> REL[Relationships]
    CHAR --> NOTES[Character Notes]
    CHAR --> ATT[Character Attachments]
    
    REL --> REL_OBJ[Relationship Objects]
    REL_OBJ --> WITH[with: Character*]
    REL_OBJ --> NAME[name: friend/enemy/etc]
    REL_OBJ --> DIR[direction: OfWith/WithOf]
    
    CHAR --> SCENE_USAGE[Scene Usage Tracking]
    SCENE_USAGE --> ELEMENT_MAP[CharacterElementMap]
```

Sources: [src/document/structure.h:368-601](), [src/document/structure.cpp:1133-2000]()

## Element Stacking System

The structure supports a sophisticated stacking system for grouping related elements visually while maintaining their individual identities.

### Stack Management

```mermaid
graph TB
    STACKS[StructureElementStacks<br/>Stack Manager] --> STACK1[StructureElementStack<br/>Stack Instance]
    STACKS --> STACK2[StructureElementStack<br/>Stack Instance]
    
    STACK1 --> LEADER1[Stack Leader<br/>stackLeader=true]
    STACK1 --> MEMBER1[Stack Member<br/>stackLeader=false]
    STACK1 --> MEMBER2[Stack Member<br/>stackLeader=false]
    
    STACK2 --> LEADER2[Stack Leader<br/>stackLeader=true]
    STACK2 --> MEMBER3[Stack Member<br/>stackLeader=false]
    
    subgraph "Shared Properties"
        GEOM[Unified Geometry]
        GROUPS[Shared Groups]
        MOVE[Synchronized Movement]
    end
    
    STACK1 --> GEOM
    STACK2 --> GEOM
```

Sources: [src/document/structure.h:190-301](), [src/document/structure.cpp:443-1008]()

## Persistence and File System

The document model integrates with the `DocumentFileSystem` for managing internal file storage and supporting multimedia content.

### File System Integration

The document model supports:

- **Embedded Files**: Photos, attachments, and media stored within the document
- **Backup System**: Automatic versioning with configurable retention
- **Collaboration**: Session management and multi-user coordination
- **Import/Export**: Integration with various screenplay formats

Sources: [src/document/scritedocument.cpp:1600-2000](), [src/document/documentfilesystem.h:1-200]()

## Thread Safety and Undo System

The document model includes sophisticated undo/redo support with scene-level granularity and thread-safe modification tracking.

### Undo System Architecture

The undo system operates at multiple levels:
- **Scene Level**: `SceneUndoCommand` for individual scene changes
- **Property Level**: `PushObjectPropertyUndoCommand` for object property changes  
- **List Level**: `PushObjectListCommand` for element insertion/removal operations

Sources: [src/document/scene.cpp:58-193](), [src/core/undoredo.h:1-500]()

---

# Page: File System

# File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- misc/annotations_metadata.json
- src/document/documentfilesystem.cpp
- src/document/documentfilesystem.h
- src/quick/items/boundingboxevaluator.cpp
- src/quick/items/boundingboxevaluator.h

</details>



This document covers the DocumentFileSystem component in Scrite, which provides internal file storage and management capabilities within screenplay documents. The DocumentFileSystem acts as a virtual file system that packages multiple files (attachments, images, metadata) into a single document container.

For information about the broader document model and data structures, see [Document Model](#4.1). For details about file attachments in scenes and notes, see [Attachments](#4.3).

## Purpose and Architecture

The `DocumentFileSystem` class implements a virtual file system that manages all files associated with a Scrite document. It provides a unified interface for storing, retrieving, and managing files within the document container, supporting both encrypted and unencrypted storage.

```mermaid
graph TB
    subgraph "DocumentFileSystem Architecture"
        DFS["DocumentFileSystem<br/>Main Controller"]
        TempDir["QTemporaryDir<br/>Internal Storage"]
        Header["QByteArray<br/>Document Header"]
        
        subgraph "File Operations"
            Open["open()"]
            Read["read()"]
            Write["write()"]
            Add["add()"]
            Remove["remove()"]
        end
        
        subgraph "Storage Formats"
            Zip["ZIP Format<br/>(QuaZip)"]
            Binary["Binary Format<br/>(QDataStream)"]
            Encrypted["Encrypted Headers<br/>(SimpleCrypt)"]
        end
        
        subgraph "File Management"
            Cleanup["cleanup()"]
            Auction["auction() signal"]
            Claims["Reference Counting"]
        end
    end
    
    DFS --> TempDir
    DFS --> Header
    DFS --> Open
    DFS --> Read
    DFS --> Write
    DFS --> Add
    DFS --> Remove
    
    DFS --> Zip
    DFS --> Binary
    DFS --> Encrypted
    
    DFS --> Cleanup
    Cleanup --> Auction
    Auction --> Claims
```

Sources: [src/document/documentfilesystem.h:27-88](), [src/document/documentfilesystem.cpp:120-129]()

## Storage Architecture

The DocumentFileSystem uses a temporary directory structure to manage files internally, with different serialization formats for document persistence.

```mermaid
graph LR
    subgraph "Internal Storage"
        TempDir["QTemporaryDir<br/>m_folder"]
        RelPaths["Relative Paths<br/>Virtual Structure"]
        AbsPaths["Absolute Paths<br/>Physical Files"]
    end
    
    subgraph "Serialization"
        ZipFormat["ZipFormat<br/>Scrite Documents"]
        HeaderFile["_header.json<br/>Document Metadata"]
        EncryptedHeader["_header.json_encrypted<br/>Encrypted Metadata"]
        FileData["Packed File Data<br/>QDataStream"]
    end
    
    subgraph "External Interface"
        LoadSave["load() / save()"]
        FileOps["File Operations"]
        PathMgmt["Path Management"]
    end
    
    TempDir --> RelPaths
    RelPaths --> AbsPaths
    
    ZipFormat --> HeaderFile
    ZipFormat --> EncryptedHeader
    ZipFormat --> FileData
    
    LoadSave --> ZipFormat
    FileOps --> TempDir
    PathMgmt --> RelPaths
```

Sources: [src/document/documentfilesystem.cpp:31-53](), [src/document/documentfilesystem.cpp:186-214]()

## File Operations Interface

The DocumentFileSystem provides a comprehensive API for file management operations within the document container.

| Operation | Method | Description |
|-----------|--------|-------------|
| **File Access** | `open(path, mode)` | Opens a file for reading/writing, returns `DocumentFile*` |
| **Data I/O** | `read(path)` | Reads entire file contents as `QByteArray` |
| **Data I/O** | `write(path, bytes)` | Writes data to file path |
| **File Management** | `add(fileName, ns)` | Adds external file to DFS with namespace |
| **File Management** | `duplicate(fileName, ns)` | Creates duplicate of existing DFS file |
| **File Management** | `remove(path)` | Removes file from DFS |
| **Path Operations** | `absolutePath(path, mkpath)` | Converts relative to absolute path |
| **Path Operations** | `relativePath(path)` | Converts absolute to relative path |
| **File Queries** | `exists(path)` | Checks if file exists in DFS |
| **File Queries** | `contains(path)` | Checks if path is within DFS |

Sources: [src/document/documentfilesystem.h:48-70](), [src/document/documentfilesystem.cpp:337-512]()

## Document File Class

The `DocumentFile` class extends `QFile` to provide automatic lifecycle management within the DocumentFileSystem.

```mermaid
graph TB
    subgraph "DocumentFile Lifecycle"
        Create["DocumentFile<br/>Constructor"]
        Register["Register with DFS<br/>d->files.append()"]
        Operations["File Operations<br/>QFile Interface"]
        Close["aboutToClose<br/>Signal"]
        Cleanup["Auto Cleanup<br/>Remove from DFS"]
        Destroy["Destructor"]
    end
    
    Create --> Register
    Register --> Operations
    Operations --> Close
    Close --> Cleanup
    Cleanup --> Destroy
    
    subgraph "DFS Integration"
        FileList["QList<DocumentFile*><br/>d->files"]
        Tracking["File Reference<br/>Tracking"]
        AutoRemoval["Automatic Removal<br/>on Close"]
    end
    
    Register --> FileList
    FileList --> Tracking
    Close --> AutoRemoval
```

Sources: [src/document/documentfilesystem.h:90-102](), [src/document/documentfilesystem.cpp:683-706]()

## Save and Load Operations

The DocumentFileSystem supports multiple storage formats and save modes for different use cases.

### Storage Formats

```mermaid
graph TB
    subgraph "Format Detection"
        LoadFile["load(fileName)"]
        CheckMarker["Check File Marker<br/>DocumentFileSystemMaker"]
        ScriteFormat["ScriteFormat<br/>Binary Stream"]
        ZipFormat["ZipFormat<br/>ZIP Container"]
        UnknownFormat["UnknownFormat<br/>Error State"]
    end
    
    LoadFile --> CheckMarker
    CheckMarker -->|"Marker Found"| ScriteFormat
    CheckMarker -->|"No Marker"| ZipFormat
    CheckMarker -->|"Invalid"| UnknownFormat
    
    subgraph "ZIP Format Details"
        ZipExtract["doUnzip()<br/>Extract Files"]
        HeaderCheck["Check Headers<br/>Normal vs Encrypted"]
        HeaderNormal["_header.json<br/>Plain Text"]
        HeaderEncrypted["_header.json_encrypted<br/>SimpleCrypt"]
    end
    
    ZipFormat --> ZipExtract
    ZipExtract --> HeaderCheck
    HeaderCheck --> HeaderNormal
    HeaderCheck --> HeaderEncrypted
```

Sources: [src/document/documentfilesystem.cpp:154-215](), [src/document/documentfilesystem.cpp:55-57]()

### Save Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `BlockingSaveMode` | Synchronous save operation | User-initiated saves |
| `NonBlockingSaveMode` | Asynchronous save with signals | Auto-save functionality |

The non-blocking save uses `QtConcurrent::run` with a `QFutureWatcher` to perform save operations on a background thread, emitting `saveStarted()` and `saveFinished(bool)` signals.

Sources: [src/document/documentfilesystem.cpp:257-325](), [src/document/documentfilesystem.cpp:669-678]()

## File Cleanup System

The DocumentFileSystem includes an automatic cleanup mechanism to remove unreferenced files through an auction-based reference counting system.

```mermaid
graph LR
    subgraph "Cleanup Process"
        Trigger["cleanup()"]
        Iterate["Iterate All Files<br/>d->filePaths()"]
        Auction["emit auction(path, &claims)"]
        CheckClaims["claims == 0?"]
        RemoveFile["remove(path)"]
    end
    
    Trigger --> Iterate
    Iterate --> Auction
    Auction --> CheckClaims
    CheckClaims -->|"Yes"| RemoveFile
    CheckClaims -->|"No"| Iterate
    
    subgraph "Reference System"
        Components["Document Components"]
        ClaimFiles["Connect to auction()"]
        IncrementClaims["Increment claims counter"]
        KeepFile["File Retained"]
    end
    
    Auction --> ClaimFiles
    ClaimFiles --> IncrementClaims
    IncrementClaims --> KeepFile
    KeepFile --> CheckClaims
```

Sources: [src/document/documentfilesystem.cpp:604-613](), [src/document/documentfilesystem.h:72]()

## Image Processing Capabilities

The DocumentFileSystem provides specialized support for image files with automatic scaling and format conversion.

```mermaid
graph TB
    subgraph "Image Operations"
        AddImageFile["addImage(srcFile, dstPath)"]
        AddImageData["addImage(srcImage, dstPath)"]
        ScaleImage["Scale to Size<br/>Qt::KeepAspectRatio"]
        SaveImage["Save as PNG/format"]
        SetPermissions["Set File Permissions"]
        ReturnPath["Return Relative Path"]
    end
    
    AddImageFile --> AddImageData
    AddImageData --> ScaleImage
    ScaleImage --> SaveImage
    SaveImage --> SetPermissions
    SetPermissions --> ReturnPath
    
    subgraph "Image Processing"
        LoadQImage["QImage(srcFile)"]
        CheckScale["scaleTo.isEmpty()?"]
        ApplyScale["scaled()<br/>SmoothTransformation"]
        DetectFormat["QFileInfo.suffix()"]
        SaveFormat["image.save(path, format)"]
    end
    
    AddImageFile --> LoadQImage
    LoadQImage --> CheckScale
    CheckScale -->|"No"| ApplyScale
    CheckScale -->|"Yes"| DetectFormat
    ApplyScale --> DetectFormat
    DetectFormat --> SaveFormat
```

Sources: [src/document/documentfilesystem.cpp:551-602](), [src/document/documentfilesystem.cpp:405-416]()

---

# Page: Attachments

# Attachments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document/attachments.cpp
- src/document/attachments.h

</details>



The Attachments system provides comprehensive file attachment capabilities for Scrite documents, allowing users to associate media files and documents with scenes and notes. The system handles file storage, type classification, drag-and-drop operations, and user interface integration.

For information about the underlying file storage mechanism, see [File System](#4.2). For details about the document structure that contains attachments, see [Document Model](#4.1).

## System Architecture

The Attachments system consists of three primary components that work together to provide file attachment functionality:

```mermaid
graph TB
    subgraph "User Interface Layer"
        DropArea["AttachmentsDropArea<br/>QML Drag-Drop Component"]
        UIModel["QObjectListModel Interface<br/>QML Data Binding"]
    end
    
    subgraph "Core Attachment System"
        AttachmentClass["Attachment<br/>Single File Wrapper"]
        AttachmentsClass["Attachments<br/>Collection Manager"]
        TypeSystem["Type Classification<br/>Photo/Video/Audio/Document"]
    end
    
    subgraph "Storage Integration"
        DFS["DocumentFileSystem<br/>Internal Storage"]
        MimeDB["QMimeDatabase<br/>File Type Detection"]
        FileOps["File Operations<br/>Copy/Remove/Access"]
    end
    
    subgraph "Document Integration"
        ScriteDoc["ScriteDocument<br/>Central Document"]
        Scenes["Scene Objects"]
        Notes["Notes Objects"]
    end
    
    DropArea --> AttachmentsClass
    UIModel --> AttachmentsClass
    AttachmentsClass --> AttachmentClass
    AttachmentClass --> TypeSystem
    AttachmentClass --> DFS
    AttachmentsClass --> DFS
    TypeSystem --> MimeDB
    DFS --> FileOps
    ScriteDoc --> DFS
    Scenes --> AttachmentsClass
    Notes --> AttachmentsClass
    
    style AttachmentClass fill:#e1f5fe
    style AttachmentsClass fill:#f3e5f5
    style DropArea fill:#e8f5e8
```

**Core Components Architecture**

Sources: [src/document/attachments.h:27-114](), [src/document/attachments.h:116-193](), [src/document/attachments.h:195-268]()

## Attachment Class

The `Attachment` class represents a single file attachment with comprehensive metadata and file management capabilities:

```mermaid
graph LR
    subgraph "Attachment Properties"
        Type["type: Type<br/>(Photo/Video/Audio/Document)"]
        Title["title: QString<br/>Display Name"]
        FilePath["filePath: QString<br/>Internal Storage Path"]
        OriginalName["originalFileName: QString<br/>Original File Name"]
        MimeType["mimeType: QString<br/>MIME Type String"]
        Featured["featured: bool<br/>Highlight Flag"]
        UserData["userData: QJsonObject<br/>Custom Metadata"]
    end
    
    subgraph "File Operations"
        OpenAnon["openAttachmentAnonymously()<br/>Safe External Access"]
        OpenPlace["openAttachmentInPlace()<br/>Direct File Access"]
        RemoveFile["removeAttachedFile()<br/>Delete from Storage"]
        IsValid["isValid()<br/>Validation Check"]
    end
    
    subgraph "Storage Integration"
        DFSIntegration["DocumentFileSystem<br/>Integration"]
        FileSource["fileSource: QUrl<br/>QML Image Source"]
        AnonPath["Anonymous Temp Path<br/>Security Layer"]
    end
    
    Type --> OpenAnon
    FilePath --> DFSIntegration
    FilePath --> FileSource
    OriginalName --> AnonPath
    Featured --> UserData
    
    style Type fill:#fff3e0
    style FilePath fill:#e8f5e8
    style OpenAnon fill:#f3e5f5
```

**Attachment Properties and Operations**

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `type` | `Attachment::Type` | File classification (Photo, Video, Audio, Document) |
| `title` | `QString` | Display name for the attachment |
| `filePath` | `QString` | Internal storage path within DocumentFileSystem |
| `originalFileName` | `QString` | Original filename when imported |
| `mimeType` | `QString` | MIME type for proper handling |
| `featured` | `bool` | Whether this attachment is featured/highlighted |
| `fileSource` | `QUrl` | URL for QML Image component usage |

### File Access Methods

The system provides two methods for opening attachments with different security models:

- `openAttachmentAnonymously()` - Copies file to temporary location with original filename for safe external access [src/document/attachments.cpp:107-143]()
- `openAttachmentInPlace()` - Opens file directly from internal storage location [src/document/attachments.cpp:145-151]()

Sources: [src/document/attachments.h:39-82](), [src/document/attachments.cpp:56-78](), [src/document/attachments.cpp:107-151]()

## Attachments Collection

The `Attachments` class manages collections of attachment objects with filtering, validation, and model functionality:

```mermaid
graph TB
    subgraph "Collection Management"
        QObjectListModel["QObjectListModel<Attachment*><br/>Base Class"]
        IncludeAttachment["includeAttachment()<br/>Add File Method"]
        RemoveAttachment["removeAttachment()<br/>Delete Method"]
        AttachmentCount["attachmentCount<br/>Property"]
    end
    
    subgraph "Type Filtering System"
        AllowedType["AllowedType Enum<br/>Filter Configuration"]
        PhotosOnly["PhotosOnly = 1"]
        VideosOnly["VideosOnly = 2"] 
        AudioOnly["AudioOnly = 4"]
        MediaOnly["MediaOnly = 7"]
        NoMedia["NoMedia = 8"]
        DocumentsOfAnyType["DocumentsOfAnyType = 15"]
    end
    
    subgraph "Featured Attachment System"
        FeaturedAttachment["featuredAttachment<br/>Property"]
        EvaluateFeatured["evaluateFeaturedAttachment()<br/>Auto Selection"]
        FeaturedTimer["QTimer<br/>Deferred Evaluation"]
    end
    
    subgraph "File Operations"
        CanAllow["canAllow()<br/>Static Validation"]
        MimeTypeFor["mimeTypeFor()<br/>Static Detection"]
        NameFilters["nameFilters<br/>File Dialog Filters"]
    end
    
    QObjectListModel --> IncludeAttachment
    IncludeAttachment --> CanAllow
    CanAllow --> AllowedType
    AllowedType --> PhotosOnly
    AllowedType --> VideosOnly
    AllowedType --> AudioOnly
    FeaturedAttachment --> EvaluateFeatured
    EvaluateFeatured --> FeaturedTimer
    CanAllow --> MimeTypeFor
    AllowedType --> NameFilters
    
    style AllowedType fill:#e1f5fe
    style FeaturedAttachment fill:#f3e5f5
    style CanAllow fill:#e8f5e8
```

**Attachments Collection Architecture**

### Type Filtering System

The `AllowedType` enum provides flexible filtering for different attachment scenarios:

| Type | Value | Description |
|------|-------|-------------|
| `PhotosOnly` | 1 | Only image files (jpg, png, bmp, etc.) |
| `VideosOnly` | 2 | Only video files (mp4, mov, avi, etc.) |
| `AudioOnly` | 4 | Only audio files (mp3, wav, m4a, etc.) |
| `MediaOnly` | 7 | Photos, videos, and audio combined |
| `NoMedia` | 8 | Documents only, no media files |
| `DocumentsOfAnyType` | 15 | All supported file types |

### Featured Attachment Logic

The system automatically manages a "featured attachment" which represents the primary or most important attachment in a collection. The selection follows this priority:

1. Most recently added attachment marked as `featured = true`
2. If no attachment is explicitly featured, no featured attachment is set
3. Evaluation is deferred using a `QTimer` for performance [src/document/attachments.cpp:517-528]()

Sources: [src/document/attachments.h:116-193](), [src/document/attachments.cpp:267-277](), [src/document/attachments.cpp:279-334]()

## File Type Classification

The system automatically classifies files into four categories based on file extensions:

```mermaid
graph LR
    subgraph "File Extension Detection"
        InputFile["Input File<br/>QFileInfo"]
        DetermineType["Attachment::determineType()<br/>Static Method"]
        SupportedExtensions["supportedExtensions()<br/>Static Helper"]
    end
    
    subgraph "Classification Results"
        Photo["Photo Type<br/>jpg, png, bmp, jpeg, svg"]
        Video["Video Type<br/>mp4, mov, avi, wmv, m4v"]
        Audio["Audio Type<br/>mp3, wav, m4a, ogg, flac"]
        Document["Document Type<br/>pdf, txt, docx, scrite, fdx"]
    end
    
    subgraph "Integration Points"
        MimeDatabase["QMimeDatabase<br/>MIME Type Detection"]
        AttachmentType["Attachment.type<br/>Property Assignment"]
        UIHandling["UI Component<br/>Type-Specific Handling"]
    end
    
    InputFile --> DetermineType
    DetermineType --> SupportedExtensions
    SupportedExtensions --> Photo
    SupportedExtensions --> Video
    SupportedExtensions --> Audio
    SupportedExtensions --> Document
    InputFile --> MimeDatabase
    DetermineType --> AttachmentType
    AttachmentType --> UIHandling
    
    style DetermineType fill:#e1f5fe
    style SupportedExtensions fill:#f3e5f5
    style MimeDatabase fill:#e8f5e8
```

**File Type Classification System**

### Supported File Extensions

The classification system recognizes these file types:

**Photo Files**: `jpg`, `bmp`, `png`, `jpeg`, `svg`
**Video Files**: `mp4`, `mov`, `avi`, `wmv`, `m4v`, `mpg`, `mpeg`  
**Audio Files**: `mp3`, `wav`, `m4a`, `ogg`, `flac`, `aiff`, `au`
**Document Files**: `pdf`, `txt`, `zip`, `docx`, `xlsx`, `doc`, `xls`, `ppt`, `pptx`, `odt`, `odp`, `ods`, `ics`, `ical`, `scrite`, `fdx`, `xml`

The `determineType()` method performs case-insensitive extension matching and defaults to `Document` type for unrecognized extensions.

Sources: [src/document/attachments.cpp:29-54](), [src/document/attachments.cpp:236-254]()

## Drag-and-Drop Interface

The `AttachmentsDropArea` QML component provides sophisticated drag-and-drop functionality with real-time validation:

```mermaid
graph TB
    subgraph "QML Component Interface"
        DropArea["AttachmentsDropArea<br/>QQuickItem"]
        Target["target: Attachments<br/>Destination Collection"]
        AllowedType["allowedType: int<br/>Type Filter"]
        AllowedExtensions["allowedExtensions: QStringList<br/>Extension Filter"]
        AllowMultiple["allowMultiple: bool<br/>Multi-file Support"]
    end
    
    subgraph "Drag Event Handling"
        DragEnter["dragEnterEvent()<br/>Initial Validation"]
        DragMove["dragMoveEvent()<br/>Continuous Tracking"]
        DragLeave["dragLeaveEvent()<br/>Cleanup"]
        DropEvent["dropEvent()<br/>File Processing"]
    end
    
    subgraph "Real-time Feedback"
        Active["active: bool<br/>Drop State"]
        Attachment["attachment: Attachment<br/>Preview Object"]
        Mouse["mouse: QPointF<br/>Cursor Position"]
        DropUrls["dropUrls: QList<QUrl><br/>File List"]
    end
    
    subgraph "Drop Processing"
        AllowDrop["allowDrop()<br/>Permission Method"]
        DenyDrop["denyDrop()<br/>Rejection Method"]
        PrepareAttachment["prepareAttachmentFromMimeData()<br/>Validation Logic"]
        DroppedSignal["dropped()<br/>QML Signal"]
    end
    
    Target --> DropEvent
    AllowedType --> PrepareAttachment
    AllowedExtensions --> PrepareAttachment
    DragEnter --> PrepareAttachment
    PrepareAttachment --> Attachment
    PrepareAttachment --> DropUrls
    DropEvent --> AllowDrop
    DropEvent --> DroppedSignal
    DroppedSignal --> AllowDrop
    
    style DropArea fill:#e1f5fe
    style PrepareAttachment fill:#f3e5f5
    style DroppedSignal fill:#e8f5e8
```

**Drag-and-Drop Component Architecture**

### Real-time Validation

The drop area performs comprehensive validation during drag operations:

1. **File Existence**: Checks if dragged URLs point to readable files
2. **Type Filtering**: Validates against `allowedType` constraints  
3. **Extension Filtering**: Matches against `allowedExtensions` list
4. **MIME Type Validation**: Ensures valid MIME type detection
5. **Multiple File Handling**: Respects `allowMultiple` setting

### Preview System

During drag operations, the component creates a temporary `Attachment` object for preview purposes:
- Single file: Shows filename as title
- Multiple files: Shows "filename and N more files" format
- Preview object has `removeFileOnDelete = false` to prevent premature deletion

Sources: [src/document/attachments.h:195-268](), [src/document/attachments.cpp:542-752](), [src/document/attachments.cpp:699-752]()

## Storage Integration

The Attachments system integrates tightly with Scrite's internal file storage mechanism:

```mermaid
graph LR
    subgraph "External Files"
        UserFile["User's File<br/>External Location"]
        TempFile["Temporary File<br/>Anonymous Access"]
    end
    
    subgraph "Attachment Processing"
        IncludeAttachment["includeAttachment()<br/>Import Method"]
        FileValidation["File Validation<br/>Exists & Readable"]
        TypeDetection["Type Detection<br/>Extension & MIME"]
    end
    
    subgraph "DocumentFileSystem Integration"
        DFSAdd["dfs.add()<br/>Copy to Internal Storage"]
        AttachmentsNamespace["'attachments' Namespace<br/>Logical Grouping"]
        InternalPath["Internal File Path<br/>Document-Relative"]
        AbsolutePath["dfs.absolutePath()<br/>System Path Resolution"]
    end
    
    subgraph "File Lifecycle"
        Auction["dfs.auction()<br/>Reference Counting"]
        RemoveFile["removeAttachedFile()<br/>Cleanup"]
        DeleteOnDestroy["Remove on Attachment Delete<br/>Orphan Prevention"]
    end
    
    UserFile --> IncludeAttachment
    IncludeAttachment --> FileValidation
    FileValidation --> TypeDetection
    TypeDetection --> DFSAdd
    DFSAdd --> AttachmentsNamespace
    AttachmentsNamespace --> InternalPath
    InternalPath --> AbsolutePath
    AbsolutePath --> TempFile
    InternalPath --> Auction
    Auction --> RemoveFile
    RemoveFile --> DeleteOnDestroy
    
    style DFSAdd fill:#e1f5fe
    style Auction fill:#f3e5f5
    style AttachmentsNamespace fill:#e8f5e8
```

**Storage Integration Architecture**

### File Import Process

When including an attachment, the system follows this workflow:

1. **Validation**: Check file existence and readability [src/document/attachments.cpp:348-350]()
2. **Type Checking**: Validate against allowed types [src/document/attachments.cpp:352-353]()
3. **MIME Detection**: Determine file MIME type [src/document/attachments.cpp:355-357]()
4. **Storage**: Copy to DocumentFileSystem under `attachments` namespace [src/document/attachments.cpp:359-363]()
5. **Metadata**: Create Attachment object with proper metadata [src/document/attachments.cpp:365-371]()

### Reference Counting

The system participates in DocumentFileSystem's reference counting mechanism:
- `onDfsAuction()` method responds to file reference audits [src/document/attachments.cpp:211-215]()
- Prevents removal of files that are still referenced by attachments
- Automatic cleanup when attachments are destroyed

Sources: [src/document/attachments.cpp:343-374](), [src/document/attachments.cpp:194-209](), [src/document/attachments.cpp:211-215]()

## Serialization

The Attachments system supports complete serialization for document persistence:

```mermaid
graph TB
    subgraph "Attachment Serialization"
        AttachmentObject["Attachment Object<br/>Runtime State"]
        SerializeToJson["serializeToJson()<br/>Export Method"]
        DeserializeFromJson["deserializeFromJson()<br/>Import Method"]
        AttachmentJson["JSON Object<br/>Persistent State"]
    end
    
    subgraph "JSON Structure"
        FilePath["#filePath<br/>Internal Storage Path"]
        MimeType["#mimeType<br/>MIME Type String"]
        OriginalFileName["#originalFileName<br/>Original Name"]
        AdditionalProps["title, featured, userData<br/>QObjectSerializer"]
    end
    
    subgraph "Attachments Collection"
        AttachmentsObject["Attachments Collection<br/>Runtime State"]
        CollectionSerialize["serializeToJson()<br/>Collection Export"]
        CollectionDeserialize["deserializeFromJson()<br/>Collection Import"]
        AttachmentsArray["JSON Array<br/>#data Property"]
    end
    
    subgraph "Document Integration"
        QObjectSerializer["QObjectSerializer<br/>Framework Integration"]
        DocumentSave["Document Save<br/>Persistence"]
        DocumentLoad["Document Load<br/>Restoration"]
    end
    
    AttachmentObject --> SerializeToJson
    SerializeToJson --> FilePath
    SerializeToJson --> MimeType
    SerializeToJson --> OriginalFileName
    AttachmentJson --> DeserializeFromJson
    DeserializeFromJson --> AttachmentObject
    
    AttachmentsObject --> CollectionSerialize
    CollectionSerialize --> AttachmentsArray
    AttachmentsArray --> CollectionDeserialize
    CollectionDeserialize --> AttachmentsObject
    
    SerializeToJson --> QObjectSerializer
    QObjectSerializer --> DocumentSave
    DocumentLoad --> QObjectSerializer
    
    style SerializeToJson fill:#e1f5fe
    style QObjectSerializer fill:#f3e5f5
    style AttachmentsArray fill:#e8f5e8
```

**Serialization System Architecture**

### Attachment JSON Format

Individual attachments serialize core file metadata:
```json
{
  "#filePath": "attachments/image_001.jpg",
  "#mimeType": "image/jpeg", 
  "#originalFileName": "photo.jpg"
}
```

Additional properties (`title`, `featured`, `userData`) are handled by the `QObjectSerializer` framework automatically.

### Collection JSON Format

Attachment collections serialize as arrays:
```json
{
  "#data": [ /* array of attachment objects */ ]
}
```

### Deserialization Process

During document loading, the system:

1. **Creates Objects**: Instantiate new `Attachment` objects [src/document/attachments.cpp:429-430]()
2. **Validates Files**: Check if referenced files exist in DocumentFileSystem [src/document/attachments.cpp:232-233]()
3. **Determines Types**: Re-classify files based on current file information [src/document/attachments.cpp:233]()
4. **Validates Objects**: Remove invalid attachments that fail validation [src/document/attachments.cpp:430-434]()

Sources: [src/document/attachments.cpp:217-234](), [src/document/attachments.cpp:401-437](), [src/document/attachments.h:85-87](), [src/document/attachments.h:174-176]()

---

# Page: Notes and Notebook

# Notes and Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/document/notebookmodel.cpp
- src/document/notebookmodel.h
- src/document/notes.cpp
- src/document/notes.h

</details>



The Notes and Notebook system provides comprehensive note-taking and organization capabilities throughout Scrite screenplay documents. This system enables users to attach notes to various document elements like scenes, characters, story structure, and screenplay breaks, while providing a unified interface for browsing and managing all notes hierarchically.

For information about file attachments within notes, see [Attachments](#4.3). For details about the broader document model architecture, see [Document Model](#4.1).

## Core Note Architecture

The system is built around two primary classes: `Note` for individual notes and `Notes` for note collections. Each note can be owned by different document elements and supports multiple content types.

### Note Types and Content

The `Note` class supports three distinct types defined in [src/document/notes.h:57-58]():

- **TextNoteType**: Basic text content stored as string or rich text delta
- **FormNoteType**: Structured data using forms with questions and answers  
- **CheckListNoteType**: Interactive checklists with checkable items

```mermaid
graph TB
    subgraph "Note Content Types"
        TextNote["TextNoteType<br/>Plain/Rich Text"]
        FormNote["FormNoteType<br/>Structured Forms"]
        CheckNote["CheckListNoteType<br/>Interactive Lists"]
    end
    
    subgraph "Note Properties"
        ID["id: QString<br/>Unique Identifier"]
        Title["title: QString<br/>Note Title"]
        Content["content: QJsonValue<br/>Note Content"]
        Color["color: QColor<br/>Visual Color"]
        Attachments["attachments: Attachments*<br/>File Attachments"]
    end
    
    subgraph "Form Integration"
        FormID["formId: QString<br/>Form Template ID"]
        FormData["formData: QJsonObject<br/>Form Responses"]
        Form["form: Form*<br/>Form Definition"]
    end
    
    TextNote --> ID
    FormNote --> ID
    CheckNote --> ID
    
    FormNote --> FormID
    FormNote --> FormData
    FormNote --> Form
```

**Note Class Structure**
Sources: [src/document/notes.h:36-143](), [src/document/notes.cpp:39-479]()

### Notes Collections and Ownership

The `Notes` class manages collections of notes and determines ownership context through its parent object type, as implemented in [src/document/notes.cpp:559-594]():

```mermaid
graph TB
    subgraph "Notes Ownership Types"
        Structure["StructureOwner<br/>Story Notes"]
        Scene["SceneOwner<br/>Scene Notes"] 
        Break["BreakOwner<br/>Act/Episode Notes"]
        Character["CharacterOwner<br/>Character Notes"]
        Relationship["RelationshipOwner<br/>Relationship Notes"]
        Location["LocationOwner<br/>Location Notes"]
        Other["OtherOwner<br/>Generic Notes"]
    end
    
    subgraph "Notes Properties"
        OwnerType["ownerType: OwnerType<br/>Context Determination"]
        NoteCount["noteCount: int<br/>Collection Size"]
        CompatibleFormType["compatibleFormType: int<br/>Form Compatibility"]
        NotesColor["color: QColor<br/>Inherited Color"]
    end
    
    Structure --> OwnerType
    Scene --> OwnerType  
    Break --> OwnerType
    Character --> OwnerType
    
    OwnerType --> CompatibleFormType
```

**Notes Ownership and Context**
Sources: [src/document/notes.h:160-170](), [src/document/notes.cpp:603-686]()

## Notebook Hierarchical Organization

The `NotebookModel` class provides a hierarchical tree structure for organizing and accessing all notes within a document. It presents notes grouped by context and supports real-time synchronization with document changes.

### Model Structure and Categories

The notebook organizes content into distinct categories as defined in [src/document/notebookmodel.h:56-64]():

```mermaid
graph TB
    subgraph "NotebookModel Categories"
        Bookmarks["BookmarksCategory<br/>User Bookmarks"]
        Story["Story Notes<br/>Structure Notes"]
        Screenplay["ScreenplayCategory<br/>Linear Content"]
        UnusedScenes["UnusedScenesCategory<br/>Structure Elements"]
        Characters["CharactersCategory<br/>Character Notes"]
    end
    
    subgraph "Item Types"
        CategoryType["CategoryType<br/>Group Headers"]
        EpisodeBreak["EpisodeBreakType<br/>Episode Breaks"]
        ActBreak["ActBreakType<br/>Act Breaks"] 
        NotesType["NotesType<br/>Notes Collections"]
        NoteType["NoteType<br/>Individual Notes"]
    end
    
    subgraph "Model Data Roles"
        TitleRole["TitleRole<br/>Display Text"]
        IdRole["IdRole<br/>Unique ID"]
        TypeRole["TypeRole<br/>Item Type"]
        ObjectRole["ObjectRole<br/>Source Object"]
    end
    
    Bookmarks --> CategoryType
    Story --> NotesType
    Screenplay --> EpisodeBreak
    Screenplay --> ActBreak
    Characters --> NotesType
    
    NotesType --> NoteType
```

**Notebook Model Organization**
Sources: [src/document/notebookmodel.h:47-74](), [src/document/notebookmodel.cpp:146-317]()

### Synchronization and Updates

The model uses timer-based synchronization to handle document changes efficiently, as implemented in [src/document/notebookmodel.cpp:151-161]():

- `m_syncScenesTimer`: Updates scene-related notes when screenplay or structure changes
- `m_syncCharactersTimer`: Updates character notes when character list changes  
- Real-time updates for bookmarks and other dynamic content

## Story Node Hierarchy

The notebook creates a hierarchical representation of the screenplay structure through the `StoryNode` system, organizing content by episodes, acts, and scenes:

```mermaid
graph TB
    subgraph "StoryNode Hierarchy"
        Root["StoryNode Root"]
        ScreenplayNode["Screenplay Node<br/>Linear Structure"]
        StructureNode["Structure Node<br/>Unused Scenes"]
        
        Episode1["Episode Node<br/>Episode 1"]
        Episode2["Episode Node<br/>Episode 2"]
        
        Act1["Act Node<br/>Act 1"]
        Act2["Act Node<br/>Act 2"]
        
        Scene1["Scene Node<br/>Scene 1"]
        Scene2["Scene Node<br/>Scene 2"]
        UnusedScene["Unused Scene Node<br/>Orphaned Scene"]
    end
    
    Root --> ScreenplayNode
    Root --> StructureNode
    
    ScreenplayNode --> Episode1
    ScreenplayNode --> Episode2
    
    Episode1 --> Act1
    Episode2 --> Act2
    
    Act1 --> Scene1
    Act2 --> Scene2
    
    StructureNode --> UnusedScene
```

**Story Hierarchy Construction**
Sources: [src/document/notebookmodel.cpp:123-144](), [src/document/notebookmodel.cpp:810-899]()

## Bookmarking System

The `BookmarkedNotes` class provides quick access to frequently used notes, characters, and note collections through a bookmarking system.

### Bookmark Management

The bookmarking system supports three types of objects as defined in [src/document/notebookmodel.cpp:918-951]():

- **Notes collections**: Complete note sets attached to scenes, characters, etc.
- **Individual Note objects**: Specific notes marked for quick access
- **Character objects**: Character definitions for easy reference

```mermaid
graph LR
    subgraph "Bookmarkable Objects"
        NotesObj["Notes Objects<br/>Complete Collections"]
        NoteObj["Note Objects<br/>Individual Notes"] 
        CharObj["Character Objects<br/>Character Profiles"]
    end
    
    subgraph "BookmarkedNotes Model"
        BookmarkList["QObjectListModel<br/>Bookmarked Items"]
        TitleData["TitleRole<br/>Display Title"]
        SummaryData["SummaryRole<br/>Content Summary"]
        ObjectData["ObjectRole<br/>Source Object"]
    end
    
    subgraph "Persistence"
        ScriteDoc["ScriteDocument<br/>bookmarkedNotes: QJsonArray"]
        TypeID["Object Type + ID<br/>Serialization"]
    end
    
    NotesObj --> BookmarkList
    NoteObj --> BookmarkList
    CharObj --> BookmarkList
    
    BookmarkList --> TitleData
    BookmarkList --> SummaryData
    BookmarkList --> ObjectData
    
    BookmarkList --> ScriteDoc
    ScriteDoc --> TypeID
```

**Bookmark System Architecture**
Sources: [src/document/notebookmodel.h:123-160](), [src/document/notebookmodel.cpp:903-1144]()

## Form Integration

Notes support structured data entry through integration with the Form system. Form notes use templates to provide consistent data collection across different contexts.

### Form Note Types

Different note owners support specific form types as determined in [src/document/notes.cpp:557-594]():

| Owner Type | Compatible Form Type | Purpose |
|------------|---------------------|---------|
| StructureOwner | StoryForm | Story development notes |
| SceneOwner | SceneForm | Scene-specific structured data |
| BreakOwner | SceneForm | Episode/Act break information |
| CharacterOwner | CharacterForm | Character development sheets |
| RelationshipOwner | RelationshipForm | Character relationship data |
| LocationOwner | LocationForm | Location details |

### Form Data Management

Form notes store responses in a `QJsonObject` and support validation through the form definition, as implemented in [src/document/notes.cpp:186-226]().

**Form Integration Details**
Sources: [src/document/notes.h:83-97](), [src/document/notes.cpp:90-136](), [src/document/notes.cpp:202-226]()

## Text Export and Rendering

The notes system provides comprehensive text export capabilities for generating reports and documents. Both `Note` and `Notes` classes implement write methods for text cursor output.

### Export Options

Notes support configurable export through `WriteOptions` structures:

- **Note WriteOptions**: Title inclusion, heading levels, summary display, form answer hints
- **Notes WriteOptions**: Content type filtering (text, form, checklist notes)

The export system handles different note types with appropriate formatting, including form question/answer pairs and interactive checklists with visual indicators.

**Export Implementation**
Sources: [src/document/notes.h:110-119](), [src/document/notes.h:239-246](), [src/document/notes.cpp:269-437](), [src/document/notes.cpp:898-912]()

---

# Page: Text Processing & Formatting

# Text Processing & Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/reportconfigurationdialog/editor_MultipleEpisodeSelector.qml
- scrite_icons.qrc
- src/document/formatting.cpp
- src/document/formatting.h
- src/document/screenplaytextdocument.cpp
- src/document/screenplaytextdocument.h
- src/document/transliteration.cpp
- src/document/transliteration.h
- src/interfaces/abstractscreenplaysubsetreport.cpp
- src/interfaces/abstractscreenplaysubsetreport.h
- src/interfaces/abstracttextdocumentexporter.cpp
- src/interfaces/abstracttextdocumentexporter.h

</details>



The Text Processing & Formatting system in Scrite handles the conversion of screenplay content into properly formatted, paginated documents suitable for display, printing, and export. This system manages typography, layout, multi-language support, and document generation across various output formats.

This page provides an overview of the text processing architecture. For detailed information about specific subsystems, see:
- [Formatting System](#5.1) - Core formatting classes and screenplay element styling
- [Text Document Generation](#5.2) - Document rendering and pagination engine  
- [Spell Checking](#5.3) - Integrated spell checking services

## Architecture Overview

The text processing system consists of three main layers: formatting configuration, document generation, and multi-language support.

**Text Processing Architecture**
```mermaid
graph TB
    subgraph "Content Layer"
        SCENE[Scene]
        SCREENPLAY[Screenplay] 
        ELEMENT[SceneElement]
    end
    
    subgraph "Formatting Layer"
        SEF[SceneElementFormat]
        SF[ScreenplayFormat]
        SPL[ScreenplayPageLayout]
        TF[TextFormat]
    end
    
    subgraph "Generation Layer"
        STD[ScreenplayTextDocument]
        QTDOC[QTextDocument]
        INJECTION[InjectionInterface]
    end
    
    subgraph "Language Layer"
        TE[TransliterationEngine]
        TRANS[Transliterator]
        FONTS[Font Management]
    end
    
    subgraph "Output Layer"
        REPORTS[Report Generators]
        EXPORTERS[Document Exporters]
        PRINT[Print System]
    end
    
    SCENE --> SEF
    SCREENPLAY --> SF
    ELEMENT --> SEF
    
    SEF --> STD
    SF --> STD
    SPL --> STD
    TF --> STD
    
    STD --> QTDOC
    INJECTION --> STD
    
    TE --> SF
    TRANS --> STD
    FONTS --> SF
    
    STD --> REPORTS
    STD --> EXPORTERS
    QTDOC --> PRINT
```

Sources: [src/document/formatting.h:35-453](), [src/document/screenplaytextdocument.h:68-387](), [src/document/transliteration.h:41-315]()

## Core Components

### Formatting Classes

The formatting system provides hierarchical style configuration for screenplay elements:

- **`ScreenplayFormat`** - Central formatting coordinator managing element formats, fonts, and page layout
- **`SceneElementFormat`** - Individual formatting rules for each screenplay element type (Action, Character, Dialogue, etc.)
- **`ScreenplayPageLayout`** - Page dimensions, margins, and layout calculations
- **`TextFormat`** - Basic text formatting properties (bold, italic, colors)

**Formatting Class Relationships**
```mermaid
graph TB
    SF[ScreenplayFormat] --> SEF1[SceneElementFormat Action]
    SF --> SEF2[SceneElementFormat Character] 
    SF --> SEF3[SceneElementFormat Dialogue]
    SF --> SEF4[SceneElementFormat Parenthetical]
    SF --> SEF5[SceneElementFormat Shot]
    SF --> SEF6[SceneElementFormat Transition]
    SF --> SEF7[SceneElementFormat Heading]
    
    SF --> SPL[ScreenplayPageLayout]
    SF --> TE[TransliterationEngine]
    
    SEF1 --> QTF1[QTextCharFormat]
    SEF1 --> QBF1[QTextBlockFormat]
    SEF2 --> QTF2[QTextCharFormat] 
    SEF2 --> QBF2[QTextBlockFormat]
    
    SPL --> MARGINS[Page Margins]
    SPL --> RESOLUTION[DPI Resolution]
    SPL --> PAPERSIZE[Paper Size]
```

Sources: [src/document/formatting.h:314-453](), [src/document/formatting.cpp:91-177]()

### Document Generation Engine

The `ScreenplayTextDocument` class serves as the primary document generation engine, converting screenplay content into formatted `QTextDocument` objects:

**Document Generation Flow**
```mermaid
graph LR
    SCREENPLAY[Screenplay] --> STD[ScreenplayTextDocument]
    FORMAT[ScreenplayFormat] --> STD
    
    STD --> LOAD[loadScreenplay]
    LOAD --> ELEMENT_LOOP[Process Elements]
    
    ELEMENT_LOOP --> SCENE_FRAME[Create Text Frames]
    ELEMENT_LOOP --> FORMAT_BLOCKS[Format Text Blocks]
    ELEMENT_LOOP --> INJECT[Apply Injections]
    
    SCENE_FRAME --> QTDOC[QTextDocument]
    FORMAT_BLOCKS --> QTDOC
    INJECT --> QTDOC
    
    QTDOC --> PAGINATION[Calculate Page Boundaries]
    QTDOC --> TIMING[Calculate Timing]
    
    PAGINATION --> OUTPUT[Formatted Output]
    TIMING --> OUTPUT
```

Sources: [src/document/screenplaytextdocument.cpp:196-350](), [src/document/screenplaytextdocument.cpp:285-350]()

## Multi-Language Support

The text processing system includes comprehensive multi-language support through the `TransliterationEngine`:

- **Language Detection** - Automatic script detection and font assignment
- **Text Transliteration** - Conversion between writing systems using PhTranslateLib
- **Font Management** - Language-specific font loading and application
- **Input Method Integration** - System text input source coordination

The engine supports 12 languages including English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Gujarati, Marathi, Oriya, Punjabi, and Sanskrit.

Sources: [src/document/transliteration.cpp:75-141](), [src/document/transliteration.h:53-66]()

## Document Rendering Features

The text processing system supports extensive document customization options:

| Feature | Purpose | Configuration Class |
|---------|---------|-------------------|
| Title Page Generation | Cover page with screenplay metadata | `ScreenplayTextDocument` |
| Scene Numbers | Automatic scene numbering | `ScreenplayTextDocument` |
| Page Breaks | Scene and act pagination control | `ScreenplayElement` |
| Character Highlighting | Visual emphasis for specific characters | `ScreenplayTextDocument` |
| Synopsis Integration | Scene synopsis inclusion | `ScreenplayTextDocument` |
| Comments Integration | Scene comments display | `ScreenplayTextDocument` |
| Multi-column Layout | Two-column report formatting | Report generators |
| Watermarks | Document protection features | `QTextDocumentPagedPrinter` |

Sources: [src/document/screenplaytextdocument.h:99-194](), [src/interfaces/abstractscreenplaysubsetreport.h:26-185]()

## Integration with Export System

The text processing system integrates with Scrite's export and reporting infrastructure through injection interfaces:

**Export Integration Architecture**
```mermaid
graph TB
    STD[ScreenplayTextDocument] --> INJECTION[AbstractScreenplayTextDocumentInjectionInterface]
    
    INJECTION --> REPORTS[AbstractScreenplaySubsetReport]
    INJECTION --> EXPORTS[AbstractTextDocumentExporter]
    
    REPORTS --> PDF_REPORT[PDF Reports]
    REPORTS --> HTML_REPORT[HTML Reports]  
    REPORTS --> ODT_REPORT[ODT Reports]
    
    EXPORTS --> PDF_EXPORT[PDF Export]
    EXPORTS --> HTML_EXPORT[HTML Export]
    EXPORTS --> FOUNTAIN[Fountain Export]
    EXPORTS --> FDX[Final Draft Export]
    
    PDF_REPORT --> PRINTER[QTextDocumentPagedPrinter]
    PDF_EXPORT --> PRINTER
```

Sources: [src/document/screenplaytextdocument.h:33-62](), [src/interfaces/abstractscreenplaysubsetreport.h:20-25](), [src/interfaces/abstracttextdocumentexporter.h:20-24]()

## Performance Considerations

The text processing system includes several performance optimizations:

- **Lazy Loading** - Document generation triggered only when needed via `loadScreenplayLater()`
- **Incremental Updates** - Scene-level change tracking and selective regeneration
- **Format Caching** - Cached `QTextBlockFormat` and `QTextCharFormat` objects to avoid repeated creation
- **Progress Reporting** - Long-running operations provide progress feedback via `ProgressReport`

Sources: [src/document/screenplaytextdocument.cpp:286-294](), [src/document/formatting.cpp:314-355](), [src/document/screenplaytextdocument.cpp:195-217]()

---

# Page: Formatting System

# Formatting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scrite_icons.qrc
- src/document/formatting.cpp
- src/document/formatting.h
- src/document/transliteration.cpp
- src/document/transliteration.h

</details>



The Formatting System provides comprehensive text formatting, layout, and multi-language support for screenplay documents in Scrite. This system handles everything from basic font properties and paragraph formatting to complex multi-language text processing and industry-standard screenplay layout specifications.

For information about text rendering and document generation, see [Text Document Generation](#5.2). For spell checking functionality, see [Spell Checking](#5.3).

## Core Architecture

The formatting system is built around several key classes that work together to provide complete text formatting capabilities:

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Main Formatting Classes"
        SF["ScreenplayFormat<br/>Central Controller"]
        SEF["SceneElementFormat<br/>Element-Specific Formatting"]
        SPL["ScreenplayPageLayout<br/>Page Layout & Sizing"]
    end
    
    subgraph "Text Processing"
        TE["TransliterationEngine<br/>Multi-Language Support"]
        TF["TextFormat<br/>Text Formatting Utilities"]
        SDB["SceneDocumentBinder<br/>Document Integration"]
    end
    
    subgraph "Qt Integration"
        QTD["QTextDocument"]
        QTF["QTextCharFormat"]
        QBF["QTextBlockFormat"]
        QPD["QPagedPaintDevice"]
    end
    
    SF --> SEF
    SF --> SPL
    SF --> TE
    SEF --> QTF
    SEF --> QBF
    SPL --> QTD
    SPL --> QPD
    SDB --> SF
    SDB --> TF
    TE --> SDB
    
    style SF fill:#e1f5fe
    style TE fill:#f3e5f5
    style SPL fill:#e8f5e8
```

Sources: [src/document/formatting.h:314-453](), [src/document/formatting.h:35-200](), [src/document/formatting.h:202-312](), [src/document/transliteration.h:41-188](), [src/document/formatting.h:455-533](), [src/document/formatting.h:536-891]()

## ScreenplayFormat Class

The `ScreenplayFormat` class serves as the central controller for all formatting operations. It manages formatting for all scene element types and provides system-wide formatting configuration.

### Key Responsibilities

| Function | Description |
|----------|-------------|
| Element Format Management | Contains `SceneElementFormat` instances for each `SceneElement::Type` |
| Font System | Manages default fonts, zoom levels, and device pixel ratio calculations |
| User Preferences | Handles saving/loading user formatting preferences via JSON serialization |
| Page Layout | Contains and manages `ScreenplayPageLayout` instance |
| Language Integration | Coordinates with `TransliterationEngine` for multi-language support |

### Font and Zoom Management

The system implements sophisticated font zoom handling that adapts to different screen densities:

```mermaid
graph LR
    DR["Device Resolution<br/>Screen DPI"] --> FZL["Font Zoom Levels<br/>m_fontZoomLevels"]
    FZL --> FPSD["Font Point Size Delta<br/>m_fontPointSizeDelta"]
    FPSD --> DF2["defaultFont2()<br/>Adjusted Font"]
    DF2 --> SEF["SceneElementFormat<br/>Element Fonts"]
    
    SF["ScreenplayFormat"] --> DR
    SF --> FZL
    SF --> FPSD
```

Sources: [src/document/formatting.cpp:1064-1134](), [src/document/formatting.cpp:1041-1062](), [src/document/formatting.cpp:753-758]()

## SceneElementFormat Class

Each `SceneElement::Type` (Action, Character, Dialogue, Parenthetical, Shot, Transition, Heading) has its own `SceneElementFormat` instance that defines its visual appearance.

### Formatting Properties

| Property Category | Properties | Qt Integration |
|------------------|------------|----------------|
| **Font** | Family, size, bold, italic, underline, capitalization | `QTextCharFormat` |
| **Layout** | Left/right margins, line height, line spacing, text indent | `QTextBlockFormat` |
| **Appearance** | Text color, background color, text alignment | `QTextCharFormat` / `QTextBlockFormat` |
| **Language** | Default language for transliteration | `TransliterationEngine` |

### Format Generation Methods

The class provides two key methods for Qt text system integration:

- `createBlockFormat()` - Generates `QTextBlockFormat` for paragraph-level formatting
- `createCharFormat()` - Generates `QTextCharFormat` for character-level formatting

These methods include caching mechanisms to optimize performance during document rendering.

Sources: [src/document/formatting.cpp:314-399](), [src/document/formatting.h:143-145]()

## ScreenplayPageLayout Class

Manages page layout according to industry-standard screenplay formatting specifications, closely following Final Draft conventions.

### Industry Standard Measurements

The system uses precise measurements defined in `ParagraphMetrics` structure:

```cpp
// From src/document/formatting.cpp:60-89
const qreal leftMargin = 1.5; // inches  
const qreal rightMargin = 7.69; // inches
const qreal topMargin = 0.50; // inches
const qreal bottomMargin = 0.50; // inches
```

### Page Layout Flow

```mermaid
graph TB
    PS["Paper Size<br/>(A4 or Letter)"] --> PM["ParagraphMetrics<br/>Industry Standards"]
    PM --> PL["QPageLayout<br/>Qt Page Layout"]
    PL --> PR["Page Rects<br/>(paper, paint, header, footer)"]
    
    SPL["ScreenplayPageLayout"] --> PS
    SPL --> PM
    SPL --> PL
    SPL --> PR
    
    PR --> QTD["QTextDocument<br/>Configuration"]
    PR --> QPD["QPagedPaintDevice<br/>Printer Configuration"]
```

Sources: [src/document/formatting.cpp:60-89](), [src/document/formatting.cpp:594-642](), [src/document/formatting.cpp:562-584]()

## Multi-Language Support

The formatting system integrates closely with the `TransliterationEngine` to provide comprehensive multi-language text processing capabilities.

### Language Processing Architecture

```mermaid
graph TB
    subgraph "Language Detection"
        TE["TransliterationEngine"] --> EB["evaluateBoundaries()"]
        EB --> B["Boundary Objects<br/>(script, language, font)"]
    end
    
    subgraph "Font Assignment"
        B --> LF["languageFont()"]
        LF --> FF["Font per Language<br/>m_languageFontFamily"]
    end
    
    subgraph "Text Processing"
        FF --> EBIT["evaluateBoundariesAndInsertText()"]
        EBIT --> QTC["QTextCursor<br/>with Language Fonts"]
    end
    
    subgraph "Format Integration"
        QTC --> SEF["SceneElementFormat<br/>activateDefaultLanguage()"]
        SEF --> DL["Default Language<br/>per Element Type"]
    end
```

### Supported Languages

| Language | Script | Font Integration |
|----------|--------|------------------|
| English | Latin | Courier Prime (bundled) |
| Hindi/Marathi/Sanskrit | Devanagari | Mukta (bundled) |
| Bengali | Bengali | Hind Siliguri (bundled) |
| Gujarati | Gujarati | Hind Vadodara (bundled) |
| Kannada | Kannada | Baloo Tamma 2 (bundled) |
| Malayalam | Malayalam | Baloo Chettan 2 (bundled) |
| Oriya | Oriya | Baloo Bhaina 2 (bundled) |
| Punjabi | Gurmukhi | Baloo Paaji 2 (bundled) |
| Tamil | Tamil | Hind Madurai (bundled) |
| Telugu | Telugu | Hind Guntur (bundled) |

Sources: [src/document/transliteration.cpp:44-72](), [src/document/transliteration.cpp:819-945](), [src/document/transliteration.cpp:628-642]()

## SceneDocumentBinder Integration

The `SceneDocumentBinder` class serves as the bridge between the formatting system and the actual document editing interface, implementing `QSyntaxHighlighter` to provide real-time formatting.

### Document Binding Flow

```mermaid
graph TB
    subgraph "Input Processing"
        QTD["QQuickTextDocument"] --> SDB["SceneDocumentBinder"]
        SDB --> HL["highlightBlock()"]
    end
    
    subgraph "Format Application"
        HL --> SF["ScreenplayFormat<br/>elementFormat()"]
        SF --> SEF["SceneElementFormat<br/>createCharFormat()"]
        SEF --> MF["mergeFormat()"]
    end
    
    subgraph "Language Processing"
        SDB --> TE["TransliterationEngine<br/>evaluateBoundaries()"]
        TE --> ALF["applyLanguageFonts"]
        ALF --> MF
    end
    
    subgraph "Text Completion"
        SDB --> AC["Auto-completion<br/>Characters, Shots, Transitions"]
        SDB --> SC["Spell Checking<br/>Integration"]
    end
```

### Key Features

- **Real-time Formatting**: Applies formatting as user types using `QSyntaxHighlighter`
- **Auto-completion**: Provides context-aware suggestions for characters, shots, and transitions
- **Language Detection**: Automatically applies appropriate fonts based on script detection
- **Spell Checking**: Integrates with spell checking system for text validation

Sources: [src/document/formatting.h:536-891](), [src/document/formatting.cpp:1150-1666]()

## Format Persistence

The system provides comprehensive persistence mechanisms for user formatting preferences:

### Persistence Methods

| Method | Purpose | Storage Location |
|--------|---------|------------------|
| `saveAsUserDefaults()` | Save current formatting as user defaults | `formatting.json` |
| `resetToUserDefaults()` | Load user formatting preferences | `formatting.json` |
| `resetToFactoryDefaults()` | Reset to industry-standard formatting | Hard-coded values |

### JSON Serialization

The system uses `QObjectSerializer::Interface` to provide automatic JSON serialization of all formatting properties, enabling complete state persistence and restoration.

Sources: [src/document/formatting.cpp:921-971](), [src/document/formatting.cpp:869-919](), [src/document/formatting.h:420-422]()

---

# Page: Text Document Generation

# Text Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/reportconfigurationdialog/editor_MultipleEpisodeSelector.qml
- src/document/screenplaytextdocument.cpp
- src/document/screenplaytextdocument.h
- src/interfaces/abstractscreenplaysubsetreport.cpp
- src/interfaces/abstractscreenplaysubsetreport.h
- src/interfaces/abstracttextdocumentexporter.cpp
- src/interfaces/abstracttextdocumentexporter.h

</details>



The Text Document Generation system is responsible for converting screenplay content into formatted text documents for display, printing, and export. This system transforms the structured screenplay data model into paginated, formatted documents with proper screenplay formatting conventions, page breaks, and visual elements.

For information about the underlying screenplay data model, see [Document Model](#4.1). For details about formatting rules and styles, see [Formatting System](#5.1).

## System Architecture

The text document generation system centers around the `ScreenplayTextDocument` class, which serves as the primary rendering engine. This class converts screenplay content into formatted `QTextDocument` objects that can be displayed, printed, or exported.

```mermaid
graph TB
    subgraph "Input Sources"
        SP["Screenplay<br/>Linear Content Model"]
        FMT["ScreenplayFormat<br/>Formatting Rules"]
        INJ["Injection Interface<br/>Custom Content"]
    end
    
    subgraph "Core Generation Engine"
        STD["ScreenplayTextDocument<br/>Main Rendering Engine"]
        TUI["Text Object Interfaces<br/>Custom Rendering"]
        BLK["Block Data System<br/>Element Tracking"]
    end
    
    subgraph "Output Documents"
        TDOC["QTextDocument<br/>Formatted Output"]
        PAGE["Page Boundaries<br/>Pagination Info"]
        TIME["Time Calculations<br/>Duration Estimates"]
    end
    
    subgraph "Consumers"
        REP["Report Generators<br/>AbstractScreenplaySubsetReport"]
        EXP["Text Exporters<br/>AbstractTextDocumentExporter"]
        UI["Display Components<br/>QML Views"]
    end
    
    SP --> STD
    FMT --> STD
    INJ --> STD
    STD --> TUI
    STD --> BLK
    STD --> TDOC
    STD --> PAGE
    STD --> TIME
    STD --> REP
    STD --> EXP
    TDOC --> UI
    
    style STD fill:#f9f9f9
    style TDOC fill:#e8f4f8
```

**Sources:** [src/document/screenplaytextdocument.h:68-400](), [src/interfaces/abstractscreenplaysubsetreport.h:20-26](), [src/interfaces/abstracttextdocumentexporter.h:20-24]()

## Core Components

### ScreenplayTextDocument Class

The `ScreenplayTextDocument` class is the central rendering engine that converts screenplay content into formatted text documents. It maintains the relationship between screenplay elements and their text representation.

| Property | Purpose | Default |
|----------|---------|---------|
| `textDocument` | Target QTextDocument for output | Auto-created |
| `screenplay` | Source screenplay content | null |
| `formatting` | Formatting rules and styles | Auto-created |
| `purpose` | Display vs printing mode | ForDisplay |
| `syncEnabled` | Real-time synchronization | true |

```mermaid
graph LR
    subgraph "ScreenplayTextDocument"
        SYNC["syncEnabled<br/>Real-time Updates"]
        PURPOSE["purpose<br/>ForDisplay/ForPrinting"]
        CONFIG["Configuration Options<br/>titlePage, sceneNumbers, etc."]
    end
    
    subgraph "Content Processing"
        LOAD["loadScreenplay()<br/>Main Generation Logic"]
        FORMAT["formatBlock()<br/>Text Formatting"]
        INJECT["Injection Points<br/>Custom Content"]
    end
    
    subgraph "Output Management"
        FRAMES["Text Frames<br/>Scene Containers"]
        BOUNDS["Page Boundaries<br/>Pagination Data"]
        TIMING["Time Calculations<br/>Duration Estimates"]
    end
    
    SYNC --> LOAD
    PURPOSE --> LOAD
    CONFIG --> LOAD
    LOAD --> FORMAT
    LOAD --> INJECT
    FORMAT --> FRAMES
    LOAD --> BOUNDS
    BOUNDS --> TIMING
    
    style LOAD fill:#f9f9f9
```

**Sources:** [src/document/screenplaytextdocument.h:68-400](), [src/document/screenplaytextdocument.cpp:221-251]()

### Block Data and Element Tracking

The system uses `ScreenplayParagraphBlockData` to maintain the relationship between text blocks and their corresponding screenplay elements. This enables bidirectional navigation between the text representation and the source data.

```mermaid
graph TB
    subgraph "Element Tracking System"
        SPB["ScreenplayParagraphBlockData<br/>Block User Data"]
        ELM["SceneElement*<br/>Source Element Reference"]
        MOD["Modification Tracking<br/>Change Detection"]
    end
    
    subgraph "Text Document Structure"
        FRAME["QTextFrame<br/>Scene Container"]
        BLOCK["QTextBlock<br/>Individual Paragraphs"]
        CURSOR["QTextCursor<br/>Position Tracking"]
    end
    
    subgraph "Navigation and Querying"
        FIND["findTextFrame()<br/>Element to Frame Lookup"]
        GET["ScreenplayParagraphBlockData::get()<br/>Block to Element Lookup"]
        PAGE["pageBreaksFor()<br/>Pagination Queries"]
    end
    
    SPB --> ELM
    SPB --> MOD
    FRAME --> BLOCK
    BLOCK --> SPB
    ELM --> FIND
    BLOCK --> GET
    FRAME --> PAGE
    
    style SPB fill:#f9f9f9
    style FIND fill:#e8f4f8
```

**Sources:** [src/document/screenplaytextdocument.cpp:66-192](), [src/document/screenplaytextdocument.cpp:341-348]()

## Document Generation Process

The document generation follows a structured process that converts screenplay elements into formatted text while maintaining proper pagination and styling.

### Generation Workflow

```mermaid
flowchart TD
    START["loadScreenplay()<br/>Entry Point"]
    CHECK["Modification Check<br/>Avoid Unnecessary Updates"]
    CLEAR["clearTextFrames()<br/>Reset Document State"]
    
    CONFIG["Apply Configuration<br/>titlePage, sceneNumbers, etc."]
    TITLE["Generate Title Page<br/>Screenplay Metadata"]
    
    LOOP_START["For Each ScreenplayElement"]
    SCENE_CHECK{"Scene Element?"}
    BREAK_CHECK{"Break Element?"}
    
    SCENE_PROC["loadScreenplayElement()<br/>Process Scene Content"]
    BREAK_PROC["Add Break Markers<br/>Act/Episode Separators"]
    
    FORMAT["formatBlock()<br/>Apply Text Formatting"]
    INJECT["Injection Points<br/>Custom Content Insertion"]
    
    LOOP_END["Next Element"]
    
    PAGINATE["evaluatePageBoundaries()<br/>Calculate Pagination"]
    TIMING["Calculate Time Estimates<br/>Based on Page Count"]
    
    FINISH["Document Ready<br/>Emit Signals"]
    
    START --> CHECK
    CHECK --> CLEAR
    CLEAR --> CONFIG
    CONFIG --> TITLE
    TITLE --> LOOP_START
    
    LOOP_START --> SCENE_CHECK
    SCENE_CHECK -->|Yes| SCENE_PROC
    SCENE_CHECK -->|No| BREAK_CHECK
    BREAK_CHECK -->|Yes| BREAK_PROC
    BREAK_CHECK -->|No| LOOP_END
    
    SCENE_PROC --> FORMAT
    BREAK_PROC --> FORMAT
    FORMAT --> INJECT
    INJECT --> LOOP_END
    
    LOOP_END --> LOOP_START
    LOOP_END --> PAGINATE
    PAGINATE --> TIMING
    TIMING --> FINISH
    
    style START fill:#e8f4f8
    style SCENE_PROC fill:#f9f9f9
    style PAGINATE fill:#e8f4f8
```

**Sources:** [src/document/screenplaytextdocument.cpp:1145-1400](), [src/document/screenplaytextdocument.cpp:1057-1069]()

### Configuration Options

The `ScreenplayTextDocument` supports extensive configuration for controlling the generated document appearance and content:

| Option Category | Properties | Purpose |
|----------------|------------|---------|
| Structure | `titlePage`, `includeLoglineInTitlePage` | Document organization |
| Scene Display | `sceneNumbers`, `sceneIcons`, `sceneColors` | Visual scene identification |
| Content | `includeSceneSynopsis`, `includeSceneComments` | Additional scene information |
| Pagination | `printEachSceneOnANewPage`, `includeMoreAndContdMarkers` | Page break control |
| Characters | `listSceneCharacters`, `highlightDialoguesOf` | Character-focused features |

**Sources:** [src/document/screenplaytextdocument.h:99-194](), [src/document/screenplaytextdocument.cpp:336-524]()

## Text Object Interfaces

The system provides custom text object interfaces for rendering specialized content within the document:

### ScreenplayTextObjectInterface

Handles custom rendering of screenplay-specific elements like scene numbers, page markers, and scene icons.

```mermaid
graph TB
    subgraph "Text Object Types"
        SCENE_NUM["SceneNumberType<br/>Scene Numbering"]
        MORE["MoreMarkerType<br/>Page Continuation"]
        CONTD["ContdMarkerType<br/>Character Continuation"]
        ICON["SceneIconType<br/>Scene Visual Indicators"]
    end
    
    subgraph "Rendering Pipeline"
        SIZE["intrinsicSize()<br/>Calculate Dimensions"]
        DRAW["drawObject()<br/>Custom Painting"]
        SPEC["Specialized Drawers<br/>drawSceneNumber(), etc."]
    end
    
    subgraph "Integration"
        REG["Registration<br/>QTextDocument Integration"]
        FORMAT["Text Format Properties<br/>TypeProperty, DataProperty"]
    end
    
    SCENE_NUM --> SIZE
    MORE --> SIZE
    CONTD --> SIZE
    ICON --> SIZE
    
    SIZE --> DRAW
    DRAW --> SPEC
    SPEC --> REG
    FORMAT --> REG
    
    style DRAW fill:#f9f9f9
    style REG fill:#e8f4f8
```

**Sources:** [src/document/screenplaytextdocument.h:458-485](), [src/document/screenplaytextdocument.cpp:1198-1212]()

### ScreenplayTitlePageObjectInterface

Specialized interface for rendering screenplay title pages with proper formatting and layout.

**Sources:** [src/document/screenplaytextdocument.h:441-456]()

## Report Generation Integration

The text document generation system integrates with the report generation framework through base classes that configure and use `ScreenplayTextDocument`:

### AbstractScreenplaySubsetReport

Base class for generating reports from screenplay subsets with configurable filtering and formatting options.

```mermaid
graph LR
    subgraph "Report Configuration"
        EPISODES["episodeNumbers<br/>Episode Filtering"]
        TAGS["tags<br/>Scene Tag Filtering"]
        OPTIONS["Display Options<br/>titlePage, sceneNumbers, etc."]
    end
    
    subgraph "Processing Pipeline"
        FILTER["includeScreenplayElement()<br/>Content Filtering"]
        SUBSET["screenplaySubset<br/>Filtered Screenplay"]
        CONFIG["configureScreenplayTextDocument()<br/>Setup Generation"]
    end
    
    subgraph "Document Generation"
        STD["ScreenplayTextDocument<br/>Configured Instance"]
        SYNC["syncNow()<br/>Generate Content"]
        OUTPUT["QTextDocument<br/>Final Report"]
    end
    
    EPISODES --> FILTER
    TAGS --> FILTER
    OPTIONS --> CONFIG
    FILTER --> SUBSET
    SUBSET --> STD
    CONFIG --> STD
    STD --> SYNC
    SYNC --> OUTPUT
    
    style FILTER fill:#f9f9f9
    style STD fill:#e8f4f8
```

**Sources:** [src/interfaces/abstractscreenplaysubsetreport.cpp:180-343](), [src/interfaces/abstractscreenplaysubsetreport.h:26-204]()

### AbstractTextDocumentExporter

Base class for text-based exporters that use the document generation system to create formatted output.

```mermaid
graph TB
    subgraph "Export Configuration"
        CONTENT["includeSceneContents<br/>Content Selection"]
        VISUAL["useSceneColors<br/>Visual Options"]
        POLISH["capitalizeSentences<br/>Text Processing"]
    end
    
    subgraph "Generation Process"
        SETUP["generate()<br/>Setup and Configure"]
        INJECT["Injection Interface<br/>Custom Content"]
        FILTER["filterSceneElement()<br/>Content Filtering"]
    end
    
    subgraph "Output Formats"
        PDF["PDF Export<br/>Formatted Printing"]
        HTML["HTML Export<br/>Web Display"]
        TEXT["Text Export<br/>Plain Text"]
    end
    
    CONTENT --> SETUP
    VISUAL --> SETUP
    POLISH --> SETUP
    SETUP --> INJECT
    SETUP --> FILTER
    INJECT --> PDF
    FILTER --> HTML
    SETUP --> TEXT
    
    style SETUP fill:#f9f9f9
```

**Sources:** [src/interfaces/abstracttextdocumentexporter.cpp:96-131](), [src/interfaces/abstracttextdocumentexporter.h:20-103]()

## Pagination and Timing

The system provides sophisticated pagination and timing calculations based on the formatted document:

### Page Boundary Calculation

```mermaid
graph LR
    subgraph "Input Data"
        LAYOUT["Document Layout<br/>QAbstractTextDocumentLayout"]
        FRAMES["Text Frames<br/>Scene Containers"]
        PAGE_SIZE["Page Dimensions<br/>Height Calculations"]
    end
    
    subgraph "Calculation Process"
        EVAL["evaluatePageBoundaries()<br/>Main Calculation"]
        POSITIONS["Cursor Positions<br/>Page Break Points"]
        MAPPING["Position to Page<br/>Boundary Mapping"]
    end
    
    subgraph "Output Results"
        BOUNDARIES["m_pageBoundaries<br/>Page Break List"]
        QUERIES["pageBreaksFor()<br/>Element Page Info"]
        TIMING["Time Calculations<br/>Duration Estimates"]
    end
    
    LAYOUT --> EVAL
    FRAMES --> EVAL
    PAGE_SIZE --> EVAL
    EVAL --> POSITIONS
    POSITIONS --> MAPPING
    MAPPING --> BOUNDARIES
    BOUNDARIES --> QUERIES
    BOUNDARIES --> TIMING
    
    style EVAL fill:#f9f9f9
    style BOUNDARIES fill:#e8f4f8
```

**Sources:** [src/document/screenplaytextdocument.cpp:609-661](), [src/document/screenplaytextdocument.cpp:1061-1064]()

### Time and Length Calculations

The system calculates screenplay timing based on industry-standard page-to-time ratios:

| Calculation Type | Method | Purpose |
|------------------|---------|---------|
| Time per Page | `timePerPage` property | Configurable timing ratio |
| Element Length | `lengthInTime()`, `lengthInPages()` | Scene/element duration |
| Total Duration | `totalTime` property | Complete screenplay timing |
| Current Position | `currentTime` property | Reading progress |

**Sources:** [src/document/screenplaytextdocument.cpp:663-722](), [src/document/screenplaytextdocument.h:212-237]()

---

# Page: Spell Checking

# Spell Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sonnet/README
- 3rdparty/sonnet/config-hunspell.h
- 3rdparty/sonnet/hunspelldebug.cpp
- 3rdparty/sonnet/hunspelldebug.h
- 3rdparty/sonnet/plugins/windows/windowsclient.cpp
- 3rdparty/sonnet/plugins/windows/windowsclient.h
- 3rdparty/sonnet/sonnet.pri
- 3rdparty/sonnet/sonnet/src/core/loader.cpp
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspellclient.h
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp
- 3rdparty/sonnet/spellcheckservice.cpp
- 3rdparty/sonnet/spellcheckservice.h

</details>



## Purpose and Scope

The spell checking system in Scrite provides real-time spell checking capabilities for screenplay text content. It integrates with the KDE Sonnet framework to deliver platform-native spell checking across Windows, macOS, and Linux systems. The system operates asynchronously to avoid blocking the UI and provides contextual spell checking that considers character names and screenplay-specific terminology.

For information about text formatting and rendering, see [Text Document Generation](#5.2). For details about the transliteration system that handles multi-language text, see [Formatting System](#5.1).

## Architecture Overview

The spell checking system is built around the Sonnet framework with a custom service layer that integrates with Scrite's document model and QML interface.

### System Architecture

```mermaid
graph TB
    subgraph "QML Interface"
        QML["QML Components<br/>Text Input Areas"]
    end
    
    subgraph "Scrite Layer"
        SCS["SpellCheckService<br/>Main Service Class"]
        TF["TextFragment<br/>Misspelled Word Data"]
    end
    
    subgraph "Sonnet Framework"
        LOADER["Loader<br/>Plugin Manager"]
        SPELLER["Speller<br/>Core Spell Checker"]
        PLUGIN["SpellerPlugin<br/>Backend Interface"]
    end
    
    subgraph "Platform Backends"
        WIN["WindowsClient<br/>Windows Spell Checker"]
        NSS["NSSpellCheckerClient<br/>macOS Native"]
        HUN["HunspellClient<br/>Linux Hunspell"]
    end
    
    subgraph "Integration"
        DOC["ScriteDocument<br/>Character Names & Ignore List"]
        SCENE["SceneElement<br/>Text Content"]
    end
    
    QML --> SCS
    SCS --> TF
    SCS --> LOADER
    LOADER --> SPELLER
    SPELLER --> PLUGIN
    PLUGIN --> WIN
    PLUGIN --> NSS
    PLUGIN --> HUN
    SCS --> DOC
    DOC --> SCENE
    
    style SCS fill:#f9f9f9
    style LOADER fill:#f0f0f0
```

Sources: [3rdparty/sonnet/spellcheckservice.h:63-134](), [3rdparty/sonnet/sonnet/src/core/loader.cpp:51-397]()

## Core Components

### SpellCheckService

The `SpellCheckService` class serves as the primary interface between QML components and the Sonnet framework. It provides asynchronous spell checking with configurable operation modes.

| Property | Type | Description |
|----------|------|-------------|
| `text` | QString | Text content to spell check |
| `method` | Method | Automatic or OnDemand checking |
| `asynchronous` | bool | Enable background processing |
| `misspelledFragments` | QJsonArray | List of misspelled word locations |

```mermaid
graph LR
    subgraph "SpellCheckService"
        TEXT["setText()<br/>Input Text"]
        UPDATE["update()<br/>Trigger Check"]
        RESULT["misspelledFragments<br/>Output Results"]
    end
    
    subgraph "Background Processing"
        THREAD["SpellCheckServiceThreadPool<br/>Single Background Thread"]
        CHECK["CheckSpellings()<br/>Word Analysis Function"]
    end
    
    subgraph "Result Processing"
        FRAG["TextFragment<br/>Position + Suggestions"]
        JSON["QJsonArray<br/>QML-Compatible Output"]
    end
    
    TEXT --> UPDATE
    UPDATE --> THREAD
    THREAD --> CHECK
    CHECK --> FRAG
    FRAG --> JSON
    JSON --> RESULT
```

Sources: [3rdparty/sonnet/spellcheckservice.h:63-134](), [3rdparty/sonnet/spellcheckservice.cpp:217-400]()

### TextFragment Structure

The `TextFragment` structure represents a misspelled word segment with its position and suggested corrections.

```mermaid
graph TB
    subgraph "TextFragment"
        START["start()<br/>Character Position"]
        LENGTH["length()<br/>Word Length"]
        END["end()<br/>End Position"]
        SUGG["suggestions()<br/>Replacement Options"]
        VALID["isValid()<br/>Validation Check"]
    end
    
    subgraph "Usage Context"
        WORD["Misspelled Word<br/>Text Segment"]
        POS["Document Position<br/>Character Index"]
        REPL["Replacement List<br/>Suggested Corrections"]
    end
    
    START --> POS
    LENGTH --> WORD
    SUGG --> REPL
    VALID --> WORD
    END --> POS
```

Sources: [3rdparty/sonnet/spellcheckservice.h:25-60]()

## Platform-Specific Implementations

The system supports three platform-specific spell checking backends through the Sonnet plugin architecture.

### Backend Selection Strategy

```mermaid
graph TD
    subgraph "Platform Detection"
        PLATFORM{"Platform Check"}
    end
    
    subgraph "Backend Selection"
        MACOS["macOS<br/>NSSpellChecker"]
        WINDOWS["Windows<br/>ISpellChecker"]
        LINUX["Linux<br/>Hunspell"]
    end
    
    subgraph "Reliability Scoring"
        REL["reliability()<br/>Backend Priority"]
        LOADER["Loader::createSpeller()<br/>Best Match Selection"]
    end
    
    PLATFORM -->|"Q_OS_MAC"| MACOS
    PLATFORM -->|"Q_OS_WIN"| WINDOWS
    PLATFORM -->|"linux-g++"| LINUX
    
    MACOS --> REL
    WINDOWS --> REL
    LINUX --> REL
    
    REL --> LOADER
```

Sources: [3rdparty/sonnet/sonnet/src/core/loader.cpp:298-391]()

### Windows Implementation

The Windows client leverages the native `ISpellChecker` COM interface for system-integrated spell checking.

| Component | Purpose |
|-----------|---------|
| `WindowsClient` | Plugin manager and language detection |
| `WindowsSpellerPlugin` | Individual spell checker instance |
| `COMInterface<T>` | COM object lifecycle management |

Sources: [3rdparty/sonnet/plugins/windows/windowsclient.cpp:24-311](), [3rdparty/sonnet/plugins/windows/windowsclient.h:28-74]()

## Document Integration

### Character Name Recognition

The spell checking system integrates with the document model to avoid flagging character names as misspellings.

```mermaid
graph LR
    subgraph "Document Context"
        DOC["ScriteDocument::instance()"]
        STRUCT["structure()"]
        NAMES["characterNames()"]
        IGNORE["spellCheckIgnoreList()"]
    end
    
    subgraph "Spell Check Request"
        REQ["SpellCheckServiceRequest"]
        CHAR["characterNames"]
        IGN["ignoreList"]
    end
    
    subgraph "Word Filtering"
        WORD["Candidate Word"]
        CHECK{"Character Name?"}
        FILTER["Skip Spell Check"]
    end
    
    DOC --> STRUCT
    STRUCT --> NAMES
    DOC --> IGNORE
    
    NAMES --> CHAR
    IGNORE --> IGN
    
    CHAR --> REQ
    IGN --> REQ
    
    REQ --> WORD
    WORD --> CHECK
    CHECK -->|"Yes"| FILTER
```

Sources: [3rdparty/sonnet/spellcheckservice.cpp:293-300](), [3rdparty/sonnet/spellcheckservice.cpp:140-152]()

### Asynchronous Processing

The system uses Qt's concurrent framework to perform spell checking in background threads without blocking the UI.

```mermaid
sequenceDiagram
    participant UI as "QML Interface"
    participant SCS as "SpellCheckService"
    participant TP as "ThreadPool"
    participant BG as "Background Thread"
    
    UI->>SCS: setText("screenplay text")
    SCS->>SCS: scheduleUpdate()
    Note over SCS: 500ms delay timer
    SCS->>TP: QtConcurrent::run()
    TP->>BG: CheckSpellings()
    
    BG->>BG: Word segmentation
    BG->>BG: Dictionary lookup
    BG->>BG: Character name filtering
    
    BG->>SCS: SpellCheckServiceResult
    SCS->>SCS: setMisspelledFragments()
    SCS->>UI: misspelledFragmentsChanged()
```

Sources: [3rdparty/sonnet/spellcheckservice.cpp:255-308](), [3rdparty/sonnet/spellcheckservice.cpp:379-399]()

## Word Processing Pipeline

### Text Segmentation and Analysis

The spell checking process breaks down text into word boundaries and applies filtering logic.

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Input Text"]
        BREAKS["TextBreaks::wordBreaks()<br/>Word Boundary Detection"]
        WORDS["Word Positions<br/>Start + Length"]
    end
    
    subgraph "Word Filtering"
        SCRIPT{"Latin Script?<br/>Non-Mac Only"}
        DICT["Dictionary Lookup<br/>speller.isMisspelled()"]
        IGNORE["Ignore List Check"]
        CHARS["Character Names Check"]
        POSSESSIVE["Possessive Form<br/>word.endsWith(\"'s\")"}
    end
    
    subgraph "Result Generation"
        SUGG["speller.suggest()<br/>Replacement Options"]
        FRAG["TextFragment<br/>Position + Suggestions"]
        OUTPUT["Misspelled Fragments List"]
    end
    
    INPUT --> BREAKS
    BREAKS --> WORDS
    WORDS --> SCRIPT
    SCRIPT -->|"Yes"| DICT
    DICT -->|"Misspelled"| IGNORE
    IGNORE -->|"Not Ignored"| CHARS
    CHARS -->|"Not Character"| POSSESSIVE
    POSSESSIVE -->|"Still Misspelled"| SUGG
    SUGG --> FRAG
    FRAG --> OUTPUT
```

Sources: [3rdparty/sonnet/spellcheckservice.cpp:115-161](), [3rdparty/sonnet/sonnet/src/core/textbreaks_p.h]()

## Dictionary Management

### Personal Dictionary Support

The system supports adding words to personal dictionaries for persistent custom vocabulary.

| Function | Purpose | Thread Safety |
|----------|---------|---------------|
| `addToDictionary()` | Add word to personal dictionary | Background thread |
| `suggestions()` | Get spelling suggestions | Background thread |
| `EnglishLanguageSpeller` | Platform-specific speller instance | Thread-local |

Sources: [3rdparty/sonnet/spellcheckservice.cpp:163-179](), [3rdparty/sonnet/spellcheckservice.cpp:51-64]()

## Configuration and Settings

### Language Selection

The system automatically selects appropriate language dictionaries based on platform conventions.

```mermaid
graph LR
    subgraph "Language Configuration"
        PLATFORM["Platform Detection"]
        DEFAULT["Default Language"]
        AVAILABLE["Available Dictionaries"]
    end
    
    subgraph "Selection Logic"
        MACOS["macOS: 'en'"]
        WINDOWS["Windows: System Default"]
        LINUX["Linux: 'en_US'"]
    end
    
    subgraph "Fallback Strategy"
        PRIMARY["Primary Choice"]
        SECONDARY["Secondary Options"]
        ANY["Any Available"]
    end
    
    PLATFORM --> MACOS
    PLATFORM --> WINDOWS
    PLATFORM --> LINUX
    
    MACOS --> PRIMARY
    WINDOWS --> PRIMARY
    LINUX --> PRIMARY
    
    PRIMARY --> SECONDARY
    SECONDARY --> ANY
```

Sources: [3rdparty/sonnet/spellcheckservice.cpp:51-64](), [3rdparty/sonnet/plugins/windows/windowsclient.cpp:168-185]()

---

# Page: Import/Export System

# Import/Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sonnet/sonnet/src/core/guesslanguage.cpp
- qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml
- qml/screenplay/ScreenplayBreakElementsContextMenu.qml
- qml/screenplay/ScreenplaySceneElementsContextMenu.qml
- src/exporters/fountainexporter.cpp
- src/exporters/fountainexporter.h
- src/exporters/htmlexporter.h
- src/exporters/odtexporter.h
- src/exporters/textexporter.cpp
- src/exporters/textexporter.h
- src/importers/fountainimporter.cpp
- src/importers/fountainimporter.h
- src/importers/htmlimporter.cpp
- src/interfaces/abstractexporter.cpp
- src/interfaces/abstractexporter.h
- src/interfaces/abstractimporter.cpp
- src/interfaces/abstractimporter.h
- src/interfaces/abstractreportgenerator.cpp
- src/utils/fountain.cpp
- src/utils/fountain.h

</details>



The Import/Export System handles reading screenplay files from external formats into Scrite's internal document model, and writing Scrite documents to various external formats. This system also encompasses report generation capabilities that can export structured information and statistics from screenplays.

For information about the document model that this system operates on, see [Document System](#4). For details about text processing and formatting that supports import/export operations, see [Text Processing & Formatting](#5).

## Architecture Overview

The import/export system is built around a plugin-style architecture using abstract base classes that define common interfaces for different types of I/O operations. The system supports three main categories of operations:

- **Import Operations**: Converting external formats into Scrite's document model
- **Export Operations**: Converting Scrite documents to external formats  
- **Report Generation**: Creating formatted reports and statistics from screenplay data

```mermaid
graph TB
    subgraph "Abstract Framework"
        AIO["AbstractDeviceIO<br/>Base I/O Class"]
        AI["AbstractImporter<br/>Import Interface"] 
        AE["AbstractExporter<br/>Export Interface"]
        ARG["AbstractReportGenerator<br/>Report Interface"]
    end
    
    subgraph "Format Handlers"
        FI["FountainImporter"]
        HI["HtmlImporter"]
        FE["FountainExporter"] 
        HE["HtmlExporter"]
        TE["TextExporter"]
        OE["OdtExporter"]
    end
    
    subgraph "Report Generators"
        RG1["SceneListReport"]
        RG2["StatisticsReport"] 
        RG3["TwoColumnReport"]
        RG4["StructureExporter"]
    end
    
    subgraph "Core Engine"
        FP["Fountain::Parser"]
        FW["Fountain::Writer"]
        STD["ScreenplayTextDocument"]
    end
    
    subgraph "Document Model"
        DOC["ScriteDocument"]
        SCRIPT["Screenplay"]
        STRUCT["Structure"]
    end
    
    AIO --> AI
    AIO --> AE
    AIO --> ARG
    
    AI --> FI
    AI --> HI
    AE --> FE
    AE --> HE
    AE --> TE
    AE --> OE
    ARG --> RG1
    ARG --> RG2
    ARG --> RG3
    ARG --> RG4
    
    FI --> FP
    FE --> FW
    ARG --> STD
    
    AI --> DOC
    AE --> DOC
    ARG --> DOC
    DOC --> SCRIPT
    DOC --> STRUCT
```

**Sources:** [src/interfaces/abstractimporter.h](), [src/interfaces/abstractexporter.h](), [src/interfaces/abstractreportgenerator.cpp](), [src/utils/fountain.h]()

## Import/Export Framework

### AbstractDeviceIO Base Class

All import, export, and report generation classes inherit from `AbstractDeviceIO`, which provides common infrastructure for file I/O operations, progress reporting, and error handling.

```mermaid
classDiagram
    class AbstractDeviceIO {
        +ScriteDocument* document()
        +QString fileName()
        +ProgressReport* progress()
        +ErrorReport* error()
        +setDocument(ScriteDocument*)
        +setFileName(QString)
    }
    
    class AbstractImporter {
        +QString format()
        +QString nameFilters()
        +bool featureEnabled()
        +bool read()
        +bool canImport(QString)
        #bool doImport(QIODevice*)
        #Scene* createScene(QString)
        #SceneElement* addSceneElement()
    }
    
    class AbstractExporter {
        +QString format()
        +QString nameFilters() 
        +bool featureEnabled()
        +bool write(Target)
        +bool canCopyToClipboard()
        +bool canBundleFonts()
        #bool doExport(QIODevice*)
    }
    
    class AbstractReportGenerator {
        +QString title()
        +QString description()
        +QIcon icon()
        +Format format()
        +bool generate()
        +setWatermark(QString)
        +setComment(QString)
        #bool doGenerate(QTextDocument*)
    }
    
    AbstractDeviceIO <|-- AbstractImporter
    AbstractDeviceIO <|-- AbstractExporter
    AbstractDeviceIO <|-- AbstractReportGenerator
```

**Sources:** [src/interfaces/abstractimporter.cpp:25-55](), [src/interfaces/abstractexporter.cpp:23-89](), [src/interfaces/abstractreportgenerator.cpp:34-120]()

### Feature Management and Authentication

The system includes feature-based access control that requires user authentication for import/export operations:

| Component | Feature Check | Authentication Required |
|-----------|---------------|------------------------|
| `AbstractImporter` | `Scrite::ImportFeature` + specific format | Yes |
| `AbstractExporter` | `Scrite::ExportFeature` + specific format | Yes |
| `AbstractReportGenerator` | `Scrite::ReportFeature` + specific report | Yes |

**Sources:** [src/interfaces/abstractimporter.cpp:44-55](), [src/interfaces/abstractexporter.cpp:52-62](), [src/interfaces/abstractreportgenerator.cpp:82-92]()

## Format Handlers

### Fountain Format Support

The Fountain format is a plain-text markup for screenplays. Scrite provides comprehensive support through dedicated parser and writer classes:

```mermaid
graph LR
    subgraph "Fountain Processing Pipeline"
        FT["Fountain Text"]
        FP["Fountain::Parser"]
        FE_ELM["Fountain::Element[]"]
        SD["ScriteDocument"]
        FW["Fountain::Writer"]
        
        FT --> FP
        FP --> FE_ELM
        FE_ELM --> SD
        SD --> FW
        FW --> FT
    end
    
    subgraph "Element Types"
        SH["SceneHeading"]
        ACT["Action"] 
        CHAR["Character"]
        DIAL["Dialogue"]
        PAREN["Parenthetical"]
        TRANS["Transition"]
        SHOT["Shot"]
    end
    
    FE_ELM --> SH
    FE_ELM --> ACT
    FE_ELM --> CHAR
    FE_ELM --> DIAL
    FE_ELM --> PAREN
    FE_ELM --> TRANS
    FE_ELM --> SHOT
```

The `Fountain::Parser` class processes Fountain syntax with configurable options:

| Option | Purpose |
|--------|---------|
| `IgnoreLeadingWhitespaceOption` | Remove leading whitespace from lines |
| `IgnoreTrailingWhiteSpaceOption` | Remove trailing whitespace from lines |
| `JoinAdjacentElementOption` | Merge adjacent elements of same type |
| `ResolveEmphasisOption` | Process **bold**, *italic*, _underline_ markup |

**Sources:** [src/utils/fountain.cpp:109-188](), [src/utils/fountain.h:86-98](), [src/importers/fountainimporter.cpp:66-157]()

### HTML Import Support

The `HtmlImporter` processes HTML files with specific class-based element identification:

```mermaid
graph TB
    HTML["HTML Document"]
    BODY["&lt;body&gt; element"]
    PARAS["&lt;p&gt; elements"]
    
    subgraph "CSS Class Mapping"
        H["class='heading' → SceneHeading"]
        A["class='action' → Action"]
        C["class='character' → Character"] 
        D["class='dialog' → Dialogue"]
        P["class='parenthetical' → Parenthetical"]
        S["class='shot' → Shot"]
        T["class='transition' → Transition"]
    end
    
    HTML --> BODY
    BODY --> PARAS
    PARAS --> H
    PARAS --> A
    PARAS --> C
    PARAS --> D
    PARAS --> P
    PARAS --> S
    PARAS --> T
```

**Sources:** [src/importers/htmlimporter.cpp:81-135]()

### Export Format Options

Multiple export formats are supported with different capabilities:

| Exporter | Format | Copy to Clipboard | Bundle Fonts | Configuration Required |
|----------|--------|-------------------|--------------|----------------------|
| `FountainExporter` | `.fountain` | ✓ | ✗ | ✗ |
| `TextExporter` | `.txt` | ✓ | ✗ | ✓ |
| `HtmlExporter` | `.html` | ✗ | ✓ | ✓ |
| `OdtExporter` | `.odt` | ✗ | ✗ | ✓ |

**Sources:** [src/exporters/fountainexporter.h:45-47](), [src/exporters/textexporter.h:31-33](), [src/exporters/htmlexporter.h:45-46]()

## Report Generation System

### Report Generation Architecture

Reports are generated through a two-stage process: document generation and format output:

```mermaid
graph TB
    subgraph "Input Data"
        DOC["ScriteDocument"]
        SCRIPT["Screenplay"]
        CONFIG["Report Configuration"]
    end
    
    subgraph "Generation Process"
        ARG["AbstractReportGenerator"]
        TXT_DOC["QTextDocument"]
        STD["ScreenplayTextDocument"]
    end
    
    subgraph "Output Formats"  
        PDF["PDF Output<br/>(QPdfWriter/QPrinter)"]
        ODT["ODT Output<br/>(QTextDocumentWriter)"]
    end
    
    subgraph "Rendering Pipeline"
        QTDPP["QTextDocumentPagedPrinter"]
        HEADER["Header Configuration"]
        FOOTER["Footer Configuration"] 
        WATERMARK["Watermark Configuration"]
    end
    
    DOC --> ARG
    SCRIPT --> ARG
    CONFIG --> ARG
    ARG --> TXT_DOC
    ARG --> STD
    
    TXT_DOC --> PDF
    TXT_DOC --> ODT
    
    PDF --> QTDPP
    QTDPP --> HEADER
    QTDPP --> FOOTER
    QTDPP --> WATERMARK
```

**Sources:** [src/interfaces/abstractreportgenerator.cpp:160-287]()

### Report Configuration System

Reports support dynamic configuration through a form-based system using Qt's meta-object properties and class info annotations:

```cpp
// Example configuration annotations
Q_CLASSINFO("maxLettersPerLine_FieldLabel", "Number of characters per line:")
Q_CLASSINFO("maxLettersPerLine_FieldEditor", "IntegerSpinBox")
Q_CLASSINFO("maxLettersPerLine_FieldMinValue", "30")
Q_CLASSINFO("maxLettersPerLine_FieldMaxValue", "150")
```

The configuration system supports multiple editor types including:
- `CheckBox` for boolean options
- `IntegerSpinBox` for numeric ranges
- `MultipleSceneSelector` for scene selection
- `ComboBox` for enumerated choices

**Sources:** [src/interfaces/abstractreportgenerator.cpp:289-314](), [qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml:33-256]()

### Scene Selection and Filtering

Reports can be configured to include specific scenes based on multiple criteria:

```mermaid
graph TB
    subgraph "Scene Selection Criteria"
        LOC_TYPE["Location Type Filter<br/>(INT, EXT, etc.)"]
        LOCATION["Location Filter<br/>(Specific locations)"]
        MOMENT["Moment Filter<br/>(DAY, NIGHT, etc.)"]
        EPISODE["Episode Filter<br/>(Episode numbers)"]
    end
    
    subgraph "Selection Process"
        FILTER["Scene Filter Logic"]
        INDEX["Element Index Selection"]
        CONFIG["Report Configuration"]
    end
    
    LOC_TYPE --> FILTER
    LOCATION --> FILTER
    MOMENT --> FILTER
    EPISODE --> FILTER
    
    FILTER --> INDEX
    INDEX --> CONFIG
```

**Sources:** [qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml:136-175]()

## Integration with Document System

### Document Access Patterns

The import/export system integrates deeply with Scrite's document model:

| Operation | Document Access | Structure Modification | Screenplay Modification |
|-----------|----------------|----------------------|------------------------|
| Import | `document()->reset()` | Creates `StructureElement`s | Creates `ScreenplayElement`s |
| Export | Read-only access | Read-only | Read-only |
| Report Generation | Read-only access | Read-only | Read-only |

**Sources:** [src/interfaces/abstractimporter.cpp:82-124](), [src/interfaces/abstractimporter.cpp:143-182]()

### Canvas Configuration for Imports

When importing screenplays, the system automatically configures the visual canvas to accommodate the imported structure:

```cpp
void AbstractImporter::configureCanvas(int nrBlocks)
{
    Structure *structure = this->document()->structure();
    const qreal requiredSpace = nrBlocks * elementYSpacing + canvasSpaceBuffer;
    if (structure->canvasHeight() < requiredSpace) {
        structure->setCanvasWidth(requiredSpace);
        structure->setCanvasHeight(requiredSpace);
    }
}
```

**Sources:** [src/interfaces/abstractimporter.cpp:133-141]()

### Error Handling and Progress Reporting

All I/O operations provide comprehensive error reporting and progress tracking:

```mermaid
graph TB
    subgraph "Error Management"
        ER["ErrorReport"]
        ERR_MSG["Error Messages"]
        ERR_CLEAR["error()->clear()"]
    end
    
    subgraph "Progress Tracking"
        PR["ProgressReport"] 
        PROG_START["progress()->start()"]
        PROG_TICK["progress()->tick()"]
        PROG_FINISH["progress()->finish()"]
        PROG_TEXT["progress()->setProgressText()"]
    end
    
    subgraph "I/O Operations"
        IMPORT["Import Process"]
        EXPORT["Export Process"]
        REPORT["Report Generation"]
    end
    
    IMPORT --> ER
    EXPORT --> ER
    REPORT --> ER
    
    IMPORT --> PR
    EXPORT --> PR
    REPORT --> PR
```

**Sources:** [src/interfaces/abstractimporter.cpp:64-125](), [src/interfaces/abstractexporter.cpp:97-169](), [src/interfaces/abstractreportgenerator.cpp:130-287]()

---

# Page: Import/Export Framework

# Import/Export Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml
- qml/screenplay/ScreenplayBreakElementsContextMenu.qml
- qml/screenplay/ScreenplaySceneElementsContextMenu.qml
- src/importers/fountainimporter.cpp
- src/importers/fountainimporter.h
- src/importers/htmlimporter.cpp
- src/interfaces/abstractexporter.cpp
- src/interfaces/abstractexporter.h
- src/interfaces/abstractimporter.cpp
- src/interfaces/abstractimporter.h
- src/interfaces/abstractreportgenerator.cpp

</details>



This page documents the core architecture and base classes that enable importing screenplays from external formats and exporting them to various output formats. The framework provides a plugin-based system for supporting multiple file formats and generating reports.

For specific format implementations like Fountain and Final Draft, see [Format Handlers](#6.2). For detailed report generation capabilities, see [Report Generation](#6.3). For the core document model that import/export operations work with, see [Document Model](#4.1).

## Architecture Overview

The import/export framework is built around three abstract base classes that define common interfaces and functionality:

```mermaid
graph TB
    subgraph "External Formats"
        FNT["Fountain Files"]
        FDX["Final Draft Files"] 
        HTML["HTML Files"]
        PDF["PDF Reports"]
        ODT["ODT Documents"]
    end
    
    subgraph "Framework Base Classes"
        ADI["AbstractDeviceIO<br/>Common I/O Interface"]
        AI["AbstractImporter<br/>Import Base Class"]
        AE["AbstractExporter<br/>Export Base Class"] 
        ARG["AbstractReportGenerator<br/>Report Base Class"]
    end
    
    subgraph "Concrete Implementations"
        FI["FountainImporter"]
        FDI["FinalDraftImporter"]
        HI["HtmlImporter"]
        FE["FountainExporter"]
        RPT["Various Reports"]
    end
    
    subgraph "Core Document System"
        DOC["ScriteDocument"]
        SCRIPT["Screenplay"]
        STRUCT["Structure"]
        SCENE["Scene"]
    end
    
    subgraph "Support Systems"
        USER["User Authentication"]
        FEAT["AppFeature System"]
        PROG["ProgressReport"]
        ERR["ErrorReport"]
    end
    
    FNT --> FI
    FDX --> FDI
    HTML --> HI
    
    AI --> FI
    AI --> FDI
    AI --> HI
    AE --> FE
    ARG --> RPT
    
    ADI --> AI
    ADI --> AE
    ADI --> ARG
    
    FI --> DOC
    FDI --> DOC
    HI --> DOC
    FE --> DOC
    RPT --> DOC
    
    USER --> AI
    USER --> AE
    USER --> ARG
    FEAT --> AI
    FEAT --> AE
    FEAT --> ARG
    
    ADI --> PROG
    ADI --> ERR
    
    FE --> FNT
    RPT --> PDF
    RPT --> ODT
```

Sources: [src/interfaces/abstractimporter.h:21-54](), [src/interfaces/abstractexporter.h:21-86](), [src/interfaces/abstractreportgenerator.cpp:34-38]()

## Base Classes

### AbstractDeviceIO

The `AbstractDeviceIO` class provides the foundation for all import/export operations:

| Property | Type | Purpose |
|----------|------|---------|
| `document` | `ScriteDocument*` | Target document for operations |
| `fileName` | `QString` | File path for I/O operations |
| `progress` | `ProgressReport*` | Progress tracking |
| `error` | `ErrorReport*` | Error reporting |

Sources: [src/interfaces/abstractdeviceio.h]()

### AbstractImporter

The `AbstractImporter` class defines the interface for importing external formats into Scrite documents:

```mermaid
graph TD
    subgraph "AbstractImporter Interface"
        AI["AbstractImporter"]
        READ["read()"]
        DOIMPORT["doImport()"]
        CANIMPRT["canImport()"]
        FORMAT["format()"]
        FILTERS["nameFilters()"]
    end
    
    subgraph "Implementation Methods"
        CONFIG["configureCanvas()"]
        CREATE["createScene()"]
        ADD["addSceneElement()"]
    end
    
    subgraph "Feature Management"
        ENABLED["isFeatureEnabled()"]
        USER_CHECK["User Authentication Check"]
        APPFEAT["AppFeature Validation"]
    end
    
    AI --> READ
    READ --> DOIMPORT
    AI --> CANIMPRT
    AI --> FORMAT
    AI --> FILTERS
    AI --> ENABLED
    
    DOIMPORT --> CONFIG
    DOIMPORT --> CREATE
    DOIMPORT --> ADD
    
    ENABLED --> USER_CHECK
    ENABLED --> APPFEAT
```

Key methods include:
- `read()`: Main entry point that orchestrates the import process
- `doImport()`: Pure virtual method implemented by concrete importers
- `canImport()`: Validates if a file can be imported by this importer
- `createScene()`: Helper to create scenes with proper positioning
- `configureCanvas()`: Sets up the structure canvas for imported scenes

Sources: [src/interfaces/abstractimporter.h:21-54](), [src/interfaces/abstractimporter.cpp:25-196]()

### AbstractExporter

The `AbstractExporter` class provides the base for exporting Scrite documents to external formats:

```mermaid
graph TD
    subgraph "AbstractExporter Interface"
        AE["AbstractExporter"]
        WRITE["write()"]
        DOEXPORT["doExport()"]
        FORMAT["format()"]
        CLIPBOARD["canCopyToClipboard()"]
    end
    
    subgraph "Configuration System"
        SETCONF["setConfigurationValue()"]
        GETCONF["getConfigurationValue()"]
        FORMINFO["configurationFormInfo()"]
    end
    
    subgraph "Export Targets"
        FILE["FileTarget"]
        CLIP["ClipboardTarget"]
    end
    
    subgraph "Language Support"
        BUNDLE["languageBundleMap()"]
        TRANS["TransliterationEngine"]
    end
    
    AE --> WRITE
    WRITE --> DOEXPORT
    AE --> FORMAT
    AE --> CLIPBOARD
    
    AE --> SETCONF
    AE --> GETCONF
    AE --> FORMINFO
    
    WRITE --> FILE
    WRITE --> CLIP
    
    AE --> BUNDLE
    BUNDLE --> TRANS
```

The exporter supports two target modes:
- `FileTarget`: Export directly to a file
- `ClipboardTarget`: Export to system clipboard for pasting

Sources: [src/interfaces/abstractexporter.h:21-86](), [src/interfaces/abstractexporter.cpp:23-170]()

### AbstractReportGenerator

The `AbstractReportGenerator` extends `AbstractDeviceIO` for generating formatted reports:

```mermaid
graph TD
    subgraph "AbstractReportGenerator"
        ARG["AbstractReportGenerator"]
        GEN["generate()"]
        DOGEN["doGenerate()"]
        FORMAT_PROP["format Property"]
    end
    
    subgraph "Output Formats"
        PDF["AdobePDF"]
        ODT["OpenDocumentFormat"]
    end
    
    subgraph "Generation Methods"
        DIRECT_PDF["directPrintToPdf()"]
        DIRECT_ODT["directExportToOdf()"]
        TEXT_DOC["QTextDocument Generation"]
    end
    
    subgraph "Document Processing"
        WRITER["QTextDocumentWriter"]
        PRINTER["QTextDocumentPagedPrinter"]
        POLISH["polishOdtContent()"]
    end
    
    ARG --> GEN
    GEN --> DOGEN
    ARG --> FORMAT_PROP
    
    FORMAT_PROP --> PDF
    FORMAT_PROP --> ODT
    
    GEN --> DIRECT_PDF
    GEN --> DIRECT_ODT
    GEN --> TEXT_DOC
    
    TEXT_DOC --> WRITER
    TEXT_DOC --> PRINTER
    ODT --> POLISH
```

Report generators support two primary output formats:
- **AdobePDF**: Direct PDF generation using `QPdfWriter` or `QPrinter`
- **OpenDocumentFormat**: ODT generation with optional content polishing

Sources: [src/interfaces/abstractreportgenerator.cpp:34-388]()

## Import Process Flow

The import process follows a standardized workflow:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant AI as "AbstractImporter"
    participant DOC as "ScriteDocument" 
    participant STRUCT as "Structure"
    participant SCRIPT as "Screenplay"
    
    UI->>AI: read()
    AI->>AI: isFeatureEnabled()
    AI->>DOC: reset()
    AI->>SCRIPT: removeElement() (clear existing)
    AI->>STRUCT: removeElement() (clear existing)
    AI->>AI: doImport(device)
    AI->>AI: configureCanvas()
    loop For each scene
        AI->>AI: createScene()
        AI->>STRUCT: addElement()
        AI->>SCRIPT: addElement()
        loop For each scene element
            AI->>AI: addSceneElement()
        end
    end
    AI->>SCRIPT: setCurrentElementIndex(0)
```

Key steps in the import process:

1. **Feature Validation**: Check if import feature is enabled for the user
2. **Document Reset**: Clear existing content from document
3. **Format-Specific Parsing**: Implemented in `doImport()` by concrete classes
4. **Canvas Configuration**: Set up visual layout space
5. **Scene Creation**: Create scenes with proper positioning
6. **Content Population**: Add scene elements (action, dialogue, etc.)

Sources: [src/interfaces/abstractimporter.cpp:57-125](), [src/interfaces/abstractimporter.cpp:133-196]()

## Export Process Flow

The export process handles both file and clipboard targets:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant AE as "AbstractExporter"
    participant DOC as "ScriteDocument"
    participant DEV as "QIODevice"
    participant CLIP as "QClipboard"
    
    UI->>AE: write(target)
    AE->>AE: isFeatureEnabled()
    alt FileTarget
        AE->>DEV: open(fileName)
    else ClipboardTarget
        AE->>DEV: open(QBuffer)
    end
    AE->>AE: doExport(device)
    AE->>DOC: access document data
    alt ClipboardTarget
        AE->>CLIP: setText(exportedContent)
    end
```

The export system supports:
- **File Export**: Direct output to specified file path
- **Clipboard Export**: Export to system clipboard for pasting into other applications
- **Configuration**: Dynamic property-based configuration system
- **Language Bundling**: Font embedding for multi-language support

Sources: [src/interfaces/abstractexporter.cpp:90-169]()

## Feature Management Integration

The framework integrates with Scrite's user authentication and feature management system:

```mermaid
graph TD
    subgraph "Feature Validation"
        USER["User::instance()"]
        LOGIN["isLoggedIn()"]
        APPFEAT["AppFeature::isEnabled()"]
    end
    
    subgraph "Feature Flags"
        IMPORT["ImportFeature"]
        EXPORT["ExportFeature"] 
        REPORT["ReportFeature"]
        SPECIFIC["format-specific flags"]
    end
    
    subgraph "Import/Export Classes"
        AI["AbstractImporter"]
        AE["AbstractExporter"]
        ARG["AbstractReportGenerator"]
    end
    
    USER --> LOGIN
    LOGIN --> APPFEAT
    APPFEAT --> IMPORT
    APPFEAT --> EXPORT
    APPFEAT --> REPORT
    APPFEAT --> SPECIFIC
    
    AI --> IMPORT
    AI --> SPECIFIC
    AE --> EXPORT
    AE --> SPECIFIC
    ARG --> REPORT
    ARG --> SPECIFIC
```

Each operation validates:
1. User is logged in
2. General feature category is enabled (Import/Export/Report)
3. Specific format feature is enabled (e.g., "import/Fountain")

Sources: [src/interfaces/abstractimporter.cpp:44-55](), [src/interfaces/abstractexporter.cpp:52-62](), [src/interfaces/abstractreportgenerator.cpp:81-92]()

## Configuration System

The framework provides a dynamic configuration system for exports and reports:

| Method | Purpose |
|--------|---------|
| `setConfigurationValue()` | Set property value by name |
| `getConfigurationValue()` | Get property value by name |
| `configurationFormInfo()` | Generate UI form metadata |

The configuration system uses Qt's meta-object system to:
- Dynamically access object properties
- Generate form definitions for UI configuration dialogs
- Validate and convert property values
- Support complex configuration workflows

Sources: [src/interfaces/abstractexporter.cpp:64-88](), [src/interfaces/abstractreportgenerator.cpp:289-314](), [qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml:33-256]()

---

# Page: Format Handlers

# Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sonnet/sonnet/src/core/guesslanguage.cpp
- icons/editor/format_strikethrough.png
- icons/editor/format_strikethrough_inverted.png
- qml/floatingdockpanels/FloatingMarkupToolsDock.qml
- src/exporters/finaldraftexporter.cpp
- src/exporters/finaldraftexporter.h
- src/exporters/fountainexporter.cpp
- src/exporters/fountainexporter.h
- src/exporters/htmlexporter.cpp
- src/exporters/htmlexporter.h
- src/exporters/odtexporter.h
- src/exporters/textexporter.cpp
- src/exporters/textexporter.h
- src/importers/finaldraftimporter.cpp
- src/utils/fountain.cpp
- src/utils/fountain.h

</details>



Format handlers provide specialized support for reading from and writing to specific screenplay file formats. They bridge the gap between Scrite's internal document model and external file formats, handling the complex mapping of screenplay elements, formatting, and metadata. This page covers the implementation of format-specific parsers, writers, and converters.

For information about the broader import/export framework, see [Import/Export Framework](#6.1). For report generation capabilities, see [Report Generation](#6.3).

## Format Handler Architecture

Format handlers operate within Scrite's import/export system, providing format-specific implementations that integrate with the abstract base classes.

```mermaid
graph TB
    subgraph "Import/Export Framework"
        AI["AbstractImporter"]
        AE["AbstractExporter"]
    end
    
    subgraph "Format Handlers"
        FP["Fountain::Parser"]
        FW["Fountain::Writer"]
        FDI["FinalDraftImporter"]
        FDE["FinalDraftExporter"]
        HE["HtmlExporter"]
        TE["TextExporter"]
        OE["OdtExporter"]
    end
    
    subgraph "Core Document System"
        DOC["ScriteDocument"]
        SP["Screenplay"]
        SC["Scene"]
        SE["SceneElement"]
    end
    
    subgraph "External Formats"
        FOUNTAIN[".fountain files"]
        FDX[".fdx files"]
        HTML[".html files"]
        TXT[".txt files"]
        ODT[".odt files"]
    end
    
    AI --> FDI
    AE --> FDE
    AE --> HE
    AE --> TE
    AE --> OE
    
    FP --> DOC
    DOC --> FW
    FDI --> DOC
    DOC --> FDE
    DOC --> HE
    DOC --> TE
    DOC --> OE
    
    FP --> FOUNTAIN
    FOUNTAIN --> FW
    FDI --> FDX
    FDX --> FDE
    HE --> HTML
    TE --> TXT
    OE --> ODT
```

Sources: [src/utils/fountain.h:86-188](), [src/exporters/finaldraftexporter.h:19-70](), [src/importers/finaldraftimporter.cpp:21-235](), [src/exporters/htmlexporter.h:19-57]()

## Fountain Format Handler

The Fountain format handler is implemented in the `Fountain` namespace, providing comprehensive support for the Fountain screenplay markup format through dedicated `Parser` and `Writer` classes.

### Fountain Parser Implementation

The `Fountain::Parser` class converts Fountain text into Scrite's internal document structure:

```mermaid
graph LR
    subgraph "Fountain::Parser Processing Pipeline"
        INPUT["Fountain Text Input"]
        CLEANUP["cleanup()"]
        TITLEPAGE["parseTitlePage()"]
        BODY["parseBody()"]
        
        subgraph "Element Processing"
            FORMAL["processFormalAction()"]
            SCENE["processSceneHeadings()"]
            SHOTS["processShotsAndTransitions()"]
            CHARS["processCharacters()"]
            DIALOGUE["processDialogueAndParentheticals()"]
            ACTION["processAction()"]
        end
        
        subgraph "Post Processing"
            JOIN["joinAdjacentElements()"]
            NOTES["processNotes()"]
            EMPHASIS["processEmphasis()"]
            REMOVE["removeEmptyLines()"]
        end
        
        OUTPUT["Fountain::Element List"]
    end
    
    INPUT --> CLEANUP
    CLEANUP --> TITLEPAGE
    CLEANUP --> BODY
    BODY --> FORMAL
    FORMAL --> SCENE
    SCENE --> SHOTS
    SHOTS --> CHARS
    CHARS --> DIALOGUE
    DIALOGUE --> ACTION
    ACTION --> JOIN
    JOIN --> NOTES
    NOTES --> EMPHASIS
    EMPHASIS --> REMOVE
    REMOVE --> OUTPUT
```

The parser supports configurable options defined in `Fountain::Parser::Options`:

| Option | Purpose |
|--------|---------|
| `IgnoreLeadingWhitespaceOption` | Removes leading whitespace from lines |
| `IgnoreTrailingWhiteSpaceOption` | Removes trailing whitespace from lines |
| `JoinAdjacentElementOption` | Merges adjacent elements of same type |
| `ResolveEmphasisOption` | Processes markdown-style emphasis |

Sources: [src/utils/fountain.h:86-138](), [src/utils/fountain.cpp:109-132](), [src/utils/fountain.cpp:286-307]()

### Fountain Element Types

The `Fountain::Element` structure represents parsed screenplay elements:

```mermaid
graph TB
    subgraph "Fountain::Element Types"
        SCENE["SceneHeading"]
        ACTION["Action"]
        CHAR["Character"]
        DIALOGUE["Dialogue"]
        PAREN["Parenthetical"]
        TRANS["Transition"]
        SHOT["Shot"]
        LYRICS["Lyrics"]
        BREAK["PageBreak/LineBreak"]
        SECTION["Section"]
        SYNOPSIS["Synopsis"]
    end
    
    subgraph "Element Properties"
        TEXT["text"]
        CENTERED["isCentered"]
        SCENENUM["sceneNumber"]
        DEPTH["sectionDepth"]
        NOTES["notes"]
        FORMATS["formats"]
    end
    
    SCENE --> TEXT
    ACTION --> TEXT
    ACTION --> CENTERED
    CHAR --> TEXT
    DIALOGUE --> TEXT
    DIALOGUE --> FORMATS
    PAREN --> TEXT
    SCENE --> SCENENUM
    SECTION --> DEPTH
    ACTION --> NOTES
    DIALOGUE --> NOTES
```

Sources: [src/utils/fountain.h:34-69](), [src/utils/fountain.cpp:32-107]()

### Fountain Writer Implementation

The `Fountain::Writer` class converts Scrite's internal format back to Fountain text:

```mermaid
graph LR
    subgraph "Fountain::Writer Generation"
        INPUT["Screenplay/Scene/Element"]
        POPULATE["populateBody()"]
        TITLEPAGE["Title Page Fields"]
        BODY["Element List"]
        
        subgraph "Element Writers"
            WSH["writeSceneHeading()"]
            WA["writeAction()"]
            WC["writeCharacter()"]
            WD["writeDialogue()"]
            WP["writeParenthetical()"]
            WST["writeShotOrTransition()"]
        end
        
        OUTPUT["Fountain Text Output"]
    end
    
    INPUT --> POPULATE
    POPULATE --> TITLEPAGE
    POPULATE --> BODY
    BODY --> WSH
    BODY --> WA
    BODY --> WC
    BODY --> WD
    BODY --> WP
    BODY --> WST
    WSH --> OUTPUT
    WA --> OUTPUT
    WC --> OUTPUT
    WD --> OUTPUT
    WP --> OUTPUT
    WST --> OUTPUT
    TITLEPAGE --> OUTPUT
```

The writer supports options for strict syntax compliance and emphasis encoding:

- `StrictSyntaxOption`: Uses explicit markers (., @, !, >) for element types
- `EmphasisOption`: Converts text formatting to Markdown-style emphasis

Sources: [src/utils/fountain.h:140-188](), [src/utils/fountain.cpp:873-1035](), [src/utils/fountain.cpp:1043-1216]()

## Final Draft Format Handler

The Final Draft format handler processes FDX (Final Draft XML) files, handling the complex XML structure used by Final Draft software.

### Final Draft Import Process

The `FinalDraftImporter` class parses FDX XML structure:

```mermaid
graph TB
    subgraph "FinalDraftImporter Processing"
        XML["FDX XML File"]
        PARSE["QDomDocument parsing"]
        VALIDATE["Version validation"]
        CONTENT["Content element extraction"]
        
        subgraph "Special Processing"
            OMITTED["fixOmittedScenes()"]
            PARAGRAPHS["Paragraph processing"]
        end
        
        subgraph "Element Mapping"
            HEADING["Scene Heading → Scene"]
            ACTION["Action → SceneElement"]
            CHAR["Character → SceneElement"]
            DIALOGUE["Dialogue → SceneElement"]
            PAREN["Parenthetical → SceneElement"]
        end
        
        OUTPUT["ScriteDocument"]
    end
    
    XML --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CONTENT
    CONTENT --> OMITTED
    OMITTED --> PARAGRAPHS
    PARAGRAPHS --> HEADING
    PARAGRAPHS --> ACTION
    PARAGRAPHS --> CHAR
    PARAGRAPHS --> DIALOGUE
    PARAGRAPHS --> PAREN
    HEADING --> OUTPUT
    ACTION --> OUTPUT
    CHAR --> OUTPUT
    DIALOGUE --> OUTPUT
    PAREN --> OUTPUT
```

The importer handles several FDX-specific features:

| Feature | Implementation |
|---------|---------------|
| Text Formatting | Parses `Style` attributes (Bold, Italic, Underline, Strikeout) |
| Scene Properties | Extracts title, color, and synopsis from `SceneProperties` |
| Omitted Scenes | Restructures nested `OmittedScene` elements |
| Color Codes | Converts FDX hex color format `#RRGGRRGGBB` |

Sources: [src/importers/finaldraftimporter.cpp:40-235](), [src/importers/finaldraftimporter.cpp:237-321]()

### Final Draft Export Process

The `FinalDraftExporter` generates FDX XML with comprehensive formatting support:

```mermaid
graph TB
    subgraph "FinalDraftExporter Generation"
        DOC["ScriteDocument"]
        ROOT["FinalDraft root element"]
        CONTENT["Content element"]
        
        subgraph "Paragraph Generation"
            SCENE["Scene paragraphs"]
            ELEMENTS["SceneElement paragraphs"]
            FORMATS["Text formatting"]
            LANG["Language marking"]
        end
        
        subgraph "Metadata Generation"
            SMART["SmartType elements"]
            CHARS["Characters list"]
            TIMES["TimesOfDay list"]
            INTROS["SceneIntros list"]
        end
        
        OUTPUT["FDX XML File"]
    end
    
    DOC --> ROOT
    ROOT --> CONTENT
    CONTENT --> SCENE
    CONTENT --> ELEMENTS
    ELEMENTS --> FORMATS
    FORMATS --> LANG
    
    ROOT --> SMART
    SMART --> CHARS
    SMART --> TIMES
    SMART --> INTROS
    
    SCENE --> OUTPUT
    ELEMENTS --> OUTPUT
    SMART --> OUTPUT
```

The exporter provides configuration options:

- `markLanguagesExplicitly`: Marks text fragments with language attributes
- `useScriteFonts`: Uses Scrite's configured language fonts
- `includeSceneSynopsis`: Includes scene synopsis in SceneProperties

Sources: [src/exporters/finaldraftexporter.cpp:63-351](), [src/exporters/finaldraftexporter.h:31-68]()

## HTML Format Handler

The `HtmlExporter` generates web-ready HTML with comprehensive CSS styling and font support.

### HTML Export Architecture

```mermaid
graph TB
    subgraph "HtmlExporter Processing"
        DOC["ScriteDocument"]
        STYLES["CSS Style Generation"]
        FONTS["Font Bundling"]
        CONTENT["HTML Content Generation"]
        
        subgraph "Style Processing"
            ELEMENTS["Element Styles"]
            COLORS["Color Conversion"]
            MARGINS["Margin Calculation"]
            ALIGNMENT["Text Alignment"]
        end
        
        subgraph "Content Processing"
            SCENES["Scene Processing"]
            PARAGRAPHS["Paragraph Generation"]
            FORMATS["Text Formatting"]
            LANGS["Language Spans"]
        end
        
        OUTPUT["HTML File + Fonts"]
    end
    
    DOC --> STYLES
    DOC --> FONTS
    DOC --> CONTENT
    
    STYLES --> ELEMENTS
    ELEMENTS --> COLORS
    ELEMENTS --> MARGINS
    ELEMENTS --> ALIGNMENT
    
    CONTENT --> SCENES
    SCENES --> PARAGRAPHS
    PARAGRAPHS --> FORMATS
    FORMATS --> LANGS
    
    STYLES --> OUTPUT
    FONTS --> OUTPUT
    CONTENT --> OUTPUT
```

The HTML exporter handles several complex formatting requirements:

| Feature | Implementation |
|---------|---------------|
| Page Layout | Converts page dimensions to CSS pixels |
| Element Styling | Maps `SceneElementFormat` to CSS classes |
| Text Formatting | Converts `QTextLayout::FormatRange` to inline styles |
| Font Bundling | Copies font files and generates `@font-face` rules |
| Language Support | Creates CSS classes for different scripts |

Sources: [src/exporters/htmlexporter.cpp:61-368](), [src/exporters/htmlexporter.h:19-57]()

## Text and Other Format Handlers

### Text Format Handler

The `TextExporter` provides simple plain text export with configurable formatting:

```mermaid
graph LR
    subgraph "TextExporter Features"
        INPUT["ScriteDocument"]
        CONFIG["Configuration Options"]
        PROCESSING["Text Processing"]
        OUTPUT["Plain Text File"]
        
        subgraph "Configuration"
            CHARS["maxLettersPerLine"]
            NUMBERS["includeSceneNumbers"]
            BREAKS["includeEpisodeAndActBreaks"]
            SYNOPSIS["includeSceneSynopsis"]
        end
        
        subgraph "Processing Functions"
            WRAP["breakStringIntoLines()"]
            JUSTIFY["adjustSpacesToLength()"]
            MARGINS["Margin calculation"]
        end
    end
    
    INPUT --> CONFIG
    CONFIG --> CHARS
    CONFIG --> NUMBERS
    CONFIG --> BREAKS
    CONFIG --> SYNOPSIS
    
    CONFIG --> PROCESSING
    PROCESSING --> WRAP
    PROCESSING --> JUSTIFY
    PROCESSING --> MARGINS
    
    PROCESSING --> OUTPUT
```

Sources: [src/exporters/textexporter.cpp:81-236](), [src/exporters/textexporter.h:19-80]()

### ODT Format Handler

The `OdtExporter` extends `AbstractTextDocumentExporter` to generate OpenDocument Text files compatible with word processors:

- Inherits text document generation capabilities
- Supports scene number inclusion
- Generates structured document format for office suites

Sources: [src/exporters/odtexporter.h:19-50]()

## Format Handler Integration

Format handlers integrate with the import/export system through standardized interfaces and shared utilities:

```mermaid
graph TB
    subgraph "Integration Points"
        ABSTRACT["AbstractImporter/AbstractExporter"]
        PROGRESS["Progress tracking"]
        ERROR["Error handling"]
        CONFIG["Configuration UI"]
        
        subgraph "Shared Utilities"
            FOUNTAIN_NS["Fountain namespace"]
            TRANSLITERATION["TransliterationEngine"]
            FORMATTING["ScreenplayFormat"]
            DOCUMENT["ScriteDocument"]
        end
        
        subgraph "Format Handlers"
            FH1["FountainExporter"]
            FH2["FinalDraftImporter"]
            FH3["HtmlExporter"]
            FH4["TextExporter"]
        end
    end
    
    ABSTRACT --> FH1
    ABSTRACT --> FH2
    ABSTRACT --> FH3
    ABSTRACT --> FH4
    
    FH1 --> FOUNTAIN_NS
    FH2 --> TRANSLITERATION
    FH3 --> FORMATTING
    FH4 --> DOCUMENT
    
    ABSTRACT --> PROGRESS
    ABSTRACT --> ERROR
    ABSTRACT --> CONFIG
```

All format handlers provide:

- **Progress Tracking**: Integration with `AbstractDeviceIOTask::progress()`
- **Error Handling**: Standardized error reporting through `AbstractDeviceIOTask::error()`
- **Configuration**: Q_CLASSINFO metadata for automatic UI generation
- **Metadata**: Format description, file filters, and capability flags

Sources: [src/exporters/fountainexporter.h:19-58](), [src/exporters/finaldraftexporter.h:31-68](), [src/exporters/htmlexporter.h:31-56](), [src/exporters/textexporter.h:35-64]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/WaitDialog.qml
- qml/dialogs/exportconfigurationdialog/impl_ExportConfigurationDialog.qml
- qml/dialogs/reportconfigurationdialog/impl_ReportConfigurationDialog.qml
- src/core/pdfexportablegraphicsscene.cpp
- src/core/pdfexportablegraphicsscene.h
- src/core/scrite.cpp
- src/core/scrite.h
- src/exporters/characterrelationshipsgraphexporter.cpp
- src/exporters/characterrelationshipsgraphexporter_p.cpp
- src/exporters/structureexporter.cpp
- src/exporters/structureexporter.h
- src/exporters/structureexporter_p.cpp
- src/exporters/structureexporter_p.h
- src/reports/progressreport.cpp
- src/reports/progressreport.h
- src/reports/statisticsreport.cpp
- src/reports/statisticsreport.h
- src/reports/statisticsreport_p.cpp
- src/reports/statisticsreport_p.h
- src/reports/twocolumnreport.cpp
- src/reports/twocolumnreport.h

</details>



The report generation system provides comprehensive analysis and formatted output capabilities for Scrite documents. This system generates various types of reports including statistics analysis, formatted screenplay output, and visual structure exports. For information about the underlying import/export framework, see [Import/Export Framework](#6.1).

## System Architecture

The report generation system is built on the `AbstractReportGenerator` base class and integrates with Scrite's text processing and document systems to produce formatted output in PDF and ODT formats.

### Core Report System

```mermaid
graph TB
    subgraph "Report Generation System"
        ARG["AbstractReportGenerator<br/>Base Class"]
        TCR["TwoColumnReport<br/>Screenplay Formatting"]
        SR["StatisticsReport<br/>Analysis & Charts"]
        SE["StructureExporter<br/>Visual Canvas Export"]
    end
    
    subgraph "Supporting Systems"
        STD["ScreenplayTextDocument<br/>Text Rendering"]
        PR["ProgressReport<br/>Progress Tracking"]
        RCD["ReportConfigurationDialog<br/>User Interface"]
    end
    
    subgraph "Output Formats"
        PDF["PDF Output<br/>QPdfWriter"]
        ODT["ODT Output<br/>QTextDocument"]
    end
    
    ARG --> TCR
    ARG --> SR
    ARG --> SE
    
    TCR --> STD
    SR --> STD
    SE --> PDF
    
    ARG --> PR
    ARG --> RCD
    
    STD --> PDF
    STD --> ODT
```

Sources: [src/reports/twocolumnreport.h:17-193](), [src/reports/statisticsreport.h:28-244](), [src/exporters/structureexporter.h:19-84]()

### Report Configuration System

The report system provides a unified configuration interface through QML dialogs that dynamically generate form fields based on report-specific properties.

```mermaid
graph LR
    subgraph "Configuration Flow"
        UI["ReportConfigurationDialog"]
        FI["FormInfo Generation"]
        FE["Field Editors"]
        RG["Report Generator"]
    end
    
    subgraph "Field Editor Types"
        CB["CheckBox Editor"]
        IS["IntegerSpinBox Editor"]
        TB["TextBox Editor"]
        MS["MultipleSelector Editors"]
    end
    
    UI --> FI
    FI --> FE
    FE --> CB
    FE --> IS
    FE --> TB
    FE --> MS
    FE --> RG
```

Sources: [qml/dialogs/reportconfigurationdialog/impl_ReportConfigurationDialog.qml:28-374]()

## Report Types and Generators

### TwoColumnReport

The `TwoColumnReport` class generates formatted screenplay output in a two-column layout, commonly used for video/audio production scripts.

**Key Configuration Properties:**
- `Layout` enum: `VideoAudioLayout`, `EverythingLeft`, `EverythingRight`
- `leftColumnWidth`: Column width distribution (0.2-0.8 range)
- `generateTitlePage`: Include title page generation
- Scene filtering by characters, tags, episodes, and scene indexes

**Generation Process:**
1. Creates `QTextTable` with configurable column widths
2. Processes screenplay elements with layout-specific placement
3. Applies character dialogue highlighting if enabled
4. Supports page breaks and formatting preservation

Sources: [src/reports/twocolumnreport.h:32-191](), [src/reports/twocolumnreport.cpp:170-557]()

### StatisticsReport

The `StatisticsReport` generates comprehensive analysis with visual charts and statistical breakdowns.

**Key Features:**
- Text distribution analysis (Action, Dialogue, Heading percentages)
- Character dialogue distribution with ranking
- Scene, Act, and Episode length analysis
- Character and location presence graphs
- Timeline visualizations with beat tracking

**Internal Text Processing:**
The report uses a separate `QTextDocument` for accurate measurements:

```mermaid
graph TD
    subgraph "Statistics Generation"
        STD["m_textDocument<br/>QTextDocument"]
        TBM["m_textBlockMap<br/>QMap<QObject*, QTextBlock>"]
        PL["pixelLength() calculations"]
        TL["timeLength() conversions"]
    end
    
    subgraph "Distribution Analysis"
        TD["textDistribution()"]
        DD["dialogueDistribution()"]
        SD["sceneDistribution()"]
        AD["actDistribution()"]
    end
    
    STD --> TBM
    TBM --> PL
    PL --> TL
    
    PL --> TD
    PL --> DD
    PL --> SD
    PL --> AD
```

Sources: [src/reports/statisticsreport.h:114-244](), [src/reports/statisticsreport.cpp:409-685]()

### StructureExporter

The `StructureExporter` creates PDF exports of the visual structure canvas, rendering index cards, annotations, and relationships.

**Visual Elements Rendered:**
- `StructureIndexCard`: Scene index cards with content
- `StructureIndexCardConnector`: Relationship arrows
- `StructureEpisodeBox` and `StructureIndexCardGroup`: Grouping containers
- `StructureAnnotation` variants: Text, URL, Image, Line, Oval annotations

Sources: [src/exporters/structureexporter.h:19-84](), [src/exporters/structureexporter_p.h:25-145]()

## Configuration and UI System

### Dynamic Form Generation

Reports expose their configuration properties through Qt's meta-object system using `Q_CLASSINFO` macros:

```cpp
Q_CLASSINFO("layout_FieldGroup", "Layout")
Q_CLASSINFO("layout_FieldLabel", "Page layout")
Q_CLASSINFO("layout_FieldEditor", "TwoColumnLayoutSelector")
Q_PROPERTY(Layout layout READ layout WRITE setLayout NOTIFY layoutChanged)
```

The UI system automatically generates appropriate editors based on the `FieldEditor` specification.

**Supported Editor Types:**
- `CheckBox`: Boolean properties
- `IntegerSpinBox`: Numeric ranges with min/max validation
- `TextBox`: String input fields
- `MultipleCharacterNameSelector`: Character selection from document
- `MultipleSceneSelector`: Scene filtering options
- `TwoColumnLayoutSelector`: Layout-specific controls

Sources: [qml/dialogs/reportconfigurationdialog/impl_ReportConfigurationDialog.qml:322-348]()

### Feature-Based Access Control

The system integrates with Scrite's subscription model through `AppFeature` components that control access to report generation and saving capabilities:

```qml
property AppFeature reportSaveFeature: AppFeature {
    featureName: report ? "report/" + report.title.toLowerCase() + "/save" : "report"
}
```

Sources: [qml/dialogs/reportconfigurationdialog/impl_ReportConfigurationDialog.qml:358-360]()

## Generation Workflow

### Report Generation Process

```mermaid
sequenceDiagram
    participant UI as "ReportConfigurationDialog"
    participant RG as "Report Generator"
    participant PR as "ProgressReport"
    participant STD as "ScreenplayTextDocument"
    participant Output as "PDF/ODT Output"
    
    UI->>RG: configure properties
    UI->>RG: generate()
    RG->>PR: start progress tracking
    RG->>STD: prepare text document
    RG->>RG: doGenerate(QTextDocument*)
    RG->>Output: write formatted content
    RG->>PR: finish progress
    RG->>UI: return success/failure
```

Sources: [qml/dialogs/reportconfigurationdialog/impl_ReportConfigurationDialog.qml:290-316]()

### Error Handling and Progress Tracking

The system provides comprehensive error reporting through the `ErrorReport` interface and real-time progress updates via `ProgressReport`:

**Progress Tracking Methods:**
- `setProgressStep(qreal)`: Define increment size
- `tick()`: Advance progress by one step
- `setProgressText(QString)`: Update status message
- Progress updates trigger UI refresh through Qt signals

Sources: [src/reports/progressreport.h:22-87](), [src/reports/progressreport.cpp:137-186]()

### Output Format Support

Reports support multiple output formats with format-specific optimizations:

**PDF Generation:**
- Direct rendering via `QPdfWriter` for vector graphics
- Custom DPI scaling for print quality
- Embedded fonts and proper typography

**ODT Generation:**
- QTextDocument-based generation
- Post-processing for complex layouts (e.g., page breaks in tables)
- LibreOffice-compatible formatting

Sources: [src/reports/twocolumnreport.cpp:559-600]()

The report generation system provides a flexible, extensible framework for creating various types of screenplay analysis and formatted output, with comprehensive UI support and progress tracking throughout the generation process.

---

# Page: Library Service

# Library Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/importers/openfromlibrary.cpp
- src/importers/openfromlibrary.h

</details>



## Purpose and Scope

The Library Service provides access to remote content libraries containing screenplay templates and sample screenplays that users can download and open in Scrite. This system enables users to start new projects from professionally formatted templates or explore example screenplays for learning purposes.

The Library Service operates as a specialized component within the import/export framework (see [Import/Export Framework](#6.1)) but differs from standard file importers as it fetches content from remote servers rather than local files. For information about other import/export capabilities, see [Format Handlers](#6.2).

## System Architecture

The Library Service consists of two primary components: the `LibraryService` class that manages the overall library operations, and the `Library` class that handles individual content collections.

### Library Service Architecture

```mermaid
graph TB
    subgraph "UI Layer"
        UI["QML Interface"]
    end
    
    subgraph "Service Layer"
        LS[LibraryService]
        LSORT[LibraryServiceOpenRecordTask]
    end
    
    subgraph "Data Models"
        LIB_SCREEN[Library<br/>Screenplays]
        LIB_TEMP[Library<br/>Templates]
    end
    
    subgraph "Network Layer"
        SSRAC[ScriptalayScreenplaysRestApiCall]
        STRAC[ScriptalayTemplatesRestApiCall]
        NAM[NetworkAccessManager]
    end
    
    subgraph "Integration"
        AI[AbstractImporter<br/>Base Class]
        SD[ScriteDocument]
        USER[User<br/>Authentication]
    end
    
    UI --> LS
    LS --> LIB_SCREEN
    LS --> LIB_TEMP
    LS --> LSORT
    
    LIB_SCREEN --> SSRAC
    LIB_TEMP --> STRAC
    
    SSRAC --> NAM
    STRAC --> NAM
    LSORT --> NAM
    
    AI --> LS
    LSORT --> SD
    LIB_SCREEN --> USER
    LIB_TEMP --> USER
```

Sources: [src/importers/openfromlibrary.h:28-67](), [src/importers/openfromlibrary.cpp:25-55]()

## Core Components

### LibraryService Class

The `LibraryService` class extends `AbstractImporter` and serves as the main interface for library operations. It provides access to two singleton `Library` instances for screenplays and templates.

| Method | Purpose |
|--------|---------|
| `screenplays()` | Returns singleton Library instance for screenplays |
| `templates()` | Returns singleton Library instance for templates |
| `reload()` | Refreshes both library collections |
| `openScreenplayAt(int)` | Downloads and opens screenplay at specified index |
| `openTemplateAt(int)` | Downloads and opens template at specified index |

The service maintains a `busy` state that reflects the combined activity of both libraries and any ongoing import operations.

Sources: [src/importers/openfromlibrary.h:28-67](), [src/importers/openfromlibrary.cpp:30-71]()

### Library Class

The `Library` class implements `QAbstractListModel` to provide a data model for QML interfaces. Each Library instance represents either screenplays or templates collection.

#### Library Properties and Methods

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `type` | `Library::Type` | Either `Screenplays` or `Templates` |
| `count` | `int` | Number of records in the library |
| `busy` | `bool` | Indicates if library is fetching data |
| `baseUrl` | `QUrl` | Base URL for relative record URLs |
| `recordAt(int)` | `QJsonObject` | Returns record data at index |
| `reload()` | method | Refreshes library data from server |

Sources: [src/importers/openfromlibrary.h:69-119](), [src/importers/openfromlibrary.cpp:115-224]()

## Operation Workflow

### Content Fetching Process

```mermaid
sequenceDiagram
    participant UI as "QML Interface"
    participant LS as "LibraryService"
    participant LIB as "Library"
    participant API as "RestApiCall"
    participant NAM as "NetworkAccessManager"
    
    UI->>LS: reload()
    LS->>LIB: reload()
    LIB->>LIB: setRecords(empty)
    LIB->>API: ScriptalayScreenplaysRestApiCall()
    API->>NAM: GET request to server
    NAM-->>API: JSON response
    API-->>LIB: records array
    LIB->>LIB: setRecords(array)
    LIB-->>UI: busyChanged(false)
```

Sources: [src/importers/openfromlibrary.cpp:152-187]()

### Content Download and Import Process

The system uses a dedicated task class `LibraryServiceOpenRecordTask` to handle the asynchronous download and import of library content.

#### Download Workflow

```mermaid
graph TD
    START[User selects content] --> CHECK{Check if blank template}
    CHECK -->|Yes| RESET[ScriteDocument::reset]
    CHECK -->|No| FETCH[Fetch from URL]
    
    FETCH --> DOWNLOAD[NetworkAccessManager::get]
    DOWNLOAD --> VALIDATE{Validate response}
    
    VALIDATE -->|Success| TEMP[Create temporary file]
    VALIDATE -->|Error| ERROR[Set error message]
    
    TEMP --> OPEN[ScriteDocument::openAnonymously]
    OPEN --> CONFIG{Check library type}
    
    CONFIG -->|Template| TEMPLATE_CONFIG[Configure for template use]
    CONFIG -->|Screenplay| SCREENPLAY_CONFIG[Mark as from Scriptalay]
    
    TEMPLATE_CONFIG --> COMPLETE[Complete import]
    SCREENPLAY_CONFIG --> COMPLETE
    RESET --> COMPLETE
    ERROR --> COMPLETE
    
    COMPLETE --> CLEANUP[Delete task]
```

Sources: [src/importers/openfromlibrary.cpp:226-320]()

## Integration Points

### Authentication Integration

The Library system requires user authentication to access remote content. Libraries automatically reload when session tokens become available.

```cpp
connect(RestApi::instance(), &RestApi::sessionTokenAvailable, 
        this, &Library::reload);
```

Libraries check authentication status before fetching records and will not operate without valid login credentials.

Sources: [src/importers/openfromlibrary.cpp:119](), [src/importers/openfromlibrary.cpp:160-162]()

### Document Integration

When content is successfully downloaded, the system integrates with `ScriteDocument` to open the content:

- **Templates**: Reset document to defaults, configure for beat board layout, apply user formatting preferences
- **Screenplays**: Mark document as originating from Scriptalay service for tracking purposes

Sources: [src/importers/openfromlibrary.cpp:303-318]()

### Network Access

The system uses the shared `NetworkAccessManager` instance for all HTTP operations, ensuring consistent network behavior across the application.

Sources: [src/importers/openfromlibrary.cpp:25-28](), [src/importers/openfromlibrary.cpp:247](), [src/importers/openfromlibrary.cpp:264]()

## Special Handling

### Template Default Entry

The templates library automatically prepends a "Blank Document" entry that creates a new empty document without requiring network access. This provides users with a quick way to start fresh projects.

Sources: [src/importers/openfromlibrary.cpp:193-205](), [src/importers/openfromlibrary.cpp:240-244]()

### Activity Logging

The system logs user interactions with library content for analytics purposes, distinguishing between template and screenplay usage.

Sources: [src/importers/openfromlibrary.cpp:270-272]()

---

# Page: Network & User Management

# Network & User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/UserAccountDialog.qml
- qml/dialogs/useraccountdialog/AccountEmailScreen.qml
- qml/dialogs/useraccountdialog/UserProfileScreen.qml
- qml/helpers/UserAccountToolButton.qml
- src/network/restapicall.cpp
- src/network/restapicall.h
- src/network/user.cpp
- src/network/user.h

</details>



This document covers Scrite's network communication and user management systems, including user authentication, account management, subscription handling, and cloud-based feature access control. The system manages user sessions, device activations, subscription plans, and provides a REST API framework for communicating with Scrite's backend services.

For information about the core application architecture, see [Application Architecture](#2). For details about UI components and their data binding, see [User Interface](#3).

## Architecture Overview

The network and user management system consists of several interconnected components that handle authentication, API communication, and subscription-based feature access. The system is built around a singleton `User` class that manages account state and coordinates with various REST API services.

```mermaid
graph TB
    subgraph "User Management Core"
        USER["User (Singleton)"]
        USERINFO["UserInfo"]
        USERSUB["UserSubscriptionInfo"]
        USERINSTALL["UserInstallationInfo"]
        USERMSG["UserMessage"]
    end
    
    subgraph "REST API Layer"
        RESTAPI["RestApi (Singleton)"]
        RESTAPICALL["RestApiCall (Base)"]
        APICALLQUEUE["RestApiCallQueue"]
        NAM["NetworkAccessManager"]
    end
    
    subgraph "Specific API Calls"
        USERME["UserMeRestApiCall"]
        CHECKUSER["AppCheckUserRestApiCall"]
        ACTIVATE["AppActivateDeviceRestApiCall"]
        SESSIONNEW["SessionNewRestApiCall"]
        INSTALLUPDATE["InstallationUpdateRestApiCall"]
    end
    
    subgraph "Feature Management"
        APPFEATURE["AppFeature"]
        SCRITE["Scrite::AppFeature (Enum)"]
    end
    
    subgraph "Local Storage"
        LOCALSTORAGE["LocalStorage"]
        SESSIONTOKEN["sessionToken"]
        LOGINTOKEN["loginToken"]
        USERDATA["user data"]
    end
    
    subgraph "UI Components"
        USERACCOUNTDIALOG["UserAccountDialog"]
        USERPROFILESCREEN["UserProfileScreen"]
        USERACCOUNTTOOLBUTTON["UserAccountToolButton"]
    end
    
    USER --> USERINFO
    USER --> USERSUB
    USER --> USERINSTALL
    USER --> USERMSG
    
    RESTAPI --> APICALLQUEUE
    RESTAPICALL --> NAM
    APICALLQUEUE --> RESTAPICALL
    
    USERME --> RESTAPICALL
    CHECKUSER --> RESTAPICALL
    ACTIVATE --> RESTAPICALL
    SESSIONNEW --> RESTAPICALL
    INSTALLUPDATE --> RESTAPICALL
    
    USER --> USERME
    USER --> LOCALSTORAGE
    
    APPFEATURE --> USER
    APPFEATURE --> SCRITE
    
    USERACCOUNTDIALOG --> USER
    USERPROFILESCREEN --> USER
    USERACCOUNTTOOLBUTTON --> USER
    
    LOCALSTORAGE --> SESSIONTOKEN
    LOCALSTORAGE --> LOGINTOKEN
    LOCALSTORAGE --> USERDATA
```

**Sources:** [src/network/user.h:404-472](), [src/network/restapicall.h:33-71](), [src/network/user.cpp:412-449](), [src/network/restapicall.cpp:33-106]()

## User Authentication System

The authentication system manages user login state, session tokens, and device activation through a multi-step process. The `User` singleton class coordinates authentication state across the application.

```mermaid
sequenceDiagram
    actor U as "User"
    participant UI as "AccountEmailScreen"
    participant CU as "AppCheckUserRestApiCall"
    participant AD as "AppActivateDeviceRestApiCall"
    participant SN as "SessionNewRestApiCall"
    participant UM as "UserMeRestApiCall"
    participant LS as "LocalStorage"
    participant US as "User Singleton"
    
    U->>UI: "Enter email & details"
    UI->>CU: "call()"
    CU-->>UI: "User exists/new user"
    
    UI->>AD: "setActivationCode()"
    AD->>AD: "call()"
    AD-->>LS: "Store tokens"
    AD-->>US: "loadInfoUsingRestApiCall()"
    
    US->>UM: "call()"
    UM-->>LS: "Store user data"
    UM-->>US: "setInfo(UserInfo)"
    
    Note over SN: "Background token refresh"
    SN->>SN: "call()"
    SN-->>LS: "Update sessionToken"
```

**Sources:** [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:218-251](), [src/network/restapicall.cpp:814-846](), [src/network/user.cpp:412-449](), [src/network/restapicall.cpp:869-880]()

### Authentication Flow Components

The authentication process involves several key classes:

- **`AppCheckUserRestApiCall`**: Validates user email and collects initial profile information
- **`AppActivateDeviceRestApiCall`**: Activates the current device installation with an activation code
- **`SessionNewRestApiCall`**: Creates new session tokens for authenticated API access
- **`UserMeRestApiCall`**: Retrieves and updates user profile information

Authentication tokens are managed through `LocalStorage`:
- `loginToken`: Long-term authentication token
- `sessionToken`: Short-term access token for API calls
- `userId`: User identifier for session validation

**Sources:** [src/network/restapicall.h:309-364](), [src/network/restapicall.h:410-438](), [src/network/restapicall.h:748-770](), [src/network/restapicall.h:458-486]()

## REST API Communication Layer

The REST API system provides a structured framework for communicating with Scrite's backend services. All API communication flows through the `RestApi` singleton and uses the `RestApiCall` base class.

```mermaid
graph TB
    subgraph "API Call Lifecycle"
        CREATE["RestApiCall Created"]
        QUEUE["queue(RestApiCallQueue)"]
        CALL["call()"]
        REQUEST["HTTP Request"]
        RESPONSE["HTTP Response"]
        PARSE["Parse JSON"]
        FINISHED["finished() signal"]
    end
    
    subgraph "Request Processing"
        COMPILE["LocalStorage::compile(data)"]
        HEADERS["Add Headers (key, token, did, cid)"]
        URL["Build URL with endpoint"]
        NETWORK["NetworkAccessManager"]
    end
    
    subgraph "Response Handling"
        SUCCESS["Success Response"]
        ERROR["Error Response"]
        NETWORKERR["Network Error"]
        TOKENERR["Token Error"]
        REFRESH["Request Token Refresh"]
    end
    
    CREATE --> QUEUE
    QUEUE --> CALL
    CALL --> COMPILE
    COMPILE --> HEADERS
    HEADERS --> URL
    URL --> REQUEST
    REQUEST --> NETWORK
    NETWORK --> RESPONSE
    RESPONSE --> PARSE
    PARSE --> SUCCESS
    PARSE --> ERROR
    PARSE --> NETWORKERR
    ERROR --> TOKENERR
    TOKENERR --> REFRESH
    SUCCESS --> FINISHED
    ERROR --> FINISHED
    NETWORKERR --> FINISHED
```

**Sources:** [src/network/restapicall.cpp:218-316](), [src/network/restapicall.cpp:411-430](), [src/network/restapicall.cpp:336-380]()

### API Call Queue Management

The `RestApiCallQueue` system ensures ordered execution of API calls, particularly important for session management:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `RestApiCallQueue` | Sequential execution of API calls | `enqueue()`, `remove()`, `callNext()` |
| `RestApi::sessionApiQueue()` | Queue for session-related calls | Singleton access via `RestApi::instance()` |
| `RestApiCallList` | UI-bindable list of API calls | `addCall()`, `busyCount`, `busy` property |

**Sources:** [src/network/restapicall.h:198-239](), [src/network/restapicall.cpp:442-550](), [src/network/restapicall.h:241-283]()

## Feature Management System

The subscription-based feature system controls access to premium functionality through the `AppFeature` class and `Scrite::AppFeature` enumeration. Features are enabled based on user subscription status and plan details.

```mermaid
graph TB
    subgraph "Feature Evaluation"
        AF["AppFeature Instance"]
        USER["User::instance()"]
        USERINFO["UserInfo"]
        FEATURES["availableFeatures[]"]
        SUBS["subscriptions[]"]
    end
    
    subgraph "Feature Check Flow"
        REEVALUATE["reevaluate()"]
        LOGGEDIN["isLoggedIn()"]
        HASSUB["hasActiveSubscription"]
        CHECKFEATURE["isFeatureEnabled()"]
        SETENABLED["setEnabled()"]
    end
    
    subgraph "Feature Types"
        INTFEATURE["feature (int)"]
        STRINGFEATURE["featureName (string)"]
        PLANFEATURES["UserSubscriptionPlanInfo.features"]
    end
    
    AF --> REEVALUATE
    REEVALUATE --> USER
    USER --> USERINFO
    USERINFO --> LOGGEDIN
    LOGGEDIN --> HASSUB
    HASSUB --> FEATURES
    HASSUB --> SUBS
    FEATURES --> CHECKFEATURE
    SUBS --> PLANFEATURES
    PLANFEATURES --> CHECKFEATURE
    CHECKFEATURE --> SETENABLED
    
    INTFEATURE --> CHECKFEATURE
    STRINGFEATURE --> CHECKFEATURE
```

**Sources:** [src/network/user.cpp:736-804](), [src/network/user.h:474-508](), [src/network/user.cpp:299-307](), [src/network/user.cpp:213-221]()

### Subscription Management

User subscriptions are managed through several data structures:

- **`UserSubscriptionInfo`**: Contains subscription details, dates, and plan information
- **`UserSubscriptionPlanInfo`**: Defines plan features, pricing, and device limits  
- **`UserInfo.availableFeatures`**: List of currently enabled feature strings
- **`UserInfo.hasActiveSubscription`**: Boolean flag for subscription status

Feature evaluation occurs automatically when user info changes through the `User::infoChanged` signal.

**Sources:** [src/network/user.h:137-200](), [src/network/user.h:86-135](), [src/network/user.h:292-303](), [src/network/user.cpp:512-522]()

## User Interface Components

The UI layer provides several components for user account management, each with specific responsibilities for different aspects of the user experience.

### Primary UI Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `UserAccountDialog` | Main account management interface | Modal dialog, screen navigation, handles login/logout |
| `UserProfileScreen` | Profile editing and subscription management | Tabbed interface (Profile, Subscriptions, Installations, Notifications) |
| `UserAccountToolButton` | Header bar user status indicator | Shows user avatar, unread message count, subscription days remaining |
| `AccountEmailScreen` | Initial user registration | Collects email and profile information |

**Sources:** [qml/dialogs/UserAccountDialog.qml:49-90](), [qml/dialogs/useraccountdialog/UserProfileScreen.qml:49-122](), [qml/helpers/UserAccountToolButton.qml:26-182](), [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:28-252]()

### User State Management in UI

The UI components are reactive to user state changes through data binding:

```mermaid
graph LR
    subgraph "User State"
        USERSINGLETON["User::instance()"]
        LOGGEDIN["loggedIn property"]
        INFO["info property"]  
        MESSAGES["messages property"]
        BUSY["busy property"]
    end
    
    subgraph "UI Bindings"
        TOOLBUTTON["UserAccountToolButton"]
        DIALOG["UserAccountDialog"]
        PROFILE["UserProfileScreen"]
        EMAIL["AccountEmailScreen"]
    end
    
    subgraph "Visual Indicators"
        AVATAR["User Avatar/Initials"]
        BADGE["Unread Message Badge"]
        BUSYIND["BusyIndicator"]
        TRIALDAYS["Trial Days Remaining"]
    end
    
    USERSINGLETON --> LOGGEDIN
    USERSINGLETON --> INFO  
    USERSINGLETON --> MESSAGES
    USERSINGLETON --> BUSY
    
    LOGGEDIN --> TOOLBUTTON
    INFO --> TOOLBUTTON
    MESSAGES --> TOOLBUTTON
    BUSY --> TOOLBUTTON
    
    TOOLBUTTON --> AVATAR
    TOOLBUTTON --> BADGE
    TOOLBUTTON --> BUSYIND
    TOOLBUTTON --> TRIALDAYS
    
    LOGGEDIN --> DIALOG
    INFO --> PROFILE
    BUSY --> EMAIL
```

**Sources:** [qml/helpers/UserAccountToolButton.qml:56-180](), [qml/dialogs/UserAccountDialog.qml:38-89](), [qml/dialogs/useraccountdialog/UserProfileScreen.qml:130-157](), [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:54-216]()

## Data Models and Message System

The system includes comprehensive data models for user information and a messaging system for notifications.

### Core Data Structures

The user management system defines several Q_GADGET structures for data exchange:

- **`UserInstallationInfo`**: Device and installation tracking with platform details, activation status, and session dates
- **`UserSubscriptionPlanInfo`**: Plan specifications including features, pricing, duration, and device limits
- **`UserSubscriptionInfo`**: Active subscription details with status flags and expiration handling
- **`UserMessage`**: System notifications with buttons for user actions

**Sources:** [src/network/user.h:23-84](), [src/network/user.h:86-135](), [src/network/user.h:137-200](), [src/network/user.h:345-402]()

### Message and Notification System

User messages are managed through a polling system with local storage persistence:

```mermaid
sequenceDiagram
    participant TIMER as "m_checkForMessagesTimer"
    participant USER as "User"
    participant API as "UserMessagesRestApiCall"
    participant STORAGE as "LocalStorage"
    participant UI as "UI Components"
    
    TIMER->>USER: "timeout() every 30s"
    USER->>API: "checkForMessagesNow()"
    API-->>USER: "messages array"
    USER->>USER: "Filter new messages"
    USER->>STORAGE: "storeMessages()"
    USER->>UI: "messagesChanged() signal"
    USER->>UI: "notifyImportantMessages()"
```

Message types include `DefaultType` and `ImportantType`, with important messages triggering immediate UI notifications. Messages support action buttons with URL and command actions for user interaction.

**Sources:** [src/network/user.cpp:602-642](), [src/network/user.cpp:644-695](), [src/network/user.h:345-402](), [src/network/user.h:307-343]()

---

# Page: User Authentication

# User Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/UserAccountDialog.qml
- qml/dialogs/useraccountdialog/AccountEmailScreen.qml
- qml/dialogs/useraccountdialog/UserProfileScreen.qml
- qml/helpers/UserAccountToolButton.qml
- src/network/restapicall.cpp
- src/network/restapicall.h
- src/network/user.cpp
- src/network/user.h

</details>



## Purpose and Scope

This document covers the user authentication and account management system in Scrite. It includes user registration, device activation, session management, and subscription-based feature access control. The system handles the complete user lifecycle from initial registration through ongoing session management and device authorization.

For information about subscription-based feature control mechanisms, see [Feature Management](#7.2).

## System Architecture

The authentication system is built around a central `User` singleton that manages authentication state, user profile data, and communication with backend services through REST API calls.

### Core Authentication Components

```mermaid
graph TB
    subgraph "User Management"
        User["User<br/>(Singleton)"]
        UserInfo["UserInfo<br/>(Profile Data)"]
        UserInstallationInfo["UserInstallationInfo<br/>(Device Data)"]
        UserSubscriptionInfo["UserSubscriptionInfo<br/>(Subscription Data)"]
        UserMessage["UserMessage<br/>(Notifications)"]
    end
    
    subgraph "REST API Layer"
        RestApi["RestApi<br/>(API Manager)"]
        RestApiCall["RestApiCall<br/>(Base Request)"]
        RestApiCallQueue["RestApiCallQueue<br/>(Request Queue)"]
    end
    
    subgraph "Storage Layer"
        LocalStorage["LocalStorage<br/>(Token Storage)"]
        NetworkAccessManager["NetworkAccessManager<br/>(HTTP Client)"]
    end
    
    subgraph "UI Components"
        UserAccountDialog["UserAccountDialog<br/>(Main Auth UI)"]
        UserProfileScreen["UserProfileScreen<br/>(Profile Management)"]
        AccountEmailScreen["AccountEmailScreen<br/>(Initial Setup)"]
        UserAccountToolButton["UserAccountToolButton<br/>(Status Display)"]
    end
    
    User --> UserInfo
    User --> UserInstallationInfo
    User --> UserSubscriptionInfo
    User --> UserMessage
    User --> RestApi
    RestApi --> RestApiCallQueue
    RestApiCall --> NetworkAccessManager
    RestApiCall --> LocalStorage
    UserAccountDialog --> UserProfileScreen
    UserAccountDialog --> AccountEmailScreen
    UserAccountToolButton --> User
```

**Sources:** [src/network/user.h:404-472](), [src/network/restapicall.h:33-71](), [qml/dialogs/UserAccountDialog.qml:49-90]()

### Authentication State Management

The authentication system maintains state through the `User` singleton, which provides reactive properties for UI binding and manages the authentication lifecycle.

```mermaid
stateDiagram-v2
    [*] --> NotLoggedIn: Application Start
    NotLoggedIn --> CheckingUser: Email Entered
    CheckingUser --> RequestingActivation: New User
    CheckingUser --> CreatingSession: Existing User
    RequestingActivation --> EnteringCode: Activation Code Sent
    EnteringCode --> ActivatingDevice: Code Entered
    ActivatingDevice --> CreatingSession: Device Activated
    CreatingSession --> LoggedIn: Session Created
    LoggedIn --> RefreshingSession: Token Expired
    RefreshingSession --> LoggedIn: Token Refreshed
    RefreshingSession --> NotLoggedIn: Refresh Failed
    LoggedIn --> NotLoggedIn: User Logout
    LoggedIn --> NotLoggedIn: Device Deactivated
```

**Sources:** [src/network/user.cpp:412-449](), [src/network/restapicall.cpp:90-101]()

## Authentication Flow

### Initial User Registration and Device Activation

The authentication process begins when a user enters their email address. The system determines whether this is a new or existing user and guides them through the appropriate flow.

```mermaid
sequenceDiagram
    participant UI as "AccountEmailScreen"
    participant API as "AppCheckUserRestApiCall"
    participant Server as "Scrite Backend"
    participant Local as "LocalStorage"
    
    UI->>API: check() with email
    API->>Server: GET /app/checkUser
    Server->>API: User existence status
    
    alt New User
        API->>UI: User not found
        UI->>UI: Navigate to activation flow
        Note over UI: User enters personal info
        UI->>API: AppRequestActivationCodeRestApiCall
        API->>Server: POST /app/requestActivationCode
        Server->>API: Activation code sent
        UI->>UI: Show code entry screen
        
        Note over UI: User enters activation code
        UI->>API: AppActivateDeviceRestApiCall
        API->>Server: POST /app/activateDevice
        Server->>API: Login/session tokens
        API->>Local: Store tokens
    else Existing User
        API->>UI: User found
        UI->>API: SessionNewRestApiCall
        API->>Server: POST /session/new
        Server->>API: Session token
        API->>Local: Store session token
    end
    
    Local->>UI: Tokens stored
    UI->>API: UserMeRestApiCall
    API->>Server: GET /user/me
    Server->>API: User profile data
    API->>UI: Authentication complete
```

**Sources:** [qml/dialogs/useraccountdialog/AccountEmailScreen.qml:218-251](), [src/network/restapicall.cpp:794-846]()

### Session Management and Token Refresh

The system maintains persistent sessions through automatic token management. Session tokens are stored locally and refreshed as needed.

| Component | Responsibility | Storage Location |
|-----------|---------------|------------------|
| `sessionToken` | Current session authentication | LocalStorage |
| `loginToken` | Long-term user authentication | LocalStorage |
| `userId` | User identifier | LocalStorage |
| `user` | Complete user profile data | LocalStorage |

**Sources:** [src/network/restapicall.cpp:46-54](), [src/network/user.cpp:697-713]()

## REST API Infrastructure

### API Call Management

The REST API system is built around a base `RestApiCall` class with specialized implementations for different endpoints. All authenticated calls use session tokens automatically.

```mermaid
classDiagram
    class RestApiCall {
        +Type type
        +QString api
        +QJsonObject data
        +bool useSessionToken
        +call() bool
        +queue(RestApiCallQueue) bool
    }
    
    class AppCheckUserRestApiCall {
        +QString email
        +QString firstName
        +QString lastName
        +data() QJsonObject
    }
    
    class AppActivateDeviceRestApiCall {
        +QString activationCode
        +setResponse(QJsonObject)
    }
    
    class UserMeRestApiCall {
        +QJsonObject updatedFields
        +setUpdatedFields(QJsonObject)
    }
    
    class SessionNewRestApiCall {
        +data() QJsonObject
        +setResponse(QJsonObject)
    }
    
    class InstallationDeactivateRestApiCall {
        +call() bool
        +resetEverything()
    }
    
    RestApiCall <|-- AppCheckUserRestApiCall
    RestApiCall <|-- AppActivateDeviceRestApiCall
    RestApiCall <|-- UserMeRestApiCall
    RestApiCall <|-- SessionNewRestApiCall
    RestApiCall <|-- InstallationDeactivateRestApiCall
```

**Sources:** [src/network/restapicall.h:73-196](), [src/network/restapicall.h:309-364](), [src/network/restapicall.h:458-486]()

### Key Authentication API Endpoints

| API Call Class | Endpoint | Purpose |
|----------------|----------|---------|
| `AppCheckUserRestApiCall` | `/app/checkUser` | Verify user existence and get basic info |
| `AppRequestActivationCodeRestApiCall` | `/app/requestActivationCode` | Request activation code for new users |
| `AppActivateDeviceRestApiCall` | `/app/activateDevice` | Activate device with verification code |
| `SessionNewRestApiCall` | `/session/new` | Create new session token |
| `UserMeRestApiCall` | `/user/me` | Get/update user profile information |
| `InstallationDeactivateRestApiCall` | `/installation/deactivate` | Logout and deactivate current device |

**Sources:** [src/network/restapicall.h:354-355](), [src/network/restapicall.h:406-407](), [src/network/restapicall.h:430-431]()

## User Data Management

### User Profile Structure

The user's profile information is managed through a set of Q_GADGET structures that provide property-based access for QML binding.

```mermaid
graph TB
    subgraph "UserInfo Properties"
        UserInfo_id["id: QString"]
        UserInfo_email["email: QString"]
        UserInfo_firstName["firstName: QString"]
        UserInfo_lastName["lastName: QString"]
        UserInfo_fullName["fullName: QString"]
        UserInfo_signUpDate["signUpDate: QDateTime"]
        UserInfo_hasActiveSubscription["hasActiveSubscription: bool"]
        UserInfo_availableFeatures["availableFeatures: QStringList"]
    end
    
    subgraph "UserInstallationInfo"
        Install_id["id: QString"]
        Install_clientId["clientId: QString"]
        Install_deviceId["deviceId: QString"]
        Install_platform["platform: QString"]
        Install_appVersion["appVersion: QString"]
        Install_activated["activated: bool"]
    end
    
    subgraph "UserSubscriptionInfo"
        Sub_id["id: QString"]
        Sub_plan["plan: UserSubscriptionPlanInfo"]
        Sub_from["from: QDateTime"]
        Sub_until["until: QDateTime"]
        Sub_isActive["isActive: bool"]
    end
    
    UserInfo --> UserInstallationInfo
    UserInfo --> UserSubscriptionInfo
```

**Sources:** [src/network/user.h:202-304](), [src/network/user.h:23-82](), [src/network/user.h:137-198]()

### Device Installation Management

Each user can have multiple device installations, each tracked with unique identifiers and activation status.

```mermaid
graph LR
    subgraph "Device Identification"
        ClientId["clientId<br/>(Installation ID)"]
        DeviceId["deviceId<br/>(Hardware ID)"]
        Platform["platform<br/>(OS Type)"]
    end
    
    subgraph "Installation Tracking"
        CreationDate["creationDate"]
        LastActivation["lastActivationDate"]
        LastSession["lastSessionDate"]
        Activated["activated: bool"]
    end
    
    ClientId --> CreationDate
    DeviceId --> LastActivation
    Platform --> LastSession
    
    subgraph "Installation Management APIs"
        InstallationAll["InstallationAllRestApiCall<br/>(/installation/all)"]
        InstallationUpdate["InstallationUpdateRestApiCall<br/>(/installation/update)"]
        InstallationDeactivate["InstallationDeactivateRestApiCall<br/>(/installation/deactivate)"]
    end
```

**Sources:** [src/network/user.h:23-82](), [src/network/user.cpp:108-112](), [src/network/restapicall.h:600-645]()

## Session Token Management

### Token Lifecycle

Session tokens are managed automatically by the `RestApi` singleton, which handles token storage, validation, and refresh cycles.

```mermaid
graph TB
    subgraph "Token Storage"
        LS_sessionToken["LocalStorage: sessionToken"]
        LS_loginToken["LocalStorage: loginToken"]
        LS_userId["LocalStorage: userId"]
    end
    
    subgraph "Token Validation"
        CheckToken["isSessionTokenAvailable()"]
        ValidateToken["Session API Call"]
        TokenExpired["Token Expired?"]
    end
    
    subgraph "Token Refresh"
        RequestRefresh["requestNewSessionToken()"]
        SessionNewCall["SessionNewRestApiCall"]
        StoreNewToken["Store New Token"]
    end
    
    LS_sessionToken --> CheckToken
    CheckToken --> ValidateToken
    ValidateToken --> TokenExpired
    TokenExpired -->|Yes| RequestRefresh
    TokenExpired -->|No| ValidateToken
    RequestRefresh --> SessionNewCall
    SessionNewCall --> StoreNewToken
    StoreNewToken --> LS_sessionToken
```

**Sources:** [src/network/restapicall.cpp:46-54](), [src/network/restapicall.cpp:90-101](), [src/network/restapicall.cpp:748-770]()

### Error Handling and Recovery

The system handles various authentication error scenarios automatically, including token expiration, invalid API keys, and session loss.

| Error Code | Scenario | Recovery Action |
|------------|----------|-----------------|
| `E_NO_SESSION` | Session token expired | Automatic token refresh |
| `E_API_KEY` | Invalid API key | Clear all tokens, require re-activation |
| Network errors | Connection issues | Retry with exponential backoff |

**Sources:** [src/network/restapicall.cpp:343-368](), [src/network/restapicall.cpp:82-88]()

## User Interface Integration

### Authentication Dialog System

The authentication UI is managed through a modal dialog system that guides users through different stages of the authentication process.

```mermaid
graph TB
    subgraph "Dialog Screens"
        WelcomeScreen["WelcomeScreen<br/>(First-time intro)"]
        AccountEmailScreen["AccountEmailScreen<br/>(Email input)"]
        JunctionScreen["JunctionScreen<br/>(Flow routing)"]
        UserProfileScreen["UserProfileScreen<br/>(Profile management)"]
    end
    
    subgraph "Navigation Logic"
        UserLoggedIn{"User.loggedIn?"}
        FirstTime{"First time?"}
        HasSubscription{"Has subscription?"}
    end
    
    FirstTime -->|Yes| WelcomeScreen
    FirstTime -->|No| AccountEmailScreen
    UserLoggedIn -->|No| AccountEmailScreen
    UserLoggedIn -->|Yes| HasSubscription
    HasSubscription -->|Yes| UserProfileScreen
    HasSubscription -->|No| UserProfileScreen
    
    WelcomeScreen --> AccountEmailScreen
    AccountEmailScreen --> JunctionScreen
    JunctionScreen --> UserProfileScreen
```

**Sources:** [qml/dialogs/UserAccountDialog.qml:38-47](), [qml/dialogs/UserAccountDialog.qml:71-89]()

### Status Display Components

The authentication status is displayed throughout the application via the `UserAccountToolButton`, which shows login state, subscription status, and unread notifications.

```mermaid
graph LR
    subgraph "UserAccountToolButton Display States"
        LoggedOut["Not Logged In<br/>S (Scrite initial)"]
        LoggedIn["Logged In<br/>User initial + badge"]
        HasNotifications["Unread Messages<br/>Badge + count"]
        TrialExpiring["Trial Expiring<br/>Days remaining"]
    end
    
    subgraph "User State Properties"
        User_loggedIn["User.loggedIn"]
        User_unreadMessageCount["User.unreadMessageCount"]
        User_hasActiveSubscription["User.info.hasActiveSubscription"]
        User_subscriptionKind["User.info.subscriptions[0].kind"]
    end
    
    User_loggedIn -->|false| LoggedOut
    User_loggedIn -->|true| LoggedIn
    User_unreadMessageCount -->|> 0| HasNotifications
    User_subscriptionKind -->|"trial"| TrialExpiring
```

**Sources:** [qml/helpers/UserAccountToolButton.qml:26-182](), [qml/helpers/UserAccountToolButton.qml:64-92]()

## Feature Access Control

### AppFeature System Integration

The authentication system integrates with the `AppFeature` system to control access to subscription-based features throughout the application.

```mermaid
graph TB
    subgraph "Feature Control"
        AppFeature["AppFeature<br/>(QML Component)"]
        FeatureName["featureName: QString"]
        FeatureEnabled["enabled: bool"]
    end
    
    subgraph "User Subscription Data"
        UserSubscription["UserSubscriptionInfo"]
        PlanFeatures["plan.features: QStringList"]
        IsActive["isActive: bool"]
    end
    
    subgraph "Feature Evaluation"
        CheckFeature["isFeatureEnabled()"]
        CheckActive["hasActiveSubscription"]
        FeatureInList["Feature in plan.features"]
    end
    
    AppFeature --> FeatureName
    FeatureName --> CheckFeature
    CheckFeature --> CheckActive
    CheckActive --> FeatureInList
    FeatureInList --> FeatureEnabled
    
    UserSubscription --> PlanFeatures
    UserSubscription --> IsActive
```

**Sources:** [src/network/user.h:474-508](), [src/network/user.cpp:743-761](), [src/network/user.cpp:213-221]()

---

# Page: Feature Management

# Feature Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/UserAccountDialog.qml
- qml/dialogs/useraccountdialog/AccountEmailScreen.qml
- qml/dialogs/useraccountdialog/UserProfileScreen.qml
- qml/helpers/UserAccountToolButton.qml
- src/network/restapicall.cpp
- src/network/restapicall.h
- src/network/user.cpp
- src/network/user.h

</details>



## Purpose and Scope

The Feature Management system in Scrite implements subscription-based access control for application features. This system manages which features are available to users based on their subscription status and plan type, providing both C++ and QML APIs for feature availability checking.

For information about user authentication and session management, see [User Authentication](#7.1). For details about the overall network architecture, see [Network & User Management](#7).

## Core Architecture

The feature management system is built around subscription-based feature control, where features are enabled or disabled based on the user's active subscription plan.

### Feature Management Class Hierarchy

```mermaid
classDiagram
    class AppFeature {
        +QString featureName
        +int feature
        +bool enabled
        +isEnabled(int feature)$ bool
        +isEnabled(QString featureName)$ bool
        +reevaluate()
    }
    
    class UserInfo {
        +QStringList availableFeatures
        +bool hasActiveSubscription
        +isFeatureEnabled(int feature) bool
        +isFeatureNameEnabled(QString featureName) bool
    }
    
    class UserSubscriptionInfo {
        +UserSubscriptionPlanInfo plan
        +bool isActive
        +isFeatureEnabled(int feature) bool
        +isFeatureNameEnabled(QString featureName) bool
    }
    
    class UserSubscriptionPlanInfo {
        +QStringList features
        +QString name
        +QString kind
        +bool exclusive
    }
    
    class User {
        +UserInfo info
        +bool loggedIn
        +bool hasActiveSubscription
    }
    
    AppFeature --> UserInfo : queries
    UserInfo --> UserSubscriptionInfo : contains
    UserSubscriptionInfo --> UserSubscriptionPlanInfo : references
    User --> UserInfo : manages
```

Sources: [src/network/user.h:474-508](), [src/network/user.h:202-304](), [src/network/user.h:137-198](), [src/network/user.h:86-133]()

## Feature Checking Mechanisms

The system provides multiple ways to check feature availability, supporting both integer-based feature IDs and string-based feature names.

### Static Feature Checking

```mermaid
flowchart TD
    A["AppFeature::isEnabled()"] --> B{"User logged in?"}
    B -->|No| C["Return false"]
    B -->|Yes| D{"Has active subscription?"}
    D -->|No| E["Return false"]
    D -->|Yes| F["UserInfo::isFeatureEnabled()"]
    F --> G["Scrite::isFeatureEnabled()"]
    G --> H["Check feature in availableFeatures list"]
    H --> I["Return boolean result"]
```

Sources: [src/network/user.cpp:743-761](), [src/network/user.cpp:299-307]()

The `AppFeature` class provides static methods for immediate feature checking:

- `AppFeature::isEnabled(int feature)` - Checks feature by numeric ID
- `AppFeature::isEnabled(const QString &featureName)` - Checks feature by name string

Both methods follow the same logic pattern:
1. Verify user is logged in
2. Confirm user has active subscription  
3. Delegate to `UserInfo` feature checking methods

### Dynamic Feature Monitoring

For UI components that need to react to subscription changes, the `AppFeature` class provides reactive properties:

| Property | Type | Purpose |
|----------|------|---------|
| `featureName` | QString | String-based feature identifier |
| `feature` | int | Numeric feature identifier |  
| `enabled` | bool | Current availability status |

The `reevaluate()` method automatically updates the `enabled` property when user subscription status changes.

Sources: [src/network/user.cpp:783-795](), [src/network/user.h:486-498]()

## Subscription-Based Feature Control

### Feature Resolution Hierarchy

```mermaid
flowchart LR
    A["User Login"] --> B["Fetch UserInfo"]
    B --> C["Extract availableFeatures"]
    C --> D["UserSubscriptionInfo.plan.features"]
    D --> E["Feature Availability Check"]
    
    subgraph "Feature Sources"
        F["Active Subscription Plan"]
        G["Public Beta Subscription"]
        H["Trial Subscription"]
    end
    
    F --> D
    G --> D  
    H --> D
```

Sources: [src/network/user.cpp:225-275](), [src/network/user.cpp:154-183]()

The system resolves feature availability through multiple subscription sources:

1. **Active Subscription Plans** - Primary source of feature entitlements
2. **Public Beta Subscriptions** - Special beta program features
3. **Trial Subscriptions** - Limited-time feature access

### UserInfo Feature Integration

The `UserInfo` class serves as the central point for feature availability:

- `availableFeatures` - String list of all enabled features for the user
- `hasActiveSubscription` - Boolean flag for subscription status
- Feature checking methods delegate to `Scrite` namespace functions

Sources: [src/network/user.h:292-293](), [src/network/user.cpp:299-307]()

## REST API Integration

### Subscription Data Retrieval

```mermaid
sequenceDiagram
    participant App as "Application"
    participant User as "User Singleton"
    participant API as "UserMeRestApiCall"
    participant Server as "Scrite Server"
    
    App->>User: loadInfoUsingRestApiCall()
    User->>API: Create UserMeRestApiCall
    API->>Server: GET /user/me
    Server-->>API: UserInfo JSON + Subscriptions
    API-->>User: Parse and store UserInfo
    User->>User: Update availableFeatures
    User-->>App: Emit infoChanged()
```

Sources: [src/network/user.cpp:715-725](), [src/network/restapicall.cpp:869-880]()

The `UserMeRestApiCall` fetches complete user profile data including:
- User subscription history
- Active subscription details
- Available feature list
- Subscription plan information

### Feature List Synchronization

When user data is received from the server, the system:

1. Parses subscription information from JSON response
2. Extracts `availableFeatures` array from server response  
3. Updates local `UserInfo.availableFeatures` property
4. Triggers `AppFeature` object re-evaluation via `infoChanged()` signal

Sources: [src/network/user.cpp:512-522](), [src/network/user.cpp:737-739]()

## QML Integration

### Declarative Feature Checking

QML components can use `AppFeature` objects declaratively:

```qml
AppFeature {
    id: exportFeature
    featureName: "exportToPDF"
    // enabled property automatically updates
}

Button {
    enabled: exportFeature.enabled
    text: "Export to PDF"
}
```

### Global Feature Access

The system also provides global access through the `Scrite.user` singleton in QML:

```qml
// Direct feature checking
visible: Scrite.user.info.hasActiveSubscription

// Feature-specific checking  
enabled: Scrite.user.info.isFeatureNameEnabled("advancedReports")
```

Sources: [qml/dialogs/useraccountdialog/UserProfileScreen.qml:33-34](), [qml/helpers/UserAccountToolButton.qml:175-176]()

## Subscription State Management

### Subscription Status Monitoring

```mermaid
stateDiagram-v2
    [*] --> LoggedOut
    LoggedOut --> LoggedIn : User Login
    LoggedIn --> ActiveSubscription : Valid Subscription
    LoggedIn --> NoSubscription : No/Expired Subscription
    ActiveSubscription --> ExpiringSubscription : < 15 days remaining
    ExpiringSubscription --> ExpiredSubscription : Subscription Ends
    ExpiredSubscription --> NoSubscription : Grace Period Ends
    NoSubscription --> ActiveSubscription : New Subscription
    ActiveSubscription --> [*] : User Logout
```

Sources: [src/network/user.cpp:533-564](), [qml/dialogs/UserAccountDialog.qml:149-164]()

The system continuously monitors subscription status and provides notifications:

- **Expiration Warnings** - Alerts when subscription has less than 15 days remaining
- **Automatic Re-evaluation** - Updates feature availability when subscription changes
- **UI State Synchronization** - Enables/disables features based on current status

### Feature Availability States

| Subscription State | Feature Availability | UI Behavior |
|-------------------|---------------------|-------------|
| No Subscription | Basic features only | Premium features hidden/disabled |
| Trial Active | Full feature access | Trial countdown displayed |
| Paid Active | Full feature access | Normal operation |
| Expiring Soon | Full feature access | Renewal prompts shown |
| Expired | Basic features only | Upgrade prompts displayed |

Sources: [qml/dialogs/useraccountdialog/UserProfileScreen.qml:140-141](), [qml/helpers/UserAccountToolButton.qml:175-176]()

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/openssl/README
- 3rdparty/openssl/license.txt
- 3rdparty/openssl/openssl-1.1.1w-src.zip
- 3rdparty/sonnet/README
- 3rdparty/sonnet/config-hunspell.h
- 3rdparty/sonnet/hunspelldebug.cpp
- 3rdparty/sonnet/hunspelldebug.h
- 3rdparty/sonnet/plugins/windows/windowsclient.cpp
- 3rdparty/sonnet/plugins/windows/windowsclient.h
- 3rdparty/sonnet/sonnet.pri
- 3rdparty/sonnet/sonnet/src/core/loader.cpp
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspellclient.h
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp
- 3rdparty/sonnet/spellcheckservice.cpp
- 3rdparty/sonnet/spellcheckservice.h
- LICENSE.txt

</details>



This document provides an overview of external libraries and components integrated into Scrite, focusing on their technical integration patterns and licensing compliance. For spell checking implementation details, see [Spell Checking](#5.3).

Scrite integrates multiple third-party libraries to provide core functionality including spell checking, text processing, network communication, file compression, and UI components. These dependencies are carefully selected to maintain GPLv3 license compatibility while minimizing external build requirements.

## Dependency Overview

Scrite's third-party dependencies can be categorized into several functional areas:

| Category | Libraries | Primary Use |
|----------|-----------|-------------|
| Spell Checking | Sonnet (KDE Frameworks) | Multi-language spell checking with platform-specific backends |
| File Processing | QuaZip, SimpleCrypt | Document compression and basic encryption |
| Text Processing | phtranslator | Phonetic text transliteration |
| Mathematical | poly2tri | Polygon triangulation for graphics |
| Network/Security | OpenSSL | Secure network communications |
| UI Components | Quill, curved-arrows | Rich text editing and visual connectors |
| Fonts | Google Fonts collection | Typography support |

**Sources:** [LICENSE.txt:1-59]()

## Spell Checking Framework Integration

The most significant third-party integration is the Sonnet spell checking framework from KDE Frameworks 5.62.0, which provides cross-platform spell checking capabilities through a plugin architecture.

### Sonnet Architecture Integration

```mermaid
graph TB
    subgraph "Scrite Application Layer"
        SCS["SpellCheckService<br/>QML Component"]
        SE["SceneElement<br/>Text Content"]
        TF["TextFragment<br/>Error Representation"]
    end
    
    subgraph "Sonnet Core Framework"
        SL["Sonnet::Loader<br/>Plugin Manager"]
        SP["Sonnet::Speller<br/>Main API"]
        TB["Sonnet::TextBreaks<br/>Word Boundary Detection"]
    end
    
    subgraph "Platform Spell Check Backends"
        WC["WindowsClient<br/>ISpellChecker API"]
        NSC["NSSpellCheckerClient<br/>macOS AppKit"]
        HC["HunspellClient<br/>Linux libhunspell"]
        DC["DummyClient<br/>Fallback"]
    end
    
    SCS --> SP
    SCS --> TF
    SE --> SCS
    SP --> SL
    SP --> TB
    SL --> WC
    SL --> NSC
    SL --> HC
    SL --> DC
    
    WC --> WSP["WindowsSpellerPlugin"]
    NSC --> NSSP["NSSpellCheckerDict"]
    HC --> HD["HunspellDict"]
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:29-36](), [3rdparty/sonnet/sonnet/src/core/loader.cpp:346-392]()

### SpellCheckService Integration

The `SpellCheckService` class serves as the primary interface between Scrite's QML UI and the Sonnet framework:

```mermaid
graph LR
    subgraph "Background Processing"
        TP["SpellCheckServiceThreadPool<br/>Single Thread Pool"]
        CSR["CheckSpellings()<br/>Background Function"]
        ESS["EnglishLanguageSpeller<br/>Platform Wrapper"]
    end
    
    subgraph "Main Thread"
        SCS["SpellCheckService<br/>QML Component"]
        TT["TextTracker<br/>Modification Tracking"]
        FW["QFutureWatcher<br/>Async Result Handler"]
    end
    
    subgraph "Result Processing"
        TF["TextFragment[]<br/>Misspelled Words"]
        JSON["QJsonArray<br/>QML Interface"]
    end
    
    SCS --> TP
    TP --> CSR
    CSR --> ESS
    CSR --> TF
    FW --> SCS
    TF --> JSON
    TT --> SCS
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:181-215](), [3rdparty/sonnet/spellcheckservice.cpp:80-161]()

### Platform-Specific Spell Check Backends

Each platform uses its native spell checking system through dedicated client implementations:

```mermaid
graph TB
    subgraph "Windows Platform"
        WC["WindowsClient"]
        WSP["WindowsSpellerPlugin"]
        ISC["ISpellChecker<br/>Windows API"]
        ISCF["ISpellCheckerFactory<br/>COM Interface"]
    end
    
    subgraph "macOS Platform"  
        NSC["NSSpellCheckerClient"]
        NSD["NSSpellCheckerDict"]
        NSSC["NSSpellChecker<br/>AppKit Framework"]
    end
    
    subgraph "Linux Platform"
        HC["HunspellClient"]
        HD["HunspellDict"]
        HS["Hunspell<br/>libhunspell"]
    end
    
    WC --> WSP
    WSP --> ISC
    WC --> ISCF
    
    NSC --> NSD
    NSD --> NSSC
    
    HC --> HD
    HD --> HS
```

**Sources:** [3rdparty/sonnet/plugins/windows/windowsclient.cpp:121-141](), [3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp:36-85]()

## Text and Document Processing Libraries

### Transliteration Engine Support

The `phtranslator` library provides phonetic transliteration capabilities integrated into Scrite's `TransliterationEngine`:

- **License:** LGPLv2 (statically linked)
- **Integration:** Used for multi-language script conversion
- **Source:** SourceForge phtranslator project

### File Compression and Encryption

**QuaZip Library:**
- **Purpose:** ZIP archive handling for `.scrite` document format
- **Integration:** Used by `DocumentFileSystem` for internal file storage
- **Version:** Statically linked with Scrite

**SimpleCrypt Library:**
- **Purpose:** Basic data encryption using seed-based encryption
- **License:** BSD 3-Clause (Andre Somers)
- **Use Case:** Non-critical data protection within documents

**Sources:** [LICENSE.txt:25-35]()

## Network and Security Libraries

### OpenSSL Integration

OpenSSL 1.1.1w is bundled with Scrite distributions for secure network communications:

- **Integration:** Used by Qt's network stack for HTTPS/TLS
- **Distribution:** Prebuilt binaries in Linux AppImage and Windows installers
- **License:** Dual license (OpenSSL License + SSLeay License)
- **Compatibility:** Matches Qt 5.15.18 requirements

**Sources:** [3rdparty/openssl/README:1-7](), [3rdparty/openssl/license.txt:1-126]()

## UI and Mathematical Libraries

### Graphics and UI Components

**Curved Arrows (dragonman225):**
- **Purpose:** Visual connector generation between structure elements
- **License:** MIT License
- **Integration:** Modified JavaScript for QML Canvas drawing
- **Use:** Structure view relationship lines and character graphs

**Quill Rich Text Editor:**
- **Purpose:** HTML/JavaScript rich text editing in Notebook
- **License:** BSD 3-Clause
- **Integration:** Embedded in QML WebView components

**poly2tri Triangulation:**
- **Purpose:** Polygon triangulation for complex graphics rendering
- **License:** BSD 3-Clause
- **Integration:** Mathematical operations for visual elements

### Font Resources

Google Fonts collection provides typography support:
- **License:** Open Font License (OFL)
- **Distribution:** Bundled font files with source attribution
- **Usage:** Application typography and document formatting

**Sources:** [LICENSE.txt:37-52]()

## Licensing and Compliance

### License Compatibility Matrix

| Library | License | Link Type | GPLv3 Compatible |
|---------|---------|-----------|------------------|
| Sonnet | LGPL 2.1+ | Static | ✓ |
| QuaZip | LGPL | Static | ✓ |
| SimpleCrypt | BSD 3-Clause | Static | ✓ |
| poly2tri | BSD 3-Clause | Static | ✓ |
| phtranslator | LGPL 2.1 | Static | ✓ |
| OpenSSL | Dual (OpenSSL/SSLeay) | Dynamic | ✓ |
| Google Fonts | OFL | Bundled | ✓ |
| Curved Arrows | MIT | Modified | ✓ |
| Quill | BSD 3-Clause | Embedded | ✓ |

### LGPL Compliance Strategy

For LGPL-licensed components (Sonnet, QuaZip, phtranslator), Scrite maintains compliance by:

1. **Source Code Availability:** Complete Scrite source code under GPLv3
2. **Relinking Capability:** Users can rebuild with different LGPL library versions
3. **License Documentation:** Clear attribution and license texts provided
4. **Modification Rights:** Original LGPL library modifications are documented

**Sources:** [LICENSE.txt:1-66](), [3rdparty/sonnet/README:11-16]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/openssl/README
- 3rdparty/openssl/license.txt
- 3rdparty/openssl/openssl-1.1.1w-src.zip
- LICENSE.txt

</details>



This document covers the licensing framework used by Scrite, including the main application license, third-party dependency licenses, and compliance requirements. It details how Scrite maintains license compatibility while integrating multiple external components under various open-source licenses.

For information about third-party spell checking backend integration, see [Spell Checking Backend](#8.2).

## Primary License

Scrite is distributed under the **GNU General Public License version 3 (GPLv3)**. The complete license text is included in [LICENSE.txt:72-745]() along with copyright notices and application instructions.

### Copyright and Ownership

The software copyright is held by **VCreate Logic Pvt. Ltd.**, with original development by TERIFLIX Entertainment Spaces Pvt. Ltd. As stated in [LICENSE.txt:55-65]():

- Original development by Prashanth under TERIFLIX Entertainment Spaces Pvt. Ltd.
- As of June 2022, development and maintenance transferred to VCreate Logic Pvt. Ltd.
- Built using commercial Qt 5.15.10, but entire source code released under GPLv3
- VCreate Logic reserves rights to release under alternative licenses in the future
- Contributions accepted only under GPLv3 terms

**Sources:** [LICENSE.txt:55-68]()

## Third-Party Dependencies

Scrite integrates numerous third-party components, each with licenses compatible with GPLv3. The licensing structure ensures compliance while providing rich functionality.

### License Compatibility Overview

```mermaid
graph TB
    subgraph "Scrite Application"
        MAIN["Scrite Core<br/>GPLv3"]
    end
    
    subgraph "Permissive Licenses"
        BSD3_1["poly2tri<br/>BSD 3-Clause"]
        BSD3_2["SimpleCrypt<br/>BSD 3-Clause"] 
        BSD3_3["Quill<br/>BSD 3-Clause"]
        MIT["curved-arrows<br/>MIT License"]
        OFL["Google Fonts<br/>Open Font License"]
    end
    
    subgraph "Copyleft Compatible"
        LGPL["phtranslator<br/>LGPLv2"]
        KDE["KDE Sonnet<br/>KDE License"]
        QUAZIP["QuaZip<br/>LGPL Compatible"]
    end
    
    subgraph "Dual Licensed"
        SSL["OpenSSL<br/>OpenSSL + SSLeay"]
    end
    
    MAIN --> BSD3_1
    MAIN --> BSD3_2
    MAIN --> BSD3_3
    MAIN --> MIT
    MAIN --> OFL
    MAIN --> LGPL
    MAIN --> KDE
    MAIN --> QUAZIP
    MAIN --> SSL
```

**Sources:** [LICENSE.txt:1-52]()

### Core Dependencies

| Component | License | Usage | Integration |
|-----------|---------|-------|-------------|
| `poly2tri` | BSD 3-Clause | Polygon triangulation | Static linking |
| `phtranslator` | LGPLv2 | Phonetic translation | Static linking |
| `sonnet` | KDE Frameworks | Spell checking | Modified integration |
| `quazip` | LGPL | Zip compression | Static linking |
| `simplecrypt` | BSD 3-Clause | Data encryption | Static linking |

**Sources:** [LICENSE.txt:4-36]()

### Web Components

| Component | License | Usage | Location |
|-----------|---------|-------|-----------|
| `curved-arrows` | MIT | Visual connectors | JavaScript package |
| `quill` | BSD 3-Clause | Rich text editor | HTML/JavaScript |

**Sources:** [LICENSE.txt:37-46]()

### Font Resources

Google Fonts are bundled under the **Open Font License (OFL)**. Each font directory contains a `source.txt` file documenting the download URL, as specified in [LICENSE.txt:12-18]().

### OpenSSL Integration

OpenSSL 1.1.1w is included in Linux AppImage builds under a dual license structure:

- **OpenSSL License** - [3rdparty/openssl/license.txt:9-64]()
- **Original SSLeay License** - [3rdparty/openssl/license.txt:66-124]()

The bundled version matches Qt 5.15.18 requirements as documented in [3rdparty/openssl/README:1-6]().

**Sources:** [LICENSE.txt:48-51](), [3rdparty/openssl/license.txt:1-126](), [3rdparty/openssl/README:1-7]()

## License Management Framework

### Dependency License Mapping

```mermaid
graph LR
    subgraph "License Categories"
        PERMISSIVE["Permissive<br/>(BSD, MIT, OFL)"]
        WEAK_COPYLEFT["Weak Copyleft<br/>(LGPL)"]
        DUAL["Dual Licensed<br/>(OpenSSL)"]
    end
    
    subgraph "Integration Methods"
        STATIC["Static Linking"]
        BUNDLED["Resource Bundling"]
        MODIFIED["Modified Source"]
    end
    
    subgraph "Compliance Requirements"
        ATTRIBUTION["Attribution Required"]
        SOURCE_AVAIL["Source Availability"]
        NOTICE_PRESERVE["Notice Preservation"]
    end
    
    PERMISSIVE --> STATIC
    PERMISSIVE --> BUNDLED
    WEAK_COPYLEFT --> STATIC
    DUAL --> BUNDLED
    
    STATIC --> ATTRIBUTION
    BUNDLED --> NOTICE_PRESERVE
    MODIFIED --> SOURCE_AVAIL
```

### Attribution Requirements

Key attribution and notice requirements include:

1. **BSD Licensed Components**: Copyright notices must be preserved in binary distributions
2. **LGPL Components**: Source code availability for library modifications
3. **OpenSSL**: Acknowledgment in documentation and about dialogs
4. **Google Fonts**: OFL compliance through font file preservation
5. **MIT Components**: Permission notice preservation

**Sources:** [LICENSE.txt:1-52]()

### Compliance Implementation

The licensing framework ensures GPLv3 compatibility through:

- **Static Linking**: Permissive licenses allow incorporation into GPLv3 projects
- **LGPL Compatibility**: Weak copyleft licenses are compatible with GPLv3
- **Attribution Preservation**: All required notices maintained in `LICENSE.txt`
- **Source Availability**: Complete source code provided under GPLv3 terms

**Sources:** [LICENSE.txt:61-68]()

## Development and Distribution

### Commercial Development

While Scrite is developed using commercial Qt 5.15.10, the entire application source code is released under GPLv3. This approach allows:

- Use of commercial Qt features during development
- Full open-source distribution of application code
- Community contributions under GPLv3 terms
- Future licensing flexibility for copyright holder

### Distribution Requirements

Binary distributions must include:

1. Complete GPLv3 license text
2. Third-party component attributions  
3. Source code availability notice
4. Copyright and warranty disclaimers

As specified in the license template at [LICENSE.txt:705-718](), interactive applications should display appropriate legal notices including copyright and warranty information.

**Sources:** [LICENSE.txt:60-68](), [LICENSE.txt:705-718]()

---

# Page: Spell Checking Backend

# Spell Checking Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sonnet/README
- 3rdparty/sonnet/config-hunspell.h
- 3rdparty/sonnet/hunspelldebug.cpp
- 3rdparty/sonnet/hunspelldebug.h
- 3rdparty/sonnet/plugins/windows/windowsclient.cpp
- 3rdparty/sonnet/plugins/windows/windowsclient.h
- 3rdparty/sonnet/sonnet.pri
- 3rdparty/sonnet/sonnet/src/core/loader.cpp
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspellclient.h
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp
- 3rdparty/sonnet/spellcheckservice.cpp
- 3rdparty/sonnet/spellcheckservice.h

</details>



## Purpose and Scope

The Spell Checking Backend provides multi-language spell checking capabilities to Scrite through integration of the KDE Sonnet framework. This system enables real-time spell checking in the screenplay editor, structure view, and notes system, with platform-specific optimizations for Windows, macOS, and Linux.

For information about how spell checking integrates with the UI text components, see [Text Input Components](#3.3). For details about the broader text processing and formatting system, see [Text Processing & Formatting](#5).

## Architecture Overview

The spell checking system consists of three main layers: the service layer that interfaces with QML, the Sonnet core framework, and platform-specific backend plugins.

```mermaid
graph TB
    subgraph "QML UI Layer"
        TA["TextArea Components"]
        SE["ScreenplayEditor"] 
        NE["NotesEditor"]
    end
    
    subgraph "Service Layer"
        SCS["SpellCheckService"]
        TF["TextFragment"]
        SCR["SpellCheckServiceResult"]
    end
    
    subgraph "Sonnet Core"
        SP["Speller"]
        LDR["Loader"]
        CLI["Client"]
        TB["TextBreaks"]
    end
    
    subgraph "Platform Backends"
        WC["WindowsClient<br/>ISpellChecker"]
        NSC["NSSpellCheckerClient<br/>AppKit"]
        HC["HunspellClient<br/>libhunspell"]
    end
    
    subgraph "Document Integration"
        SD["ScriteDocument"]
        IGN["spellCheckIgnoreList"]
        CHAR["characterNames"]
    end
    
    TA --> SCS
    SE --> SCS
    NE --> SCS
    
    SCS --> SP
    SCS --> SD
    SP --> LDR
    LDR --> CLI
    
    CLI --> WC
    CLI --> NSC  
    CLI --> HC
    
    SD --> IGN
    SD --> CHAR
    
    SCS --> TF
    SCS --> SCR
```

**Sources:** [3rdparty/sonnet/spellcheckservice.h:1-134](), [3rdparty/sonnet/sonnet/src/core/loader.cpp:51-398]()

## Core Service Layer

The `SpellCheckService` class serves as the primary interface between Scrite's QML components and the Sonnet framework. This service operates asynchronously to prevent UI blocking during spell checking operations.

### SpellCheckService Architecture

```mermaid
graph TB
    subgraph "SpellCheckService"
        TEXT["text<br/>QString"]
        METHOD["method<br/>Automatic/OnDemand"]
        ASYNC["asynchronous<br/>bool"]
        FRAGMENTS["misspelledFragments<br/>QList<TextFragment>"]
    end
    
    subgraph "Processing Pipeline" 
        TIMER["ExecLaterTimer<br/>m_updateTimer"]
        MT["ModificationTracker<br/>m_textTracker"]
        REQ["SpellCheckServiceRequest"]
        WATCHER["QFutureWatcher"]
    end
    
    subgraph "Background Thread"
        TPOOL["SpellCheckServiceThreadPool"]
        INIT["InitializeSpellCheckThread"]
        CHECK["CheckSpellings"]
        SUGG["GetSpellingSuggestions"]
        ADD["AddToDictionary"]
    end
    
    TEXT --> MT
    METHOD --> TIMER
    ASYNC --> TIMER
    
    TIMER --> REQ
    MT --> REQ
    REQ --> TPOOL
    
    TPOOL --> INIT
    TPOOL --> CHECK
    TPOOL --> SUGG  
    TPOOL --> ADD
    
    CHECK --> WATCHER
    WATCHER --> FRAGMENTS
```

**Sources:** [3rdparty/sonnet/spellcheckservice.h:63-132](), [3rdparty/sonnet/spellcheckservice.cpp:181-215]()

### Text Processing Pipeline

The spell checking process involves breaking text into word fragments, checking each word against the dictionary, and generating suggestions for misspelled words:

| Stage | Function | Purpose |
|-------|----------|---------|
| Text Breaking | `Sonnet::TextBreaks::wordBreaks()` | Identifies word boundaries in text |
| Dictionary Check | `EnglishLanguageSpeller::isMisspelled()` | Validates words against dictionary |
| Filtering | Character names and ignore list | Excludes screenplay-specific terms |
| Suggestion Generation | `EnglishLanguageSpeller::suggest()` | Provides spelling alternatives |

The system includes intelligent filtering for screenplay content, excluding character names and user-defined ignore lists from spell checking.

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:115-161](), [3rdparty/sonnet/spellcheckservice.cpp:293-298]()

## Platform-Specific Backends

Scrite uses different spell checking backends optimized for each target platform, avoiding external dependencies while leveraging native system capabilities.

### Backend Selection Strategy

```mermaid
graph TB
    START["Application Start"]
    
    subgraph "Platform Detection"
        MACOS["macOS"]
        WIN["Windows"] 
        LINUX["Linux"]
    end
    
    subgraph "Backend Loading"
        NS["NSSpellCheckerClient<br/>Native AppKit"]
        WS["WindowsClient<br/>ISpellChecker COM"]
        HS["HunspellClient<br/>libhunspell"]
    end
    
    subgraph "Reliability Scoring"
        NSR["Reliability: 30"]
        WSR["Reliability: 30"]
        HSR["Reliability: 40"]
    end
    
    START --> MACOS
    START --> WIN
    START --> LINUX
    
    MACOS --> NS
    WIN --> WS
    LINUX --> HS
    
    NS --> NSR
    WS --> WSR
    HS --> HSR
```

**Sources:** [3rdparty/sonnet/sonnet.pri:45-73](), [3rdparty/sonnet/plugins/windows/windowsclient.h:28-48]()

### Windows Backend Implementation

The Windows backend leverages the native `ISpellChecker` COM interface through the `WindowsClient` and `WindowsSpellerPlugin` classes:

```mermaid
graph LR
    subgraph "COM Infrastructure"
        COMSS["Microsoft::COM<br/>CoInitializeEx"]
        COMIF["COMInterface<T><br/>Smart Pointer"]
    end
    
    subgraph "Spell Checker Factory"
        SCF["ISpellCheckerFactory"]
        LANGS["get_SupportedLanguages"]
        CREATE["CreateSpellChecker"]
    end
    
    subgraph "Spell Checker Interface"
        SC["ISpellChecker"]
        CHECK["Check()"]
        SUGGEST["Suggest()"]
        ADD["Add()"]
    end
    
    COMSS --> SCF
    COMIF --> SCF
    SCF --> LANGS
    SCF --> CREATE
    CREATE --> SC
    SC --> CHECK
    SC --> SUGGEST
    SC --> ADD
```

**Sources:** [3rdparty/sonnet/plugins/windows/windowsclient.cpp:24-311](), [3rdparty/sonnet/plugins/windows/windowsclient.h:50-70]()

## Plugin Loading System

The Sonnet `Loader` class manages discovery and initialization of spell checking backends through a plugin architecture that supports both dynamic loading and static compilation.

### Loader Architecture

```mermaid
graph TB
    subgraph "Loader Singleton"
        LOAD["Loader::openLoader()"]
        SETTINGS["Settings"]
        CACHE["spellerCache<br/>QHash<QString, QSharedPointer>"]
    end
    
    subgraph "Plugin Management"
        LANGCLI["languageClients<br/>QMap<QString, QVector<Client*>>"]
        CLIENTS["clients<br/>QStringList"]
        PLUGLOAD["loadPlugins()"]
    end
    
    subgraph "Static Plugin Loading"
        NSLOAD["NSSpellCheckerClient<br/>macOS"]
        WINLOAD["WindowsClient<br/>Windows"]
        HUNLOAD["HunspellClient<br/>Linux"]
    end
    
    subgraph "Reliability Sorting"
        REL["Client::reliability()"]
        SORT["Sort by reliability"]
        SELECT["Select best client"]
    end
    
    LOAD --> SETTINGS
    LOAD --> CACHE
    LOAD --> PLUGLOAD
    
    PLUGLOAD --> NSLOAD
    PLUGLOAD --> WINLOAD  
    PLUGLOAD --> HUNLOAD
    
    NSLOAD --> LANGCLI
    WINLOAD --> LANGCLI
    HUNLOAD --> LANGCLI
    
    LANGCLI --> REL
    REL --> SORT
    SORT --> SELECT
```

**Sources:** [3rdparty/sonnet/sonnet/src/core/loader.cpp:76-144](), [3rdparty/sonnet/sonnet/src/core/loader.cpp:297-391]()

### Language Detection and Client Selection

The loader maintains a mapping of supported languages to available clients, with automatic selection based on reliability scores:

| Platform | Client | Reliability | Language Detection |
|----------|--------|-------------|-------------------|
| macOS | NSSpellCheckerClient | 30 | System preference |
| Windows | WindowsClient | 30 | `get_SupportedLanguages()` |
| Linux | HunspellClient | 40 | Dictionary file scan |

**Sources:** [3rdparty/sonnet/plugins/windows/windowsclient.cpp:149-185](), [3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspellclient.h:41-44]()

## Integration with Scrite Document Model

The spell checking system integrates closely with Scrite's document model to provide context-aware spell checking that understands screenplay-specific terminology.

### Document Context Integration

```mermaid
graph LR
    subgraph "Spell Check Request"
        REQ["SpellCheckServiceRequest"]
        TEXT["text"]
        CHARS["characterNames"]
        IGNORE["ignoreList"]
    end
    
    subgraph "ScriteDocument"
        SD["ScriteDocument::instance()"]
        STRUCT["structure()"]
        CHARNAMES["characterNames()"]
        IGNORELIST["spellCheckIgnoreList()"]
    end
    
    subgraph "Filtering Logic"
        WORDCHECK["speller.isMisspelled()"]
        CHARFILTER["characterNames.contains()"]
        IGNOREFILTER["ignoreList.contains()"]
        POSSESSIVE["ends with 's"]
    end
    
    SD --> STRUCT
    STRUCT --> CHARNAMES
    SD --> IGNORELIST
    
    REQ --> CHARS
    REQ --> IGNORE
    CHARNAMES --> CHARS
    IGNORELIST --> IGNORE
    
    WORDCHECK --> CHARFILTER
    CHARFILTER --> IGNOREFILTER
    IGNOREFILTER --> POSSESSIVE
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:293-298](), [3rdparty/sonnet/spellcheckservice.cpp:140-151]()

### Asynchronous Processing Model

The spell checking service operates asynchronously using Qt's concurrent framework to prevent UI blocking:

```mermaid
graph TB
    subgraph "Main Thread"
        UI["UI Text Change"]
        SCS["SpellCheckService"]
        TIMER["500ms Delay Timer"]
        WATCHER["QFutureWatcher"]
    end
    
    subgraph "Background Thread" 
        TPOOL["Single Thread Pool"]
        SONNET["Sonnet::Speller"]
        BREAKS["TextBreaks::wordBreaks"]
        CHECK["Check Each Word"]
    end
    
    subgraph "Result Processing"
        RESULT["SpellCheckServiceResult"]
        FRAGMENTS["misspelledFragments"]
        QMLUPDATE["QML Property Update"]
    end
    
    UI --> SCS
    SCS --> TIMER
    TIMER --> TPOOL
    
    TPOOL --> SONNET
    SONNET --> BREAKS
    BREAKS --> CHECK
    
    CHECK --> RESULT
    RESULT --> WATCHER
    WATCHER --> FRAGMENTS
    FRAGMENTS --> QMLUPDATE
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:256-308](), [3rdparty/sonnet/spellcheckservice.cpp:379-399]()