<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 5 Platform Integration · fetched 2026-11-19 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt](android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [lib/core/utils/laststeam.dart](lib/core/utils/laststeam.dart)
- [lib/features/connection/data/connection_repository.dart](lib/features/connection/data/connection_repository.dart)
- [lib/features/connection/notifier/connection_notifier.dart](lib/features/connection/notifier/connection_notifier.dart)
- [lib/hiddifycore/core_interface/core_interface.dart](lib/hiddifycore/core_interface/core_interface.dart)
- [lib/hiddifycore/core_interface/core_interface_desktop.dart](lib/hiddifycore/core_interface/core_interface_desktop.dart)
- [lib/hiddifycore/core_interface/core_interface_mobile.dart](lib/hiddifycore/core_interface/core_interface_mobile.dart)
- [lib/hiddifycore/hiddify_core_service.dart](lib/hiddifycore/hiddify_core_service.dart)
- [lib/singbox/model/core_status.dart](lib/singbox/model/core_status.dart)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



## Purpose and Scope

This document provides an overview of how Hiddify achieves cross-platform support across Android, iOS, Windows, macOS, and Linux. It covers the platform abstraction architecture, communication mechanisms between Flutter and native code, and how the native `hiddify-core` proxy engine is integrated on each platform.

For detailed implementation specifics:
- Android VPNService, method channels, and build configuration: see [Android Implementation](#5.1)
- iOS Network Extension, PacketTunnelProvider, and provisioning: see [iOS Implementation](#5.2)
- Desktop FFI bindings, window management, and system tray: see [Desktop Implementation](#5.3)

For core service orchestration and business logic, see [Core Service Layer](#2.2). For build processes, see [Build System](#3).

---

## Platform Abstraction Architecture

Hiddify achieves multi-platform support through a layered architecture where ~90% of the codebase is shared Dart/Flutter code, with platform-specific implementations isolated behind abstract interfaces.

### High-Level Strategy

```mermaid
graph TB
    subgraph "Shared Flutter/Dart Layer"
        Business["Business Logic<br/>(Repositories, Notifiers)"]
        UI["UI Components<br/>(Widgets, Screens)"]
    end
    
    subgraph "Platform Abstraction"
        CoreInterface["CoreInterface<br/>(Abstract Base)"]
        ConditionalImport["Conditional Imports<br/>_mobile.dart | _desktop.dart"]
    end
    
    subgraph "Platform Implementations"
        MobileImpl["CoreInterfaceMobile<br/>(Method Channels)"]
        DesktopImpl["CoreInterfaceDesktop<br/>(FFI Direct)"]
    end
    
    subgraph "Native Bridges"
        AndroidBridge["Android<br/>MainActivity.kt<br/>MethodHandler"]
        iOSBridge["iOS<br/>AppDelegate.swift<br/>MethodHandler"]
        DesktopFFI["Desktop<br/>DynamicLibrary"]
    end
    
    subgraph "Native Core"
        CoreLib["hiddify-core<br/>(Go/sing-box)<br/>Libbox Bindings"]
    end
    
    Business --> CoreInterface
    UI --> Business
    CoreInterface --> ConditionalImport
    ConditionalImport -->|Mobile| MobileImpl
    ConditionalImport -->|Desktop| DesktopImpl
    
    MobileImpl -->|"gRPC + Events"| AndroidBridge
    MobileImpl -->|"gRPC + Events"| iOSBridge
    DesktopImpl -->|FFI| DesktopFFI
    
    AndroidBridge --> CoreLib
    iOSBridge --> CoreLib
    DesktopFFI --> CoreLib
```

**Sources:**
- [lib/hiddifycore/core_interface/core_interface.dart:1-55]()
- [lib/hiddifycore/hiddify_core_service.dart:32-38]()

---

## CoreInterface Design

The `CoreInterface` class defines the abstract contract for platform-specific implementations. It provides a unified API for core operations regardless of the underlying platform.

### Core Responsibilities

```mermaid
classDiagram
    class CoreInterface {
        +CoreClient fgClient
        +CoreClient bgClient
        +setup(Directories, bool, int) String
        +setupBackground(String, String) CoreStatus
        +stop() bool
        +restart(String, String) bool
        +isSingleChannel() bool
        +resetTunnel() bool
        +isInitialized() bool
    }
    
    class CoreInterfaceMobile {
        +MethodChannel methodChannel
        +EventChannel statusChannel
        +EventChannel alertsChannel
        +int portFront = 17078
        +int portBack = 17079
        +setup()
        +setupBackground()
        +stop()
    }
    
    class CoreInterfaceDesktop {
        +HiddifyCoreNativeLibrary _box
        +int port = 17078
        +setup()
        +stop()
    }
    
    CoreInterface <|-- CoreInterfaceMobile
    CoreInterface <|-- CoreInterfaceDesktop
```

| Property | Description |
|----------|-------------|
| `fgClient` | gRPC client for foreground core operations (configuration, validation) |
| `bgClient` | gRPC client for background core operations (VPN/proxy service) |
| `setup()` | Initialize the core engine with directories and configuration |
| `setupBackground()` | Start the background service (mobile-specific) |
| `isSingleChannel()` | Returns true if `fgClient == bgClient` (desktop uses single channel) |

**Sources:**
- [lib/hiddifycore/core_interface/core_interface.dart:5-54]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-178]()
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:25-133]()

---

## Mobile Platform Integration

On mobile platforms (Android and iOS), Flutter communicates with native code through **method channels** and **event channels**, while the native code communicates with `hiddify-core` through **gRPC over localhost**.

### Communication Architecture

```mermaid
sequenceDiagram
    participant Flutter as "Flutter<br/>HiddifyCoreService"
    participant CoreInterface as "CoreInterfaceMobile"
    participant MethodChan as "MethodChannel<br/>(com.hiddify.app/method)"
    participant EventChan as "EventChannel<br/>(service.status/alerts)"
    participant Native as "Native Code<br/>(MainActivity/AppDelegate)"
    participant gRPC as "gRPC Client"
    participant Core as "hiddify-core<br/>(Go Service)"
    
    Flutter->>CoreInterface: setup(directories, debug)
    CoreInterface->>MethodChan: invokeMethod("setup")
    MethodChan->>Native: setup(baseDir, grpcPort)
    Native->>Core: Start Core (port 17078/17079)
    Core-->>Native: Service Started
    Native-->>EventChan: Status Event
    EventChan-->>CoreInterface: Stream<CoreStatus>
    CoreInterface->>gRPC: Create CoreClient(port)
    CoreInterface-->>Flutter: Setup Complete
    
    Flutter->>CoreInterface: start(path, name)
    CoreInterface->>MethodChan: invokeMethod("start")
    MethodChan->>Native: Start Background Service
    Native->>Core: Start VPN/Proxy
    Core-->>EventChan: Status: Started
    EventChan-->>Flutter: Connected
```

### Method Channels

Mobile implementations use three channels for bidirectional communication:

| Channel | Purpose | Type |
|---------|---------|------|
| `com.hiddify.app/method` | Invoke native methods from Flutter | `MethodChannel` |
| `com.hiddify.app/service.status` | Stream service status updates | `EventChannel` |
| `com.hiddify.app/service.alerts` | Stream error/alert messages | `EventChannel` |

**Sources:**
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:23-26]()
- [android/app/src/main/kotlin/com/hiddify/hiddify/MainActivity.kt:28-56]()

### gRPC Communication

The mobile implementation establishes two gRPC connections to localhost:

```dart
// Foreground client (port 17078) - configuration operations
fgClient = CoreClient(
  ClientChannel('127.0.0.1', port: 17078, 
    options: ChannelOptions(credentials: channelOption))
);

// Background client (port 17079) - VPN/proxy service
bgClient = CoreClient(
  ClientChannel('127.0.0.1', port: 17079,
    options: ChannelOptions(credentials: channelOption))
);
```

**Sources:**
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:32-33]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:84-98]()

