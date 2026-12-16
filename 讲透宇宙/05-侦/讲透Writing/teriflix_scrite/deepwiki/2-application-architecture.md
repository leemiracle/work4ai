<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 2 Application Architecture · fetched 2026-11-12 -->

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

