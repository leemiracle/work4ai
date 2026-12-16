<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 9 Build & Deployment · fetched 2026-11-16 -->

# Build & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.travis.yml](.travis.yml)
- [SavvyCAN.desktop](SavvyCAN.desktop)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)
- [icons/SavvyIcon.png](icons/SavvyIcon.png)
- [icons/hicolor/256x256/apps/SavvyCAN.png](icons/hicolor/256x256/apps/SavvyCAN.png)
- [icons/hicolor/scalable/apps/SavvyCAN.png](icons/hicolor/scalable/apps/SavvyCAN.png)
- [install.sh](install.sh)
- [qt-installer-windows.qs](qt-installer-windows.qs)

</details>



This document covers the build and deployment processes for SavvyCAN, explaining how the application is compiled, packaged, and released for different platforms (Linux, macOS, and Windows). It details the continuous integration (CI) systems, platform-specific build requirements, and release mechanisms.

## Continuous Integration Systems

SavvyCAN uses automated build pipelines to produce platform-specific packages when code changes are pushed to the repository.

```mermaid
flowchart TD
    subgraph "CI Trigger"
        Push["Push to master"] --> TriggerCI
        Tag["Tagged commit"] --> TriggerCI
        TriggerCI["Trigger CI builds"]
    end
    
    subgraph "Build Jobs"
        Linux["Linux build (AppImage)"]
        MacX64["macOS x64 build (DMG)"]
        MacARM["macOS ARM64 build (DMG)"]
        Win["Windows build (ZIP)"]
        
        TriggerCI --> Linux
        TriggerCI --> MacX64
        TriggerCI --> MacARM
        TriggerCI --> Win
    end
    
    subgraph "Artifacts"
        Linux --> LinuxArtifact["SavvyCAN-Linux_x64.AppImage"]
        MacX64 --> MacX64Artifact["SavvyCAN_x64.dmg"]
        MacARM --> MacARMArtifact["SavvyCAN_arm64.dmg"]
        Win --> WinArtifact["SavvyCAN-Windows_x64.zip"]
    end
    
    subgraph "Deployment"
        LinuxArtifact --> Upload["Upload artifacts"]
        MacX64Artifact --> Upload
        MacARMArtifact --> Upload
        WinArtifact --> Upload
        
        Upload --> IsTag{"Is tagged commit?"}
        IsTag -->|Yes| Release["Create GitHub Release"]
        IsTag -->|No| PreRelease["Update continuous pre-release"]
        
        PreRelease --> Notify["Notify Discord"]
        Release --> Notify
    end
```

Sources: [.github/workflows/build.yml](), [.travis.yml]()

### GitHub Actions

The primary build system is GitHub Actions, defined in `.github/workflows/build.yml`. This workflow builds for all supported platforms and is triggered on pushes to the master branch.

```mermaid
classDiagram
    class BuildWorkflow {
        name: Build
        on: push to master
        jobs:
            - buildlinux
            - buildmacos86
            - buildmacos-arm64
            - buildwindows
            - pre-release
            - notify
    }
    
    class LinuxBuild {
        runs-on: ubuntu-22.04
        steps:
            - Prepare Environment
            - Install Qt
            - Clone repository
            - Compile (qmake & make)
            - Package (AppImage)
            - Upload artifact
    }
    
    class MacOSX64Build {
        runs-on: macos-13
        steps:
            - Install Qt via brew
            - Clone repository
            - Compile (qmake & make)
            - Package (DMG)
            - Upload artifact
    }
    
    class MacOSARMBuild {
        runs-on: macos-14
        steps:
            - Install Qt via brew
            - Clone repository
            - Compile (qmake & make)
            - Package (DMG)
            - Upload artifact
    }
    
    class WindowsBuild {
        runs-on: windows-2019
        steps:
            - Install Qt
            - Clone repository
            - Set up MSVC
            - Compile (qmake & nmake)
            - Package (copy DLLs & zip)
            - Upload artifact
    }
    
    class PreRelease {
        runs-on: ubuntu-latest
        needs: [all build jobs]
        steps:
            - Download artifacts
            - Create/update pre-release
    }
    
    class DiscordNotify {
        runs-on: ubuntu-latest
        needs: [all build jobs]
        steps:
            - Format commit message
            - Send Discord webhook
    }
    
    BuildWorkflow --> LinuxBuild
    BuildWorkflow --> MacOSX64Build
    BuildWorkflow --> MacOSARMBuild
    BuildWorkflow --> WindowsBuild
    BuildWorkflow --> PreRelease
    BuildWorkflow --> DiscordNotify
```

Sources: [.github/workflows/build.yml:7-201]()

### Travis CI

There is also a Travis CI configuration in `.travis.yml` which appears to be a secondary/legacy system. It primarily handles Linux builds, with macOS support commented out. Travis CI creates releases only on tagged commits.

Sources: [.travis.yml:1-71]()

## Build Process by Platform

### Linux Build

The Linux build process produces an AppImage, which is a self-contained package format that works on most Linux distributions without requiring installation.

Key steps:
1. Install dependencies including `libxcb` components and `libfuse2`
2. Install Qt libraries using the `jurplel/install-qt-action`
3. Clone the repository
4. Compile with `qmake CONFIG+=release PREFIX=/usr` and `make`
5. Create AppImage using `linuxdeployqt`

Command for creating the AppImage:
```
./linuxdeployqt-continuous-x86_64.AppImage appdir/usr/share/applications/SavvyCAN.desktop -appimage -extra-plugins=iconengines,platformthemes/libqgtk3.so,canbus
```