---

## Desktop Platform Integration

Desktop platforms use **FFI (Foreign Function Interface)** to directly invoke functions in the native `hiddify-core` shared library, eliminating the need for method channels.

### FFI Architecture

```mermaid
graph LR
    subgraph "Flutter Process"
        Dart["Dart Code<br/>CoreInterfaceDesktop"]
        FFI["dart:ffi<br/>DynamicLibrary"]
    end
    
    subgraph "Native Library"
        SharedLib["hiddify-core.dll/.so/.dylib<br/>(Go Compiled)"]
        Exports["Exported Functions<br/>setup(), stop(), etc."]
    end
    
    subgraph "Core Process"
        GoRuntime["Go Runtime<br/>gRPC Server"]
        SingBox["sing-box<br/>Proxy Engine"]
    end
    
    Dart -->|"Call native functions"| FFI
    FFI -->|"Load & invoke"| SharedLib
    SharedLib --> Exports
    Exports --> GoRuntime
    Dart -->|"gRPC calls"| GoRuntime
    GoRuntime --> SingBox
```

### Library Loading

The desktop implementation dynamically loads the appropriate shared library based on the operating system:

| Platform | Library Name | Path Resolution |
|----------|-------------|-----------------|
| Windows | `hiddify-core.dll` | `hiddify-core/bin/hiddify-core.dll` |
| macOS | `hiddify-core.dylib` | `hiddify-core/bin/hiddify-core.dylib` |
| Linux | `hiddify-core.so` | `hiddify-core/bin/hiddify-core.so` |

