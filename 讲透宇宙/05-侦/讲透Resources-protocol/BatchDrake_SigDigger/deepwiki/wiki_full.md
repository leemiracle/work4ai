# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [App/Loader.cpp](App/Loader.cpp)
- [Audio/AudioFileSaver.cpp](Audio/AudioFileSaver.cpp)
- [Default/Inspection/InspToolWidgetFactory.cpp](Default/Inspection/InspToolWidgetFactory.cpp)
- [Default/Inspection/InspToolWidgetFactory.h](Default/Inspection/InspToolWidgetFactory.h)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [i18n/SigDigger_en_US.ts](i18n/SigDigger_en_US.ts)
- [i18n/SigDigger_zh_CN.ts](i18n/SigDigger_zh_CN.ts)
- [include/Application.h](include/Application.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)
- [include/UIMediator.h](include/UIMediator.h)
- [main.cpp](main.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive overview of SigDigger, a Qt-based software-defined radio (SDR) signal analysis application. SigDigger enables users to analyze RF signals in both frequency and time domains, supporting various signal sources including SDR hardware, recorded signal files, and remote analyzers. The application is built on top of the Suscan signal processing library and features an extensible plugin architecture.

This overview covers the core application architecture, plugin system, signal processing pipeline, and UI organization. For detailed information about specific subsystems, see [Application Structure and Lifecycle](#3.1), [UI System and Mediation](#3.2), [Signal Processing Pipeline](#3.3), and [Plugin and Factory System](#3.4).

## High-Level Application Architecture

SigDigger follows a layered architecture with clear separation between the application core, UI mediation layer, signal processing backend, and plugin system.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application"]
        AppUI["AppUI"]
        MainWindow["MainWindow"]
    end
    
    subgraph "UI Mediation Layer" 
        UIMediator["UIMediator"]
        AppConfig["AppConfig"]
    end
    
    subgraph "UI Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"] 
        PanoramicDialog["PanoramicDialog"]
        ToolWidgets["Tool Widgets"]
        TabWidgets["Tab Widgets"]
        InspWidgets["Inspection Widgets"]
    end
    
    subgraph "Signal Processing Backend"
        SuscanAnalyzer["Suscan::Analyzer"]
        SuscanSource["Suscan::Source"]
        SuscanLib["Suscan Library"]
    end
    
    subgraph "Plugin System"
        Singleton["Suscan::Singleton"]
        Factories["Widget Factories"]
        Registration["Registration System"]
    end
    
    subgraph "External Systems"
        Hardware["SDR Hardware"]
        Files["Signal Files"] 
        Network["Remote Analyzers"]
    end
    
    App --> UIMediator
    App --> AppUI
    UIMediator --> AppConfig
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> ToolWidgets
    UIMediator --> TabWidgets
    UIMediator --> InspWidgets
    
    UIMediator --> SuscanAnalyzer
    SuscanAnalyzer --> SuscanSource
    SuscanSource --> Hardware
    SuscanSource --> Files
    SuscanSource --> Network
    
    Singleton --> Factories
    Factories --> ToolWidgets
    Factories --> TabWidgets
    Factories --> InspWidgets
    Registration --> Singleton
```

Sources: [App/Application.cpp:63-75](), [UIMediator/UIMediator.cpp:735-797](), [Suscan/Library.cpp:95-122]()

## Core Application Components

The application's main entry point and lifecycle management are handled by several key classes that work together to initialize, configure, and run the signal analysis system.

```mermaid
graph TB
    main["main()"] --> Loader["Loader"]
    Loader --> Application["Application"]
    Loader --> InitThread["InitThread"]
    
    Application --> UIMediator["UIMediator"]
    Application --> AppUI["AppUI"]
    Application --> SuscanAnalyzer["std::unique_ptr<Suscan::Analyzer>"]
    Application --> Scanner["Scanner*"]
    
    UIMediator --> AppConfig["AppConfig*"]
    UIMediator --> MainWindow["QMainWindow*"]
    UIMediator --> RequestTracker["Suscan::AnalyzerRequestTracker*"]
    UIMediator --> Components["QList<UIComponent*>"]
    UIMediator --> TabWidgets["QList<TabWidget*>"]
    UIMediator --> Inspectors["QList<InspectionWidget*>"]
    
    InitThread --> SuscanSingleton["Suscan::Singleton"]
    SuscanSingleton --> DeviceFacade["Suscan::DeviceFacade"]
```

Sources: [main.cpp:183-251](), [App/Application.cpp:52-75](), [UIMediator/UIMediator.cpp:51-154](), [App/Loader.cpp:94-145]()

The `Application` class serves as the primary controller, managing the analyzer lifecycle and coordinating between the UI and signal processing subsystems. The `UIMediator` acts as the central coordinator for all UI components, implementing the mediator pattern to manage complex interactions between different parts of the interface.

## Plugin and Factory Architecture

SigDigger uses an extensible plugin architecture that allows dynamic registration of UI components through factory patterns. This system enables modularity and extensibility without modifying core application code.

```mermaid
graph TB
    subgraph "Registration System"
        Registration["Default/Registration.cpp"] --> SuscanSingleton["Suscan::Singleton"]
    end
    
    subgraph "Factory Base Classes"
        ToolWidgetFactory["ToolWidgetFactory"]
        TabWidgetFactory["TabWidgetFactory"]
        InspectionWidgetFactory["InspectionWidgetFactory"] 
        SourceConfigWidgetFactory["SourceConfigWidgetFactory"]
        ToolBarWidgetFactory["ToolBarWidgetFactory"]
        UIListenerFactory["UIListenerFactory"]
    end
    
    subgraph "Concrete Factories"
        AudioWidgetFactory["AudioWidgetFactory"] --> ToolWidgetFactory
        SourceWidgetFactory["SourceWidgetFactory"] --> ToolWidgetFactory
        InspToolWidgetFactory["InspToolWidgetFactory"] --> ToolWidgetFactory
        FFTWidgetFactory["FFTWidgetFactory"] --> ToolWidgetFactory
        
        GenericInspectorFactory["GenericInspectorFactory"] --> InspectionWidgetFactory
        RMSInspectorFactory["RMSInspectorFactory"] --> InspectionWidgetFactory
        
        FileSourcePageFactory["FileSourcePageFactory"] --> SourceConfigWidgetFactory
        SoapySDRSourcePageFactory["SoapySDRSourcePageFactory"] --> SourceConfigWidgetFactory
    end
    
    subgraph "Widget Instances"
        AudioWidget["AudioWidget"]
        SourceWidget["SourceWidget"]
        InspToolWidget["InspToolWidget"] 
        GenericInspector["GenericInspector"]
        RMSInspector["RMSInspector"]
    end
    
    Registration --> ToolWidgetFactory
    Registration --> TabWidgetFactory
    Registration --> InspectionWidgetFactory
    Registration --> SourceConfigWidgetFactory
    
    SuscanSingleton --> UIMediator["UIMediator"]
    UIMediator --> AudioWidget
    UIMediator --> SourceWidget
    UIMediator --> InspToolWidget
    UIMediator --> GenericInspector
    UIMediator --> RMSInspector
```

Sources: [UIMediator/UIMediator.cpp:689-732](), [include/Suscan/Library.h:277-290](), [Default/Inspection/InspToolWidgetFactory.cpp:25-50](), [Suscan/Library.cpp:449-486]()

The factory system is initialized during startup through the `Registration` system, which registers concrete factory implementations with the `Suscan::Singleton`. The `UIMediator` then uses these factories to dynamically create UI components as needed.

## Signal Processing Data Flow

The signal processing pipeline follows a message-driven architecture where data flows from signal sources through the Suscan analyzer to UI components via the UIMediator.

```mermaid
graph TB
    subgraph "Signal Sources"
        Hardware["SDR Hardware"]
        FileSource["Signal Files"] 
        RemoteAnalyzer["Remote Analyzers"]
        NetworkSources["Network Sources"]
    end
    
    subgraph "Suscan Core"
        SourceConfig["Suscan::Source::Config"] 
        Analyzer["Suscan::Analyzer"]
        Messages["Message Types"]
    end
    
    subgraph "Message Types"
        PSDMessage["PSDMessage"]
        SamplesMessage["SamplesMessage"]
        InspectorMessage["InspectorMessage"] 
        SourceInfoMessage["SourceInfoMessage"]
        StatusMessage["StatusMessage"]
    end
    
    subgraph "Application Layer"
        Application["Application"]
        UIMediator["UIMediator"]
    end
    
    subgraph "UI Display Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"]
        Inspectors["Inspection Widgets"]
        AudioWidget["AudioWidget"]
    end
    
    Hardware --> SourceConfig
    FileSource --> SourceConfig
    RemoteAnalyzer --> SourceConfig
    NetworkSources --> SourceConfig
    
    SourceConfig --> Analyzer
    Analyzer --> PSDMessage
    Analyzer --> SamplesMessage
    Analyzer --> InspectorMessage
    Analyzer --> SourceInfoMessage
    Analyzer --> StatusMessage
    
    PSDMessage --> Application
    SamplesMessage --> Application
    InspectorMessage --> Application
    SourceInfoMessage --> Application
    StatusMessage --> Application
    
    Application --> UIMediator
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> Inspectors
    UIMediator --> AudioWidget
```

Sources: [App/Application.cpp:269-312](), [App/Application.cpp:512-544](), [UIMediator/UIMediator.cpp:824-865](), [include/UIMediator.h:129-141]()

Messages flow from the `Suscan::Analyzer` to the `Application` class through Qt's signal-slot mechanism, then get routed to appropriate UI components via the `UIMediator`. This architecture ensures loose coupling between signal processing and UI layers.

## UI Component Organization

The UI system is organized around the mediator pattern, with `UIMediator` coordinating interactions between various specialized display and control components.

```mermaid
graph TB
    subgraph "Main Window Structure"
        MainWindow["MainWindow"] --> MainTab["QTabWidget (mainTab)"]
        MainWindow --> MenuBar["Menu Bar"]
        MainWindow --> ToolBars["Tool Bars"]
        MainWindow --> StatusBar["Status Bar"]
    end
    
    subgraph "Primary Display Components"
        MainSpectrum["MainSpectrum"] 
        TimeWindow["TimeWindow"]
        PanoramicDialog["PanoramicDialog"]
    end
    
    subgraph "Side Panel Components"
        ToolWidgets["Tool Widgets"]
        SourceWidget["SourceWidget"]
        AudioWidget["AudioWidget"]
        InspToolWidget["InspToolWidget"]
        FFTWidget["FFTWidget"]
    end
    
    subgraph "Tab System"
        TabWidgets["Tab Widgets"]
        FloatingTabWindow["FloatingTabWindow"]
        DefaultTabWidget["DefaultTabWidget"]
    end
    
    subgraph "Configuration Dialogs"
        ConfigDialog["ConfigDialog"]
        DeviceDialog["DeviceDialog"] 
        BookmarkManagerDialog["BookmarkManagerDialog"]
        LogDialog["LogDialog"]
    end
    
    MainTab --> MainSpectrum
    MainTab --> TabWidgets
    
    MainSpectrum --> ToolWidgets
    ToolWidgets --> SourceWidget
    ToolWidgets --> AudioWidget
    ToolWidgets --> InspToolWidget
    ToolWidgets --> FFTWidget
    
    TabWidgets --> FloatingTabWindow
    TabWidgets --> DefaultTabWidget
    
    UIMediator["UIMediator"] --> MainWindow
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> ConfigDialog
    UIMediator --> DeviceDialog
```

Sources: [UIMediator/UIMediator.cpp:194-234](), [UIMediator/UIMediator.cpp:687-703](), [Components/MainWindow.cpp](), [UIMediator/UIMediator.cpp:294-376]()

The main interface centers around the `MainSpectrum` display for frequency domain analysis, with supporting tool widgets in side panels and additional analysis capabilities available through tabs that can be docked or floated as separate windows.

## Configuration and State Management

Configuration and application state are managed through a hierarchical system with persistence capabilities and runtime synchronization across components.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppConfig["AppConfig"]
        SourceConfig["Suscan::Source::Config"]
        AnalyzerParams["Suscan::AnalyzerParams"] 
        ColorConfig["ColorConfig"]
        GuiConfig["GuiConfig"]
        AudioConfig["AudioConfig"]
    end
    
    subgraph "Persistence Layer"
        Singleton["Suscan::Singleton"]
        ConfigContext["ConfigContext"]
        SuscanObject["Suscan::Object"]
    end
    
    subgraph "Runtime State"
        UIState["UI Component States"]
        AnalyzerState["Analyzer State"]
        ProfileState["Profile State"]
    end
    
    subgraph "Configuration UI"
        ConfigDialog["ConfigDialog"]
        ProfileConfigTab["ProfileConfigTab"]
        ColorConfigTab["ColorConfigTab"] 
        AudioConfigTab["AudioConfigTab"]
        LocationConfigTab["LocationConfigTab"]
    end
    
    AppConfig --> SourceConfig
    AppConfig --> AnalyzerParams
    AppConfig --> ColorConfig
    AppConfig --> GuiConfig
    AppConfig --> AudioConfig
    
    Singleton --> ConfigContext
    ConfigContext --> SuscanObject
    
    UIMediator["UIMediator"] --> AppConfig
    UIMediator --> UIState
    UIMediator --> AnalyzerState
    UIMediator --> ProfileState
    
    ConfigDialog --> ProfileConfigTab
    ConfigDialog --> ColorConfigTab
    ConfigDialog --> AudioConfigTab
    ConfigDialog --> LocationConfigTab
    
    UIMediator --> ConfigDialog
```

Sources: [UIMediator/UIMediator.cpp:1105-1129](), [UIMediator/UIMediator.cpp:1161-1246](), [include/AppConfig.h](), [Suscan/Library.cpp:680-687]()

The configuration system supports both application-wide settings and component-specific configurations, with automatic persistence and the ability to import/export profiles for different signal analysis scenarios.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/win32deps/action.yml](.github/actions/win32deps/action.yml)
- [.github/workflows/build-stable-release.yml](.github/workflows/build-stable-release.yml)
- [.github/workflows/ci-linuxonly.yml](.github/workflows/ci-linuxonly.yml)
- [.github/workflows/ci-nowindows.yml](.github/workflows/ci-nowindows.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/develop-release-amateurdsn.yml](.github/workflows/develop-release-amateurdsn.yml)
- [.github/workflows/develop-release-linuxonly.yml](.github/workflows/develop-release-linuxonly.yml)
- [.github/workflows/develop-release-nowindows.yml](.github/workflows/develop-release-nowindows.yml)
- [.github/workflows/develop-release.yml](.github/workflows/develop-release.yml)
- [icons/Icons.qrc](icons/Icons.qrc)
- [ui/MainWindow.ui](ui/MainWindow.ui)

</details>



This document provides an overview of how to obtain, build, and begin using SigDigger, a Qt-based signal analysis application. It covers the essential steps to get SigDigger running on your system and introduces the basic workflow for signal analysis.

For detailed building instructions and dependency management, see [Building and Installation](#2.1). For comprehensive configuration and usage information, see [Basic Configuration and Usage](#2.2). For information about SigDigger's internal architecture and development, see [Architecture](#3).

## Installation Options

SigDigger can be obtained through several methods, each targeting different user needs and technical expertise levels.

### Pre-built Packages

The project provides automated builds for major platforms through GitHub Actions CI/CD:

| Platform | Package Format | Workflow | Output Location |
|----------|---------------|----------|-----------------|
| Linux | AppImage | `ci.yml` | `Scripts/*.AppImage` |
| macOS | DMG | `ci.yml` | `Scripts/*.dmg` |  
| Windows | ZIP Archive | `ci.yml` | `Scripts/SigDigger-*.zip` |

**Build Process Overview**

```mermaid
graph TB
    subgraph "GitHub Actions CI/CD"
        Push["Push to master"] --> Trigger["Workflow Trigger"]
        PR["Pull Request"] --> Trigger
        Manual["Manual Dispatch"] --> Trigger
    end
    
    subgraph "Platform Builds"
        Trigger --> LinuxBuild["build-linux-appimage"]
        Trigger --> MacBuild["build-macos"] 
        Trigger --> WinBuild["build-windows"]
    end
    
    subgraph "Dependency Installation"
        LinuxBuild --> LinuxDeps["linuxdeps action"]
        MacBuild --> MacDeps["macosdeps action"]
        WinBuild --> WinDeps["win32deps action"]
    end
    
    subgraph "Distribution Scripts"
        LinuxDeps --> AppImageScript["dist-appimage.sh"]
        MacDeps --> DMGScript["dist-dmg.sh"]
        WinDeps --> MinGWScript["dist-mingw32.sh"]
    end
    
    subgraph "Build Artifacts"
        AppImageScript --> AppImage["*.AppImage"]
        DMGScript --> DMG["*.dmg"]
        MinGWScript --> ZIP["SigDigger-*.zip"]
    end
    
    subgraph "Release Deployment"
        AppImage --> Artifacts["GitHub Artifacts"]
        DMG --> Artifacts
        ZIP --> Artifacts
    end
```

Sources: [.github/workflows/ci.yml:19-95](), [.github/workflows/develop-release.yml:10-163](), [.github/actions/win32deps/action.yml:1-26]()

### Building from Source

Users requiring customization or working with development versions can build SigDigger from source. The build system uses the same scripts executed by the CI/CD pipeline.

**Core Build Dependencies**

```mermaid
graph TB
    subgraph "Build Environment"
        Qt["Qt Framework<br/>(Qt5/Qt6)"]
        CMake["CMake Build System"]
        Compiler["C++ Compiler<br/>(GCC, Clang, MSVC)"]
    end
    
    subgraph "Signal Processing Libraries"
        Suscan["Suscan Library"]
        SigUtils["SigUtils Library"]
        FFTW["FFTW3"]
        Volk["VOLK"]
        SoapySDR["SoapySDR"]
    end
    
    subgraph "Audio & I/O Libraries"
        PortAudio["PortAudio"]
        LibSndFile["libsndfile"]
        LibXML2["libxml2"]
        LibUSB["libusb"]
    end
    
    subgraph "Platform-Specific Tools"
        LinuxDeploy["linuxdeployqt<br/>(Linux)"]
        MacDeploy["macdeployqt<br/>(macOS)"]
        MSys2["MSys2<br/>(Windows)"]
    end
    
    Qt --> SigDigger["SigDigger Application"]
    CMake --> SigDigger
    Compiler --> SigDigger
    Suscan --> SigDigger
    SigUtils --> SigDigger
    FFTW --> SigDigger
    Volk --> SigDigger
    SoapySDR --> SigDigger
    PortAudio --> SigDigger
    LibSndFile --> SigDigger
    LibXML2 --> SigDigger
    LibUSB --> SigDigger
```

Sources: [.github/actions/win32deps/action.yml:19](), [.github/workflows/build-stable-release.yml:20-47](), [.github/workflows/develop-release.yml:74]()

## Application Startup and Basic Workflow

Once SigDigger is installed and launched, users interact with the application through its main window interface, which provides access to all signal analysis functionality.

**Application Launch Sequence**

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant UIMediator
    participant AppConfig
    participant Suscan
    
    User->>MainWindow: "Launch SigDigger"
    MainWindow->>AppConfig: "Load configuration"
    MainWindow->>UIMediator: "Initialize UI components"
    UIMediator->>Suscan: "Initialize signal processing"
    Suscan-->>UIMediator: "Ready for sources"
    UIMediator-->>MainWindow: "UI ready"
    MainWindow-->>User: "Application window displayed"
    
    User->>MainWindow: "actionRun triggered"
    MainWindow->>UIMediator: "Start capture"
    UIMediator->>Suscan: "Configure analyzer"
    Suscan-->>UIMediator: "PSD/Sample messages"
    UIMediator-->>MainWindow: "Update spectrum display"
```

Sources: [ui/MainWindow.ui:4-51](), [ui/MainWindow.ui:160-174](), [ui/MainWindow.ui:175-183]()

## Main Application Interface

The SigDigger main window follows a tabbed interface design that organizes different analysis views and tools.

**Main Window Layout Structure**

```mermaid
graph TB
    subgraph "MainWindow"
        MenuBar["menuBar<br/>(File, View, Help)"]
        MainToolBar["mainToolBar<br/>(Run, Settings, Bookmarks)"]
        HelpToolBar["helpToolBar<br/>(About)"]
        CentralWidget["centralWidget"]
        StatusBar["statusBar"]
    end
    
    subgraph "Central Widget Layout"
        CentralWidget --> MainTab["mainTab<br/>(QTabWidget)"]
        MainTab --> SpectrumTab["Spectrum Analysis Tab"]
        MainTab --> TimeTab["Time Domain Tab"]
        MainTab --> AudioTab["Audio Processing Tab"]
        MainTab --> InspectorTabs["Inspector Tabs"]
    end
    
    subgraph "Menu System"
        MenuBar --> FileMenu["menuFile<br/>(Start, Import/Export, Quit)"]
        MenuBar --> ViewMenu["menuView<br/>(Devices, Panoramic, Settings)"]
        MenuBar --> HelpMenu["menuHelp<br/>(About)"]
    end
    
    subgraph "Toolbar Actions"
        MainToolBar --> ActionRun["actionRun<br/>(Ctrl+R)"]
        MainToolBar --> ActionSetup["actionSetup<br/>(Settings)"]
        MainToolBar --> ActionBookmarks["Bookmark actions"]
        HelpToolBar --> ActionAbout["actionAbout"]
    end
```

Sources: [ui/MainWindow.ui:38-51](), [ui/MainWindow.ui:61-114](), [ui/MainWindow.ui:116-146](), [ui/MainWindow.ui:160-365]()

## Essential User Actions

The primary workflow involves configuring a signal source, starting capture, and analyzing the received signals through various display modes.

| Action | UI Element | Keyboard Shortcut | Purpose |
|--------|------------|-------------------|---------|
| Start/Stop Capture | `actionRun` | `Ctrl+R` | Toggle signal acquisition |
| Open Settings | `actionSetup` | - | Configure signal sources and analysis parameters |
| Device Management | `actionDevices` | `Ctrl+D` | Manage SDR hardware and signal sources |
| Panoramic View | `actionPanoramicSpectrum` | `Ctrl+P` | Wide-band spectrum scanning |
| Add Bookmark | `actionAddBookmark` | `Ctrl+B` | Save frequency/mode combinations |
| Open File | `actionReplayFile` | `Ctrl+O` | Analyze recorded signal files |

Sources: [ui/MainWindow.ui:160-174](), [ui/MainWindow.ui:246-257](), [ui/MainWindow.ui:285-296](), [ui/MainWindow.ui:318-329](), [ui/MainWindow.ui:354-365]()

## Next Steps

After installation, users should:

1. **Configure Signal Sources**: Access the settings dialog via `actionSetup` to configure SDR hardware or file sources. For detailed source configuration, see [Basic Configuration and Usage](#2.2).

2. **Understand the Build System**: Developers should familiarize themselves with the distribution scripts and CI/CD workflows. For comprehensive build information, see [Building and Installation](#2.1).

3. **Explore the Architecture**: Advanced users and developers should review the application structure and plugin system. For detailed architectural information, see [Architecture](#3).

The application's modular design allows users to progressively explore more advanced features as their signal analysis needs evolve.

Sources: [ui/MainWindow.ui:175-183](), [.github/workflows/ci.yml:33-39](), [.github/workflows/develop-release.yml:128-134]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/linuxdeps/action.yml](.github/actions/linuxdeps/action.yml)
- [.github/actions/macosdeps/action.yml](.github/actions/macosdeps/action.yml)
- [.github/actions/win32deps/action.yml](.github/actions/win32deps/action.yml)
- [.github/workflows/build-stable-release.yml](.github/workflows/build-stable-release.yml)
- [.github/workflows/ci-linuxonly.yml](.github/workflows/ci-linuxonly.yml)
- [.github/workflows/ci-nowindows.yml](.github/workflows/ci-nowindows.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/develop-release-amateurdsn.yml](.github/workflows/develop-release-amateurdsn.yml)
- [.github/workflows/develop-release-linuxonly.yml](.github/workflows/develop-release-linuxonly.yml)
- [.github/workflows/develop-release-nowindows.yml](.github/workflows/develop-release-nowindows.yml)
- [.github/workflows/develop-release.yml](.github/workflows/develop-release.yml)
- [Default/SourceConfig/FileSourcePage.ui](Default/SourceConfig/FileSourcePage.ui)
- [Scripts/SigDigger.appdata.xml](Scripts/SigDigger.appdata.xml)
- [Scripts/build-all-centos7.sh](Scripts/build-all-centos7.sh)
- [Scripts/dist-appimage.sh](Scripts/dist-appimage.sh)
- [Scripts/dist-common.sh](Scripts/dist-common.sh)
- [Scripts/dist-dmg.sh](Scripts/dist-dmg.sh)
- [Scripts/dist-mingw32.sh](Scripts/dist-mingw32.sh)

</details>



This document provides comprehensive instructions for building SigDigger from source code on Linux, macOS, and Windows platforms. It covers dependency installation, build configuration, and deployment packaging for all supported operating systems.

For information about basic configuration after installation, see [Basic Configuration and Usage](#2.2). For details about the automated build system used in development, see [CI/CD and Deployment](#5.2).

## Overview

SigDigger uses a multi-stage build process that first builds its core dependencies (sigutils, suscan, SuWidgets) before building the main application. The build system supports both manual compilation and automated CI/CD deployment through GitHub Actions.

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Dependencies"
        SigUtils["sigutils<br/>(Signal Processing)"]
        Suscan["suscan<br/>(Analysis Engine)"] 
        SuWidgets["SuWidgets<br/>(UI Components)"]
        SigDigger["SigDigger<br/>(Main Application)"]
    end
    
    subgraph "External Dependencies"
        Qt["Qt 6<br/>(UI Framework)"]
        SoapySDR["SoapySDR<br/>(SDR Abstraction)"]
        FFTW["FFTW<br/>(FFT Library)"]
        LibSndFile["libsndfile<br/>(Audio I/O)"]
        PortAudio["PortAudio<br/>(Audio Backend)"]
        LibXML2["libxml2<br/>(Config Parser)"]
        Volk["Volk<br/>(SIMD Math)"]
    end
    
    subgraph "Build Tools"
        CMake["CMake<br/>(sigutils, suscan)"]
        QMake["QMake<br/>(SuWidgets, SigDigger)"]
        Make["Make/MinGW Make"]
    end
    
    subgraph "Platform Packaging"
        AppImage["Linux AppImage"]
        DMG["macOS DMG"]
        ZIP["Windows ZIP"]
    end
    
    SigUtils --> Suscan
    Suscan --> SuWidgets
    SuWidgets --> SigDigger
    
    SigUtils --> CMake
    Suscan --> CMake
    SuWidgets --> QMake
    SigDigger --> QMake
    
    Qt --> SuWidgets
    Qt --> SigDigger
    SoapySDR --> Suscan
    FFTW --> SigUtils
    LibSndFile --> Suscan
    PortAudio --> Suscan
    LibXML2 --> Suscan
    Volk --> SigUtils
    
    CMake --> Make
    QMake --> Make
    
    SigDigger --> AppImage
    SigDigger --> DMG
    SigDigger --> ZIP
```

Sources: [Scripts/dist-common.sh:324-367](), [.github/workflows/ci.yml:1-95]()

## Platform-Specific Build Instructions

### Linux (Ubuntu/Debian)

#### Dependencies Installation

The Linux build uses APT package manager for system dependencies and builds SoapySDR modules from source for enhanced SDR support.

```mermaid
graph LR
    subgraph "System Packages"
        APT["apt-get install"]
        QtAction["install-qt-action"]
    end
    
    subgraph "Core Libraries"
        LibUSB["libusb-1.0-0-dev"]
        LibSndFile["libsndfile1-dev"]
        JsonC["libjson-c-dev"]
        Volk["libvolk2-dev"]
        FFTW3["libfftw3-dev"]
        LibXML2["libxml2-dev"]
        PortAudio["portaudio19-dev"]
        ALSA["libasound2-dev"]
    end
    
    subgraph "SDR Support"
        SoapySDR["libsoapysdr-dev"]
        SoapyModules["soapysdr-module-all"]
        SDRPlay["SDRPlay API"]
        PlutoSDR["SoapyPlutoSDR"]
    end
    
    subgraph "Build Tools"
        LinuxDeployQt["linuxdeployqt"]
        AppImageTool["appimagetool"]
    end
    
    APT --> LibUSB
    APT --> LibSndFile
    APT --> JsonC
    APT --> Volk
    APT --> FFTW3
    APT --> LibXML2
    APT --> PortAudio
    APT --> ALSA
    APT --> SoapySDR
    APT --> SoapyModules
    
    QtAction --> Qt6["Qt 6.x"]
```

Sources: [.github/actions/linuxdeps/action.yml:12-109]()

#### Manual Build Process

1. **Install system dependencies:**
```bash
sudo apt-get update
sudo apt-get install build-essential cmake pkg-config git
sudo apt-get install libusb-1.0-0-dev libsndfile1-dev libjson-c-dev
sudo apt-get install libvolk2-dev libfftw3-dev libxml2-dev 
sudo apt-get install portaudio19-dev libasound2-dev
sudo apt-get install soapysdr-module-all libsoapysdr-dev
```

2. **Install Qt 6 development files:**
```bash
sudo apt-get install qt6-base-dev qt6-tools-dev
```

3. **Build SigDigger:**
```bash
git clone https://github.com/BatchDrake/SigDigger
cd SigDigger/Scripts
chmod +x dist-common.sh
./dist-common.sh
```

#### AppImage Creation

For distribution, Linux builds use the AppImage format with embedded dependencies:

```bash
cd SigDigger/Scripts
chmod +x dist-appimage.sh
SIGDIGGER_EMBED_SOAPYSDR=1 BUILDTYPE=Release ./dist-appimage.sh
```

Sources: [Scripts/dist-appimage.sh:136-180](), [Scripts/dist-common.sh:297-373]()

### macOS

#### Dependencies Installation

macOS builds use Homebrew for dependency management with special handling for Python versions and SoapySDR modules.

```mermaid
graph TB
    subgraph "Homebrew Packages"
        Brew["brew install"]
        PothosRepo["pothosware/homebrew-pothos"]
    end
    
    subgraph "Python Setup"
        Python311["python@3.11<br/>--force --overwrite"]
        Python312["python@3.12<br/>--force --overwrite"] 
        PythonSetuptools["python-setuptools"]
        Node18["node@18"]
    end
    
    subgraph "Core Dependencies"
        LibSndFile["libsndfile<br/>(reinstall)"]
        Volk["volk"]
        JsonC["json-c"] 
        FFTW["fftw"]
        LibXML2["libxml2"]
        PortAudio["portaudio"]
    end
    
    subgraph "SDR Stack"
        SoapySDR["soapysdr"]
        RTL["soapyrtlsdr"]
        HackRF["soapyhackrf"]
        BladeRF["soapybladerf"]
        AirSpy["soapyairspy"]
        RedPitaya["soapyredpitaya"]
        Iris["soapyiris"]
        LimeSDR["limesuite"]
        PlutoSDR["soapyplutosdr"]
    end
    
    subgraph "SDRPlay Support"
        SDRPlayAPI["SDRplayAPI-macos-installer"]
        SoapySDRPlay3["SoapySDRPlay3<br/>(from source)"]
    end
    
    Brew --> PothosRepo
    PothosRepo --> SoapySDR
    
    Brew --> Python311
    Brew --> Python312
    Brew --> PythonSetuptools
    Brew --> Node18
    
    Brew --> LibSndFile
    Brew --> Volk
    Brew --> JsonC
    Brew --> FFTW
    Brew --> LibXML2
    Brew --> PortAudio
    
    Brew --> RTL
    Brew --> HackRF
    Brew --> BladeRF
    Brew --> AirSpy
    Brew --> RedPitaya
    Brew --> Iris
    Brew --> LimeSDR
    Brew --> PlutoSDR
    
    SDRPlayAPI --> SoapySDRPlay3
```

Sources: [.github/actions/macosdeps/action.yml:27-99]()

#### Manual Build Process

1. **Install Homebrew and add custom repositories:**
```bash
brew tap pothosware/homebrew-pothos && brew update
```

2. **Install dependencies:**
```bash
brew install volk json-c fftw libxml2 portaudio
brew install soapysdr soapyrtlsdr soapyhackrf soapybladerf
brew install soapyairspy soapyredpitaya soapyiris limesuite
```

3. **Install Qt 6:**
```bash
# Use install-qt-action or manual Qt installation
```

4. **Build and create DMG:**
```bash
cd SigDigger/Scripts  
chmod +x dist-dmg.sh
SIGDIGGER_EMBED_SOAPYSDR=1 BUILDTYPE=Release ./dist-dmg.sh
```

#### DMG Bundle Creation

The macOS build creates a proper application bundle with framework embedding and code signing:

```mermaid
graph TB
    subgraph "Bundle Structure"
        Bundle["SigDigger.app/"]
        Contents["Contents/"]
        MacOS["MacOS/<br/>SigDigger, suscli, SoapySDRUtil"]
        Frameworks["Frameworks/<br/>*.dylib, SoapySDR modules"]
        Resources["Resources/<br/>suscan config"]
        InfoPlist["Info.plist"]
    end
    
    subgraph "Deploy Process"
        MacDeployQt["macdeployqt<br/>Qt framework embedding"]
        InstallNameTool["install_name_tool<br/>RPATH fixing"]
        Hdiutil["hdiutil<br/>DMG creation"]
    end
    
    Bundle --> Contents
    Contents --> MacOS
    Contents --> Frameworks
    Contents --> Resources
    Contents --> InfoPlist
    
    MacDeployQt --> Frameworks
    InstallNameTool --> Frameworks
    Bundle --> Hdiutil
```

Sources: [Scripts/dist-dmg.sh:200-218](), [Scripts/dist-dmg.sh:170-181]()

### Windows (MSYS2/MinGW64)

#### Dependencies Installation

Windows builds use MSYS2 with MinGW64 toolchain for a complete Unix-like build environment.

```mermaid
graph TB
    subgraph "MSYS2 Setup"
        MSYS2["msys2/setup-msys2@v2"]
        MinGW64["MINGW64 system"]
        PathInherit["path-type: inherit"]
    end
    
    subgraph "Core Packages"
        GCC["mingw-w64-x86_64-cc"]
        Make["mingw-w64-x86_64-make"] 
        CMake["mingw-w64-x86_64-cmake"]
        Git["git"]
        ZIP["zip"]
    end
    
    subgraph "Dependencies"
        LibSndFile["mingw-w64-x86_64-libsndfile"]
        FFTW["mingw-w64-x86_64-fftw"]
        Volk["mingw-w64-x86_64-volk"]
        LibXML2["mingw-w64-x86_64-libxml2"]
        LibUSB["mingw-w64-x86_64-libusb"]
        Qt6["mingw-w64-x86_64-qt6"]
        PortAudio["mingw-w64-x86_64-portaudio"]
    end
    
    subgraph "SDR Support"
        SoapySDR["mingw-w64-x86_64-soapysdr"]
        SoapyHackRF["mingw-w64-x86_64-soapyhackrf"]
        SoapyRTLSDR["mingw-w64-x86_64-soapyrtlsdr"]
    end
    
    subgraph "Additional Tools"
        LRelease["lrelease-qt6.exe → lrelease.exe"]
    end
    
    MSYS2 --> MinGW64
    MinGW64 --> GCC
    MinGW64 --> Make
    MinGW64 --> CMake
    MinGW64 --> Git
    MinGW64 --> ZIP
    
    MinGW64 --> LibSndFile
    MinGW64 --> FFTW
    MinGW64 --> Volk
    MinGW64 --> LibXML2
    MinGW64 --> LibUSB
    MinGW64 --> Qt6
    MinGW64 --> PortAudio
    
    MinGW64 --> SoapySDR
    MinGW64 --> SoapyHackRF
    MinGW64 --> SoapyRTLSDR
    
    Qt6 --> LRelease
```

Sources: [.github/actions/win32deps/action.yml:12-25]()

#### Manual Build Process

1. **Install MSYS2:**
   - Download and install MSYS2 from https://www.msys2.org/
   - Update package database: `pacman -Syu`

2. **Install dependencies:**
```bash
pacman -S git mingw-w64-x86_64-cc mingw-w64-x86_64-make
pacman -S mingw-w64-x86_64-cmake mingw-w64-x86_64-libsndfile
pacman -S mingw-w64-x86_64-fftw mingw-w64-x86_64-volk
pacman -S mingw-w64-x86_64-libxml2 mingw-w64-x86_64-qt6
pacman -S mingw-w64-x86_64-portaudio mingw-w64-x86_64-soapysdr
```

3. **Build and package:**
```bash
cd SigDigger/Scripts
chmod +x dist-mingw32.sh
BUILDTYPE=Release ./dist-mingw32.sh
```

#### Windows DLL Deployment

The Windows build uses a sophisticated DLL detection and bundling system:

```mermaid
graph TB
    subgraph "DLL Discovery"
        Strace["strace SigDigger --help"]
        LogParse["Parse loaded DLLs from log"]
        FilterSys["Filter out Windows system DLLs"]
    end
    
    subgraph "DLL Sources"
        DeployRoot["deploy-root/usr/lib/<br/>libsuscan.dll, libsigutils.dll"]
        MinGW64Lib["/mingw64/lib/<br/>suwidgets0.dll"]
        MinGW64Bin["/mingw64/bin/<br/>libportaudio.dll, etc."]
    end
    
    subgraph "Packaging"
        WinDeployQt["windeployqt<br/>Qt DLL embedding"]
        StagingDir["Staging Directory<br/>SigDigger.exe + DLLs"]
        ZipBundle["ZIP Archive Creation"]
    end
    
    subgraph "SoapySDR Modules"
        SoapyModules["/mingw64/lib/SoapySDR/modules0.8*/"]
        ModuleCopy["Copy to staging/"]
    end
    
    Strace --> LogParse
    LogParse --> FilterSys
    FilterSys --> DeployRoot
    FilterSys --> MinGW64Lib  
    FilterSys --> MinGW64Bin
    
    WinDeployQt --> StagingDir
    DeployRoot --> StagingDir
    MinGW64Lib --> StagingDir
    MinGW64Bin --> StagingDir
    
    SoapyModules --> ModuleCopy
    ModuleCopy --> StagingDir
    
    StagingDir --> ZipBundle
```

Sources: [Scripts/dist-mingw32.sh:54-142](), [Scripts/dist-mingw32.sh:98-125]()

## Common Build Process

All platforms share the same core build sequence managed by `dist-common.sh`:

### Build Flow

```mermaid
flowchart TD
    Start["./dist-common.sh"] --> SDK["locate_sdk()<br/>Verify tools: git, make, cmake, pkg-config"]
    SDK --> Qt["locate_qt()<br/>Find qmake6/qmake-qt6/qmake"]
    Qt --> Clean["Clean deploy and build directories"]
    Clean --> Clone["Clone repositories<br/>sigutils, suscan, SuWidgets, SigDigger"]
    
    Clone --> SigUtils["Build sigutils<br/>cmake + make install"]
    SigUtils --> Suscan["Build suscan<br/>cmake + make install"]
    Suscan --> SuWidgets["Build SuWidgets<br/>qmake + make install"]
    SuWidgets --> SigDigger["Build SigDigger<br/>qmake + make install"]
    
    SigDigger --> Plugins["build_plugins()<br/>Optional plugin compilation"]
    Plugins --> Deploy["Platform-specific deployment"]
    
    subgraph "Environment Variables"
        BuildType["BUILDTYPE=Release/Debug"]
        Branch["BRANCH=master"]
        SkipBuild["SIGDIGGER_SKIPBUILD"]
        EmbedSoapy["SIGDIGGER_EMBED_SOAPYSDR"]
    end
    
    BuildType --> SigUtils
    Branch --> Clone
    SkipBuild --> Clone
    EmbedSoapy --> Deploy
```

Sources: [Scripts/dist-common.sh:298-373](), [Scripts/dist-common.sh:314-367]()

### Build Configuration Options

| Environment Variable | Purpose | Default Value |
|---------------------|---------|---------------|
| `BUILDTYPE` | Build configuration | `Release` |
| `BRANCH` | Git branch to checkout | `master` |
| `SIGDIGGER_SKIPBUILD` | Skip clone and build steps | (empty) |
| `SIGDIGGER_EMBED_SOAPYSDR` | Include SoapySDR modules | (empty) |
| `PKGVERSION` | Package version string | (empty) |
| `CMAKE_OSX_ARCHITECTURES` | macOS target architectures | (empty) |

Sources: [Scripts/dist-common.sh:36-46](), [Scripts/dist-common.sh:309-312]()

## CI/CD Automated Builds

SigDigger includes comprehensive GitHub Actions workflows for automated building and deployment:

### Workflow Triggers

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to master"]
        PullRequest["Pull Request"]
        ManualDispatch["workflow_dispatch"]
        DebugEnabled["debug_enabled input"]
    end
    
    subgraph "Build Matrix"
        LinuxJob["build-linux-appimage<br/>ubuntu-20.04"]
        MacOSJob["build-macos<br/>macos-latest"]
        WindowsJob["build-windows<br/>windows-latest"]
    end
    
    subgraph "Artifacts"
        AppImage["*.AppImage"]
        DMGFile["*.dmg"] 
        ZIPFile["SigDigger-*.zip"]
    end
    
    Push --> LinuxJob
    Push --> MacOSJob
    Push --> WindowsJob
    
    PullRequest --> LinuxJob
    PullRequest --> MacOSJob
    PullRequest --> WindowsJob
    
    ManualDispatch --> DebugEnabled
    DebugEnabled --> LinuxJob
    
    LinuxJob --> AppImage
    MacOSJob --> DMGFile
    WindowsJob --> ZIPFile
```

Sources: [.github/workflows/ci.yml:3-14](), [.github/workflows/ci.yml:22-94]()

### Artifact Upload

Each successful build uploads platform-specific artifacts:

- **Linux**: `linux-latest-appimage/*.AppImage`
- **macOS**: `macos-latest-dmg/*.dmg`  
- **Windows**: `windows-latest-zip/*.zip`

Sources: [.github/workflows/ci.yml:41-45](), [.github/workflows/ci.yml:65-69](), [.github/workflows/ci.yml:90-94]()

## Troubleshooting

### Common Build Issues

| Problem | Platform | Solution |
|---------|----------|----------|
| Qt not found | All | Ensure Qt 6 is installed and qmake is in PATH |
| SoapySDR modules missing | Linux | Install `soapysdr-module-all` package |
| Python conflicts | macOS | Force-install Python versions as shown in deps |
| DLL not found | Windows | Check MSYS2 package installation |
| CMake configuration failed | All | Verify all dependencies are installed |

### Debug Build Mode

To enable debug builds with verbose output:

```bash
export BUILDTYPE=Debug
export VERBOSE=1
./dist-common.sh
```

Debug mode provides detailed build logs and additional diagnostic information when builds fail.

Sources: [Scripts/dist-common.sh:299-307](), [Scripts/dist-common.sh:150-167]()

### Interactive Debugging

The CI workflows support interactive debugging sessions through tmate when `debug_enabled` is set to true in manual dispatches.

Sources: [.github/workflows/ci.yml:26-28]()

---

# Page: Basic Configuration and Usage

# Basic Configuration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings/ProfileConfigTab.cpp](Settings/ProfileConfigTab.cpp)
- [Suscan/Source.cpp](Suscan/Source.cpp)
- [include/ConfigDialog.h](include/ConfigDialog.h)
- [include/ProfileConfigTab.h](include/ProfileConfigTab.h)
- [include/Suscan/Source.h](include/Suscan/Source.h)
- [ui/Config.ui](ui/Config.ui)
- [ui/LocationConfigTab.ui](ui/LocationConfigTab.ui)
- [ui/ProfileConfigTab.ui](ui/ProfileConfigTab.ui)

</details>



This page covers the essential configuration steps needed to get SigDigger running with a signal source and performing basic spectrum analysis. It focuses on the configuration dialog, source setup, and profile management needed for initial usage.

For detailed information about building and installation, see [Building and Installation](#2.1). For in-depth coverage of the configuration system architecture, see [Configuration Management](#4.6).

## Configuration System Overview

SigDigger uses a centralized configuration system built around the `ConfigDialog` class, which provides tabbed access to different configuration categories. The most important tab for basic usage is the source configuration, handled by the `ProfileConfigTab` class.

```mermaid
graph TB
    User["User"] --> ConfigDialog["ConfigDialog"]
    ConfigDialog --> ProfileTab["ProfileConfigTab<br/>(Source Configuration)"]
    ConfigDialog --> LocationTab["LocationConfigTab<br/>(Geographic Location)"]
    ConfigDialog --> OtherTabs["Other Config Tabs<br/>(Colors, Audio, etc.)"]
    
    ProfileTab --> SourceConfig["Suscan::Source::Config<br/>(Signal Source Parameters)"]
    ProfileTab --> SourceWidgets["SourceConfigWidget<br/>(Device-specific UI)"]
    
    SourceConfig --> LocalAnalyzer["Local Analyzer<br/>(SDR Hardware/Files)"]
    SourceConfig --> RemoteAnalyzer["Remote Analyzer<br/>(Network Connection)"]
    
    LocationTab --> Location["Suscan::Location<br/>(GPS Coordinates)"]
    
    ConfigDialog --> AppConfig["AppConfig<br/>(Application Settings)"]
    AppConfig --> UIMediator["UIMediator<br/>(Runtime Configuration)"]
```

**Configuration Dialog Architecture**

Sources: [include/ConfigDialog.h:46-112](), [Settings/ProfileConfigTab.cpp:46-53](), [ui/Config.ui:48-56]()

## Source Configuration Process

The source configuration process involves selecting a signal source type, configuring its parameters, and setting analysis options. This is primarily handled through the `ProfileConfigTab` interface.

```mermaid
flowchart TD
    Start["Start Configuration"] --> LoadProfile["Load Existing Profile<br/>ProfileConfigTab::onLoadProfileClicked()"]
    Start --> NewConfig["Create New Configuration"]
    
    LoadProfile --> SelectSource["Select Source Type<br/>ProfileConfigTab::onChangeSourceType()"]
    NewConfig --> SelectSource
    
    SelectSource --> SDRSource["SDR Hardware<br/>(SoapySDR)"]
    SelectSource --> FileSource["Signal Files<br/>(Raw I/Q, WAV)"]
    SelectSource --> RemoteSource["Remote Analyzer<br/>(Network)"]
    
    SDRSource --> ConfigSDR["Configure SDR Parameters<br/>SourceConfigWidget"]
    FileSource --> ConfigFile["Configure File Parameters<br/>SourceConfigWidget"]
    RemoteSource --> ConfigRemote["Configure Remote Connection<br/>Host/Port/Auth"]
    
    ConfigSDR --> SetFreq["Set Frequency & Sample Rate<br/>ProfileConfigTab::onSpinsChanged()"]
    ConfigFile --> SetFreq
    ConfigRemote --> SetFreq
    
    SetFreq --> SetProcessing["Set Processing Options<br/>DC Remove, IQ Balance, PPM"]
    SetProcessing --> SaveProfile["Save Profile<br/>ProfileConfigTab::onSaveProfile()"]
    
    SaveProfile --> Apply["Apply Configuration<br/>ConfigDialog::onAccepted()"]
```

**Source Configuration Workflow**

Sources: [Settings/ProfileConfigTab.cpp:774-802](), [Settings/ProfileConfigTab.cpp:927-990](), [Settings/ProfileConfigTab.cpp:993-1023]()

## Configuration Dialog Components

The main configuration interface consists of several key components that work together to manage signal source settings:

| Component | Class | Purpose | Key Settings |
|-----------|-------|---------|--------------|
| **Profile Management** | `ProfileConfigTab` | Load/save source configurations | Profile selection, save/load operations |
| **Source Selection** | `SourceConfigWidget` | Device-specific configuration | Hardware parameters, file paths |
| **Signal Parameters** | `ProfileConfigTab` | Basic signal settings | Frequency, sample rate, decimation |
| **Processing Options** | `ProfileConfigTab` | Signal conditioning | DC removal, IQ balance, PPM correction |
| **Analyzer Type** | `ProfileConfigTab` | Local vs remote analysis | Local SDR or remote connection |

Sources: [ui/ProfileConfigTab.ui:413-470](), [Settings/ProfileConfigTab.cpp:92-123](), [include/ProfileConfigTab.h:98-116]()

## Source Types and Configuration

SigDigger supports multiple signal source types, each with specific configuration requirements:

```mermaid
graph LR
    subgraph "Local Sources"
        SDR["SoapySDR Devices<br/>RTL-SDR, HackRF, etc."]
        File["File Sources<br/>Raw I/Q, WAV, SigMF"]
    end
    
    subgraph "Remote Sources"
        Network["Network Analyzers<br/>TCP/IP Connection"]
        Multicast["Multicast Streams<br/>UDP Multicast"]
    end
    
    subgraph "Configuration Widgets"
        SDRWidget["SoapySDRSourcePageFactory"]
        FileWidget["FileSourcePageFactory"] 
        RemoteWidget["Remote Connection UI"]
    end
    
    SDR --> SDRWidget
    File --> FileWidget
    Network --> RemoteWidget
    Multicast --> RemoteWidget
    
    SDRWidget --> SourceConfig["Suscan::Source::Config"]
    FileWidget --> SourceConfig
    RemoteWidget --> SourceConfig
```

**Source Type Configuration System**

Sources: [Settings/ProfileConfigTab.cpp:97-123](), [Settings/ProfileConfigTab.cpp:704-732](), [ui/ProfileConfigTab.ui:520-582]()

### Local SDR Configuration

For SDR hardware sources, the configuration includes:

- **Device Selection**: Choose from detected SoapySDR-compatible devices
- **Frequency Settings**: Center frequency and LNB frequency offset
- **Sample Rate**: Device sample rate and optional decimation
- **Gain Control**: RF and IF gain settings per device capabilities  
- **Antenna Selection**: Available antenna ports
- **PPM Correction**: Frequency correction for crystal drift

Sources: [Settings/ProfileConfigTab.cpp:939-977](), [Suscan/Source.cpp:440-512]()

### File Source Configuration  

For signal file playback:

- **File Path**: Location of signal recording file
- **Format Detection**: Automatic format detection or manual override
- **Start Time**: Playback start time for long recordings
- **Loop Mode**: Continuous playback option
- **Sample Rate Override**: Manual sample rate specification

Sources: [Suscan/Source.cpp:428-437](), [Settings/ProfileConfigTab.cpp:357-375]()

### Remote Analyzer Configuration

For network-based signal sources:

- **Connection Method**: Manual host/port or discovered LAN profiles
- **Authentication**: Username and password credentials
- **Host/Port**: Target analyzer IP address and port (default 28001)
- **Multicast Support**: Optional multicast interface specification

Sources: [Settings/ProfileConfigTab.cpp:642-657](), [Settings/ProfileConfigTab.cpp:1065-1119](), [ui/ProfileConfigTab.ui:585-791]()

## Profile Management

SigDigger uses a profile system to save and restore complete source configurations. Profiles are managed through the `Suscan::Singleton` class and stored persistently.

```mermaid
sequenceDiagram
    participant User
    participant ProfileTab as "ProfileConfigTab"
    participant Singleton as "Suscan::Singleton"
    participant Config as "Source::Config"
    
    User->>ProfileTab: Select "Load Profile"
    ProfileTab->>Singleton: getFirstProfile() / getLastProfile()
    Singleton-->>ProfileTab: Available profiles
    ProfileTab->>User: Display profile list
    
    User->>ProfileTab: Choose profile
    ProfileTab->>ProfileTab: loadProfile(config)
    ProfileTab->>Config: Copy profile settings
    Config-->>ProfileTab: Configuration applied
    
    User->>ProfileTab: Modify settings
    ProfileTab->>Config: Update parameters
    
    User->>ProfileTab: "Save As..."
    ProfileTab->>Singleton: saveProfile(config)
    Singleton-->>ProfileTab: Profile saved
```

**Profile Management Sequence**

Sources: [Settings/ProfileConfigTab.cpp:56-66](), [Settings/ProfileConfigTab.cpp:993-1023](), [Settings/ProfileConfigTab.cpp:735-765]()

## Basic Usage Workflow

To configure SigDigger for basic spectrum analysis:

1. **Open Configuration Dialog**: Access via Settings menu or initial setup
2. **Select Signal Source**: Choose between SDR hardware, file, or remote analyzer
3. **Configure Source Parameters**: Set device-specific options in the Source parameters group
4. **Set Analysis Parameters**: Configure frequency, sample rate, and signal processing options
5. **Save Profile**: Store the configuration for future use
6. **Apply Settings**: Close dialog to start signal analysis

The configuration is immediately applied to the running analyzer, with some changes requiring a restart of the signal acquisition process.

Sources: [include/ConfigDialog.h:69-104](), [Settings/ProfileConfigTab.cpp:47-53](), [Settings/ProfileConfigTab.cpp:383-407]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [App/Loader.cpp](App/Loader.cpp)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This document provides a comprehensive overview of SigDigger's software architecture, covering the core design patterns, component relationships, and system organization. It focuses on how the major subsystems interact and the key architectural decisions that enable SigDigger's extensible signal analysis capabilities.

For information about building and installation procedures, see [Building and Installation](#2.1). For details about specific UI components and their usage, see [Core Components](#4).

## Overall System Architecture

SigDigger follows a layered architecture with clear separation between the application layer, UI mediation layer, and the underlying Suscan signal processing library. The system uses several key design patterns including the Mediator pattern for UI coordination, Factory pattern for extensible components, and Singleton pattern for global state management.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        Application["Application"]
        AppUI["AppUI"]
        AppConfig["AppConfig"]
    end
    
    subgraph "UI Mediation Layer"
        UIMediator["UIMediator"]
        RequestTracker["AnalyzerRequestTracker"]
        RemoteControl["RemoteControlServer"]
    end
    
    subgraph "UI Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"] 
        PanoramicDialog["PanoramicDialog"]
        TabWidgets["TabWidget instances"]
        ToolWidgets["ToolWidget instances"]
        InspectionWidgets["InspectionWidget instances"]
    end
    
    subgraph "Plugin System"
        Singleton["Suscan::Singleton"]
        Factories["Factory Classes"]
        PluginCallbacks["Plugin Callbacks"]
    end
    
    subgraph "Core Libraries"
        SuscanAnalyzer["Suscan::Analyzer"]
        SuscanSource["Suscan::Source"]
        SigUtils["SigUtils Library"]
        Qt["Qt Framework"]
    end
    
    Application --> AppUI
    Application --> UIMediator
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> TabWidgets
    UIMediator --> RequestTracker
    UIMediator --> RemoteControl
    
    Singleton --> Factories
    Factories --> TabWidgets
    Factories --> ToolWidgets
    Factories --> InspectionWidgets
    
    UIMediator --> SuscanAnalyzer
    SuscanAnalyzer --> SuscanSource
    SuscanAnalyzer --> SigUtils
    
    Application --> Singleton
    UIMediator --> AppConfig
```

Sources: [App/Application.cpp:63-69](), [UIMediator/UIMediator.cpp:735-797](), [Suscan/Library.cpp:95-122]()

## Application Structure and Lifecycle

The `Application` class serves as the main entry point and orchestrates the overall application lifecycle. It manages the creation and coordination of the core subsystems, handles signal capture operations, and provides the primary event loop integration.

**Application Lifecycle Flow**

```mermaid
flowchart TD
    Start["Application Constructor"] --> InitSingleton["Initialize Suscan::Singleton"]
    InitSingleton --> CreateMediator["Create UIMediator"]
    CreateMediator --> SetupDeviceObserver["Setup DeviceObservable Thread"]
    
    SetupDeviceObserver --> RunMethod["Application::run()"]
    RunMethod --> LoadConfig["Load Serialized Config"]
    LoadConfig --> PostLoadInit["AppUI::postLoadInit()"]
    PostLoadInit --> ConnectSignals["Connect UI Signals"]
    ConnectSignals --> StartTimers["Start UI Timer & Config Timer"]
    StartTimers --> ShowWindow["Show Main Window"]
    
    ShowWindow --> EventLoop["Qt Event Loop"]
    
    EventLoop --> CaptureStart["Capture Start Request"]
    CaptureStart --> CreateAnalyzer["Create Suscan::Analyzer"]
    CreateAnalyzer --> ConnectAnalyzer["Connect Analyzer Signals"]
    ConnectAnalyzer --> SetRunningState["Set RUNNING State"]
    
    EventLoop --> CaptureStop["Capture Stop Request"]
    CaptureStop --> HaltAnalyzer["Halt Analyzer"]
    HaltAnalyzer --> SetHaltedState["Set HALTED State"]
    
    EventLoop --> AppExit["Application Exit"]
    AppExit --> SaveConfig["Save Configuration"]
    SaveConfig --> Cleanup["Cleanup Resources"]
```

The `Application` class maintains several key state variables and manages transitions between different operational modes:

- **HALTED**: No signal processing active
- **RUNNING**: Active signal analysis with `Suscan::Analyzer`
- **HALTING**: Graceful shutdown in progress
- **RESTARTING**: Preparing to restart with new configuration

Sources: [App/Application.cpp:63-123](), [include/Application.h:52-101]()

## UI Mediation System

The `UIMediator` class implements the Mediator pattern to centralize communication between UI components and manage application state. This design decouples individual UI widgets from each other and provides a single point of control for complex interactions.

**UIMediator Component Coordination**

```mermaid
graph TB
    subgraph "UIMediator Core"
        UIMediator["UIMediator"]
        ComponentRegistry["m_components QList"]
        TabRegistry["m_tabWidgets QList"]
        InspectorRegistry["m_inspectors QList"]
        State["m_state (HALTED/RUNNING/etc)"]
    end
    
    subgraph "UI Component Management"
        RegisterComponent["registerUIComponent()"]
        ConfigureComponent["configureUIComponent()"]
        UnregisterComponent["unregisterUIComponent()"]
        AddTabWidget["addTabWidget()"]
        FloatTabWidget["floatTabWidget()"]
    end
    
    subgraph "State Propagation"
        SetState["setState()"]
        RefreshUI["refreshUI()"]
        PropagateState["Propagate to Components"]
        NotifySourceInfo["notifySourceInfo()"]
        NotifyTimeStamp["notifyTimeStamp()"]
    end
    
    subgraph "Message Routing"
        FeedPSD["feedPSD()"]
        FeedPanSpectrum["feedPanSpectrum()"]
        AnalyzerMessages["Analyzer Messages"]
        InspectorMessages["Inspector Messages"]
    end
    
    UIMediator --> ComponentRegistry
    UIMediator --> TabRegistry
    UIMediator --> InspectorRegistry
    UIMediator --> State
    
    RegisterComponent --> ComponentRegistry
    ConfigureComponent --> ComponentRegistry
    AddTabWidget --> TabRegistry
    
    SetState --> State
    SetState --> PropagateState
    RefreshUI --> PropagateState
    
    FeedPSD --> AnalyzerMessages
    FeedPanSpectrum --> AnalyzerMessages
```

The `UIMediator` manages component lifecycle through a registration system where each UI component calls `registerUIComponent()` during initialization and `unregisterUIComponent()` during cleanup. This allows centralized configuration management and state synchronization.

Sources: [UIMediator/UIMediator.cpp:159-191](), [UIMediator/UIMediator.cpp:824-867](), [include/UIMediator.h:129-149]()

## Plugin and Factory Architecture

SigDigger uses an extensible plugin architecture based on factory patterns to allow dynamic creation of UI components. The `Suscan::Singleton` class manages factory registration and provides a plugin callback system for delayed initialization.

**Factory Registration and Component Creation**

```mermaid
graph TD
    subgraph "Factory Registration"
        DefaultRegistration["Default/Registration.cpp"]
        PluginRegistration["Plugin Registration"]
        SingletonRegistry["Suscan::Singleton Factory Lists"]
    end
    
    subgraph "Factory Types"
        ToolWidgetFactory["ToolWidgetFactory"]
        TabWidgetFactory["TabWidgetFactory"]
        InspectionWidgetFactory["InspectionWidgetFactory"]
        SourceConfigWidgetFactory["SourceConfigWidgetFactory"]
        ToolBarWidgetFactory["ToolBarWidgetFactory"]
        UIListenerFactory["UIListenerFactory"]
    end
    
    subgraph "Component Creation"
        InitSidePanel["UIMediator::initSidePanel()"]
        InitToolBarWidgets["UIMediator::initToolBarWidgets()"]
        InitUIListeners["UIMediator::initUIListeners()"]
        OpenInspectorTab["UIMediator::openInspectorTab()"]
    end
    
    subgraph "Concrete Factories"
        AudioWidgetFactory["AudioWidgetFactory"]
        SourceWidgetFactory["SourceWidgetFactory"]
        GenericInspectorFactory["GenericInspectorFactory"]
        RMSInspectorFactory["RMSInspectorFactory"]
        FileSourcePageFactory["FileSourcePageFactory"]
    end
    
    DefaultRegistration --> SingletonRegistry
    PluginRegistration --> SingletonRegistry
    
    SingletonRegistry --> ToolWidgetFactory
    SingletonRegistry --> TabWidgetFactory
    SingletonRegistry --> InspectionWidgetFactory
    SingletonRegistry --> SourceConfigWidgetFactory
    
    AudioWidgetFactory --> ToolWidgetFactory
    SourceWidgetFactory --> ToolWidgetFactory
    GenericInspectorFactory --> InspectionWidgetFactory
    RMSInspectorFactory --> InspectionWidgetFactory
    FileSourcePageFactory --> SourceConfigWidgetFactory
    
    InitSidePanel --> ToolWidgetFactory
    InitToolBarWidgets --> ToolBarWidgetFactory
    InitUIListeners --> UIListenerFactory
    OpenInspectorTab --> InspectionWidgetFactory
```

The factory system enables runtime component creation without requiring compile-time knowledge of all available widgets. Each factory implements a `make()` method that returns a configured instance of its widget type.

Sources: [UIMediator/UIMediator.cpp:689-733](), [Suscan/Library.cpp:1097-1180](), [SigDigger.pro:107-142]()

## Signal Processing Pipeline

The signal processing pipeline centers around the `Suscan::Analyzer` class, which manages signal acquisition, processing, and message dispatch. Data flows from signal sources through various processing stages to UI components via the message system.

**Signal Processing Data Flow**

```mermaid
flowchart TD
    subgraph "Signal Sources"
        Hardware["SDR Hardware"]
        FileSource["Signal Files"]
        NetworkSource["Network Sources"]
        RemoteAnalyzer["Remote Analyzer"]
    end
    
    subgraph "Suscan Core"
        SourceConfig["Suscan::Source::Config"]
        SuscanSource["Suscan::Source"]
        SuscanAnalyzer["Suscan::Analyzer"]
        AnalyzerParams["AnalyzerParams"]
    end
    
    subgraph "Message Types"
        PSDMessage["PSDMessage"]
        SamplesMessage["SamplesMessage"]
        InspectorMessage["InspectorMessage"]
        StatusMessage["StatusMessage"]
        SourceInfoMessage["SourceInfoMessage"]
    end
    
    subgraph "UI Processing"
        FeedPSD["UIMediator::feedPSD()"]
        SpectrumAverager["Averager"]
        MainSpectrum["MainSpectrum Display"]
        TimeWindow["TimeWindow"]
        InspectionWidgets["InspectionWidget instances"]
    end
    
    subgraph "Configuration Flow"
        ProfileConfig["Profile Configuration"]
        HotApply["Application::hotApplyProfile()"]
        SetFrequency["Analyzer::setFrequency()"]
        SetBandwidth["Analyzer::setBandwidth()"]
    end
    
    Hardware --> SourceConfig
    FileSource --> SourceConfig
    NetworkSource --> SourceConfig
    RemoteAnalyzer --> SourceConfig
    
    SourceConfig --> SuscanSource
    SuscanSource --> SuscanAnalyzer
    AnalyzerParams --> SuscanAnalyzer
    
    SuscanAnalyzer --> PSDMessage
    SuscanAnalyzer --> SamplesMessage
    SuscanAnalyzer --> InspectorMessage
    SuscanAnalyzer --> StatusMessage
    SuscanAnalyzer --> SourceInfoMessage
    
    PSDMessage --> FeedPSD
    FeedPSD --> SpectrumAverager
    SpectrumAverager --> MainSpectrum
    
    SamplesMessage --> TimeWindow
    InspectorMessage --> InspectionWidgets
    
    ProfileConfig --> HotApply
    HotApply --> SetFrequency
    HotApply --> SetBandwidth
```

The pipeline supports both real-time and replay modes, with different message flow patterns depending on the source type. The `AnalyzerRequestTracker` manages asynchronous requests to the analyzer and coordinates responses with UI components.

Sources: [App/Application.cpp:358-457](), [App/Application.cpp:687-711](), [UIMediator/UIMediator.cpp:512-529]()

## Configuration Management

SigDigger implements a hierarchical configuration system with persistent storage managed by the `Suscan::Singleton` and `AppConfig` classes. Configuration data flows between UI components, application state, and persistent storage through well-defined interfaces.

**Configuration Architecture**

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppConfig["AppConfig"]
        SourceConfig["Source::Config"]
        AnalyzerParams["AnalyzerParams"]
        ColorConfig["ColorConfig"]
        GuiConfig["GuiConfig"]
        AudioConfig["AudioConfig"]
        RemoteControlConfig["RemoteControlConfig"]
    end
    
    subgraph "Persistence Layer"
        SuscanSingleton["Suscan::Singleton"]
        ConfigContext["ConfigContext"]
        ObjectSerialization["Suscan::Object"]
        FileStorage["Configuration Files"]
    end
    
    subgraph "UI Configuration"
        ConfigDialog["ConfigDialog"]
        ProfileConfigTab["ProfileConfigTab"]
        ColorConfigTab["ColorConfigTab"]
        AudioConfigTab["AudioConfigTab"]
        LocationConfigTab["LocationConfigTab"]
    end
    
    subgraph "Component Config"
        UIComponentConfig["UIComponent::getSerializedConfig()"]
        ComponentFactoryName["Component::factoryName()"]
        PersistentWidget["PersistentWidget"]
    end
    
    AppConfig --> SourceConfig
    AppConfig --> AnalyzerParams
    AppConfig --> ColorConfig
    AppConfig --> GuiConfig
    AppConfig --> AudioConfig
    
    SuscanSingleton --> ConfigContext
    ConfigContext --> ObjectSerialization
    ObjectSerialization --> FileStorage
    
    ConfigDialog --> ProfileConfigTab
    ConfigDialog --> ColorConfigTab
    ConfigDialog --> AudioConfigTab
    ConfigDialog --> LocationConfigTab
    
    ProfileConfigTab --> SourceConfig
    ColorConfigTab --> ColorConfig
    AudioConfigTab --> AudioConfig
    
    UIComponentConfig --> ComponentFactoryName
    ComponentFactoryName --> SuscanSingleton
    PersistentWidget --> ObjectSerialization
```

The configuration system supports both application-wide settings and per-component configuration. Components that inherit from `PersistentWidget` automatically participate in the configuration persistence system through their `serialize()` and `deserialize()` methods.

Sources: [UIMediator/UIMediator.cpp:159-169](), [UIMediator/UIMediator.cpp:1111-1129](), [UIMediator/UIMediator.cpp:1161-1246](), [Suscan/Library.cpp:680-687]()

---

# Page: Application Structure and Lifecycle

# Application Structure and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [App/Loader.cpp](App/Loader.cpp)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This document describes the core architecture of SigDigger's application structure, focusing on the main application classes, initialization process, and lifecycle management. It covers how the `Application` class, `UIMediator`, and `Suscan::Singleton` work together to manage the application's startup, runtime state, and shutdown phases.

For information about the plugin system and factory patterns, see [Plugin and Factory System](#3.4). For details about the UI component coordination patterns, see [UI System and Mediation](#3.2).

## Application Initialization Flow

The SigDigger application follows a structured initialization sequence that prepares the signal processing engine, UI components, and plugin system before presenting the main interface to the user.

### Startup Sequence

```mermaid
sequenceDiagram
    participant main as "main()"
    participant Loader as "Loader"
    participant InitThread as "InitThread"
    participant Singleton as "Suscan::Singleton"
    participant App as "Application"
    participant UIMediator as "UIMediator"

    main->>Loader: create()
    Loader->>InitThread: create()
    Loader->>InitThread: start()
    
    InitThread->>Singleton: get_instance()
    InitThread->>Singleton: init_sources()
    InitThread->>Singleton: detect_devices()
    InitThread->>Singleton: init_spectrum_sources()
    InitThread->>Singleton: init_estimators()
    InitThread->>Singleton: init_inspectors()
    InitThread->>Singleton: init_palettes()
    InitThread->>Singleton: init_fats()
    InitThread->>Singleton: init_bookmarks()
    InitThread->>Singleton: init_locations()
    InitThread->>Singleton: init_plugins()
    InitThread->>Singleton: trigger_delayed()
    
    InitThread->>Loader: done()
    Loader->>App: run(config)
    App->>UIMediator: create()
    App->>UIMediator: loadSerializedConfig()
    App->>UIMediator: setState(HALTED)
    App->>App: show()
```

The initialization process is handled by the `Loader` class which creates an `InitThread` to perform heavy initialization tasks without blocking the UI. The `Suscan::Singleton` coordinates the loading of all subsystems including signal sources, estimators, and the plugin architecture.

**Sources:** [App/Loader.cpp:38-92](), [App/Application.cpp:101-123](), [Suscan/Library.cpp:95-122]()

### Core Application Classes

The application architecture centers around three primary classes that manage different aspects of the system:

```mermaid
classDiagram
    class Application {
        -unique_ptr~Analyzer~ m_analyzer
        -UIMediator* m_mediator
        -AppUI m_ui
        -QTimer m_uiTimer
        -Scanner* m_scanner
        +run(config)
        +startCapture()
        +stopCapture()
        +connectUI()
        +connectAnalyzer()
    }
    
    class UIMediator {
        -State m_state
        -AppConfig* m_appConfig
        -QMainWindow* m_owner
        -AppUI* m_ui
        -Analyzer* m_analyzer
        -QList~UIComponent*~ m_components
        -QList~TabWidget*~ m_tabWidgets
        +setState(state, analyzer)
        +refreshUI()
        +addTabWidget(widget)
        +registerUIComponent(comp)
        +feedPSD(msg)
    }
    
    class Singleton {
        -ConfigMap profiles
        -QList~ToolWidgetFactory*~ toolWidgetFactories
        -QList~TabWidgetFactory*~ tabWidgetFactories
        -QList~InspectionWidgetFactory*~ inspectionWidgetFactories
        -MultitaskController* backgroundTaskController
        +init_sources()
        +init_plugins()
        +registerToolWidgetFactory(factory)
        +getProfile(name)
    }

    Application ||--o UIMediator : owns
    Application --> Singleton : uses
    UIMediator --> Singleton : uses
    UIMediator ||--o AppConfig : owns
```

The `Application` class serves as the main window and coordinates high-level operations like capture start/stop and analyzer management. The `UIMediator` handles all UI state management and component coordination. The `Suscan::Singleton` provides global access to configuration, plugins, and system resources.

**Sources:** [include/Application.h:52-155](), [include/UIMediator.h:51-336](), [include/Suscan/Library.h:254-446]()

## Application State Management

SigDigger uses a well-defined state machine to manage the application lifecycle and ensure proper coordination between UI components and the signal processing engine.

### State Enumeration and Transitions

```mermaid
stateDiagram-v2
    [*] --> INVALID
    INVALID --> HALTED : initialization complete
    HALTED --> RUNNING : startCapture()
    RUNNING --> HALTING : stopCapture()
    HALTING --> HALTED : analyzer halted
    RUNNING --> RESTARTING : profile change
    RESTARTING --> HALTED : restart complete
    HALTED --> [*] : application quit
```

The application state is managed by the `UIMediator::State` enumeration with the following states:

| State | Description | UI Actions Available |
|-------|-------------|---------------------|
| `INVALID` | Initial state, not ready | None |
| `HALTED` | Ready but not capturing | Start capture, configure |
| `HALTING` | Stopping capture | None (transitional) |
| `RUNNING` | Actively capturing/analyzing | Stop capture, adjust settings |
| `RESTARTING` | Restarting with new config | None (transitional) |

**Sources:** [include/UIMediator.h:55-61](), [UIMediator/UIMediator.cpp:824-867]()

### State Change Coordination

The `UIMediator::setState()` method coordinates state changes across all UI components:

```mermaid
flowchart TD
    setState["UIMediator::setState(state, analyzer)"] --> sanityCheck["Sanity check state transition"]
    sanityCheck --> updateState["m_state = state<br/>m_analyzer = analyzer"]
    updateState --> connectAnalyzer{"analyzer != nullptr?"}
    connectAnalyzer -->|Yes| connect["connectAnalyzer()"]
    connectAnalyzer -->|No| propagate["Propagate to components"]
    connect --> propagate
    propagate --> tracker["m_requestTracker->setAnalyzer()"]
    tracker --> components["for each component:<br/>p->setState(state, analyzer)"]
    components --> refreshUI["refreshUI()"]
```

When the state changes, the mediator ensures all registered UI components receive the new state and analyzer reference, maintaining consistency across the entire interface.

**Sources:** [UIMediator/UIMediator.cpp:824-867]()

## UI Component Lifecycle

The application manages a collection of UI components through a registration and lifecycle management system coordinated by the `UIMediator`.

### Component Registration and Management

```mermaid
flowchart LR
    subgraph "Factory System"
        TF["ToolWidgetFactory"] --> TW["ToolWidget"]
        TWF["TabWidgetFactory"] --> TaW["TabWidget"]
        IWF["InspectionWidgetFactory"] --> IW["InspectionWidget"]
        ULF["UIListenerFactory"] --> UL["UIListener"]
    end
    
    subgraph "UIMediator Management"
        TW --> register["registerUIComponent()"]
        TaW --> addTab["addTabWidget()"]
        IW --> register
        UL --> addListener["addUIListener()"]
        
        register --> components["m_components list"]
        addTab --> tabWidgets["m_tabWidgets list"]
        addListener --> listeners["UI listeners"]
    end
    
    subgraph "Configuration"
        components --> configure["configureUIComponent()"]
        configure --> loadConfig["loadSerializedConfig()"]
        configure --> applyConfig["applyConfig()"]
    end
```

UI components are created by factories registered with the `Suscan::Singleton`, then registered with the `UIMediator` for state management and configuration persistence. The mediator maintains separate collections for different component types.

**Sources:** [UIMediator/UIMediator.cpp:172-190](), [UIMediator/UIMediator.cpp:194-234](), [UIMediator/UIMediator.cpp:688-703]()

### Component State Synchronization

Each UI component receives state updates through a standardized interface:

```mermaid
sequenceDiagram
    participant UIMediator as "UIMediator"
    participant Component as "UIComponent"
    participant Config as "AppConfig"
    participant Analyzer as "Suscan::Analyzer"

    UIMediator->>Component: setState(state, analyzer)
    UIMediator->>Component: setProfile(profile)
    UIMediator->>Component: setColorConfig(colors)
    UIMediator->>Component: setTimeStamp(timestamp)
    
    Note over UIMediator,Component: Configuration persistence
    UIMediator->>Component: getSerializedConfig()
    Component->>Config: return serialized state
    Config->>UIMediator: store in AppConfig
    
    Note over UIMediator,Component: Configuration loading
    UIMediator->>Config: getComponentConfig(factoryName)
    Config->>UIMediator: return stored config
    UIMediator->>Component: loadSerializedConfig(config)
```

This ensures all components stay synchronized with the application state, user preferences, and current analysis session.

**Sources:** [UIMediator/UIMediator.cpp:159-169](), [UIMediator/UIMediator.cpp:1125-1129]()

## Signal Processing Integration

The application integrates with the Suscan signal processing library through the `Suscan::Analyzer` class, which runs in a separate thread and communicates via Qt signals.

### Analyzer Lifecycle Management

```mermaid
flowchart TD
    start["Application::startCapture()"] --> checkState{"mediator state == HALTED?"}
    checkState -->|No| return["Return early"]
    checkState -->|Yes| createAnalyzer["Create Suscan::Analyzer"]
    createAnalyzer --> connectSignals["connectAnalyzer()"]
    connectSignals --> setState["mediator->setState(RUNNING, analyzer)"]
    setState --> analyzerRuns["Analyzer runs in thread"]
    
    analyzerRuns --> psdMsg["PSD messages"]
    analyzerRuns --> statusMsg["Status messages"] 
    analyzerRuns --> sourceInfo["Source info messages"]
    analyzerRuns --> samplesMsg["Sample messages"]
    
    psdMsg --> feedPSD["mediator->feedPSD()"]
    statusMsg --> setStatus["mediator->setStatusMessage()"]
    sourceInfo --> notifyInfo["mediator->notifySourceInfo()"]
    
    stop["Application::stopCapture()"] --> halt["analyzer->halt()"]
    halt --> halted["onAnalyzerHalted()"]
    halted --> orderedHalt["orderedHalt()"]
    orderedHalt --> setHalted["mediator->setState(HALTED)"]
```

The analyzer runs independently and sends messages back to the application through Qt's signal/slot system. The `Application` class handles these messages and forwards relevant information to the `UIMediator` for distribution to UI components.

**Sources:** [App/Application.cpp:358-458](), [App/Application.cpp:469-494](), [App/Application.cpp:512-544]()

### Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Signal Sources"
        Hardware["SDR Hardware"]
        Files["Signal Files"] 
        Network["Network Sources"]
    end
    
    subgraph "Suscan Layer"
        Source["Suscan::Source::Config"] --> Analyzer["Suscan::Analyzer"]
        Analyzer --> PSD["PSD Messages"]
        Analyzer --> Samples["Sample Messages"]
        Analyzer --> Status["Status Messages"]
    end
    
    subgraph "Application Layer"
        PSD --> Application["Application::onPSDMessage()"]
        Samples --> App2["Application slot"]
        Status --> App3["Application::onStatusMessage()"]
        
        Application --> UIMediator["UIMediator::feedPSD()"]
        App3 --> setStatus["UIMediator::setStatusMessage()"]
    end
    
    subgraph "UI Layer"
        UIMediator --> Spectrum["MainSpectrum"]
        UIMediator --> Waterfall["Waterfall Display"]
        UIMediator --> Components["UI Components"]
    end
    
    Hardware --> Source
    Files --> Source
    Network --> Source
```

Data flows from signal sources through the Suscan analyzer, which processes signals and emits various message types. The `Application` receives these messages and routes them through the `UIMediator` to appropriate UI components.

**Sources:** [App/Application.cpp:512-524](), [UIMediator/UIMediator.cpp:1825-1885]()

## Configuration and Persistence

The application uses a hierarchical configuration system that persists UI state, user preferences, and signal source configurations across sessions.

### Configuration Hierarchy

```mermaid
classDiagram
    class AppConfig {
        -Source::Config profile
        -AnalyzerParams analyzerParams
        -ColorConfig colors
        -GuiConfig guiConfig
        -AudioConfig audioConfig
        -int x, y, width, height
        -QByteArray mainWindowState
        +getComponentConfig(name)
        +setComponentConfig(name, config)
    }
    
    class Singleton {
        -ConfigMap profiles
        -vector~Object~ uiConfig
        -QMap~qint64,Bookmark~ bookmarks
        -QMap~QString,Location~ locations
        +putUIConfig(index, config)
        +sync()
        +saveProfile(profile)
    }
    
    class ConfigContext {
        -string name
        +listObject()
        +saveAll()
    }
    
    AppConfig ||--o UIComponent : stores config for
    Singleton ||--o AppConfig : manages
    ConfigContext ||--o Singleton : persists
```

Configuration is managed at multiple levels: the `AppConfig` handles UI-specific settings, the `Suscan::Singleton` manages global state and profiles, and `ConfigContext` provides persistence to disk.

**Sources:** [include/AppConfig.h](), [UIMediator/UIMediator.cpp:1105-1129](), [Suscan/Library.cpp:624-687]()

## Shutdown and Cleanup

The application ensures proper cleanup of resources during shutdown, coordinating between the UI layer, signal processing engine, and plugin system.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant User as "User/System"
    participant App as "Application"
    participant UIMediator as "UIMediator" 
    participant Analyzer as "Suscan::Analyzer"
    participant Singleton as "Suscan::Singleton"
    participant Loader as "Loader"

    User->>App: closeEvent() / quit()
    App->>App: stopCapture()
    App->>Analyzer: halt()
    Analyzer->>App: halted signal
    App->>UIMediator: setState(HALTED)
    
    App->>Loader: saveConfig()
    Loader->>App: getConfig()
    Loader->>UIMediator: refreshConfig() 
    Loader->>Singleton: sync()
    Loader->>ConfigContext: saveAll()
    
    Note over App: Destructor cleanup
    App->>UIMediator: delete
    UIMediator->>UIMediator: unregisterUIComponent() for each
    App->>Analyzer: reset unique_ptr
```

The shutdown process ensures capture is stopped cleanly, configuration is saved, and all UI components are properly unregistered before destruction.

**Sources:** [App/Application.cpp:582-586](), [App/Loader.cpp:238-265](), [UIMediator/UIMediator.cpp:1331-1336]()

---

# Page: UI System and Mediation

# UI System and Mediation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/AppConfig.cpp](App/AppConfig.cpp)
- [App/AppUI.cpp](App/AppUI.cpp)
- [App/Application.cpp](App/Application.cpp)
- [UIMediator/SpectrumMediator.cpp](UIMediator/SpectrumMediator.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/AppConfig.h](include/AppConfig.h)
- [include/AppUI.h](include/AppUI.h)
- [include/Application.h](include/Application.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This document covers SigDigger's UI mediation architecture, specifically the `UIMediator` class that implements the mediator pattern to coordinate communication between UI components, manage application state, and handle signal routing throughout the application.

For information about the plugin architecture and factory system that creates UI components, see [Plugin and Factory System](#3.4). For details about individual UI components themselves, see [Core Components](#4).

## Overview

The UI mediation system in SigDigger centers around the `UIMediator` class, which acts as a central coordinator for all UI components and manages the flow of data and state changes throughout the application. This system implements the mediator pattern to decouple UI components from direct communication with each other and with the underlying signal processing system.

**Core Mediator Architecture**

```mermaid
graph TB
    App["Application"] --> UIMediator["UIMediator"]
    
    subgraph "UI Components"
        MainSpectrum["MainSpectrum"]
        TabWidgets["TabWidget instances"]
        ToolWidgets["ToolWidget instances"]
        UIListeners["UIListener instances"]
        Dialogs["Various Dialogs"]
    end
    
    subgraph "Core Systems"
        AppConfig["AppConfig"]
        Analyzer["Suscan::Analyzer"]
        Singleton["Suscan::Singleton"]
    end
    
    subgraph "State Management"
        State["UIMediator::State"]
        Components["m_components list"]
        Tracker["AnalyzerRequestTracker"]
    end
    
    UIMediator --> MainSpectrum
    UIMediator --> TabWidgets
    UIMediator --> ToolWidgets
    UIMediator --> UIListeners
    UIMediator --> Dialogs
    
    UIMediator --> AppConfig
    UIMediator --> State
    UIMediator --> Components
    UIMediator --> Tracker
    
    Analyzer --> UIMediator
    Singleton --> UIMediator
```

Sources: [UIMediator/UIMediator.cpp:735-797](), [include/UIMediator.h:51-250](), [App/Application.cpp:63-75]()

## Mediator Pattern Implementation

The `UIMediator` class implements a centralized mediation pattern where all UI components communicate through the mediator rather than directly with each other. This design provides loose coupling and centralized control over UI state and data flow.

**UIMediator Class Structure**

```mermaid
classDiagram
    class UIMediator {
        -QMainWindow* m_owner
        -AppUI* m_ui
        -AppConfig* m_appConfig
        -State m_state
        -Suscan::Analyzer* m_analyzer
        -QList~UIComponent*~ m_components
        -QList~TabWidget*~ m_tabWidgets
        -AnalyzerRequestTracker* m_requestTracker
        
        +setState(State, Analyzer*)
        +registerUIComponent(UIComponent*)
        +unregisterUIComponent(UIComponent*)
        +addTabWidget(TabWidget*)
        +addUIListener(UIListener*)
        +feedPSD(PSDMessage)
        +notifySourceInfo(AnalyzerSourceInfo)
        +refreshUI()
    }
    
    class UIComponent {
        <<interface>>
        +setState(State, Analyzer*)
        +setProfile(Config)
        +setTimeStamp(timeval)
        +setColorConfig(ColorConfig)
    }
    
    class TabWidget {
        +getCurrentLabel()
        +addActionsToParent(QWidget*)
        +floatStart()
        +floatEnd()
    }
    
    class UIListener {
        +setQth(Location)
        +setParent(UIMediator*)
    }
    
    UIMediator --> UIComponent
    UIMediator --> TabWidget
    UIMediator --> UIListener
    TabWidget --|> UIComponent
    UIListener --|> UIComponent
```

Sources: [include/UIMediator.h:129-141](), [UIMediator/UIMediator.cpp:172-190](), [UIMediator/UIMediator.cpp:193-234]()

## Component Registration and Lifecycle

The mediator manages the lifecycle of UI components through a registration system that allows components to be dynamically added and removed while maintaining proper state synchronization.

### Component Registration Process

The `UIMediator` maintains lists of different component types and handles their registration, configuration, and cleanup:

```mermaid
sequenceDiagram
    participant Factory as "ComponentFactory"
    participant Mediator as "UIMediator"
    participant Component as "UIComponent"
    participant Config as "AppConfig"
    
    Factory->>Mediator: create component
    Mediator->>+Component: instantiate
    Mediator->>Mediator: registerUIComponent()
    Mediator->>Config: getComponentConfig()
    Config-->>Mediator: serialized config
    Mediator->>Component: loadSerializedConfig()
    Mediator->>Component: setState(current_state)
    Mediator->>Component: setProfile(current_profile)
    Component-->>-Mediator: ready for use
    
    Note over Mediator,Component: Component lifecycle managed by mediator
    
    Mediator->>Component: unregisterUIComponent()
    Mediator->>Component: getSerializedConfig()
    Component-->>Mediator: config data
    Mediator->>Config: setComponentConfig()
```

Sources: [UIMediator/UIMediator.cpp:172-190](), [UIMediator/UIMediator.cpp:159-169](), [UIMediator/UIMediator.cpp:1111-1129]()

### TabWidget Management

TabWidgets receive special handling as they can be displayed as tabs in the main window or as floating windows:

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Registered : addTabWidget()
    Registered --> MainTab : insert into main tab widget
    Registered --> FloatingWindow : floatTabWidget()
    MainTab --> FloatingWindow : user detaches
    FloatingWindow --> MainTab : user reattaches
    MainTab --> Closed : closeTabWidget()
    FloatingWindow --> Closed : window closed
    Closed --> [*]
    
    state MainTab {
        [*] --> Visible
        Visible --> Hidden : tab switched
        Hidden --> Visible : tab selected
    }
    
    state FloatingWindow {
        [*] --> Windowed
        Windowed --> Minimized
        Minimized --> Windowed
    }
```

Sources: [UIMediator/UIMediator.cpp:193-234](), [UIMediator/UIMediator.cpp:294-335](), [UIMediator/UIMediator.cpp:337-376]()

## Signal and Message Routing

The mediator coordinates communication between components using Qt's signal/slot mechanism and handles routing of different message types from the signal processing backend.

### Signal Flow Architecture

```mermaid
graph TD
    subgraph "Signal Sources"
        Analyzer["Suscan::Analyzer"]
        Spectrum["MainSpectrum"]
        TimeSlider["QTimeSlider"]
        Dialogs["UI Dialogs"]
    end
    
    subgraph "UIMediator Signal Processing"
        PSDHandler["feedPSD()"]
        FreqHandler["onFrequencyChanged()"]
        StateHandler["setState()"]
        ConfigHandler["Configuration Slots"]
    end
    
    subgraph "Component Targets"
        Components["All UIComponents"]
        TabWidgets["TabWidget List"]
        SpectrumDisplay["MainSpectrum Display"]
        Properties["GlobalProperty System"]
    end
    
    Analyzer -->|"PSD Messages"| PSDHandler
    Analyzer -->|"Source Info"| StateHandler
    Spectrum -->|"Frequency Changes"| FreqHandler
    TimeSlider -->|"Time Changes"| StateHandler
    Dialogs -->|"Configuration"| ConfigHandler
    
    PSDHandler --> SpectrumDisplay
    PSDHandler --> Components
    FreqHandler --> Components
    FreqHandler --> Properties
    StateHandler --> Components
    StateHandler --> TabWidgets
    ConfigHandler --> Components
```

Sources: [UIMediator/SpectrumMediator.cpp:31-135](), [UIMediator/UIMediator.cpp:536-685](), [include/UIMediator.h:274-335]()

### Message Type Handling

The mediator handles several distinct message types with specific routing logic:

| Message Type | Source | Handler Method | Targets |
|--------------|--------|----------------|---------|
| PSD Messages | `Suscan::Analyzer` | `feedPSD()` | `MainSpectrum`, `Averager` |
| Source Info | `Suscan::Analyzer` | `notifySourceInfo()` | All components via state update |
| Frequency Changes | `MainSpectrum` | `onFrequencyChanged()` | `AppConfig`, `GlobalProperty` |
| Time Changes | `QTimeSlider` | `onTimeStampChanged()` | All components |
| State Changes | Internal | `setState()` | All registered components |

Sources: [UIMediator/SpectrumMediator.cpp:31-135](), [UIMediator/UIMediator.cpp:824-867](), [UIMediator/UIMediator.cpp:875-928]()

## State Management System

The `UIMediator` implements a centralized state management system that tracks the application's operational state and propagates state changes to all registered components.

### State Enumeration and Transitions

```mermaid
stateDiagram-v2
    [*] --> INVALID
    INVALID --> HALTED : initialization complete
    HALTED --> RUNNING : startCapture()
    RUNNING --> HALTING : stopCapture()
    RUNNING --> RESTARTING : profile change
    HALTING --> HALTED : analyzer halted
    RESTARTING --> HALTED : analyzer halted
    RESTARTING --> RUNNING : restart complete
    
    state HALTED {
        [*] --> Ready
        Ready --> ProfileUpdated : profile change
        ProfileUpdated --> Ready
    }
    
    state RUNNING {
        [*] --> Active
        Active --> ReceivingData : source info received
        ReceivingData --> ProcessingPSD : PSD messages
        ProcessingPSD --> Active
    }
```

Sources: [include/UIMediator.h:55-61](), [UIMediator/UIMediator.cpp:824-867](), [App/Application.cpp:358-458]()

### State Propagation

When state changes occur, the mediator ensures all components are synchronized:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mediator as "UIMediator"
    participant Analyzer as "Suscan::Analyzer"
    participant Components as "UIComponent List"
    participant UI as "UI Elements"
    
    App->>Mediator: setState(RUNNING, analyzer)
    
    alt state change required
        Mediator->>Mediator: validate state transition
        Mediator->>Analyzer: connectAnalyzer() signals
        Mediator->>Components: setState() for each component
        loop for each component
            Components->>Components: update internal state
            Components->>Components: enable/disable features
        end
        Mediator->>UI: refreshUI()
        UI->>UI: update buttons, menus, status
    end
    
    Note over Mediator: State change complete, all components synchronized
```

Sources: [UIMediator/UIMediator.cpp:824-867](), [UIMediator/UIMediator.cpp:434-532](), [UIMediator/UIMediator.cpp:862-864]()

## Configuration Integration

The mediator integrates closely with the `AppConfig` system to manage both application-wide settings and component-specific configurations.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppConfig["AppConfig"]
        ProfileConfig["Source::Config"]
        AnalyzerParams["AnalyzerParams"]
        UIConfigs["Component Configs"]
        Colors["ColorConfig"]
        GuiConfig["GuiConfig"]
    end
    
    subgraph "UIMediator Configuration Management"
        ConfigLoader["loadSerializedConfig()"]
        ConfigSaver["saveUIConfig()"]
        ComponentConfig["configureUIComponent()"]
        ProfileManager["setProfile()"]
    end
    
    subgraph "Component Configuration"
        ComponentSave["getSerializedConfig()"]
        ComponentLoad["loadSerializedConfig()"]
        ComponentApply["applyConfig()"]
    end
    
    AppConfig --> ConfigLoader
    ConfigLoader --> ComponentConfig
    ComponentConfig --> ComponentLoad
    ComponentLoad --> ComponentApply
    
    ComponentSave --> ConfigSaver
    ConfigSaver --> AppConfig
    
    ProfileManager --> ProfileConfig
    ProfileConfig --> AppConfig
```

Sources: [UIMediator/UIMediator.cpp:1161-1246](), [UIMediator/UIMediator.cpp:159-169](), [UIMediator/UIMediator.cpp:1111-1129]()

### Component Configuration Serialization

Individual UI components maintain their own configuration state, which the mediator serializes and deserializes through the `AppConfig` system:

```mermaid
sequenceDiagram
    participant Mediator as "UIMediator"
    participant Component as "UIComponent"
    participant AppConfig as "AppConfig"
    participant Storage as "Suscan::Object"
    
    Note over Mediator,Storage: Configuration Save Process
    Mediator->>Component: getSerializedConfig()
    Component-->>Mediator: Suscan::Object config
    Mediator->>AppConfig: setComponentConfig(name, config)
    AppConfig->>Storage: store in cachedComponentConfig
    
    Note over Mediator,Storage: Configuration Load Process
    Mediator->>AppConfig: getComponentConfig(name)
    AppConfig->>Storage: retrieve from cachedComponentConfig
    Storage-->>AppConfig: Suscan::Object config
    AppConfig-->>Mediator: component config
    Mediator->>Component: loadSerializedConfig(config)
    Component->>Component: applyConfig()
```

Sources: [UIMediator/UIMediator.cpp:159-169](), [App/AppConfig.cpp:102-116](), [UIMediator/UIMediator.cpp:1125-1128]()

---

# Page: Signal Processing Pipeline

# Signal Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [Suscan/Analyzer.cpp](Suscan/Analyzer.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/Suscan/Analyzer.h](include/Suscan/Analyzer.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This document describes the signal processing pipeline in SigDigger, covering how signal data flows from input sources through the Suscan analyzer core to the user interface components. The pipeline handles real-time signal analysis, message routing, and data presentation.

For information about the UI system that receives pipeline output, see [UI System and Mediation](#3.2). For details about specific analysis components, see [Inspection System](#4.5).

## Pipeline Overview

The SigDigger signal processing pipeline transforms raw signal data from various sources into processed information suitable for visualization and analysis. The pipeline operates through a message-based architecture where the core `Suscan::Analyzer` produces various message types that are routed by the `UIMediator` to appropriate UI components.

```mermaid
flowchart TD
    Sources["Signal Sources<br/>(Hardware/Files/Network)"] --> Config["Suscan::Source::Config"]
    Config --> Analyzer["Suscan::Analyzer<br/>(Core Processing Engine)"]
    
    Analyzer --> PSDMsg["PSDMessage<br/>(Spectrum Data)"]
    Analyzer --> SampMsg["SamplesMessage<br/>(Time Domain Data)"]
    Analyzer --> InspMsg["InspectorMessage<br/>(Analysis Results)"]
    Analyzer --> SrcMsg["SourceInfoMessage<br/>(Source Metadata)"]
    Analyzer --> StatMsg["StatusMessage<br/>(System Status)"]
    
    PSDMsg --> UIMediator["UIMediator<br/>(Message Router)"]
    SampMsg --> UIMediator
    InspMsg --> UIMediator
    SrcMsg --> UIMediator
    StatMsg --> UIMediator
    
    UIMediator --> MainSpectrum["MainSpectrum<br/>(Frequency Display)"]
    UIMediator --> TimeWindow["TimeWindow<br/>(Time Display)"]
    UIMediator --> Inspectors["Inspector Widgets<br/>(Analysis Tools)"]
    UIMediator --> StatusBar["Status Display"]
```

**Signal Processing Pipeline Flow Diagram**

Sources: [App/Application.cpp:358-458](), [UIMediator/UIMediator.cpp:824-867](), [include/Suscan/Analyzer.h:256-360]()

## Analyzer Creation and Configuration

The signal processing pipeline begins with creating and configuring a `Suscan::Analyzer` instance. The `Application` class manages analyzer lifecycle, while the `UIMediator` provides configuration parameters.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Med as "UIMediator"
    participant Ana as "Suscan::Analyzer"
    participant Thr as "AsyncThread"
    
    App->>Med: getProfile()
    App->>Med: getAnalyzerParams()
    Med-->>App: Source::Config
    Med-->>App: AnalyzerParams
    
    App->>Ana: new Analyzer(params, config)
    Ana->>Thr: create AsyncThread
    Ana->>Thr: start()
    
    App->>Med: setState(RUNNING, analyzer)
    Med->>Ana: connectAnalyzer()
    
    loop Message Processing
        Thr->>Ana: read messages
        Ana->>App: emit signals
        App->>Med: route to UI
    end
```

**Analyzer Initialization Sequence**

The analyzer creation process involves several key steps:

1. **Configuration Retrieval**: The `Application` obtains source configuration and analyzer parameters from `UIMediator`
2. **Analyzer Construction**: A new `Suscan::Analyzer` is created with the configuration
3. **Thread Management**: The analyzer creates an `AsyncThread` for message processing
4. **Signal Connection**: Qt signals are connected to route messages to appropriate handlers

Sources: [App/Application.cpp:383-438](), [Suscan/Analyzer.cpp:601-623](), [UIMediator/UIMediator.cpp:824-867]()

## Message Types and Processing

The Suscan analyzer produces five primary message types, each serving a specific purpose in the signal processing pipeline:

| Message Type | Class | Purpose | Primary Consumer |
|--------------|-------|---------|------------------|
| PSD | `PSDMessage` | Power spectral density data | `MainSpectrum`, Averager |
| Samples | `SamplesMessage` | Time-domain signal samples | Inspector widgets |
| Inspector | `InspectorMessage` | Analysis results and measurements | Inspector widgets |
| SourceInfo | `SourceInfoMessage` | Source capabilities and limits | UI configuration |
| Status | `StatusMessage` | System status and errors | Status display |

```mermaid
flowchart LR
    Analyzer["Suscan::Analyzer<br/>AsyncThread"] --> MsgTypes["Message Types"]
    
    MsgTypes --> PSD["PSDMessage<br/>• Spectrum data<br/>• FFT results<br/>• Power levels"]
    MsgTypes --> Samples["SamplesMessage<br/>• I/Q samples<br/>• Time domain<br/>• Inspector data"]
    MsgTypes --> Inspector["InspectorMessage<br/>• Measurements<br/>• Analysis results<br/>• Channel data"]
    MsgTypes --> SrcInfo["SourceInfoMessage<br/>• Frequency limits<br/>• Sample rate<br/>• Capabilities"]
    MsgTypes --> Status["StatusMessage<br/>• Errors<br/>• Initialization<br/>• Status updates"]
    
    PSD --> PSDHandlers["onPSDMessage()<br/>feedPSD()"]
    Samples --> SampleHandlers["onSamplesMessage()<br/>Inspector routing"]
    Inspector --> InspHandlers["onInspectorMessage()<br/>Inspector widgets"]
    SrcInfo --> InfoHandlers["onSourceInfoMessage()<br/>notifySourceInfo()"]
    Status --> StatHandlers["onStatusMessage()<br/>setStatusMessage()"]
```

**Message Type Processing Flow**

Sources: [include/Suscan/Analyzer.h:285-294](), [Suscan/Analyzer.cpp:325-376](), [App/Application.cpp:512-544]()

## Message Routing and Distribution

The `UIMediator` serves as the central message router, receiving signals from the analyzer and distributing data to appropriate UI components. The routing process involves message transformation and targeted delivery.

```mermaid
flowchart TD
    AnalyzerSignals["Analyzer Signals"] --> AppSlots["Application Slots"]
    
    AppSlots --> PSDSlot["onPSDMessage()"]
    AppSlots --> SrcSlot["onSourceInfoMessage()"]
    AppSlots --> StatSlot["onStatusMessage()"]
    
    PSDSlot --> FeedPSD["mediator->feedPSD()"]
    SrcSlot --> NotifySrc["mediator->notifySourceInfo()"]
    StatSlot --> SetStatus["mediator->setStatusMessage()"]
    
    FeedPSD --> Averager["Averager<br/>m_averager"]
    FeedPSD --> Spectrum["MainSpectrum<br/>spectrum display"]
    
    NotifySrc --> FreqLimits["setFrequencyLimits()"]
    NotifySrc --> SampleRate["setSampleRate()"]
    NotifySrc --> Permissions["UI state updates"]
    
    SetStatus --> StatusBar["Status bar display"]
    
    Averager --> AvgPSD["Averaged PSD data"]
    AvgPSD --> Spectrum
```

**UIMediator Message Routing Architecture**

The routing process includes several data transformations:

- **PSD Averaging**: Raw PSD data is processed through an `Averager` before display
- **Frequency Limits**: Source info updates UI frequency ranges and capabilities  
- **Sample Rate Updates**: Changes in sample rate trigger UI reconfiguration
- **Status Propagation**: Status messages are displayed in the main window status bar

Sources: [App/Application.cpp:512-544](), [UIMediator/UIMediator.cpp:876-905](), [UIMediator/UIMediator.cpp:1007-1010]()

## Data Flow to UI Components

The processed signal data flows to various UI components based on data type and user interface state. Each component receives specific data formats optimized for its display and analysis functions.

```mermaid
graph TB
    subgraph "Data Sources"
        PSDData["PSD Data<br/>(Frequency Domain)"]
        SampleData["Sample Data<br/>(Time Domain)"]
        MetaData["Metadata<br/>(Source Info)"]
    end
    
    subgraph "Processing Layer"
        Averager["Averager<br/>m_averager"]
        UIState["UI State Manager<br/>UIMediator"]
    end
    
    subgraph "UI Components"
        MainSpec["MainSpectrum<br/>• Waterfall display<br/>• Frequency plot<br/>• Peak detection"]
        TimeWin["TimeWindow<br/>• I/Q constellation<br/>• Time series plot<br/>• Sample analysis"]
        InspWidgets["Inspector Widgets<br/>• RMS measurements<br/>• Audio output<br/>• Custom analysis"]
        StatusDisp["Status Display<br/>• Connection status<br/>• Error messages<br/>• System info"]
    end
    
    PSDData --> Averager
    Averager --> MainSpec
    
    SampleData --> InspWidgets
    SampleData --> TimeWin
    
    MetaData --> UIState
    UIState --> MainSpec
    UIState --> TimeWin
    UIState --> StatusDisp
    
    UIState --> ComponentConfig["Component Configuration<br/>• Frequency limits<br/>• Sample rates<br/>• Capabilities"]
    ComponentConfig --> MainSpec
    ComponentConfig --> TimeWin
```

**Data Distribution to UI Components**

Each UI component processes data differently:

- **MainSpectrum**: Receives averaged PSD data for waterfall and frequency domain visualization
- **TimeWindow**: Gets raw sample data for time domain analysis and constellation plots  
- **Inspector Widgets**: Process sample streams for specialized measurements and analysis
- **Status Components**: Display system status and error information

Sources: [UIMediator/UIMediator.cpp:134-150](), [UIMediator/UIMediator.cpp:876-905](), [UIMediator/UIMediator.cpp:922-928]()

## Asynchronous Processing Architecture

The signal processing pipeline operates asynchronously to maintain real-time performance. The `Analyzer::AsyncThread` continuously reads messages from the Suscan core and emits Qt signals for processing.

```mermaid
stateDiagram-v2
    [*] --> ThreadStart
    
    ThreadStart --> ReadMessage: "AsyncThread::run()"
    ReadMessage --> ProcessMessage: "owner->read(type)"
    
    ProcessMessage --> PSDMessage: "type == PSD"
    ProcessMessage --> InspectorMessage: "type == INSPECTOR" 
    ProcessMessage --> SamplesMessage: "type == SAMPLES"
    ProcessMessage --> SourceInfoMessage: "type == SOURCE_INFO"
    ProcessMessage --> StatusMessage: "type == INTERNAL"
    ProcessMessage --> HaltMessage: "type == HALT"
    ProcessMessage --> ErrorMessage: "type == READ_ERROR"
    
    PSDMessage --> EmitSignal: "emit message()"
    InspectorMessage --> EmitSignal
    SamplesMessage --> EmitSignal
    SourceInfoMessage --> EmitSignal
    StatusMessage --> EmitSignal
    
    EmitSignal --> ReadMessage: "Continue loop"
    
    HaltMessage --> ThreadExit: "running = false"
    ErrorMessage --> ThreadExit
    
    ThreadExit --> [*]
```

**Asynchronous Message Processing State Machine**

The asynchronous architecture ensures:

- **Non-blocking Operation**: UI remains responsive during heavy signal processing
- **Message Ordering**: Sequential processing maintains data integrity
- **Error Handling**: Graceful handling of source errors and halt conditions
- **Resource Management**: Proper cleanup of message data and thread resources

Sources: [Suscan/Analyzer.cpp:63-103](), [Suscan/Analyzer.cpp:325-376](), [include/Suscan/Analyzer.h:363-377]()

---

# Page: Plugin and Factory System

# Plugin and Factory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Loader.cpp](App/Loader.cpp)
- [Default/GenericInspector/GenericInspector.h](Default/GenericInspector/GenericInspector.h)
- [Default/Inspection/InspToolWidget.cpp](Default/Inspection/InspToolWidget.cpp)
- [Default/Inspection/InspToolWidget.h](Default/Inspection/InspToolWidget.h)
- [Default/Inspection/InspToolWidget.ui](Default/Inspection/InspToolWidget.ui)
- [Default/Registration.cpp](Default/Registration.cpp)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIComponent/InspectionWidgetFactory.cpp](UIComponent/InspectionWidgetFactory.cpp)
- [include/InspectionWidgetFactory.h](include/InspectionWidgetFactory.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)

</details>



This document describes SigDigger's extensible plugin architecture and factory pattern system that enables dynamic creation of UI components. The factory system allows plugins to register widget factories that can be discovered and instantiated at runtime without modifying core application code.

For information about the core UI system coordination, see [UI System and Mediation](#3.2). For details on extending SigDigger with new components, see [Extending SigDigger](#5.3).

## Overview

SigDigger uses a centralized factory registration system managed by the `Suscan::Singleton` class. Plugin modules register factory instances during initialization, which are then used by the `UIMediator` to dynamically create UI components as needed. This architecture supports five main factory types:

- **ToolWidgetFactory**: Creates dockable tool panels 
- **TabWidgetFactory**: Creates general-purpose tab widgets
- **InspectionWidgetFactory**: Creates specialized signal inspection tabs
- **SourceConfigWidgetFactory**: Creates source configuration pages
- **ToolBarWidgetFactory**: Creates toolbar widgets

## Factory Registration Architecture

```mermaid
graph TB
    subgraph "Plugin Initialization"
        PluginEntry["DefaultPluginEntry()"] --> CreateFactories["Factory Creation"]
        CreateFactories --> RegisterFactories["Factory Registration"]
    end
    
    subgraph "Suscan::Singleton Registry"
        RegisterFactories --> ToolWidgetReg["registerToolWidgetFactory()"]
        RegisterFactories --> TabWidgetReg["registerTabWidgetFactory()"]
        RegisterFactories --> InspectionReg["registerInspectionWidgetFactory()"]
        RegisterFactories --> SourceConfigReg["registerSourceConfigWidgetFactory()"]
        RegisterFactories --> ToolBarReg["registerToolBarWidgetFactory()"]
        
        ToolWidgetReg --> ToolFactories["toolWidgetFactories (QList)"]
        TabWidgetReg --> TabFactories["tabWidgetFactories (QList)"]
        InspectionReg --> InspFactories["inspectionWidgetFactories (QList)"]
        SourceConfigReg --> SourceFactories["sourceConfigWidgetFactories (QList)"]
        ToolBarReg --> ToolBarFactories["toolBarWidgetFactories (QList)"]
        
        TabFactories --> TabTable["tabWidgetFactoryTable (QHash)"]
        InspFactories --> InspTable["inspectionWidgetFactoryTable (QHash)"]
        SourceFactories --> SourceTable["sourceConfigWidgetFactoryTable (QHash)"]
    end
    
    subgraph "Widget Creation"
        UIMediator["UIMediator"] --> QueryFactories["Query Registered Factories"]
        QueryFactories --> CreateWidgets["Dynamic Widget Creation"]
    end
```

Sources: [Default/Registration.cpp:38-68](), [Suscan/Library.h:278-290](), [Suscan/Library.cpp:1097-1313]()

## Factory Types and Hierarchy

```mermaid
classDiagram
    class UIComponentFactory {
        +Plugin* plugin
        +name() QString
        +registerGlobally() bool
        +unregisterGlobally() bool
    }
    
    class ToolWidgetFactory {
        +make(UIMediator*) ToolWidget*
        +description() QString
    }
    
    class TabWidgetFactory {
        +make(UIMediator*) TabWidget*
        +description() QString
    }
    
    class InspectionWidgetFactory {
        +make(AnalyzerRequest, UIMediator*) InspectionWidget*
        +worksWith(QString) bool
        +description() QString
    }
    
    class SourceConfigWidgetFactory {
        +make(UIMediator*) SourceConfigWidget*
        +description() QString
    }
    
    class ToolBarWidgetFactory {
        +make(UIMediator*) ToolBarWidget*
        +description() QString
    }
    
    UIComponentFactory <|-- ToolWidgetFactory
    UIComponentFactory <|-- TabWidgetFactory
    TabWidgetFactory <|-- InspectionWidgetFactory
    UIComponentFactory <|-- SourceConfigWidgetFactory
    UIComponentFactory <|-- ToolBarWidgetFactory
    
    class AudioWidgetFactory
    class SourceWidgetFactory
    class InspToolWidgetFactory
    class FFTWidgetFactory
    
    ToolWidgetFactory <|-- AudioWidgetFactory
    ToolWidgetFactory <|-- SourceWidgetFactory
    ToolWidgetFactory <|-- InspToolWidgetFactory
    ToolWidgetFactory <|-- FFTWidgetFactory
    
    class GenericInspectorFactory
    class RMSInspectorFactory
    
    InspectionWidgetFactory <|-- GenericInspectorFactory
    InspectionWidgetFactory <|-- RMSInspectorFactory
```

Sources: [UIComponent/ToolWidgetFactory.cpp](), [UIComponent/TabWidgetFactory.cpp](), [UIComponent/InspectionWidgetFactory.cpp](), [UIComponent/SourceConfigWidgetFactory.cpp](), [UIComponent/ToolBarWidgetFactory.cpp]()

## Default Plugin Registration

The default plugin registration occurs during application startup through the `DefaultPluginEntry` function, which creates and registers all built-in factory instances:

| Factory Type | Concrete Factories |
|-------------|-------------------|
| Tool Widgets | `AudioWidgetFactory`, `SourceWidgetFactory`, `InspToolWidgetFactory`, `FFTWidgetFactory` |
| Tab Widgets | `DefaultTabWidgetFactory` |
| Inspection Widgets | `GenericInspectorFactory`, `RMSInspectorFactory` |
| Source Config | `FileSourcePageFactory`, `SoapySDRSourcePageFactory`, `StdinSourcePageFactory`, `ToneGenSourcePageFactory` |
| Toolbar Widgets | `SourceTimeWidgetFactory` |

Sources: [Default/Registration.cpp:38-68]()

## Factory Discovery and Widget Creation

```mermaid
sequenceDiagram
    participant UIMediator
    participant Singleton
    participant Factory
    participant Widget
    
    UIMediator->>Singleton: getFirstInspectionWidgetFactory()
    Singleton-->>UIMediator: Iterator to factories
    
    loop For each factory
        UIMediator->>Factory: worksWith(inspectorClass)
        Factory-->>UIMediator: boolean compatibility
        
        alt If compatible
            UIMediator->>Factory: make(request, mediator)
            Factory->>Widget: new InspectionWidget()
            Widget-->>Factory: widget instance
            Factory-->>UIMediator: widget instance
        end
    end
    
    UIMediator->>Widget: setState(analyzer)
    UIMediator->>Widget: show()
```

Sources: [Default/Inspection/InspToolWidget.cpp:81-113](), [UIComponent/InspectionWidgetFactory.cpp:264-285]()

## Inspection Widget Factory Specialization

The `InspectionWidgetFactory` class provides additional functionality beyond basic `TabWidgetFactory` capabilities:

- **Inspector Class Compatibility**: The `worksWith(QString inspClass)` method allows factories to specify which inspector types they support (psk, fsk, ask, audio, etc.)
- **Request-Based Creation**: Uses `make(AnalyzerRequest const &, UIMediator *)` instead of basic `make(UIMediator *)` to pass analyzer context
- **Automatic Registration**: Inspection widgets automatically register with the main spectrum display for visual channel representation

Sources: [UIComponent/InspectionWidgetFactory.cpp:272-284](), [include/InspectionWidgetFactory.h:76-93]()

## Singleton Registry Methods

The `Suscan::Singleton` class provides registration and lookup methods for each factory type:

| Method Pattern | Example |
|---------------|---------|
| Registration | `registerToolWidgetFactory(factory)` |
| Unregistration | `unregisterToolWidgetFactory(factory)` |
| Iterator Access | `getFirstToolWidgetFactory()`, `getLastToolWidgetFactory()` |
| Name-Based Lookup | `findTabWidgetFactory(name)` |

Each factory type maintains both a `QList` for iteration and a `QHash` for fast name-based lookups where applicable.

Sources: [Suscan/Library.h:407-433](), [Suscan/Library.cpp:1097-1313]()

## Plugin Loading and Delayed Callbacks

```mermaid
graph LR
    subgraph "Initialization Sequence"
        InitSources["init_sources()"] --> InitEstimators["init_estimators()"]
        InitEstimators --> InitInspectors["init_inspectors()"]
        InitInspectors --> InitPlugins["init_plugins()"]
        InitPlugins --> TriggerDelayed["trigger_delayed()"]
    end
    
    subgraph "Plugin System"
        LoadPlugin["Plugin::load()"] --> RegisterFactories["Register Factories"]
        RegisterFactories --> RegisterCallbacks["Register Delayed Callbacks"]
        TriggerDelayed --> ExecuteCallbacks["Execute Plugin Callbacks"]
    end
```

The plugin system supports delayed callbacks through `registerDelayedCallback()` to ensure proper initialization order. This allows plugins to register cleanup or post-initialization tasks that execute after all core systems are initialized.

Sources: [App/Loader.cpp:44-78](), [Suscan/Library.cpp:448-486](), [Suscan/Library.cpp:518-522]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [Components/MainSpectrum.cpp](Components/MainSpectrum.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/MainSpectrum.h](include/MainSpectrum.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This page documents SigDigger's main functional components and user interfaces that form the foundation of the application. It covers the primary classes responsible for application lifecycle, UI coordination, spectrum visualization, and component management.

For information about the overall architecture patterns and signal processing pipeline, see [Architecture](#3). For details about building and extending the system, see [Development Guide](#5).

## Application Class - Main Entry Point

The `Application` class serves as the main entry point and top-level coordinator for SigDigger. It inherits from `QMainWindow` and manages the application lifecycle, analyzer instances, and high-level signal routing.

### Application Architecture

```mermaid
graph TB
    App["Application<br/>(QMainWindow)"] --> UIMediator["UIMediator<br/>(UI Coordinator)"]
    App --> Analyzer["Suscan::Analyzer<br/>(Signal Processing)"]
    App --> Scanner["Scanner<br/>(Panoramic Spectrum)"]
    App --> AppUI["AppUI<br/>(UI Structure)"]
    
    UIMediator --> MainSpectrum["MainSpectrum<br/>(Spectrum Display)"]
    UIMediator --> Dialogs["Dialog Windows"]
    UIMediator --> ToolWidgets["Tool Widgets"]
    
    Analyzer --> PSDMessage["PSD Messages"]
    Analyzer --> SourceInfo["Source Info"]
    Analyzer --> StatusMessage["Status Messages"]
    
    App --> DeviceObservable["DeviceObservable<br/>(Device Detection)"]
    DeviceObservable --> DeviceThread["QThread"]
    
    Timer["QTimer (UI Updates)"] --> App
    ConfigTimer["QElapsedTimer (Auto-save)"] --> App
```

The `Application` class manages several key responsibilities:

- **Analyzer Lifecycle**: Creates and manages `Suscan::Analyzer` instances for signal processing
- **UI Coordination**: Instantiates and coordinates with `UIMediator` for all UI operations  
- **Message Routing**: Connects analyzer signals to appropriate UI update slots
- **Device Management**: Handles device discovery and refresh through `DeviceObservable`
- **Configuration**: Manages application-wide configuration loading and saving

Sources: [App/Application.cpp:63-124](), [include/Application.h:52-101]()

### Application State Management

The `Application` class tracks several operational states and manages transitions between them:

| State | Description | Managed Objects |
|-------|-------------|-----------------|
| Initialization | Plugin loading, UI setup | `UIMediator`, `AppUI` |
| Device Discovery | Background device enumeration | `DeviceObservable`, `QThread` |
| Signal Capture | Active signal analysis | `Suscan::Analyzer`, message routing |
| Panoramic Scanning | Wide-band spectrum scanning | `Scanner` instance |
| Configuration | Settings persistence | Auto-save timer, config serialization |

Sources: [App/Application.cpp:358-495](), [App/Application.cpp:772-951]()

## UIMediator - Central UI Coordination

The `UIMediator` class implements the mediator pattern to coordinate all user interface components and maintain application state. It serves as the central hub between the main application, UI widgets, and the signal processing backend.

### UIMediator Component Coordination

```mermaid
graph TB
    UIMediator["UIMediator<br/>(Central Coordinator)"] --> AppConfig["AppConfig<br/>(Configuration)"]
    UIMediator --> MainWindow["QMainWindow<br/>(Main Window)"]
    UIMediator --> AppUI["AppUI<br/>(UI Structure)"]
    
    UIMediator --> Components["UIComponent List<br/>(m_components)"]
    UIMediator --> TabWidgets["TabWidget List<br/>(m_tabWidgets)"]
    UIMediator --> FloatingTabs["FloatingTabWindow Map<br/>(m_floatingTabs)"]
    UIMediator --> Inspectors["InspectionWidget List<br/>(m_inspectors)"]
    
    Components --> ToolWidgets["Tool Widgets"]
    Components --> ToolBarWidgets["ToolBar Widgets"] 
    Components --> UIListeners["UI Listeners"]
    
    UIMediator --> RequestTracker["AnalyzerRequestTracker<br/>(Suscan Requests)"]
    UIMediator --> RemoteControl["RemoteControlServer<br/>(API Server)"]
    UIMediator --> Properties["GlobalProperty<br/>(Property System)"]
    
    UIMediator --> SpectrumAverager["Averager<br/>(PSD Averaging)"]
```

The `UIMediator` maintains several collections to track different types of UI components:

- **UIComponent Management**: Registers, configures, and manages lifecycle of all UI components
- **Tab System**: Handles both docked tabs and floating windows for multi-document interface
- **Inspector Management**: Coordinates signal inspection widgets and their communication with analyzers
- **Factory Integration**: Uses factory patterns to dynamically create widgets and components

Sources: [UIMediator/UIMediator.cpp:172-234](), [include/UIMediator.h:129-141]()

### UIMediator State Transitions

```mermaid
stateDiagram-v2
    [*] --> INVALID
    INVALID --> HALTED : "Initial State"
    HALTED --> RUNNING : "captureStart()"
    RUNNING --> HALTING : "captureEnd()"
    HALTING --> HALTED : "Analyzer Stopped"
    RUNNING --> RESTARTING : "Profile Change"
    RESTARTING --> HALTED : "Restart Complete"
    HALTED --> RUNNING : "Auto-restart"
    
    note left of RUNNING : "m_analyzer != nullptr"
    note left of HALTED : "m_analyzer == nullptr"
```

The `UIMediator::State` enum defines the application's operational modes and ensures proper coordination between UI state and analyzer lifecycle.

Sources: [include/UIMediator.h:55-61](), [UIMediator/UIMediator.cpp:824-867]()

## MainSpectrum - Spectrum Visualization

The `MainSpectrum` class provides the primary frequency-domain visualization component, including both spectrum display and waterfall plot functionality. It manages frequency controls, filtering, and real-time spectrum updates.

### MainSpectrum Component Structure

```mermaid
graph TB
    MainSpectrum["MainSpectrum<br/>(QWidget)"] --> UI["Ui::MainSpectrum<br/>(UI Layout)"]
    MainSpectrum --> Waterfall["AbstractWaterfall<br/>(m_wf)"]
    MainSpectrum --> BookmarkSource["SuscanBookmarkSource<br/>(m_bookmarkSource)"]
    MainSpectrum --> FATs["FrequencyAllocationTable Vector<br/>(m_FATs)"]
    
    UI --> FCLcd["fcLcd<br/>(Center Frequency)"]
    UI --> LNBLcd["lnbLcd<br/>(LNB Frequency)"]
    UI --> LOLcd["loLcd<br/>(Local Oscillator)"]
    UI --> Splitter["QSplitter<br/>(Main/Tools)"]
    UI --> MultiToolBox["MultiToolBox<br/>(Side Panel)"]
    
    Waterfall --> GLWaterfall["GLWaterfall<br/>(OpenGL)"]
    Waterfall --> ClassicWaterfall["Waterfall<br/>(Classic)"]
    
    MultiToolBox --> ToolWidgets["Tool Widgets<br/>(Dynamic)"]
```

The `MainSpectrum` manages several key aspects of spectrum visualization:

- **Frequency Control**: LCD displays for center frequency, LNB offset, and local oscillator tuning
- **Waterfall Display**: Either OpenGL-accelerated or classic waterfall implementation based on configuration
- **Tool Integration**: Side panel with dynamically loaded tool widgets
- **Band Plans**: Frequency allocation tables for regulatory and band plan overlays

Sources: [Components/MainSpectrum.cpp:73-96](), [include/MainSpectrum.h:73-102]()

### MainSpectrum Signal Flow

```mermaid
flowchart TD
    PSDData["PSD Data<br/>(float array)"] --> Feed["feed()<br/>(MainSpectrum)"]
    Feed --> WaterfallCall["WATERFALL_CALL<br/>(setNewFftData)"]
    WaterfallCall --> WfUpdate["Waterfall Update"]
    
    FreqChange["User Frequency Change"] --> FCLcd["fcLcd valueChanged"]
    FCLcd --> OnFreqChanged["onFrequencyChanged()"]
    OnFreqChanged --> SetCenterFreq["setCenterFreq()"]
    SetCenterFreq --> FreqSignal["frequencyChanged(qint64)"]
    
    BWChange["Bandwidth Change"] --> WfBandwidth["onWfBandwidthChanged()"]
    WfBandwidth --> SetFilterBW["setFilterBandwidth()"]
    SetFilterBW --> BWSignal["bandwidthChanged()"]
    
    TimeStamp["struct timeval"] --> SetTimeStamp["setTimeStamp()"]
    SetTimeStamp --> RefreshInfo["refreshInfoText()"]
    RefreshInfo --> InfoUpdate["Info Text Update"]
```

The spectrum component handles real-time data updates and user interactions through a series of signal-slot connections and direct method calls.

Sources: [Components/MainSpectrum.cpp:196-209](), [Components/MainSpectrum.cpp:931-1002]()

## Component Factory System

SigDigger uses a plugin architecture based on factory patterns to dynamically create and manage UI components. This system allows for extensible functionality without modifying core application code.

### Factory Registration and Creation

```mermaid
graph TB
    Singleton["Suscan::Singleton<br/>(Factory Registry)"] --> ToolWidgetFactory["ToolWidgetFactory<br/>(Side Panel Tools)"]
    Singleton --> TabWidgetFactory["TabWidgetFactory<br/>(Analysis Tabs)"]
    Singleton --> InspectionWidgetFactory["InspectionWidgetFactory<br/>(Signal Inspectors)"]
    Singleton --> SourceConfigWidgetFactory["SourceConfigWidgetFactory<br/>(Source Config Pages)"]
    Singleton --> ToolBarWidgetFactory["ToolBarWidgetFactory<br/>(Toolbar Widgets)"]
    Singleton --> UIListenerFactory["UIListenerFactory<br/>(Background Listeners)"]
    
    ToolWidgetFactory --> AudioWidgetFactory["AudioWidgetFactory"]
    ToolWidgetFactory --> SourceWidgetFactory["SourceWidgetFactory"]
    ToolWidgetFactory --> InspToolWidgetFactory["InspToolWidgetFactory"]
    
    InspectionWidgetFactory --> GenericInspectorFactory["GenericInspectorFactory"]
    InspectionWidgetFactory --> RMSInspectorFactory["RMSInspectorFactory"]
    
    Registration["Default/Registration.cpp"] --> Singleton
```

The factory system operates through several phases:

1. **Registration**: Factories register themselves with `Suscan::Singleton` during startup
2. **Discovery**: `UIMediator` queries registered factories during initialization
3. **Creation**: Factories create widget instances on demand
4. **Integration**: Created widgets are integrated into the UI structure

Sources: [UIMediator/UIMediator.cpp:687-733](), [UIMediator/UIMediator.cpp:379-397]()

### Component Lifecycle Management

```mermaid
sequenceDiagram
    participant App as "Application"
    participant UIMediator as "UIMediator"
    participant Factory as "WidgetFactory"
    participant Component as "UIComponent"
    participant Config as "AppConfig"
    
    App->>UIMediator: initSidePanel()
    UIMediator->>Factory: make(mediator)
    Factory->>Component: new Widget()
    Component-->>UIMediator: widget instance
    UIMediator->>UIMediator: registerUIComponent()
    UIMediator->>Config: getComponentConfig()
    UIMediator->>Component: loadSerializedConfig()
    UIMediator->>Component: setState(state, analyzer)
    
    Note over Component: Component Active
    
    App->>UIMediator: shutdown
    UIMediator->>Component: getSerializedConfig()
    UIMediator->>Config: setComponentConfig()
    UIMediator->>UIMediator: unregisterUIComponent()
```

Each UI component follows a standardized lifecycle managed by the `UIMediator`:

- **Creation**: Factory instantiation with mediator reference
- **Registration**: Component added to tracking collections  
- **Configuration**: Deserialization of saved component state
- **Activation**: State synchronization with current analyzer
- **Persistence**: Configuration serialization on shutdown

Sources: [UIMediator/UIMediator.cpp:159-190](), [UIMediator/UIMediator.cpp:1111-1129]()

## Configuration Management Integration

The core components integrate with SigDigger's configuration system to provide persistent settings and state management across application sessions.

### Configuration Component Hierarchy

```mermaid
graph TB
    AppConfig["AppConfig<br/>(Application Settings)"] --> Profile["Source::Config<br/>(Signal Source)"]
    AppConfig --> AnalyzerParams["AnalyzerParams<br/>(Analysis Settings)"]
    AppConfig --> Colors["ColorConfig<br/>(UI Colors)"]
    AppConfig --> GuiConfig["GuiConfig<br/>(GUI Preferences)"]
    AppConfig --> AudioConfig["AudioConfig<br/>(Audio Settings)"]
    AppConfig --> ComponentConfigs["Component Configs<br/>(Per-widget settings)"]
    
    UIMediator --> ConfigContext["configureUIComponent()<br/>(Load Settings)"]
    UIMediator --> SaveContext["saveUIConfig()<br/>(Save Settings)"]
    
    ConfigContext --> ComponentConfigs
    SaveContext --> ComponentConfigs
    
    MainSpectrum --> ColorApplication["setColorConfig()"]
    MainSpectrum --> GuiApplication["setGuiConfig()"]
    
    Colors --> ColorApplication
    GuiConfig --> GuiApplication
```

The configuration system provides several levels of settings persistence:

- **Application Level**: Window geometry, toolbar state, enabled features
- **Component Level**: Individual widget configurations stored by factory name
- **Profile Level**: Signal source parameters and analysis settings
- **UI Preferences**: Color schemes, GUI behavior, display options

Sources: [UIMediator/UIMediator.cpp:1161-1246](), [Components/MainSpectrum.cpp:497-564]()

---

# Page: Main Application and Window

# Main Application and Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [icons/Icons.qrc](icons/Icons.qrc)
- [include/Application.h](include/Application.h)
- [include/UIMediator.h](include/UIMediator.h)
- [ui/MainWindow.ui](ui/MainWindow.ui)

</details>



This page documents the main application window structure, lifecycle, and core UI components in SigDigger. It covers the `Application` class, `UIMediator` coordination system, and the primary window layout that hosts all signal analysis functionality.

For information about specific UI components like spectrum analysis and time domain widgets, see [Spectrum Analysis](#4.2) and [Time Domain Analysis](#4.3). For details about the underlying architectural patterns, see [Application Structure and Lifecycle](#3.1) and [UI System and Mediation](#3.2).

## Application Architecture Overview

SigDigger's main application follows a structured architecture where the `Application` class serves as the primary window container, while the `UIMediator` acts as a coordination layer between all UI components and the underlying signal processing system.

### Main Application Class Structure

```mermaid
classDiagram
    class Application {
        -unique_ptr~Analyzer~ m_analyzer
        -AppUI m_ui
        -UIMediator* m_mediator
        -QTimer m_uiTimer
        -Scanner* m_scanner
        +run(config: Object)
        +startCapture()
        +stopCapture()
        +getConfig()
    }
    
    class UIMediator {
        -AppConfig* m_appConfig
        -QMainWindow* m_owner
        -AppUI* m_ui
        -State m_state
        -Analyzer* m_analyzer
        +setState(state: State, analyzer: Analyzer*)
        +refreshUI()
        +feedPSD(msg: PSDMessage)
    }
    
    class AppUI {
        +MainWindow* main
        +MainSpectrum* spectrum
        +ConfigDialog* configDialog
        +DeviceDialog* deviceDialog
        +postLoadInit(mediator, owner)
    }
    
    Application ||--|| UIMediator : coordinates
    Application ||--|| AppUI : contains
    UIMediator ||--|| AppUI : manages
    UIMediator ||--|| AppConfig : configures
```

**Main Application Flow**

```mermaid
flowchart TD
    Start["Application Constructor"] --> InitSuscan["Initialize Suscan Plugins"]
    InitSuscan --> CreateMediator["Create UIMediator"]
    CreateMediator --> CreateObservable["Create DeviceObservable"]
    CreateObservable --> SetDrops["setAcceptDrops(true)"]
    
    SetDrops --> Run["run(config)"]
    Run --> PostLoad["m_ui.postLoadInit()"]
    PostLoad --> LoadConfig["m_mediator->loadSerializedConfig()"]
    LoadConfig --> SetHalted["setState(HALTED)"]
    SetHalted --> ConnectUI["connectUI()"]
    ConnectUI --> StartTimers["Start UI and Config Timers"]
    StartTimers --> Show["show()"]
```

**Sources:** [App/Application.cpp:63-123](), [UIMediator/UIMediator.cpp:735-797]()

## Main Window Layout Structure

The main window uses Qt's standard layout with a central tabbed interface surrounded by menus and toolbars. The layout is defined in the UI file and managed through the `AppUI` structure.

### Window Component Hierarchy

```mermaid
graph TB
    MainWindow["QMainWindow"] --> MenuBar["QMenuBar"]
    MainWindow --> CentralWidget["QWidget centralWidget"]
    MainWindow --> MainToolBar["QToolBar mainToolBar"]
    MainWindow --> HelpToolBar["QToolBar helpToolBar"]
    MainWindow --> StatusBar["QStatusBar"]
    
    MenuBar --> FileMenu["QMenu menuFile"]
    MenuBar --> ViewMenu["QMenu menuView"]
    MenuBar --> HelpMenu["QMenu menuHelp"]
    
    FileMenu --> StartMenu["QMenu menuStart"]
    ViewMenu --> BandPlansMenu["QMenu menuBand_plans"]
    
    CentralWidget --> MainTab["QTabWidget mainTab"]
    MainTab --> SpectrumTab["MainSpectrum (Radio spectrum)"]
    MainTab --> DynamicTabs["Dynamic TabWidgets..."]
    
    MainToolBar --> RunAction["actionRun"]
    MainToolBar --> SetupAction["actionSetup"]
    MainToolBar --> BookmarkActions["Bookmark Actions"]
```

**Key UI Actions and Menus**

| Menu Category | Key Actions | Purpose |
|---------------|-------------|---------|
| File | `actionReplayFile`, `actionStart_capture`, `actionStop_capture` | Source control and capture management |
| File → Start | Dynamic recent profiles menu | Quick access to recent configurations |
| View | `actionDevices`, `actionPanoramicSpectrum`, `actionLogMessages` | Access to analysis tools and diagnostics |
| View → Band plans | Dynamic band plan toggles | Frequency allocation overlays |
| Toolbar | `actionRun`, `actionSetup`, bookmark actions | Primary application controls |

**Sources:** [ui/MainWindow.ui:1-372](), [UIMediator/UIMediator.cpp:535-685]()

## Application Lifecycle and State Management

The application manages its lifecycle through a well-defined state machine coordinated by the `UIMediator`. This ensures consistent behavior across all UI components.

### Application States

```mermaid
stateDiagram-v2
    [*] --> INVALID : Application Start
    INVALID --> HALTED : run() called
    HALTED --> RUNNING : startCapture()
    RUNNING --> HALTING : stopCapture()
    HALTING --> HALTED : onAnalyzerHalted()
    RUNNING --> RESTARTING : restartCapture()
    RESTARTING --> HALTED : onAnalyzerHalted()
    HALTED --> RUNNING : Auto-restart after profile change
    
    note right of RUNNING : m_analyzer != nullptr
    note right of HALTED : m_analyzer == nullptr
    note right of HALTING : Cleanup in progress
    note right of RESTARTING : Will restart after halt
```

### State Management Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Med as UIMediator
    participant Ana as Analyzer
    participant UI as UI Components
    
    App->>Med: setState(RUNNING, analyzer)
    Med->>Med: m_state = RUNNING
    Med->>Med: m_analyzer = analyzer
    Med->>Ana: connectAnalyzer()
    Med->>UI: setState(RUNNING, analyzer)
    Med->>Med: refreshUI()
    Med->>App: State change complete
    
    Note over Med,UI: All components synchronized to new state
```

**Sources:** [include/UIMediator.h:55-61](), [UIMediator/UIMediator.cpp:824-867](), [App/Application.cpp:358-458]()

## UI Component Integration System

The `UIMediator` uses a plugin-based architecture to dynamically integrate various UI components, toolbars, and widgets into the main window.

### Component Registration and Management

```mermaid
flowchart TD
    Singleton["Suscan::Singleton"] --> ToolWidgetFactory["ToolWidgetFactory"]
    Singleton --> ToolBarWidgetFactory["ToolBarWidgetFactory"] 
    Singleton --> UIListenerFactory["UIListenerFactory"]
    
    ToolWidgetFactory --> CreateWidget["widget = f->make(mediator)"]
    CreateWidget --> AddToSpectrum["spectrum->addToolWidget()"]
    AddToSpectrum --> RegisterActions["registerComponentActions()"]
    
    ToolBarWidgetFactory --> CreateToolBar["widget = f->make(mediator)"]
    CreateToolBar --> AddToolBarWidget["ui->addToolBarWidget()"]
    
    UIListenerFactory --> CreateListener["listener = f->make(mediator)"]
    CreateListener --> AddUIListener["addUIListener()"]
    
    RegisterActions --> CreateToolBar2["new QToolBar()"]
    CreateToolBar2 --> InsertToolBar["insertToolBar()"]
```

### Component Lifecycle Management

The `UIMediator` maintains registries of all UI components and ensures they receive proper lifecycle events:

```mermaid
graph LR
    Register["registerUIComponent()"] --> Configure["configureUIComponent()"]
    Configure --> StateSync["setState() propagation"]
    StateSync --> ConfigSync["setProfile() propagation"]
    ConfigSync --> ColorSync["setColorConfig() propagation"]
    ColorSync --> Unregister["unregisterUIComponent()"]
    
    Unregister --> SaveConfig["Save component config"]
    SaveConfig --> RemoveFromList["Remove from m_components"]
```

**Sources:** [UIMediator/UIMediator.cpp:687-733](), [UIMediator/UIMediator.cpp:172-190](), [UIMediator/UIMediator.cpp:378-397]()

## Tab System and Window Management

SigDigger uses a sophisticated tab management system that supports both docked tabs and floating windows for flexible workspace organization.

### Tab Management Architecture

```mermaid
graph TB
    UIMediator --> MainTab["QTabWidget mainTab"]
    UIMediator --> TabWidgets["QList<TabWidget*> m_tabWidgets"]
    UIMediator --> FloatingTabs["QMap<TabWidget*, FloatingTabWindow*>"]
    
    MainTab --> SpectrumTab["MainSpectrum (Built-in)"]
    MainTab --> DynamicTab1["TabWidget 1"]
    MainTab --> DynamicTab2["TabWidget 2"]
    
    FloatingTabs --> FloatWindow1["FloatingTabWindow"]
    FloatingTabs --> FloatWindow2["FloatingTabWindow"]
    
    FloatWindow1 --> DetachedTab1["Detached TabWidget"]
    FloatWindow2 --> DetachedTab2["Detached TabWidget"]
```

### Tab Operations Flow

```mermaid
sequenceDiagram
    participant User
    participant Med as UIMediator
    participant Tab as TabWidget
    participant Float as FloatingTabWindow
    
    User->>Med: Add new tab
    Med->>Tab: Create TabWidget
    Med->>Med: m_tabWidgets.push_back()
    Med->>Med: mainTab->insertTab()
    Med->>Tab: configureUIComponent()
    Med->>Tab: setState(), setProfile()
    
    User->>Med: Float tab
    Med->>Med: closeTabWidget() (remove from mainTab)
    Med->>Float: new FloatingTabWindow()
    Med->>Med: m_floatingTabs[tab] = window
    Med->>Float: window->show()
    
    User->>Med: Reattach tab
    Med->>Med: Close FloatingTabWindow
    Med->>Med: mainTab->insertTab()
    Med->>Med: Remove from m_floatingTabs
```

**Sources:** [UIMediator/UIMediator.cpp:193-376](), [include/UIMediator.h:133-134]()

## Configuration and Settings Integration

The main window integrates with SigDigger's configuration system to persist window state, component settings, and user preferences.

### Configuration Flow

```mermaid
flowchart LR
    AppConfig["AppConfig"] --> WindowGeometry["Window Geometry"]
    AppConfig --> MainWindowState["QMainWindow State"]
    AppConfig --> ComponentConfigs["Component Configs"]
    AppConfig --> EnabledBandPlans["Enabled Band Plans"]
    
    WindowGeometry --> SetGeometry["m_owner->setGeometry()"]
    MainWindowState --> RestoreState["m_owner->restoreState()"]
    ComponentConfigs --> ConfigureComponents["configureUIComponent()"]
    EnabledBandPlans --> SetBandPlans["Apply band plan actions"]
```

### Settings Persistence

The application automatically saves configuration at regular intervals and during shutdown:

| Setting Category | Storage Method | Update Trigger |
|------------------|----------------|----------------|
| Window geometry | `AppConfig::x, y, width, height` | Window resize/move |
| Toolbar state | `AppConfig::mainWindowState` | Toolbar arrangement changes |
| Component configs | `AppConfig::componentConfigs` | Component-specific changes |
| Band plan state | `AppConfig::enabledBandPlans` | Band plan menu toggles |

**Sources:** [UIMediator/UIMediator.cpp:1111-1129](), [UIMediator/UIMediator.cpp:1161-1246](), [App/Application.cpp:947-951]()

---

# Page: Spectrum Analysis

# Spectrum Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/AppConfig.cpp](App/AppConfig.cpp)
- [App/AppUI.cpp](App/AppUI.cpp)
- [Components/MainSpectrum.cpp](Components/MainSpectrum.cpp)
- [Components/PanoramicDialog.cpp](Components/PanoramicDialog.cpp)
- [Panoramic/Scanner.cpp](Panoramic/Scanner.cpp)
- [UIMediator/PanoramicDialogMediator.cpp](UIMediator/PanoramicDialogMediator.cpp)
- [UIMediator/SpectrumMediator.cpp](UIMediator/SpectrumMediator.cpp)
- [include/AppConfig.h](include/AppConfig.h)
- [include/AppUI.h](include/AppUI.h)
- [include/MainSpectrum.h](include/MainSpectrum.h)
- [include/PanoramicDialog.h](include/PanoramicDialog.h)
- [include/Scanner.h](include/Scanner.h)
- [ui/PanoramicDialog.ui](ui/PanoramicDialog.ui)

</details>



This page covers SigDigger's spectrum analysis capabilities, including the main spectrum display with waterfall visualization, frequency controls, and panoramic spectrum scanning. For time-domain signal analysis, see [Time Domain Analysis](#4.3). For audio demodulation and processing, see [Audio Processing](#4.4).

## Overview

SigDigger's spectrum analysis system provides both real-time frequency domain visualization and wide-band spectrum scanning capabilities. The system consists of two primary components: the main spectrum display for detailed analysis of signals within the current sample rate, and the panoramic spectrum scanner for surveying large frequency ranges.

## Main Spectrum Display

The `MainSpectrum` class provides the primary spectrum visualization interface, combining a frequency-domain plot (pandapter) with a waterfall display showing signal activity over time.

### Core Components

```mermaid
graph TB
    MainSpectrum["MainSpectrum"] --> AbstractWaterfall["AbstractWaterfall"]
    MainSpectrum --> FreqLCD["fcLcd (Center Freq)"]
    MainSpectrum --> LoLCD["loLcd (LO Freq)"]
    MainSpectrum --> LnbLCD["lnbLcd (LNB Freq)"]
    MainSpectrum --> MultiToolBox["multiToolBox"]
    
    AbstractWaterfall --> Waterfall["Waterfall (CPU)"]
    AbstractWaterfall --> GLWaterfall["GLWaterfall (GPU)"]
    
    MultiToolBox --> ToolWidgets["Tool Widgets"]
    
    MainSpectrum --> BookmarkSource["SuscanBookmarkSource"]
    MainSpectrum --> FATs["FrequencyAllocationTable[]"]
```

**Spectrum Display Architecture**

Sources: [Components/MainSpectrum.cpp:1-1003](), [include/MainSpectrum.h:1-241]()

The main spectrum display supports both CPU-based (`Waterfall`) and GPU-accelerated (`GLWaterfall`) rendering modes, selected via the GUI configuration. The waterfall implementation is abstracted through the `AbstractWaterfall` interface.

### Frequency Control System

The spectrum display includes three primary frequency controls:

| Control | Purpose | Range |
|---------|---------|-------|
| `fcLcd` | Center frequency of the displayed spectrum | Device-dependent with LNB offset |
| `lnbLcd` | LNB frequency offset for upconverters | ±300 GHz |
| `loLcd` | Local oscillator offset for demodulation | ±sample_rate/2 around center |

```mermaid
graph LR
    RF["RF Signal"] --> LNB["LNB Offset"]
    LNB --> Center["Center Frequency"]
    Center --> LO["LO Offset"]
    LO --> Demod["Demodulator"]
    
    fcLcd["fcLcd"] --> Center
    lnbLcd["lnbLcd"] --> LNB
    loLcd["loLcd"] --> LO
```

**Frequency Control Flow**

Sources: [Components/MainSpectrum.cpp:344-432](), [include/MainSpectrum.h:194-214]()

### Signal Processing Pipeline

The spectrum display receives FFT data through the `feed()` method, which processes power spectral density data and timestamps:

```mermaid
graph TB
    PSDMessage["PSD Message"] --> Averager["Spectrum Averager"]
    Averager --> MainSpectrum["MainSpectrum::feed()"]
    MainSpectrum --> Waterfall["AbstractWaterfall::setNewFftData()"]
    
    TimeStamp["struct timeval"] --> MainSpectrum
    MainSpectrum --> InfoText["Info Text Display"]
    MainSpectrum --> GlobalProps["Global Properties (FFT_SIZE, RBW)"]
```

**Signal Processing Flow**

Sources: [Components/MainSpectrum.cpp:195-210](), [UIMediator/SpectrumMediator.cpp:31-135]()

### Display Configuration

The main spectrum supports extensive customization through color schemes, frequency limits, and display modes:

- **Capture Modes**: `LIVE`, `HISTORY`, `REPLAY`, `UNAVAILABLE`
- **Filter Skewness**: `SYMMETRIC`, `UPPER`, `LOWER` for sideband selection
- **Peak Detection**: Peak hold and peak detection with configurable parameters
- **Time Stamps**: UTC or local time display on waterfall
- **Bookmarks**: Integration with frequency bookmark system

Sources: [Components/MainSpectrum.cpp:269-317](), [Components/MainSpectrum.cpp:497-564]()

## Panoramic Spectrum Scanner

The panoramic spectrum system enables scanning across frequency ranges much wider than the instantaneous sample rate, providing a "zoomed out" view of spectrum occupancy.

### Scanner Architecture

```mermaid
graph TB
    PanoramicDialog["PanoramicDialog"] --> Scanner["Scanner"]
    Scanner --> Analyzer["Suscan::Analyzer"]
    Analyzer --> PSDMessage["PSD Messages"]
    
    Scanner --> SpectrumView1["SpectrumView[0]"]
    Scanner --> SpectrumView2["SpectrumView[1]"]
    
    SpectrumView1 --> LinearMode["Linear Interpolation"]
    SpectrumView1 --> HistogramMode["Histogram Mode"]
    
    PanoramicDialog --> WaterfallDisplay["Waterfall Display"]
    PanoramicDialog --> DeviceControls["Device Controls"]
    PanoramicDialog --> GainControls["Gain Controls"]
```

**Panoramic Scanner Components**

Sources: [Components/PanoramicDialog.cpp:1-1235](), [Panoramic/Scanner.cpp:1-530](), [include/Scanner.h:1-172]()

### Spectrum Accumulation

The `SpectrumView` class manages accumulation of FFT data across frequency sweeps using two different modes:

**Linear Mode**: When the FFT bandwidth is much smaller than the total view range, multiple FFTs are interpolated linearly across the frequency bins.

**Histogram Mode**: When the FFT bandwidth is comparable to or larger than the view range, FFT data is accumulated in histogram bins.

```mermaid
graph LR
    FFTData["FFT Data"] --> ModeSelect{"fftCount >= spectrumSize?"}
    ModeSelect -->|Yes| HistogramMode["feedHistogramMode()"]
    ModeSelect -->|No| LinearMode["feedLinearMode()"]
    
    HistogramMode --> Accumulate["psdAccum[bin] += average"]
    LinearMode --> Interpolate["Linear interpolation across bins"]
    
    Accumulate --> Output["Final Spectrum"]
    Interpolate --> Output
```

**Spectrum View Processing**

Sources: [Panoramic/Scanner.cpp:118-256](), [include/Scanner.h:63-116]()

### Device Configuration

The panoramic dialog provides comprehensive device control:

| Parameter | Control | Purpose |
|-----------|---------|---------|
| Device Selection | `deviceCombo` | Choose SDR hardware |
| Antenna | `antennaCombo` | Select antenna port |
| Sample Rate | `sampleRateSpin` | Configure ADC rate |
| LNB Offset | `lnbDoubleSpinBox` | Upconverter compensation |
| Scan Range | `rangeStartSpin`, `rangeEndSpin` | Define frequency limits |
| Relative BW | `relBwSlider` | Filter bandwidth as % of sample rate |
| Strategy | `walkStrategyCombo` | `Stochastic` or `Progressive` |
| Partitioning | `partitioningCombo` | `Continuous` or `Discrete` |

Sources: [Components/PanoramicDialog.cpp:582-607](), [Components/PanoramicDialog.cpp:888-930]()

### Scanning Strategies

The scanner supports different sweep strategies via the Suscan analyzer:

- **Stochastic**: Random frequency hopping for faster coverage
- **Progressive**: Sequential frequency sweeping for systematic coverage
- **Partitioning**: Continuous vs. discrete frequency allocation

```mermaid
graph TB
    ScanStart["Start Scan"] --> Strategy{"Strategy?"}
    Strategy -->|Stochastic| RandomHop["Random Frequency Hopping"]
    Strategy -->|Progressive| Sequential["Sequential Sweep"]
    
    RandomHop --> Partitioning{"Partitioning?"}
    Sequential --> Partitioning
    
    Partitioning -->|Continuous| ContAlloc["Continuous Frequency Allocation"]
    Partitioning -->|Discrete| DiscAlloc["Discrete Channel Allocation"]
    
    ContAlloc --> ScanExec["Execute Scan"]
    DiscAlloc --> ScanExec
```

**Scanning Strategy Selection**

Sources: [Panoramic/Scanner.cpp:420-431](), [Components/PanoramicDialog.cpp:1134-1143]()

## Configuration and Persistence

### Spectrum Configuration

Spectrum display settings are managed through several configuration classes:

- `MainSpectrum` state: Frequency limits, display modes, color schemes
- `PanoramicDialogConfig`: Device settings, scan parameters, gain values
- `GuiConfig`: Waterfall type selection, blending modes, click resolution

### Frequency Allocation Tables

Both main and panoramic spectrum displays support frequency allocation table (FAT) overlays for band plan visualization:

```mermaid
graph LR
    Singleton["Suscan::Singleton"] --> FATData["FAT Configuration"]
    FATData --> FreqBands["FrequencyBand[]"]
    FreqBands --> MainSpectrum["MainSpectrum::pushFAT()"]
    FreqBands --> PanoramicDialog["PanoramicDialog FAT Display"]
    
    FreqBands --> BandInfo["Band Info (min, max, name, color)"]
```

**Frequency Allocation Table Integration**

Sources: [Components/MainSpectrum.cpp:787-815](), [Components/PanoramicDialog.cpp:749-791]()

## UI Integration

### Mediator Pattern

The spectrum components are coordinated through the UIMediator using Qt's signal-slot mechanism:

- **Spectrum Events**: Frequency changes, bandwidth updates, zoom level changes
- **Panoramic Events**: Scan start/stop, device configuration, range updates
- **Configuration Events**: Color scheme changes, display mode updates

```mermaid
graph TB
    MainSpectrum --> SpectrumSignals["frequencyChanged(), bandwidthChanged(), zoomChanged()"]
    PanoramicDialog --> PanSignals["start(), stop(), detailChanged()"]
    
    SpectrumSignals --> UIMediator["UIMediator"]
    PanSignals --> UIMediator
    
    UIMediator --> AppConfig["Configuration Updates"]
    UIMediator --> Analyzer["Suscan::Analyzer Control"]
```

**UI Mediation Pattern**

Sources: [UIMediator/SpectrumMediator.cpp:30-244](), [UIMediator/PanoramicDialogMediator.cpp:25-199]()

---

# Page: Time Domain Analysis

# Time Domain Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Components/TimeWindow.cpp](Components/TimeWindow.cpp)
- [include/TimeWindow.h](include/TimeWindow.h)
- [ui/TimeWindow.ui](ui/TimeWindow.ui)

</details>



## Purpose and Scope

The Time Domain Analysis system provides comprehensive time-domain signal visualization and processing capabilities within SigDigger. This system centers around the `TimeWindow` class, which offers interactive waveform display, signal transformations, carrier recovery, and sampling analysis tools. 

For frequency-domain analysis capabilities, see [Spectrum Analysis](#4.2). For audio processing and demodulation features, see [Audio Processing](#4.4).

Sources: [Components/TimeWindow.cpp:1-50](), [include/TimeWindow.h:19-50]()

## Core Architecture

The `TimeWindow` class serves as the central controller for time-domain analysis, implementing a Qt `QMainWindow` with specialized signal processing capabilities and an integrated task management system.

### TimeWindow Class Structure

```mermaid
classDiagram
    class TimeWindow {
        -Ui::TimeWindow* ui
        -HistogramDialog* m_histogramDialog
        -SamplerDialog* m_samplerDialog  
        -DopplerDialog* m_dopplerDialog
        -Suscan::CancellableController m_taskController
        -std::vector<SUCOMPLEX> m_processedData
        -const SUCOMPLEX* m_displayDataPtr
        -size_t m_displayDataLength
        -qreal m_fs
        -qreal m_bw
        +setData(data, size, fs, bw)
        +setDisplayData(displayData, displayLen, keepView)
        +getTransformRegion(origin, destination, length, selection)
        +populateSamplingProperties(SamplingProperties)
        +refreshMeasures()
        +refreshUi()
    }
    
    class "Suscan::CancellableController" {
        +process(taskName, task)
        +cancel()
        +getName()
        +getTask()
    }
    
    class Waveform {
        +setData(data, length, keepView, complete)
        +getHorizontalSelectionPresent()
        +getHorizontalSelectionStart()
        +getHorizontalSelectionEnd()
        +setSampleRate(fs)
        +zoomHorizontal(start, end)
    }
    
    TimeWindow --> "Suscan::CancellableController"
    TimeWindow --> "2" Waveform : realWaveform, imagWaveform
    TimeWindow --> HistogramDialog
    TimeWindow --> SamplerDialog
    TimeWindow --> DopplerDialog
```

Sources: [include/TimeWindow.h:44-76](), [Components/TimeWindow.cpp:1049-1107]()

### Data Flow Architecture

```mermaid
flowchart TD
    InputData["Input Signal Data<br/>const SUCOMPLEX*"] --> TimeWindow["TimeWindow::setData()"]
    
    TimeWindow --> DisplayData["m_displayDataPtr<br/>m_displayDataLength"]
    DisplayData --> RealWaveform["ui->realWaveform"]
    DisplayData --> ImagWaveform["ui->imagWaveform"]
    
    TimeWindow --> TaskController["m_taskController"]
    TaskController --> ProcessingTasks["Processing Tasks"]
    
    ProcessingTasks --> CarrierDetector["CarrierDetector"]
    ProcessingTasks --> CarrierXlator["CarrierXlator"] 
    ProcessingTasks --> CostasRecoveryTask["CostasRecoveryTask"]
    ProcessingTasks --> PLLSyncTask["PLLSyncTask"]
    ProcessingTasks --> AGCTask["AGCTask"]
    ProcessingTasks --> LPFTask["LPFTask"]
    ProcessingTasks --> QuadDemodTask["QuadDemodTask"]
    ProcessingTasks --> DelayedConjTask["DelayedConjTask"]
    
    ProcessingTasks --> ProcessedData["m_processedData<br/>std::vector<SUCOMPLEX>"]
    ProcessedData --> DisplayData
    
    RealWaveform --> SelectionEvents["Selection Events"]
    ImagWaveform --> SelectionEvents
    SelectionEvents --> Measurements["refreshMeasures()"]
    SelectionEvents --> UIUpdates["refreshUi()"]
```

Sources: [Components/TimeWindow.cpp:1001-1024](), [Components/TimeWindow.cpp:964-998](), [Components/TimeWindow.cpp:593-625]()

## UI Components and Layout

The `TimeWindow` uses a dock-based layout with dual waveform displays and an extensive toolbox for analysis controls.

### Main UI Structure

```mermaid
flowchart TD
    MainWindow["QMainWindow<br/>TimeWindow"] --> CentralWidget["centralwidget"]
    MainWindow --> DockWidget["dockWidget<br/>Time tools"]
    MainWindow --> ToolBar["toolBar"]
    
    CentralWidget --> RealWaveform["realWaveform<br/>Waveform (In-Phase)"]
    CentralWidget --> ImagWaveform["imagWaveform<br/>Waveform (Quadrature)"]
    CentralWidget --> TaskProgress["taskProgressBar<br/>taskAbortButton<br/>taskStateLabel"]
    
    DockWidget --> ScrollArea["scrollArea"] 
    ScrollArea --> ConstellationFrame["Constellation Display<br/>+ Position Info"]
    ScrollArea --> ToolBox["toolBox<br/>MultiToolBox"]
    
    ToolBox --> MeasurementsPage["measurementsPage"]
    ToolBox --> PalettePage["page_2 (Palette and contrast)"]
    ToolBox --> CarrierSyncPage["carrierSyncPage"] 
    ToolBox --> TransformPage["transformPage"]
    ToolBox --> SamplingPage["samplingPage"]
    
    ToolBar --> SaveActions["actionSave<br/>actionSave_selection"]
    ToolBar --> ViewActions["actionShowWaveform<br/>actionShowEnvelope<br/>actionShowPhase"]
    ToolBar --> ZoomActions["actionZoom_selection<br/>actionResetZoom"]
```

Sources: [ui/TimeWindow.ui:4-142](), [ui/TimeWindow.ui:166-410](), [ui/TimeWindow.ui:441-457]()

### Toolbox Pages Organization

The `MultiToolBox` organizes analysis tools into functional categories:

| Page | Purpose | Key Controls |
|------|---------|--------------|
| `measurementsPage` | Signal measurements and statistics | Selection boundaries, periodic divisions, statistical values |
| Palette and contrast | Visual customization | `paletteCombo`, `offsetSlider`, `contrastSlider` |
| `carrierSyncPage` | Carrier recovery operations | AFC controls, manual sync, Costas/PLL recovery |
| `transformPage` | Signal transformations | LPF, AGC, delayed conjugate, cyclostationary analysis |
| `samplingPage` | Sampling and decision | Clock source selection, decision space, sampling intervals |

Sources: [ui/TimeWindow.ui:458-1237](), [ui/TimeWindow.ui:1238-1303](), [ui/TimeWindow.ui:1305-1663]()

## Signal Processing Pipeline

The time domain analysis implements a flexible signal processing pipeline using background tasks coordinated by the `CancellableController`.

### Task Processing Flow

```mermaid
flowchart TD
    UserAction["User Action<br/>(Button Click)"] --> GetRegion["getTransformRegion()"]
    GetRegion --> OrigData["const SUCOMPLEX* orig"]
    GetRegion --> DestData["SUCOMPLEX* dest<br/>(m_processedData)"]
    GetRegion --> Length["SUSCOUNT len"]
    
    OrigData --> CreateTask["Create Processing Task"]
    DestData --> CreateTask
    Length --> CreateTask
    
    CreateTask --> TaskController["m_taskController.process()"]
    TaskController --> BackgroundExecution["Background Task Execution"]
    
    BackgroundExecution --> ProgressSignals["progress(qreal, QString)"]
    BackgroundExecution --> DoneSignal["done()"]
    BackgroundExecution --> ErrorSignal["error(QString)"]
    
    DoneSignal --> UpdateDisplay["setDisplayData()<br/>m_processedData.data()"]
    UpdateDisplay --> RefreshUI["refreshUi()<br/>refreshMeasures()"]
    
    ProgressSignals --> UIFeedback["taskProgressBar<br/>taskStateLabel"]
```

Sources: [Components/TimeWindow.cpp:593-625](), [Components/TimeWindow.cpp:725-742](), [Components/TimeWindow.cpp:1547-1618]()

### Data Region Selection

The `getTransformRegion()` method handles data selection for processing operations:

```mermaid
flowchart TD
    GetTransformRegion["getTransformRegion(origin, destination, length, selection)"] --> ResizeProcessed["m_processedData.resize(getDisplayDataLength())"]
    
    ResizeProcessed --> CheckData["data == getData()?"]
    CheckData -->|Yes| CopyData["memcpy(dest, data, length * sizeof(SUCOMPLEX))"]
    CheckData -->|No| SkipCopy["Skip copy"]
    
    CopyData --> CheckSelection["selection && horizontalSelectionPresent?"]
    SkipCopy --> CheckSelection
    
    CheckSelection -->|Yes| SelectionRegion["selStart = getHorizontalSelectionStart()<br/>selEnd = getHorizontalSelectionEnd()<br/>origin = data + selStart<br/>destination = dest + selStart<br/>length = selEnd - selStart"]
    
    CheckSelection -->|No| FullRegion["origin = data<br/>destination = dest<br/>length = getDisplayDataLength()"]
    
    SelectionRegion --> ValidateLength["length == 0?"]
    FullRegion --> ValidateLength
    ValidateLength -->|Yes| UseFullRegion["Use full region as fallback"]
```

Sources: [Components/TimeWindow.cpp:593-625]()

## Transformation Operations

The system provides several signal transformation capabilities, each implemented as a background task.

### Available Transformations

```mermaid
flowchart LR
    TransformPage["Transform Page Controls"] --> LPF["Low-Pass Filter<br/>LPFTask"]
    TransformPage --> AGC["Automatic Gain Control<br/>AGCTask"] 
    TransformPage --> DCM["Delayed Conjugate Multiply<br/>DelayedConjTask"]
    TransformPage --> Cyclo["Cyclostationary Analysis<br/>DelayedConjTask(delay=1)"]
    TransformPage --> QuadDemod["Quadrature Demodulation<br/>QuadDemodTask"]
    
    LPF --> LPFParams["Bandwidth: lpfSpin<br/>Normalized: SU_ABS2NORM_FREQ()"]
    AGC --> AGCParams["Rate: agcRateSpin<br/>Tau: 1/rate<br/>Samples: τ * fs"]
    DCM --> DCMParams["Rate: dcmRateSpin<br/>Delay Samples: τ * fs"]
    
    LPFParams --> ProcessedData["m_processedData"]
    AGCParams --> ProcessedData
    DCMParams --> ProcessedData
    Cyclo --> ProcessedData
    QuadDemod --> ProcessedData
```

Sources: [Components/TimeWindow.cpp:2116-2148](), [Components/TimeWindow.cpp:2071-2113](), [Components/TimeWindow.cpp:2151-2194]()

### Transform Task Handlers

Each transformation operation follows a consistent pattern:

| Transform | Handler Method | Task Class | Key Parameters |
|-----------|---------------|------------|----------------|
| Low-pass filter | `onLPF()` | `LPFTask` | `ui->lpfSpin->value()` normalized to fs |
| AGC | `onAGC()` | `AGCTask` | `ui->agcRateSpin->value()` converted to tau |
| Delayed conjugate | `onDelayedConjugate()` | `DelayedConjTask` | `ui->dcmRateSpin->value()` as delay samples |
| Cyclostationary | `onCycloAnalysis()` | `DelayedConjTask` | Fixed delay of 1 sample |
| Quad demod | `onQuadDemod()` | `QuadDemodTask` | No parameters |

Sources: [Components/TimeWindow.cpp:99-160](), [Components/TimeWindow.cpp:2012-2068](), [Components/TimeWindow.cpp:2042-2068]()

## Carrier Recovery System

The carrier recovery system provides both automatic and manual frequency correction capabilities.

### Carrier Recovery Architecture

```mermaid
flowchart TD
    CarrierSync["Carrier Sync Page"] --> AFC["Automatic Frequency Correction"]
    CarrierSync --> Manual["Manual Frequency Correction"]
    CarrierSync --> Costas["Costas Loop Recovery"]
    CarrierSync --> PLL["PLL-based Recovery"]
    
    AFC --> GuessCarrier["guessCarrierButton<br/>onGuessCarrier()"]
    GuessCarrier --> CarrierDetector["CarrierDetector Task"]
    CarrierDetector --> AutoSync["Automatic CarrierXlator"]
    
    Manual --> SyncFreq["syncFreqSpin<br/>syncPhaseSpin"]
    Manual --> SyncButton["syncButton<br/>onSyncCarrier()"]
    SyncButton --> ManualXlator["Manual CarrierXlator"]
    
    Costas --> CostasParams["costasOrderCombo<br/>costasBwSpin<br/>costasArmBwSpin"]
    CostasParams --> CostasTask["CostasRecoveryTask"]
    
    PLL --> PLLParams["pllCutOffSpin"]
    PLLParams --> PLLTask["PLLSyncTask"]
    
    AutoSync --> UpdateFreq["Update syncFreqSpin"]
    ManualXlator --> DisplayUpdate["setDisplayData()"]
    CostasTask --> DisplayUpdate
    PLLTask --> DisplayUpdate
```

Sources: [Components/TimeWindow.cpp:1642-1662](), [Components/TimeWindow.cpp:1665-1685](), [Components/TimeWindow.cpp:1923-1978](), [Components/TimeWindow.cpp:1981-2010]()

### Automatic Frequency Correction

The AFC system uses a `CarrierDetector` task with configurable parameters:

```mermaid
flowchart TD
    AFCTrigger["onGuessCarrier()"] --> CheckSelection["horizontalSelectionPresent()?"]
    CheckSelection -->|Yes| GetSelectionData["selStart = getHorizontalSelectionStart()<br/>selEnd = getHorizontalSelectionEnd()<br/>data = getDisplayData() + selStart<br/>length = selEnd - selStart"]
    
    GetSelectionData --> CreateDetector["CarrierDetector(data, length, avgRel, dcRel)"]
    CreateDetector --> AFCParams["avgRel = averagerSlider / maximum<br/>dcRel = dcNotchSlider / maximum"]
    
    AFCParams --> ProcessTask["m_taskController.process('guessCarrier', cd)"]
    ProcessTask --> TaskDone["onTaskDone()"]
    
    TaskDone --> CheckTaskName["taskName == 'guessCarrier'?"]
    CheckTaskName -->|Yes| ExtractPeak["relFreq = SU_ANG2NORM_FREQ(cd->getPeak())"]
    ExtractPeak --> UpdateUI["syncFreqSpin->setValue(SU_NORM2ABS_FREQ(fs, relFreq))"]
    UpdateUI --> CreateXlator["CarrierXlator(orig, dest, len, relFreq, 0)"]
    CreateXlator --> TranslateCarrier["m_taskController.process('xlateCarrier', cx)"]
```

Sources: [Components/TimeWindow.cpp:1642-1662](), [Components/TimeWindow.cpp:1553-1575](), [Components/TimeWindow.cpp:1696-1716]()

## Sampling and Clock Recovery

The sampling system provides multiple clock recovery strategies and decision spaces for symbol timing recovery.

### Clock Source Options

```mermaid
flowchart TD
    ClockSource["Clock Source Selection<br/>clckSourceBtnGrp"] --> Selection["clkSelectionButton<br/>Sync to selection intervals"]
    ClockSource --> Manual["clkManualButton<br/>Manual symbol rate"]
    ClockSource --> Partition["clkPartitionButton<br/>Fixed interval partition"]
    ClockSource --> Gardner["clkGardnerButton<br/>Gardner clock recovery"]
    ClockSource --> ZeroCrossing["clkZcButton<br/>Zero-crossings"]
    
    Selection --> PeriodicDiv["periodicDivisionsSpin<br/>Selection subdivisions"]
    Manual --> BaudRate["baudSpin<br/>Manual symbol rate"]
    Partition --> NumSymbols["numSymSpin<br/>Number of symbols"]
    Gardner --> LoopGain["clkGardnerLoopGain<br/>Loop gain in dB"]
    ZeroCrossing --> ZCConfig["clkComponentCombo<br/>zeroPointSpin"]
    
    PeriodicDiv --> SamplingProps["populateSamplingProperties()"]
    BaudRate --> SamplingProps
    NumSymbols --> SamplingProps
    LoopGain --> SamplingProps
    ZCConfig --> SamplingProps
```

Sources: [Components/TimeWindow.cpp:628-702](), [ui/TimeWindow.ui:1976-2292](), [Components/TimeWindow.cpp:1887-1890]()

### Decision Space Configuration

The system supports multiple decision spaces for symbol sampling:

| Decision Space | Radio Button | Component Selection | Zero Point Control |
|----------------|--------------|-------------------|-------------------|
| Amplitude | `decAmplitudeButton` | `clkComponentCombo` (I/Q/Absolute) | `zeroPointSpin` enabled |
| Phase | `decPhaseButton` | N/A | N/A |
| Frequency | `decFrequencyButton` | N/A | N/A |

Sources: [ui/TimeWindow.ui:2294-2349](), [Components/TimeWindow.cpp:2240-2331]()

### Sampling Properties Population

The `populateSamplingProperties()` method configures sampling parameters based on UI state:

```mermaid
flowchart TD
    PopulateProps["populateSamplingProperties(SamplingProperties& prop)"] --> SetBasic["prop.fs = m_fs<br/>prop.loopGain = 0"]
    
    SetBasic --> CheckSync["Clock sync type?"]
    CheckSync --> Gardner["GARDNER:<br/>prop.sync = SamplingClockSync::GARDNER"]
    CheckSync --> ZeroCross["ZERO_CROSSING:<br/>prop.sync = SamplingClockSync::ZERO_CROSSING"] 
    CheckSync --> Manual["MANUAL:<br/>prop.sync = SamplingClockSync::MANUAL"]
    
    CheckSync --> CheckSpace["Decision space?"]
    CheckSpace --> Amplitude["AMPLITUDE:<br/>prop.space = SamplingSpace::AMPLITUDE<br/>prop.zeroCrossingAngle = component"]
    CheckSpace --> Phase["PHASE:<br/>prop.space = SamplingSpace::PHASE"]
    CheckSpace --> Frequency["FREQUENCY:<br/>prop.space = SamplingSpace::FREQUENCY"]
    
    CheckSpace --> CheckInterval["Sampling interval?"]
    CheckInterval --> Selection["intSelectionButton:<br/>Use selection bounds<br/>prop.data = getDisplayData() + start"]
    CheckInterval --> Full["intFullButton:<br/>Use full capture<br/>prop.data = getDisplayData()"]
    
    CheckInterval --> CheckRate["Rate calculation?"]
    CheckRate --> SelectionRate["clkSelectionButton:<br/>rate = divisions / seconds"]
    CheckRate --> ManualRate["clkManualButton:<br/>rate = baudSpin->value()"]
    CheckRate --> PartitionRate["clkPartitionButton:<br/>rate = symbols / seconds"]
```

Sources: [Components/TimeWindow.cpp:628-702]()

## Measurement and Analysis Features

The measurement system provides real-time statistical analysis of signal data and selections.

### Measurement Categories

```mermaid
flowchart TD
    Measurements["refreshMeasures()"] --> BasicStats["Basic Statistics"]
    Measurements --> SelectionStats["Selection Statistics"] 
    Measurements --> FrequencyCalc["Frequency Calculations"]
    
    BasicStats --> GlobalMeasures["getDataMin()<br/>getDataMax()<br/>getDataMean()<br/>getDataRMS()"]
    
    SelectionStats --> SelectionBounds["selStart = getHorizontalSelectionStart()<br/>selEnd = getHorizontalSelectionEnd()"]
    SelectionBounds --> SelectionCalc["computeLimits(selStart, selEnd, limits)<br/>limits.mean, limits.min, limits.max, limits.envelope"]
    
    SelectionCalc --> PeriodCalc["period = (selEnd - selStart) / divisions * deltaT<br/>baud = 1 / period"]
    
    FrequencyCalc --> DopplerCalc["omegaAccum += SU_C_ARG(data[i] * SU_C_CONJ(data[i-1]))<br/>normFreq = SU_ANG2NORM_FREQ(omegaAccum / count)<br/>doppler = SPEED_OF_LIGHT * (freq - ifFreq) / centerFreq"]
    
    GlobalMeasures --> UIUpdate["Update measurement labels"]
    SelectionCalc --> UIUpdate
    PeriodCalc --> UIUpdate  
    DopplerCalc --> UIUpdate
```

Sources: [Components/TimeWindow.cpp:817-944](), [Components/TimeWindow.cpp:1182-1307]()

### Real-time Hover Analysis

The hover analysis system provides instant feedback during waveform exploration:

| Measurement | Calculation | Display Label |
|-------------|-------------|---------------|
| Position | `samp = ui->realWaveform->t2samp(time)` | `positionLabel` |
| I/Q Values | `val = (1-t) * data[iSamp] + t * data[iSamp+1]` | `iLabel`, `qLabel` |
| Magnitude/Phase | `SU_C_ABS(val)`, `SU_C_ARG(val) * 180/π` | `magPhaseLabel` |
| Frequency shift | `SU_ANG2NORM_FREQ(omegaAccum/count)` | `freqShiftLabel` |
| Doppler shift | `-SPEED_OF_LIGHT * (freq - ifFreq) / centerFreq` | `dopplerShiftLabel` |

Sources: [Components/TimeWindow.cpp:1182-1307]()

## User Interaction Patterns

The `TimeWindow` implements coordinated interaction patterns across dual waveform displays and supports advanced selection refinement.

### Selection Synchronization

```mermaid
flowchart TD
    SelectionEvent["onHSelection(min, max)"] --> CheckAdjusting["m_adjusting?"]
    CheckAdjusting -->|No| SetAdjusting["m_adjusting = true"]
    CheckAdjusting -->|Yes| Return["Return early"]
    
    SetAdjusting --> IdentifySource["sender() == realWaveform?"]
    IdentifySource -->|Yes| SyncToImag["imagWaveform->selectHorizontal(min, max)"]
    IdentifySource -->|No| SyncToReal["realWaveform->selectHorizontal(min, max)"]
    
    SyncToImag --> RefreshAll["refreshUi()<br/>refreshMeasures()"]
    SyncToReal --> RefreshAll
    RefreshAll --> ClearAdjusting["m_adjusting = false"]
```

Sources: [Components/TimeWindow.cpp:1148-1173](), [Components/TimeWindow.cpp:1122-1139]()

### Fine-tune Selection Controls

The fine-tune system allows precise selection boundary adjustment:

```mermaid
flowchart TD
    FineTune["onFineTuneSelectionClicked()"] --> GetCurrent["newSelStart = getHorizontalSelectionStart()<br/>newSelEnd = getHorizontalSelectionEnd()"]
    
    GetCurrent --> CalcDelta["delta = (newSelEnd - newSelStart) / periodicDivisionsSpin"]
    
    CalcDelta --> CheckButtons["Check button pressed"]
    CheckButtons --> StartButtons["selStartIncDeltaTButton: newSelStart += delta<br/>selStartIncSampleButton: ++newSelStart<br/>selStartDecDeltaTButton: newSelStart -= delta<br/>selStartDecSampleButton: --newSelStart"]
    
    CheckButtons --> EndButtons["selEndIncDeltaTButton: newSelEnd += delta<br/>selEndIncSampleButton: ++newSelEnd<br/>selEndDecDeltaTButton: newSelEnd -= delta<br/>selEndDecSampleButton: --newSelEnd"]
    
    StartButtons --> LockCheck["lockButton->isChecked()?"]
    EndButtons --> LockCheck
    LockCheck -->|Yes| ApplyBoth["Apply to both start and end"]
    LockCheck -->|No| ApplySingle["Apply to single boundary"]
    
    ApplyBoth --> UpdateBoth["Update both waveforms"]
    ApplySingle --> UpdateBoth
```

Sources: [Components/TimeWindow.cpp:1846-1884](), [Components/TimeWindow.cpp:47-96](), [Components/TimeWindow.cpp:825-843]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Default/Audio/AudioProcessor.cpp](Default/Audio/AudioProcessor.cpp)
- [Default/Audio/AudioProcessor.h](Default/Audio/AudioProcessor.h)
- [Default/Audio/AudioWidget.cpp](Default/Audio/AudioWidget.cpp)
- [Default/Audio/AudioWidget.h](Default/Audio/AudioWidget.h)
- [Default/Audio/AudioWidget.ui](Default/Audio/AudioWidget.ui)
- [Suscan/AnalyzerRequestTracker.cpp](Suscan/AnalyzerRequestTracker.cpp)
- [include/Suscan/AnalyzerRequestTracker.h](include/Suscan/AnalyzerRequestTracker.h)

</details>



This page covers SigDigger's audio processing system, which provides real-time audio demodulation, playback, and recording capabilities. The audio system enables users to listen to demodulated signals in real-time and record them to audio files. For spectrum analysis functionality, see [Spectrum Analysis](#4.2). For signal inspection tools, see [Inspection System](#4.5).

## Architecture Overview

The audio processing system is built around two primary components: `AudioWidget` for user interface controls and `AudioProcessor` for signal processing. The system integrates with the Suscan analyzer to create audio inspectors that demodulate baseband signals into audio samples.

```mermaid
graph TB
    subgraph "Audio System Components"
        AudioWidget["AudioWidget<br/>UI Controls"]
        AudioProcessor["AudioProcessor<br/>Signal Processing"]
        AudioPlayback["AudioPlayback<br/>Real-time Playback"]
        AudioFileSaver["AudioFileSaver<br/>Recording to Disk"]
    end
    
    subgraph "Integration Points"
        UIMediator["UIMediator<br/>Application Coordinator"]
        MainSpectrum["MainSpectrum<br/>Frequency Display"]
        Analyzer["Suscan::Analyzer<br/>Signal Processing"]
        RequestTracker["AnalyzerRequestTracker<br/>Async Request Management"]
    end
    
    AudioWidget --> AudioProcessor
    AudioProcessor --> AudioPlayback
    AudioProcessor --> AudioFileSaver
    AudioProcessor --> RequestTracker
    AudioProcessor --> Analyzer
    AudioWidget --> UIMediator
    AudioWidget --> MainSpectrum
    RequestTracker --> Analyzer
```

**Audio Processing Flow**

Sources: [Default/Audio/AudioWidget.h:19-207](), [Default/Audio/AudioProcessor.h:19-154]()

## Core Components

### AudioWidget

The `AudioWidget` class provides the primary user interface for audio processing controls. It manages demodulation settings, volume controls, recording functionality, and Doppler correction.

```mermaid
graph LR
    subgraph "AudioWidget UI Controls"
        DemodCombo["demodCombo<br/>Demodulation Type"]
        SampleRateCombo["sampleRateCombo<br/>Audio Sample Rate"]
        VolumeSlider["volumeSlider<br/>Audio Volume"]
        CutoffSlider["cutoffSlider<br/>Audio Filter Cutoff"]
        RecordButton["recordStartStopButton<br/>Recording Control"]
        SqlButton["sqlButton<br/>Squelch Control"]
    end
    
    subgraph "Audio Processing State"
        Config["AudioWidgetConfig<br/>Persistent Settings"]
        Processor["AudioProcessor<br/>Signal Processing"]
    end
    
    DemodCombo --> Processor
    SampleRateCombo --> Processor
    VolumeSlider --> Processor
    CutoffSlider --> Processor
    RecordButton --> Processor
    SqlButton --> Processor
    Config --> AudioWidget
```

**Key UI Elements**

| Control | Purpose | Configuration Field |
|---------|---------|-------------------|
| `demodCombo` | Select demodulation type (AM/FM/USB/LSB/RAW) | `AudioWidgetConfig::demod` |
| `sampleRateCombo` | Set audio sample rate | `AudioWidgetConfig::rate` |
| `volumeSlider` | Control audio volume | `AudioWidgetConfig::volume` |
| `cutoffSlider` | Set audio filter cutoff frequency | `AudioWidgetConfig::cutOff` |
| `sqlButton` | Enable/disable squelch | `AudioWidgetConfig::squelch` |

Sources: [Default/Audio/AudioWidget.h:36-61](), [Default/Audio/AudioWidget.ui:1-480]()

### AudioProcessor

The `AudioProcessor` class manages the actual signal processing pipeline. It interfaces with the Suscan analyzer to create audio inspectors and handles both real-time playback and recording.

```mermaid
graph TB
    subgraph "AudioProcessor State Management"
        Enabled["m_enabled<br/>Processing Active"]
        Demod["m_demod<br/>Demodulation Type"]
        SampleRate["m_sampleRate<br/>Audio Sample Rate"]
        Volume["m_volume<br/>Audio Volume"]
    end
    
    subgraph "Inspector Management"
        Handle["m_audioInspHandle<br/>Inspector Handle"]
        InspId["m_audioInspId<br/>Inspector ID"]
        Tracker["m_tracker<br/>Request Tracker"]
    end
    
    subgraph "Audio Output"
        Playback["m_playBack<br/>AudioPlayback"]
        FileSaver["m_audioFileSaver<br/>AudioFileSaver"]
    end
    
    Enabled --> Handle
    Demod --> InspId
    SampleRate --> Playback
    Volume --> Playback
    Handle --> Tracker
    InspId --> FileSaver
```

**Audio Processing States**

The processor maintains several key states:

- `m_enabled`: Whether audio processing is active
- `m_opened`: Whether the audio inspector is successfully opened
- `m_opening`: Whether an inspector open request is pending
- `m_audioInspectorOpened`: Whether the inspector is ready for configuration

Sources: [Default/Audio/AudioProcessor.h:38-81](), [Default/Audio/AudioProcessor.cpp:50-61]()

## Audio Processing Pipeline

The audio processing pipeline converts baseband signals into demodulated audio through several stages:

```mermaid
flowchart TD
    subgraph "Signal Flow"
        Baseband["Baseband Samples<br/>from Analyzer"]
        Inspector["Audio Inspector<br/>in Suscan"]
        Demod["Demodulation<br/>(AM/FM/USB/LSB/RAW)"]
        Filter["Audio Filter<br/>Cutoff Frequency"]
        AGC["Automatic Gain Control<br/>Optional"]
        Squelch["Squelch Gate<br/>Optional"]
        AudioSamples["Demodulated Audio<br/>SUCOMPLEX samples"]
    end
    
    subgraph "Output Routing"
        Playback["AudioPlayback<br/>Real-time Output"]
        Recording["AudioFileSaver<br/>File Recording"]
    end
    
    Baseband --> Inspector
    Inspector --> Demod
    Demod --> Filter
    Filter --> AGC
    AGC --> Squelch
    Squelch --> AudioSamples
    AudioSamples --> Playback
    AudioSamples --> Recording
```

**Opening Audio Inspector**

The audio processing pipeline begins when `AudioProcessor::openAudio()` is called:

1. **Device Assertion**: Verify audio playback device is available via `assertAudioDevice()`
2. **Channel Configuration**: Set up the audio channel parameters (bandwidth, frequency, etc.)
3. **Async Request**: Use `AnalyzerRequestTracker` to request inspector opening
4. **Inspector Setup**: Configure demodulation parameters when inspector opens
5. **Sample Flow**: Begin receiving demodulated samples via `onInspectorSamples()`

Sources: [Default/Audio/AudioProcessor.cpp:94-169](), [Default/Audio/AudioProcessor.cpp:633-691]()

## Demodulation Types

SigDigger supports five demodulation modes defined in the `AudioDemod` enum:

| Mode | Description | Typical Use Cases |
|------|-------------|-------------------|
| `AM` | Amplitude Modulation | AM radio, aircraft communications |
| `FM` | Frequency Modulation | FM radio, some digital modes |
| `USB` | Upper Sideband | Ham radio, voice communications |
| `LSB` | Lower Sideband | Ham radio, voice communications |
| `RAW` | Raw I/Q | Digital signal analysis |

**Demodulation Configuration**

When demodulation type changes, several parameters are updated:

- **Frequency Offset**: USB/LSB modes apply frequency offsets via `calcTrueLoFreq()`
- **Bandwidth Calculation**: USB/LSB use half bandwidth via `calcTrueBandwidth()`
- **Squelch Settings**: Different squelch level ranges for different modes
- **Filter Skewness**: Spectrum display shows appropriate filter shape

Sources: [Default/Audio/AudioWidget.cpp:389-436](), [Default/Audio/AudioProcessor.cpp:200-228]()

## Recording Functionality

The audio recording system allows users to save demodulated audio to WAV files on disk.

```mermaid
graph LR
    subgraph "Recording Controls"
        RecordButton["recordStartStopButton<br/>Start/Stop Recording"]
        SavePath["savePath<br/>Output Directory"]
        BrowseButton["saveButton<br/>Browse Directory"]
    end
    
    subgraph "Recording State"
        FileSaver["AudioFileSaver<br/>Background Thread"]
        FileParams["AudioFileParams<br/>Sample Rate, Frequency"]
        DiskUsage["diskUsageProgress<br/>Storage Monitor"]
    end
    
    RecordButton --> FileSaver
    SavePath --> FileParams
    BrowseButton --> SavePath
    FileSaver --> DiskUsage
```

**Recording Workflow**

1. **Start Recording**: `AudioProcessor::startRecording()` creates an `AudioFileSaver` instance
2. **Parameter Setup**: Configure sample rate, frequency, and modulation type
3. **Sample Writing**: Audio samples are written to disk via `AudioFileSaver::write()`
4. **Disk Monitoring**: Track disk usage and storage capacity
5. **Stop Recording**: Clean up resources and finalize audio file

**Automatic Filename Generation**

Audio files are automatically named based on timestamp, frequency, and modulation type. The recording system monitors disk usage and can stop recording if storage becomes full.

Sources: [Default/Audio/AudioProcessor.cpp:600-631](), [Default/Audio/AudioWidget.cpp:1088-1104]()

## Doppler Correction

SigDigger includes sophisticated Doppler correction for satellite tracking, accessible through the "Doppler settings" button.

```mermaid
graph TB
    subgraph "Doppler Correction System"
        FCDialog["FrequencyCorrectionDialog<br/>Satellite Tracking UI"]
        Orbit["Suscan::Orbit<br/>Orbital Parameters"]
        TLE["TLE Data<br/>Two-Line Elements"]
        QTH["Receiver Location<br/>Ground Station Position"]
    end
    
    subgraph "Correction Application"
        Inspector["Audio Inspector<br/>Frequency Correction"]
        NamedChannel["Named Channel<br/>Visual Indicator"]
        CorrectionLabel["correctionLabel<br/>Real-time Offset"]
    end
    
    FCDialog --> Orbit
    TLE --> Orbit
    QTH --> Orbit
    Orbit --> Inspector
    Inspector --> NamedChannel
    Inspector --> CorrectionLabel
```

**Doppler Correction Features**

- **Satellite Database**: Built-in satellite catalog with TLE data
- **Real-time Tracking**: Continuous frequency correction based on orbital position
- **Visual Feedback**: Shows correction offset in Hz on the UI
- **Channel Marking**: Displays corrected frequency as a named channel on spectrum

The correction system requires a valid receiver location (QTH) to calculate Doppler shifts accurately.

Sources: [Default/Audio/AudioWidget.cpp:1118-1152](), [Default/Audio/AudioWidget.cpp:695-754]()

## Configuration Management

Audio settings are persisted through the `AudioWidgetConfig` class, which handles serialization of all audio-related preferences.

**Persistent Configuration Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `enabled` | `bool` | Audio processing enabled state |
| `demod` | `string` | Selected demodulation type |
| `rate` | `unsigned int` | Audio sample rate |
| `cutOff` | `SUFLOAT` | Audio filter cutoff frequency |
| `volume` | `SUFLOAT` | Audio volume level |
| `squelch` | `bool` | Squelch enabled state |
| `tleCorrection` | `bool` | Doppler correction enabled |

The configuration system automatically saves and restores these settings across application sessions.

Sources: [Default/Audio/AudioWidget.h:36-61](), [Default/Audio/AudioWidget.cpp:67-113]()

---

# Page: Inspection System

# Inspection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Components/RMSViewTab.cpp](Components/RMSViewTab.cpp)
- [Default/GenericInspector/GenericInspector.h](Default/GenericInspector/GenericInspector.h)
- [Default/GenericInspector/WaveformTab.cpp](Default/GenericInspector/WaveformTab.cpp)
- [Default/Inspection/InspToolWidget.cpp](Default/Inspection/InspToolWidget.cpp)
- [Default/Inspection/InspToolWidget.h](Default/Inspection/InspToolWidget.h)
- [Default/Inspection/InspToolWidget.ui](Default/Inspection/InspToolWidget.ui)
- [Default/RMSInspector/RMSInspector.cpp](Default/RMSInspector/RMSInspector.cpp)
- [Default/RMSInspector/RMSInspector.h](Default/RMSInspector/RMSInspector.h)
- [Default/RMSInspector/RMSInspector.ui](Default/RMSInspector/RMSInspector.ui)
- [Default/RMSInspector/RMSInspectorFactory.cpp](Default/RMSInspector/RMSInspectorFactory.cpp)
- [Default/RMSInspector/RMSInspectorFactory.h](Default/RMSInspector/RMSInspectorFactory.h)
- [Default/Registration.cpp](Default/Registration.cpp)
- [UIComponent/InspectionWidgetFactory.cpp](UIComponent/InspectionWidgetFactory.cpp)
- [UIMediator/InspectorMediator.cpp](UIMediator/InspectorMediator.cpp)
- [include/InspectionWidgetFactory.h](include/InspectionWidgetFactory.h)
- [include/RMSViewTab.h](include/RMSViewTab.h)
- [ui/RMSViewTab.ui](ui/RMSViewTab.ui)

</details>



## Purpose and Scope

The Inspection System provides specialized signal analysis tools that operate on individual channels within SigDigger. It enables users to create dedicated inspector instances that process and visualize signal data in real-time, including power measurements, digital demodulation, and raw signal capture. The system supports multiple inspector types through a factory pattern and integrates with the Suscan analyzer for signal processing.

For information about the broader signal processing pipeline, see [Signal Processing Pipeline](#3.3). For UI coordination and mediation, see [UI System and Mediation](#3.2).

## Architecture Overview

The Inspection System follows a factory-based architecture where different inspector types are created through specialized factories and managed by the UIMediator.

```mermaid
graph TB
    subgraph "Factory Registration"
        Registration["Default/Registration.cpp"] --> Singleton["Suscan::Singleton"]
        Registration --> GenericFactory["GenericInspectorFactory"]
        Registration --> RMSFactory["RMSInspectorFactory"]
    end
    
    subgraph "Inspector Creation"
        InspToolWidget["InspToolWidget"] --> UIMediator["UIMediator"]
        UIMediator --> RequestTracker["AnalyzerRequestTracker"]
        RequestTracker --> Analyzer["Suscan::Analyzer"]
        Analyzer --> InspectorMessage["Inspector Messages"]
    end
    
    subgraph "Inspector Types"
        GenericInspector["GenericInspector"]
        RMSInspector["RMSInspector"]
        InspectionWidget["InspectionWidget<br/>(Base Class)"]
        
        GenericInspector --> InspectionWidget
        RMSInspector --> InspectionWidget
    end
    
    subgraph "UI Components"
        RMSViewTab["RMSViewTab"]
        InspectorUI["InspectorUI"]
        
        RMSInspector --> RMSViewTab
        GenericInspector --> InspectorUI
    end
    
    GenericFactory --> GenericInspector
    RMSFactory --> RMSInspector
    InspToolWidget --> GenericFactory
    InspToolWidget --> RMSFactory
```

**Sources:** [Default/Registration.cpp:57-58](), [UIMediator/InspectorMediator.cpp:84-116](), [UIComponent/InspectionWidgetFactory.cpp:58-75]()

## Factory System and Inspector Types

The system supports multiple inspector types through a factory pattern. Each inspector type is designed for specific signal analysis tasks.

```mermaid
graph TB
    subgraph "Factory Base Classes"
        InspectionWidgetFactory["InspectionWidgetFactory"]
        TabWidgetFactory["TabWidgetFactory"]
        
        InspectionWidgetFactory --> TabWidgetFactory
    end
    
    subgraph "Concrete Factories"
        GenericInspectorFactory["GenericInspectorFactory<br/>worksWith: ask, psk, fsk, audio"]
        RMSInspectorFactory["RMSInspectorFactory<br/>worksWith: raw, power"]
        
        GenericInspectorFactory --> InspectionWidgetFactory
        RMSInspectorFactory --> InspectionWidgetFactory
    end
    
    subgraph "Inspector Classes"
        GenericInspector["GenericInspector<br/>- Digital demodulation<br/>- Spectrum analysis<br/>- Symbol processing"]
        RMSInspector["RMSInspector<br/>- Power measurements<br/>- Time-series logging<br/>- Integration control"]
        
        GenericInspectorFactory --> GenericInspector
        RMSInspectorFactory --> RMSInspector
    end
    
    subgraph "Inspector Selection UI"
        InspToolWidget["InspToolWidget"]
        RadioButtons["pskRadio, fskRadio<br/>askRadio, audioRadio<br/>rawRadio, powerRadio"]
        InspectorCombo["inspectorCombo"]
        
        InspToolWidget --> RadioButtons
        InspToolWidget --> InspectorCombo
    end
```

**Sources:** [UIComponent/InspectionWidgetFactory.cpp:272-276](), [Default/RMSInspector/RMSInspectorFactory.cpp:43-46](), [Default/Inspection/InspToolWidget.cpp:385-401]()

| Inspector Type | Factory | Supported Classes | Primary Use Case |
|---|---|---|---|
| GenericInspector | `GenericInspectorFactory` | ask, psk, fsk, audio | Digital demodulation and symbol analysis |
| RMSInspector | `RMSInspectorFactory` | raw, power | Power measurements and time-series logging |

## Inspector Lifecycle and Management

The inspection system follows a specific lifecycle for creating, attaching, and managing inspector instances.

```mermaid
sequenceDiagram
    participant User
    participant InspToolWidget
    participant UIMediator
    participant RequestTracker
    participant Analyzer
    participant Inspector
    
    User->>InspToolWidget: "Select inspector type & click Open"
    InspToolWidget->>UIMediator: "openInspectorTab(factory, class, channel)"
    UIMediator->>RequestTracker: "requestOpen(inspClass, channel, factory)"
    RequestTracker->>Analyzer: "openInspector(request)"
    
    Analyzer-->>RequestTracker: "Inspector opened"
    RequestTracker-->>UIMediator: "onOpened(request)"
    UIMediator->>UIMediator: "Create InspectionWidget via factory"
    UIMediator->>Inspector: "attachAnalyzer(analyzer)"
    UIMediator->>Inspector: "setColorConfig(colors)"
    UIMediator->>UIMediator: "addTabWidget(inspector)"
    
    loop "During Operation"
        Analyzer-->>Inspector: "inspectorMessage(msg)"
        Analyzer-->>Inspector: "samplesMessage(msg)"
    end
    
    User->>Inspector: "Close inspector"
    Inspector->>Analyzer: "closeInspector(handle)"
    Inspector->>UIMediator: "detachInspectionWidget(this)"
```

**Sources:** [UIMediator/InspectorMediator.cpp:84-116](), [UIMediator/InspectorMediator.cpp:165-191](), [UIComponent/InspectionWidgetFactory.cpp:143-188]()

## RMS Inspector Deep Dive

The RMS Inspector provides comprehensive power measurement capabilities with time-series visualization and data logging features.

```mermaid
graph TB
    subgraph "RMSInspector Components"
        RMSInspector["RMSInspector"]
        RMSViewTab["RMSViewTab"]
        RMSInspectorConfig["RMSInspectorConfig"]
        
        RMSInspector --> RMSViewTab
        RMSInspector --> RMSInspectorConfig
    end
    
    subgraph "Data Processing"
        SamplesMessage["SamplesMessage"]
        IntegrationLogic["integrateMeasure()<br/>Kahan summation<br/>Power averaging"]
        TimeSeriesData["std::vector<SUCOMPLEX> data"]
        
        SamplesMessage --> IntegrationLogic
        IntegrationLogic --> TimeSeriesData
    end
    
    subgraph "Visualization"
        Waveform["Waveform Widget"]
        TimeScale["Time Scale Control<br/>- Elapsed time<br/>- Source time<br/>- Custom time"]
        DisplayModes["Display Modes<br/>- Linear/dB scale<br/>- Auto-fit/scroll"]
        
        TimeSeriesData --> Waveform
        RMSViewTab --> TimeScale
        RMSViewTab --> DisplayModes
    end
    
    subgraph "Data Logging"
        DataSaver["suscli_datasaver"]
        LogFormats["CSV, MAT5, MATLAB<br/>TCP forwarding"]
        ConfigUI["Directory selection<br/>Format configuration"]
        
        RMSInspector --> DataSaver
        DataSaver --> LogFormats
        RMSInspector --> ConfigUI
    end
```

**Sources:** [Default/RMSInspector/RMSInspector.cpp:255-324](), [Components/RMSViewTab.cpp:258-291](), [Default/RMSInspector/RMSInspector.cpp:197-212]()

### RMS Inspector Configuration

The RMS Inspector supports extensive configuration for measurement and display parameters:

| Parameter | Type | Purpose |
|---|---|---|
| `integrationTime` | float | Time window for power averaging |
| `dBscale` | bool | Display in logarithmic (dB) scale |
| `autoFit` | bool | Auto-fit vertical scale to data |
| `timeAxisType` | int | Time scale display mode |
| `logData` | bool | Enable external data logging |
| `logFormat` | string | Output format (csv, mat5, matlab, tcp) |

**Sources:** [Default/RMSInspector/RMSInspector.h:46-62]()

## Data Flow and Integration

The inspection system integrates with the Suscan analyzer through a message-based architecture.

```mermaid
graph LR
    subgraph "Signal Source"
        SDRHardware["SDR Hardware"]
        SignalFiles["Signal Files"]
    end
    
    subgraph "Suscan Analysis"
        Analyzer["Suscan::Analyzer"]
        Inspector["Inspector Instance"]
        
        Analyzer --> Inspector
    end
    
    subgraph "Message Types"
        InspectorMessage["InspectorMessage<br/>- Spectrum data<br/>- Status updates"]
        SamplesMessage["SamplesMessage<br/>- Raw samples<br/>- Processed data"]
        
        Inspector --> InspectorMessage
        Inspector --> SamplesMessage
    end
    
    subgraph "UI Processing"
        InspectionWidget["InspectionWidget"]
        SpectrumDisplay["Spectrum Display"]
        TimeSeriesDisplay["Time Series Display"]
        
        InspectorMessage --> InspectionWidget
        SamplesMessage --> InspectionWidget
        InspectionWidget --> SpectrumDisplay
        InspectionWidget --> TimeSeriesDisplay
    end
    
    SDRHardware --> Analyzer
    SignalFiles --> Analyzer
```

**Sources:** [UIMediator/InspectorMediator.cpp:143-163](), [Default/RMSInspector/RMSInspector.cpp:501-535](), [Default/RMSInspector/RMSInspector.cpp:537-565]()

### Message Processing Flow

1. **Inspector Messages**: Handle spectrum data and configuration updates via `inspectorMessage()`
2. **Sample Messages**: Process raw or processed sample data via `samplesMessage()`
3. **Integration**: For RMS inspectors, samples are integrated using Kahan summation for numerical stability
4. **Display Update**: Processed data is fed to visualization widgets for real-time display

**Sources:** [Default/RMSInspector/RMSInspector.cpp:258-291](), [Components/RMSViewTab.cpp:127-173]()

## Inspector Tool Widget

The `InspToolWidget` provides the primary interface for creating and configuring inspectors.

```mermaid
graph TB
    subgraph "Inspector Selection"
        InspectorRadios["Inspector Type Selection<br/>- PSK/FSK/ASK (Digital)<br/>- Audio demodulator<br/>- Raw pass-through<br/>- Power meter"]
        InspectorCombo["Inspector Factory Combo<br/>Dynamically populated based on type"]
        
        InspectorRadios --> InspectorCombo
    end
    
    subgraph "Channel Configuration"
        FreqSpinBox["frequencySpinBox<br/>Center frequency offset"]
        BandwidthSpin["bandwidthSpin<br/>Channel bandwidth"]
        PreciseCheck["preciseCheck<br/>Precise channel centering"]
    end
    
    subgraph "Deferred Inspection"
        CaptureButton["captureButton<br/>Manual capture"]
        AutoSquelchButton["autoSquelchButton<br/>Automatic triggering"]
        TriggerSNR["triggerSpin<br/>SNR threshold"]
        HangTime["hangTimeSpin<br/>Hang time after trigger"]
    end
    
    subgraph "Actions"
        OpenInspector["openInspectorButton<br/>Create inspector instance"]
        TimeWindow["TimeWindow<br/>Deferred analysis display"]
    end
    
    InspectorCombo --> OpenInspector
    FreqSpinBox --> OpenInspector
    BandwidthSpin --> OpenInspector
    AutoSquelchButton --> TimeWindow
    CaptureButton --> TimeWindow
```

**Sources:** [Default/Inspection/InspToolWidget.cpp:155-276](), [Default/Inspection/InspToolWidget.cpp:594-629](), [Default/Inspection/InspToolWidget.cpp:719-732]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings/ProfileConfigTab.cpp](Settings/ProfileConfigTab.cpp)
- [Suscan/Source.cpp](Suscan/Source.cpp)
- [include/ConfigDialog.h](include/ConfigDialog.h)
- [include/ProfileConfigTab.h](include/ProfileConfigTab.h)
- [include/Suscan/Source.h](include/Suscan/Source.h)
- [ui/Config.ui](ui/Config.ui)
- [ui/LocationConfigTab.ui](ui/LocationConfigTab.ui)
- [ui/ProfileConfigTab.ui](ui/ProfileConfigTab.ui)

</details>



This document covers SigDigger's configuration management system, including the main configuration dialog interface, profile management, source configuration, and settings persistence. The system provides a tabbed interface for configuring signal sources, analyzer parameters, UI preferences, and other application settings.

For information about the application lifecycle and initialization, see [Application Structure and Lifecycle](#3.1). For details about the plugin system that creates configurable widgets, see [Plugin and Factory System](#3.4).

## Configuration Architecture Overview

SigDigger's configuration system is built around a hierarchical structure with the main `ConfigDialog` containing multiple specialized configuration tabs. The system handles both UI state management and persistent storage of settings through the Suscan library.

```mermaid
graph TB
    ConfigDialog["ConfigDialog"] --> ProfileTab["ProfileConfigTab"]
    ConfigDialog --> ColorTab["ColorConfigTab"] 
    ConfigDialog --> AudioTab["AudioConfigTab"]
    ConfigDialog --> GuiTab["GuiConfigTab"]
    ConfigDialog --> LocationTab["LocationConfigTab"]
    ConfigDialog --> TLETab["TLESourceTab"]
    ConfigDialog --> RemoteTab["RemoteControlTab"]
    
    ProfileTab --> SourceConfig["Source::Config"]
    SourceConfig --> DeviceSpec["DeviceSpec"]
    SourceConfig --> AnalyzerParams["AnalyzerParams"]
    
    ConfigDialog --> Singleton["Suscan::Singleton"]
    Singleton --> ConfigContext["ConfigContext"]
    ConfigContext --> SuscanObject["Suscan::Object"]
    
    ProfileTab --> SourceWidgets["SourceConfigWidget instances"]
    SourceWidgets --> WidgetFactories["SourceConfigWidgetFactory"]
    
    style ConfigDialog fill:#ff9999
    style ProfileTab fill:#99ccff
    style Singleton fill:#ffcc99
```

Sources: [include/ConfigDialog.h:46-113](), [Settings/ProfileConfigTab.cpp:46-53](), [include/Suscan/Source.h:47-136]()

## Main Configuration Dialog System

The `ConfigDialog` class serves as the central hub for all configuration management, implementing a tab-based interface where each tab handles a specific category of settings.

### Dialog Structure and Lifecycle

The configuration dialog manages multiple `ConfigTab` instances, each responsible for a specific configuration domain:

```mermaid
graph LR
    UIMediator["UIMediator"] --> ConfigDialog["ConfigDialog"]
    ConfigDialog --> TabWidget["QTabWidget"]
    
    TabWidget --> ProfileConfigTab["ProfileConfigTab<br/>'Source'"]
    TabWidget --> ColorConfigTab["ColorConfigTab<br/>'Colors'"] 
    TabWidget --> AudioConfigTab["AudioConfigTab<br/>'Audio'"]
    TabWidget --> GuiConfigTab["GuiConfigTab<br/>'GUI'"]
    TabWidget --> LocationConfigTab["LocationConfigTab<br/>'Location'"]
    TabWidget --> TLESourceTab["TLESourceTab<br/>'TLE Sources'"]
    TabWidget --> RemoteControlTab["RemoteControlTab<br/>'Remote Control'"]
    
    ConfigDialog --> "accepted signal" --> "onAccepted()"
    ConfigDialog --> "changed signals" --> "onTabConfigChanged()"
```

The dialog lifecycle follows this pattern:

| Phase | Method | Description |
|-------|--------|-------------|
| Initialization | `ConfigDialog()` | Creates tabs and connects signals |
| Configuration | `setProfile()`, `setColors()`, etc. | Loads current settings into tabs |
| User Interaction | Tab-specific slots | Users modify settings in individual tabs |
| Validation | `hasChanged()`, `shouldRestart()` | Checks if changes require application restart |
| Persistence | `onAccepted()` | Saves all tab configurations when dialog is accepted |

Sources: [include/ConfigDialog.h:69-112](), [ui/Config.ui:3-98]()

### Configuration Tab Interface

All configuration tabs inherit from the `ConfigTab` base class, which defines the standard interface for configuration management:

```mermaid
classDiagram
    class ConfigTab {
        +save() void
        +hasChanged() bool
        +changed() signal
    }
    
    class ProfileConfigTab {
        -m_profile Source::Config
        -m_modified bool
        -m_needsRestart bool
        +setProfile(Source::Config) void
        +getProfile() Source::Config
        +shouldRestart() bool
        +configChanged(bool restart) void
    }
    
    class ColorConfigTab {
        +setColors(ColorConfig) void
        +getColors() ColorConfig
    }
    
    class AudioConfigTab {
        +setAudioConfig(AudioConfig) void
        +getAudioConfig() AudioConfig
    }
    
    ConfigTab <|-- ProfileConfigTab
    ConfigTab <|-- ColorConfigTab
    ConfigTab <|-- AudioConfigTab
    ConfigTab <|-- GuiConfigTab
    ConfigTab <|-- LocationConfigTab
```

Sources: [include/ProfileConfigTab.h:46-134](), [Settings/ProfileConfigTab.cpp:46-53]()

## Profile Configuration Management

The `ProfileConfigTab` is the most complex configuration component, handling signal source profiles, device parameters, and analyzer settings. It manages both local and remote analyzer configurations.

### Source Configuration Hierarchy

The profile configuration system uses a hierarchical structure to organize signal source settings:

```mermaid
graph TB
    ProfileConfigTab["ProfileConfigTab"] --> Profile["Source::Config m_profile"]
    Profile --> DeviceSpec["DeviceSpec"]
    Profile --> BasicParams["Basic Parameters"]
    Profile --> AdvancedParams["Advanced Parameters"]
    
    BasicParams --> Frequency["Frequency/LNB Freq"]
    BasicParams --> SampleRate["Sample Rate"]
    BasicParams --> Decimation["Decimation"]
    BasicParams --> PPM["PPM Correction"]
    
    AdvancedParams --> DCRemove["DC Remove"]
    AdvancedParams --> IQBalance["I/Q Balance"]
    AdvancedParams --> StartTime["Start Time"]
    AdvancedParams --> Gains["Gain Settings"]
    
    DeviceSpec --> LocalSpec["Local Device Spec"]
    DeviceSpec --> RemoteSpec["Remote Device Spec"]
    
    LocalSpec --> SourceType["Source Type"]
    LocalSpec --> DeviceTraits["Device Traits"]
    
    RemoteSpec --> HostPort["Host/Port"]
    RemoteSpec --> Credentials["User/Password"]
    RemoteSpec --> Multicast["Multicast Config"]
```

Sources: [include/Suscan/Source.h:69-96](), [Settings/ProfileConfigTab.cpp:571-619]()

### Source Type Widget System

The profile tab uses a plugin-based system to handle different source types through specialized configuration widgets:

```mermaid
graph TB
    ProfileConfigTab --> makeConfigWidgets["makeConfigWidgets()"]
    makeConfigWidgets --> Singleton["Suscan::Singleton"]
    Singleton --> FactoryIterator["Factory Iterator"]
    FactoryIterator --> SourceConfigWidgetFactory["SourceConfigWidgetFactory"]
    
    SourceConfigWidgetFactory --> FileSourcePageFactory["FileSourcePageFactory"]
    SourceConfigWidgetFactory --> SoapySDRSourcePageFactory["SoapySDRSourcePageFactory"]
    SourceConfigWidgetFactory --> OtherFactories["Other Source Factories"]
    
    FileSourcePageFactory --> FileSourcePage["FileSourcePage Widget"]
    SoapySDRSourcePageFactory --> SoapySDRPage["SoapySDR Widget"]
    
    ProfileConfigTab --> ConfigWidgets["m_configWidgets QHash"]
    ConfigWidgets --> CurrentWidget["m_currentConfigWidget"]
    CurrentWidget --> SourceConfigStack["sourceConfigStack QStackedWidget"]
```

The widget selection process:

1. **Factory Registration**: Source widget factories register with `Suscan::Singleton` during application startup
2. **Widget Creation**: `makeConfigWidgets()` iterates through registered factories and creates widget instances [Settings/ProfileConfigTab.cpp:92-123]()
3. **Widget Mapping**: Widgets are stored in `m_configWidgets` hash, indexed by source type name
4. **Dynamic Selection**: `selectSourceType()` switches the active widget based on user selection [Settings/ProfileConfigTab.cpp:704-732]()

Sources: [Settings/ProfileConfigTab.cpp:92-123](), [Settings/ProfileConfigTab.cpp:704-732]()

### Profile Loading and Persistence

Profile management supports both predefined profiles stored in the Suscan singleton and user-created profiles:

```mermaid
sequenceDiagram
    participant User
    participant ProfileTab as "ProfileConfigTab"
    participant Combo as "profileCombo"
    participant Singleton as "Suscan::Singleton"
    participant Profile as "Source::Config"
    
    User->>Combo: Select Profile
    Combo->>ProfileTab: onLoadProfileClicked()
    ProfileTab->>Combo: Get selected profile data
    Combo-->>ProfileTab: Source::Config object
    ProfileTab->>ProfileTab: loadProfile(config)
    ProfileTab->>Profile: Copy configuration
    ProfileTab->>ProfileTab: refreshUi()
    ProfileTab->>ProfileTab: configChanged(true)
    
    Note over User,Profile: Save Profile Flow
    User->>ProfileTab: Click Save Profile
    ProfileTab->>ProfileTab: onSaveProfile()
    ProfileTab->>Singleton: saveProfile(m_profile)
    ProfileTab->>ProfileTab: populateProfileCombo()
```

Key profile operations:

| Operation | Method | Description |
|-----------|---------|-------------|
| Load Profile | `onLoadProfileClicked()` | Loads selected profile from combo box [Settings/ProfileConfigTab.cpp:774-780]() |
| Save Profile | `onSaveProfile()` | Saves current configuration as new profile [Settings/ProfileConfigTab.cpp:993-1023]() |
| Profile Enumeration | `populateProfileCombo()` | Populates combo box from Suscan singleton [Settings/ProfileConfigTab.cpp:56-66]() |
| Configuration Loading | `loadProfile()` | Applies profile settings to UI controls [Settings/ProfileConfigTab.cpp:735-765]() |

Sources: [Settings/ProfileConfigTab.cpp:774-780](), [Settings/ProfileConfigTab.cpp:993-1023](), [Settings/ProfileConfigTab.cpp:56-66]()

## Configuration Data Structures

The configuration system uses several key data structures to represent and manage settings.

### Source::Config Implementation

The `Source::Config` class encapsulates all signal source configuration parameters:

```mermaid
classDiagram
    class SourceConfig {
        -suscan_source_config_t* m_instance
        -bool m_borrowed
        -DeviceSpec m_devSpecWrapper
        
        +getFreq() SUFREQ
        +getSampleRate() unsigned
        +getType() string
        +getDeviceSpec() DeviceSpec
        +getGain(string) SUFLOAT
        +getParam(string) string
        
        +setFreq(SUFREQ) void
        +setSampleRate(unsigned) void
        +setType(string) void
        +setDeviceSpec(DeviceSpec) void
        +setGain(string, SUFLOAT) void
        +setParam(string, string) void
        
        +serialize() Suscan::Object
        +isRealTime() bool
        +isSeekable() bool
    }
    
    class DeviceSpec {
        +analyzer() string
        +source() string  
        +host() string
        +port() string
        +traits() map
    }
    
    SourceConfig --> DeviceSpec
```

The configuration object supports both borrowed and owned instances of the underlying C structure, enabling efficient parameter passing without unnecessary copying [Suscan/Source.cpp:26-83]().

### Configuration Parameter Management

Parameters are managed through a key-value system that supports both typed accessors and generic parameter storage:

| Parameter Category | Accessor Methods | Storage Method |
|-------------------|------------------|----------------|
| Basic Settings | `getFreq()`, `getSampleRate()`, `getType()` | Direct C API calls |
| Device Settings | `getDeviceSpec()`, `getGain()`, `getAntenna()` | DeviceSpec wrapper |
| Generic Parameters | `getParam()`, `hasParam()` | Key-value parameter store |
| Time Settings | `getStartTime()`, `getEndTime()` | timeval structures |
| Processing Options | `getDCRemove()`, `getIQBalance()`, `getPPM()` | Boolean/float accessors |

Sources: [include/Suscan/Source.h:69-96](), [Suscan/Source.cpp:120-646]()

## Configuration Persistence and State Management

Configuration persistence is handled through the Suscan library's object serialization system, coordinated by the `Suscan::Singleton`.

### Persistence Architecture

```mermaid
graph TB
    ConfigDialog["ConfigDialog"] --> ProfileTab["ProfileConfigTab"]
    ProfileTab --> SourceConfig["Source::Config"]
    SourceConfig --> serialize["serialize()"]
    serialize --> SuscanObject["Suscan::Object"]
    
    SuscanObject --> Singleton["Suscan::Singleton"]
    Singleton --> ConfigContext["ConfigContext"] 
    ConfigContext --> FileSystem["Configuration Files"]
    
    FileSystem --> ApplicationData["~/.sigdigger/"]
    ApplicationData --> Profiles["profiles.conf"]
    ApplicationData --> Settings["settings.conf"]
    
    Singleton --> getProfile["getProfile()"]
    Singleton --> saveProfile["saveProfile()"]
    getProfile --> ProfileCombo["Profile Combo Box"]
    saveProfile --> ProfilePersistence["Profile Storage"]
```

The persistence system operates at multiple levels:

1. **Object Serialization**: `Source::Config::serialize()` converts configuration to `Suscan::Object` [Suscan/Source.cpp:129-139]()
2. **Singleton Management**: `Suscan::Singleton` provides profile storage and retrieval services
3. **File Persistence**: Configuration objects are written to filesystem in structured format
4. **Change Tracking**: Each tab tracks modifications through `hasChanged()` and `configChanged()` signals

### Change Detection and Restart Logic

The configuration system implements sophisticated change detection to determine when application components need to be restarted:

```mermaid
flowchart TD
    UserChange["User Modifies Setting"] --> ConfigChanged["configChanged(restart)"]
    ConfigChanged --> SetFlags["Set m_modified, m_needsRestart"]
    SetFlags --> EmitSignal["Emit changed() signal"]
    EmitSignal --> ConfigDialog["ConfigDialog::onTabConfigChanged()"]
    
    ConfigDialog --> CheckRestart["shouldRestart()"]
    CheckRestart --> RestartTrue["true: Analyzer restart required"]
    CheckRestart --> RestartFalse["false: UI update only"]
    
    RestartTrue --> UIMediator["UIMediator restart logic"]
    RestartFalse --> UIUpdate["Update UI state only"]
```

Critical change categories:

| Change Type | Restart Required | Examples |
|-------------|------------------|----------|
| Source Type | Yes | Switching from file to SDR |
| Sample Rate | Yes | Changing acquisition rate |
| Device Parameters | Yes | Gain, antenna, frequency |
| UI Preferences | No | Colors, window layout |
| Processing Options | Sometimes | DC remove, I/Q balance |

Sources: [Settings/ProfileConfigTab.cpp:46-53](), [Settings/ProfileConfigTab.cpp:397-407]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/win32deps/action.yml](.github/actions/win32deps/action.yml)
- [.github/workflows/build-stable-release.yml](.github/workflows/build-stable-release.yml)
- [.github/workflows/ci-linuxonly.yml](.github/workflows/ci-linuxonly.yml)
- [.github/workflows/ci-nowindows.yml](.github/workflows/ci-nowindows.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/develop-release-amateurdsn.yml](.github/workflows/develop-release-amateurdsn.yml)
- [.github/workflows/develop-release-linuxonly.yml](.github/workflows/develop-release-linuxonly.yml)
- [.github/workflows/develop-release-nowindows.yml](.github/workflows/develop-release-nowindows.yml)
- [.github/workflows/develop-release.yml](.github/workflows/develop-release.yml)
- [Scripts/SigDigger.appdata.xml](Scripts/SigDigger.appdata.xml)
- [Scripts/build-all-centos7.sh](Scripts/build-all-centos7.sh)
- [Scripts/dist-appimage.sh](Scripts/dist-appimage.sh)
- [Scripts/dist-common.sh](Scripts/dist-common.sh)
- [Scripts/dist-dmg.sh](Scripts/dist-dmg.sh)
- [Scripts/dist-mingw32.sh](Scripts/dist-mingw32.sh)

</details>



This document provides technical guidance for developers who want to build, modify, or extend SigDigger. It covers the build system, CI/CD pipeline, and extensibility mechanisms.

For general usage instructions, see [Getting Started](#2). For detailed architecture information, see [Architecture](#3). For specific extension development, see [Extending SigDigger](#5.3).

## Development Environment Setup

SigDigger requires a C++ development environment with Qt6/Qt5, CMake, and several signal processing libraries. The build system supports Linux, macOS, and Windows platforms.

### Core Dependencies

The build system automatically handles dependency installation through platform-specific scripts:

| Platform | Script | Package Manager | Key Dependencies |
|----------|--------|-----------------|------------------|
| Linux | [.github/actions/linuxdeps]() | APT | Qt6, libsndfile, fftw3, volk, SoapySDR |
| macOS | [.github/actions/macosdeps]() | Homebrew | Qt6, libsndfile, fftw, volk, SoapySDR |
| Windows | [.github/actions/win32deps]() | MSys2/MinGW64 | Qt6, libsndfile, fftw, volk, SoapySDR |

The build process automatically clones and builds the required libraries:
- **sigutils**: Signal processing library
- **suscan**: Signal analysis engine  
- **SuWidgets**: Qt widget library for signal analysis

Sources: [.github/actions/linuxdeps/action.yml](), [.github/actions/macosdeps/action.yml](), [.github/actions/win32deps/action.yml]()

## Build System Architecture

SigDigger uses a multi-stage build system that handles dependency resolution, cross-compilation, and packaging.

### Build Flow Diagram

```mermaid
flowchart TD
    Source["Repository Checkout"] --> Dependencies["Platform Dependencies<br/>Qt, SoapySDR, FFTW, etc."]
    Dependencies --> Clone["Clone Dependencies<br/>sigutils, suscan, SuWidgets"]
    Clone --> BuildLibs["Build Libraries<br/>CMake + Make"]
    BuildLibs --> BuildSigDigger["Build SigDigger<br/>QMake + Make"]
    BuildSigDigger --> Package["Platform Packaging"]
    
    subgraph "Library Build Sequence"
        BuildLibs --> SigUtils["sigutils/build/<br/>CMake→libsigutils.so"]
        SigUtils --> Suscan["suscan/build/<br/>CMake→libsuscan.so"]
        Suscan --> SuWidgets["SuWidgets/<br/>QMake→suwidgets0.dll"]
        SuWidgets --> SigDiggerBuild["SigDigger/<br/>QMake→SigDigger.exe"]
    end
    
    subgraph "Platform Packages"
        Package --> AppImage["Linux: AppImage<br/>dist-appimage.sh"]
        Package --> DMG["macOS: DMG<br/>dist-dmg.sh"]
        Package --> ZIP["Windows: ZIP<br/>dist-mingw32.sh"]
    end
    
    BuildSigDigger --> Plugins["Plugin Build<br/>Optional Extensions"]
```

The main build orchestration happens in [Scripts/dist-common.sh:297-373](), which:

1. Sets up build environment and locates tools ([Scripts/dist-common.sh:194-265]())
2. Clones dependency repositories ([Scripts/dist-common.sh:325-328]())
3. Builds libraries in dependency order ([Scripts/dist-common.sh:330-367]())
4. Builds plugins if specified ([Scripts/dist-common.sh:267-295]())

### Build Configuration Variables

| Variable | Purpose | Default | Usage |
|----------|---------|---------|--------|
| `BUILDTYPE` | Build configuration | `Release` | Controls CMake build type |
| `BRANCH` | SigDigger branch | `master` | Git branch to build |
| `PKGVERSION` | Package version string | Empty | Embedded in binaries |
| `SIGDIGGER_EMBED_SOAPYSDR` | Include SoapySDR modules | Unset | Bundle SDR drivers |
| `SIGDIGGER_SKIPBUILD` | Skip build phase | Unset | For packaging-only runs |

Sources: [Scripts/dist-common.sh:35-46](), [Scripts/dist-common.sh:298-313]()

### Platform-Specific Build Scripts

Each platform has specialized deployment scripts that handle packaging:

**Linux AppImage**: [Scripts/dist-appimage.sh]()
- Creates portable AppImage using `linuxdeployqt` and `appimagetool`
- Bundles SoapySDR modules and dependencies ([Scripts/dist-appimage.sh:107-134]())
- Uses exclude list to avoid bundling system libraries ([Scripts/dist-appimage.sh:35-56]())

**macOS DMG**: [Scripts/dist-dmg.sh]()
- Creates app bundle with `macdeployqt` ([Scripts/dist-dmg.sh:204]())
- Fixes library paths using `install_name_tool` ([Scripts/dist-dmg.sh:156-181]())
- Embeds SoapySDR modules ([Scripts/dist-dmg.sh:107-147]())

**Windows ZIP**: [Scripts/dist-mingw32.sh]()
- Uses `windeployqt` for Qt dependency bundling ([Scripts/dist-mingw32.sh:65-75]())
- Discovers DLLs via `strace` analysis ([Scripts/dist-mingw32.sh:98-125]())
- Packages as ZIP archive ([Scripts/dist-mingw32.sh:127-138]())

Sources: [Scripts/dist-appimage.sh:28-180](), [Scripts/dist-dmg.sh:23-218](), [Scripts/dist-mingw32.sh:23-143]()

## CI/CD Pipeline

SigDigger uses GitHub Actions for automated building and deployment across all supported platforms.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to master"] --> MainCI["ci.yml"]
        PR["Pull Request"] --> MainCI
        Manual["Manual Dispatch"] --> DevRelease["develop-release.yml"]
        Manual --> StableRelease["build-stable-release.yml"]
    end
    
    subgraph "Build Matrix"
        MainCI --> LinuxBuild["build-linux-appimage<br/>ubuntu-20.04"]
        MainCI --> MacBuild["build-macos<br/>macos-latest"]
        MainCI --> WinBuild["build-windows<br/>windows-latest + msys2"]
    end
    
    subgraph "Dependency Actions"
        LinuxBuild --> LinuxDeps[".github/actions/linuxdeps<br/>APT packages + Qt"]
        MacBuild --> MacDeps[".github/actions/macosdeps<br/>Homebrew + Qt"]
        WinBuild --> WinDeps[".github/actions/win32deps<br/>MSys2 + Qt"]
    end
    
    subgraph "Build Execution"
        LinuxDeps --> LinuxDist["dist-appimage.sh<br/>→ *.AppImage"]
        MacDeps --> MacDist["dist-dmg.sh<br/>→ *.dmg"]
        WinDeps --> WinDist["dist-mingw32.sh<br/>→ *.zip"]
    end
    
    subgraph "Artifacts"
        LinuxDist --> AppImage["linux-latest-appimage"]
        MacDist --> DMG["macos-latest-dmg"] 
        WinDist --> ZIPFile["windows-latest-zip"]
    end
    
    DevRelease --> ReleaseJob["do_release<br/>GitHub Release Creation"]
    AppImage --> ReleaseJob
    DMG --> ReleaseJob
    ZIPFile --> ReleaseJob
```

### Main CI Workflow

The primary CI workflow [.github/workflows/ci.yml]() handles:

1. **Multi-platform builds** on push/PR to master ([.github/workflows/ci.yml:3-8]())
2. **Dependency installation** via composite actions ([.github/workflows/ci.yml:30-31]())
3. **Build execution** with environment variables ([.github/workflows/ci.yml:34-38]())
4. **Artifact collection** for download ([.github/workflows/ci.yml:41-45]())

Each platform job uses the same pattern:
```yaml
- name: Install dependencies
  uses: "./.github/actions/[platform]deps"
- name: Build & Distribute (SigDigger)  
  run: |
    cd Scripts
    SIGDIGGER_EMBED_SOAPYSDR=1 BUILDTYPE=Release BRANCH=master ./dist-[platform].sh
```

Sources: [.github/workflows/ci.yml:22-94]()

### Development Release Workflow

The [.github/workflows/develop-release.yml]() workflow creates automated releases:

- Triggered manually via `workflow_dispatch` ([.github/workflows/develop-release.yml:4]())
- Builds all platforms then creates GitHub release ([.github/workflows/develop-release.yml:141-162]())
- Uses `marvinpinto/action-automatic-releases` for release automation ([.github/workflows/develop-release.yml:153]())

Sources: [.github/workflows/develop-release.yml:1-163]()

### Interactive Debugging

All workflows support interactive debugging via `tmate`:

```yaml
- name: Setup interactive shell session
  uses: mxschmitt/action-tmate@v3
  if: ${{ github.event_name == 'workflow_dispatch' && github.event.inputs.debug_enabled }}
```

This allows developers to SSH into the CI runner for troubleshooting build issues.

Sources: [.github/workflows/ci.yml:26-28]()

## Build System Integration Points

### QMake Integration

SigDigger uses QMake for the main application build while dependencies use CMake. The integration happens through:

1. **Environment setup**: [Scripts/dist-common.sh:194-229]() locates Qt tools
2. **Library path configuration**: [Scripts/dist-common.sh:316-317]() sets `PKG_CONFIG_PATH` and `LD_LIBRARY_PATH`  
3. **QMake invocation**: [Scripts/dist-common.sh:364]() with prefix and configuration options

```bash
$QMAKE_CMD SigDigger.pro $QMAKE_SIGDIGGER_EXTRA_ARGS \
  "CONFIG += $QMAKE_BUILDTYPE" \
  SUWIDGETS_PREFIX="$DEPLOYROOT/usr" \
  PREFIX="$DEPLOYROOT/usr" \
  PKGVERSION="$PKGVERSION"
```

### Plugin Build System

The plugin system ([Scripts/dist-common.sh:267-295]()) supports building external plugins:

```mermaid
flowchart LR
    PluginList["PLUGINS Environment Variable"] --> CloneLoop["For each plugin"]
    CloneLoop --> GitClone["git clone https://github.com/BatchDrake/PLUGIN"]
    GitClone --> QMakeCheck["Check for PLUGIN.pro file"]
    QMakeCheck --> QMakeBuild["qmake + make + make install"]
    QMakeBuild --> PluginTarget["$DEPLOYROOT/usr/share/suscan/plugins"]
```

Plugins are specified as command-line arguments and must follow the naming convention of having a `.pro` file matching the repository name.

Sources: [Scripts/dist-common.sh:267-295]()

This development guide provides the foundation for building and extending SigDigger. For specific extension development patterns, see [Extending SigDigger](#5.3). For CI/CD details and deployment processes, see [CI/CD and Deployment](#5.2).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Loader.cpp](App/Loader.cpp)
- [Scripts/SigDigger.appdata.xml](Scripts/SigDigger.appdata.xml)
- [Scripts/build-all-centos7.sh](Scripts/build-all-centos7.sh)
- [Scripts/dist-appimage.sh](Scripts/dist-appimage.sh)
- [Scripts/dist-common.sh](Scripts/dist-common.sh)
- [Scripts/dist-dmg.sh](Scripts/dist-dmg.sh)
- [Scripts/dist-mingw32.sh](Scripts/dist-mingw32.sh)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [include/Suscan/Library.h](include/Suscan/Library.h)

</details>



This document covers SigDigger's build system architecture, including the QMake configuration, dependency management, and multi-platform build processes. For information about CI/CD workflows and automated deployment, see [CI/CD and Deployment](#5.2).

## Overview

SigDigger uses a hybrid build system combining QMake for the main application and CMake for its core dependencies. The build process is orchestrated through shell scripts that handle dependency compilation, library linking, and platform-specific packaging.

## Build Tool Chain

### Primary Build Tools

SigDigger's build system relies on the following tools:

| Tool | Purpose | Usage |
|------|---------|-------|
| QMake | Main application build | Compiles SigDigger Qt application and SuWidgets library |
| CMake | Dependency compilation | Builds sigutils and suscan libraries |
| Platform-specific tools | Packaging | windeployqt, macdeployqt, linuxdeployqt, appimagetool |

### Build Tool Flow

```mermaid
flowchart TD
    Start["Build Process Start"] --> DepCheck["Dependency Detection"]
    DepCheck --> CMakeBuild["CMake: sigutils + suscan"]
    CMakeBuild --> QMakeBuild["QMake: SuWidgets + SigDigger"]
    QMakeBuild --> Deploy["Platform Deployment"]
    Deploy --> Package["Package Creation"]
    
    DepCheck --> QtDetect["Qt Detection (qmake/qmake6)"]
    DepCheck --> PkgConfig["pkg-config Dependencies"]
    
    CMakeBuild --> SigUtils["sigutils/build"]
    CMakeBuild --> Suscan["suscan/build"]
    
    QMakeBuild --> SuWidgets["SuWidgets.pro"]
    QMakeBuild --> MainApp["SigDigger.pro"]
    
    Deploy --> Linux["AppImage (Linux)"]
    Deploy --> Windows["ZIP + DLLs (Windows)"]
    Deploy --> macOS["DMG Bundle (macOS)"]
```

Sources: [Scripts/dist-common.sh:298-372](), [Scripts/dist-common.sh:194-264]()

## QMake Configuration

### Project Structure

The main QMake project file `SigDigger.pro` defines the application build configuration:

```mermaid
flowchart LR
    SigDiggerPro["SigDigger.pro"] --> QtModules["Qt Modules"]
    SigDiggerPro --> ExternalLibs["External Libraries"]
    SigDiggerPro --> SourceFiles["Source Files"]
    SigDiggerPro --> InstallRules["Install Rules"]
    
    QtModules --> Core["core"]
    QtModules --> GUI["gui"]
    QtModules --> Network["network"]
    QtModules --> Widgets["widgets"]
    QtModules --> OpenGL["opengl/openglwidgets"]
    
    ExternalLibs --> Suscan["suscan (pkg-config)"]
    ExternalLibs --> FFTW["fftw3f (pkg-config)"]
    ExternalLibs --> SuWidgets["SuWidgets"]
    ExternalLibs --> Audio["ALSA/PortAudio"]
    
    SourceFiles --> AppSources["App/*.cpp"]
    SourceFiles --> DefaultSources["Default/*.cpp"]
    SourceFiles --> SuscanSources["Suscan/*.cpp"]
    SourceFiles --> UISources["UI/*.cpp"]
```

Sources: [SigDigger.pro:7-11](), [SigDigger.pro:485-486](), [SigDigger.pro:76-233]()

### Build Configuration Variables

Key QMake variables control the build process:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PREFIX` | Installation prefix | `/usr/local` |
| `SUWIDGETS_PREFIX` | SuWidgets library location | Qt install libs |
| `PKGVERSION` | Package version string | Empty |
| `BUILDTYPE` | Debug/Release configuration | Based on CONFIG |

Sources: [SigDigger.pro:48-53](), [SigDigger.pro:58-60]()

### Conditional Audio Support

The build system automatically detects and configures audio libraries:

```mermaid
flowchart TD
    AudioCheck["Audio Library Detection"] --> ALSACheck{"ALSA Available?"}
    ALSACheck -->|Yes| ALSAConfig["PKGCONFIG += alsa<br/>DEFINES += SIGDIGGER_HAVE_ALSA"]
    ALSACheck -->|No| PortAudioCheck{"PortAudio Available?"}
    PortAudioCheck -->|Yes| PortAudioConfig["PKGCONFIG += portaudio-2.0<br/>DEFINES += SIGDIGGER_HAVE_PORTAUDIO"]
    PortAudioCheck -->|No| NoAudio["No Audio Support"]
    
    ALSAConfig --> ALSASource["Audio/AlsaPlayer.cpp"]
    PortAudioConfig --> PortAudioSource["Audio/PortAudioPlayer.cpp"]
```

Sources: [SigDigger.pro:504-521]()

## Dependency Management

### Core Dependencies

SigDigger depends on several external libraries managed through different mechanisms:

```mermaid
graph TD
    SigDigger["SigDigger Application"] --> SuWidgets["SuWidgets (QMake)"]
    SigDigger --> Suscan["libsuscan (CMake)"]
    SigDigger --> Qt["Qt Framework"]
    
    Suscan --> SigUtils["libsigutils (CMake)"]
    Suscan --> FFTW3["FFTW3"]
    Suscan --> SoapySDR["SoapySDR"]
    Suscan --> LibXML2["libxml2"]
    
    SuWidgets --> Qt
    
    subgraph "Audio Backends"
        ALSA["ALSA (Linux)"]
        PortAudio["PortAudio (Cross-platform)"]
    end
    
    SigDigger --> ALSA
    SigDigger --> PortAudio
    
    subgraph "Optional Dependencies"
        CURL["libcurl (TLE downloads)"]
        Volk["Volk (SIMD acceleration)"]
    end
    
    SigDigger --> CURL
    SigUtils --> Volk
```

Sources: [Scripts/dist-common.sh:245-264](), [SigDigger.pro:485-497]()

### Dependency Build Process

The build scripts handle dependency compilation in a specific order:

```mermaid
sequenceDiagram
    participant Script as "dist-common.sh"
    participant SigUtils as "sigutils"
    participant Suscan as "suscan" 
    participant SuWidgets as "SuWidgets"
    participant SigDigger as "SigDigger"
    
    Script->>SigUtils: cmake + make install
    Note over SigUtils: Built with CMake to deploy-root/usr
    
    Script->>Suscan: cmake + make install  
    Note over Suscan: Links against sigutils via pkg-config
    
    Script->>SuWidgets: qmake + make install
    Note over SuWidgets: Qt library built with QMake
    
    Script->>SigDigger: qmake + make install
    Note over SigDigger: Links all dependencies via pkg-config
```

Sources: [Scripts/dist-common.sh:330-367]()

## Cross-Platform Build Process

### Build Environment Setup

Each platform requires specific environment preparation:

```mermaid
flowchart TD
    PlatformDetect["Platform Detection"] --> Linux{"Linux"}
    PlatformDetect --> Windows{"Windows/MinGW"}
    PlatformDetect --> macOS{"macOS"}
    
    Linux --> LinuxSetup["Standard build tools<br/>pkg-config detection<br/>Library path setup"]
    Windows --> WindowsSetup["MinGW64 environment<br/>PATH adjustment<br/>MinGW32 make"]
    macOS --> macOSSetup["Homebrew dependencies<br/>Xcode tools<br/>Architecture selection"]
    
    LinuxSetup --> CommonBuild["Common Build Process"]
    WindowsSetup --> CommonBuild
    macOSSetup --> CommonBuild
    
    CommonBuild --> LinuxDeploy["AppImage creation"]
    CommonBuild --> WindowsDeploy["DLL bundling + ZIP"]
    CommonBuild --> macOSDeploy["Framework bundling + DMG"]
```

Sources: [Scripts/dist-common.sh:110-129](), [Scripts/dist-common.sh:234-264]()

### Platform-Specific Packaging

Each platform creates different distribution formats:

| Platform | Package Format | Key Tools | Dependencies Handled |
|----------|----------------|-----------|---------------------|
| Linux | AppImage | `linuxdeployqt`, `appimagetool` | Auto-bundled Qt libs, excluded system libs |
| Windows | ZIP Archive | `windeployqt`, custom DLL gathering | All DLLs bundled, SoapySDR modules included |
| macOS | DMG Image | `macdeployqt`, `hdiutil` | Framework bundling, dylib path fixing |

Sources: [Scripts/dist-appimage.sh:174-179](), [Scripts/dist-mingw32.sh:68-74](), [Scripts/dist-dmg.sh:204-213]()

## Plugin Build Integration

### Plugin Discovery and Building

The build system supports external plugins through a plugin directory mechanism:

```mermaid
flowchart TD
    PluginBuild["build_plugins()"] --> PluginDir["Create plugins directory"]
    PluginDir --> PluginLoop{"For each plugin"}
    
    PluginLoop --> GitClone["git clone plugin repo"]
    PluginLoop --> GitPull["git pull existing repo"]
    
    GitClone --> ProCheck{"Has .pro file?"}
    GitPull --> ProCheck
    
    ProCheck -->|Yes| QMakePlugin["qmake plugin.pro"]
    ProCheck -->|No| SkipPlugin["Skip plugin"]
    
    QMakePlugin --> MakePlugin["make + make install"]
    MakePlugin --> PluginTarget["Install to suscan/plugins"]
```

Sources: [Scripts/dist-common.sh:267-295]()

### Plugin Environment

Plugins are built with the same environment as the main application:

```bash
qmake plugin.pro \
  CONFIG=release \
  SUWIDGETS_PREFIX=deploy-root/usr \
  SIGDIGGER_PREFIX=deploy-root/usr \
  PLUGIN_DIRECTORY=deploy-root/usr/share/suscan/plugins
```

Sources: [Scripts/dist-common.sh:290]()

## Build Script Architecture

### Script Hierarchy

```mermaid
flowchart TD
    DistCommon["dist-common.sh<br/>(Core build logic)"] --> DistAppImage["dist-appimage.sh<br/>(Linux AppImage)"]
    DistCommon --> DistMingw["dist-mingw32.sh<br/>(Windows ZIP)"]
    DistCommon --> DistDMG["dist-dmg.sh<br/>(macOS DMG)"]
    
    DistCommon --> Functions["Common Functions"]
    Functions --> Try["try() - Error handling"]
    Functions --> LocateQt["locate_qt() - Qt detection"]
    Functions --> LocateSdk["locate_sdk() - Tool detection"]
    Functions --> Build["build() - Main build process"]
    
    DistAppImage --> AppImageSpecific["AppImage-specific functions"]
    DistMingw --> WindowsSpecific["Windows DLL handling"]
    DistDMG --> macOSSpecific["macOS bundle creation"]
```

Sources: [Scripts/dist-common.sh:1-397](), [Scripts/dist-appimage.sh:28](), [Scripts/dist-mingw32.sh:23](), [Scripts/dist-dmg.sh:23]()

### Error Handling and Logging

The build system includes comprehensive error handling:

```mermaid
flowchart LR
    Try["try() function"] --> Execute["Execute command"]
    Execute --> Success{"Success?"}
    Success -->|Yes| Cleanup["Remove logs<br/>Print OK"]
    Success -->|No| ErrorReport["Print FAILED<br/>Show stderr<br/>Exit with error"]
    
    ErrorReport --> DebugInfo{"Debug mode?"}
    DebugInfo -->|Yes| VerboseOutput["Show stdout<br/>List deploy files<br/>List build files"]
    DebugInfo -->|No| BasicError["Basic error info"]
```

Sources: [Scripts/dist-common.sh:131-182]()

This build system provides a robust, cross-platform solution for compiling SigDigger and its dependencies while handling the complexities of Qt deployment and platform-specific packaging requirements.

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/linuxdeps/action.yml](.github/actions/linuxdeps/action.yml)
- [.github/actions/macosdeps/action.yml](.github/actions/macosdeps/action.yml)
- [.github/actions/win32deps/action.yml](.github/actions/win32deps/action.yml)
- [.github/workflows/build-stable-release.yml](.github/workflows/build-stable-release.yml)
- [.github/workflows/ci-linuxonly.yml](.github/workflows/ci-linuxonly.yml)
- [.github/workflows/ci-nowindows.yml](.github/workflows/ci-nowindows.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/develop-release-amateurdsn.yml](.github/workflows/develop-release-amateurdsn.yml)
- [.github/workflows/develop-release-linuxonly.yml](.github/workflows/develop-release-linuxonly.yml)
- [.github/workflows/develop-release-nowindows.yml](.github/workflows/develop-release-nowindows.yml)
- [.github/workflows/develop-release.yml](.github/workflows/develop-release.yml)
- [Default/SourceConfig/FileSourcePage.ui](Default/SourceConfig/FileSourcePage.ui)

</details>



This document covers SigDigger's automated build, test, and deployment infrastructure using GitHub Actions. It details the CI/CD workflows, cross-platform build processes, dependency management, and package creation for Linux AppImage, macOS DMG, and Windows ZIP distributions.

For information about the manual build process and local development setup, see [Build System](#5.1). For extending SigDigger with custom plugins and widgets, see [Extending SigDigger](#5.3).

## Overview

SigDigger uses GitHub Actions for continuous integration and deployment across three platforms: Linux (Ubuntu 20.04), macOS (latest), and Windows (MSys2/MinGW64). The system creates distributable packages automatically on code changes and provides both development builds and stable releases.

```mermaid
flowchart TD
    subgraph "Triggers"
        Push["Push to master"] 
        PR["Pull Request"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "CI Workflows"
        MainCI[".github/workflows/ci.yml"]
        DevRelease[".github/workflows/develop-release.yml"] 
        StableRelease[".github/workflows/build-stable-release.yml"]
    end
    
    subgraph "Platform Jobs"
        LinuxJob["build-linux-appimage"]
        MacJob["build-macos"]
        WinJob["build-windows"]
    end
    
    subgraph "Dependency Actions"
        LinuxDeps[".github/actions/linuxdeps"]
        MacDeps[".github/actions/macosdeps"] 
        WinDeps[".github/actions/win32deps"]
    end
    
    subgraph "Build Scripts"
        AppImageScript["Scripts/dist-appimage.sh"]
        DMGScript["Scripts/dist-dmg.sh"]
        MinGWScript["Scripts/dist-mingw32.sh"]
    end
    
    subgraph "Artifacts"
        AppImage["*.AppImage"]
        DMG["*.dmg"]
        ZIP["*.zip"]
    end
    
    Push --> MainCI
    PR --> MainCI
    Manual --> DevRelease
    Manual --> StableRelease
    
    MainCI --> LinuxJob
    MainCI --> MacJob  
    MainCI --> WinJob
    
    LinuxJob --> LinuxDeps
    MacJob --> MacDeps
    WinJob --> WinDeps
    
    LinuxDeps --> AppImageScript
    MacDeps --> DMGScript
    WinDeps --> MinGWScript
    
    AppImageScript --> AppImage
    DMGScript --> DMG
    MinGWScript --> ZIP
```

Sources: [.github/workflows/ci.yml:1-95](), [.github/workflows/develop-release.yml:1-163](), [.github/workflows/build-stable-release.yml:1-235]()

## Workflow Structure and Triggers

### Main CI Workflow

The primary CI workflow at [.github/workflows/ci.yml]() executes on multiple triggers:

| Trigger | Condition | Purpose |
|---------|-----------|---------|
| `push` | Branches: `master` | Continuous integration on main branch |
| `pull_request` | Branches: `master` | Pre-merge validation |
| `workflow_dispatch` | Manual | Debug builds with optional interactive shell |

The workflow defines a global `BUILD_TYPE: Release` environment variable used across all platform builds [.github/workflows/ci.yml:16-17]().

### Platform Build Jobs

Each platform runs as an independent job with specific runner configurations:

```mermaid
graph TB
    subgraph "Linux Build"
        L1["ubuntu-20.04"]
        L2["linuxdeps action"]
        L3["dist-appimage.sh"]
        L4["*.AppImage artifact"]
    end
    
    subgraph "macOS Build"  
        M1["macos-latest"]
        M2["macosdeps action"]
        M3["dist-dmg.sh"]
        M4["*.dmg artifact"]
    end
    
    subgraph "Windows Build"
        W1["windows-latest"]
        W2["msys2 shell"]
        W3["win32deps action"] 
        W4["dist-mingw32.sh"]
        W5["*.zip artifact"]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    
    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
```

Sources: [.github/workflows/ci.yml:22-46](), [.github/workflows/ci.yml:47-69](), [.github/workflows/ci.yml:71-94]()

## Platform-Specific Dependency Management

### Linux Dependencies

The `linuxdeps` action [.github/actions/linuxdeps/action.yml]() installs dependencies via APT and builds additional components from source:

**APT Packages:**
- Core libraries: `libusb-1.0-0-dev`, `libsndfile1-dev`, `libjson-c-dev`
- Signal processing: `libvolk2-dev`, `libfftw3-dev` 
- Hardware support: `libiio-dev`, `libad9361-dev`
- SoapySDR: `libsoapysdr-dev`, `soapysdr-module-all`
- Audio: `portaudio19-dev`, `libasound2-dev`

**Source Builds:**
- SDRPlay API and SoapySDRPlay3 module [.github/actions/linuxdeps/action.yml:55-61]()
- SoapyPlutoSDR module [.github/actions/linuxdeps/action.yml:63-65]()

**AppImage Tools:**
- `linuxdeployqt-continuous-x86_64.AppImage` for Qt deployment
- `appimagetool-x86_64.AppImage` for AppImage creation

### macOS Dependencies

The `macosdeps` action [.github/actions/macosdeps/action.yml]() uses Homebrew with special handling for architecture and Python versions:

**Architecture Configuration:**
```bash
arch='arm64'
CMAKE_OSX_ARCHITECTURES=${arch}
```

**Homebrew Packages:**
- Core: `volk`, `json-c`, `fftw`, `libxml2`, `portaudio`
- SoapySDR ecosystem: `soapysdr`, `soapyrtlsdr`, `soapyhackrf`, `soapybladerf`
- Advanced modules: `soapyairspy`, `soapyredpitaya`, `limesuite`, `soapyplutosdr`

**Custom Builds:**
- SDRPlay API from official installer package
- SoapySDRPlay3 compiled with specific architecture targeting

### Windows Dependencies  

The `win32deps` action [.github/actions/win32deps/action.yml]() configures MSys2/MinGW64:

**MSys2 Configuration:**
- System: `MINGW64`
- Core tools: `git`, `mingw-w64-x86_64-cc`, `mingw-w64-x86_64-cmake`
- Libraries: `mingw-w64-x86_64-qt6`, `mingw-w64-x86_64-soapysdr`
- Hardware modules: `mingw-w64-x86_64-soapyhackrf`, `mingw-w64-x86_64-soapyrtlsdr`

## Build Process and Scripts

### Common Build Variables

All distribution scripts accept environment variables for build configuration:

| Variable | Purpose | Values |
|----------|---------|---------|
| `BUILDTYPE` | Build configuration | `Release`, `Debug` |
| `BRANCH` | Source branch | `master` |
| `SIGDIGGER_EMBED_SOAPYSDR` | Embed SoapySDR | `1` (enabled) |
| `PKGVERSION` | Package version string | Custom version text |

### Linux AppImage Creation

The `dist-appimage.sh` script creates self-contained Linux applications:

1. **Dependencies**: Builds suscan, sigutils, and SigDigger from source
2. **Deployment**: Uses `linuxdeployqt` to bundle Qt libraries and dependencies
3. **Packaging**: Creates AppImage with `appimagetool`

Environment setup includes library path extension:
```bash
export LD_LIBRARY_PATH="$LD_LIBRARY_PATH":"$PWD"/deploy-root/lib
```

### macOS DMG Creation

The `dist-dmg.sh` script builds native macOS applications with framework bundling and code signing considerations for different architectures.

### Windows ZIP Distribution  

The `dist-mingw32.sh` script creates portable Windows distributions with all dependencies included in the package structure.

Sources: [.github/workflows/ci.yml:34-39](), [.github/workflows/ci.yml:58-63](), [.github/workflows/ci.yml:83-88]()

## Release Automation

### Development Releases

The `develop-release.yml` workflow creates automatic releases for development builds:

```mermaid
flowchart TD
    subgraph "Build Jobs"
        LinuxBuild["build-linux-appimage"]
        macOSBuild["build-macos"] 
        WindowsBuild["build-windows"]
    end
    
    subgraph "Release Job"
        ReleaseJob["do_release"]
        DateStep["Get current date"]
        DownloadStep["Download artifacts"]
        DeployStep["Deploy 'latest' release"]
    end
    
    LinuxBuild --> ReleaseJob
    macOSBuild --> ReleaseJob
    WindowsBuild --> ReleaseJob
    
    ReleaseJob --> DateStep
    DateStep --> DownloadStep
    DownloadStep --> DeployStep
    
    DeployStep --> GitHubRelease["GitHub Release 'latest'"]
```

**Release Configuration:**
- **Tag**: `latest` (overwritten on each build)
- **Type**: Prerelease 
- **Title**: `"SigDigger Development Build (YYYY-MM-DD)"`
- **Assets**: All platform artifacts (AppImage, DMG, ZIP)

The release process uses `marvinpinto/action-automatic-releases@latest` for GitHub release creation [.github/workflows/develop-release.yml:152-162]().

### Stable Releases

The `build-stable-release.yml` workflow creates official releases with specific version metadata:

**Version Configuration:**
```bash
PKGVERSION="Official stable release (05 jul 2022)"
```

This workflow uses older platform versions for broader compatibility:
- Linux: `ubuntu-18.04` with `libvolk1-dev` instead of `libvolk2-dev`
- macOS: `macos-13` with Qt 5.14.2 for legacy support

## Specialized Workflows

### Platform Variations

Several workflow variants exist for different testing scenarios:

| Workflow | Platforms | Purpose |
|----------|-----------|---------|
| `ci-nowindows.yml` | Linux, macOS | Faster testing without Windows |
| `ci-linuxonly.yml` | Linux only | Minimal testing |
| `develop-release-nowindows.yml` | Linux, macOS | Development releases without Windows |
| `develop-release-linuxonly.yml` | Linux only | Linux-specific development builds |

### Plugin-Specific Builds

The `develop-release-amateurdsn.yml` workflow demonstrates plugin-specific build configuration:

```bash
./dist-appimage.sh AmateurDSN
```

This passes plugin names to the distribution script for custom builds with specific plugin sets.

Sources: [.github/workflows/develop-release.yml:141-162](), [.github/workflows/build-stable-release.yml:1-235](), [.github/workflows/develop-release-amateurdsn.yml:25-37]()

---

# Page: Extending SigDigger

# Extending SigDigger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Loader.cpp](App/Loader.cpp)
- [Default/GenericInspector/GenericInspector.h](Default/GenericInspector/GenericInspector.h)
- [Default/Inspection/InspToolWidget.cpp](Default/Inspection/InspToolWidget.cpp)
- [Default/Inspection/InspToolWidget.h](Default/Inspection/InspToolWidget.h)
- [Default/Inspection/InspToolWidget.ui](Default/Inspection/InspToolWidget.ui)
- [Default/Registration.cpp](Default/Registration.cpp)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIComponent/InspectionWidgetFactory.cpp](UIComponent/InspectionWidgetFactory.cpp)
- [include/InspectionWidgetFactory.h](include/InspectionWidgetFactory.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)

</details>



This document covers how to create new widgets, inspectors, and plugins to extend SigDigger's functionality. It explains the factory-based plugin architecture and provides guidance for implementing custom UI components.

For information about the overall architecture and design patterns, see [Architecture](#3). For details about the build system and compilation, see [Build System](#5.1).

## Plugin Architecture Overview

SigDigger uses a factory-based plugin architecture where UI components are created dynamically through registered factories. The `Suscan::Singleton` class serves as the central registry for all factory types.

**Factory Registration Flow**

```mermaid
graph TD
    Plugin[Plugin Entry Point] --> Factory1["new AudioWidgetFactory()"]
    Plugin --> Factory2["new InspToolWidgetFactory()"]
    Plugin --> Factory3["new GenericInspectorFactory()"]
    
    Factory1 --> Register1["sus->registerToolWidgetFactory()"]
    Factory2 --> Register2["sus->registerToolWidgetFactory()"]
    Factory3 --> Register3["sus->registerInspectionWidgetFactory()"]
    
    Register1 --> Singleton["Suscan::Singleton"]
    Register2 --> Singleton
    Register3 --> Singleton
    
    Singleton --> UIMediator["UIMediator"]
    UIMediator --> CreateWidget["factory->make()"]
```

Sources: [Default/Registration.cpp:38-68](), [Suscan/Library.cpp:1097-1105](), [include/Suscan/Library.h:407-433]()

**Widget Type Hierarchy**

```mermaid
graph TD
    UIComponentFactory --> TabWidgetFactory
    UIComponentFactory --> ToolWidgetFactory
    UIComponentFactory --> ToolBarWidgetFactory
    UIComponentFactory --> SourceConfigWidgetFactory
    UIComponentFactory --> UIListenerFactory
    
    TabWidgetFactory --> InspectionWidgetFactory
    
    ToolWidget --> AudioWidget
    ToolWidget --> SourceWidget
    ToolWidget --> InspToolWidget
    ToolWidget --> FFTWidget
    
    InspectionWidget --> GenericInspector
    InspectionWidget --> RMSInspector
    
    TabWidget --> DefaultTabWidget
```

Sources: [include/InspectionWidgetFactory.h:76-92](), [UIComponent/InspectionWidgetFactory.cpp:286-290](), [Default/Inspection/InspToolWidget.h:60-78]()

## Factory Types and Registration

SigDigger supports several factory types for different UI component categories:

| Factory Type | Purpose | Registration Method | Base Widget Class |
|--------------|---------|-------------------|------------------|
| `ToolWidgetFactory` | Dockable tool panels | `registerToolWidgetFactory()` | `ToolWidget` |
| `TabWidgetFactory` | General tabbed widgets | `registerTabWidgetFactory()` | `TabWidget` |
| `InspectionWidgetFactory` | Signal inspector widgets | `registerInspectionWidgetFactory()` | `InspectionWidget` |
| `SourceConfigWidgetFactory` | Source configuration pages | `registerSourceConfigWidgetFactory()` | `QWidget` |
| `ToolBarWidgetFactory` | Toolbar widgets | `registerToolBarWidgetFactory()` | `QWidget` |
| `UIListenerFactory` | Event listeners | `registerUIListenerFactory()` | - |

Sources: [include/Suscan/Library.h:407-433](), [Suscan/Library.cpp:1097-1351]()

## Creating Tool Widgets

Tool widgets are dockable panels that appear in the main window. They inherit from `ToolWidget` and require a corresponding factory.

**Tool Widget Implementation Structure**

```mermaid
graph TD
    Factory["InspToolWidgetFactory"] --> Create["make()"]
    Create --> Widget["InspToolWidget"]
    
    Widget --> Config["allocConfig()"]
    Widget --> Apply["applyConfig()"]
    Widget --> SetState["setState()"]
    Widget --> UI["Ui::InspectorPanel"]
    
    Config --> Serializable["InspToolWidgetConfig"]
    Serializable --> Deserialize["deserialize()"]
    Serializable --> Serialize["serialize()"]
```

### Key Methods to Implement

1. **Factory Class**: Inherit from `ToolWidgetFactory`
   - `make()` - Create widget instance
   - `name()` - Return unique factory name
   - `description()` - Return human-readable description

2. **Widget Class**: Inherit from `ToolWidget`
   - `allocConfig()` - Create configuration object
   - `applyConfig()` - Apply saved configuration
   - `setState()` - Handle analyzer state changes

3. **Configuration Class**: Inherit from `Suscan::Serializable`
   - `serialize()` - Save configuration to Suscan::Object
   - `deserialize()` - Load configuration from Suscan::Object

Sources: [Default/Inspection/InspToolWidget.cpp:71-78](), [Default/Inspection/InspToolWidget.h:44-58](), [Default/Inspection/InspToolWidget.cpp:115-138]()

## Creating Inspection Widgets

Inspection widgets are specialized tabbed widgets for signal analysis. They inherit from `InspectionWidget` and are bound to analyzer inspector instances.

**Inspection Widget Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Detached
    Detached --> Attached: setState(analyzer)
    Attached --> Processing: inspectorMessage()
    Processing --> Processing: samplesMessage()
    Attached --> Detached: setState(null)
    Detached --> [*]: closeRequested()
    
    note right of Attached
        attachAnalyzer() called
        Named channel created
    end note
    
    note right of Detached
        detachAnalyzer() called
        Named channel removed
    end note
```

### Key Components for Inspection Widgets

1. **Factory Implementation**:
   ```cpp
   class MyInspectorFactory : public InspectionWidgetFactory {
   public:
     MyInspectorFactory(Suscan::Plugin *plugin);
     InspectionWidget *make(
         Suscan::AnalyzerRequest const &request,
         UIMediator *mediator) override;
     const char *name() const override;
     bool worksWith(QString inspClass) const override;
   };
   ```

2. **Widget Implementation**:
   ```cpp
   class MyInspector : public InspectionWidget {
   public:
     void attachAnalyzer(Suscan::Analyzer *) override;
     void detachAnalyzer() override;
     void inspectorMessage(Suscan::InspectorMessage const &) override;
     void samplesMessage(Suscan::SamplesMessage const &) override;
   };
   ```

Sources: [UIComponent/InspectionWidgetFactory.cpp:249-291](), [include/InspectionWidgetFactory.h:76-92](), [Default/GenericInspector/GenericInspector.h:49-125]()

## Registration Process

All factories must be registered with the `Suscan::Singleton` during plugin initialization.

**Plugin Entry Point Pattern**

```mermaid
graph LR
    Entry["Plugin Entry Function"] --> GetSingleton["Suscan::Singleton::get_instance()"]
    GetSingleton --> CreateFactories["new Factory()"]
    CreateFactories --> Register["sus->registerXXXFactory()"]
    Register --> Return["return true"]
```

### Registration Example

The default plugin registration demonstrates the pattern:

```cpp
bool SigDigger::DefaultPluginEntry(Suscan::Plugin *plugin) {
  Suscan::Singleton *sus = Suscan::Singleton::get_instance();
  
  sus->registerToolWidgetFactory(new AudioWidgetFactory(plugin));
  sus->registerToolWidgetFactory(new InspToolWidgetFactory(plugin));
  sus->registerInspectionWidgetFactory(new GenericInspectorFactory(plugin));
  
  return true;
}
```

Sources: [Default/Registration.cpp:38-68]()

## Configuration and Persistence

Widgets that need persistent configuration must implement the `Suscan::Serializable` interface through a dedicated configuration class.

**Configuration Class Structure**

```mermaid
graph TD
    ConfigClass["MyWidgetConfig"] --> Inherit["Suscan::Serializable"]
    ConfigClass --> Fields["Configuration Fields"]
    ConfigClass --> Serialize["serialize()"]
    ConfigClass --> Deserialize["deserialize()"]
    
    Serialize --> Object["Suscan::Object"]
    Object --> Deserialize
    
    Widget["MyWidget"] --> AllocConfig["allocConfig()"]
    AllocConfig --> ConfigClass
    Widget --> ApplyConfig["applyConfig()"]
    ApplyConfig --> ConfigClass
```

### Configuration Implementation Pattern

1. **Define Configuration Class**:
   ```cpp
   class MyWidgetConfig : public Suscan::Serializable {
   public:
     bool someFlag = true;
     std::string someName = "default";
     
     void deserialize(Suscan::Object const &conf) override;
     Suscan::Object &&serialize() override;
   };
   ```

2. **Implement Serialization**:
   ```cpp
   void MyWidgetConfig::deserialize(Suscan::Object const &conf) {
     someFlag = conf.get("someFlag", someFlag);
     someName = conf.get("someName", someName);
   }
   
   Suscan::Object &&MyWidgetConfig::serialize() {
     Suscan::Object obj(SUSCAN_OBJECT_TYPE_OBJECT);
     obj.setClass("MyWidgetConfig");
     obj.set("someFlag", someFlag);
     obj.set("someName", someName);
     return persist(obj);
   }
   ```

Sources: [Default/Inspection/InspToolWidget.cpp:38-68](), [Default/Inspection/InspToolWidget.h:44-58]()

## Build System Integration

Custom widgets must be integrated into the build system through `SigDigger.pro` or separate `.pro` files.

### Adding Sources to Build

1. **Add source files** to `SOURCES` section
2. **Add header files** to `HEADERS` section  
3. **Add UI files** to `FORMS` section (if using Qt Designer)
4. **Add install headers** to `INSTALL_HEADERS` (if creating library)

Example additions:
```qmake
SOURCES += \
    MyPlugin/MyToolWidget.cpp \
    MyPlugin/MyToolWidgetFactory.cpp \
    MyPlugin/MyInspector.cpp \
    MyPlugin/MyInspectorFactory.cpp

HEADERS += \
    MyPlugin/MyToolWidget.h \
    MyPlugin/MyToolWidgetFactory.h \
    MyPlugin/MyInspector.h \
    MyPlugin/MyInspectorFactory.h

FORMS += \
    MyPlugin/MyToolWidget.ui \
    MyPlugin/MyInspector.ui
```

Sources: [SigDigger.pro:76-234](), [SigDigger.pro:307-417](), [SigDigger.pro:420-478]()

## Widget State Management

Widgets must handle analyzer state changes and lifecycle events properly.

**State Management Methods**

| Method | Purpose | Required Override |
|--------|---------|-------------------|
| `setState(int, Suscan::Analyzer *)` | Handle analyzer attach/detach | Yes |
| `setProfile(Suscan::Source::Config &)` | Apply source configuration | Optional |
| `setColorConfig(ColorConfig const &)` | Apply color theme | Optional |
| `allocConfig()` | Create configuration object | If persistent |
| `applyConfig()` | Apply loaded configuration | If persistent |

### State Transition Handling

```cpp
void MyWidget::setState(int state, Suscan::Analyzer *analyzer) {
  if (m_analyzer != analyzer) {
    if (m_analyzer != nullptr)
      disconnectSignals();
    
    m_analyzer = analyzer;
    
    if (m_analyzer != nullptr)
      connectSignals();
  }
  
  updateUI();
}
```

Sources: [Default/Inspection/InspToolWidget.cpp:667-708](), [UIComponent/InspectionWidgetFactory.cpp:143-188]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Default/SourceConfig/FileSourcePage.cpp](Default/SourceConfig/FileSourcePage.cpp)
- [Misc/FileViewer.cpp](Misc/FileViewer.cpp)
- [Misc/SigDiggerHelpers.cpp](Misc/SigDiggerHelpers.cpp)
- [icons/Icons.qrc](icons/Icons.qrc)
- [include/FileViewer.h](include/FileViewer.h)
- [include/SigDiggerHelpers.h](include/SigDiggerHelpers.h)
- [ui/MainWindow.ui](ui/MainWindow.ui)

</details>



This document provides comprehensive reference material for SigDigger developers and advanced users. It covers core utilities, supported file formats, configuration constants, UI component identifiers, and helper functions available throughout the codebase.

For information about building and extending SigDigger, see [Development Guide](#5). For details about the plugin architecture and widget factories, see [Plugin and Factory System](#3.4).

## Core Helper Utilities

The `SigDiggerHelpers` class provides a singleton instance with various utility functions used throughout the application.

### Version and Build Information

```mermaid
graph TB
    subgraph "Version Management"
        SigDiggerHelpers["SigDiggerHelpers"]
        SigDiggerHelpers --> version["version()"]
        SigDiggerHelpers --> pkgversion["pkgversion()"]
        SigDiggerHelpers --> abiVersion["abiVersion()"]
    end
    
    subgraph "Build Constants"
        SIGDIGGER_VERSION_STRING["SIGDIGGER_VERSION_STRING"]
        SIGDIGGER_PKGVERSION["SIGDIGGER_PKGVERSION"]
        VERSION["__VERSION__"]
        DATE["__DATE__"]
        TIME["__TIME__"]
    end
    
    version --> SIGDIGGER_VERSION_STRING
    pkgversion --> SIGDIGGER_PKGVERSION
    SIGDIGGER_PKGVERSION --> VERSION
    SIGDIGGER_PKGVERSION --> DATE
    SIGDIGGER_PKGVERSION --> TIME
```

**Version Functions Reference**

| Function | Return Type | Description |
|----------|-------------|-------------|
| `SigDiggerHelpers::version()` | `QString` | Returns the version string from `SIGDIGGER_VERSION_STRING` |
| `SigDiggerHelpers::pkgversion()` | `QString` | Returns package version with build timestamp |
| `SigDiggerHelpers::instance()` | `SigDiggerHelpers*` | Returns singleton instance |

Sources: [include/SigDiggerHelpers.h:56-66](), [Misc/SigDiggerHelpers.cpp:56-66]()

### String Processing and Tokenization

The helpers provide command-line style string tokenization with quote handling:

```cpp
bool tokenize(QString const &command, QStringList &out)
```

**Tokenization Features:**
- Supports single and double quote escaping
- Handles nested quotes properly
- Returns `false` if quotes are unmatched
- Populates output `QStringList` with parsed tokens

Sources: [Misc/SigDiggerHelpers.cpp:79-134]()

### Global Property Expansion

Global properties can be embedded in strings using `%property%` syntax:

```cpp
QString expandGlobalProperties(QString const &original)
```

**Property Expansion Process:**
1. Searches for `%propertyname%` patterns
2. Looks up properties using `GlobalProperty::lookupProperty()`
3. Replaces with property values or error markers
4. Returns expanded string

Sources: [Misc/SigDiggerHelpers.cpp:506-540]()

## Audio Processing Reference

### Audio Demodulation Types

```mermaid
graph LR
    subgraph "AudioDemod Enum"
        AM["AM"]
        FM["FM"] 
        USB["USB"]
        LSB["LSB"]
        RAW["RAW"]
    end
    
    subgraph "String Conversion"
        strToDemod["strToDemod()"]
        demodToStr["demodToStr()"]
    end
    
    AM --> strToDemod
    FM --> strToDemod
    USB --> strToDemod
    LSB --> strToDemod
    RAW --> strToDemod
    
    strToDemod --> demodToStr
```

**Audio Demod Enumeration**

| Enum Value | String Representation | Description |
|------------|----------------------|-------------|
| `AudioDemod::AM` | `"AM"` | Amplitude Modulation |
| `AudioDemod::FM` | `"FM"` | Frequency Modulation |
| `AudioDemod::USB` | `"USB"` | Upper Sideband |
| `AudioDemod::LSB` | `"LSB"` | Lower Sideband |
| `AudioDemod::RAW` | `"RAW"` | Raw I/Q data |

Sources: [include/SigDiggerHelpers.h:39-45](), [Misc/SigDiggerHelpers.cpp:136-174]()

## File Format Support Reference

### Supported Signal File Formats

```mermaid
graph TB
    subgraph "Source Format Constants"
        AUTO["SUSCAN_SOURCE_FORMAT_AUTO"]
        RAW_FLOAT32["SUSCAN_SOURCE_FORMAT_RAW_FLOAT32"]
        RAW_UNSIGNED8["SUSCAN_SOURCE_FORMAT_RAW_UNSIGNED8"]
        RAW_SIGNED8["SUSCAN_SOURCE_FORMAT_RAW_SIGNED8"]
        RAW_SIGNED16["SUSCAN_SOURCE_FORMAT_RAW_SIGNED16"]
        WAV["SUSCAN_SOURCE_FORMAT_WAV"]
        SIGMF["SUSCAN_SOURCE_FORMAT_SIGMF"]
    end
    
    subgraph "File Extensions"
        raw_ext["*.raw, *.cf32"]
        u8_ext["*.u8, *.cu8"]
        s8_ext["*.s8, *.cs8"]
        s16_ext["*.s16, *.cs16"]
        wav_ext["*.wav"]
        sigmf_ext["*.sigmf-data, *.sigmf-meta"]
    end
    
    RAW_FLOAT32 --> raw_ext
    RAW_UNSIGNED8 --> u8_ext
    RAW_SIGNED8 --> s8_ext
    RAW_SIGNED16 --> s16_ext
    WAV --> wav_ext
    SIGMF --> sigmf_ext
```

**File Format Mapping Table**

| Format Constant | File Extensions | Data Type | Use Case |
|----------------|-----------------|-----------|----------|
| `SUSCAN_SOURCE_FORMAT_AUTO` | Various | Auto-detected | General file opening |
| `SUSCAN_SOURCE_FORMAT_RAW_FLOAT32` | `.raw`, `.cf32` | 32-bit float complex | High precision I/Q |
| `SUSCAN_SOURCE_FORMAT_RAW_UNSIGNED8` | `.u8`, `.cu8` | 8-bit unsigned complex | RTL-SDR format |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED8` | `.s8`, `.cs8` | 8-bit signed complex | Compact storage |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED16` | `.s16`, `.cs16` | 16-bit signed complex | SDR hardware format |
| `SUSCAN_SOURCE_FORMAT_WAV` | `.wav` | WAV audio | Audio signal analysis |
| `SUSCAN_SOURCE_FORMAT_SIGMF` | `.sigmf-data`, `.sigmf-meta` | SigMF standard | Standardized RF recordings |

Sources: [Default/SourceConfig/FileSourcePage.cpp:79-307](), [Misc/FileViewer.cpp:17-24]()

### Export Format Support

Sample export supports multiple output formats:

**Export Formats**
- **WAV**: Audio file export for demodulated signals
- **RAW**: Raw I/Q complex data
- **MATLAB (.m)**: MATLAB/Octave script format  
- **MAT**: MATLAB 5.0 MAT-file format
- **CSV**: Comma-separated values for coherent channel data

Sources: [Misc/SigDiggerHelpers.cpp:177-297]()

## User Interface Components Reference

### Main Window Structure

```mermaid
graph TB
    subgraph "MainWindow Layout"
        MainWindow["MainWindow"]
        centralWidget["centralWidget"]
        mainTab["mainTab (QTabWidget)"]
        menuBar["menuBar"]
        mainToolBar["mainToolBar"]
        helpToolBar["helpToolBar"]
        statusBar["statusBar"]
    end
    
    subgraph "Menu Structure"
        menuFile["menuFile (&File)"]
        menuView["menuView (&View)"]
        menuHelp["menuHelp (&Help)"]
        menuStart["menuStart (Start...)"]
        menuBandPlans["menuBand_plans (Band plans)"]
    end
    
    MainWindow --> centralWidget
    centralWidget --> mainTab
    MainWindow --> menuBar
    MainWindow --> mainToolBar
    MainWindow --> helpToolBar
    MainWindow --> statusBar
    
    menuBar --> menuFile
    menuBar --> menuView
    menuBar --> menuHelp
    menuFile --> menuStart
    menuView --> menuBandPlans
```

**Main UI Component Properties**

| Component | Object Name | Type | Properties |
|-----------|-------------|------|------------|
| Main Tab Widget | `mainTab` | `QTabWidget` | `tabPosition: South`, `tabsClosable: true` |
| Main Toolbar | `mainToolBar` | `QToolBar` | `iconSize: 24x24`, `movable: false` |
| Help Toolbar | `helpToolBar` | `QToolBar` | Separate toolbar for help actions |
| Central Widget | `centralWidget` | `QWidget` | Contains main tab widget |

Sources: [ui/MainWindow.ui:1-372]()

### Action Reference

**File Menu Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Start Capture | `actionStart_capture` | - | `:/icons/start-shiki.png` |
| Stop Capture | `actionStop_capture` | - | `:/icons/stop-shiki.png` |
| Run | `actionRun` | `Ctrl+R` | `:/icons/start-capture.png` |
| Quit | `actionQuit` | `Ctrl+Q` | `:/icons/application-exit.png` |
| Import Profile | `actionImport_profile` | - | `:/icons/document-import.png` |
| Export Profile | `actionExport_profile` | - | `:/icons/document-export.png` |
| Quick Connect | `actionQuick_connect` | `Ctrl+U` | `:/icons/network-device.png` |
| Replay File | `actionReplayFile` | `Ctrl+O` | `:/icons/media-playback-start.png` |

**View Menu Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Devices | `actionDevices` | `Ctrl+D` | `:/icons/devices.png` |
| Panoramic Spectrum | `actionPanoramicSpectrum` | `Ctrl+P` | `:/icons/panspect.png` |
| Settings | `actionOptions` | `Ctrl+S` | `:/icons/preferences-16.png` |
| Full Screen | `action_Full_screen` | `F11` | - |
| Log Messages | `actionLogMessages` | `Ctrl+L` | - |
| Background Tasks | `action_Background_tasks` | - | - |

**Toolbar Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Settings | `actionSetup` | - | `:/icons/preferences.png` |
| Add Bookmark | `actionAddBookmark` | `Ctrl+B` | `:/icons/bookmark-new.png` |
| Manage Bookmarks | `actionManageBookmarks` | `Ctrl+M` | `:/icons/stock_bookmark.png` |
| About | `actionAbout` | - | `:/icons/about.png` |

Sources: [ui/MainWindow.ui:160-365]()

## Icon Resources Reference

### Icon Categories

```mermaid
graph TB
    subgraph "Application Icons"
        app_icon["icon-color.png"]
        app_alpha["icon-alpha.png"]
        app_pro["icon-pro.png"]
        about_icon["icon-color-about.png"]
        splash["splash.png"]
    end
    
    subgraph "Control Icons"
        start["start-capture.png"]
        start_shiki["start-shiki.png"]
        stop_shiki["stop-shiki.png"]
        run["system-run.png"]
        preferences["preferences.png"]
    end
    
    subgraph "File Operations"
        import_doc["document-import.png"]
        export_doc["document-export.png"]
        save_doc["document-save.png"]
        media_start["media-playback-start.png"]
        media_stop["media-playback-stop.png"]
    end
    
    subgraph "Device Icons"
        devices["devices.png"]
        devices_unavail["devices-unavail.png"]
        network_device["network-device.png"]
        network_unavail["network-device-unavail.png"]
    end
    
    subgraph "Inspector Icons"
        ask_inspector["ask-inspector.svg"]
        fsk_inspector["fsk-inspector.svg"]
        psk_inspector["psk-inspector.svg"]
        rms_inspector["rms-inspector.svg"]
    end
```

**Core Application Icons**

| Resource Path | Usage | Description |
|---------------|-------|-------------|
| `:/icons/icon-color.png` | Main window icon | Primary application icon |
| `:/icons/splash.png` | Splash screen | Startup splash image |
| `:/icons/about.png` | About dialog | Help/about icon |
| `:/icons/preferences.png` | Settings | Main preferences icon |
| `:/icons/start-capture.png` | Run action | Capture start button |

**Inspector Type Icons**

| Resource Path | Inspector Type | Format |
|---------------|----------------|--------|
| `:/icons/ask-inspector.svg` | ASK modulation | SVG vector |
| `:/icons/fsk-inspector.svg` | FSK modulation | SVG vector |
| `:/icons/psk-inspector.svg` | PSK modulation | SVG vector |
| `:/icons/rms-inspector.svg` | RMS measurement | SVG vector |

**Audio Demodulation Icons**

| Resource Path | Demod Type | Format |
|---------------|------------|--------|
| `:/icons/am.svg` | AM demod | SVG vector |
| `:/icons/fm.svg` | FM demod | SVG vector |
| `:/icons/usb.svg` | USB demod | SVG vector |
| `:/icons/lsb.svg` | LSB demod | SVG vector |
| `:/icons/raw.svg` | Raw I/Q | SVG vector |
| `:/icons/nodemod.svg` | No demod | SVG vector |

Sources: [icons/Icons.qrc:1-66]()

## Palette and Color Management

### Palette System Reference

```mermaid
graph TB
    subgraph "Palette Management"
        SigDiggerHelpers_pal["SigDiggerHelpers"]
        deserializePalettes["deserializePalettes()"]
        populatePaletteCombo["populatePaletteCombo()"]
        getPalette["getPalette()"]
        getPaletteIndex["getPaletteIndex()"]
    end
    
    subgraph "Built-in Palettes"
        suscan_palette["Suscan palette"]
        gqrx_palette["Gqrx palette"]
        wf_gradient["wf_gradient (DefaultGradient)"]
    end
    
    subgraph "Suscan Integration"
        Singleton["Suscan::Singleton"]
        getFirstPalette["getFirstPalette()"]
        getLastPalette["getLastPalette()"]
    end
    
    SigDiggerHelpers_pal --> deserializePalettes
    deserializePalettes --> suscan_palette
    deserializePalettes --> gqrx_palette
    deserializePalettes --> Singleton
    
    suscan_palette --> wf_gradient
    gqrx_palette --> getGqrxPalette["getGqrxPalette()"]
    
    Singleton --> getFirstPalette
    Singleton --> getLastPalette
```

**Palette Management Functions**

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `deserializePalettes()` | Load built-in and Suscan palettes | `void` |
| `populatePaletteCombo(QComboBox*)` | Fill combo with palette options | `void` |
| `getPalette(int index)` | Get palette by index | `const Palette*` |
| `getPalette(std::string name)` | Get palette by name | `const Palette*` |
| `getPaletteIndex(std::string name)` | Find palette index by name | `int` |

**Built-in Palette Specifications**
- **Suscan**: Uses `wf_gradient` from `DefaultGradient.h`
- **Gqrx**: 5-level gradient (black→blue→cyan→yellow→red→white)
- **Custom**: Loaded from Suscan singleton configuration

Sources: [Misc/SigDiggerHelpers.cpp:300-428]()

## Timezone Management

### Timezone Stack Operations

The helpers provide timezone management for time-sensitive operations:

```cpp
void pushLocalTZ()      // Push local timezone
void pushUTCTZ()        // Push UTC timezone  
void pushTZ(const char *tz)  // Push specific timezone
bool popTZ()            // Pop timezone from stack
```

**Timezone Management Features:**
- Stack-based timezone switching
- Preserves original `TZ` environment variable
- Handles null timezone environments
- Automatic `tzset()` calls after changes

Sources: [Misc/SigDiggerHelpers.cpp:442-504]()

## Configuration Capability Constants

### Source Configuration Permissions

File-based sources have restricted capabilities compared to hardware sources:

```mermaid
graph TB
    subgraph "Permission Constants"
        PERM_ALL["SUSCAN_ANALYZER_PERM_ALL"]
        PERM_SET_BW["SUSCAN_ANALYZER_PERM_SET_BW"]
        PERM_SET_ANTENNA["SUSCAN_ANALYZER_PERM_SET_ANTENNA"]
        PERM_SET_PPM["SUSCAN_ANALYZER_PERM_SET_PPM"]
        PERM_SET_AGC["SUSCAN_ANALYZER_PERM_SET_AGC"]
    end
    
    subgraph "File Source Restrictions"
        no_bw["No bandwidth control"]
        no_antenna["No antenna selection"]
        no_ppm["No PPM correction"]
        no_agc["No AGC control"]
    end
    
    PERM_ALL --> FileCapabilities["File Source Capabilities"]
    FileCapabilities --> no_bw
    FileCapabilities --> no_antenna
    FileCapabilities --> no_ppm
    FileCapabilities --> no_agc
    
    PERM_SET_BW -.-> no_bw
    PERM_SET_ANTENNA -.-> no_antenna
    PERM_SET_PPM -.-> no_ppm
    PERM_SET_AGC -.-> no_agc
```

**File Source Capability Mask**
```cpp
uint64_t perms = SUSCAN_ANALYZER_PERM_ALL;
perms &= ~SUSCAN_ANALYZER_PERM_SET_BW;
perms &= ~SUSCAN_ANALYZER_PERM_SET_ANTENNA;
perms &= ~SUSCAN_ANALYZER_PERM_SET_PPM;
perms &= ~SUSCAN_ANALYZER_PERM_SET_AGC;
```

Sources: [Default/SourceConfig/FileSourcePage.cpp:158-169]()

---

# Page: UI Components Reference

# UI Components Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Default/GenericInspector/WaveformTab.ui](Default/GenericInspector/WaveformTab.ui)
- [Default/Source/SourceWidget.cpp](Default/Source/SourceWidget.cpp)
- [Default/Source/SourceWidget.h](Default/Source/SourceWidget.h)
- [Default/Source/SourceWidget.ui](Default/Source/SourceWidget.ui)
- [Default/Source/SourceWidgetFactory.cpp](Default/Source/SourceWidgetFactory.cpp)
- [Default/Source/SourceWidgetFactory.h](Default/Source/SourceWidgetFactory.h)
- [Default/SourceConfig/FileSourcePage.cpp](Default/SourceConfig/FileSourcePage.cpp)
- [Misc/FileViewer.cpp](Misc/FileViewer.cpp)
- [Misc/SigDiggerHelpers.cpp](Misc/SigDiggerHelpers.cpp)
- [icons/Icons.qrc](icons/Icons.qrc)
- [include/FileViewer.h](include/FileViewer.h)
- [include/SigDiggerHelpers.h](include/SigDiggerHelpers.h)
- [ui/MainWindow.ui](ui/MainWindow.ui)

</details>



This document provides a comprehensive reference for all user interface components in SigDigger, including their properties, usage patterns, and integration points. This serves as a technical guide for developers who need to understand, modify, or extend SigDigger's UI components.

For information about extending SigDigger with new UI components, see [Extending SigDigger](#5.3). For details about the application architecture and how UI components fit into the overall system, see [UI System and Mediation](#3.2).

## Main Application Window Structure

SigDigger's main window follows a standard Qt application layout with a central tabbed interface that hosts various analysis tools and widgets.

### MainWindow Components

The primary application window (`MainWindow`) contains the following structural elements:

```mermaid
graph TB
    MainWindow["MainWindow<br/>(QMainWindow)"] --> MenuBar["menuBar<br/>(QMenuBar)"]
    MainWindow --> ToolBars["Toolbars"]
    MainWindow --> CentralWidget["centralWidget<br/>(QWidget)"]
    MainWindow --> StatusBar["statusBar<br/>(QStatusBar)"]
    
    MenuBar --> FileMenu["menuFile<br/>(&File)"]
    MenuBar --> ViewMenu["menuView<br/>(&View)"]
    MenuBar --> HelpMenu["menuHelp<br/>(&Help)"]
    
    ToolBars --> MainToolBar["mainToolBar<br/>(Capture actions)"]
    ToolBars --> HelpToolBar["helpToolBar<br/>(Help)"]
    
    CentralWidget --> MainTab["mainTab<br/>(QTabWidget)"]
    
    FileMenu --> StartSubmenu["menuStart<br/>(Start...)"]
    FileMenu --> ImportExport["Import/Export Actions"]
    
    ViewMenu --> BandPlans["menuBand_plans<br/>(Band plans)"]
    ViewMenu --> ViewActions["View Actions"]
```

**Sources:** [ui/MainWindow.ui:1-372]()

### Key UI Actions

The main window defines several critical actions that drive the application's core functionality:

| Action | Shortcut | Purpose |
|--------|----------|---------|
| `actionRun` | Ctrl+R | Toggle signal capture |
| `actionSetup` | - | Open settings dialog |
| `actionDevices` | Ctrl+D | Open device configuration |
| `actionPanoramicSpectrum` | Ctrl+P | Open panoramic spectrum |
| `actionOptions` | Ctrl+S | Application settings |

**Sources:** [ui/MainWindow.ui:160-365]()

## Widget Factory System

SigDigger uses a sophisticated factory pattern to dynamically create and manage UI components. This system allows for extensible plugin architecture and runtime widget creation.

### Factory Hierarchy

```mermaid
graph TB
    ToolWidgetFactory["ToolWidgetFactory<br/>(Base Class)"] --> SourceWidgetFactory["SourceWidgetFactory"]
    ToolWidgetFactory --> AudioWidgetFactory["AudioWidgetFactory"]
    ToolWidgetFactory --> InspToolWidgetFactory["InspToolWidgetFactory"]
    
    InspectionWidgetFactory["InspectionWidgetFactory<br/>(Base Class)"] --> GenericInspectorFactory["GenericInspectorFactory"]
    InspectionWidgetFactory --> RMSInspectorFactory["RMSInspectorFactory"]
    
    SourceConfigWidgetFactory["SourceConfigWidgetFactory<br/>(Base Class)"] --> FileSourcePageFactory["FileSourcePageFactory"]
    SourceConfigWidgetFactory --> SoapySDRSourcePageFactory["SoapySDRSourcePageFactory"]
    
    TabWidgetFactory["TabWidgetFactory<br/>(Base Class)"] --> WaveformTabFactory["WaveformTabFactory"]
    TabWidgetFactory --> SpectrumTabFactory["SpectrumTabFactory"]
```

**Sources:** [Default/Source/SourceWidgetFactory.h:19-40](), [Default/Source/SourceWidgetFactory.cpp:19-44]()

### Widget Creation Pattern

All widgets follow a consistent factory-based creation pattern:

```mermaid
sequenceDiagram
    participant UIMediator
    participant Factory
    participant Widget
    participant Singleton
    
    UIMediator->>Singleton: getFirstFactory()
    Singleton->>Factory: iterate factories
    UIMediator->>Factory: make(mediator)
    Factory->>Widget: new Widget(factory, mediator)
    Widget->>UIMediator: return widget instance
```

**Sources:** [Default/Source/SourceWidgetFactory.cpp:30-34]()

## Core UI Components

### SourceWidget

The `SourceWidget` is one of the most complex UI components, providing comprehensive control over signal sources and capture parameters.

#### SourceWidget Architecture

```mermaid
graph TB
    SourceWidget["SourceWidget<br/>(ToolWidget)"] --> UI["Ui::SourcePanel"]
    SourceWidget --> Config["SourceWidgetConfig"]
    SourceWidget --> DataSaver["DataSaverUI"]
    SourceWidget --> GainControls["DeviceGain[]"]
    
    UI --> SampleRateDisplay["Sample Rate Display"]
    UI --> ProcessingRateDisplay["Processing Rate Display"]
    UI --> GainsFrame["gainsFrame<br/>(Dynamic Gains)"]
    UI --> AutoGainFrame["autoGainFrame<br/>(Gain Presets)"]
    UI --> ReplayWidget["replayWidget<br/>(History Controls)"]
    UI --> DataSaverFrame["dataSaverFrame<br/>(Recording)"]
    
    GainsFrame --> GainGridLayout["gainGridLayout<br/>(QGridLayout)"]
    AutoGainFrame --> AutoGainCombo["autoGainCombo"]
    AutoGainFrame --> AutoGainSlider["autoGainSlider"]
    
    ReplayWidget --> AllocHistoryCheck["allocHistoryCheck"]
    ReplayWidget --> ReplayButton["replayButton"]
    ReplayWidget --> ReplayTimeProgress["replayTimeProgress"]
```

**Sources:** [Default/Source/SourceWidget.h:74-200](), [Default/Source/SourceWidget.ui:1-514]()

#### Key SourceWidget Properties

| Property | Type | Purpose |
|----------|------|---------|
| `throttle` | bool | Enable sample rate throttling |
| `throttleRate` | unsigned int | Target throttle rate in sps |
| `dcRemove` | bool | Enable DC component removal |
| `iqRev` | bool | Swap I/Q channels |
| `agcEnabled` | bool | Enable hardware AGC |
| `gainPresetEnabled` | bool | Use gain presets instead of manual gains |

**Sources:** [Default/Source/SourceWidget.h:52-72]()

### FileSourcePage

Configuration widget for file-based signal sources with support for various formats.

#### Supported File Formats

```mermaid
graph LR
    FileSourcePage["FileSourcePage"] --> FormatCombo["formatCombo<br/>(QComboBox)"]
    
    FormatCombo --> Auto["AUTO<br/>(Auto-detect)"]
    FormatCombo --> Float32["RAW_FLOAT32<br/>(*.raw, *.cf32)"]
    FormatCombo --> U8["RAW_UNSIGNED8<br/>(*.u8, *.cu8)"]
    FormatCombo --> S8["RAW_SIGNED8<br/>(*.s8, *.cs8)"]
    FormatCombo --> S16["RAW_SIGNED16<br/>(*.s16, *.cs16)"]
    FormatCombo --> WAV["WAV<br/>(*.wav)"]
    FormatCombo --> SigMF["SIGMF<br/>(*.sigmf-data, *.sigmf-meta)"]
```

**Sources:** [Default/SourceConfig/FileSourcePage.cpp:79-107](), [Default/SourceConfig/FileSourcePage.cpp:192-246]()

## Custom Widget Components

SigDigger includes several custom widgets that extend Qt's standard widget set for specialized signal processing applications.

### Specialized Input Widgets

| Widget Class | Purpose | Key Properties |
|--------------|---------|----------------|
| `FrequencySpinBox` | Frequency input with unit formatting | Units display, range validation |
| `ContextAwareSpinBox` | Enhanced double spin box | Context-sensitive behavior |
| `Constellation` | IQ constellation display | Real-time signal visualization |

**Sources:** [Default/Source/SourceWidget.ui:96-97](), [Default/Source/SourceWidget.ui:217-233](), [Default/GenericInspector/WaveformTab.ui:386-413]()

### Waveform Analysis Components

The waveform analysis interface provides comprehensive tools for time-domain signal inspection.

```mermaid
graph TB
    WaveformTab["WaveformTab"] --> ToolButtons["Control Buttons"]
    WaveformTab --> DisplayArea["Waveform Display"]
    WaveformTab --> SidePanel["Configuration Panel"]
    
    ToolButtons --> RecordButton["recordButton<br/>(Toggle Recording)"]
    ToolButtons --> SaveButton["saveButton<br/>(Save Data)"]
    ToolButtons --> ClearButton["clearButton<br/>(Clear Buffer)"]
    ToolButtons --> FitButton["fitButton<br/>(Auto-fit)"]
    
    SidePanel --> Constellation["constellation<br/>(IQ Display)"]
    SidePanel --> PaletteCombo["paletteCombo<br/>(Color Scheme)"]
    SidePanel --> ComponentCombo["componentCombo<br/>(I/Q/Both)"]
    SidePanel --> SelectionControls["Fine-tune Controls"]
    
    SelectionControls --> PeriodicSelection["periodicSelectionCheck"]
    SelectionControls --> LockButton["lockButton"]
```

**Sources:** [Default/GenericInspector/WaveformTab.ui:1-1919]()

## Helper Components and Utilities

### SigDiggerHelpers

The `SigDiggerHelpers` class provides various utility functions for UI operations and data management.

#### Key Helper Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `populatePaletteCombo()` | Fill combo box with color palettes | `QComboBox *combo` |
| `populateAntennaCombo()` | Fill combo box with antenna options | `Suscan::Source::Config &profile, QComboBox *combo` |
| `openSaveSamplesDialog()` | Show file save dialog for samples | Various sample data parameters |
| `tokenize()` | Parse command strings | `QString const &command, QStringList &out` |

**Sources:** [include/SigDiggerHelpers.h:93-110](), [Misc/SigDiggerHelpers.cpp:354-369]()

#### Palette Management

```mermaid
graph LR
    SigDiggerHelpers["SigDiggerHelpers"] --> PaletteVector["m_palettes<br/>(std::vector<Palette>)"]
    SigDiggerHelpers --> GqrxPalette["m_gqrxPalette<br/>(Built-in Palette)"]
    
    PaletteVector --> SuscanPalette["Suscan Default"]
    PaletteVector --> GqrxBuiltin["Gqrx Compatible"]
    PaletteVector --> CustomPalettes["User Palettes"]
    
    SigDiggerHelpers --> PopulateCombo["populatePaletteCombo()"]
    PopulateCombo --> ComboBox["QComboBox<br/>(with thumbnails)"]
```

**Sources:** [Misc/SigDiggerHelpers.cpp:337-351](), [Misc/SigDiggerHelpers.cpp:354-369]()

### Icon Resources

SigDigger includes a comprehensive icon system for consistent visual representation across the application.

#### Icon Categories

| Category | Examples | Usage |
|----------|----------|-------|
| Application | `icon-color.png`, `splash.png` | Main app branding |
| Actions | `start-capture.png`, `stop-capture.png` | Toolbar buttons |
| UI Controls | `preferences.png`, `devices.png` | Menu items |
| Status | `warning.png`, `critical.png` | Status indicators |
| Navigation | `zoom-fit.png`, `view-restore.png` | View controls |

**Sources:** [icons/Icons.qrc:1-67]()

## Configuration and State Management

### Widget Configuration Pattern

All major widgets implement the `Suscan::Serializable` interface for persistent configuration:

```mermaid
graph TB
    SerializableWidget["Widget<br/>(Suscan::Serializable)"] --> AllocConfig["allocConfig()<br/>(Create Config Object)"]
    SerializableWidget --> ApplyConfig["applyConfig()<br/>(Load Saved Settings)"]
    SerializableWidget --> Serialize["serialize()<br/>(Save Current State)"]
    SerializableWidget --> Deserialize["deserialize()<br/>(Load Saved State)"]
    
    ConfigObject["Config Object"] --> Serialize
    Deserialize --> ConfigObject
    
    AllocConfig --> ConfigObject
    ConfigObject --> ApplyConfig
```

**Sources:** [Default/Source/SourceWidget.h:158-159](), [Default/Source/SourceWidget.cpp:878-907]()

### Event Handling

Widgets use Qt's signal-slot mechanism extensively for UI event handling:

```mermaid
graph LR
    UIControl["UI Control<br/>(QWidget)"] --> Signal["Signal<br/>(stateChanged, valueChanged, etc.)"]
    Signal --> Slot["Widget Slot<br/>(onControlChanged)"]
    Slot --> Logic["Update Logic"]
    Logic --> ConfigUpdate["Update Configuration"]
    Logic --> UIRefresh["Refresh Other UI Elements"]
```

**Sources:** [Default/Source/SourceWidget.cpp:173-262]()

This comprehensive reference covers all major UI components in SigDigger, from the main application window down to specialized custom widgets. The factory-based architecture ensures consistent patterns across all components while allowing for extensibility through the plugin system.

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Settings/ProfileConfigTab.cpp](Settings/ProfileConfigTab.cpp)
- [Suscan/Source.cpp](Suscan/Source.cpp)
- [include/ConfigDialog.h](include/ConfigDialog.h)
- [include/ProfileConfigTab.h](include/ProfileConfigTab.h)
- [include/Suscan/Source.h](include/Suscan/Source.h)
- [ui/Config.ui](ui/Config.ui)
- [ui/LocationConfigTab.ui](ui/LocationConfigTab.ui)
- [ui/ProfileConfigTab.ui](ui/ProfileConfigTab.ui)

</details>



This document provides comprehensive reference documentation for all configuration options, settings, and parameters available in SigDigger. It covers the configuration system architecture, available settings categories, parameter descriptions, and the persistence mechanisms used to store and retrieve configuration data.

For information about building and extending the configuration system, see [Development Guide](#5). For details about the UI components that present these configuration options, see [UI Components Reference](#6.1).

## Configuration System Architecture

SigDigger uses a hierarchical configuration system where settings are organized into specialized configuration objects, each managed by dedicated UI tabs within the main configuration dialog.

```mermaid
graph TB
    ConfigDialog["ConfigDialog"] --> ProfileConfigTab["ProfileConfigTab<br/>(Source Settings)"]
    ConfigDialog --> ColorConfigTab["ColorConfigTab<br/>(Color Schemes)"]
    ConfigDialog --> AudioConfigTab["AudioConfigTab<br/>(Audio Settings)"]
    ConfigDialog --> GuiConfigTab["GuiConfigTab<br/>(GUI Preferences)"]
    ConfigDialog --> LocationConfigTab["LocationConfigTab<br/>(Geographic Location)"]
    ConfigDialog --> TLESourceTab["TLESourceTab<br/>(Satellite Data)"]
    ConfigDialog --> RemoteControlTab["RemoteControlTab<br/>(Remote Control)"]
    
    ProfileConfigTab --> SourceConfig["Suscan::Source::Config"]
    ColorConfigTab --> ColorConfig["ColorConfig"]
    AudioConfigTab --> AudioConfig["AudioConfig"]
    GuiConfigTab --> GuiConfig["GuiConfig"]
    LocationConfigTab --> Location["Suscan::Location"]
    TLESourceTab --> TLESourceConfig["TLESourceConfig"]
    RemoteControlTab --> RemoteControlConfig["RemoteControlConfig"]
    
    SourceConfig --> DeviceSpec["Suscan::DeviceSpec"]
    SourceConfig --> AnalyzerParams["Suscan::AnalyzerParams"]
```

Sources: [include/ConfigDialog.h:46-62](), [Settings/ProfileConfigTab.cpp:659-688]()

## Configuration Data Flow

Configuration data flows between the UI components, configuration objects, and the persistence layer through a well-defined pattern:

```mermaid
flowchart TD
    UIComponents["UI Components<br/>(ConfigTabs)"] --> ConfigObjects["Configuration Objects<br/>(Source::Config, ColorConfig, etc.)"]
    ConfigObjects --> Singleton["Suscan::Singleton<br/>(Global State Manager)"]
    Singleton --> ConfigContext["ConfigContext<br/>(Serialization Layer)"]
    ConfigContext --> SuscanObject["Suscan::Object<br/>(Persistent Storage)"]
    
    SuscanObject --> FileSystem["Configuration Files<br/>(.suconfig, profiles)"]
    
    UIMediator["UIMediator"] --> ConfigObjects
    ConfigObjects --> UIMediator
    
    subgraph "Change Detection"
        ConfigTab["ConfigTab::hasChanged()"] --> RestartLogic["Restart Detection Logic"]
        RestartLogic --> SourceRestart["Source Restart Required"]
    end
    
    UIComponents --> ConfigTab
```

Sources: [Settings/ProfileConfigTab.cpp:46-53](), [include/ConfigDialog.h:64-67](), [Settings/ProfileConfigTab.cpp:383-407]()

## Source Configuration (`ProfileConfigTab`)

The source configuration is the most complex configuration area, managing signal source parameters, analyzer settings, and device-specific options.

### Core Source Parameters

| Parameter | Type | Description | UI Control |
|-----------|------|-------------|------------|
| `frequency` | `SUFREQ` | Center frequency in Hz | `FrequencySpinBox` |
| `lnbFreq` | `SUFREQ` | LNB frequency offset | `FrequencySpinBox` |
| `sampleRate` | `unsigned int` | Sample rate in samples/second | `QComboBox`/`FrequencySpinBox` |
| `decimation` | `unsigned int` | Decimation factor (1, 2, 4, 8, etc.) | `QComboBox` |
| `ppm` | `SUFLOAT` | Frequency correction in PPM | `ContextAwareSpinBox` |
| `dcRemove` | `bool` | Enable DC removal | `QCheckBox` |
| `iqBalance` | `bool` | Enable I/Q balance correction | `QCheckBox` |

Sources: [include/Suscan/Source.h:70-91](), [ui/ProfileConfigTab.ui:32-477]()

### Device Specification

The `DeviceSpec` object encapsulates device-specific parameters:

```mermaid
graph TB
    DeviceSpec["Suscan::DeviceSpec"] --> Analyzer["analyzer<br/>(local/remote)"]
    DeviceSpec --> Source["source<br/>(soapysdr/file/etc.)"]
    DeviceSpec --> Traits["traits<br/>(device-specific params)"]
    
    LocalAnalyzer["Local Analyzer"] --> SoapySDR["SoapySDR Devices"]
    LocalAnalyzer --> FileSource["File Sources"]
    LocalAnalyzer --> NetworkSource["Network Sources"]
    
    RemoteAnalyzer["Remote Analyzer"] --> HostPort["host:port"]
    RemoteAnalyzer --> Authentication["user/password"]
    RemoteAnalyzer --> MulticastConfig["Multicast Settings"]
```

Sources: [Settings/ProfileConfigTab.cpp:311-355](), [Settings/ProfileConfigTab.cpp:833-847]()

### Sample Rate Control

The sample rate configuration uses a dual-mode system:

```mermaid
graph TB
    SampleRateControl["Sample Rate Control"] --> HintSystem["sampRateCtlHint()"]
    HintSystem --> ListMode["SAMPLE_RATE_CTL_HINT_LIST<br/>(Device-provided rates)"]
    HintSystem --> ManualMode["SAMPLE_RATE_CTL_HINT_MANUAL<br/>(User-specified rate)"]
    
    ListMode --> SampleRateCombo["sampleRateCombo<br/>(Predefined rates)"]
    ManualMode --> SampleRateSpinBox["sampleRateSpinBox<br/>(Manual entry)"]
    
    OverrideCheck["overrideCheck"] --> ManualMode
    
    DeviceCapabilities["Device Capabilities"] --> HintSystem
```

Sources: [Settings/ProfileConfigTab.cpp:145-156](), [Settings/ProfileConfigTab.cpp:126-137](), [ui/ProfileConfigTab.ui:176-277]()

### Source Type Management

SigDigger supports multiple source types through a factory pattern:

```mermaid
graph TB
    SourceConfigWidgetFactory["SourceConfigWidgetFactory"] --> FileSourcePageFactory["FileSourcePageFactory"]
    SourceConfigWidgetFactory --> SoapySDRSourcePageFactory["SoapySDRSourcePageFactory"]
    SourceConfigWidgetFactory --> OtherFactories["Other Source Factories"]
    
    ProfileConfigTab --> ConfigWidgets["m_configWidgets<br/>(QHash by type)"]
    ConfigWidgets --> CurrentWidget["m_currentConfigWidget"]
    
    SourceTypeCombo["sourceTypeCombo"] --> SelectSourceType["selectSourceType()"]
    SelectSourceType --> CurrentWidget
    
    CurrentWidget --> ActivateWidget["activateWidget()"]
    CurrentWidget --> RefreshSampRates["refreshSampRates()"]
```

Sources: [Settings/ProfileConfigTab.cpp:92-123](), [Settings/ProfileConfigTab.cpp:703-732]()

## Remote Analyzer Configuration

Remote analyzer configuration allows connecting to SigDigger instances running on other machines:

### Connection Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| Manual Host/Port | Direct connection specification | `host`, `port`, `user`, `password` |
| Network Profile | Pre-discovered remote devices | Device UUID from `remoteDeviceCombo` |

### Multicast Support

```mermaid
graph TB
    RemoteConfig["Remote Configuration"] --> ConnectionType["Connection Type"]
    ConnectionType --> HostPortRadio["useHostPortRadio<br/>(Manual)"]
    ConnectionType --> NetworkProfileRadio["useNetworkProfileRadio<br/>(Discovered)"]
    
    RemoteConfig --> MulticastConfig["Multicast Configuration"]
    MulticastConfig --> McCheck["mcCheck<br/>(Enable multicast)"]
    MulticastConfig --> McInterface["mcInterfaceEdit<br/>(Interface IP)"]
    
    DeviceFacade["Suscan::DeviceFacade"] --> DiscoverAll["discoverAll()"]
    DiscoverAll --> RemoteDeviceCombo["remoteDeviceCombo"]
```

Sources: [Settings/ProfileConfigTab.cpp:1025-1040](), [ui/ProfileConfigTab.ui:622-788]()

## Configuration Persistence

### Profile Management

Source configurations can be saved as named profiles:

```mermaid
graph TB
    ProfileManagement["Profile Management"] --> LoadProfile["Load Profile"]
    ProfileManagement --> SaveProfile["Save Profile"]
    
    LoadProfile --> ProfileCombo["profileCombo"]
    ProfileCombo --> SuscanSingleton["Suscan::Singleton::getProfile()"]
    
    SaveProfile --> SaveProfileDialog["SaveProfileDialog"]
    SaveProfileDialog --> ProfileName["Profile Name Validation"]
    ProfileName --> SuscanSingleton2["Suscan::Singleton::saveProfile()"]
    
    SuscanSingleton --> ConfigSerialization["Config Serialization"]
    SuscanSingleton2 --> ConfigSerialization
    ConfigSerialization --> SuscanObject["Suscan::Object"]
```

Sources: [Settings/ProfileConfigTab.cpp:56-66](), [Settings/ProfileConfigTab.cpp:992-1023]()

### Configuration Serialization

Configuration objects implement serialization through the `Suscan::Object` system:

```cpp
Suscan::Object Source::Config::serialize()
```

This method converts configuration state to a format suitable for persistent storage.

Sources: [Suscan/Source.cpp:129-139]()

## Location Configuration (`LocationConfigTab`)

Geographic location settings are required for accurate Doppler correction of satellite signals:

### Location Parameters

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `latitude` | `double` | -90° to +90° | North/South position |
| `longitude` | `double` | -180° to +180° | East/West position |
| `altitude` | `double` | -500m to 999999m | Height above sea level |
| `cityName` | `string` | - | Location name |
| `country` | `string` | - | Country selection |

Sources: [ui/LocationConfigTab.ui:85-221]()

## Configuration Change Detection

The configuration system implements change detection to determine when settings modifications require application restart:

```mermaid
graph TB
    ConfigChange["Configuration Change"] --> ChangeType["Change Type Analysis"]
    ChangeType --> ModifiedFlag["m_modified = true"]
    ChangeType --> RestartFlag["m_needsRestart = true"]
    
    RestartFlag --> SourceRestart["Source Restart Required"]
    RestartFlag --> AnalyzerRestart["Analyzer Restart Required"]
    
    ConfigTab["ConfigTab::hasChanged()"] --> ModifiedFlag
    ConfigTab --> ShouldRestart["shouldRestart()"]
    ShouldRestart --> RestartFlag
    
    ConfigChanged["configChanged(bool restart)"] --> EmitChanged["emit changed()"]
```

Sources: [Settings/ProfileConfigTab.cpp:46-53](), [Settings/ProfileConfigTab.cpp:397-407]()

## Time and Frequency Settings

### Time Configuration

For non-real-time sources (file playback), SigDigger allows setting the source start time:

- `sourceTimeEdit`: Date/time picker for source start time
- `sourceTimeIsUTCCheck`: Specify whether time is UTC or local time

### Frequency Limits

Frequency limits are dynamically determined based on the selected source and LNB frequency:

```cpp
void ProfileConfigTab::refreshFrequencyLimits()
{
  SUFREQ lnbFreq = ui->lnbSpinBox->value();
  qint64 devMinFreq = -300000000000;
  qint64 devMaxFreq = +300000000000;

  if (m_currentConfigWidget != nullptr)
    m_currentConfigWidget->getNativeFrequencyLimits(devMinFreq, devMaxFreq);

  BLOCKSIG(ui->frequencySpinBox, setMinimum(devMinFreq + lnbFreq));
  BLOCKSIG(ui->frequencySpinBox, setMaximum(devMaxFreq + lnbFreq));
}
```

Sources: [Settings/ProfileConfigTab.cpp:234-245](), [ui/ProfileConfigTab.ui:433-457]()

---

# Page: File Formats and Internationalization

# File Formats and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Audio/AudioFileSaver.cpp](Audio/AudioFileSaver.cpp)
- [Default/Inspection/InspToolWidgetFactory.cpp](Default/Inspection/InspToolWidgetFactory.cpp)
- [Default/Inspection/InspToolWidgetFactory.h](Default/Inspection/InspToolWidgetFactory.h)
- [Default/SourceConfig/FileSourcePage.cpp](Default/SourceConfig/FileSourcePage.cpp)
- [Misc/FileViewer.cpp](Misc/FileViewer.cpp)
- [Misc/SigDiggerHelpers.cpp](Misc/SigDiggerHelpers.cpp)
- [i18n/SigDigger_en_US.ts](i18n/SigDigger_en_US.ts)
- [i18n/SigDigger_zh_CN.ts](i18n/SigDigger_zh_CN.ts)
- [include/FileViewer.h](include/FileViewer.h)
- [include/SigDiggerHelpers.h](include/SigDiggerHelpers.h)
- [main.cpp](main.cpp)

</details>



This document covers SigDigger's support for various signal file formats, data export capabilities, and internationalization system. It details the supported input formats for signal analysis, export options for processed data, and the translation infrastructure that enables multi-language support.

For information about configuration file management and application settings, see [Configuration Reference](#6.2). For details about extending SigDigger with new widgets and functionality, see [Extending SigDigger](#5.3).

## Supported Signal File Formats

SigDigger supports multiple signal file formats for input through the `FileSourcePage` component. The application can automatically detect formats or allow manual format specification.

### Input Format Support

```mermaid
graph TD
    FileDialog["File Selection Dialog"] --> FormatDetection["Format Detection"]
    FormatDetection --> AutoFormat["SUSCAN_SOURCE_FORMAT_AUTO"]
    FormatDetection --> RawFloat32["Raw Float32<br/>(.raw, .cf32)"]
    FormatDetection --> RawUnsigned8["Raw Unsigned 8-bit<br/>(.u8, .cu8)"]
    FormatDetection --> RawSigned8["Raw Signed 8-bit<br/>(.s8, .cs8)"]
    FormatDetection --> RawSigned16["Raw Signed 16-bit<br/>(.s16, .cs16)"]
    FormatDetection --> WAV["WAV Files<br/>(.wav)"]
    FormatDetection --> SigMF["SigMF Recordings<br/>(.sigmf-data, .sigmf-meta)"]
    
    AutoFormat --> MetadataGuess["guessMetadata()"]
    RawFloat32 --> Processing["Signal Processing"]
    RawUnsigned8 --> Processing
    RawSigned8 --> Processing
    RawSigned16 --> Processing
    WAV --> Processing
    SigMF --> Processing
    MetadataGuess --> Processing
```

The format detection is handled in `FileSourcePage::onBrowseCaptureFile()` which presents appropriate file filters based on the selected format. The `FileSourcePage::guessParamsFromFileName()` method attempts to extract metadata including sample rate, frequency, and format from file names and content.

| Format Constant | File Extensions | Description |
|----------------|----------------|-------------|
| `SUSCAN_SOURCE_FORMAT_AUTO` | All supported | Automatic format detection |
| `SUSCAN_SOURCE_FORMAT_RAW_FLOAT32` | .raw, .cf32 | 32-bit complex float samples |
| `SUSCAN_SOURCE_FORMAT_RAW_UNSIGNED8` | .u8, .cu8 | 8-bit unsigned complex samples |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED8` | .s8, .cs8 | 8-bit signed complex samples |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED16` | .s16, .cs16 | 16-bit signed complex samples |
| `SUSCAN_SOURCE_FORMAT_WAV` | .wav | Standard WAV audio format |
| `SUSCAN_SOURCE_FORMAT_SIGMF` | .sigmf-data, .sigmf-meta | SigMF signal metadata format |

**Sources:** [Default/SourceConfig/FileSourcePage.cpp:192-246](), [Default/SourceConfig/FileSourcePage.cpp:113-156]()

### File Viewer Integration

The `FileViewer` class provides a standalone signal file inspection tool that supports memory-mapped file access for large files.

```mermaid
graph LR
    FileViewer["FileViewer"] --> QFileDialog["QFileDialog"]
    QFileDialog --> FileSelection["File Selection"]
    FileSelection --> ConfigSetup["Suscan::Source::Config"]
    ConfigSetup --> MetadataGuess["guessMetadata()"]
    MetadataGuess --> ValidationCheck["Format Validation"]
    ValidationCheck --> MemoryMapping["Memory Mapping"]
    MemoryMapping --> TimeWindow["TimeWindow Display"]
```

The `FileViewer::processFile()` method validates that files are in float32 format for direct memory mapping, as format conversion on-the-fly is not supported for performance reasons.

**Sources:** [Misc/FileViewer.cpp:41-121](), [include/FileViewer.h:28-44]()

## Export Formats and Utilities

SigDigger provides multiple export options for processed signal data through the `SigDiggerHelpers` utility functions.

### Sample Export Options

```mermaid
graph TD
    ExportDialog["Export Sample Dialog"] --> FormatSelection["Format Selection"]
    FormatSelection --> WAVExport["Audio File (.wav)"]
    FormatSelection --> RawExport["Raw I/Q Data (.raw)"]
    FormatSelection --> MatlabScript["MATLAB Script (.m)"]
    FormatSelection --> MatlabMat["MATLAB MAT-file (.mat)"]
    
    WAVExport --> ExportSamplesTask["ExportSamplesTask"]
    RawExport --> ExportSamplesTask
    MatlabScript --> ExportSamplesTask
    MatlabMat --> ExportSamplesTask
    
    ExportSamplesTask --> MultitaskController["Suscan::MultitaskController"]
    
    CoherentExport["Coherent Channel Export"] --> CSVExport["CSV Format (.csv)"]
    CSVExport --> ExportCSVTask["ExportCSVTask"]
    ExportCSVTask --> MultitaskController
```

The export system uses background tasks through the `MultitaskController` for large data operations to maintain UI responsiveness.

**Sources:** [Misc/SigDiggerHelpers.cpp:177-241](), [Misc/SigDiggerHelpers.cpp:244-297]()

### Audio File Export

Audio export functionality is handled by the `AudioFileSaver` class, which saves demodulated audio to WAV files.

```mermaid
graph LR
    AudioDemod["Audio Demodulation"] --> AudioFileSaver["AudioFileSaver"]
    AudioFileSaver --> AudioFileWriter["AudioFileWriter"]
    AudioFileWriter --> SndFile["libsndfile (SF_FORMAT_WAV)"]
    SndFile --> WAVOutput["16-bit PCM WAV File"]
    
    AudioParams["AudioFileParams"] --> Modulation["AM/FM/USB/LSB/RAW"]
    AudioParams --> Frequency["Center Frequency"]
    AudioParams --> SampleRate["Sample Rate"]
    AudioParams --> SavePath["Output Directory"]
```

The `AudioFileWriter` automatically generates unique filenames based on modulation type, frequency, and sample rate to prevent overwrites.

**Sources:** [Audio/AudioFileSaver.cpp:26-180](), [Audio/AudioFileSaver.cpp:82-92]()

## Internationalization System

SigDigger implements internationalization using Qt's translation system with support for multiple languages.

### Translation Loading Process

```mermaid
graph TD
    AppStart["Application Startup"] --> QLocale["QLocale Detection"]
    QLocale --> TranslatorCreate["QTranslator Creation"]
    TranslatorCreate --> LoadAttempt["translator.load()"]
    LoadAttempt --> ResourcePath[":/i18n Resource Path"]
    ResourcePath --> FilePattern["SigDigger_<locale>.ts"]
    
    LoadAttempt --> Success{"Load Success?"}
    Success -->|Yes| InstallTranslator["app.installTranslator()"]
    Success -->|No| FallbackEnglish["Fallback to English"]
    
    InstallTranslator --> LocalizedUI["Localized UI"]
    FallbackEnglish --> EnglishUI["English UI"]
```

The translation loading is handled in `main.cpp` where the application attempts to load translations based on the system locale, falling back to English if the translation is not found.

**Sources:** [main.cpp:201-205]()

### Supported Languages

| Language | Locale Code | Translation File | Status |
|----------|-------------|------------------|---------|
| English (US) | en_US | `SigDigger_en_US.ts` | Base language |
| Chinese (Simplified) | zh_CN | `SigDigger_zh_CN.ts` | Complete translation |

The translation files contain UI text translations for all major interface components including:
- Main window menus and toolbars
- Configuration dialogs and tabs
- Audio configuration panels
- Color scheme settings
- Profile management
- Remote control interfaces

**Sources:** [i18n/SigDigger_zh_CN.ts:1-1016](), [i18n/SigDigger_en_US.ts:1-50]()

### Translation File Structure

Translation files use Qt's TS format with context-based organization:

```xml
<context>
    <name>MainWindow</name>
    <message>
        <location filename="ui/MainWindow.ui" line="14"/>
        <source>SigDigger</source>
        <translation type="finished">SigDigger</translation>
    </message>
</context>
```

Each context groups related UI elements, and messages include source location references for maintainability.

**Sources:** [i18n/SigDigger_zh_CN.ts:4-25]()

## File Format Detection and Metadata

SigDigger implements intelligent format detection and metadata extraction for signal files.

### Metadata Extraction Process

```mermaid
graph TD
    FileInput["Signal File Input"] --> ConfigGuess["config.guessMetadata()"]
    ConfigGuess --> MetadataStruct["suscan_source_metadata"]
    
    MetadataStruct --> GuessFlags["Guess Flags Check"]
    GuessFlags --> StartTime["SUSCAN_SOURCE_CONFIG_GUESS_START_TIME"]
    GuessFlags --> SampleRate["SUSCAN_SOURCE_CONFIG_GUESS_SAMP_RATE"]
    GuessFlags --> Frequency["SUSCAN_SOURCE_CONFIG_GUESS_FREQ"]
    GuessFlags --> Format["SUSCAN_SOURCE_CONFIG_GUESS_FORMAT"]
    
    StartTime --> TimeUpdate["setStartTime()"]
    SampleRate --> RateUpdate["setSampleRate()"]
    Frequency --> FreqUpdate["setFreq() + setLnbFreq()"]
    Format --> FormatUpdate["setFormat()"]
    
    TimeUpdate --> ConfigUpdate["Configuration Update"]
    RateUpdate --> ConfigUpdate
    FreqUpdate --> ConfigUpdate
    FormatUpdate --> ConfigUpdate
```

The metadata detection system can extract timing information, sample rates, center frequencies, and storage formats from well-formed signal files.

**Sources:** [Default/SourceConfig/FileSourcePage.cpp:122-150]()

## Helper Utilities

The `SigDiggerHelpers` class provides various utility functions for file operations and data processing.

### Key Helper Functions

```mermaid
graph LR
    SigDiggerHelpers["SigDiggerHelpers"] --> FileOps["File Operations"]
    SigDiggerHelpers --> StringOps["String Operations"]
    SigDiggerHelpers --> AudioOps["Audio Operations"]
    SigDiggerHelpers --> PaletteOps["Palette Operations"]
    
    FileOps --> SaveSamples["openSaveSamplesDialog()"]
    FileOps --> SaveCoherent["openSaveCoherentSamplesDialog()"]
    
    StringOps --> Tokenize["tokenize()"]
    StringOps --> ExpandProps["expandGlobalProperties()"]
    
    AudioOps --> DemodConvert["strToDemod() / demodToStr()"]
    
    PaletteOps --> PopulatePalette["populatePaletteCombo()"]
    PaletteOps --> GetPalette["getPalette()"]
```

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `openSaveSamplesDialog()` | Export sample data dialog | SUCOMPLEX array → File export |
| `tokenize()` | Command line parsing | QString → QStringList |
| `expandGlobalProperties()` | Variable expansion | QString with %vars% → Expanded string |
| `strToDemod()` / `demodToStr()` | Audio demodulation conversion | String ↔ AudioDemod enum |
| `populatePaletteCombo()` | UI palette population | QComboBox setup |

The class implements a singleton pattern with static helper methods for common operations across the application.

**Sources:** [Misc/SigDiggerHelpers.cpp:47-540](), [include/SigDiggerHelpers.h:47-110]()

### Global Property Expansion

The `expandGlobalProperties()` function provides template-like variable expansion for strings using the pattern `%variable%`:

```cpp
QString expandGlobalProperties(QString const &original);
```

This allows dynamic content generation in configuration files and UI elements where runtime values need to be inserted into template strings.

**Sources:** [Misc/SigDiggerHelpers.cpp:506-540]()