Sources: [.github/workflows/build.yml:8-38](), [.travis.yml:8-34](), [SavvyCAN.desktop]()

### macOS Build

SavvyCAN builds for both Intel (x64) and Apple Silicon (ARM64) architectures on macOS.

Key steps:
1. Install Qt5 using Homebrew
2. Compile with `qmake CONFIG+=release CONFIG+=sdk_no_version_check` and `make`
3. Copy help documentation to the app bundle
4. Create DMG using `macdeployqt`

Sources: [.github/workflows/build.yml:40-98](), [.travis.yml:46-66]()

### Windows Build

The Windows build creates a ZIP archive containing the executable and all required DLLs.

Key steps:
1. Install Qt using `jurplel/install-qt-action`
2. Set up MSVC environment variables using `vcvars64.bat`
3. Compile with `qmake CONFIG+=release` and `nmake`
4. Copy required files to package directory:
   - SavvyCAN.exe
   - Help documentation and example files
   - Qt DLLs (Core, Gui, Network, PrintSupport, Qml, SerialBus, SerialPort, Widgets)
   - Qt plugins (imageformats, platforms, styles, canbus)

Sources: [.github/workflows/build.yml:100-149](), [qt-installer-windows.qs]()

## Deployment Workflow

### Pre-release Builds

When commits are pushed to the master branch, GitHub Actions:
1. Builds for all platforms
2. Creates or updates a pre-release tagged as "continuous"
3. Attaches the latest artifacts:
   - SavvyCAN-Linux_x64.AppImage
   - SavvyCAN-Windows_x64_CIBuild.zip
   - SavvyCAN_x64.dmg (macOS Intel)
   - SavvyCAN_arm64.dmg (macOS Apple Silicon)

Sources: [.github/workflows/build.yml:151-173]()

### Tagged Releases

For tagged commits:
1. Travis CI creates a GitHub release with the Linux AppImage
2. GitHub Actions also creates a release with builds for all platforms

Sources: [.travis.yml:36-44]()

### Discord Notifications

After successful builds, a notification is sent to Discord with:
- Repository name
- Commit message
- Commit SHA
- Link to build artifacts

Sources: [.github/workflows/build.yml:175-200]()

## Manual Installation (Linux)

For Linux, there's a simple installation script (`install.sh`) that:
1. Creates desktop entries in the application menu
2. Adds a desktop shortcut

Sources: [install.sh]()

## Dependencies and Requirements

### Qt Framework Requirements

The primary external dependency is the Qt framework. SavvyCAN requires:
- Qt5 Core
- Qt5 GUI
- Qt5 Network
- Qt5 PrintSupport
- Qt5 Qml
- Qt5 SerialBus - for CAN bus connectivity
- Qt5 SerialPort - for serial device connections
- Qt5 Widgets

Sources: [.github/workflows/build.yml:129-136](), [serialbusconnection.cpp:1-9](), [lawicel_serial.cpp:1-9](), [mqtt_bus.cpp:1-9]()

### Qt Plugins Required

Qt plugins used:
- imageformats - for handling different image formats
- platforms - for OS-specific platform integration
- styles - for UI styling
- canbus - for CAN bus device support

```mermaid
graph TD
    subgraph "SavvyCAN Application"
        App["SavvyCAN Executable"]
    end
    
    subgraph "Required Qt Libraries"
        QtCore["Qt5Core.dll"]
        QtGui["Qt5Gui.dll"]
        QtNetwork["Qt5Network.dll"]
        QtPrint["Qt5PrintSupport.dll"]
        QtQml["Qt5Qml.dll"]
        QtSerialBus["Qt5SerialBus.dll"]
        QtSerialPort["Qt5SerialPort.dll"]
        QtWidgets["Qt5Widgets.dll"]
    end
    
    subgraph "Required Qt Plugins"
        ImageFormats["imageformats/*"]
        Platforms["platforms/*"]
        Styles["styles/*"]
        CANBus["canbus/*"]
    end
    
    App --> QtCore
    App --> QtGui
    App --> QtNetwork
    App --> QtPrint
    App --> QtQml
    App --> QtSerialBus
    App --> QtSerialPort
    App --> QtWidgets
    
    App --> ImageFormats
    App --> Platforms
    App --> Styles
    App --> CANBus
    
    QtSerialBus --> CANBus
    
    subgraph "Hardware Connections"
        CANBus --> SerialBusConnection["SerialBusConnection class"]
        QtSerialPort --> LAWICELSerial["LAWICELSerial class"]
        QtNetwork --> MQTT_BUS["MQTT_BUS class"]
        QtNetwork --> CANServer["CANserver class"]
    end
```

Sources: [.github/workflows/build.yml:137-144](), [serialbusconnection.h:1-24](), [lawicel_serial.h:1-31](), [canserver.cpp:1-16]()

## Cross-Platform Considerations

### Platform-Specific Connection Classes

SavvyCAN's hardware connection classes have different dependencies based on the platform:

1. `SerialBusConnection` - Uses `QCanBus` for platform-native CAN support
2. `LAWICELSerial` - Uses `QSerialPort` for serial adapters
3. `MQTT_BUS` - Uses Qt Network for MQTT connectivity
4. `CANServer` - Uses Qt Network for UDP communications

Different platforms may have varying support for these connection types, particularly for native CAN bus support via `SerialBusConnection`.

Sources: [serialbusconnection.cpp:13-44](), [lawicel_serial.cpp:12-22](), [mqtt_bus.cpp:11-27](), [canserver.cpp:18-22]()

---