**Sources:**
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:26-48]()
- [Makefile:475-501]()

### Single-Channel Mode

Unlike mobile, desktop uses a **single gRPC port** (17078) for both foreground and background operations:

```dart
bgClient = fgClient = CoreClient(
  ClientChannel('localhost', port: 17078,
    options: ChannelOptions(credentials: ChannelCredentials.insecure()))
);
```

This simplification is possible because desktop doesn't require a separate background service process.

**Sources:**
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:107-119]()
- [lib/hiddifycore/core_interface/core_interface.dart:29-32]()

---

## Communication Protocols

### gRPC Service Definition

Both mobile and desktop use gRPC for controlling the core engine. The service is defined in Protocol Buffers and provides methods for:

```mermaid
graph TB
    subgraph "Core Service Operations"
        Parse["parse()<br/>Validate config"]
        Start["start()<br/>Start proxy"]
        Stop["stop()<br/>Stop proxy"]
        Restart["restart()<br/>Restart proxy"]
        Select["selectOutbound()<br/>Switch proxy"]
        UrlTest["urlTest()<br/>Test latency"]
    end
    
    subgraph "Streaming Operations"
        Status["coreInfoListener()<br/>Status stream"]
        Logs["logListener()<br/>Log stream"]
        Stats["getSystemInfoStream()<br/>Traffic stats"]
        Outbounds["outboundsInfo()<br/>Proxy list"]
    end
```

**Key gRPC Methods:**

| Method | Request | Response | Purpose |
|--------|---------|----------|---------|
| `parse()` | `ParseRequest` | `GeneralResponse` | Validate configuration file |
| `start()` | `StartRequest` | `GeneralResponse` | Start VPN/proxy service |
| `stop()` | `Empty` | `GeneralResponse` | Stop service |
| `coreInfoListener()` | `Empty` | `Stream<CoreInfoResponse>` | Service status updates |
| `logListener()` | `LogRequest` | `Stream<LogMessage>` | Real-time logs |
| `outboundsInfo()` | `Empty` | `Stream<OutboundsInfo>` | Available proxies |

**Sources:**
- [lib/hiddifycore/hiddify_core_service.dart:67-79]()
- [lib/hiddifycore/hiddify_core_service.dart:139-192]()
- [lib/hiddifycore/hiddify_core_service.dart:266-286]()

