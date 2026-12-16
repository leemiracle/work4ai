<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 2 Getting Started · fetched 2026-11-16 -->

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