### Platform-Specific Setup Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Service as "HiddifyCoreService"
    participant Interface as "CoreInterface"
    participant Native as "Native (Mobile)<br/>or FFI (Desktop)"
    participant Core as "hiddify-core"
    
    App->>Service: init()
    Service->>Interface: setup(directories, debug, mode)
    
    alt Mobile Platform
        Interface->>Native: MethodChannel.invokeMethod("setup")
        Native->>Core: Start gRPC server (2 ports)
        Core-->>Native: Listening on 17078, 17079
        Interface->>Interface: Create fgClient (17078)
        Interface->>Interface: Create bgClient (17079)
    else Desktop Platform
        Interface->>Native: FFI: _box.setup()
        Native->>Core: Start gRPC server (1 port)
        Core-->>Native: Listening on 17078
        Interface->>Interface: Create fgClient = bgClient (17078)
    end
    
    Interface-->>Service: Setup complete
    Service->>Service: Start log/status listeners
    Service-->>App: Ready
```

**Sources:**
- [lib/hiddifycore/hiddify_core_service.dart:89-113]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:39-101]()
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:69-122]()

---

## Build and Deployment Strategy

### Platform-Specific Build Targets

The build system uses a **Makefile** to prepare platform-specific assets and invoke **fastforge** for packaging:

```mermaid
graph TB
    subgraph "Preparation Phase"
        Deps["Install Dependencies<br/>(linux-install-deps, etc)"]
        Libs["Download Core Libraries<br/>(android-libs, ios-libs, etc)"]
        Gen["Code Generation<br/>(gen, translate)"]
    end
    
    subgraph "Build Phase"
        AndroidBuild["android-apk-release<br/>android-aab-release"]
        WindowsBuild["windows-exe-release<br/>windows-msix-release"]
        LinuxBuild["linux-deb-release<br/>linux-appimage-release"]
        MacBuild["macos-release<br/>(dmg, pkg)"]
        iOSBuild["ios-release<br/>(ipa)"]
    end
    
    subgraph "Native Libraries"
        AndroidLib["libhiddify-core.aar"]
        iOSLib["HiddifyCore.xcframework"]
        WindowsLib["hiddify-core.dll"]
        MacLib["hiddify-core.dylib"]
        LinuxLib["hiddify-core.so"]
    end
    
    Deps --> Gen
    Libs --> Gen
    Gen --> AndroidBuild
    Gen --> WindowsBuild
    Gen --> LinuxBuild
    Gen --> MacBuild
    Gen --> iOSBuild
    
    AndroidLib --> AndroidBuild
    iOSLib --> iOSBuild
    WindowsLib --> WindowsBuild
    MacLib --> MacBuild
    LinuxLib --> LinuxBuild
```

### Build Matrix

The CI/CD pipeline builds all platforms in parallel using a matrix strategy:

| Platform | OS Runner | Targets | Output Artifacts |
|----------|-----------|---------|------------------|
| Android APK | `ubuntu-latest` | `apk` | `Hiddify-Android-*.apk` |
| Android AAB | `ubuntu-latest` | `aab` | `hiddify-android-market.aab` |
| Windows | `windows-latest` | `exe,msix,zip` | `Hiddify-Windows-*.exe/msix/zip` |
| Linux (amd64) | `ubuntu-22.04` | `deb,gz` | `Hiddify-Debian-x64.deb`, AppImage |
| macOS | `macos-15` | `dmg,pkg` | `Hiddify-MacOS.dmg/pkg` |
| iOS | `macos-15` | `ipa` | `Hiddify-iOS.ipa` |

**Sources:**
- [.github/workflows/build.yml:58-109]()
- [Makefile:266-286]()
- [Makefile:287-326]()

### Native Library Distribution

Each platform downloads pre-compiled `hiddify-core` binaries from GitHub releases during the prepare phase:

```makefile
# Android libraries (AAR for gomobile)
android-libs:
	curl -L $(CORE_URL)/hiddify-lib-android.tar.gz | tar xz -C android/app/libs/

# iOS libraries (xcframework for gomobile)
ios-libs:
	curl -L $(CORE_URL)/hiddify-lib-ios.tar.gz | tar xz -C ios/Frameworks/

# Windows libraries (DLL)
windows-libs:
	curl -L $(CORE_URL)/hiddify-lib-windows-amd64.tar.gz | tar xz -C hiddify-core/bin/

# Linux libraries (SO)
linux-amd64-libs:
	curl -L $(CORE_URL)/hiddify-lib-linux-amd64.tar.gz | tar xz -C hiddify-core/bin/

# macOS libraries (dylib)
macos-libs:
	curl -L $(CORE_URL)/hiddify-lib-macos.tar.gz | tar xz -C hiddify-core/bin/
```

**Sources:**
- [Makefile:468-505]()
- [dependencies.properties:1]()

---

## Platform-Specific Configuration

### Conditional Imports

Platform-specific implementations are loaded at compile-time using Dart's conditional imports:

```dart
import 'core_interface_wrapper_stub.dart'
    if (dart.library.io) 'core_interface_wrapper.dart';
```

The wrapper determines which implementation to instantiate:

```dart
CoreInterface getCoreInterface() {
  if (PlatformUtils.isDesktop) {
    return CoreInterfaceDesktop();
  } else {
    return CoreInterfaceMobile();
  }
}
```

**Sources:**
- [lib/hiddifycore/hiddify_core_service.dart:23-24]()

### Platform Detection

```mermaid
graph TD
    Start["getCoreInterface()"] --> Check{Platform?}
    Check -->|"isDesktop"| Desktop["CoreInterfaceDesktop<br/>(FFI)"]
    Check -->|"isMobile"| Mobile["CoreInterfaceMobile<br/>(Method Channels)"]
    
    Desktop --> LoadLib["DynamicLibrary.open()<br/>hiddify-core.dll/.so/.dylib"]
    Mobile --> SetupChannels["MethodChannel setup<br/>EventChannel listeners"]
```

**Sources:**
- [lib/hiddifycore/core_interface/core_interface_wrapper_stub.dart]()
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:28-48]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:22-26]()

---

## Service Lifecycle Management

### HiddifyCoreService

The `HiddifyCoreService` class orchestrates all platform-specific operations through the `CoreInterface`:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initializing: init()
    Initializing --> Stopped: setup() success
    Initializing --> Error: setup() failed
    
    Stopped --> Starting: start()
    Starting --> Started: Background setup OK
    Starting --> Stopped: Setup failed
    
    Started --> Stopping: stop()
    Stopping --> Stopped: Service stopped
    
    Started --> Starting: reconnect()
    
    Error --> Stopped: Retry setup
```

**Key Methods:**

| Method | Description | Platform Differences |
|--------|-------------|---------------------|
| `setup()` | Initialize core interface, establish gRPC clients | Mobile: 2 ports, Desktop: 1 port |
| `start()` | Start VPN/proxy service | Mobile: calls `setupBackground()`, Desktop: direct start |
| `stop()` | Stop service | Mobile: stops background service, Desktop: closes gRPC |
| `changeOptions()` | Apply configuration changes | Same gRPC calls on all platforms |
| `watchStatus()` | Stream service status | Mobile: EventChannel, Desktop: gRPC stream |

**Sources:**
- [lib/hiddifycore/hiddify_core_service.dart:32-568]()
- [lib/features/connection/data/connection_repository.dart:28-121]()

---

## Summary

Hiddify's platform integration strategy achieves a clean separation between shared business logic and platform-specific native code:

1. **Unified Interface**: `CoreInterface` provides a consistent API across all platforms
2. **Smart Bridging**: Mobile uses method channels + gRPC (2 ports), Desktop uses FFI + gRPC (1 port)
3. **Native Core**: The Go-based `hiddify-core` runs consistently across platforms with appropriate bindings (gomobile vs FFI)
4. **Build Automation**: Makefile and GitHub Actions handle complex multi-platform builds
5. **Conditional Loading**: Dart's conditional imports enable compile-time platform selection

This architecture allows ~90% code reuse while maintaining full access to platform-specific capabilities like VPNService (Android), Network Extensions (iOS), and TUN devices (Desktop).

**Sources:**
- [lib/hiddifycore/core_interface/core_interface.dart:1-55]()
- [lib/hiddifycore/core_interface/core_interface_mobile.dart:1-210]()
- [lib/hiddifycore/core_interface/core_interface_desktop.dart:1-134]()
- [lib/hiddifycore/hiddify_core_service.dart:32-568]()
- [Makefile:1-543]()
- [.github/workflows/build.yml:1-523]()

---

